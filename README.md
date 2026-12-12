# Learning Companion API Client

Python client for the Learning Companion `/v1` API.

Models track the companion OpenAPI schemas (companion 7.13+ / 2026 API), including
legacy-course fields (`is_legacy`, `include_legacy`), MCP URLs, elective metadata,
and computed catalog fields on course instances.

```python
from companion_client.client import CompanionClient

client = CompanionClient("https://companion-api.hka-cloud.de/v1")
courses = await client.get_courses()
mod = await client.get_course_instance("MOD", "2025-WS")
```

`get_course_instance` requests the exact semester by default and raises
`httpx.HTTPStatusError` (404) if no instance exists for that semester. Pass
`latest=True` to fall back to the most recent available semester (check
`semester` on the returned `CourseInstance`):

```python
mod = await client.get_course_instance("MOD", "2025-WS", latest=True)
print(mod.semester)
```

Authenticated endpoints (e.g. `/prompts`) need a bearer token:

```python
client = CompanionClient(base_url, token="...")
prompts = await client.get_prompts("MOD")
```
