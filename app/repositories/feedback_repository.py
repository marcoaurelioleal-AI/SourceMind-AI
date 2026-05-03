from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.answer_feedback import AnswerFeedback
from app.schemas.feedback import FeedbackCreate


class FeedbackRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, question_id: int, user_id: int, payload: FeedbackCreate) -> AnswerFeedback:
        feedback = AnswerFeedback(
            question_id=question_id,
            user_id=user_id,
            rating=payload.rating,
            is_helpful=payload.is_helpful,
            comment=payload.comment,
        )
        self.db.add(feedback)
        self.db.commit()
        self.db.refresh(feedback)
        return feedback

    def list_by_question_id(self, question_id: int) -> list[AnswerFeedback]:
        statement = (
            select(AnswerFeedback)
            .where(AnswerFeedback.question_id == question_id)
            .order_by(AnswerFeedback.created_at.desc())
        )
        return list(self.db.scalars(statement).all())
