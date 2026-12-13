from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

MatrixMessageFormat = Literal["plain", "markdown"]


class MatrixUserMessage(BaseModel):
    recipient: str
    message: str
    sender: str | None = None


class MatrixUserSearchHit(BaseModel):
    user_id: str
    display_name: str | None = None
    avatar_url: str | None = None
    iz: str | None = None
    title: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class MatrixUserSearchResponse(BaseModel):
    results: list[MatrixUserSearchHit] = Field(default_factory=list)
    limited: bool
