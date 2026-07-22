"""FastAPI application factory with MCP lifespan management."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from loguru import logger

from ragjson_web.config import AppConfig
from ragjson_web.log_setup import setup_logging
from ragjson_web.mcp_client import MCPClientManager
from ragjson_web.api.router import api_router


def create_app(config: AppConfig | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    config = config or AppConfig()
    setup_logging(config)
    logger.info("Creating ragjson-web app, kb_root={}", config.kb_root)

    mcp = MCPClientManager(config)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Startup
        await mcp.connect()
        yield
        # Shutdown
        await mcp.disconnect()

    app = FastAPI(
        title="ragjson-web",
        description="Web UI for ragjson knowledge base management",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Store MCP client on app state for route access
    app.state.mcp = mcp
    app.state.config = config

    # API routes
    app.include_router(api_router, prefix="/api")

    # Static files (React build output)
    static_dir = Path(__file__).parent / "static"
    if static_dir.is_dir():
        # Mount assets subdirectory for hashed JS/CSS files
        assets_dir = static_dir / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        # SPA fallback: serve index.html for non-API routes
        @app.get("/{full_path:path}")
        async def spa_fallback(full_path: str):
            # Try to serve the exact file first
            file_path = static_dir / full_path
            if file_path.is_file():
                return FileResponse(str(file_path))
            # Fall back to index.html for SPA routing
            index_path = static_dir / "index.html"
            if index_path.is_file():
                return FileResponse(str(index_path))
            return {"message": "ragjson-web API. Frontend not built yet."}
    else:
        @app.get("/")
        async def root():
            return {
                "message": "ragjson-web API",
                "docs": "/docs",
                "note": "Frontend not built. Run: cd frontend && pnpm build",
            }

    return app
