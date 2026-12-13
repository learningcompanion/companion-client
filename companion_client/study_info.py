from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pydantic import validate_call

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


class StudyInfoClient:
    """Client for `/v1/study-info/*` endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    @validate_call
    async def get_programmes(self) -> Any:
        return await self._parent._get_json("/study-info/programmes")

    @validate_call
    async def get_programme_overview(
        self,
        programme: str,
        *,
        version: str | None = None,
        variant: str | None = None,
    ) -> Any:
        return await self._parent._get_json(
            f"/study-info/programmes/{programme}/overview",
            params={"version": version, "variant": variant},
        )

    @validate_call
    async def get_courses(
        self,
        programme: str,
        semester: str,
        *,
        version: str | None = None,
        variant: str | None = None,
        study_start: str | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/study-info/courses",
            params={
                "programme": programme,
                "semester": semester,
                "version": version,
                "variant": variant,
                "study_start": study_start,
            },
        )

    @validate_call
    async def get_course(self, course_id: str) -> Any:
        return await self._parent._get_json(f"/study-info/courses/{course_id}")

    @validate_call
    async def get_course_instance(self, course_id: str, semester: str) -> Any:
        return await self._parent._get_json(
            f"/study-info/courses/{course_id}/instances/{semester}"
        )

    @validate_call
    async def get_electives(
        self, semester: str, *, programme: str | None = None
    ) -> Any:
        return await self._parent._get_json(
            "/study-info/electives",
            params={"semester": semester, "programme": programme},
        )

    @validate_call
    async def get_wpfs(
        self,
        programme: str,
        *,
        version: str | None = None,
        variant: str | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/study-info/wpfs",
            params={"programme": programme, "version": version, "variant": variant},
        )

    @validate_call
    async def get_exam_plan(
        self,
        programme: str,
        *,
        version: str | None = None,
        variant: str | None = None,
        study_start: str | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/study-info/exam-plan",
            params={
                "programme": programme,
                "version": version,
                "variant": variant,
                "study_start": study_start,
            },
        )

    @validate_call
    async def search_teachers(self, query: str = "") -> Any:
        return await self._parent._get_json(
            "/study-info/teachers/search",
            params={"query": query} if query else None,
        )

    @validate_call
    async def get_teacher_courses(
        self, teacher_id: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._get_json(
            f"/study-info/teachers/{teacher_id}/courses",
            params={"semester": semester},
        )
