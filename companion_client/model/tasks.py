from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

from companion_client.model.course_structure import CourseTopic
from companion_client.model.enum import SlotType
from companion_client.model.material import Material
from companion_client.model.schema import ItemKindDescription

AnnotationSource = Literal[
    "deadline",
    "todo",
    "generated_task",
    "exam_registration",
    "re_enrollment",
]
TaskAction = Literal["complete", "open"]


class DateItemKind(StrEnum):
    SLOT = "slot"
    PRESENTATION = "presentation"
    DEADLINE = "deadline"
    THESIS_START = "thesis_start"
    THESIS_COLLOQUIUM = "thesis_colloquium"
    THESIS_SUBMISSION = "thesis_submission"
    INTERNSHIP_DEADLINE = "internship_deadline"
    APPOINTMENT = "appointment"
    EXAM_DATE = "exam_date"
    GROUP_MEETING = "group_meeting"
    TODO = "todo"
    USER_TODO = "user_todo"
    USER_DATE = "user_date"
    GROUP_TODO = "group_todo"
    POLL = "poll"
    EXAM_REGISTRATION = "exam_registration"
    RE_ENROLLMENT = "re_enrollment"
    GENERATED_TASK = "generated_task"


class Achievement(BaseModel):
    id: int | None = None
    code: str | None = None
    title: str | None = None
    icon: str | None = None
    is_milestone: bool | None = None


class CourseInstanceID(BaseModel):
    course: str
    semester: str


class Student(BaseModel):
    iz_id: str
    firstname: str
    lastname: str
    zulip_id: str | None = None
    mattermost_id: str | None = None
    matrix_id: str | None = None
    keycloak_id: str | None = None
    email_primary: str | None = None
    email_secondary: str | None = None
    matriculation_number: str | None = None
    study_programme: str | None = None
    zulip_invited: str | None = None
    course_instances: list[CourseInstanceID] = Field(default_factory=list)
    full_name: str | None = None


class StudentGroup(BaseModel):
    id: int | None = None
    group_uuid: str | None = None
    title: str | None = None
    students: list[Student] = Field(default_factory=list)
    achievements: list[Achievement] = Field(default_factory=list)
    board_link: str | None = None
    folder_link: str | None = None
    repo_link: str | None = None
    scenario: str | None = None
    ai_api_key: str | None = None
    group_chat_id: str | None = None
    join_locked: bool = False
    deadline_reminders: bool = True
    member_notes: str | None = None
    exam_workflow_status: str | None = None
    presentation_slot: int | None = None
    project_materials: list[Material] = Field(default_factory=list)


class AttachmentFileRef(BaseModel):
    workspace: Literal["personal", "course", "group"]
    path: str
    course: str | None = None
    semester: str | None = None
    group_uuid: str | None = None


class TaskAttachment(BaseModel):
    id: str | None = None
    filename: str
    url: str
    fs: AttachmentFileRef | None = None


class TaskAttachmentCreate(BaseModel):
    filename: str
    url: str
    fs: AttachmentFileRef | None = None


class TaskComment(BaseModel):
    id: str | None = None
    text: str
    created_at: str
    updated_at: str
    author_iz: str | None = None
    scope: Literal["private", "group"] = "private"


class TaskCommentCreate(BaseModel):
    text: str
    visible_to_group: bool = False


class TaskCommentUpdate(BaseModel):
    text: str


class TaskAssociation(BaseModel):
    id: str | None = None
    kind: Literal["topic", "journey_item", "material", "user_document"]
    ref_id: str
    label: str | None = None
    scope: Literal["private", "group"] = "private"


class TaskAssociationCreate(BaseModel):
    kind: Literal["topic", "journey_item", "material", "user_document"]
    ref_id: str
    label: str | None = None
    visible_to_group: bool = False


class TaskAnnotation(BaseModel):
    comments: list[TaskComment] = Field(default_factory=list)
    associations: list[TaskAssociation] = Field(default_factory=list)
    attachments: list[TaskAttachment] = Field(default_factory=list)


class TaskItem(BaseModel):
    kind: DateItemKind
    title: str
    start: str | None = None
    end: str | None = None
    all_day: bool = False
    course: str | None = None
    semester: str | None = None
    source_id: str
    local_id: str | None = None
    url: str | None = None
    description: str | None = None
    location: str | None = None
    kind_description: ItemKindDescription | None = None
    color: str | None = None
    type_label: str | None = None
    type_short: str | None = None
    seqno: int | None = None
    place: Literal["online", "hybrid", "in-person"] | None = None
    rooms: list[str] = Field(default_factory=list)
    meeting_url: str | None = None
    organizational_remark: str | None = None
    presentation_groups: list[str] = Field(default_factory=list)
    personal: bool = False
    is_shared: bool = False
    topic: CourseTopic | None = None
    topic_id: str | None = None
    journey_item_id: int | None = None
    materials: list[Material] = Field(default_factory=list)
    mutable: bool = False
    done: bool | None = None
    annotation: TaskAnnotation = Field(default_factory=TaskAnnotation)
    group: StudentGroup | None = None
    assignee_izs: list[str] = Field(default_factory=list)
    file_count: int = 0
    assigned_to_me: bool = False
    estimated_minutes: int | None = None
    task_type: str | None = None
    task_category: str | None = None
    completion_base: str | None = None
    popup_url: str | None = None


class UserTodo(BaseModel):
    id: int
    user_iz: str
    course: str
    semester: str
    title: str
    description: str | None = None
    due: str | None = None
    done: bool = False
    topic_id: str | None = None
    journey_item_id: int | None = None
    file_links: list[TaskAttachment] = Field(default_factory=list)
    created_at: str
    updated_at: str


class UserTodoCreate(BaseModel):
    title: str
    description: str | None = None
    due: str | None = None
    topic_id: str | None = None
    journey_item_id: int | None = None


class UserTodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    due: str | None = None
    done: bool | None = None
    topic_id: str | None = None
    journey_item_id: int | None = None


class GroupTodo(BaseModel):
    id: int
    group_uuid: str
    course: str
    semester: str
    title: str
    description: str | None = None
    due: str | None = None
    done: bool = False
    topic_id: str | None = None
    journey_item_id: int | None = None
    created_by_iz: str
    created_at: str
    updated_at: str
    assignee_izs: list[str] = Field(default_factory=list)
    file_links: list[TaskAttachment] = Field(default_factory=list)


class GroupTodoCreate(BaseModel):
    title: str
    description: str | None = None
    due: str | None = None
    topic_id: str | None = None
    journey_item_id: int | None = None
    assignee_izs: list[str] = Field(default_factory=list)


class GroupTodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    due: str | None = None
    done: bool | None = None
    topic_id: str | None = None
    journey_item_id: int | None = None
    assignee_izs: list[str] | None = None


class UserSlot(BaseModel):
    """Student-created personal or shared slot in a legacy course."""

    id: int
    user_iz: str
    course: str
    semester: str
    title: str
    description: str | None = None
    slot_type: SlotType
    start: str
    end: str
    file_links: list[TaskAttachment] = Field(default_factory=list)
    is_shared: bool = False
    updated_by_iz: str | None = None
    created_at: str
    updated_at: str


class UserSlotCreate(BaseModel):
    title: str
    description: str | None = None
    slot_type: SlotType
    start: str
    end: str | None = None
    is_shared: bool = False


class UserSlotUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    slot_type: SlotType | None = None
    start: str | None = None
    end: str | None = None


class UserDate(BaseModel):
    """Student-created personal date (optionally linked to a legacy course instance)."""

    id: int
    user_iz: str
    title: str
    description: str | None = None
    link: str | None = None
    location: str | None = None
    start: str
    end: str
    course: str | None = None
    semester: str | None = None
    created_at: str
    updated_at: str


class UserDateCreate(BaseModel):
    title: str
    description: str | None = None
    link: str | None = None
    location: str | None = None
    start: str
    end: str | None = None
    course: str | None = None
    semester: str | None = None


class UserDateUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    link: str | None = None
    location: str | None = None
    start: str | None = None
    end: str | None = None
    course: str | None = None
    semester: str | None = None
