"""Directory browsing endpoint."""

import asyncio
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from loguru import logger

from ragjson_web.api.paths import resolve_to_absolute, strip_root

router = APIRouter(tags=["directory"])

# File extensions ragjson can process
SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt",
    ".xlsx", ".xls", ".md", ".txt", ".html",
}


def _scan_directory(abs_path: str) -> tuple[list[dict], list[str]]:
    """Scan a directory for subdirs and all file names (non-hidden, supported types).

    Returns (subdirs_info, all_file_names).
    """
    target = Path(abs_path)
    subdirs = []
    file_names = []

    for child in sorted(target.iterdir()):
        if child.name.startswith("."):
            continue
        if child.is_dir():
            tracked = (child / ".rag").is_dir()
            subdirs.append({"name": child.name, "tracked": tracked})
        elif child.is_file() and child.suffix.lower() in SUPPORTED_EXTENSIONS:
            file_names.append(child.name)

    return subdirs, file_names


@router.get("/directory/{path:path}")
async def list_directory(path: str, request: Request) -> dict:
    """List all files and subdirectories. Path is relative to KB root.

    Returns tracked files with full status, and untracked files with UNTRACKED status.
    """
    mcp = request.app.state.mcp
    kb_root = request.app.state.config.kb_root

    try:
        abs_path = resolve_to_absolute(path, kb_root)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Get MCP tracked-file data
    try:
        mcp_result = await mcp.list_directory(abs_path)
    except RuntimeError as e:
        logger.error("MCP error listing directory: {}", e)
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error listing directory {}: {}", path, e)
        raise HTTPException(status_code=500, detail=str(e))

    # Scan actual filesystem for all files
    try:
        subdirs, all_file_names = await asyncio.to_thread(_scan_directory, abs_path)
    except Exception as e:
        logger.error("Filesystem scan error: {}", e)
        subdirs, all_file_names = [], []

    # Build tracked file lookup from MCP data.
    # Per RAG-Storage-Spec v2.4 §4.3, tracked subdirectories get a marker
    # file <dirname>.ragjson (content: {"ragjson_version": "2.4"}) inside
    # .rag/. The MCP tool lists these markers as regular files with status
    # INITIAL — exclude any entry whose name matches a subdirectory, so
    # directory markers don't show up as phantom files.
    subdir_names = {s["name"] for s in subdirs}
    subdir_names.update(s.get("name", "") for s in mcp_result.get("subdirs", []))
    tracked_files = {
        f["name"]: f
        for f in mcp_result.get("files", [])
        if f["name"] not in subdir_names
    }

    # Merge: all files with tracked status
    files = []
    for name in all_file_names:
        if name in tracked_files:
            # Tracked file — use MCP data
            tf = tracked_files[name]
            files.append({
                "name": name,
                "status": tf.get("status", "UNKNOWN"),
                "chunks": tf.get("chunks", 0),
                "indexed": tf.get("indexed", False),
                "tracked": True,
            })
        else:
            # Untracked file
            files.append({
                "name": name,
                "status": "UNTRACKED",
                "chunks": 0,
                "indexed": False,
                "tracked": False,
            })

    # Include tracked files that don't exist on disk (DELETED)
    for name, tf in tracked_files.items():
        if name not in all_file_names:
            files.append({
                "name": name,
                "status": tf.get("status", "DELETED"),
                "chunks": tf.get("chunks", 0),
                "indexed": tf.get("indexed", False),
                "tracked": True,
            })

    rel_path = strip_root(abs_path, kb_root)

    return {
        "path": rel_path,
        "subdirs": subdirs,
        "files": files,
    }
