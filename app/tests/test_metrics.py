from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models.answer_feedback import AnswerFeedback
from app.models.document import Document, DocumentProcessingStatus
from app.models.question import Question
from app.models.rag_metric import RagMetric
from app.models.user import User, UserRole
from app.services.metric_service import MetricService


def test_metrics_calculate_question_totals_and_feedback_rate() -> None:
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_local = sessionmaker(bind=engine, expire_on_commit=False)

    with session_local() as db:
        user = User(
            name="Analyst",
            email="analyst@sourcemind.ai",
            hashed_password="hash",
            role=UserRole.ANALYST,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        document = Document(
            user_id=user.id,
            filename="policy.pdf",
            original_filename="policy.pdf",
            content_type="application/pdf",
            file_size=100,
            total_pages=2,
            total_chunks=4,
            processing_status=DocumentProcessingStatus.PROCESSED,
        )
        db.add(document)
        db.commit()
        db.refresh(document)

        first_question = Question(
            user_id=user.id,
            document_id=document.id,
            question="Pergunta 1?",
            answer="Resposta 1.",
            model_used="mock-local-model",
            provider_used="mock",
            retrieval_top_k=5,
            latency_ms=100,
        )
        second_question = Question(
            user_id=user.id,
            document_id=document.id,
            question="Pergunta 2?",
            answer="Resposta 2.",
            model_used="mock-local-model",
            provider_used="mock",
            retrieval_top_k=5,
            latency_ms=300,
        )
        db.add_all([first_question, second_question])
        db.commit()
        db.refresh(first_question)
        db.refresh(second_question)

        db.add_all(
            [
                RagMetric(
                    question_id=first_question.id,
                    latency_ms=100,
                    retrieved_chunks_count=4,
                    was_answered=True,
                ),
                RagMetric(
                    question_id=second_question.id,
                    latency_ms=300,
                    retrieved_chunks_count=2,
                    was_answered=False,
                ),
                AnswerFeedback(
                    question_id=first_question.id,
                    user_id=user.id,
                    rating=5,
                    is_helpful=True,
                ),
                AnswerFeedback(
                    question_id=second_question.id,
                    user_id=user.id,
                    rating=2,
                    is_helpful=False,
                ),
            ]
        )
        db.commit()

        service = MetricService(db)

        overview = service.overview(user)
        rag = service.rag_metrics(user)
        documents = service.document_metrics(user)

        assert overview.total_documents == 1
        assert overview.processed_documents == 1
        assert overview.total_questions == 2
        assert overview.positive_feedback_rate == 0.5
        assert overview.average_latency_ms == 200
        assert rag.average_chunks_used == 3
        assert rag.unanswered_questions == 1
        assert documents[0].questions_count == 2

    Base.metadata.drop_all(engine)
