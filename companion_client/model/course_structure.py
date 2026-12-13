from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, Literal

from pydantic import BaseModel, Field

from companion_client.model.enum import MaterialType, SlotType
from companion_client.model.schema import GPTFunction, Question, SlotTypeDescription

if TYPE_CHECKING:
    from companion_client.model.group import GroupResult
    from companion_client.model.material import Material

# Re-export for callers that imported GPTFunction from this module.
__all__ = [
    "CourseTopic",
    "Section",
    "CourseInstanceSlot",
    "CreateSlotRequest",
    "PatchSlotRequest",
    "CreateCourseInstanceSlotMaterialRequest",
    "CreateRecordingMaterialRequest",
    "AddStudentToCourseRequest",
    "AddStudentToCourseResult",
    "GPTFunction",
    "TeacherInfo",
    "ContactInfo",
    "GuidelineInfo",
    "UmbrellaPlacement",
    "UmbrellaPartInfo",
    "UmbrellaModuleInfo",
    "CourseBotConfig",
    "CourseDescription",
    "CourseInstance",
    "Deadline",
    "SectionOverview",
    "TopicSlotDeadlineInterval",
    "JourneyItemApiNode",
    "RecordingChapter",
    "JourneyRecordingDetail",
    "JourneySlideEntry",
    "JourneyItemMaterialsResponse",
    "TodoWithMaterials",
]


class CourseTopic(BaseModel):
    id: str
    uri: str | None = None
    title_de: str | None = None
    title_en: str | None = None
    sort_order: int = 999
    description: str | None = None
    summary: str | None = None
    llm_description: str | None = None
    learning_topic: bool = True
    parent_id: str | None = None
    related_ids: Sequence[str] = []
    parent_topic: CourseTopic | None = None
    related_topics: Sequence[CourseTopic] = []
    date_created: str | None = None
    date_updated: str | None = None

    def title_long(self, lang: str) -> str:
        return self.title(lang)

    def title_short(self, lang: str) -> str:
        return self.title(lang)

    def title(self, lang: str) -> str:
        t = self.title_de if lang == "de" else self.title_en
        return t if t is not None else self.id

    def description_for_llm(self) -> str:
        return self.llm_description or self.description or ""


class Section(BaseModel):
    seqno: int
    seqno_padded: str | None = None
    seqno_end: int | None = None
    seqno_end_padded: str | None = None
    seqnos: list[int] | None = None

    seqno_perm: int | None = None
    seqno_perm_end: int | None = None

    title_short_de: str | None = None
    title_short_en: str | None = None
    title_long_de: str | None = None
    title_long_en: str | None = None

    description_de: str | None = None
    description_en: str | None = None

    topics: list[CourseTopic] | None = None


type SectionType = Section | int


class CourseInstanceSlot(BaseModel, arbitrary_types_allowed=True):
    id: int | str
    uri: str | None = None
    course: str
    semester: str
    slot_type: SlotTypeDescription
    start: str | None = None
    end: str | None = None
    title: str | None = None
    description: str | None = None
    organizational_remark: str | None = None
    summary: str | None = None
    short_summary: str | None = None
    groups: Sequence[str] | None = None
    seqno: int | None = None
    topics: Sequence[CourseTopic] | None = None
    default_duration: int = 90
    place: Literal["online", "hybrid", "in-person"] = "online"
    confirmation_status: Literal["tentative", "confirmed"] = "confirmed"
    rooms: Sequence[str] | None = None
    proper_course: bool = True
    date_created: str | None = None
    date_updated: str | None = None


class TeacherInfo(BaseModel):
    id: str
    first_name: str | None = None
    last_name: str | None = None
    title: str | None = None
    email: str | None = None
    alt_email: str | None = None
    matrix_id: str | None = None
    pref_modes: Sequence[str] = Field(default_factory=list)
    role: str | None = None
    departments: Sequence[str] = Field(default_factory=list)
    is_cooperating: bool = False


class ContactInfo(BaseModel):
    name: str
    email: str | None = None
    id: str | None = None


class GuidelineInfo(BaseModel):
    url: str
    titles: dict[str, str] = Field(default_factory=dict)
    lang: str | None = None


class UmbrellaPlacement(BaseModel):
    programme: str
    semester: int


class UmbrellaPartInfo(BaseModel):
    id: str
    title: str | None = None
    ects: int | None = None
    semester: int | None = None
    variants: dict[str, dict[str, str]] = Field(default_factory=dict)


class UmbrellaModuleInfo(BaseModel):
    id: str
    kind: Literal["thesis", "internship"]
    codes: Sequence[str] = Field(default_factory=list)
    title: str | None = None
    ects: int | None = None
    placements: Sequence[UmbrellaPlacement] = Field(default_factory=list)
    programmes: Sequence[str] = Field(default_factory=list)
    description: str | None = None
    ungraded: bool = False
    responsible: TeacherInfo | None = None
    coordinators: Sequence[ContactInfo] = Field(default_factory=list)
    abroad_coordinators: Sequence[ContactInfo] = Field(default_factory=list)
    management_url: str | None = None
    thesis_duration_months: int | None = None
    guidelines: Sequence[GuidelineInfo] = Field(default_factory=list)
    main_parts: Sequence[str] = Field(default_factory=list)
    parts: Sequence[UmbrellaPartInfo] = Field(default_factory=list)
    requires: Sequence[str] = Field(default_factory=list)
    members: Sequence[str] = Field(default_factory=list)
    variant_ids: Sequence[str] = Field(default_factory=list)
    contacts: Sequence[ContactInfo] = Field(default_factory=list)
    variants: dict[str, dict[str, str]] = Field(default_factory=dict)


class CourseBotConfig(BaseModel):
    bot_intro: str | None = ""

    show_topic_suggestions: bool = True
    topic_suggestions_placement: Literal["message", "document_box", "document_box_top", "below_message"] | None = (
        "message"
    )
    max_topic_suggestions: int = 3
    max_topic_suggestions_history: int = 2

    show_question_suggestions: bool = True
    question_chips_placement: Literal["message", "below_message"] | None = "message"
    max_question_suggestions: int = 4
    max_question_suggestions_history: int = 2

    show_thumbs_voting: bool = True
    show_similar_materials: bool = True
    show_sources: bool = True
    in_place_nav: bool = True
    survey_link: str | None = None

    max_sources_raw: int = 10
    max_sources_context: int = 6
    max_sources_display: int = 4
    max_score_sources_context: float = 0
    max_score_sources_display: float = 0
    material_type_weight: float = 0
    history_ttl_minutes: int = 60
    max_history: int = 4
    reranking_strategy: Literal["naive", "cohere", "jina", "decision"] = "naive"

    source_template: str | None = None
    document_group_intro_template: str | None = None
    group_sources: bool = False

    condense_history: bool = False
    check_slot_prompt: bool = True
    rewrite_query: bool = True
    show_thinking: bool = True
    show_reasoning_summary: bool = False
    use_preemptive_rag: bool = True

    mcp_url: str | None = None


class CourseDescription(CourseBotConfig):
    course_short: str
    course_long: str
    default_language: str
    proper_course: bool = False
    cooperating_course: bool = False
    is_active: bool = True
    is_legacy: bool = False

    description: str | None = None
    handbook_description: str | None = None
    icon: str | None = None

    has_slots: bool = True
    has_bot: bool = True
    has_sections: bool = True
    has_topics: bool = True
    has_projects: bool = False
    has_achievements: bool = False
    show_overview: bool = True
    show_qa: bool = False
    require_auth: bool = False

    course_codes: Sequence[str] = []
    elective_study_programmes: Sequence[str] = []
    elective_partitions: Sequence[str] = []
    default_credits: int | None = None
    ilias_course_url: str | None = None
    miro_project_id: str | None = None

    module_kind: Literal["thesis", "internship"] | None = None
    umbrella: UmbrellaModuleInfo | None = None
    variants: dict[str, dict[str, str]] = Field(default_factory=dict)

    exam_miro_template: str | None = None
    exam_zoom_link_full: str | None = None
    exam_zoom_link_half: str | None = None
    exam_nextcloud_folder: str | None = None

    # Deprecated agent fields retained as optional for older payloads / chat models.
    functions: list[GPTFunction] = Field(default_factory=list)
    use_agent: bool = True


class CourseInstance(BaseModel):
    id: int
    course: str
    semester: str
    course_description: CourseDescription

    description: str | None = None
    default_lang: str | None = None
    course_default_lang: str | None = None
    override_lang: str | None = None

    default_duration: int = 90
    oral_exam_duration: int = 30
    complete: bool = False
    is_active: bool = True
    intro: str | None = None
    intro_top: str | None = None

    is_legacy: bool = False
    is_open_for_joining: bool = True
    catalog_status: Literal["full", "cooperating", "other"] = "other"
    catalog_search_text: str = ""
    teacher_name: str | None = None
    exam_date_time: str | None = None
    midterm_date_time: str | None = None
    variants: dict[str, dict[str, str]] = Field(default_factory=dict)

    show_groups: bool = False
    show_group_self_service: bool = False
    chatplatform: Literal["zulip", "mattermost", "Matrix"] | None = "zulip"
    chatplatform_link: str | None = None
    matrix_space_id: str | None = None
    matrix_channel_id: str | None = None

    raumzeit_title: str | None = None
    raumzeit_coursecodes: str | None = None
    is_elective: bool = False
    elective_partitions: Sequence[str] = []
    elective_study_programmes: Sequence[str] = []
    complementary_programmes: Sequence[str] = Field(default_factory=list)
    location_mode: Literal["online", "hybrid", "onsite"] | None = None

    materials_whitelisted: bool = True
    miro_group_template_id: str | None = None
    group_canvas_schema: str | None = None
    study_board_miro_space: str | None = None
    studyprogramme_semester: str | None = None

    enable_ai_api_key_provisioning: bool = False
    enable_on_demand_ai_api_key_provisioning: bool = True
    ai_default_budget: float = 5.0

    teacher_iz: str | None = None
    teacher_zulip_id: int | None = None
    teacher_mattermost_id: str | None = None
    teacher_email: str | None = None
    teacher_first_name: str | None = None
    teacher_last_name: str | None = None

    booking_url: str | None = None
    booking_api_key: str | None = None
    booking_durations: str | None = None
    integrated_booking: bool = False
    room_url: str | None = None
    ilias_course_url: str | None = None
    blog_url: str | None = None
    credits: int | None = None

    exam_type: str | None = None
    online_per_default: bool = True
    exam_period_begin: str | None = None
    exam_period_end: str | None = None
    exam_date: str | None = None
    midterm_date: str | None = None
    lock_student_edits: bool = False
    exam_topic: CourseTopic | None = None
    exam_prep_topic: CourseTopic | None = None
    deadline_workflow_type: Literal["portfolio", "simple"] = "simple"


class Deadline(BaseModel):
    id: str
    semantic_id: str
    date: str | None = None
    exam_relative_days: int | None = None
    title: str
    title_short: str
    description: str | None = ""
    topic: CourseTopic | None = None
    exam_period_begin: str | None = None
    relevant_topics: list[CourseTopic] | None = None
    deadline_workflow_type: Literal["portfolio", "simple"] | None = None
    accomplishment_target: Literal["student", "group"] | None = None


class SectionOverview(BaseModel):
    title: str
    intro: str | None = None
    materials: list[GroupResult] = Field(default_factory=list)
    topics: list[CourseTopic] = Field(default_factory=list)


class TopicSlotDeadlineInterval(BaseModel):
    start_date: str | None = None
    end_date: str | None = None


class JourneyItemApiNode(BaseModel):
    id: int
    sort: int | None = None
    title: str
    learninggoal: str | None = None
    learninggoal_long: str | None = None
    automatic: bool = True
    is_organizational: bool = False
    topic: CourseTopic | None = None
    parent_id: int | None = None
    difficulty: Literal["low", "medium", "high"] | None = None
    interval: TopicSlotDeadlineInterval | None = None
    children: list[JourneyItemApiNode] = Field(default_factory=list)


class RecordingChapter(BaseModel):
    start: str
    title: str
    preview_url: str | None = None


class JourneyRecordingDetail(BaseModel):
    material: Material
    chapters: list[RecordingChapter] | None = None


class JourneySlideEntry(BaseModel):
    material: Material
    display_title: str


class JourneyItemMaterialsResponse(BaseModel):
    slides: list[JourneySlideEntry] = Field(default_factory=list)
    summaries: list[Material] = Field(default_factory=list)
    recordings: list[JourneyRecordingDetail] = Field(default_factory=list)


class TodoWithMaterials(BaseModel):
    id: int
    title: str
    description: str | None = None
    due: str | None = None
    expired_when_due: bool = False
    course: str | None = None
    semester: str | None = None
    journey_item_id: int | None = None
    topic: CourseTopic | None = None
    materials: list[Material] = Field(default_factory=list)


class CreateSlotRequest(BaseModel):
    start: str
    title: str
    slot_type: SlotType | str
    end: str | None = None
    description: str | None = None
    place: Literal["online", "hybrid", "in-person"] | None = "online"
    groups: list[str] | None = None
    topics: list[str] | None = None


class PatchSlotRequest(BaseModel):
    start: str | None = None
    end: str | None = None
    title: str | None = None
    slot_type: SlotType | str | None = None
    description: str | None = None
    place: Literal["online", "hybrid", "in-person"] | None = None
    groups: list[str] | None = None
    topics: list[str] | None = None


class CreateCourseInstanceSlotMaterialRequest(BaseModel):
    slot_id: int
    url: str
    material_type: MaterialType | str = MaterialType.SLIDES
    title: str | None = None
    additional_data: dict[str, Any] | None = None


class CreateRecordingMaterialRequest(BaseModel):
    slot_id: int
    url: str
    transcript_url: str | None = None
    additional_data: dict[str, Any] | None = None
    chapter_count: int | None = None
    title: str | None = None


class AddStudentToCourseRequest(BaseModel):
    iz: str
    first_name: str | None = None
    last_name: str | None = None
    email_primary: str | None = None
    email_secondary: str | None = None
    matriculation_number: str | None = None
    study_programme: str | None = None


class AddStudentToCourseResult(BaseModel):
    iz: str
    course: str
    semester: str
    legacy: bool
    created: bool
    added: bool


Question.model_rebuild(_types_namespace={"CourseTopic": CourseTopic})
