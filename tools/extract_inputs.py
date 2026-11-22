"""Regenerate plain-text copies of the reference documents in Inputs/.

Why: .docx/.xlsx files can't be read directly by most agents. This writes a
.txt next-door copy of each one into reference/inputs-text/ so anyone can
grep or read them. Inputs/ itself is never modified.

Usage (from the repo root):
    python -I tools/extract_inputs.py

Only the standard library is used (plus openpyxl for .xlsx, if installed).
Images embedded in .docx files are not copied, except the ones listed in
KEEP_IMAGES, which go to reference/images/.
"""
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "Inputs")
OUT = os.path.join(ROOT, "reference", "inputs-text")
IMG_OUT = os.path.join(ROOT, "reference", "images")

# (docx file name, media name inside the docx, output image name)
KEEP_IMAGES = [
    ("Concept Development Documentation.docx", "image1.png", "concept3_vivek_sketch.png"),
]

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def para_text(p):
    parts = []
    for node in p.iter():
        if node.tag == W + "t" and node.text:
            parts.append(node.text)
        elif node.tag == W + "tab":
            parts.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            parts.append("\n")
        elif node.tag.endswith("}blip"):
            parts.append("[IMAGE]")
    style = None
    ppr = p.find(W + "pPr")
    if ppr is not None:
        ps = ppr.find(W + "pStyle")
        if ps is not None:
            style = ps.get(W + "val")
        if ppr.find(W + "numPr") is not None:
            parts.insert(0, "- ")
    txt = "".join(parts)
    if style and style.lower().startswith("heading"):
        lvl = re.sub(r"\D", "", style) or "1"
        txt = "#" * int(lvl) + " " + txt
    elif style and style.lower() == "title":
        txt = "# " + txt
    return txt


def table_text(tbl):
    rows = []
    for tr in tbl.findall(W + "tr"):
        cells = []
        for tc in tr.findall(W + "tc"):
            cell_parts = []
            for child in tc:
                if child.tag == W + "p":
                    cell_parts.append(para_text(child))
                elif child.tag == W + "tbl":
                    cell_parts.append(table_text(child))
            cells.append(" / ".join(x for x in cell_parts if x.strip()))
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def body_text(body):
    out = []
    for child in body:
        if child.tag == W + "p":
            out.append(para_text(child))
        elif child.tag == W + "tbl":
            out.append(table_text(child))
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                out.append(body_text(content))
    return "\n".join(out)


def docx_to_text(path):
    with zipfile.ZipFile(path) as z:
        doc = ET.fromstring(z.read("word/document.xml"))
    text = body_text(doc.find(W + "body"))
    return re.sub(r"\n{3,}", "\n\n", text)


def xlsx_to_text(path):
    try:
        import openpyxl
    except ImportError:
        return "(openpyxl not installed; open the .xlsx directly)"
    wb = openpyxl.load_workbook(path, data_only=True)
    lines = []
    for ws in wb.worksheets:
        lines.append(f"=== Sheet: {ws.title}")
        for row in ws.iter_rows(values_only=True):
            if any(c is not None for c in row):
                lines.append(" | ".join("" if c is None else str(c) for c in row))
    return "\n".join(lines)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(IMG_OUT, exist_ok=True)
    for name in sorted(os.listdir(SRC)):
        path = os.path.join(SRC, name)
        stem, ext = os.path.splitext(name)
        ext = ext.lower()
        if ext == ".docx":
            text = docx_to_text(path)
        elif ext == ".xlsx":
            text = xlsx_to_text(path)
        else:
            continue  # .md/.png/.pdf are readable as-is
        header = f"[Plain-text copy of Inputs/{name}. Regenerate with tools/extract_inputs.py. Do not edit.]\n\n"
        with open(os.path.join(OUT, stem + ".txt"), "w", encoding="utf-8") as f:
            f.write(header + text)
        print(f"{name}: {len(text)} chars")
    for docx_name, media, out_name in KEEP_IMAGES:
        path = os.path.join(SRC, docx_name)
        if os.path.exists(path):
            with zipfile.ZipFile(path) as z:
                data = z.read("word/media/" + media)
            with open(os.path.join(IMG_OUT, out_name), "wb") as f:
                f.write(data)
            print(f"image: {out_name}")


if __name__ == "__main__":
    sys.exit(main())
