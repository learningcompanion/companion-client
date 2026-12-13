from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from pydantic import validate_call

from companion_client.model.teaching import (
    ExamDateView,
    ExamResult,
    GradeEntry,
    GroupGradeEntry,
    InternshipDocType,
    InternshipNoteField,
    InternshipScope,
    InternshipWorkflowStatus,
    StudentRow,
    StudentStatus,
    TaughtCourseOption,
    TeacherGroupRow,
    ThesisRole,
    ThesisStatus,
)

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


def _drop_none(data: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in data.items() if v is not None}


class TeachingClient:
    """Client for `/v1/teaching/*` instructor endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    # -- Courses, students, groups, grades & exam results ------------------------------

    @validate_call
    async def get_courses(
        self, *, semester: str | None = None
    ) -> Sequence[TaughtCourseOption]:
        return await self._parent._get_model_list(
            "/teaching/courses",
            TaughtCourseOption,
            params={"semester": semester},
        )

    @validate_call
    async def confirm_legacy_cooperation(self, course: str, semester: str) -> None:
        await self._parent._post_no_content(
            f"/teaching/legacy-courses/{course}/{semester}/cooperation"
        )

    @validate_call
    async def get_students(
        self, course: str, semester: str
    ) -> Sequence[StudentRow]:
        return await self._parent._get_model_list(
            f"/teaching/courses/{course}/{semester}/students",
            StudentRow,
        )

    @validate_call
    async def get_student(
        self, course: str, semester: str, iz: str
    ) -> StudentStatus:
        return await self._parent._get_model(
            f"/teaching/courses/{course}/{semester}/students/{iz}",
            StudentStatus,
        )

    @validate_call
    async def set_student_grade(
        self, course: str, semester: str, iz: str, entry: GradeEntry
    ) -> None:
        await self._parent._put_no_content(
            f"/teaching/courses/{course}/{semester}/students/{iz}/grade",
            body=entry.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def get_groups(
        self, course: str, semester: str
    ) -> Sequence[TeacherGroupRow]:
        return await self._parent._get_model_list(
            f"/teaching/courses/{course}/{semester}/groups",
            TeacherGroupRow,
        )

    @validate_call
    async def set_group_grade(
        self, course: str, semester: str, group_uuid: str, entry: GroupGradeEntry
    ) -> None:
        await self._parent._put_no_content(
            f"/teaching/courses/{course}/{semester}/groups/{group_uuid}/grade",
            body=entry.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def get_exam_date(
        self, course: str, semester: str, exam_date_id: int
    ) -> ExamDateView:
        return await self._parent._get_model(
            f"/teaching/courses/{course}/{semester}/exam-dates/{exam_date_id}",
            ExamDateView,
        )

    @validate_call
    async def set_exam_result(
        self, course: str, semester: str, exam_date_id: int, result: ExamResult
    ) -> None:
        await self._parent._put_no_content(
            f"/teaching/courses/{course}/{semester}/exam-dates/{exam_date_id}/result",
            body=result.model_dump(mode="json", exclude_none=True),
        )

    # -- Student & teacher search ------------------------------------------------------

    @validate_call
    async def search_students(self, query: str) -> Any:
        return await self._parent._get_json(
            "/teaching/students/search", params={"query": query}
        )

    @validate_call
    async def search_teachers(self, query: str) -> Any:
        return await self._parent._get_json(
            "/teaching/teachers/search", params={"query": query}
        )

    # -- Internship supervision & document review --------------------------------------

    @validate_call
    async def get_internships(
        self,
        *,
        scope: InternshipScope | None = None,
        semester: str | None = None,
        workflow_status: InternshipWorkflowStatus | None = None,
        to_review_only: bool = False,
        query: str | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/teaching/internships",
            params={
                "scope": scope,
                "semester": semester,
                "workflow_status": workflow_status,
                "to_review_only": True if to_review_only else None,
                "query": query,
            },
        )

    @validate_call
    async def get_internship(self, internship_id: int) -> Any:
        return await self._parent._get_json(f"/teaching/internships/{internship_id}")

    @validate_call
    async def accept_internship_document(
        self, internship_id: int, doc_type: InternshipDocType
    ) -> Any:
        return await self._parent._post_json(
            f"/teaching/internships/{internship_id}/documents/{doc_type}/accept"
        )

    @validate_call
    async def reject_internship_document(
        self, internship_id: int, doc_type: InternshipDocType, message: str
    ) -> Any:
        return await self._parent._post_json(
            f"/teaching/internships/{internship_id}/documents/{doc_type}/reject",
            body={"message": message},
        )

    @validate_call
    async def set_internship_fast_track_deadline(
        self, internship_id: int, fast_track_deadline: str | None
    ) -> Any:
        return await self._parent._put_json(
            f"/teaching/internships/{internship_id}/fast-track-deadline",
            body={"fast_track_deadline": fast_track_deadline},
        )

    @validate_call
    async def set_internship_note(
        self, internship_id: int, field: InternshipNoteField, text: str
    ) -> Any:
        return await self._parent._put_json(
            f"/teaching/internships/{internship_id}/notes/{field}",
            body={"text": text},
        )

    @validate_call
    async def set_internship_workflow_status(
        self, internship_id: int, workflow_status: InternshipWorkflowStatus
    ) -> Any:
        return await self._parent._put_json(
            f"/teaching/internships/{internship_id}/workflow-status",
            body={"workflow_status": workflow_status},
        )

    # -- Thesis supervision ------------------------------------------------------------

    @validate_call
    async def get_theses(
        self,
        *,
        status: ThesisStatus | None = None,
        role: ThesisRole | None = None,
        query: str | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/teaching/theses",
            params={"status": status, "role": role, "query": query},
        )

    @validate_call
    async def create_thesis(
        self,
        student_iz: str,
        programme: str,
        start_date: str,
        *,
        title: str | None = None,
    ) -> Any:
        return await self._parent._post_json(
            "/teaching/theses",
            body=_drop_none(
                {
                    "student_iz": student_iz,
                    "programme": programme,
                    "start_date": start_date,
                    "title": title,
                }
            ),
        )

    @validate_call
    async def get_thesis(self, thesis_id: int) -> Any:
        return await self._parent._get_json(f"/teaching/theses/{thesis_id}")

    @validate_call
    async def update_thesis(
        self,
        thesis_id: int,
        *,
        title: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        colloquium: str | None = None,
        colloquium_location: str | None = None,
        company: str | None = None,
        grade: str | None = None,
        second_advisor_id: str | None = None,
        confidential: bool | None = None,
        confidential_expiry: str | None = None,
        supervisor_notes: str | None = None,
    ) -> Any:
        return await self._parent._patch_json(
            f"/teaching/theses/{thesis_id}",
            body=_drop_none(
                {
                    "title": title,
                    "start_date": start_date,
                    "end_date": end_date,
                    "colloquium": colloquium,
                    "colloquium_location": colloquium_location,
                    "company": company,
                    "grade": grade,
                    "second_advisor_id": second_advisor_id,
                    "confidential": confidential,
                    "confidential_expiry": confidential_expiry,
                    "supervisor_notes": supervisor_notes,
                }
            ),
        )

    @validate_call
    async def set_thesis_checklist_item(
        self, thesis_id: int, task_id: str, done: bool
    ) -> Any:
        return await self._parent._put_json(
            f"/teaching/theses/{thesis_id}/checklist/{task_id}",
            body={"done": done},
        )

    @validate_call
    async def set_thesis_status(
        self, thesis_id: int, status: ThesisStatus
    ) -> Any:
        return await self._parent._put_json(
            f"/teaching/theses/{thesis_id}/status",
            body={"status": status},
        )
