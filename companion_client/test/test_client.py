from typing import Any

import httpx
import pytest

from companion_client.client import CompanionClient
from companion_client.model.course_structure import CourseInstance

BASE_URL = "https://companion.example/v1"


def _course_instance_payload(course: str, semester: str) -> dict[str, Any]:
    return {
        "id": 1,
        "course": course,
        "semester": semester,
        "course_description": {
            "course_short": course,
            "course_long": "Modellierung",
            "default_language": "de",
        },
    }


def _mock_client(handler: Any) -> CompanionClient:
    client = CompanionClient(base_url=BASE_URL)
    client.client = httpx.AsyncClient(
        base_url=BASE_URL,
        transport=httpx.MockTransport(handler),
    )
    return client


@pytest.mark.asyncio
async def test_get_course_instance_default_omits_latest():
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
async def test_get_course_instance_latest_true_sends_param_and_falls_back():
    seen_requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_requests.append(request)
        if request.url.params.get("latest") == "true":
            return httpx.Response(200, json=_course_instance_payload("MOD", "2025-WS"))
        return httpx.Response(404, json={"detail": "Course instance not found"})

    client = _mock_client(handler)
    try:
        result = await client.get_course_instance("MOD", "2099-WS", latest=True)
    finally:
        await client.client.aclose()

    assert isinstance(result, CourseInstance)
    assert result.semester == "2025-WS"
    assert len(seen_requests) == 1
    assert seen_requests[0].url.path == "/v1/course/MOD/2099-WS"
    assert seen_requests[0].url.params.get("latest") == "true"
