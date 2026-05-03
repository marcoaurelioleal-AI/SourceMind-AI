from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class QuestionAskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)


class QuestionSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    page_number: int | None
    similarity_score: float
    excerpt: str


class QuestionMetadata(BaseModel):
    provider_used: str
    model_used: str
    latency_ms: int
    chunks_used: int


class QuestionAskResponse(BaseModel):
    question_id: int
    answer: str
    sources: list[QuestionSourceRead]
    metadata: QuestionMetadata


class QuestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    document_id: int
    question: str
    answer: str
    model_used: str
    provider_used: str
    retrieval_top_k: int
    latency_ms: int
    created_at: datetime
    sources: list[QuestionSourceRead] = []
