from __future__ import annotations

from collections.abc import AsyncIterator, Sequence
from typing import TYPE_CHECKING, Any

from httpx import AsyncClient
from httpx_ws import aconnect_ws
from pydantic import validate_call

from companion_client.model.chat import (
    ChatStreamingRequest,
    ChatStreamingResponse,
    GPTResponse,
    UploadFileResponse,
)
from companion_client.model.course_structure import CourseTopic

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


def _api_root(base_url: str) -> str:
    root = str(base_url).rstrip("/")
    if root.endswith("/v1"):
        return root[:-3]
    return root


def _clean_params(params: dict[str, Any]) -> dict[str, Any] | None:
    cleaned = {k: v for k, v in params.items() if v is not None}
    return cleaned or None


class GptClient:
    """Client for `/gpt/v1/*` course chatbot HTTP endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    def _url(self, path: str) -> str:
        return f"{_api_root(str(self._parent.client.base_url))}{path}"

    @validate_call
    async def chat(
        self,
        course: str,
        text: str,
        *,
        semester: str | None = None,
        prompt_id: int | None = None,
        mode: str | None = None,
        req_id: str | None = None,
        thread_id: str | None = None,
        user_id: str | None = None,
        all_messages: bool = True,
        extra: str | None = None,
        streaming: bool = False,
        is_safari: bool = False,
        group: str | None = None,
        lang: str | None = None,
        video_material: str | None = None,
        video_position: float | None = None,
    ) -> GPTResponse:
        params = _clean_params(
            {
                "semester": semester,
                "text": text,
                "prompt_id": prompt_id,
                "mode": mode,
                "req_id": req_id,
                "thread_id": thread_id,
                "user_id": user_id,
                "all_messages": all_messages if not all_messages else None,
                "extra": extra,
                "streaming": True if streaming else None,
                "is_safari": True if is_safari else None,
                "group": group,
                "lang": lang,
                "video_material": video_material,
                "video_position": video_position,
            }
        )
        r = await self._parent.client.post(self._url(f"/gpt/v1/{course}/chat"), params=params)
        r.raise_for_status()
        return GPTResponse.model_validate_json(r.text)

    @validate_call
    async def get_threads(
        self,
        course: str,
        *,
        limit: int = 50,
        thread_id: str | None = None,
        lang: str | None = None,
    ) -> list[dict[str, Any]]:
        params = _clean_params(
            {
                "limit": limit,
                "thread_id": thread_id,
                "lang": lang,
            }
        )
        r = await self._parent.client.get(
            self._url(f"/gpt/v1/{course}/threads"), params=params
        )
        r.raise_for_status()
        return r.json()

    @validate_call
    async def delete_thread(self, course: str, thread_id: str) -> Any:
        r = await self._parent.client.delete(
            self._url(f"/gpt/v1/{course}/threads/{thread_id}")
        )
        r.raise_for_status()
        if not r.content:
            return None
        return r.json()

    @validate_call
    async def upload_file(
        self,
        filename: str,
        content: bytes,
        *,
        content_type: str = "application/octet-stream",
        user_id: str | None = None,
        thread_id: str | None = None,
        req_id: str | None = None,
    ) -> UploadFileResponse:
        data = _clean_params(
            {
                "user_id": user_id,
                "thread_id": thread_id,
                "req_id": req_id,
            }
        )
        r = await self._parent.client.post(
            self._url("/gpt/v1/upload"),
            files={"file": (filename, content, content_type)},
            data=data,
        )
        r.raise_for_status()
        return UploadFileResponse.model_validate_json(r.text)

    @validate_call
    async def get_topic_suggestions(
        self,
        course: str,
        message: str,
    ) -> Sequence[CourseTopic]:
        r = await self._parent.client.post(
            self._url(f"/gpt/v1/{course}/topic-suggestions"),
            json={"message": message},
        )
        r.raise_for_status()
        return [CourseTopic.model_validate(item) for item in r.json()]


class CompanionChatClient:
    """Standalone chat client supporting both legacy WS `/chat/ws` and HTTP `/gpt/v1/*`."""

    def __init__(self, base_url: str, token: str = ""):
        self.base_url = _api_root(base_url)
        self.client = AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {token}"} if token else {},
        )
        self._gpt = GptClient(self)  # type: ignore[arg-type]

    @property
    def gpt(self) -> GptClient:
        return self._gpt

    async def chat(
        self, request: ChatStreamingRequest
    ) -> AsyncIterator[ChatStreamingResponse]:
        async with aconnect_ws(f"{self.base_url}/chat/ws") as ws:
            await ws.send_text(request.model_dump_json())
            while True:
                message = await ws.receive_text()
                rsp = ChatStreamingResponse.model_validate_json(message)
                yield rsp
