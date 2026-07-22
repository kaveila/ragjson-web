"""Directory browsing endpoint."""

from fastapi import APIRouter, HTTPException, Request
from loguru import logger

router = APIRouter(tags=["directory"])


@router.get("/directory/{path:path}")
async def list_directory(path: str, request: Request) -> dict:
    """List files and subdirectories at the given path.

    Path should be an absolute directory path (e.g., /root/ragjson-data/data).
    """
    mcp = request.app.state.mcp
    try:
        result = await mcp.list_directory(path)
        return result
    except RuntimeError as e:
        logger.error("MCP error listing directory: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error listing directory {}: {}", path, e)
        raise HTTPException(status_code=500, detail=str(e))
