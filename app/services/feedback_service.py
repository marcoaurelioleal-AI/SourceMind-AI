from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.answer_feedback import AnswerFeedback
from app.models.user import User
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.question_repository import QuestionRepository
from app.schemas.feedback import FeedbackCreate


class FeedbackService:
    def __init__(self, db: Session) -> None:
        self.feedback_repository = FeedbackRepository(db)
        self.question_repository = QuestionRepository(db)

    def create_feedback(
        self,
        *,
        question_id: int,
        current_user: User,
        payload: FeedbackCreate,
    ) -> AnswerFeedback:
        question = self.question_repository.get_accessible_by_id(question_id, current_user)
        if question is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")
        return self.feedback_repository.create(
            question_id=question_id,
            user_id=current_user.id,
            payload=payload,
        )

    def list_feedback(self, *, question_id: int, current_user: User) -> list[AnswerFeedback]:
        question = self.question_repository.get_accessible_by_id(question_id, current_user)
        if question is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")
        return self.feedback_repository.list_by_question_id(question_id)
