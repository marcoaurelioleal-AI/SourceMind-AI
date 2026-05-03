from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentProcessingStatus
from app.models.user import User, UserRole


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_uploaded(
        self,
        *,
        user_id: int,
        filename: str,
        original_filename: str,
        content_type: str,
        file_size: int,
    ) -> Document:
        document = Document(
            user_id=user_id,
            filename=filename,
            original_filename=original_filename,
            content_type=content_type,
            file_size=file_size,
            processing_status=DocumentProcessingStatus.UPLOADED,
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document

    def get_by_id(self, document_id: int) -> Document | None:
        return self.db.get(Document, document_id)

    def list_for_user(self, user: User) -> list[Document]:
        statement = select(Document).order_by(Document.created_at.desc())
        if user.role != UserRole.ADMIN:
            statement = statement.where(Document.user_id == user.id)
        return list(self.db.scalars(statement).all())

    def mark_processing(self, document: Document) -> Document:
        document.processing_status = DocumentProcessingStatus.PROCESSING
        document.error_message = None
        self.db.commit()
        self.db.refresh(document)
        return document

    def mark_processed(self, document: Document, *, total_pages: int, total_chunks: int) -> Document:
        document.total_pages = total_pages
        document.total_chunks = total_chunks
        document.processing_status = DocumentProcessingStatus.PROCESSED
        document.error_message = None
        self.db.commit()
        self.db.refresh(document)
        return document

    def mark_failed(self, document: Document, error_message: str) -> Document:
        document.processing_status = DocumentProcessingStatus.FAILED
        document.error_message = error_message
        self.db.commit()
        self.db.refresh(document)
        return document

    def delete(self, document: Document) -> None:
        self.db.delete(document)
        self.db.commit()
