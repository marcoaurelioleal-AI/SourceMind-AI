from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.question import Question
from app.models.question_source import QuestionSource
from app.models.user import User, UserRole


class QuestionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        user_id: int,
        document_id: int,
        question: str,
        answer: str,
        model_used: str,
        provider_used: str,
        retrieval_top_k: int,
        latency_ms: int,
    ) -> Question:
        model = Question(
            user_id=user_id,
            document_id=document_id,
            question=question,
            answer=answer,
            model_used=model_used,
            provider_used=provider_used,
            retrieval_top_k=retrieval_top_k,
            latency_ms=latency_ms,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def add_sources(
        self,
        *,
        question_id: int,
        sources: list[tuple[int, float, int | None, str]],
    ) -> list[QuestionSource]:
        models = [
            QuestionSource(
                question_id=question_id,
                chunk_id=chunk_id,
                similarity_score=similarity_score,
                page_number=page_number,
                excerpt=excerpt,
            )
            for chunk_id, similarity_score, page_number, excerpt in sources
        ]
        self.db.add_all(models)
        self.db.commit()
        for model in models:
            self.db.refresh(model)
        return models

    def get_accessible_by_id(self, question_id: int, user: User) -> Question | None:
        statement = (
            select(Question)
            .options(selectinload(Question.sources))
            .where(Question.id == question_id)
        )
        if user.role != UserRole.ADMIN:
            statement = statement.where(Question.user_id == user.id)
        return self.db.scalar(statement)

    def list_for_user(self, user: User) -> list[Question]:
        statement = select(Question).options(selectinload(Question.sources)).order_by(Question.created_at.desc())
        if user.role != UserRole.ADMIN:
            statement = statement.where(Question.user_id == user.id)
        return list(self.db.scalars(statement).all())

    def list_by_document_id(self, document_id: int, user: User) -> list[Question]:
        statement = (
            select(Question)
            .options(selectinload(Question.sources))
            .where(Question.document_id == document_id)
            .order_by(Question.created_at.desc())
        )
        if user.role != UserRole.ADMIN:
            statement = statement.where(Question.user_id == user.id)
        return list(self.db.scalars(statement).all())
