"""MCP server (Streamable HTTP) exposing Obsidian Local REST API tools."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


def _load_dotenv() -> None:
    """Load `.env` from the install/package tree so MCP_* work regardless of cwd."""
    here = Path(__file__).resolve().parent
    for base in [here, *here.parents]:
        env_path = base / ".env"
        if env_path.is_file():
            load_dotenv(env_path)
            return
    load_dotenv()


_load_dotenv()


def _sync_fastmcp_bind_env() -> None:
    """FastMCP `Settings` uses `FASTMCP_*`; mirror `MCP_*` after loading `.env`."""
    if (h := os.getenv("MCP_HOST")) is not None:
        os.environ["FASTMCP_HOST"] = h.strip()
    if (p := os.getenv("MCP_PORT")) is not None:
        os.environ["FASTMCP_PORT"] = p.strip()


_sync_fastmcp_bind_env()

from mcp.server.fastmcp import FastMCP

from remote_obsidian.tools import (
    append_content,
    batch_get_file_contents,
    complex_search,
    delete_file,
    get_file_contents,
    get_periodic_note,
    get_recent_changes,
    get_recent_periodic_notes,
    list_files_in_dir,
    list_files_in_vault,
    patch_content,
    put_content,
    simple_search,
)

def _mcp_bind_host() -> str:
    return os.getenv("MCP_HOST", "0.0.0.0").strip()


def _mcp_port() -> int:
    return int(os.getenv("MCP_PORT", "8000").strip())


def _streamable_http_path() -> str:
    """URL path for MCP (SDK default is /mcp; '/' matches clients that use only the origin)."""
    return os.getenv("MCP_HTTP_PATH", "/")


mcp = FastMCP(
    name="remote-obsidian",
    instructions="Interact with an Obsidian vault via the Local REST API plugin.",
    host=_mcp_bind_host(),
    port=_mcp_port(),
    json_response=True,
    stateless_http=True,
    streamable_http_path=_streamable_http_path(),
)


@mcp.tool(
    name="obsidian_list_files_in_vault",
    description="Lists all files and directories in the root directory of your Obsidian vault.",
)
def obsidian_list_files_in_vault() -> str:
    return list_files_in_vault()


@mcp.tool(
    name="obsidian_list_files_in_dir",
    description=(
        "Lists all files and directories that exist in a specific Obsidian directory."
    ),
)
def obsidian_list_files_in_dir(dirpath: str) -> str:
    return list_files_in_dir(dirpath)


@mcp.tool(
    name="obsidian_get_file_contents",
    description="Return the content of a single file in your vault.",
)
def obsidian_get_file_contents(filepath: str) -> str:
    return get_file_contents(filepath)


@mcp.tool(
    name="obsidian_batch_get_file_contents",
    description=(
        "Return the contents of multiple files in your vault, concatenated with headers."
    ),
)
def obsidian_batch_get_file_contents(filepaths: list[str]) -> str:
    return batch_get_file_contents(filepaths)


@mcp.tool(
    name="obsidian_simple_search",
    description=(
        "Simple search for documents matching a specified text query across all files "
        "in the vault. Use this tool when you want to do a simple text search."
    ),
)
def obsidian_simple_search(query: str, context_length: int = 100) -> str:
    return simple_search(query, context_length)


@mcp.tool(
    name="obsidian_complex_search",
    description="""Complex search for documents using a JsonLogic query.
Supports standard JsonLogic operators plus 'glob' and 'regexp' for pattern matching. Results must be non-falsy.

Use this tool when you want to do a complex search, e.g. for all documents with certain tags etc.
ALWAYS follow query syntax in examples.

Examples
1. Match all markdown files
{"glob": ["*.md", {"var": "path"}]}

2. Match all markdown files with 1221 substring inside them
{
  "and": [
    { "glob": ["*.md", {"var": "path"}] },
    { "regexp": [".*1221.*", {"var": "content"}] }
  ]
}

3. Match all markdown files in Work folder containing name Keaton
{
  "and": [
    { "glob": ["*.md", {"var": "path"}] },
    { "regexp": [".*Work.*", {"var": "path"}] },
    { "regexp": ["Keaton", {"var": "content"}] }
  ]
}
""",
)
def obsidian_complex_search(query: dict[str, object]) -> str:
    return complex_search(dict(query))


@mcp.tool(
    name="obsidian_append_content",
    description="Append content to a new or existing file in the vault.",
)
def obsidian_append_content(filepath: str, content: str) -> str:
    return append_content(filepath, content)


@mcp.tool(
    name="obsidian_patch_content",
    description=(
        "Insert content into an existing note relative to a heading, block reference, "
        "or frontmatter field."
    ),
)
def obsidian_patch_content(
    filepath: str,
    operation: str,
    target_type: str,
    target: str,
    content: str,
) -> str:
    return patch_content(
        filepath,
        operation,  # type: ignore[arg-type]
        target_type,  # type: ignore[arg-type]
        target,
        content,
    )


@mcp.tool(
    name="obsidian_put_content",
    description=(
        "Create a new file in your vault or update the content of an existing one in "
        "your vault."
    ),
)
def obsidian_put_content(filepath: str, content: str) -> str:
    return put_content(filepath, content)


@mcp.tool(
    name="obsidian_delete_file",
    description="Delete a file or directory from the vault.",
)
def obsidian_delete_file(filepath: str, confirm: bool = False) -> str:
    return delete_file(filepath, confirm)


@mcp.tool(
    name="obsidian_get_periodic_note",
    description=(
        "Get current periodic note for the specified period. Parameter 'type' is "
        "'content' or 'metadata'."
    ),
)
def obsidian_get_periodic_note(
    period: str,
    type: str = "content",
) -> str:
    return get_periodic_note(period, type)  # type: ignore[arg-type]


@mcp.tool(
    name="obsidian_get_recent_periodic_notes",
    description="Get most recent periodic notes for the specified period type.",
)
def obsidian_get_recent_periodic_notes(
    period: str,
    limit: int = 5,
    include_content: bool = False,
) -> str:
    return get_recent_periodic_notes(period, limit, include_content)  # type: ignore[arg-type]


@mcp.tool(
    name="obsidian_get_recent_changes",
    description="Get recently modified files in the vault.",
)
def obsidian_get_recent_changes(limit: int = 10, days: int = 90) -> str:
    return get_recent_changes(limit, days)


app = mcp.streamable_http_app()


def main() -> None:
    """Start Uvicorn; listen on ``MCP_HOST`` / ``MCP_PORT`` (not ``FastMCP.run``; SDK settings can ignore kwargs)."""
    _load_dotenv()
    _sync_fastmcp_bind_env()

    import uvicorn

    uvicorn.run(
        app,
        host=_mcp_bind_host(),
        port=_mcp_port(),
        log_level=mcp.settings.log_level.lower(),
    )
