"""Remote Obsidian MCP server package."""

from __future__ import annotations


def main() -> None:
    """CLI entry point for ``remote-obsidian`` script."""
    from remote_obsidian.server import main as server_main

    server_main()


__all__ = ["main"]
