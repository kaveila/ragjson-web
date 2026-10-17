"""Semantic search endpoint."""

from fastapi import APIRouter, HTTPException, Request
from loguru import logger
from pydantic import BaseModel, Field

from ragjson_web.api.paths import strip_root


router = APIRouter(tags=["query"])


class QueryRequest(BaseModel):
    """Request body for semantic search."""

    q: str = Field(..., min_length=1, description="Search query string")
    topn: int = Field(default=5, ge=1, le=50, description="Max results to return")


@router.post("/query")
async def query(body: QueryRequest, request: Request) -> dict:
    """Semantic search across the knowledge base."""
    mcp = request.app.state.mcp
    kb_root = request.app.state.config.kb_root

    try:
        result = await mcp.query(body.q, body.topn)
    except RuntimeError as e:
        logger.error("MCP error during query: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error during query: {}", e)
        raise HTTPException(status_code=500, detail=str(e))

    # Normalize results: the MCP query tool returns "source_path" (absolute),
    # while the frontend contract expects "source" (relative to kb_root).
    for r in result.get("results", []):
        src = r.pop("source_path", None) or r.get("source") or ""
        r["source"] = strip_root(src, kb_root) if src else ""

    return result


@router.get("/health")
async def health(request: Request) -> dict:
    """Health check — MCP pool status."""
    mcp = request.app.state.mcp
    return {
        "status": "ok" if mcp.healthy else "degraded",
        "mcp_connected": mcp.healthy,
        "mcp_pool": mcp.pool_info,
    }
