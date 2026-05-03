from sqlalchemy import Float, case, func, select
from sqlalchemy.orm import Session

from app.models.answer_feedback import AnswerFeedback
from app.models.document import Document, DocumentProcessingStatus
from app.models.question import Question
from app.models.rag_metric import RagMetric
from app.models.user import User, UserRole


class MetricRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_rag_metric(
        self,
        *,
        question_id: int | None,
        latency_ms: int,
        retrieved_chunks_count: int,
        was_answered: bool,
        prompt_tokens: int | None = None,
        answer_tokens: int | None = None,
    ) -> RagMetric:
        metric = RagMetric(
            question_id=question_id,
            latency_ms=latency_ms,
            retrieved_chunks_count=retrieved_chunks_count,
            prompt_tokens=prompt_tokens,
            answer_tokens=answer_tokens,
            was_answered=was_answered,
        )
        self.db.add(metric)
        self.db.commit()
        self.db.refresh(metric)
        return metric

    def overview(self, user: User) -> dict[str, float | int]:
        document_filter = [] if user.role == UserRole.ADMIN else [Document.user_id == user.id]
        question_filter = [] if user.role == UserRole.ADMIN else [Question.user_id == user.id]

        total_documents = self.db.scalar(select(func.count(Document.id)).where(*document_filter)) or 0
        processed_documents = self.db.scalar(
            select(func.count(Document.id)).where(
                Document.processing_status == DocumentProcessingStatus.PROCESSED,
                *document_filter,
            )
        ) or 0
        total_questions = self.db.scalar(select(func.count(Question.id)).where(*question_filter)) or 0
        average_latency_ms = self.db.scalar(select(func.avg(Question.latency_ms)).where(*question_filter)) or 0

        return {
            "total_documents": int(total_documents),
            "processed_documents": int(processed_documents),
            "total_questions": int(total_questions),
            "positive_feedback_rate": self.positive_feedback_rate(user),
            "average_latency_ms": round(float(average_latency_ms), 2),
        }

    def rag_metrics(self, user: User) -> dict[str, float | int]:
        question_filter = [] if user.role == UserRole.ADMIN else [Question.user_id == user.id]
        metric_statement = select(RagMetric).join(Question, RagMetric.question_id == Question.id, isouter=True)
        if user.role != UserRole.ADMIN:
            metric_statement = metric_statement.where(Question.user_id == user.id)

        total_questions = self.db.scalar(select(func.count(Question.id)).where(*question_filter)) or 0
        average_chunks_used = self.db.scalar(
            select(func.avg(RagMetric.retrieved_chunks_count))
            .join(Question, RagMetric.question_id == Question.id)
            .where(*question_filter)
        ) or 0
        unanswered_questions = self.db.scalar(
            select(func.count(RagMetric.id))
            .join(Question, RagMetric.question_id == Question.id)
            .where(RagMetric.was_answered.is_(False), *question_filter)
        ) or 0
        average_latency_ms = self.db.scalar(
            select(func.avg(RagMetric.latency_ms))
            .join(Question, RagMetric.question_id == Question.id)
            .where(*question_filter)
        ) or 0

        return {
            "total_questions": int(total_questions),
            "average_chunks_used": round(float(average_chunks_used), 2),
            "unanswered_questions": int(unanswered_questions),
            "average_latency_ms": round(float(average_latency_ms), 2),
            "positive_feedback_rate": self.positive_feedback_rate(user),
        }

    def document_metrics(self, user: User) -> list[dict[str, int | str]]:
        question_count = func.count(Question.id).label("questions_count")
        statement = (
            select(
                Document.id,
                Document.original_filename,
                Document.processing_status,
                question_count,
            )
            .join(Question, Question.document_id == Document.id, isouter=True)
            .group_by(Document.id)
            .order_by(question_count.desc(), Document.created_at.desc())
        )
        if user.role != UserRole.ADMIN:
            statement = statement.where(Document.user_id == user.id)

        return [
            {
                "document_id": row.id,
                "original_filename": row.original_filename,
                "processing_status": row.processing_status.value,
                "questions_count": int(row.questions_count),
            }
            for row in self.db.execute(statement).all()
        ]

    def positive_feedback_rate(self, user: User) -> float:
        statement = select(
            func.avg(
                case(
                    (AnswerFeedback.is_helpful.is_(True), 1.0),
                    else_=0.0,
                ).cast(Float)
            )
        ).join(Question, AnswerFeedback.question_id == Question.id)
        if user.role != UserRole.ADMIN:
            statement = statement.where(Question.user_id == user.id)

        value = self.db.scalar(statement)
        return round(float(value or 0), 2)
