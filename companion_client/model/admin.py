from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from companion_client.model.chat_messages import GPTBaseMessage, TurnJudgement
from companion_client.model.material import Material
from companion_client.model.similarity_search import DocumentChunk


class QualityStatus(StrEnum):
    UNKNOWN = "unknown"
    TESTING = "testing"
    CORRECT = "correct"
    CORRECT_BUT_INCOMPLETE = "correct_but_incomplete"
    INCORRECT = "incorrect"
    INCOMPLETE = "incomplete"


class JudgeResult(BaseModel):
    relevancy: int
    correctness: int
    reason: str


class ResourceMetrics(BaseModel):
    visitors: int
    pageviews: int


class LogEntry(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int | None = Field(default=None, alias="_id")
    timestamp: str | None = None
    user_id: str | None = None
    thread_id: str
    req_id: str | None = None
    course: str
    semester: str | None = None
    query: str
    documents: list[DocumentChunk] = Field(default_factory=list)
    history: str | None = None
    prompt: str | None = None
    prompt_messages: list[GPTBaseMessage] = Field(default_factory=list)
    prompt_template_id: int | None = None
    response: str
    reasoning_summary: str | None = None
    query_summary: str | None = None
    summary: str | None = None
    thumbs_vote: bool | None = None
    question_suggestions: list[str] = Field(default_factory=list)
    topic_suggestions: list[str] = Field(default_factory=list)
    materials_accessed: list[str] = Field(default_factory=list)
    topics_accessed: list[str] = Field(default_factory=list)
    followup_question_accessed: list[str] = Field(default_factory=list)
    quality_status: QualityStatus | None = None
    self_evaluation_score: float | None = None
    bot_temperature: float | None = None
    bot_reasoning_effort: Literal["minimal", "low", "medium", "high"] | None = None
    bot_verbosity: Literal["low", "medium", "high"] | None = None
    judge_result: JudgeResult | None = None
    turn_judgement: TurnJudgement | None = None
    trace_url: str | None = None
    comment: str | None = None
    images: list[str] = Field(default_factory=list)
    document_files: list[str] = Field(default_factory=list)
    context: str


class MaterialStats(BaseModel):
    material: Material
    chunks: list[DocumentChunk] = Field(default_factory=list)
    stats: ResourceMetrics | None = None
    log_entries: list[LogEntry] = Field(default_factory=list)


class CourseStats(BaseModel):
    """Parsed 2-tuple from ``GET /v1/admin/stats/{course}/{semester}``."""

    metrics: dict[str, ResourceMetrics] = Field(default_factory=dict)
    materials: list[Material] = Field(default_factory=list)


class UsageSums(BaseModel):
    requests: int = 0
    requests_with_cost: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    total_tokens: int = 0
    cost: float = 0.0


class GroupedUsageSums(BaseModel):
    key: str
    sums: UsageSums


class ImportRaumzeitResult(BaseModel):
    created: int
    skipped: int
    errors: list[str] = Field(default_factory=list)
