"""Shared helpers for writing the team's .docx documents in one consistent style.

Used by the document builder scripts in docs/ (each builder imports this module).
Run builders with:
    uv run --no-project --python 3.12 --with python-docx python docs/<builder>.py

Style rules (CLAUDE.md "Team-facing documents"): plain language, a glossary,
short "In plain terms" boxes, every technical term explained the first time it
appears, uncertain values clearly marked.
"""

import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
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
    """Add text, honouring **bold** markers and `code` markers (shown in a monospace font)."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        segs = re.split(r"`([^`\n]+)`", part)
        for j, seg in enumerate(segs):
            if not seg:
                continue
            run = paragraph.add_run(seg)
            run.bold = bold or (i % 2 == 1)
            run.italic = italic
            if size:
                run.font.size = Pt(size)
            if j % 2 == 1:
                run.font.name = "Consolas"
                run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Consolas")
    return paragraph


def _field(paragraph, instruction):
    """Insert a Word field (for example PAGE) into a paragraph, one run per field part."""
    def part(el):
        run = paragraph.add_run()
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        run._r.append(el)

    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    part(begin)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " " + instruction + " "
    part(instr)
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    part(sep)
    shown = OxmlElement("w:t")
    shown.text = "1"
    part(shown)
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    part(end)


def add_page_numbers(doc):
    """Centred 'Page N of M' footer (later sections, such as landscape pages, inherit it)."""
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Page ")
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    _field(p, "PAGE")
    r = p.add_run(" of ")
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    _field(p, "NUMPAGES")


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
    add_page_numbers(doc)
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


def _new_numbering_instance(doc, style_name="List Number"):
    """A fresh numbering instance for the style's list, restarting at 1.

    Without this, every "List Number" paragraph in the document shares one counter, so a
    second numbered list carries on from the end of the first (9, 10, 11 ...).
    """
    numbering = doc.part.numbering_part.numbering_definitions._numbering
    style_numpr = doc.styles[style_name].element.pPr.numPr
    abstract_id = None
    base_id = style_numpr.numId.val
    for num in numbering.findall(qn("w:num")):
        if int(num.get(qn("w:numId"))) == int(base_id):
            abstract_id = num.find(qn("w:abstractNumId")).get(qn("w:val"))
    num = numbering.add_num(int(abstract_id))
    lvl = OxmlElement("w:lvlOverride")
    lvl.set(qn("w:ilvl"), "0")
    start = OxmlElement("w:startOverride")
    start.set(qn("w:val"), "1")
    lvl.append(start)
    num.append(lvl)
    return num.numId


def numbered(doc, items):
    """A numbered list that always starts at 1."""
    num_id = _new_numbering_instance(doc)
    for it in items:
        p = doc.add_paragraph(style="List Number")
        _add_runs(p, it)
        numpr = p._p.get_or_add_pPr().get_or_add_numPr()
        numpr.get_or_add_ilvl().val = 0
        numpr.get_or_add_numId().val = num_id


def _box(doc, label, text, fill):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    _shade(cell, fill)
    _no_split(table.rows[0])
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


def _no_split(row):
    """Keep a table row on one page (Word moves the whole row instead of cutting it)."""
    tr_pr = row._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:cantSplit")) is None:
        tr_pr.insert(0, OxmlElement("w:cantSplit"))


def repeat_header(tbl):
    """Repeat the first row at the top of every page the table runs onto."""
    tr_pr = tbl.rows[0]._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:tblHeader")) is None:
        el = OxmlElement("w:tblHeader")
        el.set(qn("w:val"), "true")
        tr_pr.append(el)


def _keep_with_next(row):
    for cell in row.cells:
        for p in cell.paragraphs:
            p.paragraph_format.keep_with_next = True


LONG_ROW_CHARS = 600   # a row with a cell longer than this may still split across pages


def tidy_table(t, repeat=True):
    """Page-break behaviour: short rows stay whole, the header row repeats and is never
    left alone at the bottom of a page (it stays with the first data row)."""
    for row in t.rows:
        longest = max((len(c.text) for c in row.cells), default=0)
        if longest <= LONG_ROW_CHARS:
            _no_split(row)
    if repeat:
        repeat_header(t)
    # a short lead-in line or caption stays on the same page as its table
    prev = t._tbl.getprevious()
    if prev is not None and prev.tag == qn("w:p"):
        lead = Paragraph(prev, t._parent)
        if 0 < len(lead.text) <= 500:
            lead.paragraph_format.keep_with_next = True
    _keep_with_next(t.rows[0])
    if len(t.rows) > 2:
        _keep_with_next(t.rows[1])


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
    tidy_table(t)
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
