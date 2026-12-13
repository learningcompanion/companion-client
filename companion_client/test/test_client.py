import json
from typing import Any

import httpx
import pendulum
import pytest

from companion_client.client import CompanionClient
from companion_client.model.course_structure import CourseInstance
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
