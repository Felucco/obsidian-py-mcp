"""HTTP client for the Obsidian Local REST API (community plugin)."""

from __future__ import annotations

import os
import urllib.parse
from typing import Any

import httpx


class Obsidian:
    def __init__(
        self,
        api_key: str,
        *,
        protocol: str | None = None,
        host: str | None = None,
        port: int | None = None,
        verify_ssl: bool = False,
    ) -> None:
        self.api_key = api_key
        raw_protocol = (protocol or os.getenv("OBSIDIAN_PROTOCOL", "https")).lower()
        self.protocol = "http" if raw_protocol == "http" else "https"
        self.host = host or os.getenv("OBSIDIAN_HOST", "127.0.0.1")
        self.port = port if port is not None else int(os.getenv("OBSIDIAN_PORT", "27124"))
        self.verify_ssl = verify_ssl
        timeout = httpx.Timeout(6.0, connect=3.0)
        self._client = httpx.Client(verify=verify_ssl, timeout=timeout)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> Obsidian:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def get_base_url(self) -> str:
        return f"{self.protocol}://{self.host}:{self.port}"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}"}

    def _safe_call(self, fn: Any) -> Any:
        try:
            return fn()
        except httpx.HTTPStatusError as e:
            error_data: dict[str, Any] = {}
            try:
                if e.response.content:
                    error_data = e.response.json()
            except Exception:
                pass
            code = error_data.get("errorCode", -1)
            message = error_data.get("message", " ")
            raise RuntimeError(f"Error {code}: {message}") from e
        except httpx.RequestError as e:
            raise RuntimeError(f"Request failed: {e}") from e

    def list_files_in_vault(self) -> Any:
        url = f"{self.get_base_url()}/vault/"

        def call_fn() -> Any:
            r = self._client.get(url, headers=self._headers())
            r.raise_for_status()
            return r.json()["files"]

        return self._safe_call(call_fn)

    def list_files_in_dir(self, dirpath: str) -> Any:
        url = f"{self.get_base_url()}/vault/{dirpath}/"

        def call_fn() -> Any:
            r = self._client.get(url, headers=self._headers())
            r.raise_for_status()
            return r.json()["files"]

        return self._safe_call(call_fn)

    def get_file_contents(self, filepath: str) -> str:
        url = f"{self.get_base_url()}/vault/{filepath}"

        def call_fn() -> str:
            r = self._client.get(url, headers=self._headers())
            r.raise_for_status()
            return r.text

        return self._safe_call(call_fn)

    def get_batch_file_contents(self, filepaths: list[str]) -> str:
        result: list[str] = []
        for filepath in filepaths:
            try:
                content = self.get_file_contents(filepath)
                result.append(f"# {filepath}\n\n{content}\n\n---\n\n")
            except Exception as e:
                result.append(f"# {filepath}\n\nError reading file: {e!s}\n\n---\n\n")
        return "".join(result)

    def search(self, query: str, context_length: int = 100) -> Any:
        url = f"{self.get_base_url()}/search/simple/"
        params = {"query": query, "contextLength": context_length}

        def call_fn() -> Any:
            r = self._client.post(url, headers=self._headers(), params=params)
            r.raise_for_status()
            return r.json()

        return self._safe_call(call_fn)

    def append_content(self, filepath: str, content: str) -> None:
        url = f"{self.get_base_url()}/vault/{filepath}"

        def call_fn() -> None:
            r = self._client.post(
                url,
                headers=self._headers() | {"Content-Type": "text/markdown"},
                content=content.encode("utf-8"),
            )
            r.raise_for_status()

        self._safe_call(call_fn)

    def patch_content(
        self,
        filepath: str,
        operation: str,
        target_type: str,
        target: str,
        content: str,
    ) -> None:
        url = f"{self.get_base_url()}/vault/{filepath}"
        headers = self._headers() | {
            "Content-Type": "text/markdown",
            "Operation": operation,
            "Target-Type": target_type,
            "Target": urllib.parse.quote(target),
        }

        def call_fn() -> None:
            r = self._client.patch(url, headers=headers, content=content.encode("utf-8"))
            r.raise_for_status()

        self._safe_call(call_fn)

    def put_content(self, filepath: str, content: str) -> None:
        url = f"{self.get_base_url()}/vault/{filepath}"

        def call_fn() -> None:
            r = self._client.put(
                url,
                headers=self._headers() | {"Content-Type": "text/markdown"},
                content=content.encode("utf-8"),
            )
            r.raise_for_status()

        self._safe_call(call_fn)

    def delete_file(self, filepath: str) -> None:
        url = f"{self.get_base_url()}/vault/{filepath}"

        def call_fn() -> None:
            r = self._client.delete(url, headers=self._headers())
            r.raise_for_status()

        self._safe_call(call_fn)

    def search_json(self, query: dict[str, Any]) -> Any:
        url = f"{self.get_base_url()}/search/"
        headers = self._headers() | {"Content-Type": "application/vnd.olrapi.jsonlogic+json"}

        def call_fn() -> Any:
            r = self._client.post(url, headers=headers, json=query)
            r.raise_for_status()
            return r.json()

        return self._safe_call(call_fn)

    def get_periodic_note(self, period: str, note_type: str = "content") -> str:
        url = f"{self.get_base_url()}/periodic/{period}/"

        def call_fn() -> str:
            headers = self._headers()
            if note_type == "metadata":
                headers["Accept"] = "application/vnd.olrapi.note+json"
            r = self._client.get(url, headers=headers)
            r.raise_for_status()
            return r.text

        return self._safe_call(call_fn)

    def get_recent_periodic_notes(
        self,
        period: str,
        limit: int = 5,
        include_content: bool = False,
    ) -> Any:
        url = f"{self.get_base_url()}/periodic/{period}/recent"
        params = {"limit": limit, "includeContent": include_content}

        def call_fn() -> Any:
            r = self._client.get(url, headers=self._headers(), params=params)
            r.raise_for_status()
            return r.json()

        return self._safe_call(call_fn)

    def get_recent_changes(self, limit: int = 10, days: int = 90) -> Any:
        query_lines = [
            "TABLE file.mtime",
            f"WHERE file.mtime >= date(today) - dur({days} days)",
            "SORT file.mtime DESC",
            f"LIMIT {limit}",
        ]
        dql_query = "\n".join(query_lines)
        url = f"{self.get_base_url()}/search/"
        headers = self._headers() | {"Content-Type": "application/vnd.olrapi.dataview.dql+txt"}

        def call_fn() -> Any:
            r = self._client.post(url, headers=headers, content=dql_query.encode("utf-8"))
            r.raise_for_status()
            return r.json()

        return self._safe_call(call_fn)


_client: Obsidian | None = None


def get_obsidian_client() -> Obsidian:
    """Return a shared Obsidian REST client (reads env from process)."""
    global _client
    if _client is None:
        api_key = os.getenv("OBSIDIAN_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OBSIDIAN_API_KEY environment variable required. "
                f"Working directory: {os.getcwd()}"
            )
        _client = Obsidian(api_key=api_key)
    return _client
