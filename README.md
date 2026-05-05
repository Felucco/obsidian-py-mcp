# remote-obsidian

Python MCP server that talks to [Obsidian](https://obsidian.md/) through the [Local REST API](https://github.com/coddingtonbear/obsidian-local-rest-api) community plugin. Tool surface matches [mcp-obsidian](https://github.com/MarkusPfundstein/mcp-obsidian); transport is **Streamable HTTP** ([spec](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports#streamable-http)).

Implementation uses the official SDK’s high-level **`FastMCP`** server (`mcp` package) with stateless Streamable HTTP and JSON responses (`json_response=True`, `stateless_http=True`).

## Prerequisites

1. Obsidian with **Local REST API** enabled and an API key configured.
2. Python 3.11+ and [uv](https://docs.astral.sh/uv/) (recommended).

## Setup

```bash
uv sync
cp .env.example .env
# Edit .env with OBSIDIAN_API_KEY and optional host/port/protocol.
```

## Run

```bash
uv run remote-obsidian
```

Defaults: bind **`MCP_HOST`** / **`MCP_PORT`** (`0.0.0.0` / `8000`). `.env` is loaded from the **project directory** (directory containing `.env` next to `pyproject.toml`), not only from the current shell working directory.

The Streamable HTTP MCP endpoint is **`POST` / `GET`** on **`MCP_HTTP_PATH`** (default **`/`**, so a client URL like `http://127.0.0.1:8000` is correct). Set `MCP_HTTP_PATH=/mcp` if your client is configured with `http://host:port/mcp`.

**404 on `POST /`:** The server was only listening on another path (for example `/mcp`). Either point the client at the path you configured, or set `MCP_HTTP_PATH` to match.

**404 on `/.well-known/oauth-protected-resource`:** Normal when this server has no OAuth resource metadata; clients may probe that URL and can ignore the 404.

**Binding:** `MCP_HOST` / `MCP_PORT` are applied when you start via **`remote-obsidian`** or **`python -m remote_obsidian`** (Uvicorn is started with those values explicitly). If you run **`uvicorn`** yourself, pass **`--host`** / **`--port`** on the command line; they override the listen socket.

Alternative (ASGI; set Uvicorn bind explicitly):

```bash
uv run uvicorn remote_obsidian.server:app --host 0.0.0.0 --port 8000
```

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OBSIDIAN_API_KEY` | — | **Required.** Plugin API key |
| `OBSIDIAN_HOST` | `127.0.0.1` | REST API host |
| `OBSIDIAN_PORT` | `27124` | REST API port |
| `OBSIDIAN_PROTOCOL` | `https` | `http` or `https` |
| `MCP_HOST` | `0.0.0.0` | MCP HTTP server bind host |
| `MCP_PORT` | `8000` | MCP HTTP server port |
| `MCP_HTTP_PATH` | `/` | MCP endpoint path (`/` or `/mcp`, etc.) |

For HTTPS to localhost with a self-signed certificate, the client disables TLS verification by default (`verify_ssl=false`); use `OBSIDIAN_PROTOCOL=http` if you bind the plugin to HTTP instead.

## Tools

Same names as mcp-obsidian: `obsidian_list_files_in_vault`, `obsidian_list_files_in_dir`, `obsidian_get_file_contents`, `obsidian_batch_get_file_contents`, `obsidian_simple_search`, `obsidian_complex_search`, `obsidian_append_content`, `obsidian_patch_content`, `obsidian_put_content`, `obsidian_delete_file`, `obsidian_get_periodic_note`, `obsidian_get_recent_periodic_notes`, `obsidian_get_recent_changes`.

## License

MIT
