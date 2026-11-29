"""Export tailored bullets to a reviewable DOCX file."""

from io import BytesIO
from typing import Dict, List


def build_review_docx(job_title: str, rewrites: List[Dict[str, object]]) -> bytes:
    """Create a simple side-by-side review document, not a replacement resume."""
    from docx import Document
    from docx.shared import Inches

    document = Document()
    document.add_heading("ResumeFit Rewrite Review", level=0)
    document.add_paragraph(job_title or "Target role")
    document.add_paragraph(
        "Review every suggestion before copying it into your resume. ResumeFit does not verify your experience."
    )

    for index, item in enumerate(rewrites, start=1):
        document.add_heading("Suggestion {}".format(index), level=1)
        table = document.add_table(rows=2, cols=2)
        table.style = "Table Grid"
        table.columns[0].width = Inches(1.2)
        table.cell(0, 0).text = "Original"
        table.cell(0, 1).text = str(item.get("source", ""))
        table.cell(1, 0).text = "Rewrite"
        table.cell(1, 1).text = str(item.get("rewrite", ""))
        warnings = item.get("warnings", [])
        if warnings:
            document.add_paragraph("Check: " + "; ".join(str(w) for w in warnings))

    output = BytesIO()
    document.save(output)
    return output.getvalue()

