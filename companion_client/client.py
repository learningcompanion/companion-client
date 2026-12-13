from datetime import datetime
from typing import Annotated, Any, Literal, Sequence, TypeVar

from httpx import AsyncClient
from pydantic import (
    BaseModel,
    PositiveInt,
    StringConstraints,
    TypeAdapter,
    validate_call,
)

from companion_client.admin import AdminClient
from companion_client.chat_client import GptClient
from companion_client.curriculum import CurriculumClient
from companion_client.fs import FsClient
from companion_client.matrix import MatrixClient
from companion_client.me import MeClient
from companion_client.model.base import (
    CourseType,
    OptionalMultiMaterialType,
    SemesterType,
)
from companion_client.model.course_structure import (
    AddStudentToCourseRequest,
    AddStudentToCourseResult,
    CourseDescription,
    CourseInstance,
    CourseInstanceSlot,
    CourseTopic,
    CreateCourseInstanceSlotMaterialRequest,
    CreateRecordingMaterialRequest,
    CreateSlotRequest,
    Deadline,
    JourneyItemApiNode,
    JourneyItemMaterialsResponse,
    PatchSlotRequest,
    Section,
    SectionOverview,
    TodoWithMaterials,
)
from companion_client.model.group import (
    GroupResult,
    MaterialGroup,
    SlotGroupedMaterials,
)
from companion_client.model.material import Material
from companion_client.model.query import MaterialQuery, SimpleMaterialQuery, SlotQuery
from companion_client.model.schema import (
    ItemKindDescription,
    MaterialTypeDescription,
    PromptFragment,
    PromptTemplateDesc,
    Question,
    SlotTypeDescription,
)
from companion_client.model.similarity_search import DocumentChunk
from companion_client.raumzeit import RaumzeitClient
from companion_client.self_service import SelfServiceClient
from companion_client.study_info import StudyInfoClient
from companion_client.tasks import TasksClient
from companion_client.teaching import TeachingClient

type PARAMS = dict[str, str | int | bool | Sequence[str | int] | None]


def _clean_params(params: PARAMS | None) -> PARAMS | None:
    if not params:
        return None
    cleaned = {k: v for k, v in params.items() if v is not None and v != ""}
    return cleaned or None


def _query_params(model: BaseModel) -> PARAMS:
    """Serialize a query model for httpx, dropping nulls."""
    return {
        k: v
        for k, v in model.model_dump(mode="json", exclude_none=True).items()
        if v is not None and v != ""
    }


def _slot_query_params(q: SlotQuery) -> PARAMS:
    """Serialize ``SlotQuery`` to the query parameter names expected by ``GET /v1/slots/...``."""
    raw = _query_params(q)
    params: PARAMS = {}
    if "group" in raw:
        params["group"] = raw["group"]
    if "start_date" in raw:
        params["start"] = raw["start_date"]
    if "end_date" in raw:
        params["end"] = raw["end_date"]
    if "slot_type" in raw:
        params["slot"] = raw["slot_type"]
    if "limit" in raw:
        params["limit"] = raw["limit"]
    return params


def _material_query_params(q: MaterialQuery) -> PARAMS:
    """Serialize ``MaterialQuery`` to the query parameter names expected by ``GET /v1/materials``."""
    raw = _query_params(q)
    params: PARAMS = {}
    rename = {
        "start_date": "start",
        "end_date": "end",
        "slot_type": "slot",
    }
    allowed = {
        "course",
        "semester",
        "material_type",
        "group",
        "seqno",
        "topic",
        "limit",
        "slot_specific",
        "aggregate",
        "textual_query",
        "start_date",
        "end_date",
        "slot_type",
    }
    for key, value in raw.items():
        if key in allowed:
            params[rename.get(key, key)] = value
    return params


def _grouped_query_params(
    q: SimpleMaterialQuery, *, include_slot_filters: bool = False
) -> PARAMS:
    """Serialize ``SimpleMaterialQuery`` to the query parameter names expected by ``GET /v1/grouped/...``."""
    raw = _query_params(q)
    params: PARAMS = {}
    if q.material_type is not None:
        if isinstance(q.material_type, MaterialTypeDescription):
            params["material_type"] = str(q.material_type.material_type)
        else:
            params["material_type"] = str(q.material_type)
    for key in ("group", "seqno", "topic", "limit", "textual_query", "lang"):
        if key in raw:
            params[key] = raw[key]
    if q.aggregate:
        params["aggregate"] = True
    if include_slot_filters:
        if "start_date" in raw:
            params["start"] = raw["start_date"]
        if "end_date" in raw:
            params["end"] = raw["end_date"]
        if "slot_specific" in raw:
            params["slot_specific"] = raw["slot_specific"]
        if "recent" in raw:
            params["recent"] = raw["recent"]
    return params


def date_to_str(date: Any) -> str | None:
    return date.to_iso8601_string() if date else None


def serialize(value: Any) -> str | None:
    return str(value) if value else None


def _iso_dt(value: datetime | str | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return value.isoformat()


def _material_search_body(q: MaterialQuery) -> dict[str, Any]:
    """Serialize ``MaterialQuery`` to the ``MaterialSlotPeriodRequestExtended`` body for ``POST /v1/materials``."""
    raw = q.model_dump(mode="json", exclude_none=True)
    rename = {
        "start_date": "start",
        "end_date": "end",
        "slot_type": "slot",
        "material_type": "material",
    }
    return {rename.get(k, k): v for k, v in raw.items() if v != ""}


class CompanionClient:
    def __init__(self, base_url: str, token: str = "", *, timeout: float | None = 30.0):
        self.client = AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {token}"} if token else {},
            timeout=timeout,
        )
        self._curriculum = CurriculumClient(self)
        self._study_info = StudyInfoClient(self)
        self._raumzeit = RaumzeitClient(self)
        self._me = MeClient(self)
        self._teaching = TeachingClient(self)
        self._tasks = TasksClient(self)
        self._gpt = GptClient(self)
        self._admin = AdminClient(self)
        self._self_service = SelfServiceClient(self)
        self._matrix = MatrixClient(self)
        self._fs = FsClient(self)

    @property
    def curriculum(self) -> CurriculumClient:
        return self._curriculum

    @property
    def study_info(self) -> StudyInfoClient:
        return self._study_info

    @property
    def raumzeit(self) -> RaumzeitClient:
        return self._raumzeit

    @property
    def me(self) -> MeClient:
        return self._me

    @property
    def teaching(self) -> TeachingClient:
        return self._teaching

    @property
    def tasks(self) -> TasksClient:
        return self._tasks

    @property
    def gpt(self) -> GptClient:
        return self._gpt

    @property
    def admin(self) -> AdminClient:
        return self._admin

    @property
    def self_service(self) -> SelfServiceClient:
        return self._self_service

    @property
    def matrix(self) -> MatrixClient:
        return self._matrix

    @property
    def fs(self) -> FsClient:
        return self._fs

    async def _get(self, path: str, params: PARAMS | None = None) -> str:
        r = await self.client.get(path, params=_clean_params(params))
        r.raise_for_status()
        return r.text

    async def _get_json(self, path: str, params: PARAMS | None = None) -> Any:
        r = await self.client.get(path, params=_clean_params(params))
        r.raise_for_status()
        return r.json()

    async def _get_json_list(
        self, path: str, params: PARAMS | None = None
    ) -> list[dict[str, Any] | list]:
        r = await self.client.get(path, params=_clean_params(params))
        r.raise_for_status()
        return TypeAdapter(list).validate_json(r.text)

    T = TypeVar("T", bound=BaseModel)

    async def _get_model(
        self, path: str, model: type[T], params: PARAMS | None = None
    ) -> T:
        return model.model_validate_json(await self._get(path, params=params))

    async def _get_model_list(
        self, path: str, model: type[T], params: PARAMS | None = None
    ) -> Sequence[T]:
        r = await self._get_json_list(path=path, params=params)
        return [model.model_validate(x) for x in r]

    async def _get_ta_list(
        self, path: str, ta: TypeAdapter[T], params: PARAMS | None = None
    ) -> Sequence[T]:
        r = await self._get_json_list(path=path, params=params)
        return [ta.validate_python(s) for s in r]

    async def _post_json(
        self,
        path: str,
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> Any:
        r = await self.client.post(path, json=body, params=_clean_params(params))
        r.raise_for_status()
        return r.json()

    async def _put_json(
        self,
        path: str,
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> Any:
        r = await self.client.put(path, json=body, params=_clean_params(params))
        r.raise_for_status()
        return r.json()

    async def _patch_json(
        self,
        path: str,
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> Any:
        r = await self.client.patch(path, json=body, params=_clean_params(params))
        r.raise_for_status()
        return r.json()

    async def _delete_json(
        self, path: str, params: PARAMS | None = None
    ) -> Any:
        r = await self.client.delete(path, params=_clean_params(params))
        r.raise_for_status()
        if not r.content:
            return None
        return r.json()

    async def _post_model(
        self,
        path: str,
        model: type[T],
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> T:
        r = await self.client.post(path, json=body, params=_clean_params(params))
        r.raise_for_status()
        return model.model_validate_json(r.text)

    async def _put_model(
        self,
        path: str,
        model: type[T],
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> T:
        r = await self.client.put(path, json=body, params=_clean_params(params))
        r.raise_for_status()
        return model.model_validate_json(r.text)

    async def _patch_model(
        self,
        path: str,
        model: type[T],
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> T:
        r = await self.client.patch(path, json=body, params=_clean_params(params))
        r.raise_for_status()
        return model.model_validate_json(r.text)

    async def _post_no_content(
        self,
        path: str,
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> None:
        r = await self.client.post(path, json=body, params=_clean_params(params))
        r.raise_for_status()

    async def _put_no_content(
        self,
        path: str,
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> None:
        r = await self.client.put(path, json=body, params=_clean_params(params))
        r.raise_for_status()

    async def _post_model_list(
        self,
        path: str,
        model: type[T],
        body: dict[str, Any] | None = None,
        params: PARAMS | None = None,
    ) -> Sequence[T]:
        r = await self.client.post(path, json=body, params=_clean_params(params))
        r.raise_for_status()
        items = TypeAdapter(list).validate_json(r.text)
        return [model.model_validate(x) for x in items]

    async def _delete_model(
        self, path: str, model: type[T], params: PARAMS | None = None
    ) -> T:
        r = await self.client.delete(path, params=_clean_params(params))
        r.raise_for_status()
        return model.model_validate_json(r.text)

    async def _delete(self, path: str, params: PARAMS | None = None) -> None:
        r = await self.client.delete(path, params=_clean_params(params))
        r.raise_for_status()

    async def _search_model_list(
        self, path: str, model: type[T], params: PARAMS | None = None
    ) -> Sequence[T]:
        cleaned = _clean_params(params) or {}
        r = await self.client.request("SEARCH", path, data=cleaned)
        r.raise_for_status()
        return [model.model_validate(x) for x in r.json()]

    @validate_call
    async def get_material_types(self) -> Sequence[MaterialTypeDescription]:
        return await self._get_model_list("/materialtypes", MaterialTypeDescription)

    @validate_call
    async def get_slot_types(self) -> Sequence[SlotTypeDescription]:
        return await self._get_model_list("/slottypes", SlotTypeDescription)

    @validate_call
    async def get_semesters(self) -> Sequence[SemesterType]:
        ta = TypeAdapter(SemesterType)
        return await self._get_ta_list("/semesters", ta)

    @validate_call
    async def get_latest_semester(self) -> SemesterType:
        return await self._get("/semesters/latest")

    @validate_call
    async def get_current_semester(self) -> SemesterType:
        return await self._get("/semesters/current")

    @validate_call
    async def get_courses(
        self, *, include_legacy: bool = False
    ) -> Sequence[CourseDescription]:
        return await self._get_model_list(
            "/courses",
            CourseDescription,
            params={"include_legacy": True} if include_legacy else None,
        )

    @validate_call
    async def get_courses_in_semester(
        self, semester: SemesterType, *, include_legacy: bool = False
    ) -> Sequence[CourseInstance]:
        """Return all course instances within ``semester``."""
        return await self._get_model_list(
            f"/courses/{semester}",
            CourseInstance,
            params={"include_legacy": True} if include_legacy else None,
        )

    @validate_call
    async def get_course(
        self, course: CourseType, *, include_legacy: bool = False
    ) -> CourseDescription:
        return await self._get_model(
            f"/course/{course}",
            CourseDescription,
            params={"include_legacy": True} if include_legacy else None,
        )

    @validate_call
    async def get_default_lang(
        self, course: CourseType, semester: SemesterType | None = None
    ) -> str:
        if semester is None:
            return await self._get(f"/lang/{course}")
        return await self._get(f"/lang/{course}/{semester}")

    @validate_call
    async def get_course_instance(
        self,
        course: str,
        semester: str,
        *,
        include_legacy: bool = False,
        latest: bool = False,
    ) -> CourseInstance:
        """
        Fetch a course instance for ``course`` in ``semester``.

        By default (``latest=False``), the API returns 404 when no instance exists
        for ``semester``. Pass ``latest=True`` to fall back to the most recent
        available semester; callers should check ``semester`` on the result.
        Pass ``include_legacy=True`` to include Postgres-backed legacy courses.
        """
        return await self._get_model(
            f"/course/{course}/{semester}",
            CourseInstance,
            params={
                "include_legacy": True if include_legacy else None,
                "latest": True if latest else None,
            },
        )

    @validate_call
    async def get_slot(self, slot_id: int | str) -> CourseInstanceSlot:
        return await self._get_model(f"/slots/{slot_id}", CourseInstanceSlot)

    @validate_call
    async def get_slots(self, q: SlotQuery) -> Sequence[CourseInstanceSlot]:
        return await self._get_slots("", q)

    async def _get_slots(
        self, suffix: str, q: SlotQuery
    ) -> Sequence[CourseInstanceSlot]:
        return await self._get_model_list(
            f"/slots/{q.course}/{q.semester}{suffix}",
            CourseInstanceSlot,
            params=_slot_query_params(q),
        )

    @validate_call
    async def get_recent_slots(self, q: SlotQuery) -> Sequence[CourseInstanceSlot]:
        return await self._get_slots("/latest", q)

    @validate_call
    async def get_upcoming_slots(self, q: SlotQuery) -> Sequence[CourseInstanceSlot]:
        return await self._get_slots("/upcoming", q)

    @validate_call
    async def get_topics(
        self,
        course: str,
        *,
        semester: SemesterType | None = None,
        full: bool = False,
    ) -> Sequence[CourseTopic]:
        """
        Return topics for ``course``.

        ``semester`` scopes extracted topics for legacy courses; omitting it falls back
        to the most recent semester with topics. ``full=True`` includes nested topic
        relations for Companion courses.
        """
        return await self._get_model_list(
            f"/topics/{course}",
            CourseTopic,
            params={
                "semester": semester,
                "full": True if full else None,
            },
        )

    @validate_call
    async def get_materials(self, q: MaterialQuery) -> Sequence[Material]:
        return await self._get_model_list(
            "/materials", Material, params=_material_query_params(q)
        )

    @validate_call
    async def get_material(
        self,
        qid: Annotated[str, StringConstraints(pattern="ci[s]?:.+")] | None = None,
        scope: Literal["ci", "cis"] | None = None,
        m_id: PositiveInt | str | None = None,
    ) -> Material | None:
        if qid:
            mtype, m_id = qid.split(":", 1)  # type: ignore
        else:
            mtype = scope
        return await self._get_model(f"/material/{mtype}/{m_id}", Material)

    @validate_call
    async def get_material_chunks(
        self,
        qid: Annotated[str, StringConstraints(pattern="ci[s]?:.+")] | None = None,
        scope: Literal["ci", "cis"] | None = None,
        m_id: PositiveInt | str | None = None,
    ) -> Sequence[DocumentChunk]:
        if qid:
            mtype, m_id = qid.split(":", 1)  # type: ignore
        else:
            mtype = scope
        return await self._get_model_list(
            f"/material/{mtype}/{m_id}/chunks", DocumentChunk
        )

    @validate_call
    async def get_material_for_courseslot(
        self,
        slot: CourseInstanceSlot | int | str,
        material_type: OptionalMultiMaterialType = None,
    ) -> Sequence[Material]:
        slot_id = slot.id if isinstance(slot, CourseInstanceSlot) else slot
        if material_type is None:
            return await self._get_model_list(path=f"/materials/{slot_id}", model=Material)
        return await self._get_model_list(
            path=f"/materials/{slot_id}/{material_type}", model=Material
        )

    @validate_call
    async def get_grouped_materials_by_topic(
        self, q: SimpleMaterialQuery
    ) -> Sequence[GroupResult]:
        if q.course is None or q.semester is None:
            raise ValueError("course and semester must be provided")
        return await self._get_model_list(
            f"/grouped/by-topic/{q.course}/{q.semester}",
            GroupResult,
            params=_grouped_query_params(q),
        )

    @validate_call
    async def get_grouped_materials_by_section(
        self, q: SimpleMaterialQuery
    ) -> Sequence[GroupResult]:
        if q.course is None or q.semester is None:
            raise ValueError("course and semester must be provided")
        return await self._get_model_list(
            f"/grouped/by-section/{q.course}/{q.semester}",
            GroupResult,
            params=_grouped_query_params(q),
        )

    @validate_call
    async def get_grouped_materials_by_slot(
        self, q: SimpleMaterialQuery
    ) -> SlotGroupedMaterials:
        """
        Materials grouped by course slot.

        Unlike by-topic/by-section, the API returns a pair of mappings
        (card ``MaterialGroup`` per slot, leftover materials per slot), not ``GroupResult``.
        """
        if q.slot_type is None or q.course is None or q.semester is None:
            raise ValueError("slot_type, course, and semester must be provided")
        raw = await self._get_json_list(
            f"/grouped/by-slot/{q.slot_type}/{q.course}/{q.semester}",
            params=_grouped_query_params(q, include_slot_filters=True),
        )
        if len(raw) != 2 or not isinstance(raw[0], dict) or not isinstance(raw[1], dict):
            raise ValueError("Unexpected /grouped/by-slot response shape")
        groups = {
            str(k): MaterialGroup.model_validate(v)
            for k, v in raw[0].items()
            if v is not None
        }
        materials = {
            str(k): [Material.model_validate(m) for m in (v or [])]
            for k, v in raw[1].items()
        }
        return SlotGroupedMaterials(groups=groups, materials=materials)

    @validate_call
    async def get_sections(
        self, course: CourseType, semester: SemesterType
    ) -> Sequence[Section]:
        return await self._get_model_list(f"/sections/{course}/{semester}", Section)

    @validate_call
    async def get_prompts(
        self, course: CourseType | None = None
    ) -> Sequence[PromptTemplateDesc]:
        path = f"/prompts/{course}" if course is not None else "/prompts"
        return await self._get_model_list(path, PromptTemplateDesc)

    @validate_call
    async def get_prompt_fragments(
        self, function_id: str | None = None
    ) -> dict[str, PromptFragment]:
        path = (
            f"/promptfragments/{function_id}"
            if function_id is not None
            else "/promptfragments"
        )
        raw = await self._get_json(path)
        return {str(k): PromptFragment.model_validate(v) for k, v in raw.items()}

    @validate_call
    async def get_feedback_rules(self, model: str) -> str:
        return str(await self._get_json(f"/feedback-rules/{model}"))

    @validate_call
    async def get_material_by_qid(self, material_qid: str) -> Material:
        return await self._get_model(f"/material/{material_qid}", Material)

    @validate_call
    async def search_materials(self, q: MaterialQuery) -> Sequence[Material]:
        """Structured/semantic material search via ``POST /v1/materials``."""
        return await self._post_model_list(
            "/materials", Material, body=_material_search_body(q)
        )

    @validate_call
    async def search_slots(self, q: SlotQuery) -> Sequence[CourseInstanceSlot]:
        """Structured/semantic slot search via ``POST /v1/slots``."""
        return await self._post_model_list(
            "/slots",
            CourseInstanceSlot,
            body=q.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def get_section_overview(
        self,
        course: CourseType,
        semester: SemesterType,
        seqno: int,
        *,
        group: str | None = None,
        aggregate: bool = True,
        lang: str | None = None,
    ) -> SectionOverview:
        return await self._get_model(
            f"/section/overview/{course}/{semester}/{seqno}",
            SectionOverview,
            params={
                "group": group,
                "aggregate": False if not aggregate else None,
                "lang": lang,
            },
        )

    @validate_call
    async def get_deadlines(
        self, course: CourseType, semester: SemesterType | None = None
    ) -> Sequence[Deadline]:
        path = (
            f"/deadlines/{course}/{semester}"
            if semester is not None
            else f"/deadlines/{course}"
        )
        return await self._get_model_list(path, Deadline)

    @validate_call
    async def get_question(self, question_id: int) -> Question:
        return await self._get_model(f"/question/{question_id}", Question)

    @validate_call
    async def get_questions(
        self,
        course: CourseType,
        semester: SemesterType | None = None,
        *,
        semester_independent: bool = True,
        only_published: bool = False,
        textual_query: str | None = None,
        limit: PositiveInt | None = None,
    ) -> Sequence[Question]:
        if semester is None:
            return await self._get_model_list(
                f"/questions/{course}",
                Question,
                params={"only_published": True if only_published else None},
            )
        return await self._get_model_list(
            f"/questions/{course}/{semester}",
            Question,
            params={
                "semester_independent": False if not semester_independent else None,
                "only_published": True if only_published else None,
                "textual_query": textual_query,
                "limit": limit,
            },
        )

    @validate_call
    async def get_item_kinds(self) -> Sequence[ItemKindDescription]:
        return await self._get_model_list("/itemkinds", ItemKindDescription)

    @validate_call
    async def get_journey(
        self,
        course: CourseType,
        semester: SemesterType,
        *,
        start_date: datetime | str | None = None,
        end_date: datetime | str | None = None,
    ) -> Sequence[JourneyItemApiNode]:
        return await self._get_model_list(
            f"/journey/{course}/{semester}",
            JourneyItemApiNode,
            params={
                "start_date": _iso_dt(start_date),
                "end_date": _iso_dt(end_date),
            },
        )

    @validate_call
    async def get_journey_item_materials(
        self,
        course: CourseType,
        semester: SemesterType,
        item_id: int,
        *,
        lang: str | None = None,
    ) -> JourneyItemMaterialsResponse:
        return await self._get_model(
            f"/journey/{course}/{semester}/item/{item_id}/materials",
            JourneyItemMaterialsResponse,
            params={"lang": lang},
        )

    @validate_call
    async def get_journey_topic(
        self,
        course: CourseType,
        semester: SemesterType,
        topic_id: str,
    ) -> JourneyItemApiNode:
        return await self._get_model(
            f"/journey/{course}/{semester}/topic/{topic_id}",
            JourneyItemApiNode,
        )

    @validate_call
    async def get_todos(
        self, course: CourseType, semester: SemesterType
    ) -> Sequence[TodoWithMaterials]:
        return await self._get_model_list(
            f"/todos/{course}/{semester}", TodoWithMaterials
        )

    @validate_call
    async def get_todos_for_slot(
        self, slot_id: int
    ) -> Sequence[TodoWithMaterials]:
        return await self._get_model_list(
            f"/todos/slot/{slot_id}", TodoWithMaterials
        )

    @validate_call
    async def get_todos_for_journey_item(
        self, journey_item_id: int
    ) -> Sequence[TodoWithMaterials]:
        return await self._get_model_list(
            f"/todos/journey-item/{journey_item_id}", TodoWithMaterials
        )

    # -- Enrollment & slot/material ingestion (auth required) --------------------------

    @validate_call
    async def add_student_to_course(
        self,
        course: CourseType,
        semester: SemesterType,
        student: AddStudentToCourseRequest,
    ) -> AddStudentToCourseResult:
        """Enroll a student in a Companion or legacy course instance."""
        return await self._post_model(
            f"/courses/{course}/{semester}/students",
            AddStudentToCourseResult,
            body=student.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def create_slot(
        self,
        course: CourseType,
        slot: CreateSlotRequest,
        *,
        semester: SemesterType | None = None,
    ) -> CourseInstanceSlot:
        path = f"/slots/{course}/{semester}" if semester is not None else f"/slots/{course}"
        return await self._post_model(
            path,
            CourseInstanceSlot,
            body=slot.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def update_slot(
        self,
        course: CourseType,
        slot_id: int,
        patch: PatchSlotRequest,
        *,
        semester: SemesterType | None = None,
    ) -> CourseInstanceSlot:
        path = (
            f"/slots/{course}/{semester}/{slot_id}"
            if semester is not None
            else f"/slots/{course}/{slot_id}"
        )
        return await self._patch_model(
            path,
            CourseInstanceSlot,
            body=patch.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_slot(
        self,
        course: CourseType,
        slot_id: int,
        *,
        semester: SemesterType | None = None,
    ) -> None:
        path = (
            f"/slots/{course}/{semester}/{slot_id}"
            if semester is not None
            else f"/slots/{course}/{slot_id}"
        )
        await self._delete(path)

    @validate_call
    async def add_slot_material(
        self,
        course: CourseType,
        material: CreateCourseInstanceSlotMaterialRequest,
        *,
        semester: SemesterType | None = None,
    ) -> Material:
        path = (
            f"/slots/{course}/{semester}/materials"
            if semester is not None
            else f"/slots/{course}/materials"
        )
        return await self._post_model(
            path,
            Material,
            body=material.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def add_slot_recording(
        self,
        course: CourseType,
        recording: CreateRecordingMaterialRequest,
        *,
        semester: SemesterType | None = None,
    ) -> Material:
        path = (
            f"/slots/{course}/{semester}/materials/recording"
            if semester is not None
            else f"/slots/{course}/materials/recording"
        )
        return await self._post_model(
            path,
            Material,
            body=recording.model_dump(mode="json", exclude_none=True),
        )
