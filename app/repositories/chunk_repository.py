from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk


class ChunkRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_many(
        self,
        *,
        document_id: int,
        chunks: list[tuple[int, int | None, str, list[float]]],
    ) -> list[DocumentChunk]:
        models = [
            DocumentChunk(
                document_id=document_id,
                chunk_index=chunk_index,
                page_number=page_number,
                content=content,
                embedding=embedding,
            )
            for chunk_index, page_number, content, embedding in chunks
        ]
        self.db.add_all(models)
        self.db.commit()
        for model in models:
            self.db.refresh(model)
        return models

    def list_by_document_id(self, document_id: int) -> list[DocumentChunk]:
        statement = (
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index.asc())
        )
        return list(self.db.scalars(statement).all())
