from io import BytesIO

from docx import Document
from docx.enum.text import WD_BREAK

from resumefit.exporter import apply_docx_rewrites, apply_rewrites, build_docx_from_paragraphs, build_tailored_docx
from resumefit.parser import extract_text, read_docx_paragraphs


def test_rewrite_replaces_only_the_selected_occurrence_and_exports_the_whole_cv():
    original = "Fiona Example\n\nProject A\n- Used Python to prepare data.\nProject B\n- Used Python to prepare data."
    draft = apply_rewrites(original, {5: "Prepared data in Python."})
    assert draft == original.rsplit("Used Python to prepare data.", 1)[0] + "Prepared data in Python."

    word_file, used_template = build_tailored_docx(draft)
    document = Document(BytesIO(word_file))
    assert not used_template
    assert [paragraph.text for paragraph in document.paragraphs] == [
        "Fiona Example", "", "Project A", "Used Python to prepare data.",
        "Project B", "Prepared data in Python.",
    ]
    assert document.paragraphs[-1].style.name == "List Bullet"


def test_word_export_keeps_the_template_and_includes_manual_edits():
    original = Document()
    original.sections[0].header.paragraphs[0].text = "Fiona Example"
    original.add_heading("Experience", level=1)
    bullet = original.add_paragraph(style="List Bullet")
    bullet.add_run("Built ")
    bullet.add_run("Power BI").bold = True
    bullet.add_run(" dashboards.").add_break(WD_BREAK.PAGE)
    original.add_table(rows=1, cols=1).cell(0, 0).text = "SQL"
    source = BytesIO()
    original.save(source)

    resume = extract_text("resume.docx", source.getvalue())
    draft = apply_rewrites(resume, {2: "Created Power BI dashboards for reporting."})
    draft = draft.replace("\nSQL", "\nSQL and R")
    word_file, used_template = build_tailored_docx(draft, source.getvalue())
    document = Document(BytesIO(word_file))

    assert used_template
    assert document.sections[0].header.paragraphs[0].text == "Fiona Example"
    assert document.paragraphs[0].style.name == "Heading 1"
    assert document.paragraphs[1].style.name == "List Bullet"
    assert document.paragraphs[1].text == "Created Power BI dashboards for reporting."
    assert any(run.text == "Power BI" and run.bold for run in document.paragraphs[1].runs)
    assert document.paragraphs[1]._p.xpath("./w:r/w:br[@w:type='page']")
    assert document.tables[0].cell(0, 0).text == "SQL and R"

    expanded_draft = draft + "\nEducation\nMcGill University"
    expanded_file, used_template = build_tailored_docx(expanded_draft, source.getvalue())
    assert not used_template
    assert extract_text("resume.docx", expanded_file) == expanded_draft


def test_paragraph_editor_keeps_original_format_when_an_edit_adds_lines():
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches

    document = Document()
    document.sections[0].left_margin = Inches(0.65)
    heading = document.add_heading("Experience", level=1)
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    borders.append(bottom)
    heading._p.get_or_add_pPr().append(borders)
    document.add_paragraph("SQL dashboards\nWeekly finance reporting", style="List Bullet")
    document.add_page_break()
    document.add_heading("Education", level=1)
    source = BytesIO()
    document.save(source)

    paragraphs = read_docx_paragraphs(source.getvalue())
    drafted = apply_docx_rewrites(paragraphs, {2: "Prepared weekly finance reports"})
    assert drafted[1] == "SQL dashboards\nPrepared weekly finance reports"
    edited = drafted[:1] + (drafted[1] + "\nValidated figures in Python",) + drafted[2:]
    exported = Document(BytesIO(build_docx_from_paragraphs(source.getvalue(), edited)))

    assert exported.sections[0].left_margin == Inches(0.65)
    assert exported.paragraphs[0]._p.xpath("./w:pPr/w:pBdr/w:bottom")
    assert exported.paragraphs[1].style.name == "List Bullet"
    assert exported.paragraphs[1].text == edited[1]
    assert exported.paragraphs[2]._p.xpath("./w:r/w:br[@w:type='page']")
    assert exported.paragraphs[3].text == "Education"
