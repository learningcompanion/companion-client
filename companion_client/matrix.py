from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import validate_call

from companion_client.model.matrix import (
    MatrixMessageFormat,
    MatrixUserMessage,
    MatrixUserSearchHit,
    MatrixUserSearchResponse,
)

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


class MatrixClient:
    """Client for `/v1/matrix/*` messaging and user directory endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    @validate_call
    async def send_message(
        self,
        target: str,
        text: str,
        *,
        format: MatrixMessageFormat = "plain",
    ) -> dict[str, str]:
        """Send a direct message to ``target`` via the Companion bot account."""
        params: dict[str, str] = {"target": target}
        if format != "plain":
            params["format"] = format
        r = await self._parent.client.post(
            "/matrix/messages",
            params=params,
            content=text.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
        )
        r.raise_for_status()
        return {str(k): str(v) for k, v in r.json().items()}

    @validate_call
    async def send_room_message(
        self,
        room: str,
        text: str,
        *,
        format: MatrixMessageFormat = "plain",
    ) -> dict[str, str]:
        """Post a message to a Matrix ``room`` via the Companion bot account."""
        params: dict[str, str] = {"room": room}
        if format != "plain":
            params["format"] = format
        r = await self._parent.client.post(
            "/matrix/room-messages",
            params=params,
            content=text.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
        )
        r.raise_for_status()
        return {str(k): str(v) for k, v in r.json().items()}

    @validate_call
    async def send_user_message(
        self,
        recipient: str,
        message: str,
        *,
        sender: str | None = None,
    ) -> dict[str, str]:
        """Send a Markdown direct message to ``recipient`` (IZ), optionally from ``sender``."""
        payload = MatrixUserMessage(
            recipient=recipient, message=message, sender=sender
        )
        raw = await self._parent._post_json(
            "/matrix/user-messages",
            body=payload.model_dump(mode="json", exclude_none=True),
        )
        return {str(k): str(v) for k, v in raw.items()}

    @validate_call
    async def search_users(
        self, q: str, *, limit: int | None = None
    ) -> MatrixUserSearchResponse:
        return await self._parent._get_model(
            "/matrix/users",
            MatrixUserSearchResponse,
            params={"q": q, "limit": limit},
        )

    @validate_call
    async def get_user(self, user: str) -> MatrixUserSearchHit:
        return await self._parent._get_model(
            f"/matrix/users/{user}", MatrixUserSearchHit
        )
