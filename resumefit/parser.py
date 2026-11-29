"""Resume file parsing utilities."""

from io import BytesIO
from pathlib import Path


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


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

    from docx import Document

    document = Document(BytesIO(file_bytes))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            paragraphs.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(paragraphs).strip()


def likely_resume_bullets(text: str) -> list:
    """Return lines that look like resume accomplishment bullets."""
    bullets = []
    for raw_line in text.splitlines():
        line = raw_line.strip().lstrip("•-*–— ").strip()
        if len(line.split()) >= 6 and len(line) <= 350:
            bullets.append(line)
    return bullets

