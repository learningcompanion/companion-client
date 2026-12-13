from __future__ import annotations

import json
from collections.abc import AsyncIterator, Sequence
from typing import TYPE_CHECKING, Any, Literal

from pydantic import validate_call

from companion_client.model.chat import (
    ChatAnswer,
    ChatRequest,
    ChatStreamEvent,
    ThreadHistory,
    ThreadSummary,
)
from companion_client.model.me import (
    CreateGroupRequest,
    GroupMeeting,
    GroupMeetingCreate,
    GroupMeetingUpdate,
    GroupView,
    JoinGroupRequest,
    LegacyResultRequest,
    MyPresentationBooking,
    OpenPresentationSlot,
    PresentationSlotRequest,
    TaughtCourseOption,
    UpdateGroupRequest,
    WpfAssignmentRequest,
)

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


def _drop_none(data: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in data.items() if v is not None}


class MeClient:
    """Client for `/v1/me/*` FlexiLearn & legacy-course endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    # -- Course discovery & membership -------------------------------------------------

    @validate_call
    async def search_courses(
        self,
        *,
        query: str | None = None,
        programme: str | None = None,
        semester: str | None = None,
        only_joined: bool = False,
        semantic: bool = False,
    ) -> Any:
        return await self._parent._get_json(
            "/me/courses/search",
            params={
                "query": query,
                "programme": programme,
                "semester": semester,
                "only_joined": True if only_joined else None,
                "semantic": True if semantic else None,
            },
        )

    @validate_call
    async def join_course(
        self, course: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._post_json(
            f"/me/courses/{course}/join",
            body=_drop_none({"semester": semester}),
        )

    @validate_call
    async def leave_course(
        self, course: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._post_json(
            f"/me/courses/{course}/leave",
            body=_drop_none({"semester": semester}),
        )

    @validate_call
    async def set_course_group(
        self, course: str, group: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._put_json(
            f"/me/courses/{course}/group",
            body=_drop_none({"group": group, "semester": semester}),
        )

    # -- Legacy course shared metadata & results ---------------------------------------

    @validate_call
    async def get_course_exam_date(
        self, course: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._get_json(
            f"/me/courses/{course}/exam-date",
            params={"semester": semester},
        )

    @validate_call
    async def enter_course_exam_date(
        self,
        course: str,
        date_time: str,
        *,
        semester: str | None = None,
        kind: Literal["exam", "midterm"] = "exam",
    ) -> Any:
        return await self._parent._put_json(
            f"/me/courses/{course}/exam-date",
            body=_drop_none({"date_time": date_time, "semester": semester, "kind": kind}),
        )

    @validate_call
    async def get_course_links(
        self, course: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._get_json(
            f"/me/courses/{course}/links",
            params={"semester": semester},
        )

    @validate_call
    async def enter_course_ilias_url(
        self, course: str, url: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._put_json(
            f"/me/courses/{course}/ilias-url",
            body=_drop_none({"url": url, "semester": semester}),
        )

    @validate_call
    async def enter_course_room_url(
        self, course: str, url: str, *, semester: str | None = None
    ) -> Any:
        return await self._parent._put_json(
            f"/me/courses/{course}/room-url",
            body=_drop_none({"url": url, "semester": semester}),
        )

    @validate_call
    async def record_legacy_result(
        self,
        course: str,
        semester: str,
        result: LegacyResultRequest,
    ) -> None:
        await self._parent._put_no_content(
            f"/me/legacy-courses/{course}/{semester}/result",
            body=result.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def set_legacy_wpf(
        self,
        course: str,
        semester: str,
        category: Literal["I", "W"],
    ) -> None:
        payload = WpfAssignmentRequest(category=category)
        await self._parent._put_no_content(
            f"/me/legacy-courses/{course}/{semester}/wpf",
            body=payload.model_dump(mode="json"),
        )

    # -- Schedule, exams, study state, settings, tasks, todos --------------------------

    @validate_call
    async def get_schedule(
        self,
        *,
        query: str | None = None,
        course: str | None = None,
        semester: str | None = None,
        group: str | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/me/schedule",
            params={
                "query": query,
                "course": course,
                "semester": semester,
                "group": group,
            },
        )

    @validate_call
    async def get_all_schedules(
        self,
        *,
        semester: str | None = None,
        from_date: str | None = None,
        days: int | None = None,
        limit: int | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/me/schedule/all",
            params={
                "semester": semester,
                "from_date": from_date,
                "days": days,
                "limit": limit,
            },
        )

    @validate_call
    async def get_exam_dates(
        self,
        *,
        semester: str | None = None,
        limit: int | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/me/exam-dates",
            params={"semester": semester, "limit": limit},
        )

    @validate_call
    async def get_study_state(self) -> Any:
        return await self._parent._get_json("/me/study-state")

    @validate_call
    async def get_settings(self) -> Any:
        return await self._parent._get_json("/me/settings")

    @validate_call
    async def update_settings(
        self,
        *,
        study_programme: str | None = None,
        semester_in_programme: int | None = None,
        semester_group: str | None = None,
        preferred_language: Literal["de", "en", "auto"] | None = None,
        study_programme_version: str | None = None,
        study_programme_variant: str | None = None,
        study_programme_start: str | None = None,
        slot: str | None = None,
        slot_options: list[str] | None = None,
    ) -> Any:
        return await self._parent._put_json(
            "/me/settings",
            body=_drop_none(
                {
                    "study_programme": study_programme,
                    "semester_in_programme": semester_in_programme,
                    "semester_group": semester_group,
                    "preferred_language": preferred_language,
                    "study_programme_version": study_programme_version,
                    "study_programme_variant": study_programme_variant,
                    "study_programme_start": study_programme_start,
                    "slot": slot,
                    "slot_options": slot_options,
                }
            ),
        )

    @validate_call
    async def get_tasks(
        self,
        *,
        course: str | None = None,
        semester: str | None = None,
        only_open: bool | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/me/tasks",
            params={
                "course": course,
                "semester": semester,
                "only_open": only_open,
            },
        )

    @validate_call
    async def get_all_tasks(
        self,
        *,
        semester: str | None = None,
        only_open: bool | None = None,
        limit: int | None = None,
    ) -> Any:
        return await self._parent._get_json(
            "/me/tasks/all",
            params={
                "semester": semester,
                "only_open": only_open,
                "limit": limit,
            },
        )

    @validate_call
    async def complete_task(
        self,
        kind: str,
        task_id: str,
        *,
        course: str | None = None,
        semester: str | None = None,
        done: bool = True,
    ) -> Any:
        return await self._parent._post_json(
            "/me/tasks/complete",
            body=_drop_none(
                {
                    "kind": kind,
                    "task_id": task_id,
                    "course": course,
                    "semester": semester,
                    "done": done,
                }
            ),
        )

    @validate_call
    async def add_todo(
        self,
        title: str,
        *,
        course: str | None = None,
        description: str | None = None,
        due: str | None = None,
        semester: str | None = None,
    ) -> Any:
        return await self._parent._post_json(
            "/me/todos",
            body=_drop_none(
                {
                    "title": title,
                    "course": course,
                    "description": description,
                    "due": due,
                    "semester": semester,
                }
            ),
        )

    # -- Course project group, meetings & presentation slots ---------------------------

    @validate_call
    async def get_group(self, course: str, semester: str) -> GroupView:
        return await self._parent._get_model(
            f"/me/courses/{course}/{semester}/group", GroupView
        )

    @validate_call
    async def create_group(
        self, course: str, semester: str, *, title: str = ""
    ) -> GroupView:
        payload = CreateGroupRequest(title=title)
        return await self._parent._post_model(
            f"/me/courses/{course}/{semester}/group",
            GroupView,
            body=payload.model_dump(mode="json"),
        )

    @validate_call
    async def join_group(self, course: str, semester: str, uuid: str) -> GroupView:
        payload = JoinGroupRequest(uuid=uuid)
        return await self._parent._put_model(
            f"/me/courses/{course}/{semester}/group",
            GroupView,
            body=payload.model_dump(mode="json"),
        )

    @validate_call
    async def update_group(
        self, course: str, semester: str, update: UpdateGroupRequest
    ) -> GroupView:
        return await self._parent._patch_model(
            f"/me/courses/{course}/{semester}/group",
            GroupView,
            body=update.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def leave_group(self, course: str, semester: str) -> None:
        await self._parent._delete(f"/me/courses/{course}/{semester}/group")

    @validate_call
    async def get_group_meetings(
        self,
        course: str,
        semester: str,
        *,
        from_date: str | None = None,
        to_date: str | None = None,
    ) -> Sequence[GroupMeeting]:
        return await self._parent._get_model_list(
            f"/me/courses/{course}/{semester}/group/meetings",
            GroupMeeting,
            params={"from": from_date, "to": to_date},
        )

    @validate_call
    async def create_group_meeting(
        self, course: str, semester: str, meeting: GroupMeetingCreate
    ) -> GroupMeeting:
        return await self._parent._post_model(
            f"/me/courses/{course}/{semester}/group/meetings",
            GroupMeeting,
            body=meeting.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def get_group_meeting(
        self, course: str, semester: str, meeting_id: int
    ) -> GroupMeeting:
        return await self._parent._get_model(
            f"/me/courses/{course}/{semester}/group/meetings/{meeting_id}",
            GroupMeeting,
        )

    @validate_call
    async def update_group_meeting(
        self,
        course: str,
        semester: str,
        meeting_id: int,
        update: GroupMeetingUpdate,
    ) -> GroupMeeting:
        return await self._parent._patch_model(
            f"/me/courses/{course}/{semester}/group/meetings/{meeting_id}",
            GroupMeeting,
            body=update.model_dump(mode="json", exclude_none=True),
        )

    @validate_call
    async def delete_group_meeting(
        self, course: str, semester: str, meeting_id: int
    ) -> None:
        await self._parent._delete(
            f"/me/courses/{course}/{semester}/group/meetings/{meeting_id}"
        )

    @validate_call
    async def get_open_presentation_slots(
        self, course: str, semester: str
    ) -> Sequence[OpenPresentationSlot]:
        return await self._parent._get_model_list(
            f"/me/courses/{course}/{semester}/group/presentation-slots",
            OpenPresentationSlot,
        )

    @validate_call
    async def get_presentation_slot(
        self, course: str, semester: str
    ) -> MyPresentationBooking:
        return await self._parent._get_model(
            f"/me/courses/{course}/{semester}/group/presentation-slot",
            MyPresentationBooking,
        )

    @validate_call
    async def book_presentation_slot(
        self, course: str, semester: str, slot_id: int
    ) -> MyPresentationBooking:
        payload = PresentationSlotRequest(slot_id=slot_id)
        return await self._parent._put_model(
            f"/me/courses/{course}/{semester}/group/presentation-slot",
            MyPresentationBooking,
            body=payload.model_dump(mode="json"),
        )

    @validate_call
    async def cancel_presentation_slot(self, course: str, semester: str) -> None:
        await self._parent._delete(
            f"/me/courses/{course}/{semester}/group/presentation-slot"
        )

    # -- FlexiLearn assistant chat (HTTP & SSE) ----------------------------------------

    @validate_call
    async def chat(
        self,
        message: str,
        *,
        conversation_id: str | None = None,
        thread_id: str | None = None,
    ) -> ChatAnswer:
        payload = ChatRequest(
            message=message,
            conversation_id=conversation_id,
            thread_id=thread_id,
        )
        return await self._parent._post_model(
            "/me/chat",
            ChatAnswer,
            body=payload.model_dump(mode="json", exclude_none=True),
        )

    async def stream_chat(
        self,
        message: str,
        *,
        conversation_id: str | None = None,
        thread_id: str | None = None,
    ) -> AsyncIterator[ChatStreamEvent]:
        """Stream server-sent events from ``POST /v1/me/chat/stream``."""
        payload = ChatRequest(
            message=message,
            conversation_id=conversation_id,
            thread_id=thread_id,
        )
        async with self._parent.client.stream(
            "POST",
            "/me/chat/stream",
            json=payload.model_dump(mode="json", exclude_none=True),
            headers={"Accept": "text/event-stream"},
        ) as response:
            response.raise_for_status()
            event_name = "message"
            data_lines: list[str] = []

            async for line in response.aiter_lines():
                if line == "":
                    if data_lines:
                        raw = "\n".join(data_lines)
                        try:
                            parsed: Any = json.loads(raw)
                        except json.JSONDecodeError:
                            parsed = raw
                        yield ChatStreamEvent(event=event_name, data=parsed, raw=raw)
                        event_name = "message"
                        data_lines = []
                    continue
                if line.startswith(":"):
                    continue
                if line.startswith("event:"):
                    event_name = line[6:].strip() or "message"
                elif line.startswith("data:"):
                    data_lines.append(line[5:].lstrip(" "))

            if data_lines:
                raw = "\n".join(data_lines)
                try:
                    parsed = json.loads(raw)
                except json.JSONDecodeError:
                    parsed = raw
                yield ChatStreamEvent(event=event_name, data=parsed, raw=raw)

    @validate_call
    async def get_chat_threads(self, *, limit: int = 50) -> Sequence[ThreadSummary]:
        return await self._parent._get_model_list(
            "/me/chat/threads",
            ThreadSummary,
            params={"limit": limit},
        )

    @validate_call
    async def get_chat_thread(
        self, thread_id: str, *, limit: int = 200
    ) -> ThreadHistory:
        return await self._parent._get_model(
            f"/me/chat/threads/{thread_id}",
            ThreadHistory,
            params={"limit": limit},
        )

    @validate_call
    async def delete_chat_thread(self, thread_id: str) -> None:
        await self._parent._delete(f"/me/chat/threads/{thread_id}")


class TeachingClient:
    """Client for `/v1/teaching/*` legacy-course & course-list endpoints (bearer token required)."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    @validate_call
    async def get_courses(
        self, *, semester: str | None = None
    ) -> Sequence[TaughtCourseOption]:
        return await self._parent._get_model_list(
            "/teaching/courses",
            TaughtCourseOption,
            params={"semester": semester},
        )

    @validate_call
    async def confirm_legacy_cooperation(self, course: str, semester: str) -> None:
        await self._parent._post_no_content(
            f"/teaching/legacy-courses/{course}/{semester}/cooperation"
        )
