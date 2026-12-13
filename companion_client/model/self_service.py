from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel

from companion_client.model.course_structure import CourseInstance, Deadline
from companion_client.model.tasks import (
    Achievement,
    CourseInstanceID,
    Student,
    StudentGroup,
)

ProgressEvaluation = Literal["excellent", "good", "could_be_improved", "insufficient"]


class ExamStatus(StrEnum):
    BOOKED = "booked"
    PREPARED = "prepared"
    SENT = "sent"
    GRADED = "graded"
    FAILED = "failed"
    FEEDBACK = "feedback"
    ENTERED = "entered"


class ExamDate(BaseModel):
    id: int | None = None
    student: Student | None = None
    courseinstance: CourseInstance | None = None
    date_time: str
    board_link: str | None = None
    folder_link: str | None = None
    notes: str | None = None
    feedback: str | None = None
    grade: float | None = None
    second_chance: bool = False
    status: ExamStatus | None = None
    booking_token: str | None = None


class DeadlineAccomplishment(BaseModel):
    date_created: str | None = None
    date_updated: str | None = None
    id: int | None = None
    deadline: Deadline
    student: Student | None = None
    studentgroup: StudentGroup | None = None
    status: Literal["submitted", "reviewed", "resubmitted"] = "submitted"
    progress_evaluation: ProgressEvaluation | None = None
    feedback: str | None = None
    upload_url: str | None = None
    comment: str | None = None
    submitted_by: str | None = None
    ready_at: str | None = None


class DeadlineAccomplishmentFeedback(BaseModel):
    feedback: str
    progress_evaluation: ProgressEvaluation | None = None


class StudentWithGroup(Student):
    group: StudentGroup


__all__ = [
    "Achievement",
    "CourseInstanceID",
    "Student",
    "StudentGroup",
    "ProgressEvaluation",
    "ExamStatus",
    "ExamDate",
    "DeadlineAccomplishment",
    "DeadlineAccomplishmentFeedback",
    "StudentWithGroup",
]
