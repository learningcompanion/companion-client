from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class LegacyResultRequest(BaseModel):
    """A result for a legacy course: a numeric grade (1.0-5.0) or passed/failed outcome."""

    mode: Literal["grade", "outcome"] = "grade"
    grade: str = ""
    outcome: Literal["passed", "failed", ""] = ""
    grade_semester: str | None = None


class WpfAssignmentRequest(BaseModel):
    category: Literal["I", "W"]


class TaughtCourseOption(BaseModel):
    course: str
    title: str
    is_legacy: bool
    exam_type: str | None = None


class GroupMember(BaseModel):
    iz: str
    first_name: str
    last_name: str


class GroupView(BaseModel):
    uuid: str
    title: str | None = None
    join_locked: bool
    deadline_reminders: bool
    scenario: str | None = None
    member_notes: str | None = None
    board_link: str | None = None
    folder_link: str | None = None
    repo_link: str | None = None
    presentation_slot: int | None = None
    members: list[GroupMember] = Field(default_factory=list)


class CreateGroupRequest(BaseModel):
    title: str = ""


class JoinGroupRequest(BaseModel):
    uuid: str


class UpdateGroupRequest(BaseModel):
    title: str | None = None
    join_locked: bool | None = None
    members: list[str] | None = None
    scenario: str | None = None
    member_notes: str | None = None
    deadline_reminders: bool | None = None


class GroupMeeting(BaseModel):
    id: int
    group_uuid: str
    course: str
    semester: str
    title: str
    description: str | None = None
    link: str | None = None
    location: str | None = None
    start: str
    end: str
    created_by_iz: str
    created_at: str
    updated_at: str


class GroupMeetingCreate(BaseModel):
    title: str
    description: str | None = None
    link: str | None = None
    location: str | None = None
    start: str
    end: str | None = None


class GroupMeetingUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    link: str | None = None
    location: str | None = None
    start: str | None = None
    end: str | None = None


class MyPresentationBooking(BaseModel):
    slot_id: int
    start: str
    title: str | None = None


class OpenPresentationSlot(BaseModel):
    id: int
    start: str
    title: str | None = None
    remaining_minutes: int


class PresentationSlotRequest(BaseModel):
    slot_id: int
