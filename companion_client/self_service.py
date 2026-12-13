from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from pydantic import validate_call

from companion_client.model.self_service import (
    DeadlineAccomplishment,
    DeadlineAccomplishmentFeedback,
    ExamDate,
    Student,
    StudentGroup,
    StudentWithGroup,
)

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


def _student_body(student: Student) -> dict[str, Any]:
    return student.model_dump(mode="json", exclude_none=True, exclude={"full_name"})


def _group_body(group: StudentGroup) -> dict[str, Any]:
    return group.model_dump(mode="json", exclude_none=True)


class SelfServiceClient:
    """
    Client for `/v1/all/students*`, `/v1/students/*`, `/v1/groups/*`,
    `/v1/self-service/*`, and `/v1/deadline-accomplishments/*` (bearer token required).
    """

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    # -- Global students (/v1/all/students*) -------------------------------------------

    @validate_call
    async def get_all_students(self) -> Sequence[Student]:
        return await self._parent._get_model_list("/all/students", Student)

    @validate_call
    async def create_student(self, student: Student) -> Any:
        return await self._parent._post_json(
            "/all/students", body=_student_body(student)
        )

    @validate_call
    async def update_student(self, student: Student) -> Any:
        return await self._parent._patch_json(
            "/all/students", body=_student_body(student)
        )

    @validate_call
    async def search_all_students(self, query: str) -> Sequence[Student]:
        return await self._parent._post_model_list(
            "/all/students/search", Student, params={"query": query}
        )

    @validate_call
    async def get_student_by_iz(self, iz: str) -> Student:
        return await self._parent._get_model(f"/all/students/{iz}", Student)

    @validate_call
    async def delete_student_by_iz(self, iz: str) -> Any:
        return await self._parent._delete_json(f"/all/students/{iz}")

    # -- Course students (/v1/students/{course}/{semester}*) ---------------------------

    @validate_call
    async def get_course_students(
        self, course: str, semester: str
    ) -> Sequence[Student]:
        return await self._parent._get_model_list(
            f"/students/{course}/{semester}", Student
        )

    @validate_call
    async def add_course_student(
        self, course: str, semester: str, student: Student
    ) -> bool:
        return bool(
            await self._parent._post_json(
                f"/students/{course}/{semester}", body=_student_body(student)
            )
        )

    @validate_call
    async def get_course_student(
        self, course: str, semester: str, iz: str
    ) -> Student:
        return await self._parent._get_model(
            f"/students/{course}/{semester}/{iz}", Student
        )

    @validate_call
    async def put_course_student(
        self, course: str, semester: str, iz: str, student: Student
    ) -> Any:
        return await self._parent._put_json(
            f"/students/{course}/{semester}/{iz}", body=_student_body(student)
        )

    @validate_call
    async def patch_course_student(
        self, course: str, semester: str, iz: str, student: Student
    ) -> Any:
        return await self._parent._patch_json(
            f"/students/{course}/{semester}/{iz}", body=_student_body(student)
        )

    @validate_call
    async def remove_course_student(
        self, course: str, semester: str, iz: str
    ) -> Any:
        return await self._parent._delete_json(
            f"/students/{course}/{semester}/{iz}"
        )

    @validate_call
    async def get_student_deadline_accomplishments(
        self, course: str, semester: str, iz: str
    ) -> Sequence[DeadlineAccomplishment]:
        return await self._parent._get_model_list(
            f"/students/{course}/{semester}/{iz}/deadline-accomplishments",
            DeadlineAccomplishment,
        )

    @validate_call
    async def submit_student_deadline_accomplishment(
        self,
        course: str,
        semester: str,
        iz: str,
        deadline_id: str,
        *,
        upload_url: str | None = None,
    ) -> DeadlineAccomplishment:
        return await self._parent._put_model(
            f"/students/{course}/{semester}/{iz}/deadline-accomplishments/{deadline_id}",
            DeadlineAccomplishment,
            params={"upload_url": upload_url},
        )

    @validate_call
    async def give_student_deadline_feedback(
        self,
        course: str,
        semester: str,
        iz: str,
        deadline_id: str,
        feedback: DeadlineAccomplishmentFeedback,
    ) -> DeadlineAccomplishment:
        return await self._parent._put_model(
            f"/students/{course}/{semester}/{iz}/deadline-accomplishments/{deadline_id}/feedback",
            DeadlineAccomplishment,
            body=feedback.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def get_student_exam_date(
        self, course: str, semester: str, iz: str
    ) -> ExamDate:
        return await self._parent._get_model(
            f"/students/{course}/{semester}/{iz}/exam-date",
            ExamDate,
        )

    @validate_call
    async def set_student_exam_date(
        self, course: str, semester: str, iz: str, exam_date: ExamDate
    ) -> ExamDate:
        return await self._parent._put_model(
            f"/students/{course}/{semester}/{iz}/exam-date",
            ExamDate,
            body=exam_date.model_dump(mode="json", exclude_none=True),
        )

    # -- Course groups (/v1/groups/{course}/{semester}*) -------------------------------

    @validate_call
    async def get_groups(
        self, course: str, semester: str
    ) -> Sequence[StudentGroup]:
        return await self._parent._get_model_list(
            f"/groups/{course}/{semester}", StudentGroup
        )

    @validate_call
    async def create_group(
        self, course: str, semester: str, group: StudentGroup
    ) -> StudentGroup:
        return await self._parent._post_model(
            f"/groups/{course}/{semester}",
            StudentGroup,
            body=_group_body(group),
        )

    @validate_call
    async def search_groups(
        self, course: str, semester: str, query: str
    ) -> Sequence[StudentGroup]:
        return await self._parent._post_model_list(
            f"/groups/{course}/{semester}/search",
            StudentGroup,
            params={"query": query},
        )

    @validate_call
    async def get_group(
        self, course: str, semester: str, group_id: str
    ) -> StudentGroup:
        return await self._parent._get_model(
            f"/groups/{course}/{semester}/{group_id}", StudentGroup
        )

    @validate_call
    async def update_group(
        self, course: str, semester: str, group_id: str, group: StudentGroup
    ) -> StudentGroup:
        return await self._parent._patch_model(
            f"/groups/{course}/{semester}/{group_id}",
            StudentGroup,
            body=_group_body(group),
        )

    @validate_call
    async def add_student_to_group(
        self, course: str, semester: str, group_id: str, iz: str
    ) -> StudentGroup:
        return await self._parent._put_model(
            f"/groups/{course}/{semester}/{group_id}/students/{iz}",
            StudentGroup,
        )

    @validate_call
    async def remove_student_from_group(
        self, course: str, semester: str, group_id: str, iz: str
    ) -> StudentGroup:
        return await self._parent._delete_model(
            f"/groups/{course}/{semester}/{group_id}/students/{iz}",
            StudentGroup,
        )

    @validate_call
    async def add_group_achievement(
        self, course: str, semester: str, group_id: str, achievement: str
    ) -> StudentGroup:
        return await self._parent._put_model(
            f"/groups/{course}/{semester}/groups/{group_id}/achievement",
            StudentGroup,
            params={"achievement": achievement},
        )

    @validate_call
    async def remove_group_achievement(
        self, course: str, semester: str, group_id: str, achievement: str
    ) -> StudentGroup:
        return await self._parent._delete_model(
            f"/groups/{course}/{semester}/{group_id}/achievement",
            StudentGroup,
            params={"achievement": achievement},
        )

    @validate_call
    async def get_group_deadline_accomplishments(
        self, course: str, semester: str, group_id: str
    ) -> Sequence[DeadlineAccomplishment]:
        return await self._parent._get_model_list(
            f"/groups/{course}/{semester}/{group_id}/deadline-accomplishments",
            DeadlineAccomplishment,
        )

    @validate_call
    async def submit_group_deadline_accomplishment(
        self,
        course: str,
        semester: str,
        group_id: str,
        deadline_id: str,
        *,
        upload_url: str | None = None,
    ) -> DeadlineAccomplishment:
        return await self._parent._put_model(
            f"/groups/{course}/{semester}/{group_id}/deadline-accomplishments/{deadline_id}",
            DeadlineAccomplishment,
            params={"upload_url": upload_url},
        )

    @validate_call
    async def give_group_deadline_feedback(
        self,
        course: str,
        semester: str,
        group_id: str,
        deadline_id: str,
        feedback: DeadlineAccomplishmentFeedback,
    ) -> DeadlineAccomplishment:
        return await self._parent._put_model(
            f"/groups/{course}/{semester}/{group_id}/deadline-accomplishments/{deadline_id}/feedback",
            DeadlineAccomplishment,
            body=feedback.model_dump(mode="json", exclude_none=True),
        )

    # -- Self-service views (/v1/self-service/{course}/{semester}*) --------------------

    @validate_call
    async def get_self_service_groups(
        self, course: str, semester: str
    ) -> Sequence[StudentGroup]:
        return await self._parent._get_model_list(
            f"/self-service/{course}/{semester}/groups", StudentGroup
        )

    @validate_call
    async def get_self_service_group(
        self, course: str, semester: str, group_id: str
    ) -> StudentGroup:
        return await self._parent._get_model(
            f"/self-service/{course}/{semester}/groups/{group_id}", StudentGroup
        )

    @validate_call
    async def find_self_service_students(
        self, course: str, semester: str, first_name: str, last_name: str
    ) -> Sequence[Student]:
        return await self._parent._get_model_list(
            f"/self-service/{course}/{semester}/students",
            Student,
            params={"first_name": first_name, "last_name": last_name},
        )

    @validate_call
    async def get_self_service_student(
        self, course: str, semester: str, iz: str
    ) -> StudentWithGroup:
        return await self._parent._get_model(
            f"/self-service/{course}/{semester}/students/{iz}", StudentWithGroup
        )

    # -- Open deadline accomplishments -------------------------------------------------

    @validate_call
    async def get_open_deadline_accomplishments(
        self, course: str, semester: str
    ) -> Sequence[DeadlineAccomplishment]:
        return await self._parent._get_model_list(
            f"/deadline-accomplishments/{course}/{semester}/open",
            DeadlineAccomplishment,
        )
