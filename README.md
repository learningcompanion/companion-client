# Learning Companion API Client

Python client for the Learning Companion `/v1` API.

Models track the Companion OpenAPI schemas (Companion `8.34+` / 2026 API), including
legacy-course fields (`is_legacy`, `include_legacy`, `midterm_date*`, `variants`,
umbrella thesis/internship metadata, `complementary_programmes`), MCP URLs,
elective metadata, and computed catalog fields on course instances.

## Basic usage

```python
from companion_client import CompanionClient

client = CompanionClient("https://companion-api.hka-cloud.de/v1")
courses = await client.get_courses(include_legacy=True)
instances = await client.get_courses_in_semester("2025-WS", include_legacy=True)
mod = await client.get_course_instance("MOD", "2025-WS")
topics = await client.get_topics("MOD", semester="2025-WS")
```

`get_course_instance` requests the exact semester by default and raises
`httpx.HTTPStatusError` (404) if no instance exists for that semester. Pass
`latest=True` to fall back to the most recent available semester (check
`semester` on the returned `CourseInstance`), and `include_legacy=True` to include
Postgres-backed legacy courses:

```python
mod = await client.get_course_instance(
    "MOD", "2025-WS", include_legacy=True, latest=True
)
print(mod.semester)
```

## Sub-clients (`curriculum`, `study_info`, `raumzeit`, `me`, `tasks`, `teaching`, `self_service`, `admin`, `matrix`, `fs`, `gpt`)

Domain-specific APIs are exposed as sub-clients sharing the same `httpx.AsyncClient`
and bearer token:

```python
# Public catalog & RaumZeit endpoints
departments = await client.raumzeit.get_departments()
journey = await client.get_journey("MOD", "2025-WS")
deadlines = await client.get_deadlines("MOD", "2025-WS")

# Authenticated endpoints require a bearer token
authed = CompanionClient(base_url, token="...")
prompts = await authed.get_prompts("MOD")
programmes = await authed.curriculum.get_programmes(faculty="IWI")
course_info = await authed.study_info.get_course("IIBB101")
hits = await authed.me.search_courses(query="Modellierung", semantic=True)
answer = await authed.me.chat("When is my next MOD deadline?")
async for event in authed.me.stream_chat("Summarize the last lecture"):
    print(event.event, event.data)
user_slots = await authed.tasks.get_user_slots("IIBB101", "2025-WS")
gpt_reply = await authed.gpt.chat("MOD", "Explain ER cardinality")
taught = await authed.teaching.get_courses(semester="2025-WS")
students = await authed.teaching.get_students("MOD", "2025-WS")
groups = await authed.self_service.get_groups("MOD", "2025-WS")
usage = await authed.admin.get_llm_usage(course="MOD", semester="2025-WS")
users = await authed.matrix.search_users("Schmidt")
entries = await authed.fs.list("/MOD")
```
