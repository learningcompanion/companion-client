from typing import Any, AsyncGenerator

import pytest
import pytest_asyncio
from companion_client.client import CompanionClient
from companion_client.model.enum import SlotType
from companion_client.model.material import Material
from companion_client.model.query import MaterialQuery, SimpleMaterialQuery, SlotQuery

from companion_client.model.course_structure import (
    CourseInstance,
    CourseInstanceSlot,
)

# Public companion API (dev may be unavailable); unauthenticated catalog endpoints.
BASE_URL = "https://companion-api.hka-cloud.de/v1"
COURSE = "MOD"
SEMESTER = "2025-WS"


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[CompanionClient, Any]:
    yield CompanionClient(base_url=BASE_URL)


@pytest.mark.asyncio
async def test_get_material_types(client: CompanionClient):
    result = await client.get_material_types()
    assert len(result) > 0
    assert result[0].material_type


@pytest.mark.asyncio
async def test_get_slot_types(client: CompanionClient):
    result = await client.get_slot_types()
    assert len(result) > 0
    assert result[0].sort is not None


@pytest.mark.asyncio
async def test_get_semesters(client: CompanionClient):
    result = await client.get_semesters()
    assert len(result) > 0


@pytest.mark.asyncio
async def test_get_latest_semester(client: CompanionClient):
    result = await client.get_latest_semester()
    assert result


@pytest.mark.asyncio
async def test_get_current_semester(client: CompanionClient):
    result = await client.get_current_semester()
    assert result


@pytest.mark.asyncio
async def test_get_courses(client: CompanionClient):
    result = await client.get_courses()
    assert len(result) > 0
    assert all(hasattr(c, "is_legacy") for c in result)
    assert all(hasattr(c, "mcp_url") for c in result)
    with_legacy = await client.get_courses(include_legacy=True)
    assert len(with_legacy) >= len(result)


@pytest.mark.asyncio
async def test_get_courses_in_semester(client: CompanionClient):
    result = await client.get_courses_in_semester(SEMESTER, include_legacy=True)
    assert len(result) > 0
    assert all(isinstance(ci, CourseInstance) for ci in result)


@pytest.mark.asyncio
async def test_get_course(client: CompanionClient):
    result = await client.get_course(COURSE)
    assert result.course_short == COURSE
    assert result.show_thinking is not None


@pytest.mark.asyncio
async def test_get_default_lang(client: CompanionClient):
    result = await client.get_default_lang(COURSE)
    assert result == "de"


@pytest.mark.asyncio
async def test_get_course_instance(client: CompanionClient):
    result = await client.get_course_instance(COURSE, SEMESTER)
    assert isinstance(result, CourseInstance)
    assert result.id
    assert result.semester == SEMESTER
    assert result.catalog_status in {"full", "cooperating", "other"}
    assert result.course_description.course_short == COURSE


@pytest.mark.asyncio
async def test_get_course_instance_latest(client: CompanionClient):
    result = await client.get_course_instance(COURSE, SEMESTER, latest=True)
    assert isinstance(result, CourseInstance)
    assert result.id
    assert result.semester
    assert result.course_description.course_short == COURSE


@pytest.mark.asyncio
async def test_get_slot(client: CompanionClient):
    slots = await client.get_slots(SlotQuery(course=COURSE, semester=SEMESTER))
    assert len(slots) > 0
    result = await client.get_slot(slots[0].id)
    assert isinstance(result, CourseInstanceSlot)
    assert result.uri


@pytest.mark.asyncio
async def test_get_slots(client: CompanionClient):
    query = SlotQuery(course=COURSE, semester=SEMESTER)
    result = await client.get_slots(query)
    assert len(result) > 0
    assert result[0].place in {"online", "hybrid", "in-person"}


@pytest.mark.asyncio
async def test_get_recent_slots(client: CompanionClient):
    query = SlotQuery(course=COURSE, semester=SEMESTER)
    result = await client.get_recent_slots(query)
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_get_upcoming_slots(client: CompanionClient):
    query = SlotQuery(course=COURSE, semester=SEMESTER)
    result = await client.get_upcoming_slots(query)
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_get_topics(client: CompanionClient):
    result = await client.get_topics(COURSE)
    assert len(result) > 0
    assert result[0].uri or result[0].id


@pytest.mark.asyncio
async def test_get_materials(client: CompanionClient):
    query = MaterialQuery(course=COURSE, semester=SEMESTER)
    result = await client.get_materials(query)
    assert len(result) > 0
    assert result[0].qid
    assert result[0].display_title_


@pytest.mark.asyncio
async def test_get_material(client: CompanionClient):
    materials = await client.get_materials(MaterialQuery(course=COURSE, semester=SEMESTER, limit=1))
    assert materials
    result = await client.get_material(materials[0].qid)
    assert isinstance(result, Material)


@pytest.mark.asyncio
async def test_get_material_for_courseslot(client: CompanionClient):
    slots = await client.get_slots(SlotQuery(course=COURSE, semester=SEMESTER))
    assert slots
    result = await client.get_material_for_courseslot(slots[0].id)
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_get_grouped_materials_by_topic(client: CompanionClient):
    query = SimpleMaterialQuery(course=COURSE, semester=SEMESTER)
    result = await client.get_grouped_materials_by_topic(query)
    assert len(result) > 0


@pytest.mark.asyncio
async def test_get_grouped_materials_by_section(client: CompanionClient):
    query = SimpleMaterialQuery(course=COURSE, semester=SEMESTER)
    result = await client.get_grouped_materials_by_section(query)
    assert len(result) > 0


@pytest.mark.asyncio
async def test_get_grouped_materials_by_slot(client: CompanionClient):
    query = SimpleMaterialQuery(course=COURSE, semester=SEMESTER, slot_type=SlotType.LECTURE)
    result = await client.get_grouped_materials_by_slot(query)
    assert result.groups or result.materials
    if result.groups:
        sample = next(iter(result.groups.values()))
        assert sample.title is not None


@pytest.mark.asyncio
async def test_get_sections(client: CompanionClient):
    result = await client.get_sections(COURSE, SEMESTER)
    assert len(result) > 0


@pytest.mark.asyncio
async def test_raumzeit_public_endpoints(client: CompanionClient):
    departments = await client.raumzeit.get_departments()
    assert len(departments) > 0
    programmes = await client.raumzeit.get_study_programmes()
    assert len(programmes) > 0
    events = await client.raumzeit.get_events(semester=SEMESTER)
    assert isinstance(events, list)
    rooms = await client.raumzeit.get_iwi_rooms()
    assert isinstance(rooms, list)


@pytest.mark.asyncio
async def test_public_catalog_batch2_endpoints(client: CompanionClient):
    item_kinds = await client.get_item_kinds()
    assert len(item_kinds) > 0

    deadlines = await client.get_deadlines(COURSE, SEMESTER)
    assert isinstance(deadlines, list)

    questions = await client.get_questions(COURSE, SEMESTER)
    assert isinstance(questions, list)

    journey = await client.get_journey(COURSE, SEMESTER)
    assert isinstance(journey, list)

    todos = await client.get_todos(COURSE, SEMESTER)
    assert isinstance(todos, list)

    sections = await client.get_sections(COURSE, SEMESTER)
    assert len(sections) > 0
    overview = await client.get_section_overview(COURSE, SEMESTER, sections[0].seqno)
    assert overview.title

    found_slots = await client.search_slots(SlotQuery(course=COURSE, semester=SEMESTER, limit=2))
    assert len(found_slots) > 0

    materials = await client.get_materials(
        MaterialQuery(course=COURSE, semester=SEMESTER, limit=1)
    )
    assert len(materials) > 0
    by_qid = await client.get_material_by_qid(materials[0].qid)
    assert by_qid.qid == materials[0].qid

    chunks = await client.admin.get_chunks(COURSE, SEMESTER, materials[0].qid)
    assert isinstance(chunks, list)
    mstats = await client.admin.get_material_stats(COURSE, SEMESTER, materials[0].qid)
    assert mstats.material.qid == materials[0].qid
