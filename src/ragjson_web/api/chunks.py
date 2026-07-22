"""Chunks detail endpoint."""

from fastapi import APIRouter, HTTPException, Request
from loguru import logger

from ragjson_web.api.paths import resolve_to_absolute

router = APIRouter(tags=["chunks"])


@router.get("/chunks/{name:path}")
async def get_chunks(name: str, request: Request) -> dict:
    """Get chunk-level details for a file. Name is relative to KB root."""
    mcp = request.app.state.mcp
    kb_root = request.app.state.config.kb_root

    try:
        abs_path = resolve_to_absolute(name, kb_root)
        result = await mcp.get_chunks(abs_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        logger.error("MCP error getting chunks: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error getting chunks for {}: {}", name, e)
        raise HTTPException(status_code=500, detail=str(e))

    return result
