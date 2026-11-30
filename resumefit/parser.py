"""Resume file parsing utilities."""

from io import BytesIO
from pathlib import Path


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}
BULLET_PREFIX = "•●▪◦-*–— \t"


def docx_paragraphs(document):
    """Yield editable paragraphs, including those in tables, headers and footers."""
    from docx.parts.hdrftr import FooterPart, HeaderPart
    from docx.text.paragraph import Paragraph

    related_parts = document.part.related_parts.values()
    roots = [part.element for part in related_parts if isinstance(part, HeaderPart)]
    roots.append(document.element.body)
    roots.extend(part.element for part in related_parts if isinstance(part, FooterPart))
    for root in roots:
        for element in root.xpath(".//w:p"):
            yield Paragraph(element, document)


def read_docx_paragraphs(file_bytes: bytes) -> tuple:
    """Read paragraph text in the same order used when updating the document."""
    from docx import Document

    return tuple(paragraph.text for paragraph in docx_paragraphs(Document(BytesIO(file_bytes))))


def extract_text(file_name: str, file_bytes: bytes) -> str:
    """Extract text from a supported resume upload."""
    suffix = Path(file_name).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError("Please upload a PDF, DOCX, or TXT file.")

    if suffix == ".txt":
        return file_bytes.decode("utf-8", errors="replace").strip()

    if suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(file_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()

    return "\n".join(read_docx_paragraphs(file_bytes))


def resume_bullet_text(line: str) -> str:
    """Strip the indentation and marker used in source lines."""
    return line.strip().lstrip(BULLET_PREFIX).strip()


def likely_resume_bullets(text: str) -> list:
    """Return lines that look like resume accomplishment bullets."""
    bullets = []
    for raw_line in text.split("\n"):
        line = resume_bullet_text(raw_line)
        if len(line.split()) >= 6 and len(line) <= 350:
            bullets.append(line)
    return bullets

