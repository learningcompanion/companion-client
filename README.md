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

Authenticated endpoints (e.g. `/prompts`) need a bearer token:

```python
client = CompanionClient(base_url, token="...")
prompts = await client.get_prompts("MOD")
```
