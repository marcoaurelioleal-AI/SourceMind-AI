from pydantic import BaseModel


class MetricsOverview(BaseModel):
    total_documents: int
    processed_documents: int
    total_questions: int
    positive_feedback_rate: float
    average_latency_ms: float


class RagMetrics(BaseModel):
    total_questions: int
    average_chunks_used: float
    unanswered_questions: int
    average_latency_ms: float
    positive_feedback_rate: float


class DocumentMetric(BaseModel):
    document_id: int
    original_filename: str
    processing_status: str
    questions_count: int
