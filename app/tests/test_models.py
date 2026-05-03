from app.db.base import Base
from app.models.answer_feedback import AnswerFeedback
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.question import Question
from app.models.question_source import QuestionSource
from app.models.rag_metric import RagMetric
from app.models.user import User


def test_expected_tables_are_registered() -> None:
    expected_tables = {
        "users",
        "documents",
        "document_chunks",
        "questions",
        "question_sources",
        "answer_feedback",
        "rag_metrics",
    }

    assert expected_tables.issubset(Base.metadata.tables.keys())


def test_models_use_expected_table_names() -> None:
    assert User.__tablename__ == "users"
    assert Document.__tablename__ == "documents"
    assert DocumentChunk.__tablename__ == "document_chunks"
    assert Question.__tablename__ == "questions"
    assert QuestionSource.__tablename__ == "question_sources"
    assert AnswerFeedback.__tablename__ == "answer_feedback"
    assert RagMetric.__tablename__ == "rag_metrics"
