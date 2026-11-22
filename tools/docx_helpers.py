"""Shared helpers for writing the team's .docx documents in one consistent style.

Used by the document builder scripts in docs/ (each builder imports this module).
Run builders with:
    uv run --no-project --python 3.12 --with python-docx python docs/<builder>.py

Style rules (CLAUDE.md "Team-facing documents"): plain language, a glossary,
short "In plain terms" boxes, every technical term explained the first time it
appears, uncertain values clearly marked.
"""

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ACCENT = RGBColor(0x1F, 0x4E, 0x79)      # dark blue headings
PLAIN_FILL = "E8F1FA"                    # light blue "In plain terms" box
DECISION_FILL = "E9F5E9"                 # light green decision box
UNSURE_FILL = "FFF4E0"                   # light amber "not sure yet" box
HEADER_FILL = "D9E2F3"                   # table header row


def _shade(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def _set_cell_text(cell, text, bold=False, size=None, italic=False):
    cell.text = ""
    p = cell.paragraphs[0]
    _add_runs(p, text, bold=bold, size=size, italic=italic)
    return p


def _add_runs(paragraph, text, bold=False, size=None, italic=False):
    """Add text, honouring **bold** markers inside the string."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        run = paragraph.add_run(part)
        run.bold = bold or (i % 2 == 1)
        run.italic = italic
        if size:
            run.font.size = Pt(size)
    return paragraph


def new_document(title, subtitle=None, meta_line=None):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    for name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
        h = doc.styles[name]
        h.font.name = "Calibri"
        h.font.size = Pt(size)
        h.font.color.rgb = ACCENT
    for section in doc.sections:
        section.left_margin = section.right_margin = Inches(0.9)
        section.top_margin = section.bottom_margin = Inches(0.8)
    t = doc.add_paragraph()
    r = t.add_run(title)
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = ACCENT
    if subtitle:
        p = doc.add_paragraph()
        rr = p.add_run(subtitle)
        rr.font.size = Pt(13)
        rr.italic = True
    if meta_line:
        p = doc.add_paragraph()
        rr = p.add_run(meta_line)
        rr.font.size = Pt(9.5)
        rr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    return doc


def heading(doc, text, level=1):
    return doc.add_heading(text, level=level)


def para(doc, text, bold=False, italic=False, size=None, align=None):
    p = doc.add_paragraph()
    _add_runs(p, text, bold=bold, italic=italic, size=size)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def bullets(doc, items, style="List Bullet"):
    for it in items:
        p = doc.add_paragraph(style=style)
        _add_runs(p, it)


def numbered(doc, items):
    bullets(doc, items, style="List Number")


def _box(doc, label, text, fill):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    _shade(cell, fill)
    p = cell.paragraphs[0]
    r = p.add_run(label + "  ")
    r.bold = True
    r.font.color.rgb = ACCENT
    _add_runs(p, text)
    doc.add_paragraph()
    return table


def plain_terms(doc, text):
    """The short 'In plain terms' summary box at the top of a section."""
    return _box(doc, "In plain terms:", text, PLAIN_FILL)


def decision_box(doc, text):
    return _box(doc, "Decision:", text, DECISION_FILL)


def unsure_box(doc, text):
    """Flag uncertainty explicitly: what we don't know and how we'll find out."""
    return _box(doc, "Not sure yet:", text, UNSURE_FILL)


def table(doc, header, rows, widths_in=None, font_size=9.5, header_fill=HEADER_FILL):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        _set_cell_text(c, h, bold=True, size=font_size)
        _shade(c, header_fill)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            _set_cell_text(cells[i], str(val), size=font_size)
    if widths_in:
        for row in t.rows:
            for i, w in enumerate(widths_in):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


def glossary(doc, terms):
    """terms: list of (term, plain explanation)."""
    return table(doc, ["Term", "What it means"], terms, widths_in=[1.7, 5.0])


def figure(doc, path, width_in=5.5, caption=None):
    doc.add_picture(str(path), width=Inches(width_in))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if caption:
        p = para(doc, caption, italic=True, size=9.5, align="center")
        return p


def save(doc, path):
    doc.save(str(path))
    return path
