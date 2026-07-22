"""API router — aggregates all endpoint routers."""

from fastapi import APIRouter

from ragjson_web.api.directory import router as directory_router
from ragjson_web.api.file import router as file_router
from ragjson_web.api.chunks import router as chunks_router
from ragjson_web.api.query import router as query_router

api_router = APIRouter()

api_router.include_router(directory_router)
api_router.include_router(file_router)
api_router.include_router(chunks_router)
api_router.include_router(query_router)
