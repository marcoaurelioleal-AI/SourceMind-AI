from fastapi import APIRouter, Depends, File, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, get_provider, get_rag_service, get_settings, require_roles
from app.core.config import Settings
from app.models.user import User, UserRole
from app.schemas.document import DocumentChunkRead, DocumentRead, DocumentUploadResponse
from app.schemas.question import QuestionAskRequest, QuestionAskResponse, QuestionRead
from app.services.document_service import DocumentService
from app.services.llm.base import LLMProvider
from app.services.rag_service import RagService

router = APIRouter(prefix="/documents", tags=["documents"])


def get_document_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    provider: LLMProvider = Depends(get_provider),
) -> DocumentService:
    return DocumentService(db=db, settings=settings, provider=provider)


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    document = await service.upload_pdf(file, current_user)
    return DocumentUploadResponse(
        document_id=document.id,
        filename=document.filename,
        total_pages=document.total_pages,
        total_chunks=document.total_chunks,
        processing_status=document.processing_status,
    )


@router.get("", response_model=list[DocumentRead])
def list_documents(
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> list[DocumentRead]:
    return service.list_documents(current_user)


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> DocumentRead:
    return service.get_accessible_document(document_id, current_user)


@router.get("/{document_id}/chunks", response_model=list[DocumentChunkRead])
def list_document_chunks(
    document_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> list[DocumentChunkRead]:
    return service.list_chunks(document_id, current_user)


@router.post("/{document_id}/ask", response_model=QuestionAskResponse)
def ask_document(
    document_id: int,
    payload: QuestionAskRequest,
    current_user: User = Depends(get_current_user),
    rag_service: RagService = Depends(get_rag_service),
) -> QuestionAskResponse:
    return rag_service.ask_document(
        document_id=document_id,
        question_text=payload.question,
        current_user=current_user,
    )


@router.get("/{document_id}/questions", response_model=list[QuestionRead])
def list_document_questions(
    document_id: int,
    current_user: User = Depends(get_current_user),
    rag_service: RagService = Depends(get_rag_service),
) -> list[QuestionRead]:
    return rag_service.list_document_questions(document_id, current_user)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> Response:
    service.delete_document(document_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
