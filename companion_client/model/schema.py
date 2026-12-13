from __future__ import annotations

from typing import TYPE_CHECKING, Annotated, Literal

from pydantic import BaseModel, BeforeValidator, Field

from companion_client.model.enum import MaterialType, SlotType

if TYPE_CHECKING:
    from companion_client.model.course_structure import CourseTopic


class SlotTypeDescription(BaseModel):
    """
    Describes types of course instance slots, such as lecture, or workshop.
    In contrast to the SlotType enum, this contains additional metadata
    from the CMS.
    """

    id: Annotated[SlotType, BeforeValidator(lambda v: v.lower() if isinstance(v, str) else v)]
    title_short_de: str
    title_short_en: str
    title_long_en: str
    title_long_de: str
    title_nonpropercourse_short_de: str | None = None
    title_nonpropercourse_short_en: str | None = None
    title_nonpropercourse_long_de: str | None = None
    title_nonpropercourse_long_en: str | None = None
    icon: str | None = None
    color: str | None = None
    sort: int = 0

    def title_long(self, lang: str) -> str:
        return self.title_long_de if lang == "de" else self.title_long_en

    def title_short(self, lang: str) -> str:
        return self.title_short_de if lang == "de" else self.title_short_en

    def title(self, lang: str) -> str:
        return self.title_long(lang)

    def title_nonpropercourse_long(self, lang: str) -> str:
        s = self.title_nonpropercourse_long_de if lang == "de" else self.title_nonpropercourse_long_en
        return s if s is not None else self.title_long(lang)

    def title_nonpropercourse_short(self, lang: str) -> str:
        s = self.title_nonpropercourse_short_de if lang == "de" else self.title_nonpropercourse_short_en
        return s if s is not None else self.title_short(lang)

    def title_nonpropercourse(self, lang: str) -> str:
        return self.title_nonpropercourse_long(lang)


class MaterialTypeDescription(BaseModel):
    """
    Describes material types, such as slides, recordings, boards.
    In contrast to the MaterialType enum, this contains additional metadata
    from the CMS.
    """

    id: int
    material_type: Annotated[
        MaterialType,
        BeforeValidator(lambda v: v.lower() if isinstance(v, str) else v),
        Field(validation_alias="material_type"),
    ]
    material_long_de: str
    material_long_en: str
    material_long_nonpropercourse_de: str | None = None
    material_long_nonpropercourse_en: str | None = None
    slot_specific: bool = False
    icon: str | None = None
    color: str = ""
    is_additional: bool = False

    def title_long(self, lang: str) -> str:
        return self.material_long_de if lang == "de" else self.material_long_en

    def title_long_nonpropercourse(self, lang: str) -> str:
        t = self.material_long_nonpropercourse_de if lang == "de" else self.material_long_nonpropercourse_en
        return t if t is not None else self.title_long(lang)

    def title_short(self, _) -> str:
        return str(self.material_type)

    def title(self, lang: str) -> str:
        return self.title_long(lang)

    def title_nonpropercourse(self, lang: str) -> str:
        return self.title_long_nonpropercourse(lang)


class Question(BaseModel, frozen=True):
    id: int
    uri: str | None = None
    question: str | None = None
    answer_text: str | None = None
    course: str | None = None
    semester: str | None = None
    include_always: bool = False
    public: bool = False
    topic: CourseTopic | None = None


class GPTFunction(BaseModel, frozen=True):
    function_id: str
    description: str | None = None
    background_knowledge: str | None = None
    deferred: bool = False


class Toolset(BaseModel, frozen=True):
    toolset_id: str
    deferred: bool = False
    description: str | None = None
    mcp_url: str | None = None


class PromptFragment(BaseModel, frozen=True):
    id: str
    content: str


class ItemKindDescription(BaseModel, frozen=True):
    kind: str
    icon: str | None = None
    color: str | None = None
    title_short_de: str
    title_short_en: str
    title_long_de: str
    title_long_en: str

    def title_short(self, lang: str) -> str:
        return self.title_short_de if lang == "de" else self.title_short_en

    def title_long(self, lang: str) -> str:
        return self.title_long_de if lang == "de" else self.title_long_en


class PromptTemplateDesc(BaseModel, frozen=True):
    """CMS prompt template returned by ``/v1/prompts`` (auth required)."""

    id: int
    prompt: str
    description: str
    course: str
    active: bool
    show_documents: bool
    show_topics: bool
    show_questions: bool
    is_sticky: bool = False
    export_agent: bool = False
    title: str | None = None
    intent_description: str | None = None
    model: str | None = None
    mode: str | None = None
    temperature: float | None = None
    reasoning_effort: Literal["minimal", "low", "medium", "high"] | None = None
    reasoning_summary: Literal["concise", "detailed"] | None = None
    verbosity: Literal["low", "medium", "high"] | None = None
    functions: list[GPTFunction] = Field(default_factory=list)
    toolsets: list[Toolset] = Field(default_factory=list)
    include_course_functions: bool = True
