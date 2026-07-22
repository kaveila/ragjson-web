"""Semantic search endpoint."""

from fastapi import APIRouter, HTTPException, Request
from loguru import logger
from pydantic import BaseModel, Field


router = APIRouter(tags=["query"])


class QueryRequest(BaseModel):
    """Request body for semantic search."""

    q: str = Field(..., min_length=1, description="Search query string")
    topn: int = Field(default=5, ge=1, le=50, description="Max results to return")


@router.post("/query")
async def query(body: QueryRequest, request: Request) -> dict:
    """Semantic search across the knowledge base."""
    mcp = request.app.state.mcp
    try:
        result = await mcp.query(body.q, body.topn)
        return result
    except RuntimeError as e:
        logger.error("MCP error during query: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error during query: {}", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health(request: Request) -> dict:
    """Health check — MCP connection status."""
    config = request.app.state.config
    mcp = request.app.state.mcp
    return {
        "status": "ok" if mcp.healthy else "degraded",
        "mcp_connected": mcp.healthy,
        "kb_root": config.kb_root,
    }
