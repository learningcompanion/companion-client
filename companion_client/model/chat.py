from __future__ import annotations
from collections.abc import Sequence
from datetime import timedelta
from enum import StrEnum
from typing import Any, Literal
from pydantic import BaseModel
from pydantic_core import ErrorDetails
from companion_client.model.chat_messages import GPTMessage
from companion_client.model.course_structure import CourseDescription, CourseTopic
from companion_client.model.group import MaterialGroup
from companion_client.model.material import Material
from companion_client.model.schema import PromptTemplateDesc
from companion_client.model.similarity_search import DocumentChunk


class CourseAware(BaseModel, frozen=True):
    course_description: CourseDescription
    semester: str
    course: str


class ThreadAware(BaseModel, frozen=True):
    user_id: str
    thread_id: str

    user_id_generated: bool = False
    thread_id_generated: bool = False

class SessionAware(ThreadAware, frozen=True):
    req_id: str
    req_id_generated: bool = False


class ImageOrDocumentUpload(BaseModel, frozen=True):
    filename: str
    url: str
    preview_url: str | None = None


class ChatStreamingRequest(CourseAware, SessionAware, frozen=True):
    course_desc: CourseDescription
    message: str
    use_history_summarization: bool = False
    max_history: int = 4
    max_question_suggestion_history: int = 2
    max_question_suggestions: int = 4
    max_topic_suggestion_history: int = 2
    max_topic_suggestions: int = 3
    time_window: timedelta = timedelta(hours=1)
    max_sources_context: int = 10
    max_sources_display: int = 4
    max_slots: int = 4

class StreamingResponseType(StrEnum):
    SOURCES = "sources"
    MATERIALS = "materials"
    START = "start"
    STREAMING = "streaming"
    START_STREAMING = "start_streaming"
    RESPONSE = "response"
    QUERY_SUGGESTIONS = "query_suggestions"
    TOPIC_SUGGESTIONS = "topic_suggestions"
    END = "end"
    ERROR = "error"
    TOOL_CALL_STARTED = "tool_call_started"
    TOOL_CALL_COMPLETED = "tool_call_completed"
    TOOL_CALL_RETRY = "tool_call_retry"
    THINKING = "thinking"

    def response_class(self) -> type[ChatStreamingResponse]:
        match self:
            case self.STREAMING:
                return ChatStreamingChunkResponse
            case self.QUERY_SUGGESTIONS:
                return ChatStreamingQuerySuggestionResponse
            case self.TOPIC_SUGGESTIONS:
                return ChatStreamingTopicSuggestionResponse
            case self.SOURCES:
                return ChatStreamingSourcesResponse
            case _:
                return ChatStreamingResponse


class ChatStreamingResponse(BaseModel, frozen=True):
    """ A response event """

    type: StreamingResponseType

class ChatStreamingResponseStart(ChatStreamingResponse, frozen=True):
    type: StreamingResponseType = StreamingResponseType.START
    query: str
    images: Sequence[ImageOrDocumentUpload] = []
    document_files: Sequence[ImageOrDocumentUpload] = []


class ChatStreamingResponseEnd(ChatStreamingResponse, frozen=True):
    type: StreamingResponseType = StreamingResponseType.END
    full_answer: bool = True

class ChatStreamingMaterialResponse(ChatStreamingResponse, frozen=True):
    value: Sequence[Material | MaterialGroup]
    type: StreamingResponseType = StreamingResponseType.MATERIALS

class ChatStreamingStartChunkResponse(ChatStreamingResponse, frozen=True):
    type: StreamingResponseType = StreamingResponseType.START_STREAMING

class ChatStreamingChunkResponse(ChatStreamingResponse, frozen=True):
    value: str
    type: StreamingResponseType = StreamingResponseType.STREAMING

class ChatStreamingFullResponse(ChatStreamingResponse, frozen=True):
    value: str
    type: StreamingResponseType = StreamingResponseType.RESPONSE

class ChatStreamingSourcesResponse(ChatStreamingResponse, frozen=True):
    value: Sequence[DocumentChunk]
    type: StreamingResponseType = StreamingResponseType.SOURCES

class ChatStreamingTopicSuggestionResponse(ChatStreamingResponse, frozen=True):
    value: Sequence[CourseTopic]
    type: StreamingResponseType = StreamingResponseType.TOPIC_SUGGESTIONS

class ChatStreamingQuerySuggestionResponse(ChatStreamingResponse, frozen=True):
    value: Sequence[str]
    type: StreamingResponseType = StreamingResponseType.QUERY_SUGGESTIONS

class ChatStreamingToolResponse(ChatStreamingResponse, frozen=True):
    tool_name: str

class ChatStreamingToolCallCompleted(ChatStreamingToolResponse, frozen=True):
    tool_result: Any
    type: StreamingResponseType = StreamingResponseType.TOOL_CALL_COMPLETED

class ChatStreamingToolCallStarted(ChatStreamingToolResponse, frozen=True):
    tool_args: str | dict[str, Any] | None = None
    type: StreamingResponseType = StreamingResponseType.TOOL_CALL_STARTED

class ChatStreamingToolCallRetrying(ChatStreamingToolResponse, frozen=True):
    tool_name: str | None
    response: str | list[ErrorDetails] | None
    type: StreamingResponseType = StreamingResponseType.TOOL_CALL_RETRY

class ChatStreamingThinkingResponse(ChatStreamingResponse, frozen=True):
    value: str
    type: StreamingResponseType = StreamingResponseType.THINKING


class ChatRequest(BaseModel):
    """Request body for ``POST /v1/me/chat`` and ``POST /v1/me/chat/stream``."""

    message: str
    conversation_id: str | None = None
    thread_id: str | None = None


class ChatAnswer(BaseModel):
    """Response from ``POST /v1/me/chat``."""

    conversation_id: str | None = None
    thread_id: str
    answer: str


class ChatStreamEvent(BaseModel):
    """Single server-sent event emitted by ``POST /v1/me/chat/stream``."""

    event: str = "message"
    data: Any = None
    raw: str = ""


class HistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    text: str
    at: str


class ThreadSummary(BaseModel):
    thread_id: str
    title: str
    last_request: str | None = None
    created_at: str | None = None


class ThreadHistory(BaseModel):
    thread_id: str
    title: str
    messages: list[HistoryMessage] = []


class GPTResponse(BaseModel):
    """Response from ``POST /gpt/v1/{course}/chat``."""

    thread_id: str
    user_id: str | None = None
    messages: list[GPTMessage] = []


class UploadFileResponse(BaseModel):
    """Response from ``POST /gpt/v1/upload``."""

    user_id: str
    thread_id: str
    req_id: str
    key: str


__all__ = [
    "CourseAware",
    "ThreadAware",
    "SessionAware",
    "ImageOrDocumentUpload",
    "ChatStreamingRequest",
    "StreamingResponseType",
    "ChatStreamingResponse",
    "ChatStreamingResponseStart",
    "ChatStreamingResponseEnd",
    "ChatStreamingMaterialResponse",
    "ChatStreamingStartChunkResponse",
    "ChatStreamingChunkResponse",
    "ChatStreamingFullResponse",
    "ChatStreamingSourcesResponse",
    "ChatStreamingTopicSuggestionResponse",
    "ChatStreamingQuerySuggestionResponse",
    "ChatStreamingToolResponse",
    "ChatStreamingToolCallCompleted",
    "ChatStreamingToolCallStarted",
    "ChatStreamingToolCallRetrying",
    "ChatStreamingThinkingResponse",
    "PromptTemplateDesc",
    "ChatRequest",
    "ChatAnswer",
    "ChatStreamEvent",
    "HistoryMessage",
    "ThreadSummary",
    "ThreadHistory",
    "GPTResponse",
    "UploadFileResponse",
]
