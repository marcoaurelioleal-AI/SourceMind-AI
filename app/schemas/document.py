from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.document import DocumentProcessingStatus


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    original_filename: str
    content_type: str
    file_size: int
    total_pages: int
    total_chunks: int
    processing_status: DocumentProcessingStatus
    error_message: str | None
    created_at: datetime
    updated_at: datetime


class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    total_pages: int
    total_chunks: int
    processing_status: DocumentProcessingStatus


class DocumentChunkRead(BaseModel):
    id: int
    chunk_index: int
    page_number: int | None
    excerpt: str = Field(max_length=500)
