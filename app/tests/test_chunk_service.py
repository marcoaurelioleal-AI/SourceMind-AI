from app.services.chunk_service import ChunkService
from app.services.pdf_service import PdfPage


def test_chunking_preserves_overlap_and_page_number() -> None:
    service = ChunkService(chunk_size=10, chunk_overlap=3)
    page = PdfPage(page_number=2, text="abcdefghijklmnopqrstuvwxyz")

    chunks = service.create_chunks([page])

    assert [chunk.content for chunk in chunks] == [
        "abcdefghij",
        "hijklmnopq",
        "opqrstuvwx",
        "vwxyz",
    ]
    assert [chunk.page_number for chunk in chunks] == [2, 2, 2, 2]
    assert [chunk.chunk_index for chunk in chunks] == [0, 1, 2, 3]


def test_chunk_service_rejects_overlap_equal_to_chunk_size() -> None:
    try:
        ChunkService(chunk_size=100, chunk_overlap=100)
    except ValueError as exc:
        assert "chunk_overlap" in str(exc)
    else:
        raise AssertionError("ChunkService should reject invalid overlap.")
