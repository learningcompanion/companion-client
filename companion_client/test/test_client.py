import json
from typing import Any

import httpx
import pendulum
import pytest

from companion_client.chat_client import CompanionChatClient
from companion_client.client import CompanionClient
from companion_client.model.admin import UsageSums
from companion_client.model.course_structure import (
    AddStudentToCourseRequest,
    CourseInstance,
    CreateCourseInstanceSlotMaterialRequest,
    CreateRecordingMaterialRequest,
    CreateSlotRequest,
    PatchSlotRequest,
)
from companion_client.model.curriculum import (
    CurriculumCourse,
    CurriculumCourseOffering,
    CurriculumElectiveList,
    CurriculumElectiveOfferings,
    CurriculumExamPlan,
    CurriculumModuleList,
    CurriculumProgramme,
    CurriculumProgrammeList,
    CurriculumProgrammeOfferings,
    CurriculumVariant,
    CurriculumVariantList,
    CurriculumVersion,
    CurriculumVersionList,
)
from companion_client.model.enum import MaterialType, RecentStrategy, SlotType
from companion_client.model.me import (
    GroupMeetingCreate,
    GroupMeetingUpdate,
    LegacyResultRequest,
    UpdateGroupRequest,
)
from companion_client.model.query import MaterialQuery, SimpleMaterialQuery, SlotQuery
from companion_client.model.raumzeit import LegacyRoomTypeCategory
from companion_client.model.schema import MaterialTypeDescription
from companion_client.model.self_service import (
    DeadlineAccomplishmentFeedback,
    ExamDate,
    ExamStatus,
    Student,
    StudentGroup,
)
from companion_client.model.tasks import (
    DateItemKind,
    GroupTodoCreate,
    GroupTodoUpdate,
    TaskAssociationCreate,
    TaskAttachmentCreate,
    TaskCommentCreate,
    TaskCommentUpdate,
    UserDateCreate,
    UserDateUpdate,
    UserSlotCreate,
    UserSlotUpdate,
    UserTodoCreate,
    UserTodoUpdate,
)
from companion_client.model.teaching import (
    ExamResult,
    GradeEntry,
    GroupGradeEntry,
)

BASE_URL = "https://companion.example/v1"


def _course_instance_payload(
    course: str, semester: str, *, is_legacy: bool = False
) -> dict[str, Any]:
    return {
        "id": 1,
        "course": course,
        "semester": semester,
        "is_legacy": is_legacy,
        "midterm_date": "2025-11-20T14:00:00+01:00" if is_legacy else None,
        "midterm_date_time": "2025-11-20T14:00:00+01:00" if is_legacy else None,
        "complementary_programmes": ["IFS"] if is_legacy else [],
        "group_canvas_schema": "miro-v2",
        "variants": {"de": {"description": "Beschreibung"}},
        "course_description": {
            "course_short": course,
            "course_long": "Modellierung",
            "default_language": "de",
            "is_legacy": is_legacy,
            "module_kind": "internship" if is_legacy else None,
            "variants": {"en": {"course_long": "Modeling"}},
            "umbrella": (
                {
                    "id": "INFBPS",
                    "kind": "internship",
                    "codes": ["INFBPS"],
                    "title": "Praktisches Studiensemester",
                    "ects": 30,
                    "placements": [{"programme": "INFB", "semester": 5}],
                    "responsible": {"id": "prof1", "last_name": "Schmidt"},
                    "contacts": [{"name": "Office", "email": "office@hka.example"}],
                    "guidelines": [{"url": "https://example.org/guide.pdf", "titles": {"de": "Leitfaden"}}],
                    "parts": [{"id": "INFB5PV", "title": "Vorbereitung", "ects": 2, "semester": 5}],
                }
                if is_legacy
                else None
            ),
        },
    }


def _mock_client(handler: Any, *, token: str = "") -> CompanionClient:
    client = CompanionClient(base_url=BASE_URL, token=token)
    client.client = httpx.AsyncClient(
        base_url=BASE_URL,
        headers={"Authorization": f"Bearer {token}"} if token else {},
        transport=httpx.MockTransport(handler),
    )
    return client


# -- Course instance & legacy course catalog -------------------------------------------


@pytest.mark.asyncio
async def test_get_course_instance_default_omits_latest_and_include_legacy():
    seen_requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_requests.append(request)
        return httpx.Response(200, json=_course_instance_payload("MOD", "2025-WS"))

    client = _mock_client(handler)
    try:
        result = await client.get_course_instance("MOD", "2025-WS")
    finally:
        await client.client.aclose()

    assert isinstance(result, CourseInstance)
    assert result.semester == "2025-WS"
    assert len(seen_requests) == 1
    assert seen_requests[0].url.path == "/v1/course/MOD/2025-WS"
    assert "latest" not in seen_requests[0].url.params
    assert "include_legacy" not in seen_requests[0].url.params


@pytest.mark.asyncio
async def test_get_course_instance_latest_false_raises_on_404():
    seen_requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_requests.append(request)
        if request.url.params.get("latest") == "true":
            return httpx.Response(200, json=_course_instance_payload("MOD", "2025-WS"))
        return httpx.Response(404, json={"detail": "Course instance not found"})

    client = _mock_client(handler)
    try:
        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            await client.get_course_instance("MOD", "2099-WS", latest=False)
    finally:
        await client.client.aclose()

    assert exc_info.value.response.status_code == 404
    assert len(seen_requests) == 1
    assert seen_requests[0].url.path == "/v1/course/MOD/2099-WS"
    assert "latest" not in seen_requests[0].url.params


@pytest.mark.asyncio
async def test_get_course_instance_latest_and_include_legacy_with_new_fields():
    seen_requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_requests.append(request)
        if (
            request.url.params.get("latest") == "true"
            and request.url.params.get("include_legacy") == "true"
        ):
            return httpx.Response(
                200, json=_course_instance_payload("IIBB101", "2025-WS", is_legacy=True)
            )
        return httpx.Response(404, json={"detail": "Course instance not found"})

    client = _mock_client(handler)
    try:
        result = await client.get_course_instance(
            "IIBB101", "2099-WS", include_legacy=True, latest=True
        )
    finally:
        await client.client.aclose()

    assert isinstance(result, CourseInstance)
    assert result.semester == "2025-WS"
    assert result.is_legacy is True
    assert result.midterm_date == "2025-11-20T14:00:00+01:00"
    assert result.midterm_date_time == "2025-11-20T14:00:00+01:00"
    assert result.complementary_programmes == ["IFS"]
    assert result.group_canvas_schema == "miro-v2"
    assert result.variants == {"de": {"description": "Beschreibung"}}
    assert result.course_description.module_kind == "internship"
    assert result.course_description.umbrella is not None
    assert result.course_description.umbrella.id == "INFBPS"
    assert result.course_description.umbrella.contacts[0].email == "office@hka.example"
    assert seen_requests[0].url.params.get("include_legacy") == "true"
    assert seen_requests[0].url.params.get("latest") == "true"


@pytest.mark.asyncio
async def test_get_courses_in_semester():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            json=[_course_instance_payload("IIBB101", "2025-WS", is_legacy=True)],
        )

    client = _mock_client(handler)
    try:
        default_res = await client.get_courses_in_semester("2025-WS")
        legacy_res = await client.get_courses_in_semester("2025-WS", include_legacy=True)
    finally:
        await client.client.aclose()

    assert len(default_res) == 1
    assert len(legacy_res) == 1
    assert seen[0].url.path == "/v1/courses/2025-WS"
    assert "include_legacy" not in seen[0].url.params
    assert seen[1].url.path == "/v1/courses/2025-WS"
    assert seen[1].url.params.get("include_legacy") == "true"


@pytest.mark.asyncio
async def test_get_topics_semester_and_full_params():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=[{"id": "t1", "title_de": "Thema 1"}])

    client = _mock_client(handler)
    try:
        await client.get_topics("MOD")
        await client.get_topics("IIBB101", semester="2025-WS")
        await client.get_topics("MOD", full=True)
    finally:
        await client.client.aclose()

    assert seen[0].url.path == "/v1/topics/MOD"
    assert dict(seen[0].url.params) == {}
    assert seen[1].url.path == "/v1/topics/IIBB101"
    assert dict(seen[1].url.params) == {"semester": "2025-WS"}
    assert seen[2].url.path == "/v1/topics/MOD"
    assert dict(seen[2].url.params) == {"full": "true"}


@pytest.mark.asyncio
async def test_get_material_chunks_parses_new_fields():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            json=[
                {
                    "id": "c1",
                    "qid": "ci:external_42",
                    "course": "MOD",
                    "semester": "2025-WS",
                    "content": "chunk text",
                    "fragment": "#page=3",
                    "owner": "u123",
                    "repo": "mod-repo",
                }
            ],
        )

    client = _mock_client(handler)
    try:
        chunks = await client.get_material_chunks("ci:external_42")
    finally:
        await client.client.aclose()

    assert seen[0].url.path == "/v1/material/ci/external_42/chunks"
    assert len(chunks) == 1
    assert chunks[0].fragment == "#page=3"
    assert chunks[0].owner == "u123"
    assert chunks[0].repo == "mod-repo"


# -- Query parameter serialization fixes -----------------------------------------------


@pytest.mark.asyncio
async def test_slot_query_maps_start_end_slot_and_drops_unused():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=[])

    client = _mock_client(handler)
    dt_start = pendulum.datetime(2025, 10, 1, 9, 0, tz="UTC")
    dt_end = pendulum.datetime(2025, 12, 1, 18, 0, tz="UTC")
    try:
        await client.get_slots(
            SlotQuery(
                course="MOD",
                semester="2025-WS",
                group="a",
                start_date=dt_start,
                end_date=dt_end,
                slot_type=SlotType.LECTURE,
                limit=5,
                seqno=2,
                topic="er-modelling",
            )
        )
    finally:
        await client.client.aclose()

    params = dict(seen[0].url.params)
    assert seen[0].url.path == "/v1/slots/MOD/2025-WS"
    assert params["start"] == dt_start.to_iso8601_string()
    assert params["end"] == dt_end.to_iso8601_string()
    assert params["slot"] == "lecture"
    assert params["group"] == "a"
    assert params["limit"] == "5"
    for forbidden in ("start_date", "end_date", "slot_type", "course", "semester", "seqno", "topic"):
        assert forbidden not in params


@pytest.mark.asyncio
async def test_material_query_maps_start_end_slot_and_new_flags():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=[])

    client = _mock_client(handler)
    dt_start = pendulum.datetime(2025, 10, 1, 9, 0, tz="UTC")
    dt_end = pendulum.datetime(2025, 12, 1, 18, 0, tz="UTC")
    try:
        await client.get_materials(
            MaterialQuery(
                course="MOD",
                semester="2025-WS",
                start_date=dt_start,
                end_date=dt_end,
                slot_type=SlotType.WORKSHOP,
                material_type=MaterialType.SLIDES,
                slot_specific=True,
                aggregate=True,
                textual_query="uml",
            )
        )
    finally:
        await client.client.aclose()

    params = dict(seen[0].url.params)
    assert seen[0].url.path == "/v1/materials"
    assert params["course"] == "MOD"
    assert params["semester"] == "2025-WS"
    assert params["start"] == dt_start.to_iso8601_string()
    assert params["end"] == dt_end.to_iso8601_string()
    assert params["slot"] == "workshop"
    assert params["material_type"] == "slides"
    assert params["slot_specific"] == "true"
    assert params["aggregate"] == "true"
    assert params["textual_query"] == "uml"
    for forbidden in ("start_date", "end_date", "slot_type"):
        assert forbidden not in params


@pytest.mark.asyncio
async def test_grouped_material_queries_serialize_cleanly():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if "/by-slot/" in request.url.path:
            return httpx.Response(200, json=[{}, {}])
        return httpx.Response(200, json=[])

    client = _mock_client(handler)
    dt_start = pendulum.datetime(2025, 10, 1, 9, 0, tz="UTC")
    mtd = MaterialTypeDescription(
        id=1,
        material_type=MaterialType.SLIDES,
        material_long_de="Folien",
        material_long_en="Slides",
    )
    try:
        await client.get_grouped_materials_by_topic(
            SimpleMaterialQuery(
                course="MOD",
                semester="2025-WS",
                material_type=MaterialType.SLIDES,
                lang="en",
                aggregate=True,
            )
        )
        await client.get_grouped_materials_by_section(
            SimpleMaterialQuery(
                course="MOD",
                semester="2025-WS",
                material_type=mtd,
                lang="de",
            )
        )
        await client.get_grouped_materials_by_slot(
            SimpleMaterialQuery(
                course="MOD",
                semester="2025-WS",
                slot_type=SlotType.LECTURE,
                start_date=dt_start,
                slot_specific=True,
                recent=RecentStrategy.ALL,
                lang="de",
            )
        )
    finally:
        await client.client.aclose()

    p0 = dict(seen[0].url.params)
    assert p0 == {"material_type": "slides", "lang": "en", "aggregate": "true"}

    p1 = dict(seen[1].url.params)
    assert p1 == {"material_type": "slides", "lang": "de"}

    p2 = dict(seen[2].url.params)
    assert seen[2].url.path == "/v1/grouped/by-slot/lecture/MOD/2025-WS"
    assert p2 == {
        "lang": "de",
        "start": dt_start.to_iso8601_string(),
        "slot_specific": "true",
        "recent": "all",
    }


# -- CurriculumClient ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_curriculum_client_all_endpoints():
    seen: list[httpx.Request] = []
    offering = {"id": "off-1", "semester": "2025-WS", "teachers": [{"name": "Prof. X"}]}
    listing = {"code": "IIBB101", "title": "Intro", "offering": offering}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        path = request.url.path
        if path == "/v1/curriculum/programmes":
            return httpx.Response(200, json={"programmes": [{"short": "INFB", "name": "Informatik"}]})
        if path == "/v1/curriculum/programmes/INFB":
            return httpx.Response(200, json={"short": "INFB", "name": "Informatik", "versions": []})
        if path == "/v1/curriculum/programmes/INFB/versions":
            return httpx.Response(200, json={"programme": "INFB", "versions": [{"id": "v8", "label": "SPO 8"}]})
        if path == "/v1/curriculum/programmes/INFB/versions/v8":
            return httpx.Response(200, json={"id": "v8", "label": "SPO 8"})
        if path == "/v1/curriculum/programmes/INFB/versions/v8/variants":
            return httpx.Response(200, json={"programme": "INFB", "version": "v8", "variants": []})
        if path == "/v1/curriculum/programmes/INFB/versions/v8/variants/std":
            return httpx.Response(200, json={"id": "std", "title": "Standard", "version": "v8"})
        if path == "/v1/curriculum/programmes/INFB/versions/v8/modules":
            return httpx.Response(200, json={"programme": "INFB", "modules": [{"code": "IIBB101"}]})
        if path == "/v1/curriculum/programmes/INFB/versions/v8/exam-plan":
            return httpx.Response(
                200,
                json={
                    "programme": "INFB",
                    "levels": [
                        {
                            "kind": "kurs",
                            "id": "k1",
                            "offering_id": "off-1",
                            "offering_semester": "2025-WS",
                            "attendance_required": True,
                        }
                    ],
                },
            )
        if path == "/v1/curriculum/programmes/INFB/versions/v8/electives":
            return httpx.Response(200, json={"programme": "INFB", "electives": [listing]})
        if path == "/v1/curriculum/programmes/INFB/offerings/2025-WS":
            return httpx.Response(
                200,
                json={"programme": "INFB", "semester": "2025-WS", "groups": [{"semester_of_study": 1, "courses": [listing]}]},
            )
        if path == "/v1/curriculum/courses/IIBB101":
            return httpx.Response(200, json={"id": "c1", "codes": ["IIBB101"], "offerings": [offering]})
        if path == "/v1/curriculum/courses/IIBB101/offerings/2025-WS":
            return httpx.Response(200, json={"id": "c1", "codes": ["IIBB101"], "semester": "2025-WS", "offering": offering})
        if path == "/v1/curriculum/electives/offerings/2025-WS":
            return httpx.Response(200, json={"semester": "2025-WS", "programme": "INFB", "courses": [listing]})
        raise AssertionError(f"Unexpected path: {path}")

    client = _mock_client(handler, token="secret")
    try:
        assert isinstance(
            await client.curriculum.get_programmes(faculty="IWI", kind="bachelor", min_coverage=1, lang="de"),
            CurriculumProgrammeList,
        )
        assert isinstance(await client.curriculum.get_programme("INFB", lang="de"), CurriculumProgramme)
        assert isinstance(await client.curriculum.get_versions("INFB"), CurriculumVersionList)
        assert isinstance(await client.curriculum.get_version("INFB", "v8"), CurriculumVersion)
        assert isinstance(await client.curriculum.get_variants("INFB", "v8"), CurriculumVariantList)
        assert isinstance(await client.curriculum.get_variant("INFB", "v8", "std"), CurriculumVariant)
        assert isinstance(
            await client.curriculum.get_modules("INFB", "v8", semester_of_study=1, module_type="mandatory"),
            CurriculumModuleList,
        )
        plan = await client.curriculum.get_exam_plan("INFB", "v8", variant="std")
        assert isinstance(plan, CurriculumExamPlan)
        assert plan.levels[0].offering_id == "off-1"
        assert plan.levels[0].attendance_required is True
        assert isinstance(await client.curriculum.get_electives("INFB", "v8"), CurriculumElectiveList)
        assert isinstance(
            await client.curriculum.get_programme_offerings("INFB", "2025-WS", version="v8"),
            CurriculumProgrammeOfferings,
        )
        assert isinstance(await client.curriculum.get_course("IIBB101"), CurriculumCourse)
        assert isinstance(
            await client.curriculum.get_course_offering("IIBB101", "2025-WS"),
            CurriculumCourseOffering,
        )
        assert isinstance(
            await client.curriculum.get_elective_offerings("2025-WS", programme="INFB"),
            CurriculumElectiveOfferings,
        )
    finally:
        await client.client.aclose()

    assert len(seen) == 13
    assert all(r.headers.get("authorization") == "Bearer secret" for r in seen)
    assert dict(seen[0].url.params) == {"faculty": "IWI", "kind": "bachelor", "min_coverage": "1", "lang": "de"}
    assert dict(seen[6].url.params) == {"semester_of_study": "1", "type": "mandatory"}


# -- StudyInfoClient -------------------------------------------------------------------


@pytest.mark.asyncio
async def test_study_info_client_all_endpoints():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"ok": True, "path": request.url.path})

    client = _mock_client(handler, token="tok")
    try:
        await client.study_info.get_programmes()
        await client.study_info.get_programme_overview("INFB", version="v8", variant="std")
        await client.study_info.get_courses("INFB", "2025-WS", version="v8")
        await client.study_info.get_course("IIBB101")
        await client.study_info.get_course_instance("IIBB101", "2025-WS")
        await client.study_info.get_electives("2025-WS", programme="INFB")
        await client.study_info.get_wpfs("INFB", version="v8")
        await client.study_info.get_exam_plan("INFB", study_start="2025-WS")
        await client.study_info.search_teachers("Schmidt")
        await client.study_info.get_teacher_courses("t1", semester="2025-WS")
    finally:
        await client.client.aclose()

    assert [r.url.path for r in seen] == [
        "/v1/study-info/programmes",
        "/v1/study-info/programmes/INFB/overview",
        "/v1/study-info/courses",
        "/v1/study-info/courses/IIBB101",
        "/v1/study-info/courses/IIBB101/instances/2025-WS",
        "/v1/study-info/electives",
        "/v1/study-info/wpfs",
        "/v1/study-info/exam-plan",
        "/v1/study-info/teachers/search",
        "/v1/study-info/teachers/t1/courses",
    ]
    assert dict(seen[2].url.params) == {"programme": "INFB", "semester": "2025-WS", "version": "v8"}
    assert dict(seen[8].url.params) == {"query": "Schmidt"}


# -- RaumzeitClient --------------------------------------------------------------------


@pytest.mark.asyncio
async def test_raumzeit_client_endpoints():
    seen: list[httpx.Request] = []
    event = {
        "summary": "MOD",
        "description": "Lecture",
        "location": "E101",
        "contacts": ["Prof. X"],
        "start": "2025-10-10T09:45:00+02:00",
        "end": "2025-10-10T11:15:00+02:00",
        "duration": "PT1H30M",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        p = request.url.path
        if p == "/v1/raumzeit/departments":
            return httpx.Response(200, json=[{"name": "IWI", "longName": "Informatik und Wirtschaftsinformatik"}])
        if p.startswith("/v1/raumzeit/events"):
            return httpx.Response(
                200,
                json=[
                    {
                        "id": 1,
                        "startDate": "2025-10-01",
                        "endDate": "2025-10-02",
                        "name": "Vorlesungsbeginn",
                        "type": "event",
                        "start_date": "2025-10-01T00:00:00",
                        "end_date": "2025-10-02T00:00:00",
                    }
                ],
            )
        if p == "/v1/raumzeit/lecturers" or p.startswith("/v1/raumzeit/lecturers/department/"):
            return httpx.Response(200, json=[{"account": "scha0001", "lastname": "Schmidt"}])
        if p == "/v1/raumzeit/lecturers/courses":
            return httpx.Response(200, json=[{"lecturer": {"account": "scha0001"}, "courses": ["MOD"]}])
        if p == "/v1/raumzeit/lecturers/consultation-hours":
            return httpx.Response(
                200,
                json=[
                    {
                        "bookingRemark": "Online",
                        "startTime": 600,
                        "endTime": 660,
                        "firstDate": "2025-10-01",
                        "lastDate": "2026-01-31",
                        "longName": "Sprechstunde",
                        "rooms": ["E101"],
                    }
                ],
            )
        if p.startswith("/v1/raumzeit/rooms/"):
            return httpx.Response(
                200,
                json=[{"room_type": "LectureHall", "capacity": 80, "name": "E101", "long_name": "E 101"}],
            )
        if p == "/v1/raumzeit/study-programmes":
            return httpx.Response(
                200,
                json=[{"name": "INFB", "longName": "Informatik B.Sc.", "facultyName": "IWI", "master": False}],
            )
        if p.startswith("/v1/raumzeit/timetable/"):
            return httpx.Response(200, json=[event])
        raise AssertionError(f"Unexpected path: {p}")

    client = _mock_client(handler)
    try:
        deps = await client.raumzeit.get_departments()
        assert deps[0].name == "IWI"
        await client.raumzeit.get_events(semester="2025-WS")
        await client.raumzeit.get_holidays(semester="2025-WS")
        await client.raumzeit.get_lecturers("Schmidt")
        await client.raumzeit.get_lecturers_by_department("IWI", "Schmidt")
        await client.raumzeit.get_lecturer_courses("Schmidt", department="IWI")
        await client.raumzeit.get_consultation_hours("Schmidt")
        rooms = await client.raumzeit.get_iwi_rooms(room_type=LegacyRoomTypeCategory.LECTURE_HALL)
        assert rooms[0].room_type == LegacyRoomTypeCategory.LECTURE_HALL
        await client.raumzeit.get_rooms("IWI", room_type=LegacyRoomTypeCategory.LABORATORY)
        await client.raumzeit.get_study_programmes(department="IWI")
        await client.raumzeit.get_course_timetable("MOD", "INFB", 1, "a")
        await client.raumzeit.get_room_timetable("E101", start_date="2025-10-01T00:00:00Z")
        await client.raumzeit.get_study_semester_timetable("INFB", 1, "a")
        events = await client.raumzeit.get_timetable("INFB", 1, "a", semester="2025-WS")
        assert events[0].summary == "MOD"
    finally:
        await client.client.aclose()

    assert len(seen) == 14
    assert dict(seen[7].url.params) == {"room_type": "LectureHall"}
    assert dict(seen[8].url.params) == {"room_type": "Laboratory"}


# -- MeClient & TeachingClient ---------------------------------------------------------


@pytest.mark.asyncio
async def test_me_legacy_and_discovery_endpoints():
    seen: list[tuple[str, str, dict[str, str], Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode()) if request.content else None
        seen.append((request.method, request.url.path, dict(request.url.params), body))
        if request.url.path.startswith("/v1/me/legacy-courses/"):
            return httpx.Response(204)
        if request.url.path == "/v1/teaching/legacy-courses/IIBB101/2025-WS/cooperation":
            return httpx.Response(204)
        if request.url.path == "/v1/teaching/courses":
            return httpx.Response(
                200,
                json=[{"course": "IIBB101", "title": "Intro", "is_legacy": True, "exam_type": "written"}],
            )
        return httpx.Response(200, json={"ok": True})

    client = _mock_client(handler, token="jwt")
    try:
        await client.me.search_courses(query="Mathe", programme="INFB", semantic=True)
        await client.me.join_course("IIBB101", semester="2025-WS")
        await client.me.leave_course("IIBB101", semester="2025-WS")
        await client.me.set_course_group("IIBB101", "a", semester="2025-WS")
        await client.me.get_course_exam_date("IIBB101", semester="2025-WS")
        await client.me.enter_course_exam_date(
            "IIBB101", "2026-02-10T09:00:00+01:00", semester="2025-WS", kind="midterm"
        )
        await client.me.get_course_links("IIBB101", semester="2025-WS")
        await client.me.enter_course_ilias_url("IIBB101", "https://ilias.hka.example/123", semester="2025-WS")
        await client.me.enter_course_room_url("IIBB101", "https://zoom.example/456", semester="2025-WS")
        await client.me.record_legacy_result(
            "IIBB101", "2025-WS", LegacyResultRequest(mode="grade", grade="1.7")
        )
        await client.me.set_legacy_wpf("IIBB101", "2025-WS", "I")
        await client.me.get_schedule(course="IIBB101", semester="2025-WS")
        await client.me.get_all_schedules(semester="2025-WS", days=14)
        await client.me.get_exam_dates(semester="2025-WS")
        await client.me.get_study_state()
        await client.me.get_settings()
        await client.me.update_settings(study_programme="INFB", preferred_language="de")
        await client.me.get_tasks(course="IIBB101", only_open=True)
        await client.me.get_all_tasks(semester="2025-WS", limit=10)
        await client.me.complete_task("todo", "42", course="IIBB101", done=True)
        await client.me.add_todo("Read chapter 3", course="IIBB101")
        taught = await client.teaching.get_courses(semester="2025-WS")
        assert taught[0].is_legacy is True
        await client.teaching.confirm_legacy_cooperation("IIBB101", "2025-WS")
    finally:
        await client.client.aclose()

    assert seen[0] == (
        "GET",
        "/v1/me/courses/search",
        {"query": "Mathe", "programme": "INFB", "semantic": "true"},
        None,
    )
    assert seen[5] == (
        "PUT",
        "/v1/me/courses/IIBB101/exam-date",
        {},
        {"date_time": "2026-02-10T09:00:00+01:00", "semester": "2025-WS", "kind": "midterm"},
    )
    assert seen[9] == (
        "PUT",
        "/v1/me/legacy-courses/IIBB101/2025-WS/result",
        {},
        {"mode": "grade", "grade": "1.7", "outcome": ""},
    )
    assert seen[10] == (
        "PUT",
        "/v1/me/legacy-courses/IIBB101/2025-WS/wpf",
        {},
        {"category": "I"},
    )
    assert seen[-1] == (
        "POST",
        "/v1/teaching/legacy-courses/IIBB101/2025-WS/cooperation",
        {},
        None,
    )


@pytest.mark.asyncio
async def test_me_group_meetings_and_presentation_slots():
    seen: list[tuple[str, str, dict[str, str]]] = []
    group_payload = {
        "uuid": "g-1",
        "title": "Team A",
        "join_locked": False,
        "deadline_reminders": True,
        "members": [{"iz": "ab1234", "first_name": "Ada", "last_name": "Lovelace"}],
    }
    meeting_payload = {
        "id": 7,
        "group_uuid": "g-1",
        "course": "MOD",
        "semester": "2025-WS",
        "title": "Kickoff",
        "start": "2025-10-15T10:00:00Z",
        "end": "2025-10-15T11:00:00Z",
        "created_by_iz": "ab1234",
        "created_at": "2025-10-01T10:00:00Z",
        "updated_at": "2025-10-01T10:00:00Z",
    }
    booking_payload = {"slot_id": 99, "start": "2026-01-20T10:00:00Z", "title": "Final"}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, dict(request.url.params)))
        p = request.url.path
        if request.method == "DELETE":
            return httpx.Response(204)
        if p.endswith("/group"):
            return httpx.Response(200, json=group_payload)
        if p.endswith("/meetings") and request.method == "GET":
            return httpx.Response(200, json=[meeting_payload])
        if p.endswith("/meetings") and request.method == "POST":
            return httpx.Response(201, json=meeting_payload)
        if "/meetings/" in p:
            return httpx.Response(200, json=meeting_payload)
        if p.endswith("/presentation-slots"):
            return httpx.Response(
                200, json=[{"id": 99, "start": "2026-01-20T10:00:00Z", "remaining_minutes": 30}]
            )
        if p.endswith("/presentation-slot"):
            return httpx.Response(200, json=booking_payload)
        raise AssertionError(f"Unexpected {request.method} {p}")

    client = _mock_client(handler, token="jwt")
    try:
        g = await client.me.get_group("MOD", "2025-WS")
        assert g.uuid == "g-1"
        await client.me.create_group("MOD", "2025-WS", title="Team A")
        await client.me.join_group("MOD", "2025-WS", "g-1")
        await client.me.update_group("MOD", "2025-WS", UpdateGroupRequest(title="Team B"))
        await client.me.leave_group("MOD", "2025-WS")

        meetings = await client.me.get_group_meetings(
            "MOD", "2025-WS", from_date="2025-10-01", to_date="2025-12-31"
        )
        assert meetings[0].id == 7
        created = await client.me.create_group_meeting(
            "MOD", "2025-WS", GroupMeetingCreate(title="Kickoff", start="2025-10-15T10:00:00Z")
        )
        assert created.id == 7
        await client.me.get_group_meeting("MOD", "2025-WS", 7)
        await client.me.update_group_meeting("MOD", "2025-WS", 7, GroupMeetingUpdate(title="Sync"))
        await client.me.delete_group_meeting("MOD", "2025-WS", 7)

        slots = await client.me.get_open_presentation_slots("MOD", "2025-WS")
        assert slots[0].remaining_minutes == 30
        booking = await client.me.get_presentation_slot("MOD", "2025-WS")
        assert booking.slot_id == 99
        await client.me.book_presentation_slot("MOD", "2025-WS", 99)
        await client.me.cancel_presentation_slot("MOD", "2025-WS")
    finally:
        await client.client.aclose()

    assert seen[5] == (
        "GET",
        "/v1/me/courses/MOD/2025-WS/group/meetings",
        {"from": "2025-10-01", "to": "2025-12-31"},
    )
    assert len(seen) == 14


# -- Batch 2: Public catalog, search, journey, todos, Q&A, prompt config ---------------


@pytest.mark.asyncio
async def test_public_catalog_search_journey_todos_and_qa():
    seen: list[tuple[str, str, dict[str, str], Any]] = []
    sample_material = {
        "id": "external_7",
        "qid": "ci:external_7",
        "material_type": {
            "id": 1,
            "material_type": "slides",
            "material_long_de": "Folien",
            "material_long_en": "Slides",
        },
    }
    sample_slot = {
        "id": "external_3",
        "course": "MOD",
        "semester": "2025-WS",
        "slot_type": {
            "id": "lecture",
            "title_short_de": "V",
            "title_short_en": "L",
            "title_long_de": "Vorlesung",
            "title_long_en": "Lecture",
        },
    }
    journey_node = {
        "id": 10,
        "title": "ER-Modellierung",
        "difficulty": "medium",
        "interval": {"start_date": "2025-10-01", "end_date": "2025-10-15"},
        "children": [],
    }
    todo_payload = {"id": 5, "title": "Blatt 1", "materials": [sample_material]}

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode()) if request.content else None
        seen.append((request.method, request.url.path, dict(request.url.params), body))
        p = request.url.path
        if p == "/v1/material/ci:external_7":
            return httpx.Response(200, json=sample_material)
        if p == "/v1/materials" and request.method == "POST":
            return httpx.Response(200, json=[sample_material])
        if p == "/v1/slots" and request.method == "POST":
            return httpx.Response(200, json=[sample_slot])
        if p == "/v1/section/overview/MOD/2025-WS/1":
            return httpx.Response(200, json={"title": "Intro", "materials": [], "topics": []})
        if p.startswith("/v1/deadlines/"):
            return httpx.Response(
                200,
                json=[{"id": "d1", "semantic_id": "dl-1", "title": "Abgabe 1", "title_short": "A1"}],
            )
        if p == "/v1/question/9":
            return httpx.Response(200, json={"id": 9, "uri": "q:9", "question": "Was ist ER?"})
        if p.startswith("/v1/questions/"):
            return httpx.Response(200, json=[{"id": 9, "uri": "q:9", "question": "Was ist ER?"}])
        if p == "/v1/itemkinds":
            return httpx.Response(
                200,
                json=[
                    {
                        "kind": "deadline",
                        "title_short_de": "Frist",
                        "title_short_en": "Deadline",
                        "title_long_de": "Abgabefrist",
                        "title_long_en": "Submission deadline",
                    }
                ],
            )
        if p == "/v1/journey/MOD/2025-WS":
            return httpx.Response(200, json=[journey_node])
        if p == "/v1/journey/MOD/2025-WS/item/10/materials":
            return httpx.Response(
                200,
                json={
                    "slides": [{"material": sample_material, "display_title": "Slides 1"}],
                    "summaries": [sample_material],
                    "recordings": [
                        {
                            "material": sample_material,
                            "chapters": [{"start": "00:00", "title": "Intro"}],
                        }
                    ],
                },
            )
        if p == "/v1/journey/MOD/2025-WS/topic/t1":
            return httpx.Response(200, json=journey_node)
        if p.startswith("/v1/todos/"):
            return httpx.Response(200, json=[todo_payload])
        if p.startswith("/v1/promptfragments"):
            return httpx.Response(200, json={"fn1": {"id": "fn1", "content": "Be concise."}})
        if p == "/v1/feedback-rules/bpmn":
            return httpx.Response(200, json="Check gateway labels.")
        raise AssertionError(f"Unexpected {request.method} {p}")

    client = _mock_client(handler, token="jwt")
    try:
        m = await client.get_material_by_qid("ci:external_7")
        assert m.qid == "ci:external_7"
        found_m = await client.search_materials(
            MaterialQuery(
                course="MOD",
                semester="2025-WS",
                material_type=MaterialType.SLIDES,
                slot_type=SlotType.LECTURE,
                textual_query="ER",
            )
        )
        assert len(found_m) == 1
        found_s = await client.search_slots(
            SlotQuery(course="MOD", semester="2025-WS", textual_query="ER", k=3)
        )
        assert len(found_s) == 1
        sec = await client.get_section_overview("MOD", "2025-WS", 1, aggregate=False, lang="de")
        assert sec.title == "Intro"
        dls = await client.get_deadlines("MOD")
        assert dls[0].semantic_id == "dl-1"
        await client.get_deadlines("MOD", "2025-WS")
        q = await client.get_question(9)
        assert q.uri == "q:9"
        await client.get_questions("MOD", only_published=True)
        await client.get_questions(
            "MOD", "2025-WS", semester_independent=False, textual_query="ER", limit=5
        )
        kinds = await client.get_item_kinds()
        assert kinds[0].title_long("en") == "Submission deadline"
        journey = await client.get_journey("MOD", "2025-WS", start_date="2025-10-01")
        assert journey[0].id == 10
        jmats = await client.get_journey_item_materials("MOD", "2025-WS", 10, lang="de")
        assert jmats.slides[0].display_title == "Slides 1"
        assert jmats.recordings[0].chapters is not None
        jt = await client.get_journey_topic("MOD", "2025-WS", "t1")
        assert jt.id == 10
        todos = await client.get_todos("MOD", "2025-WS")
        assert todos[0].materials[0].qid == "ci:external_7"
        await client.get_todos_for_slot(3)
        await client.get_todos_for_journey_item(10)
        frags = await client.get_prompt_fragments()
        assert frags["fn1"].content == "Be concise."
        await client.get_prompt_fragments("fn1")
        rules = await client.get_feedback_rules("bpmn")
        assert rules == "Check gateway labels."
    finally:
        await client.client.aclose()

    assert seen[1][3] == {
        "course": "MOD",
        "semester": "2025-WS",
        "slot": "lecture",
        "material": "slides",
        "textual_query": "ER",
    }
    assert seen[2][3] == {
        "course": "MOD",
        "semester": "2025-WS",
        "textual_query": "ER",
        "k": 3,
    }
    assert seen[3][2] == {"aggregate": "false", "lang": "de"}
    assert seen[8][2] == {
        "semester_independent": "false",
        "textual_query": "ER",
        "limit": "5",
    }


# -- Batch 2: TasksClient (all 32 endpoints incl. legacy user-slots & user-dates) ------


@pytest.mark.asyncio
async def test_tasks_client_all_32_endpoints():
    seen: list[tuple[str, str, dict[str, str]]] = []
    ts = "2025-10-01T10:00:00Z"
    annotation = {
        "comments": [{"id": "c1", "text": "Note", "created_at": ts, "updated_at": ts}],
        "associations": [{"id": "a1", "kind": "topic", "ref_id": "t1"}],
        "attachments": [{"id": "f1", "filename": "notes.pdf", "url": "https://example.org/n.pdf"}],
    }
    user_todo = {
        "id": 1,
        "user_iz": "ab1234",
        "course": "IIBB101",
        "semester": "2025-WS",
        "title": "Read Ch 1",
        "created_at": ts,
        "updated_at": ts,
    }
    group_todo = {
        "id": 2,
        "group_uuid": "g-1",
        "course": "MOD",
        "semester": "2025-WS",
        "title": "Draft slides",
        "created_by_iz": "ab1234",
        "created_at": ts,
        "updated_at": ts,
    }
    user_slot = {
        "id": 3,
        "user_iz": "ab1234",
        "course": "IIBB101",
        "semester": "2025-WS",
        "title": "Study group",
        "slot_type": "tutorial",
        "start": ts,
        "end": "2025-10-01T11:30:00Z",
        "is_shared": True,
        "created_at": ts,
        "updated_at": ts,
    }
    user_date = {
        "id": 4,
        "user_iz": "ab1234",
        "title": "Lab prep",
        "start": ts,
        "end": "2025-10-01T12:00:00Z",
        "course": "IIBB101",
        "semester": "2025-WS",
        "created_at": ts,
        "updated_at": ts,
    }
    task_item = {
        "kind": "slot",
        "title": "Study group",
        "start": ts,
        "source_id": "3",
        "personal": True,
        "is_shared": True,
        "annotation": annotation,
    }

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, dict(request.url.params)))
        m, p = request.method, request.url.path
        if p == "/v1/tasks/IIBB101/2025-WS":
            return httpx.Response(200, json=[task_item])
        if p.endswith("/complete"):
            return httpx.Response(200, json={"done": True})
        if "/annotations" in p:
            return httpx.Response(200, json=annotation)
        if p.endswith("/user-todos"):
            return httpx.Response(200, json=[user_todo] if m == "GET" else user_todo)
        if p.startswith("/v1/tasks/user-todos/"):
            return httpx.Response(204) if (m == "DELETE" and "/files/" not in p) else httpx.Response(200, json=user_todo)
        if p.endswith("/group-todos"):
            return httpx.Response(200, json=[group_todo] if m == "GET" else group_todo)
        if p.startswith("/v1/tasks/group-todos/"):
            return httpx.Response(204) if (m == "DELETE" and "/files/" not in p) else httpx.Response(200, json=group_todo)
        if p.endswith("/user-slots"):
            return httpx.Response(200, json=[user_slot] if m == "GET" else user_slot)
        if p.startswith("/v1/tasks/user-slots/"):
            return httpx.Response(204) if (m == "DELETE" and "/files/" not in p) else httpx.Response(200, json=user_slot)
        if p == "/v1/tasks/user-dates":
            return httpx.Response(200, json=[user_date] if m == "GET" else user_date)
        if p.startswith("/v1/tasks/user-dates/"):
            return httpx.Response(204) if m == "DELETE" else httpx.Response(200, json=user_date)
        raise AssertionError(f"Unexpected {m} {p}")

    att = TaskAttachmentCreate(filename="notes.pdf", url="https://example.org/n.pdf")
    client = _mock_client(handler, token="jwt")
    try:
        items = await client.tasks.get_tasks("IIBB101", "2025-WS", lang="de")
        assert items[0].kind == DateItemKind.SLOT
        await client.tasks.perform_action("IIBB101", "2025-WS", "todo", "1", "complete", lang="de")

        # User todos (6)
        await client.tasks.get_user_todos("IIBB101", "2025-WS")
        await client.tasks.create_user_todo("IIBB101", "2025-WS", UserTodoCreate(title="Read Ch 1"))
        await client.tasks.update_user_todo(1, UserTodoUpdate(done=True))
        await client.tasks.add_user_todo_file(1, att)
        await client.tasks.delete_user_todo_file(1, "f1")
        await client.tasks.delete_user_todo(1)

        # Group todos (6)
        await client.tasks.get_group_todos("MOD", "2025-WS")
        await client.tasks.create_group_todo("MOD", "2025-WS", GroupTodoCreate(title="Draft slides"))
        await client.tasks.update_group_todo(2, GroupTodoUpdate(done=True))
        await client.tasks.add_group_todo_file(2, att)
        await client.tasks.delete_group_todo_file(2, "f1")
        await client.tasks.delete_group_todo(2)

        # Legacy user slots (6)
        slots = await client.tasks.get_user_slots("IIBB101", "2025-WS")
        assert slots[0].is_shared is True
        await client.tasks.create_user_slot(
            "IIBB101",
            "2025-WS",
            UserSlotCreate(title="Study group", slot_type=SlotType.TUTORIAL, start=ts, is_shared=True),
        )
        await client.tasks.update_user_slot(3, UserSlotUpdate(title="Study group 2"))
        await client.tasks.add_user_slot_file(3, att)
        await client.tasks.delete_user_slot_file(3, "f1")
        await client.tasks.delete_user_slot(3)

        # Legacy user dates (4)
        dates = await client.tasks.get_user_dates(course="IIBB101", semester="2025-WS")
        assert dates[0].course == "IIBB101"
        await client.tasks.create_user_date(UserDateCreate(title="Lab prep", start=ts, course="IIBB101"))
        await client.tasks.update_user_date(4, UserDateUpdate(location="E101"))
        await client.tasks.delete_user_date(4)

        # Annotations (8)
        ann = await client.tasks.get_annotations("IIBB101", "2025-WS", "deadline", "d1")
        assert ann.comments[0].id == "c1"
        await client.tasks.add_comment(
            "IIBB101", "2025-WS", "deadline", "d1", TaskCommentCreate(text="Note"), lang="de"
        )
        await client.tasks.update_comment(
            "IIBB101", "2025-WS", "deadline", "d1", "c1", TaskCommentUpdate(text="Updated")
        )
        await client.tasks.delete_comment("IIBB101", "2025-WS", "deadline", "d1", "c1")
        await client.tasks.add_attachment("IIBB101", "2025-WS", "deadline", "d1", att, lang="de")
        await client.tasks.delete_attachment("IIBB101", "2025-WS", "deadline", "d1", "f1")
        await client.tasks.add_association(
            "IIBB101",
            "2025-WS",
            "deadline",
            "d1",
            TaskAssociationCreate(kind="topic", ref_id="t1"),
            lang="de",
        )
        await client.tasks.delete_association("IIBB101", "2025-WS", "deadline", "d1", "a1")
    finally:
        await client.client.aclose()

    assert len(seen) == 32


# -- Batch 2: HTTP/SSE Chat (MeClient chat + GptClient / CompanionChatClient) ----------


@pytest.mark.asyncio
async def test_me_chat_and_sse_stream_endpoints():
    seen: list[tuple[str, str, dict[str, str]]] = []
    sse_payload = (
        'event: conversation\n'
        'data: {"conversation_id": "c-1", "thread_id": "t-1"}\n\n'
        'event: chunk\n'
        'data: {"text": "Hello "}\n\n'
        'event: answer\n'
        'data: {"text": "Hello world"}\n\n'
        'event: done\n'
        'data: {}\n\n'
    )

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, dict(request.url.params)))
        p = request.url.path
        if p == "/v1/me/chat":
            return httpx.Response(
                200, json={"conversation_id": "c-1", "thread_id": "t-1", "answer": "Hi!"}
            )
        if p == "/v1/me/chat/stream":
            return httpx.Response(
                200,
                content=sse_payload.encode(),
                headers={"content-type": "text/event-stream"},
            )
        if p == "/v1/me/chat/threads":
            return httpx.Response(
                200,
                json=[{"thread_id": "t-1", "title": "Exam prep", "last_request": "2025-10-01"}],
            )
        if p == "/v1/me/chat/threads/t-1" and request.method == "GET":
            return httpx.Response(
                200,
                json={
                    "thread_id": "t-1",
                    "title": "Exam prep",
                    "messages": [{"role": "user", "text": "Hi", "at": "2025-10-01T10:00:00Z"}],
                },
            )
        if p == "/v1/me/chat/threads/t-1" and request.method == "DELETE":
            return httpx.Response(204)
        raise AssertionError(f"Unexpected {request.method} {p}")

    client = _mock_client(handler, token="jwt")
    try:
        ans = await client.me.chat("Hi")
        assert ans.thread_id == "t-1"
        assert ans.answer == "Hi!"

        events = [ev async for ev in client.me.stream_chat("Hi", conversation_id="c-1")]
        assert [e.event for e in events] == ["conversation", "chunk", "answer", "done"]
        assert events[0].data["thread_id"] == "t-1"
        assert events[2].data["text"] == "Hello world"

        threads = await client.me.get_chat_threads(limit=20)
        assert threads[0].thread_id == "t-1"
        hist = await client.me.get_chat_thread("t-1", limit=100)
        assert hist.messages[0].role == "user"
        await client.me.delete_chat_thread("t-1")
    finally:
        await client.client.aclose()

    assert len(seen) == 5


@pytest.mark.asyncio
async def test_gpt_http_client_endpoints():
    seen: list[tuple[str, str, dict[str, str]]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, str(request.url.path), dict(request.url.params)))
        p = request.url.path
        if p == "/gpt/v1/MOD/chat":
            return httpx.Response(
                200,
                json={
                    "thread_id": "th-1",
                    "user_id": "u-1",
                    "messages": [{"type": "ai", "content": "ER diagrams model entities."}],
                },
            )
        if p == "/gpt/v1/MOD/threads":
            return httpx.Response(200, json=[{"thread_id": "th-1", "title": "ER"}])
        if p == "/gpt/v1/MOD/threads/th-1":
            return httpx.Response(200, json={"deleted": True})
        if p == "/gpt/v1/upload":
            return httpx.Response(
                200, json={"user_id": "u-1", "thread_id": "th-1", "req_id": "r-1", "key": "k-1"}
            )
        if p == "/gpt/v1/MOD/topic-suggestions":
            return httpx.Response(200, json=[{"id": "er", "title_de": "ER-Modellierung"}])
        raise AssertionError(f"Unexpected {request.method} {p}")

    client = _mock_client(handler, token="jwt")
    try:
        rsp = await client.gpt.chat("MOD", "Explain ER", semester="2025-WS", lang="en")
        assert rsp.thread_id == "th-1"
        assert rsp.messages[0].content == "ER diagrams model entities."
        threads = await client.gpt.get_threads("MOD", limit=10)
        assert threads[0]["thread_id"] == "th-1"
        deleted = await client.gpt.delete_thread("MOD", "th-1")
        assert deleted == {"deleted": True}
        uploaded = await client.gpt.upload_file("notes.txt", b"hello", content_type="text/plain")
        assert uploaded.key == "k-1"
        topics = await client.gpt.get_topic_suggestions("MOD", "ER diagrams")
        assert topics[0].id == "er"
    finally:
        await client.client.aclose()

    # Verify standalone CompanionChatClient shares the same root-URL normalization
    standalone = CompanionChatClient("https://companion.example/v1", token="jwt")
    assert standalone.base_url == "https://companion.example"
    await standalone.client.aclose()

    assert [s[:2] for s in seen] == [
        ("POST", "/gpt/v1/MOD/chat"),
        ("GET", "/gpt/v1/MOD/threads"),
        ("DELETE", "/gpt/v1/MOD/threads/th-1"),
        ("POST", "/gpt/v1/upload"),
        ("POST", "/gpt/v1/MOD/topic-suggestions"),
    ]


# -- Batch 4: Enrollment & slot/material ingestion -------------------------------------


@pytest.mark.asyncio
async def test_enrollment_and_slot_material_ingestion_endpoints():
    seen: list[tuple[str, str, Any]] = []
    sample_slot = {
        "id": 12,
        "course": "MOD",
        "semester": "2025-WS",
        "slot_type": {
            "id": "lecture",
            "title_short_de": "V",
            "title_short_en": "L",
            "title_long_de": "Vorlesung",
            "title_long_en": "Lecture",
        },
    }
    sample_mat = {
        "id": 77,
        "qid": "cis:77",
        "material_type": {
            "id": 1,
            "material_type": "slides",
            "material_long_de": "Folien",
            "material_long_en": "Slides",
        },
    }

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode()) if request.content else None
        seen.append((request.method, request.url.path, body))
        p = request.url.path
        if request.method == "DELETE":
            return httpx.Response(204)
        if p == "/v1/courses/IIBB101/2025-WS/students":
            return httpx.Response(
                200,
                json={
                    "iz": "ab1234",
                    "course": "IIBB101",
                    "semester": "2025-WS",
                    "legacy": True,
                    "created": False,
                    "added": True,
                },
            )
        if "/materials" in p:
            return httpx.Response(200, json=sample_mat)
        return httpx.Response(200, json=sample_slot)

    client = _mock_client(handler, token="jwt")
    try:
        enrolled = await client.add_student_to_course(
            "IIBB101", "2025-WS", AddStudentToCourseRequest(iz="ab1234", first_name="Ada")
        )
        assert enrolled.legacy is True
        assert enrolled.added is True

        create_req = CreateSlotRequest(start="2025-10-10T09:45:00Z", title="Intro", slot_type=SlotType.LECTURE)
        patch_req = PatchSlotRequest(title="Intro updated")
        mat_req = CreateCourseInstanceSlotMaterialRequest(slot_id=12, url="slides.pdf")
        rec_req = CreateRecordingMaterialRequest(slot_id=12, url="video.mp4", chapter_count=4)

        await client.create_slot("MOD", create_req)
        await client.create_slot("MOD", create_req, semester="2025-WS")
        await client.update_slot("MOD", 12, patch_req)
        await client.update_slot("MOD", 12, patch_req, semester="2025-WS")
        await client.delete_slot("MOD", 12)
        await client.delete_slot("MOD", 12, semester="2025-WS")
        await client.add_slot_material("MOD", mat_req)
        await client.add_slot_material("MOD", mat_req, semester="2025-WS")
        await client.add_slot_recording("MOD", rec_req)
        await client.add_slot_recording("MOD", rec_req, semester="2025-WS")
    finally:
        await client.client.aclose()

    assert [s[:2] for s in seen] == [
        ("POST", "/v1/courses/IIBB101/2025-WS/students"),
        ("POST", "/v1/slots/MOD"),
        ("POST", "/v1/slots/MOD/2025-WS"),
        ("PATCH", "/v1/slots/MOD/12"),
        ("PATCH", "/v1/slots/MOD/2025-WS/12"),
        ("DELETE", "/v1/slots/MOD/12"),
        ("DELETE", "/v1/slots/MOD/2025-WS/12"),
        ("POST", "/v1/slots/MOD/materials"),
        ("POST", "/v1/slots/MOD/2025-WS/materials"),
        ("POST", "/v1/slots/MOD/materials/recording"),
        ("POST", "/v1/slots/MOD/2025-WS/materials/recording"),
    ]


# -- Batch 4: AdminClient (5 endpoints) ------------------------------------------------


@pytest.mark.asyncio
async def test_admin_client_all_endpoints():
    seen: list[tuple[str, str, dict[str, str]]] = []
    sample_mat = {
        "id": 1,
        "qid": "ci:1",
        "material_type": {
            "id": 1,
            "material_type": "slides",
            "material_long_de": "Folien",
            "material_long_en": "Slides",
        },
    }
    sample_chunk = {"id": "c1", "course": "MOD", "content": "chunk"}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, dict(request.url.params)))
        p = request.url.path
        if p == "/v1/admin/chunks/MOD/2025-WS/ci:1":
            return httpx.Response(200, json=[sample_chunk])
        if p == "/v1/admin/materialstats/MOD/2025-WS/ci:1":
            return httpx.Response(
                200,
                json={
                    "material": sample_mat,
                    "chunks": [sample_chunk],
                    "stats": {"visitors": 12, "pageviews": 40},
                    "log_entries": [
                        {
                            "_id": 5,
                            "thread_id": "t1",
                            "course": "MOD",
                            "query": "q",
                            "documents": [sample_chunk],
                            "response": "r",
                            "context": "ctx",
                        }
                    ],
                },
            )
        if p == "/v1/admin/stats/MOD/2025-WS":
            return httpx.Response(
                200, json=[{"ci:1": {"visitors": 12, "pageviews": 40}}, [sample_mat]]
            )
        if p == "/v1/admin/llm-usage":
            return httpx.Response(
                200,
                json={
                    "total": {"requests": 3, "total_tokens": 1200, "cost": 0.05},
                    "by_agent": [{"key": "chat", "sums": {"requests": 3, "total_tokens": 1200}}],
                },
            )
        if p == "/v1/admin/import-raumzeit/MOD/2025-WS":
            return httpx.Response(200, json={"created": 10, "skipped": 2, "errors": []})
        raise AssertionError(f"Unexpected {request.method} {p}")

    client = _mock_client(handler, token="jwt")
    try:
        chunks = await client.admin.get_chunks("MOD", "2025-WS", "ci:1")
        assert len(chunks) == 1
        mstats = await client.admin.get_material_stats("MOD", "2025-WS", "ci:1")
        assert mstats.log_entries[0].id == 5
        cstats = await client.admin.get_course_stats("MOD", "2025-WS")
        assert cstats.metrics["ci:1"].pageviews == 40
        assert cstats.materials[0].qid == "ci:1"
        usage = await client.admin.get_llm_usage(course="MOD", semester="2025-WS")
        assert isinstance(usage["total"], UsageSums)
        assert usage["total"].requests == 3
        assert isinstance(usage["by_agent"], list)
        imp = await client.admin.import_raumzeit("MOD", "2025-WS")
        assert imp.created == 10
    finally:
        await client.client.aclose()

    assert len(seen) == 5
    assert seen[3][2] == {"course": "MOD", "semester": "2025-WS"}


# -- Batch 4: TeachingClient (22 new endpoints) ----------------------------------------


@pytest.mark.asyncio
async def test_teaching_client_batch4_endpoints():
    seen: list[tuple[str, str, dict[str, str], Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode()) if request.content else None
        seen.append((request.method, request.url.path, dict(request.url.params), body))
        p = request.url.path
        if p.endswith("/grade") or p.endswith("/result"):
            return httpx.Response(204)
        if p == "/v1/teaching/courses/MOD/2025-WS/students":
            return httpx.Response(
                200,
                json=[{"iz": "ab1234", "first_name": "Ada", "last_name": "Lovelace", "grade": {"value": 1.3}}],
            )
        if p == "/v1/teaching/courses/MOD/2025-WS/students/ab1234":
            return httpx.Response(
                200,
                json={
                    "iz": "ab1234",
                    "first_name": "Ada",
                    "last_name": "Lovelace",
                    "grade": {"value": 1.3},
                    "group": {"uuid": "g1", "title": "Team A"},
                },
            )
        if p == "/v1/teaching/courses/MOD/2025-WS/groups":
            return httpx.Response(200, json=[{"uuid": "g1", "title": "Team A", "open_reviews": 1}])
        if p == "/v1/teaching/courses/MOD/2025-WS/exam-dates/42":
            return httpx.Response(200, json={"id": 42, "date_time": "2026-02-01T10:00:00Z", "grade": 1.7})
        if p == "/v1/teaching/theses" and request.method == "POST":
            return httpx.Response(201, json={"id": 9})
        return httpx.Response(200, json={"ok": True})

    client = _mock_client(handler, token="jwt")
    try:
        rows = await client.teaching.get_students("MOD", "2025-WS")
        assert rows[0].grade.value == 1.3
        st = await client.teaching.get_student("MOD", "2025-WS", "ab1234")
        assert st.group is not None and st.group.uuid == "g1"
        await client.teaching.set_student_grade(
            "MOD", "2025-WS", "ab1234", GradeEntry(grade=1.3, status="graded", feedback="Great")
        )
        groups = await client.teaching.get_groups("MOD", "2025-WS")
        assert groups[0].open_reviews == 1
        await client.teaching.set_group_grade(
            "MOD", "2025-WS", "g1", GroupGradeEntry(grade=1.7, status="graded")
        )
        ed = await client.teaching.get_exam_date("MOD", "2025-WS", 42)
        assert ed.id == 42
        await client.teaching.set_exam_result("MOD", "2025-WS", 42, ExamResult(grade=1.7, feedback="Good"))

        await client.teaching.search_students("Ada")
        await client.teaching.search_teachers("Schmidt")

        await client.teaching.get_internships(scope="all", to_review_only=True, query="Ada")
        await client.teaching.get_internship(10)
        await client.teaching.accept_internship_document(10, "contract")
        await client.teaching.reject_internship_document(10, "report", "Missing signature")
        await client.teaching.set_internship_fast_track_deadline(10, "2026-03-01")
        await client.teaching.set_internship_note(10, "instructor_notes", "Looks good")
        await client.teaching.set_internship_workflow_status(10, "accepted")

        await client.teaching.get_theses(status="registered", role="first")
        await client.teaching.create_thesis("ab1234", "INFB", "2026-03-01", title="AI Study")
        await client.teaching.get_thesis(9)
        await client.teaching.update_thesis(9, grade="1.0", confidential=False)
        await client.teaching.set_thesis_checklist_item(9, "expose", True)
        await client.teaching.set_thesis_status(9, "submitted")
    finally:
        await client.client.aclose()

    assert len(seen) == 22
    assert seen[9][2] == {"scope": "all", "to_review_only": "true", "query": "Ada"}


# -- Batch 4: SelfServiceClient (all 34 methods / 36 routes) ---------------------------


@pytest.mark.asyncio
async def test_self_service_client_all_endpoints():
    seen: list[tuple[str, str, dict[str, str]]] = []
    student_json = {
        "iz_id": "ab1234",
        "firstname": "Ada",
        "lastname": "Lovelace",
        "full_name": "Ada Lovelace",
    }
    group_json = {"id": 1, "group_uuid": "g1", "title": "Team A", "students": [student_json]}
    acc_json = {
        "id": 5,
        "deadline": {"id": "d1", "semantic_id": "dl-1", "title": "Milestone 1", "title_short": "M1"},
        "status": "submitted",
    }
    exam_json = {"id": 8, "date_time": "2026-02-10T10:00:00Z", "status": "booked"}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, dict(request.url.params)))
        m, p = request.method, request.url.path
        if p == "/v1/all/students":
            return httpx.Response(200, json=[student_json] if m == "GET" else {"ok": True})
        if p == "/v1/all/students/search":
            return httpx.Response(200, json=[student_json])
        if p == "/v1/all/students/ab1234":
            return httpx.Response(200, json=student_json if m == "GET" else {"deleted": True})
        if p == "/v1/students/MOD/2025-WS":
            return httpx.Response(200, json=[student_json] if m == "GET" else True)
        if p == "/v1/students/MOD/2025-WS/ab1234":
            return httpx.Response(200, json=student_json if m == "GET" else {"ok": True})
        if "/deadline-accomplishments" in p:
            if p.endswith("/deadline-accomplishments") or p.endswith("/open"):
                return httpx.Response(200, json=[acc_json])
            return httpx.Response(200, json=acc_json)
        if p.endswith("/exam-date"):
            return httpx.Response(200, json=exam_json)
        if p == "/v1/groups/MOD/2025-WS":
            return httpx.Response(200, json=[group_json] if m == "GET" else group_json)
        if p == "/v1/groups/MOD/2025-WS/search":
            return httpx.Response(200, json=[group_json])
        if p.startswith("/v1/groups/MOD/2025-WS/"):
            return httpx.Response(200, json=group_json)
        if p == "/v1/self-service/MOD/2025-WS/groups":
            return httpx.Response(200, json=[group_json])
        if p == "/v1/self-service/MOD/2025-WS/groups/g1":
            return httpx.Response(200, json=group_json)
        if p == "/v1/self-service/MOD/2025-WS/students":
            return httpx.Response(200, json=[student_json])
        if p == "/v1/self-service/MOD/2025-WS/students/ab1234":
            return httpx.Response(200, json={**student_json, "group": group_json})
        raise AssertionError(f"Unexpected {m} {p}")

    st = Student(iz_id="ab1234", firstname="Ada", lastname="Lovelace")
    grp = StudentGroup(group_uuid="g1", title="Team A")
    fb = DeadlineAccomplishmentFeedback(feedback="Well done", progress_evaluation="excellent")
    ed = ExamDate(date_time="2026-02-10T10:00:00Z", status=ExamStatus.BOOKED)

    client = _mock_client(handler, token="jwt")
    try:
        # Global students (6)
        assert len(await client.self_service.get_all_students()) == 1
        await client.self_service.create_student(st)
        await client.self_service.update_student(st)
        assert len(await client.self_service.search_all_students("Ada")) == 1
        assert (await client.self_service.get_student_by_iz("ab1234")).iz_id == "ab1234"
        await client.self_service.delete_student_by_iz("ab1234")

        # Course students (11)
        assert len(await client.self_service.get_course_students("MOD", "2025-WS")) == 1
        assert await client.self_service.add_course_student("MOD", "2025-WS", st) is True
        await client.self_service.get_course_student("MOD", "2025-WS", "ab1234")
        await client.self_service.put_course_student("MOD", "2025-WS", "ab1234", st)
        await client.self_service.patch_course_student("MOD", "2025-WS", "ab1234", st)
        await client.self_service.remove_course_student("MOD", "2025-WS", "ab1234")
        await client.self_service.get_student_deadline_accomplishments("MOD", "2025-WS", "ab1234")
        await client.self_service.submit_student_deadline_accomplishment(
            "MOD", "2025-WS", "ab1234", "d1", upload_url="https://example.org/u"
        )
        await client.self_service.give_student_deadline_feedback("MOD", "2025-WS", "ab1234", "d1", fb)
        assert (await client.self_service.get_student_exam_date("MOD", "2025-WS", "ab1234")).status == ExamStatus.BOOKED
        await client.self_service.set_student_exam_date("MOD", "2025-WS", "ab1234", ed)

        # Course groups (12)
        await client.self_service.get_groups("MOD", "2025-WS")
        await client.self_service.create_group("MOD", "2025-WS", grp)
        await client.self_service.search_groups("MOD", "2025-WS", "Team")
        await client.self_service.get_group("MOD", "2025-WS", "g1")
        await client.self_service.update_group("MOD", "2025-WS", "g1", grp)
        await client.self_service.add_student_to_group("MOD", "2025-WS", "g1", "ab1234")
        await client.self_service.remove_student_from_group("MOD", "2025-WS", "g1", "ab1234")
        await client.self_service.add_group_achievement("MOD", "2025-WS", "g1", "ach1")
        await client.self_service.remove_group_achievement("MOD", "2025-WS", "g1", "ach1")
        await client.self_service.get_group_deadline_accomplishments("MOD", "2025-WS", "g1")
        await client.self_service.submit_group_deadline_accomplishment(
            "MOD", "2025-WS", "g1", "d1", upload_url="https://example.org/g"
        )
        await client.self_service.give_group_deadline_feedback("MOD", "2025-WS", "g1", "d1", fb)

        # Self-service views (4) + open deadline accomplishments (1)
        await client.self_service.get_self_service_groups("MOD", "2025-WS")
        await client.self_service.get_self_service_group("MOD", "2025-WS", "g1")
        await client.self_service.find_self_service_students("MOD", "2025-WS", "Ada", "Lovelace")
        swg = await client.self_service.get_self_service_student("MOD", "2025-WS", "ab1234")
        assert swg.group.group_uuid == "g1"
        await client.self_service.get_open_deadline_accomplishments("MOD", "2025-WS")
    finally:
        await client.client.aclose()

    assert len(seen) == 34
    assert ("PUT", "/v1/groups/MOD/2025-WS/groups/g1/achievement", {"achievement": "ach1"}) in seen
    assert ("DELETE", "/v1/groups/MOD/2025-WS/g1/achievement", {"achievement": "ach1"}) in seen


# -- MatrixClient (5 endpoints) --------------------------------------------------------


@pytest.mark.asyncio
async def test_matrix_client_all_endpoints():
    seen: list[tuple[str, str, dict[str, str], str | None, bytes]] = []
    hit = {
        "user_id": "@scha0001:matrix.h-ka.de",
        "display_name": "Prof. Dr. Andreas Schmidt",
        "iz": "scha0001",
        "title": "Prof. Dr.",
        "first_name": "Andreas",
        "last_name": "Schmidt",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(
            (
                request.method,
                request.url.path,
                dict(request.url.params),
                request.headers.get("content-type"),
                request.content,
            )
        )
        p = request.url.path
        if p in ("/v1/matrix/messages", "/v1/matrix/room-messages", "/v1/matrix/user-messages"):
            return httpx.Response(200, json={"event_id": "$ev1"})
        if p == "/v1/matrix/users":
            return httpx.Response(200, json={"results": [hit], "limited": False})
        if p == "/v1/matrix/users/scha0001":
            return httpx.Response(200, json=hit)
        raise AssertionError(f"Unexpected {request.method} {p}")

    client = _mock_client(handler, token="jwt")
    try:
        r1 = await client.matrix.send_message("ab1234", "Hello **world**", format="markdown")
        assert r1 == {"event_id": "$ev1"}
        r2 = await client.matrix.send_room_message("!room:h-ka.de", "Reminder")
        assert r2 == {"event_id": "$ev1"}
        r3 = await client.matrix.send_user_message("ab1234", "**Hi**", sender="scha0001")
        assert r3 == {"event_id": "$ev1"}
        search = await client.matrix.search_users("Schmidt", limit=5)
        assert search.limited is False
        assert search.results[0].iz == "scha0001"
        user = await client.matrix.get_user("scha0001")
        assert user.last_name == "Schmidt"
    finally:
        await client.client.aclose()

    assert len(seen) == 5
    assert seen[0][2] == {"target": "ab1234", "format": "markdown"}
    assert seen[0][3] == "text/plain; charset=utf-8"
    assert seen[0][4] == b"Hello **world**"
    assert seen[1][2] == {"room": "!room:h-ka.de"}
    assert seen[1][4] == b"Reminder"
    assert json.loads(seen[2][4].decode()) == {
        "recipient": "ab1234",
        "message": "**Hi**",
        "sender": "scha0001",
    }
    assert seen[3][2] == {"q": "Schmidt", "limit": "5"}


# -- FsClient (11 endpoints) -----------------------------------------------------------


@pytest.mark.asyncio
async def test_fs_client_all_11_endpoints():
    seen: list[tuple[str, str, dict[str, str], bytes]] = []
    entry = {
        "name": "notes.md",
        "path": "/MOD/notes.md",
        "is_dir": False,
        "size": 12,
        "content_type": "text/markdown",
        "writable": True,
        "supports_history": True,
        "supports_copy": True,
        "material_type": "user_notes",
    }
    rev = {"ref": "abc123", "message": "Initial", "author": "ab1234", "date": "2025-10-01T10:00:00Z"}
    hit = {
        "path": "/MOD/slides.pdf",
        "name": "slides.pdf",
        "score": 0.91,
        "snippet": "ER modeling...",
        "source": "qdrant",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, dict(request.url.params), request.content))
        p = request.url.path
        if p == "/v1/fs/list":
            return httpx.Response(200, json=[entry])
        if p in ("/v1/fs/stat", "/v1/fs/write", "/v1/fs/mkdir", "/v1/fs/move", "/v1/fs/copy", "/v1/fs/restore"):
            return httpx.Response(200, json=entry)
        if p == "/v1/fs/download":
            return httpx.Response(200, content=b"# Hello file", headers={"content-type": "text/markdown"})
        if p == "/v1/fs/delete":
            return httpx.Response(200, json={"deleted": True})
        if p == "/v1/fs/history":
            return httpx.Response(200, json=[rev])
        if p == "/v1/fs/semantic-search":
            return httpx.Response(200, json=[hit])
        raise AssertionError(f"Unexpected {request.method} {p}")

    client = _mock_client(handler, token="jwt")
    try:
        listed = await client.fs.list("/MOD", lang="de")
        assert listed[0].material_type == "user_notes"
        st = await client.fs.stat("/MOD/notes.md")
        assert st.writable is True
        raw = await client.fs.download("/MOD/notes.md")
        assert raw == b"# Hello file"
        written = await client.fs.write(
            "/MOD/notes.md", "# Updated", content_type="text/markdown", lang="de"
        )
        assert written.path == "/MOD/notes.md"
        await client.fs.mkdir("/MOD/sub")
        await client.fs.move("/MOD/notes.md", "/MOD/sub/notes.md")
        await client.fs.copy("/MOD/sub/notes.md", "/MOD/copy.md")
        hist = await client.fs.history("/MOD/notes.md", limit=5)
        assert hist[0].ref == "abc123"
        await client.fs.restore("/MOD/notes.md", "abc123")
        hits = await client.fs.semantic_search("ER modeling", limit=10, lang="en")
        assert hits[0].score == 0.91
        deleted = await client.fs.delete("/MOD/copy.md")
        assert deleted == {"deleted": True}
    finally:
        await client.client.aclose()

    assert len(seen) == 11
    assert seen[0][:3] == ("GET", "/v1/fs/list", {"path": "/MOD", "lang": "de"})
    assert seen[3] == ("PUT", "/v1/fs/write", {"path": "/MOD/notes.md", "lang": "de"}, b"# Updated")
    assert seen[5][:3] == (
        "POST",
        "/v1/fs/move",
        {"from_path": "/MOD/notes.md", "to_path": "/MOD/sub/notes.md"},
    )
    assert seen[8][:3] == ("POST", "/v1/fs/restore", {"path": "/MOD/notes.md", "ref": "abc123"})
    assert seen[9][:3] == (
        "GET",
        "/v1/fs/semantic-search",
        {"q": "ER modeling", "limit": "10", "lang": "en"},
    )
