from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum
from typing import Literal, Self

from pydantic import BaseModel, Field

from companion_client.model.base import CourseType, GroupType
from companion_client.model.course_structure import (
    CourseTopic,
    JourneyItemMaterialsResponse,
    JourneyRecordingDetail,
    JourneySlideEntry,
    Section,
    SectionOverview,
    TodoWithMaterials,
)
from companion_client.model.material import Material
from companion_client.model.schema import SlotTypeDescription


class MaterialGroupType(StrEnum):
    SLOT = "slot"
    EXERCISE = "exercise"


class MaterialGroup(BaseModel):
    title: str
    description: str | None = None
    type: MaterialGroupType = MaterialGroupType.SLOT
    topics: Sequence[CourseTopic] | None = None
    section: Section | None = None
    groups: Sequence[GroupType] = []
    slot_id: int | str | None = None
    slot_starts_in_future: bool = False
    slot_title: str | None = None
    slot_description: str | None = None
    slot_type: SlotTypeDescription | None = None
    start: str | None = None
    icon: str | None = None
    materials: Sequence[Material] = []
    material_label_by_type: bool = True
    more: bool = False
    more_items: Sequence[Material] = []

    @property
    def qids(self) -> Sequence[str]:
        return [m.qid for m in self.materials] + [m.qid for m in self.more_items]

    @property
    def course(self) -> CourseType | None:
        for m in self.materials:
            if m.course is not None:
                return m.course
        for m in self.more_items:
            if m.course is not None:
                return m.course
        return None


MaterialOrGroup = Material | MaterialGroup
MaterialOrGroupList = Sequence[MaterialOrGroup]


class Displayable(BaseModel, frozen=True):
    id: int | str | None = None
    title: str
    description: str | None = None


class GroupResult(Displayable, frozen=True):
    result: MaterialOrGroupList = []
    children: Sequence[Self] = []
    intro: str | None = None
    topics: Sequence[CourseTopic] | None = None
    place: Literal["online", "hybrid", "in-person"] | None = None


class SlotGroupedMaterials(BaseModel):
    """
    Parsed ``GET /v1/grouped/by-slot/{slot_type}/{course}/{semester}`` response.

    The API returns a 2-tuple of mappings keyed by a stringified ``CourseInstanceSlot``.
    Values are the card-style ``MaterialGroup`` per slot and any leftover materials.
    """

    groups: dict[str, MaterialGroup] = Field(default_factory=dict)
    materials: dict[str, list[Material]] = Field(default_factory=dict)


_REBUILD_NS = {"Material": Material, "GroupResult": GroupResult}
SectionOverview.model_rebuild(_types_namespace=_REBUILD_NS)
JourneyRecordingDetail.model_rebuild(_types_namespace=_REBUILD_NS)
JourneySlideEntry.model_rebuild(_types_namespace=_REBUILD_NS)
JourneyItemMaterialsResponse.model_rebuild(_types_namespace=_REBUILD_NS)
TodoWithMaterials.model_rebuild(_types_namespace=_REBUILD_NS)
