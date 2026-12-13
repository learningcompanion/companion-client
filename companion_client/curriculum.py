from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from pydantic import validate_call

from companion_client.model.curriculum import (
    CurriculumCourse,
    CurriculumCourseOffering,
    CurriculumElectiveList,
    CurriculumElectiveOfferings,
    CurriculumExamPlan,
    CurriculumModuleList,
    CurriculumProgramme,
    CurriculumProgrammeList,
    CurriculumProgrammeOfferings,
    CurriculumVariant,
    CurriculumVariantList,
    CurriculumVersion,
    CurriculumVersionList,
)

if TYPE_CHECKING:
    from companion_client.client import CompanionClient

LangOption = Literal["de", "en"] | None
ProgrammeKind = Literal["bachelor", "master", "complementary"] | None


class CurriculumClient:
    """Client for `/v1/curriculum/*` endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    @validate_call
    async def get_programmes(
        self,
        *,
        faculty: str | None = None,
        kind: ProgrammeKind = None,
        min_coverage: int | None = None,
        include_placeholders: bool = False,
        lang: LangOption = None,
    ) -> CurriculumProgrammeList:
        return await self._parent._get_model(
            "/curriculum/programmes",
            CurriculumProgrammeList,
            params={
                "faculty": faculty,
                "kind": kind,
                "min_coverage": min_coverage,
                "include_placeholders": include_placeholders if include_placeholders else None,
                "lang": lang,
            },
        )

    @validate_call
    async def get_programme(
        self, programme: str, *, lang: LangOption = None
    ) -> CurriculumProgramme:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}",
            CurriculumProgramme,
            params={"lang": lang},
        )

    @validate_call
    async def get_versions(
        self, programme: str, *, lang: LangOption = None
    ) -> CurriculumVersionList:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/versions",
            CurriculumVersionList,
            params={"lang": lang},
        )

    @validate_call
    async def get_version(
        self, programme: str, version: str, *, lang: LangOption = None
    ) -> CurriculumVersion:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/versions/{version}",
            CurriculumVersion,
            params={"lang": lang},
        )

    @validate_call
    async def get_variants(
        self, programme: str, version: str, *, lang: LangOption = None
    ) -> CurriculumVariantList:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/versions/{version}/variants",
            CurriculumVariantList,
            params={"lang": lang},
        )

    @validate_call
    async def get_variant(
        self, programme: str, version: str, variant: str, *, lang: LangOption = None
    ) -> CurriculumVariant:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/versions/{version}/variants/{variant}",
            CurriculumVariant,
            params={"lang": lang},
        )

    @validate_call
    async def get_modules(
        self,
        programme: str,
        version: str,
        *,
        variant: str | None = None,
        study_start: str | None = None,
        semester_of_study: int | None = None,
        module_type: str | None = None,
        lang: LangOption = None,
    ) -> CurriculumModuleList:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/versions/{version}/modules",
            CurriculumModuleList,
            params={
                "variant": variant,
                "study_start": study_start,
                "semester_of_study": semester_of_study,
                "type": module_type,
                "lang": lang,
            },
        )

    @validate_call
    async def get_exam_plan(
        self,
        programme: str,
        version: str,
        *,
        variant: str | None = None,
        study_start: str | None = None,
        lang: LangOption = None,
    ) -> CurriculumExamPlan:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/versions/{version}/exam-plan",
            CurriculumExamPlan,
            params={
                "variant": variant,
                "study_start": study_start,
                "lang": lang,
            },
        )

    @validate_call
    async def get_electives(
        self,
        programme: str,
        version: str,
        *,
        variant: str | None = None,
        lang: LangOption = None,
    ) -> CurriculumElectiveList:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/versions/{version}/electives",
            CurriculumElectiveList,
            params={"variant": variant, "lang": lang},
        )

    @validate_call
    async def get_programme_offerings(
        self,
        programme: str,
        semester: str,
        *,
        version: str | None = None,
        variant: str | None = None,
        study_start: str | None = None,
        lang: LangOption = None,
    ) -> CurriculumProgrammeOfferings:
        return await self._parent._get_model(
            f"/curriculum/programmes/{programme}/offerings/{semester}",
            CurriculumProgrammeOfferings,
            params={
                "version": version,
                "variant": variant,
                "study_start": study_start,
                "lang": lang,
            },
        )

    @validate_call
    async def get_course(
        self, code: str, *, lang: LangOption = None
    ) -> CurriculumCourse:
        return await self._parent._get_model(
            f"/curriculum/courses/{code}",
            CurriculumCourse,
            params={"lang": lang},
        )

    @validate_call
    async def get_course_offering(
        self, code: str, semester: str, *, lang: LangOption = None
    ) -> CurriculumCourseOffering:
        return await self._parent._get_model(
            f"/curriculum/courses/{code}/offerings/{semester}",
            CurriculumCourseOffering,
            params={"lang": lang},
        )

    @validate_call
    async def get_elective_offerings(
        self,
        semester: str,
        *,
        programme: str | None = None,
        lang: LangOption = None,
    ) -> CurriculumElectiveOfferings:
        return await self._parent._get_model(
            f"/curriculum/electives/offerings/{semester}",
            CurriculumElectiveOfferings,
            params={"programme": programme, "lang": lang},
        )
