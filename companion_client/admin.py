from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import validate_call

from companion_client.model.admin import (
    CourseStats,
    GroupedUsageSums,
    ImportRaumzeitResult,
    MaterialStats,
    ResourceMetrics,
    UsageSums,
)
from companion_client.model.material import Material
from companion_client.model.similarity_search import DocumentChunk

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


def _iso_dt(value: datetime | str | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return value.isoformat()


class AdminClient:
    """Client for `/v1/admin/*` endpoints."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    @validate_call
    async def get_chunks(
        self, course: str, semester: str, qid: str
    ) -> Sequence[DocumentChunk]:
        return await self._parent._get_model_list(
            f"/admin/chunks/{course}/{semester}/{qid}",
            DocumentChunk,
        )

    @validate_call
    async def get_material_stats(
        self, course: str, semester: str, qid: str
    ) -> MaterialStats:
        return await self._parent._get_model(
            f"/admin/materialstats/{course}/{semester}/{qid}",
            MaterialStats,
        )

    @validate_call
    async def get_course_stats(self, course: str, semester: str) -> CourseStats:
        raw = await self._parent._get_json_list(f"/admin/stats/{course}/{semester}")
        if len(raw) != 2 or not isinstance(raw[0], dict) or not isinstance(raw[1], list):
            raise ValueError("Unexpected /admin/stats response shape")
        metrics = {
            str(k): ResourceMetrics.model_validate(v) for k, v in raw[0].items()
        }
        materials = [Material.model_validate(m) for m in raw[1]]
        return CourseStats(metrics=metrics, materials=materials)

    @validate_call
    async def get_llm_usage(
        self,
        *,
        start: datetime | str | None = None,
        end: datetime | str | None = None,
        course: str | None = None,
        semester: str | None = None,
        agent: str | None = None,
        owner_id: str | None = None,
    ) -> dict[str, UsageSums | list[GroupedUsageSums]]:
        raw = await self._parent._get_json(
            "/admin/llm-usage",
            params={
                "start": _iso_dt(start),
                "end": _iso_dt(end),
                "course": course,
                "semester": semester,
                "agent": agent,
                "owner_id": owner_id,
            },
        )
        out: dict[str, UsageSums | list[GroupedUsageSums]] = {}
        for k, v in raw.items():
            if isinstance(v, list):
                out[str(k)] = [GroupedUsageSums.model_validate(item) for item in v]
            else:
                out[str(k)] = UsageSums.model_validate(v)
        return out

    @validate_call
    async def import_raumzeit(
        self, course: str, semester: str
    ) -> ImportRaumzeitResult:
        return await self._parent._post_model(
            f"/admin/import-raumzeit/{course}/{semester}",
            ImportRaumzeitResult,
        )
