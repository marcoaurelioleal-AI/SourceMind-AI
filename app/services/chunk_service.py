from dataclasses import dataclass

from app.services.pdf_service import PdfPage


@dataclass(frozen=True)
class TextChunk:
    chunk_index: int
    page_number: int | None
    content: str


class ChunkService:
    def __init__(self, *, chunk_size: int, chunk_overlap: int) -> None:
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size.")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def create_chunks(self, pages: list[PdfPage]) -> list[TextChunk]:
        chunks: list[TextChunk] = []
        for page in pages:
            normalized_text = " ".join(page.text.split())
            for content in self._split_text(normalized_text):
                chunks.append(
                    TextChunk(
                        chunk_index=len(chunks),
                        page_number=page.page_number,
                        content=content,
                    )
                )
        return chunks

    def _split_text(self, text: str) -> list[str]:
        if not text:
            return []
        if len(text) <= self.chunk_size:
            return [text]

        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunks.append(text[start:end].strip())
            if end == len(text):
                break
            start = end - self.chunk_overlap
        return [chunk for chunk in chunks if chunk]
