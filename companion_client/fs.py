from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from pydantic import validate_call

from companion_client.model.fs import FsEntry, FsRevision, FsSearchHit

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


class FsClient:
    """Client for `/v1/fs/*` virtual course workspace filesystem endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    @validate_call
    async def list(
        self, path: str = "/", *, lang: str | None = None
    ) -> Sequence[FsEntry]:
        return await self._parent._get_model_list(
            "/fs/list",
            FsEntry,
            params={"path": path, "lang": lang},
        )

    @validate_call
    async def stat(self, path: str, *, lang: str | None = None) -> FsEntry:
        return await self._parent._get_model(
            "/fs/stat",
            FsEntry,
            params={"path": path, "lang": lang},
        )

    @validate_call
    async def download(self, path: str, *, lang: str | None = None) -> bytes:
        params = {k: v for k, v in {"path": path, "lang": lang}.items() if v is not None}
        r = await self._parent.client.get("/fs/download", params=params)
        r.raise_for_status()
        return r.content

    @validate_call
    async def write(
        self,
        path: str,
        content: bytes | str,
        *,
        content_type: str | None = None,
        lang: str | None = None,
    ) -> FsEntry:
        raw_bytes = content.encode("utf-8") if isinstance(content, str) else content
        params = {k: v for k, v in {"path": path, "lang": lang}.items() if v is not None}
        headers = {"Content-Type": content_type} if content_type else None
        r = await self._parent.client.put(
            "/fs/write", params=params, content=raw_bytes, headers=headers
        )
        r.raise_for_status()
        return FsEntry.model_validate_json(r.text)

    @validate_call
    async def mkdir(self, path: str, *, lang: str | None = None) -> FsEntry:
        return await self._parent._post_model(
            "/fs/mkdir",
            FsEntry,
            params={"path": path, "lang": lang},
        )

    @validate_call
    async def move(
        self, from_path: str, to_path: str, *, lang: str | None = None
    ) -> FsEntry:
        return await self._parent._post_model(
            "/fs/move",
            FsEntry,
            params={"from_path": from_path, "to_path": to_path, "lang": lang},
        )

    @validate_call
    async def copy(
        self, from_path: str, to_path: str, *, lang: str | None = None
    ) -> FsEntry:
        return await self._parent._post_model(
            "/fs/copy",
            FsEntry,
            params={"from_path": from_path, "to_path": to_path, "lang": lang},
        )

    @validate_call
    async def delete(self, path: str, *, lang: str | None = None) -> Any:
        return await self._parent._delete_json(
            "/fs/delete",
            params={"path": path, "lang": lang},
        )

    @validate_call
    async def history(
        self,
        path: str,
        *,
        limit: int | None = None,
        lang: str | None = None,
    ) -> Sequence[FsRevision]:
        return await self._parent._get_model_list(
            "/fs/history",
            FsRevision,
            params={"path": path, "limit": limit, "lang": lang},
        )

    @validate_call
    async def restore(
        self, path: str, ref: str, *, lang: str | None = None
    ) -> FsEntry:
        return await self._parent._post_model(
            "/fs/restore",
            FsEntry,
            params={"path": path, "ref": ref, "lang": lang},
        )

    @validate_call
    async def semantic_search(
        self,
        q: str,
        *,
        limit: int | None = None,
        lang: str | None = None,
    ) -> Sequence[FsSearchHit]:
        return await self._parent._get_model_list(
            "/fs/semantic-search",
            FsSearchHit,
            params={"q": q, "limit": limit, "lang": lang},
        )
