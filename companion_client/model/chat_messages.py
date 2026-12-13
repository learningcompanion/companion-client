from collections.abc import Sequence
from datetime import datetime
from typing import Literal
from pydantic import BaseModel

from companion_client.model.course_structure import CourseTopic
from companion_client.model.similarity_search import DocumentChunk


class TurnJudgement(BaseModel):
    answered: float
    flagged: bool


class GPTBaseMessage(BaseModel, extra="ignore"):
    type: Literal["system", "ai", "human", "human-image"]
    timestamp: datetime | None = None
    content: str
    summary: str | None = None

    req_id: str | None = None
    course: str | None = None
    semester: str | None = None

    additional_kwargs: dict = {}


class GPTSystemMessage(GPTBaseMessage):
    type: Literal["system"] = "system"

class GPTAIMessage(GPTBaseMessage):
    type: Literal["ai"] = "ai"
    material_ids: Sequence[str] = []
    topic_suggestions_id: Sequence[str] = []
    question_suggestions: Sequence[str] = []
    documents: Sequence[DocumentChunk] = []
    is_info_prompt: bool = False
    prompt_template_id: int | None = None
    turn_judgement: TurnJudgement | None = None

    def set_topic_suggestions(self, topics: Sequence[CourseTopic]) -> None:
        self.topic_suggestions = topics
        self.topic_suggestions_id = [t.id for t in topics]

class GPTHumanMessage(GPTBaseMessage):
    type: Literal["human"] = "human"

class ImageUrl(BaseModel):
    url: str
    preview_url: str | None = None

class ImageElement(BaseModel):
    type: Literal["image_url"] = "image_url"
    filename: str | None = None
    image_url: ImageUrl
    content_type: str | None = None

    description: str | None = None

class DocumentUrl(BaseModel):
    url: str
    preview_url: str | None = None

class DocumentFileElement(BaseModel):
    type: Literal["document_file"] = "document_file"
    filename: str | None = None
    content_type: str | None = None
    document_url: DocumentUrl
    text: str | None = None


class GPTHumanImageMessage(GPTBaseMessage):
    type: Literal["human-image"] = "human-image"

    images: list[ImageElement] = []
    document_files: list[DocumentFileElement] = []


GPTMessage = GPTHumanMessage | GPTAIMessage | GPTHumanImageMessage | GPTSystemMessage
