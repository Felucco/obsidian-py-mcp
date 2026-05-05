"""Tool implementations that call the Obsidian Local REST API."""

from __future__ import annotations

import json
from typing import Any, Literal

from .obsidian import get_obsidian_client

Period = Literal["daily", "weekly", "monthly", "quarterly", "yearly"]
NoteDataType = Literal["content", "metadata"]
PatchOperation = Literal["append", "prepend", "replace"]
TargetType = Literal["heading", "block", "frontmatter"]


def list_files_in_vault() -> str:
    api = get_obsidian_client()
    files = api.list_files_in_vault()
    return json.dumps(files, indent=2)


def list_files_in_dir(dirpath: str) -> str:
    api = get_obsidian_client()
    files = api.list_files_in_dir(dirpath)
    return json.dumps(files, indent=2)


def get_file_contents(filepath: str) -> str:
    api = get_obsidian_client()
    content = api.get_file_contents(filepath)
    return json.dumps(content, indent=2)


def batch_get_file_contents(filepaths: list[str]) -> str:
    api = get_obsidian_client()
    return api.get_batch_file_contents(filepaths)


def simple_search(query: str, context_length: int = 100) -> str:
    api = get_obsidian_client()
    results = api.search(query, context_length)
    formatted_results: list[dict[str, Any]] = []
    for result in results:
        formatted_matches = []
        for match in result.get("matches", []):
            context = match.get("context", "")
            match_pos = match.get("match", {})
            start = match_pos.get("start", 0)
            end = match_pos.get("end", 0)
            formatted_matches.append(
                {
                    "context": context,
                    "match_position": {"start": start, "end": end},
                }
            )
        formatted_results.append(
            {
                "filename": result.get("filename", ""),
                "score": result.get("score", 0),
                "matches": formatted_matches,
            }
        )
    return json.dumps(formatted_results, indent=2)


def complex_search(query: dict[str, Any]) -> str:
    api = get_obsidian_client()
    results = api.search_json(query)
    return json.dumps(results, indent=2)


def append_content(filepath: str, content: str) -> str:
    api = get_obsidian_client()
    api.append_content(filepath, content)
    return f"Successfully appended content to {filepath}"


def patch_content(
    filepath: str,
    operation: PatchOperation,
    target_type: TargetType,
    target: str,
    content: str,
) -> str:
    api = get_obsidian_client()
    api.patch_content(filepath, operation, target_type, target, content)
    return f"Successfully patched content in {filepath}"


def put_content(filepath: str, content: str) -> str:
    api = get_obsidian_client()
    api.put_content(filepath, content)
    return f"Successfully uploaded content to {filepath}"


def delete_file(filepath: str, confirm: bool = False) -> str:
    if not confirm:
        raise RuntimeError("confirm must be set to true to delete a file")
    api = get_obsidian_client()
    api.delete_file(filepath)
    return f"Successfully deleted {filepath}"


def get_periodic_note(period: Period, type: NoteDataType = "content") -> str:
    api = get_obsidian_client()
    return api.get_periodic_note(period, type)


def get_recent_periodic_notes(
    period: Period,
    limit: int = 5,
    include_content: bool = False,
) -> str:
    api = get_obsidian_client()
    results = api.get_recent_periodic_notes(period, limit, include_content)
    return json.dumps(results, indent=2)


def get_recent_changes(limit: int = 10, days: int = 90) -> str:
    api = get_obsidian_client()
    results = api.get_recent_changes(limit, days)
    return json.dumps(results, indent=2)
