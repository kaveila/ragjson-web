"""MCP Client Pool — multiple ragjson MCP subprocesses for concurrent access.

ragjson MCP handlers are sync functions that block the server's event loop.
A single subprocess serializes all requests. The pool runs N subprocesses
and distributes requests round-robin, achieving true parallelism.
"""

from __future__ import annotations

import json
import os
from typing import Any
from urllib.parse import quote

from loguru import logger
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from pydantic import AnyUrl

from ragjson_web.config import AppConfig


class _MCPWorker:
    """A single MCP subprocess connection."""

    def __init__(self, worker_id: int, config: AppConfig) -> None:
        self._id = worker_id
        self._config = config
        self._session: ClientSession | None = None
        self._healthy: bool = False
        self._stdio_ctx: Any = None
        self._session_ctx: Any = None

    @property
    def healthy(self) -> bool:
        return self._healthy

    async def connect(self) -> None:
        params = StdioServerParameters(
            command=self._config.mcp_command,
            args=self._config.mcp_args,
            env={
                "HOME": os.environ.get("HOME", "/root"),
                "PATH": os.environ.get("PATH", ""),
            },
        )
        logger.info("Worker #{}: starting MCP subprocess", self._id)

        self._stdio_ctx = stdio_client(params)
        read_stream, write_stream = await self._stdio_ctx.__aenter__()

        self._session_ctx = ClientSession(read_stream, write_stream)
        self._session = await self._session_ctx.__aenter__()

        await self._session.initialize()
        self._healthy = True
        logger.info("Worker #{}: connected", self._id)

    async def disconnect(self) -> None:
        self._healthy = False
        # Shutdown cleanup is best-effort. The MCP contexts are anyio-based:
        # when the subprocess is already gone (e.g. SIGTERM to the process
        # group), the stdio_client task group can surface CancelledError --
        # which derives from BaseException, so a plain `except Exception`
        # would let it escape and crash uvicorn's lifespan shutdown.
        for attr in ("_session_ctx", "_stdio_ctx"):
            ctx = getattr(self, attr)
            if ctx is None:
                continue
            try:
                await ctx.__aexit__(None, None, None)
            except BaseException as exc:
                logger.opt(exception=exc).debug(
                    "Worker #{}: ignored error closing {}: {!r}",
                    self._id, attr.lstrip("_"), exc,
                )
        self._session = None
        self._session_ctx = None
        self._stdio_ctx = None
        logger.info("Worker #{}: disconnected", self._id)

    async def call_tool(self, name: str, arguments: dict) -> str:
        if not self._healthy or self._session is None:
            raise RuntimeError(f"Worker #{self._id} is not connected")
        result = await self._session.call_tool(name, arguments)
        return result.content[0].text

    async def read_resource(self, uri: str) -> str:
        if not self._healthy or self._session is None:
            raise RuntimeError(f"Worker #{self._id} is not connected")
        result = await self._session.read_resource(AnyUrl(uri))
        return result.contents[0].text


class MCPClientPool:
    """Pool of MCP subprocess workers with round-robin dispatch.

    Each worker runs an independent `rag mcp` subprocess.
    Requests are distributed across healthy workers for parallel execution.
    """

    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._pool_size = config.mcp_pool_size
        self._workers: list[_MCPWorker] = []
        self._next_idx = 0  # round-robin counter

    @property
    def healthy(self) -> bool:
        return any(w.healthy for w in self._workers)

    @property
    def pool_info(self) -> dict:
        return {
            "pool_size": self._pool_size,
            "healthy_workers": sum(1 for w in self._workers if w.healthy),
            "total_workers": len(self._workers),
        }

    async def connect(self) -> None:
        """Start all worker subprocesss sequentially (same task context)."""
        self._workers = [
            _MCPWorker(i, self._config) for i in range(self._pool_size)
        ]
        for w in self._workers:
            try:
                await w.connect()
            except Exception as e:
                logger.error("Worker #{}: failed to connect: {}", w._id, e)

        healthy = sum(1 for w in self._workers if w.healthy)
        logger.info(
            "MCP pool ready: {}/{} workers healthy", healthy, self._pool_size
        )
        if healthy == 0:
            raise RuntimeError("No MCP workers could connect")

    async def disconnect(self) -> None:
        """Shut down all worker subprocesss.

        Workers are disconnected in reverse order: the anyio cancel scopes
        were entered worker-by-worker during connect() (all in the lifespan
        task), and anyio requires scopes to be exited in strict LIFO order
        within the same task. Forward-order exit raises RuntimeError and
        skips the stdio_client cleanup (stdin close -> graceful child exit),
        leaking the `rag mcp` subprocesses.
        """
        for w in reversed(self._workers):
            try:
                await w.disconnect()
            except BaseException as exc:  # never let one worker block the rest
                logger.opt(exception=exc).debug(
                    "Worker #{}: disconnect failed: {!r}", w._id, exc
                )
        self._workers.clear()
        logger.info("MCP pool shut down")

    def _pick_worker(self) -> _MCPWorker:
        """Pick the next healthy worker (round-robin)."""
        if not self._workers:
            raise RuntimeError("MCP pool is empty")

        # Try workers in round-robin order
        for _ in range(self._pool_size):
            w = self._workers[self._next_idx % self._pool_size]
            self._next_idx += 1
            if w.healthy:
                return w

        raise RuntimeError("No healthy MCP workers available")

    async def query(self, q: str, topn: int = 5) -> dict:
        w = self._pick_worker()
        logger.debug("Worker #{}: query q={!r}, topn={}", w._id, q, topn)
        text = await w.call_tool("query", {"q": q, "topn": topn})
        return json.loads(text)

    async def list_directory(self, path: str) -> dict:
        w = self._pick_worker()
        encoded = quote(path, safe="")
        uri = f"ragjson://directory/{encoded}"
        logger.debug("Worker #{}: {}", w._id, uri)
        text = await w.read_resource(uri)
        return json.loads(text)

    async def get_file(self, path: str) -> dict:
        w = self._pick_worker()
        encoded = quote(path, safe="")
        uri = f"ragjson://file/{encoded}"
        logger.debug("Worker #{}: {}", w._id, uri)
        text = await w.read_resource(uri)
        return json.loads(text)

    async def get_chunks(self, path: str) -> dict:
        w = self._pick_worker()
        encoded = quote(path, safe="")
        uri = f"ragjson://chunks/{encoded}"
        logger.debug("Worker #{}: {}", w._id, uri)
        text = await w.read_resource(uri)
        return json.loads(text)
