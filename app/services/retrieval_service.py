from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: int
    page_number: int | None
    content: str
    similarity_score: float


class RetrievalService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def retrieve(
        self,
        *,
        document_id: int,
        question_embedding: list[float],
        top_k: int,
    ) -> list[RetrievedChunk]:
        distance = DocumentChunk.embedding.cosine_distance(question_embedding).label("distance")
        statement = (
            select(DocumentChunk, distance)
            .where(DocumentChunk.document_id == document_id)
            .order_by(distance.asc())
            .limit(top_k)
        )

        retrieved: list[RetrievedChunk] = []
        for chunk, distance_value in self.db.execute(statement).all():
            similarity_score = max(0.0, min(1.0, 1.0 - float(distance_value)))
            retrieved.append(
                RetrievedChunk(
                    chunk_id=chunk.id,
                    page_number=chunk.page_number,
                    content=chunk.content,
                    similarity_score=similarity_score,
                )
            )
        return retrieved
