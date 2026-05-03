from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.document import Document
from app.models.user import User, UserRole
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentChunkRead
from app.services.chunk_service import ChunkService
from app.services.embedding_service import EmbeddingService
from app.services.llm.base import LLMProvider
from app.services.pdf_service import PdfService

PDF_CONTENT_TYPES = {"application/pdf", "application/x-pdf"}


class DocumentService:
    def __init__(self, db: Session, settings: Settings, provider: LLMProvider) -> None:
        self.db = db
        self.settings = settings
        self.provider = provider
        self.document_repository = DocumentRepository(db)
        self.chunk_repository = ChunkRepository(db)
        self.pdf_service = PdfService()
        self.chunk_service = ChunkService(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        self.embedding_service = EmbeddingService(provider)

    async def upload_pdf(self, file: UploadFile, current_user: User) -> Document:
        self.validate_pdf_upload(file)
        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded PDF is empty.",
            )

        original_filename = file.filename or "document.pdf"
        stored_filename = f"{uuid4().hex}.pdf"
        document = self.document_repository.create_uploaded(
            user_id=current_user.id,
            filename=stored_filename,
            original_filename=original_filename,
            content_type=file.content_type or "application/pdf",
            file_size=len(file_bytes),
        )

        try:
            self.document_repository.mark_processing(document)
            pages = self.pdf_service.extract_pages(file_bytes)
            chunks = self.chunk_service.create_chunks(pages)
            if not pages or not chunks:
                raise ValueError("No extractable text was found in this PDF.")

            embeddings = self.embedding_service.generate_embeddings([chunk.content for chunk in chunks])
            self.chunk_repository.create_many(
                document_id=document.id,
                chunks=[
                    (chunk.chunk_index, chunk.page_number, chunk.content, embedding)
                    for chunk, embedding in zip(chunks, embeddings, strict=True)
                ],
            )
            return self.document_repository.mark_processed(
                document,
                total_pages=len(pages),
                total_chunks=len(chunks),
            )
        except Exception as exc:
            error_message = str(exc)[:1000]
            self.document_repository.mark_failed(document, error_message)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Could not process PDF: {error_message}",
            ) from exc

    def list_documents(self, current_user: User) -> list[Document]:
        return self.document_repository.list_for_user(current_user)

    def get_accessible_document(self, document_id: int, current_user: User) -> Document:
        document = self.document_repository.get_by_id(document_id)
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
        if current_user.role != UserRole.ADMIN and document.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this document.",
            )
        return document

    def list_chunks(self, document_id: int, current_user: User) -> list[DocumentChunkRead]:
        self.get_accessible_document(document_id, current_user)
        chunks = self.chunk_repository.list_by_document_id(document_id)
        return [
            DocumentChunkRead(
                id=chunk.id,
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                excerpt=self._excerpt(chunk.content),
            )
            for chunk in chunks
        ]

    def delete_document(self, document_id: int, current_user: User) -> None:
        document = self.get_accessible_document(document_id, current_user)
        self.document_repository.delete(document)

    @staticmethod
    def validate_pdf_upload(file: UploadFile) -> None:
        filename = file.filename or ""
        suffix = Path(filename).suffix.lower()
        if suffix != ".pdf" or file.content_type not in PDF_CONTENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported.",
            )

    @staticmethod
    def _excerpt(content: str, max_length: int = 500) -> str:
        normalized = " ".join(content.split())
        if len(normalized) <= max_length:
            return normalized
        return f"{normalized[: max_length - 3]}..."
