from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import validate_call

from companion_client.model.raumzeit import (
    ConsultationEntry,
    Department,
    Event,
    LecturerInfo,
    LecturerWithCourses,
    LegacyRoomTypeCategory,
    RoomDescription,
    StudyProgramme,
    UniversityCalendarEntry,
)

if TYPE_CHECKING:
    from companion_client.client import CompanionClient


def _iso_dt(value: datetime | str | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return value.isoformat()


class RaumzeitClient:
    """Client for `/v1/raumzeit/*` endpoints."""

    def __init__(self, parent: CompanionClient):
        self._parent = parent

    @validate_call
    async def get_departments(self) -> Sequence[Department]:
        return await self._parent._get_model_list("/raumzeit/departments", Department)

    @validate_call
    async def get_events(
        self, *, semester: str | None = None
    ) -> Sequence[UniversityCalendarEntry]:
        return await self._parent._get_model_list(
            "/raumzeit/events",
            UniversityCalendarEntry,
            params={"semester": semester},
        )

    @validate_call
    async def get_holidays(
        self, *, semester: str | None = None
    ) -> Sequence[UniversityCalendarEntry]:
        return await self._parent._get_model_list(
            "/raumzeit/events/holidays",
            UniversityCalendarEntry,
            params={"semester": semester},
        )

    @validate_call
    async def get_lecturers(self, name: str) -> Sequence[LecturerInfo]:
        return await self._parent._get_model_list(
            "/raumzeit/lecturers",
            LecturerInfo,
            params={"name": name},
        )

    @validate_call
    async def get_lecturers_by_department(
        self, department: str, name: str
    ) -> Sequence[LecturerInfo]:
        return await self._parent._get_model_list(
            f"/raumzeit/lecturers/department/{department}",
            LecturerInfo,
            params={"name": name},
        )

    @validate_call
    async def get_lecturer_courses(
        self, name: str, *, department: str | None = None
    ) -> Sequence[LecturerWithCourses]:
        return await self._parent._get_model_list(
            "/raumzeit/lecturers/courses",
            LecturerWithCourses,
            params={"name": name, "department": department},
        )

    @validate_call
    async def get_consultation_hours(
        self, lecturer: str
    ) -> Sequence[ConsultationEntry]:
        return await self._parent._get_model_list(
            "/raumzeit/lecturers/consultation-hours",
            ConsultationEntry,
            params={"lecturer": lecturer},
        )

    @validate_call
    async def get_iwi_rooms(
        self,
        *,
        room_type: LegacyRoomTypeCategory | str | None = None,
    ) -> Sequence[RoomDescription]:
        return await self._parent._get_model_list(
            "/raumzeit/rooms/iwi",
            RoomDescription,
            params={"room_type": str(room_type) if room_type is not None else None},
        )

    @validate_call
    async def get_rooms(
        self,
        department: str,
        *,
        room_type: LegacyRoomTypeCategory | str | None = None,
    ) -> Sequence[RoomDescription]:
        return await self._parent._get_model_list(
            f"/raumzeit/rooms/{department}",
            RoomDescription,
            params={"room_type": str(room_type) if room_type is not None else None},
        )

    @validate_call
    async def get_study_programmes(
        self, *, department: str | None = None
    ) -> Sequence[StudyProgramme]:
        return await self._parent._get_model_list(
            "/raumzeit/study-programmes",
            StudyProgramme,
            params={"department": department},
        )

    @validate_call
    async def get_course_timetable(
        self,
        course: str,
        study_programme: str,
        semester_in_programme: int,
        group: str,
    ) -> Sequence[Event]:
        return await self._parent._get_model_list(
            f"/raumzeit/timetable/course/{course}/{study_programme}/{semester_in_programme}/{group}",
            Event,
        )

    @validate_call
    async def get_room_timetable(
        self,
        room: str,
        *,
        start_date: datetime | str | None = None,
        end_date: datetime | str | None = None,
    ) -> Sequence[Event]:
        return await self._parent._get_model_list(
            f"/raumzeit/timetable/room/{room}",
            Event,
            params={
                "start_date": _iso_dt(start_date),
                "end_date": _iso_dt(end_date),
            },
        )

    @validate_call
    async def get_study_semester_timetable(
        self,
        study_programme: str,
        semester_in_programme: int,
        group: str,
    ) -> Sequence[Event]:
        return await self._parent._get_model_list(
            f"/raumzeit/timetable/studysemester/{study_programme}/{semester_in_programme}/{group}",
            Event,
        )

    @validate_call
    async def get_timetable(
        self,
        study_programme: str,
        semester_in_programme: int,
        group: str,
        *,
        semester: str | None = None,
        start_date: datetime | str | None = None,
        end_date: datetime | str | None = None,
    ) -> Sequence[Event]:
        return await self._parent._get_model_list(
            f"/raumzeit/timetable/{study_programme}/{semester_in_programme}/{group}",
            Event,
            params={
                "semester": semester,
                "start_date": _iso_dt(start_date),
                "end_date": _iso_dt(end_date),
            },
        )
