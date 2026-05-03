from io import BytesIO

import pytest
from fastapi import HTTPException
from starlette.datastructures import Headers, UploadFile

from app.services.document_service import DocumentService


def test_upload_rejects_non_pdf_file() -> None:
    upload = UploadFile(
        filename="notes.txt",
        file=BytesIO(b"not a pdf"),
        headers=Headers({"content-type": "text/plain"}),
    )

    with pytest.raises(HTTPException) as exc_info:
        DocumentService.validate_pdf_upload(upload)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Only PDF files are supported."


def test_upload_rejects_pdf_extension_with_wrong_content_type() -> None:
    upload = UploadFile(
        filename="document.pdf",
        file=BytesIO(b"not a pdf"),
        headers=Headers({"content-type": "text/plain"}),
    )

    with pytest.raises(HTTPException) as exc_info:
        DocumentService.validate_pdf_upload(upload)

    assert exc_info.value.status_code == 400
