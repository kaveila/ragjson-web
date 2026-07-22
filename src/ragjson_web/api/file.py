"""File metadata endpoint."""

from fastapi import APIRouter, HTTPException, Request
from loguru import logger

router = APIRouter(tags=["file"])


@router.get("/file/{name:path}")
async def get_file(name: str, request: Request) -> dict:
    """Get detailed metadata for a single file.

    Name should be the absolute file path (e.g., /root/ragjson-data/data/msdoc.docx).
    """
    mcp = request.app.state.mcp
    try:
        result = await mcp.get_file(name)
        return result
    except RuntimeError as e:
        logger.error("MCP error getting file: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error getting file {}: {}", name, e)
        raise HTTPException(status_code=500, detail=str(e))
