"""File metadata endpoint."""

from fastapi import APIRouter, HTTPException, Request
from loguru import logger

from ragjson_web.api.paths import resolve_to_absolute, strip_root

router = APIRouter(tags=["file"])


@router.get("/file/{name:path}")
async def get_file(name: str, request: Request) -> dict:
    """Get detailed metadata for a file. Name is relative to KB root."""
    mcp = request.app.state.mcp
    kb_root = request.app.state.config.kb_root

    try:
        abs_path = resolve_to_absolute(name, kb_root)
        result = await mcp.get_file(abs_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        logger.error("MCP error getting file: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error getting file {}: {}", name, e)
        raise HTTPException(status_code=500, detail=str(e))

    # Strip absolute paths from response
    if "dir" in result:
        result["dir"] = strip_root(result["dir"], kb_root)

    return result
