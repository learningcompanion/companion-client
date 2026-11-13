from __future__ import annotations

from collections.abc import Sequence
from typing import Literal

from pydantic import BaseModel, model_validator
from pydantic_extra_types.pendulum_dt import DateTime

from companion_client.model.base import CourseType, OptionalMultiGroupType, SemesterType
from companion_client.model.course_structure import CourseInstanceSlot, CourseTopic, Section
from companion_client.model.schema import MaterialTypeDescription, SlotTypeDescription


class SlideSection(BaseModel, frozen=True):
    start: int
    title: str
    topics: Sequence[str] = []


class CuttingSegment(BaseModel, frozen=True):
    start: str | None = None
    end: str | None = None
    title: str | None = None


class MaterialAdditionalInfo(BaseModel, frozen=True):
    sections: Sequence[SlideSection] | None = None
    cuts: Sequence[CuttingSegment] | None = None


class Material(BaseModel, arbitrary_types_allowed=True, validate_assignment=True):
    id: int | str
    qid: str
    uri: str | None = None

    title: str | None = None
    description: str | None = None

    # API computed display fields (trailing underscore in JSON)
    display_title_: str = ""
    display_title_de: str = ""
    display_title_en: str = ""
    display_title_compact_: str = ""
    display_title_compact_de: str = ""
    display_title_compact_en: str = ""
    display_description_: str = ""
    display_description_de: str = ""
    display_description_en: str = ""

    lang: str | None = None

    material_type: MaterialTypeDescription
    topics: Sequence[CourseTopic] = []
    slot_topics: Sequence[CourseTopic] = []

    seqno: int | None = None
    seqno_padded: str | None = None
    section: Section | None = None
    section_title: str | None = None
    section_title_compact: str | None = None

    spoiler_protect: bool = False
    link_by_topic: bool = False

    course: CourseType | None = None
    course_long: str | None = None
    semester: SemesterType | None = None

    slot: CourseInstanceSlot | None = None
    slot_type: SlotTypeDescription | None = None
    slot_id: int | str | None = None
    slot_title: str | None = None
    slot_description: str | None = None
    start: str | None = None

    groups: OptionalMultiGroupType | None = None

    url: str | None = None
    preview_url: str | None = None
    full_url: str | None = None
    full_direct_url: str | None = None
    full_preview_url: str | None = None
    alt_url_title: str | None = None
    alt_url: str | None = None
    url_pattern: str | None = None

    index_only_url: str | None = None
    index_only_full_url: str | None = None
    no_indexing: bool = False
    reindex_interval: int | None = None
    last_indexed: DateTime | str | None = None
    date_created: DateTime | str | None = None
    date_updated: DateTime | str | None = None
    indexing_status: Literal["pending", "ok", "failed"] | None = None

    indexing_strategy: Literal["standard", "multimodal", "premium"] = "standard"
    split_method: Literal["page", "h1", "h2"] = "page"
    indexing_context_prefix: str | None = None
    ignore_link_check: bool = False

    related: Material | None = None
    additional_data: MaterialAdditionalInfo | None = None
    video_transcript: str | None = None
    video_chapters: str | None = None
    chapter_count: int | None = None
    transcript_url: str | None = None
    video_chapters_full_url: str | None = None
    video_transcript_full_url: str | None = None

    @model_validator(mode="before")
    @classmethod
    def _compat_aliases(cls, data: object) -> object:
        """Accept older client field names used before the 2026 API sync."""
        if not isinstance(data, dict):
            return data
        out = dict(data)
        if "display_title" in out and "display_title_" not in out:
            out["display_title_"] = out.pop("display_title")
        if "display_title_compact" in out and "display_title_compact_" not in out:
            out["display_title_compact_"] = out.pop("display_title_compact")
        if "display_description" in out and "display_description_" not in out:
            out["display_description_"] = out.pop("display_description")
        if "start_date" in out and "start" not in out:
            out["start"] = out.pop("start_date")
        out.pop("end_date", None)
        out.pop("course_instance_title", None)
        out.pop("course_instance_description", None)
        return out

    @property
    def display_title(self) -> str:
        return self.display_title_

    @property
    def display_title_compact(self) -> str:
        return self.display_title_compact_

    @property
    def display_description(self) -> str:
        return self.display_description_

    @property
    def start_date(self) -> str | None:
        """Back-compat alias for ``start``."""
        return self.start

    @property
    def key(self) -> str | None:
        if self.url is None or self.url.startswith("http"):
            return None
        return self.get_relative_url()

    def get_relative_url(self, url: str | None = None) -> str:
        url = url if url is not None else self.url
        return f"{self.course}/{url}" if self.semester is None else f"{self.course}/{self.semester}/{url}"
