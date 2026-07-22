# ragjson-web

Web UI for [ragjson](https://github.com/kaveila/ragjson) knowledge base management.

Built with **FastAPI** + **React SPA**, connected to ragjson MCP Server via stdio.

## Features

- **Directory Browser** — navigate knowledge base directories, view file status and tracking info
- **File Detail** — view document metadata (MD5, size, embedding model, chunk count, indexed status)
- **Chunk Viewer** — inspect chunk content and embedding status per document
- **Semantic Search** — query the vector database with natural language

## Architecture

```
React SPA (Vite)  ──HTTP──  FastAPI  ──stdio──  rag mcp (MCP Server)
```

- **FastAPI** provides REST API endpoints that proxy to the ragjson MCP Server
- **MCP Client** manages a persistent stdio connection to the ragjson subprocess
- **React SPA** is built by Vite and served as static files by FastAPI

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for Python package management
- [pnpm](https://pnpm.io/) for frontend package management
- ragjson configured with `~/.rag.config`

## Quick Start

```bash
# Install Python dependencies
uv sync --index-url https://pypi.org/simple/

# Install frontend dependencies
cd frontend && pnpm install && cd ..

# Start the server (API + SPA)
uv run python main.py
# → http://127.0.0.1:8000
```

## Development

Run backend and frontend dev servers concurrently:

```bash
# Terminal 1: FastAPI backend
uv run python main.py

# Terminal 2: Vite frontend dev server (proxies /api to FastAPI)
cd frontend && pnpm dev
# → http://localhost:5173
```

## Build for Production

```bash
cd frontend && pnpm build
# Outputs to src/ragjson_web/static/
# FastAPI serves the built SPA automatically
```

## Configuration

Environment variables (prefix `RAGJSON_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `RAGJSON_HOST` | `127.0.0.1` | Server bind host |
| `RAGJSON_PORT` | `8000` | Server port |
| `RAGJSON_DEBUG` | `false` | Debug mode |
| `RAGJSON_KB_ROOT` | `/root/ragjson-data/data/` | Knowledge base root directory |
| `RAGJSON_MCP_COMMAND` | `rag` | MCP server command |
| `RAGJSON_MCP_TIMEOUT` | `30` | MCP operation timeout (seconds) |
| `RAGJSON_LOG_LEVEL` | `INFO` | Logging level |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/directory/{path}` | Browse directory |
| `GET` | `/api/file/{name}` | File metadata |
| `GET` | `/api/chunks/{name}` | Chunk details |
| `POST` | `/api/query` | Semantic search |
| `GET` | `/api/health` | Health check |

## License

MIT
