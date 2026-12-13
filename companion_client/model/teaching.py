from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from companion_client.model.me import TaughtCourseOption

GradeStatus = Literal[
    "prepared",
    "ready-to-be-graded",
    "preliminary-feedback-ready",
    "preliminary-feedback-sent",
    "graded",
    "grade-feedback-sent",
]
InternshipScope = Literal["supervised", "all"]
InternshipWorkflowStatus = Literal[
    "initial",
    "open",
    "partial",
    "accepted",
    "report-open",
    "completed",
    "entered",
]
InternshipDocType = Literal[
    "contract",
    "plan",
    "transcriptofrecords",
    "report",
    "experience",
    "weekly",
    "reference",
]
InternshipNoteField = Literal["notes", "instructor_notes"]
ThesisStatus = Literal[
    "pre-registered",
    "preparation",
    "registered",
    "submitted",
    "completed",
]
ThesisRole = Literal["first", "second"]


class GradeView(BaseModel):
    value: float | None = None
    status: str | None = None
    feedback: str = ""
    source: Literal["grades", "none"] = "none"
    grade_id: int | None = None


class GradeEntry(BaseModel):
    grade: float | None = None
    status: GradeStatus = "prepared"
    feedback: str | None = None


class GroupGradeEntry(BaseModel):
    grade: float | None = None
    status: GradeStatus = "prepared"


class GroupRef(BaseModel):
    uuid: str
    title: str


class ExamDateView(BaseModel):
    id: int | None = None
    date_time: str
    status: str | None = None
    grade: float | None = None
    feedback: str | None = None
    notes: str | None = None


class ExamResult(BaseModel):
    grade: float | None = None
    feedback: str | None = None


class AccomplishmentProgress(BaseModel):
    reviewed: int = 0
    total: int = 0


class NextMilestone(BaseModel):
    deadline_id: str
    title: str
    short: str = ""


class StudentRow(BaseModel):
    iz: str
    first_name: str
    last_name: str
    grade: GradeView
    group_uuid: str | None = None
    exam_date: str | None = None
    exam_date_id: int | None = None
    exam_status: str | None = None


class StudentStatus(BaseModel):
    iz: str
    first_name: str
    last_name: str
    grade: GradeView
    group: GroupRef | None = None
    exam_date: ExamDateView | None = None


class TeacherGroupRow(BaseModel):
    uuid: str
    id: int | None = None
    title: str
    scenario: str = ""
    member_names: list[str] = Field(default_factory=list)
    achievement_titles: list[str] = Field(default_factory=list)
    accomplishments: AccomplishmentProgress | None = None
    open_reviews: int = 0
    next_milestone: NextMilestone | None = None
    reached_milestone: NextMilestone | None = None
    reached_in_review: bool = False
    presentation_date: str | None = None
    presentation_slot_id: int | None = None
    grade: GradeView | None = None
    exam_status: str | None = None


__all__ = [
    "TaughtCourseOption",
    "GradeStatus",
    "InternshipScope",
    "InternshipWorkflowStatus",
    "InternshipDocType",
    "InternshipNoteField",
    "ThesisStatus",
    "ThesisRole",
    "GradeView",
    "GradeEntry",
    "GroupGradeEntry",
    "GroupRef",
    "ExamDateView",
    "ExamResult",
    "AccomplishmentProgress",
    "NextMilestone",
    "StudentRow",
    "StudentStatus",
    "TeacherGroupRow",
]
