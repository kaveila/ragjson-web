"""Path mapping utilities — translate between API relative paths and internal absolute paths."""

from pathlib import Path


def resolve_to_absolute(relative: str, kb_root: str) -> str:
    """Convert a relative path to an absolute path under kb_root.

    Prevents path traversal (e.g., ../../etc/passwd).
    """
    root = Path(kb_root).resolve()
    target = (root / relative).resolve()

    # Ensure the resolved path is still under kb_root
    if not str(target).startswith(str(root)):
        raise ValueError(f"Path traversal detected: {relative}")

    return str(target)


def strip_root(absolute: str, kb_root: str) -> str:
    """Strip the kb_root prefix from an absolute path, returning a relative path.

    If the path doesn't start with kb_root, return it unchanged.
    """
    root = str(Path(kb_root).resolve()).rstrip("/")
    path = str(Path(absolute).resolve()) if absolute.startswith("/") else absolute

    if path.startswith(root + "/"):
        return path[len(root) + 1:]
    if path == root:
        return ""
    return absolute
