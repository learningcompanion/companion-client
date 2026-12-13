from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

FsMaterialType = Literal[
    "slides",
    "lecture_notes",
    "example",
    "exercise",
    "solution",
    "recording",
    "transcript",
    "extravideo",
    "extrabook",
    "extraarticle",
    "board",
    "learning_video",
    "user_notes",
]


class FsEntry(BaseModel):
    name: str
    path: str
    is_dir: bool
    modified: str | None = None
    size: int | None = None
    content_type: str | None = None
    writable: bool = False
    content_sha: str | None = None
    supports_history: bool = False
    supports_copy: bool = False
    is_mount: bool = False
    material_type: FsMaterialType | None = None


class FsRevision(BaseModel):
    ref: str
    message: str | None = None
    author: str | None = None
    date: str | None = None


class FsSearchHit(BaseModel):
    path: str
    name: str
    score: float
    raw_score: float | None = None
    snippet: str | None = None
    title: str | None = None
    source: str = "unknown"
