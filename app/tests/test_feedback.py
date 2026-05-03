from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models.document import Document, DocumentProcessingStatus
from app.models.question import Question
from app.models.user import User, UserRole
from app.schemas.feedback import FeedbackCreate
from app.services.feedback_service import FeedbackService


def test_feedback_is_saved() -> None:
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
            filename="doc.pdf",
            original_filename="doc.pdf",
            content_type="application/pdf",
            file_size=100,
            processing_status=DocumentProcessingStatus.PROCESSED,
        )
        db.add(document)
        db.commit()
        db.refresh(document)

        question = Question(
            user_id=user.id,
            document_id=document.id,
            question="Pergunta?",
            answer="Resposta.",
            model_used="mock-local-model",
            provider_used="mock",
            retrieval_top_k=5,
            latency_ms=120,
        )
        db.add(question)
        db.commit()
        db.refresh(question)

        feedback = FeedbackService(db).create_feedback(
            question_id=question.id,
            current_user=user,
            payload=FeedbackCreate(
                rating=5,
                is_helpful=True,
                comment="Resposta util e bem fundamentada.",
            ),
        )

        assert feedback.id is not None
        assert feedback.question_id == question.id
        assert feedback.user_id == user.id
        assert feedback.rating == 5
        assert feedback.is_helpful is True

    Base.metadata.drop_all(engine)
