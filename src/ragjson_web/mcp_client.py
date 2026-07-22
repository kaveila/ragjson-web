"""Singleton MCP Client — manages ragjson MCP subprocess via stdio."""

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


class MCPClientManager:
    """Manages a persistent MCP connection to ragjson server.

    Lifecycle is managed externally (FastAPI lifespan).
    All public methods are async — call them directly from async routes.
    """

    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._session: ClientSession | None = None
        self._healthy: bool = False
        # Context manager refs for cleanup
        self._stdio_ctx: Any = None
        self._session_ctx: Any = None

    @property
    def healthy(self) -> bool:
        return self._healthy

    async def connect(self) -> None:
        """Establish MCP connection. Called at lifespan startup."""
        params = StdioServerParameters(
            command=self._config.mcp_command,
            args=self._config.mcp_args,
            env={
                "HOME": os.environ.get("HOME", "/root"),
                "PATH": os.environ.get("PATH", ""),
            },
        )
        logger.info(
            "Starting MCP subprocess: {} {}",
            params.command,
            " ".join(params.args),
        )

        self._stdio_ctx = stdio_client(params)
        read_stream, write_stream = await self._stdio_ctx.__aenter__()

        self._session_ctx = ClientSession(read_stream, write_stream)
        self._session = await self._session_ctx.__aenter__()

        await self._session.initialize()
        self._healthy = True
        logger.info("MCP client connected and initialized")

    async def disconnect(self) -> None:
        """Tear down MCP connection. Called at lifespan shutdown."""
        self._healthy = False
        if self._session_ctx is not None:
            try:
                await self._session_ctx.__aexit__(None, None, None)
            except Exception as e:
                logger.warning("Error closing MCP session: {}", e)
        if self._stdio_ctx is not None:
            try:
                await self._stdio_ctx.__aexit__(None, None, None)
            except Exception as e:
                logger.warning("Error closing MCP stdio: {}", e)
        self._session = None
        self._session_ctx = None
        self._stdio_ctx = None
        logger.info("MCP client disconnected")

    async def query(self, q: str, topn: int = 5) -> dict:
        """Call the query tool for semantic search."""
        self._ensure_healthy()
        logger.debug("MCP query: q={!r}, topn={}", q, topn)
        result = await self._session.call_tool(  # type: ignore[union-attr]
            "query", {"q": q, "topn": topn}
        )
        text = result.content[0].text
        return json.loads(text)

    async def list_directory(self, path: str) -> dict:
        """Read directory resource — list files and subdirs."""
        self._ensure_healthy()
        encoded = quote(path, safe="")
        uri = f"ragjson://directory/{encoded}"
        logger.debug("MCP read_resource: {}", uri)
        result = await self._session.read_resource(AnyUrl(uri))  # type: ignore[union-attr]
        text = result.contents[0].text
        return json.loads(text)

    async def get_file(self, path: str) -> dict:
        """Read file resource — get file metadata."""
        self._ensure_healthy()
        encoded = quote(path, safe="")
        uri = f"ragjson://file/{encoded}"
        logger.debug("MCP read_resource: {}", uri)
        result = await self._session.read_resource(AnyUrl(uri))  # type: ignore[union-attr]
        text = result.contents[0].text
        return json.loads(text)

    async def get_chunks(self, path: str) -> dict:
        """Read chunks resource — get chunk-level details."""
        self._ensure_healthy()
        encoded = quote(path, safe="")
        uri = f"ragjson://chunks/{encoded}"
        logger.debug("MCP read_resource: {}", uri)
        result = await self._session.read_resource(AnyUrl(uri))  # type: ignore[union-attr]
        text = result.contents[0].text
        return json.loads(text)

    def _ensure_healthy(self) -> None:
        """Raise if MCP connection is not healthy."""
        if not self._healthy or self._session is None:
            raise RuntimeError("MCP client is not connected")
