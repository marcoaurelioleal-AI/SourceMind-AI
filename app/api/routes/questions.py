from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_rag_service
from app.models.user import User
from app.schemas.question import QuestionRead
from app.services.rag_service import RagService

router = APIRouter(prefix="/questions", tags=["questions"])


@router.get("", response_model=list[QuestionRead])
def list_questions(
    current_user: User = Depends(get_current_user),
    rag_service: RagService = Depends(get_rag_service),
) -> list[QuestionRead]:
    return rag_service.list_questions(current_user)


@router.get("/{question_id}", response_model=QuestionRead)
def get_question(
    question_id: int,
    current_user: User = Depends(get_current_user),
    rag_service: RagService = Depends(get_rag_service),
) -> QuestionRead:
    return rag_service.get_question(question_id, current_user)
