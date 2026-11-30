"""Build Word files from reviewed resume text."""

import re
from difflib import SequenceMatcher
from io import BytesIO
from typing import Dict, List, Optional, Sequence, Tuple

from .parser import docx_paragraphs, resume_bullet_text


def apply_rewrites(resume_text: str, replacements: Dict[int, str]) -> str:
    """Replace only the selected lines, keeping their bullet markers and order."""
    lines = resume_text.split("\n")
    for index, rewrite in replacements.items():
        line = lines[index]
        source = resume_bullet_text(line)
        start = len(line.rstrip()) - len(source)
        lines[index] = line[:start] + " ".join(rewrite.splitlines()).strip() + line[start + len(source):]
    return "\n".join(lines)


def apply_docx_rewrites(paragraphs: Sequence[str], replacements: Dict[int, str]) -> tuple:
    """Map line-based rewrites back to the original paragraph boundaries."""
    lines = apply_rewrites("\n".join(paragraphs), replacements).split("\n")
    edited = []
    offset = 0
    for paragraph in paragraphs:
        end = offset + paragraph.count("\n") + 1
        edited.append("\n".join(lines[offset:end]))
        offset = end
    return tuple(edited)


def _edit_paragraph(paragraph, text: str) -> None:
    """Keep styles, links, and nontext content around edited text."""
    from docx.oxml import OxmlElement

    original = paragraph.text
    if text == original:
        return

    runs = paragraph._p.xpath("./w:r | ./w:hyperlink/w:r")
    spans = []
    fragments = []
    offset = 0
    for run in runs:
        for node in run.xpath("w:t | w:tab | w:br | w:cr | w:noBreakHyphen | w:ptab"):
            fragment = str(node)
            if fragment:
                end = offset + len(fragment)
                spans.append((offset, end, node))
                fragments.append(fragment)
                offset = end
    if not original:
        paragraph.add_run(text)
        return
    if "".join(fragments) != original:
        paragraph.text = text
        return

    # Apply edits in reverse to keep the original character offsets valid.
    changes = SequenceMatcher(None, original, text, autojunk=False).get_opcodes()
    for operation, start, end, new_start, new_end in reversed(changes):
        if operation == "equal":
            continue
        replacement = text[new_start:new_end]
        first = next((index for index, (_, run_end, _) in enumerate(spans) if start < run_end), len(spans) - 1)
        for index in range(first, len(spans)):
            fragment_start, fragment_end, _ = spans[index]
            left = max(0, start - fragment_start)
            right = max(0, end - fragment_start)
            fragment = fragments[index]
            fragments[index] = fragment[:left] + replacement + fragment[right:]
            replacement = ""
            if fragment_end >= end:
                break

    for (_, _, node), fragment in zip(spans, fragments):
        if fragment != str(node):
            contents = OxmlElement("w:r")
            contents.text = fragment
            for child in list(contents):
                node.addprevious(child)
            node.getparent().remove(node)


def build_docx_from_paragraphs(original_docx: bytes, edited: Sequence[str]) -> bytes:
    """Edit text in-place in a copy of the source DOCX, including soft line breaks."""
    from docx import Document

    document = Document(BytesIO(original_docx))
    paragraphs = list(docx_paragraphs(document))
    if len(paragraphs) != len(edited):
        raise ValueError("The edited paragraphs do not match the uploaded Word document.")
    if all(paragraph.text == text for paragraph, text in zip(paragraphs, edited)):
        return original_docx
    for paragraph, text in zip(paragraphs, edited):
        _edit_paragraph(paragraph, text)
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def build_tailored_docx(draft: str, original_docx: Optional[bytes] = None) -> Tuple[bytes, bool]:
    """Export the complete draft and report whether it used the original Word template."""
    from docx import Document
    from docx.shared import Inches, Pt

    lines = draft.split("\n")
    if original_docx is not None:
        document = Document(BytesIO(original_docx))
        paragraphs = list(docx_paragraphs(document))
        original_lines = "\n".join(paragraph.text for paragraph in paragraphs).split("\n")
        changes = SequenceMatcher(None, original_lines, lines, autojunk=False).get_opcodes()
        if all(end - start == new_end - new_start for _, start, end, new_start, new_end in changes):
            offset = 0
            for paragraph in paragraphs:
                line_count = paragraph.text.count("\n") + 1
                _edit_paragraph(paragraph, "\n".join(lines[offset:offset + line_count]))
                offset += line_count

            output = BytesIO()
            document.save(output)
            return output.getvalue(), True

    document = Document()
    section = document.sections[0]
    section.top_margin = section.bottom_margin = Inches(0.65)
    section.left_margin = section.right_margin = Inches(0.7)
    normal = document.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(3)
    for line in lines:
        marker = re.match(r"^\s*(?:[•●▪◦]\s*|[-*–—]\s+)", line)
        if marker:
            document.add_paragraph(line[marker.end():], style="List Bullet")
        else:
            document.add_paragraph(line)

    output = BytesIO()
    document.save(output)
    return output.getvalue(), False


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

