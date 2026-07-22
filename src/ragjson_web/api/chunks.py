"""Chunks detail endpoint."""

from fastapi import APIRouter, HTTPException, Request
from loguru import logger

router = APIRouter(tags=["chunks"])


@router.get("/chunks/{name:path}")
async def get_chunks(name: str, request: Request) -> dict:
    """Get chunk-level details for a file.

    Name should be the absolute file path (e.g., /root/ragjson-data/data/msdoc.docx).
    """
    mcp = request.app.state.mcp
    try:
        result = await mcp.get_chunks(name)
        return result
    except RuntimeError as e:
        logger.error("MCP error getting chunks: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error getting chunks for {}: {}", name, e)
        raise HTTPException(status_code=500, detail=str(e))
