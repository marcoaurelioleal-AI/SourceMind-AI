from dataclasses import dataclass

import fitz


@dataclass(frozen=True)
class PdfPage:
    page_number: int
    text: str


class PdfService:
    def extract_pages(self, file_bytes: bytes) -> list[PdfPage]:
        pages: list[PdfPage] = []
        with fitz.open(stream=file_bytes, filetype="pdf") as document:
            for index, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append(PdfPage(page_number=index, text=text))
        return pages
