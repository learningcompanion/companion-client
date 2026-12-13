from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class CurriculumPerson(BaseModel):
    name: str
    title: str | None = None
    email: str | None = None


class CurriculumContacts(BaseModel):
    dean_of_studies: list[CurriculumPerson] = Field(default_factory=list)
    exam_committee_chair: list[CurriculumPerson] = Field(default_factory=list)
    secretaries: list[CurriculumPerson] = Field(default_factory=list)
    secretary_email: str | None = None
    secretary_room: str | None = None
    internship_coordinators: list[CurriculumPerson] = Field(default_factory=list)
    internship_abroad_coordinators: list[CurriculumPerson] = Field(default_factory=list)
    study_abroad_coordinators: list[CurriculumPerson] = Field(default_factory=list)


class CurriculumGuideline(BaseModel):
    url: str
    title: str
    lang: str | None = None


class CurriculumWpfQuota(BaseModel):
    min_total: int
    min_w: int | None = None
    min_i: int | None = None
    min_w_kernmodule_count: int | None = None
    min_i_kernmodule_count: int | None = None


class CurriculumVariantSummary(BaseModel):
    id: str
    short: str | None = None
    title: str
    kind: Literal["studyVariant", "specialisation", "focus", "language", "studyStart"] | None = None


class CurriculumVariant(CurriculumVariantSummary):
    version: str
    facets: list[str] = Field(default_factory=list)
    regular_semesters: int | None = None
    total_ects: int | None = None
    selection_rule: str | None = None
    wpf_quota: CurriculumWpfQuota | None = None
    semester_shift: int | None = None


class CurriculumVariantList(BaseModel):
    programme: str
    version: str
    variants: list[CurriculumVariant] = Field(default_factory=list)
    study_starts: list[CurriculumVariant] = Field(default_factory=list)


class CurriculumVersionSummary(BaseModel):
    id: str
    number: int | None = None
    label: str
    start_day: str | None = None
    end_day: str | None = None
    has_curriculum: bool = False
    is_default: bool = False
    thesis_months: int | None = None
    wpf_quota: CurriculumWpfQuota | None = None
    variants: list[CurriculumVariantSummary] = Field(default_factory=list)
    study_starts: list[CurriculumVariantSummary] = Field(default_factory=list)


class CurriculumVersion(BaseModel):
    id: str
    number: int | None = None
    label: str
    start_day: str | None = None
    end_day: str | None = None
    has_curriculum: bool = False
    is_default: bool = False
    thesis_months: int | None = None
    wpf_quota: CurriculumWpfQuota | None = None
    regulations_url: str | None = None
    handbook_url: str | None = None
    variants: list[CurriculumVariant] = Field(default_factory=list)
    study_starts: list[CurriculumVariant] = Field(default_factory=list)


class CurriculumVersionList(BaseModel):
    programme: str
    versions: list[CurriculumVersionSummary] = Field(default_factory=list)


class CurriculumProgrammeSummary(BaseModel):
    short: str
    name: str
    kind: Literal["bachelor", "master", "complementary"] | None = None
    faculty: str | None = None
    faculty_name: str | None = None
    degree_programme: bool = False
    coverage_level: int = 0
    timetable_quality: Literal["none", "limited", "full"] = "none"
    display_note: str | None = None
    default_version: str | None = None
    version_ids: list[str] = Field(default_factory=list)


class CurriculumProgramme(CurriculumProgrammeSummary):
    programme_page_url: str | None = None
    thesis_management_url: str | None = None
    internship_management_url: str | None = None
    thesis_guidelines: list[CurriculumGuideline] = Field(default_factory=list)
    contacts: CurriculumContacts = Field(default_factory=CurriculumContacts)
    versions: list[CurriculumVersionSummary] = Field(default_factory=list)


class CurriculumProgrammeList(BaseModel):
    programmes: list[CurriculumProgrammeSummary] = Field(default_factory=list)


class CurriculumExamType(BaseModel):
    id: str
    abbrev: str | None = None
    title: str | None = None


class CurriculumCourseWork(BaseModel):
    id: str
    abbrev: str | None = None
    title: str | None = None


class CurriculumFachpruefung(BaseModel):
    id: str
    title: str | None = None
    grade_weight: float | None = None


class CurriculumOffering(BaseModel):
    id: str
    semester: str | None = None
    teachers: list[CurriculumPerson] = Field(default_factory=list)
    location_mode: Literal["online", "hybrid", "onsite"] | None = None
    exam_date: str | None = None
    exam_from: str | None = None
    exam_until: str | None = None
    midterm_date: str | None = None


class CurriculumCourseListing(BaseModel):
    code: str
    title: str | None = None
    teaser: str | None = None
    ects: int | None = None
    semester_of_study: int | None = None
    elective: bool = False
    exam_types: list[CurriculumExamType] = Field(default_factory=list)
    programmes: list[str] = Field(default_factory=list)
    location_mode: Literal["online", "hybrid", "onsite"] | None = None
    offering: CurriculumOffering | None = None


class CurriculumOfferingGroup(BaseModel):
    semester_of_study: int | None = None
    courses: list[CurriculumCourseListing] = Field(default_factory=list)


class CurriculumProgrammeOfferings(BaseModel):
    programme: str
    coverage_level: int = 0
    version: str | None = None
    variant: str | None = None
    variant_required: bool = False
    variants: list[CurriculumVariantSummary] = Field(default_factory=list)
    study_start: str | None = None
    semester: str
    groups: list[CurriculumOfferingGroup] = Field(default_factory=list)


class CurriculumCourse(BaseModel):
    id: str
    codes: list[str] = Field(default_factory=list)
    title: str | None = None
    short_name: str | None = None
    teaser: str | None = None
    description: str | None = None
    ects: int | None = None
    semester_of_study: int | None = None
    default_language: str | None = None
    exam_types: list[CurriculumExamType] = Field(default_factory=list)
    course_work: list[CurriculumCourseWork] = Field(default_factory=list)
    programmes: list[str] = Field(default_factory=list)
    fachpruefung: CurriculumFachpruefung | None = None
    elective: bool = False
    module_kind: Literal["thesis", "internship"] | None = None
    responsible: CurriculumPerson | None = None
    offerings: list[CurriculumOffering] = Field(default_factory=list)


class CurriculumCourseOffering(BaseModel):
    id: str
    codes: list[str] = Field(default_factory=list)
    title: str | None = None
    short_name: str | None = None
    ects: int | None = None
    semester: str
    offering: CurriculumOffering


class CurriculumElectiveList(BaseModel):
    programme: str
    coverage_level: int = 0
    version: str | None = None
    variant: str | None = None
    variant_required: bool = False
    variants: list[CurriculumVariantSummary] = Field(default_factory=list)
    study_start: str | None = None
    electives: list[CurriculumCourseListing] = Field(default_factory=list)


class CurriculumElectiveOfferings(BaseModel):
    semester: str
    programme: str | None = None
    courses: list[CurriculumCourseListing] = Field(default_factory=list)


class CurriculumExamNode(BaseModel):
    kind: Literal["grundstudium", "hauptstudium", "fachpruefung", "modul", "kurs"]
    id: str
    title: str | None = None
    module_code: str | None = None
    ects: int | None = None
    grade_weight: float | None = None
    semester_of_study: int | None = None
    semester_label: str | None = None
    exam_types: list[CurriculumExamType] = Field(default_factory=list)
    is_slot: bool = False
    attendance_required: bool = False
    attendance_note: str | None = None
    supports: list[str] = Field(default_factory=list)
    offering_id: str | None = None
    offering_semester: str | None = None
    options: list[CurriculumExamNode] = Field(default_factory=list)
    children: list[CurriculumExamNode] = Field(default_factory=list)


class CurriculumExamPlan(BaseModel):
    programme: str
    coverage_level: int = 0
    version: str | None = None
    variant: str | None = None
    variant_required: bool = False
    variants: list[CurriculumVariantSummary] = Field(default_factory=list)
    study_start: str | None = None
    levels: list[CurriculumExamNode] = Field(default_factory=list)
    supplementary: list[CurriculumExamNode] = Field(default_factory=list)


class CurriculumModulePart(BaseModel):
    code: str
    title: str | None = None
    ects: int | None = None


class CurriculumModule(BaseModel):
    code: str
    title: str | None = None
    teaser: str | None = None
    ects: int | None = None
    semester_of_study: int | None = None
    semester_label: str | None = None
    phase: Literal["grundstudium", "hauptstudium"] | None = None
    fachpruefung: CurriculumFachpruefung | None = None
    exam_types: list[CurriculumExamType] = Field(default_factory=list)
    course_work: list[CurriculumCourseWork] = Field(default_factory=list)
    is_slot: bool = False
    options: list[CurriculumModule] = Field(default_factory=list)
    parts: list[CurriculumModulePart] = Field(default_factory=list)
    supplementary: bool = False
    attendance_required: bool = False
    attendance_note: str | None = None
    supports: list[str] = Field(default_factory=list)
    elective: bool = False


class CurriculumModuleList(BaseModel):
    programme: str
    coverage_level: int = 0
    version: str | None = None
    variant: str | None = None
    variant_required: bool = False
    variants: list[CurriculumVariantSummary] = Field(default_factory=list)
    study_start: str | None = None
    modules: list[CurriculumModule] = Field(default_factory=list)


class CurriculumErrorBody(BaseModel):
    code: Literal[
        "unauthorized",
        "not_found",
        "invalid_request",
        "rate_limited",
        "unavailable",
        "bad_request",
        "server_error",
    ]
    message: str
    details: list[dict[str, Any]] | None = None


class CurriculumError(BaseModel):
    error: CurriculumErrorBody
