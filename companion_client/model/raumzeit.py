from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class LegacyRoomTypeCategory(StrEnum):
    LECTURE_HALL = "LectureHall"
    OFFICE = "Office"
    PC_POOL = "PcPool"
    CONFERENCE_ROOM = "ConferenceRoom"
    SERVER = "Server"
    SECRETARIAT = "Secretariat"
    LINUX_POOL = "LinuxPool"
    MAC_POOL = "MacPool"
    LABORATORY = "Laboratory"
    EXCURSION = "Excursion"
    ONLINE = "Online"
    UNKNOWN = "Unknown"


class Department(BaseModel):
    name: str
    longName: str


class UniversityCalendarEntry(BaseModel):
    id: int
    startDate: str
    endDate: str
    name: str
    fullDay: bool | None = None
    openEnd: bool | None = None
    type: str
    start_date: str | None = None
    end_date: str | None = None


class LecturerInfo(BaseModel):
    account: str
    lastname: str | None = None
    firstname: str | None = None
    email: str | None = None
    office: str | None = None
    department_names: list[str] = Field(default_factory=list)


class LecturerWithCourses(BaseModel):
    lecturer: LecturerInfo
    courses: list[str] = Field(default_factory=list)


class ConsultationEntry(BaseModel):
    bookingRemark: str
    startTime: int
    endTime: int
    firstDate: str
    lastDate: str
    longName: str
    rooms: list[str] = Field(default_factory=list)


class RoomDescription(BaseModel):
    room_type: LegacyRoomTypeCategory
    capacity: int
    name: str
    long_name: str


class StudyProgramme(BaseModel):
    name: str
    longName: str
    facultyName: str
    master: bool


class Event(BaseModel):
    summary: str
    description: str
    location: str
    contacts: list[str] = Field(default_factory=list)
    lecturers: list[str] = Field(default_factory=list)
    start: str
    end: str
    slot_type: Literal["lecture", "workshop", "exam"] = "lecture"
    rooms: list[str] = Field(default_factory=list)
    listed_format: Literal["online", "hybrid", "onsite"] | None = None
    duration: str | None = None
