"""Quiet Ledger design system: minimal styling with hierarchy via size/weight."""
import re
from docx.shared import Pt, Inches, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OXBLOOD = RGBColor(0x6E, 0x2A, 0x2A)
INK = RGBColor(0x20, 0x1D, 0x1A)
INK_SOFT = RGBColor(0x56, 0x50, 0x48)
HAIRLINE = "DED4C6"

CITATION_RE = re.compile(r"^(\d+\s+FAM\s+\d+(?:\.\d+)?(?:-\d+)?(?:\([A-Za-z0-9]+\))*)\s+(.*)$")
HEADING_SIZES = {2: (12.5, 15.5), 3: (11, 13.5), 4: (10, 12)}


def split_citation(text):
    m = CITATION_RE.match(text)
    if m:
        return m.group(1), m.group(2)
    return None, text


def add_bottom_hairline(paragraph, color=HAIRLINE, size_eighths=4, space=4):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size_eighths))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def build_base_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Georgia"
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.25


def add_subchapter_number(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text.upper())
    r.font.name = "Constantia"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = OXBLOOD
    rPr = r._r.get_or_add_rPr()
    spacing = OxmlElement("w:spacing")
    spacing.set(qn("w:val"), "40")
    rPr.append(spacing)
    return p


def add_title(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(20)
    r = p.add_run(text)
    r.font.name = "Constantia"
    r.font.size = Pt(19)
    r.font.color.rgb = INK
    return p


def add_ct_line(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(28)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(9)
    r.font.color.rgb = INK_SOFT
    return p


def add_heading(doc, text, level):
    citation, rest = split_citation(text)
    num_size, text_size = HEADING_SIZES.get(level, (11, 13.5))

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18 if level == 2 else 12)
    p.paragraph_format.space_after = Pt(4)

    if citation:
        r1 = p.add_run(citation + "  ")
        r1.font.name = "Constantia"
        r1.font.size = Pt(num_size)
        r1.font.bold = True
        r1.font.color.rgb = OXBLOOD
        r2 = p.add_run(rest)
    else:
        r2 = p.add_run(text)

    r2.font.name = "Constantia"
    r2.font.size = Pt(text_size)
    r2.font.bold = True
    r2.font.color.rgb = INK

    if level == 2:
        p.paragraph_format.space_after = Pt(10)
        add_bottom_hairline(p)
    return p


def add_body_paragraph(doc, text, indent=0):
    p = doc.add_paragraph(text)
    if indent:
        p.paragraph_format.left_indent = Inches(0.22 * indent)
    return p


def add_table(doc, rows):
    ncols = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            cell = t.cell(i, j)
            cell.text = cell_text
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.name = "Georgia"
                    run.font.size = Pt(9.5)
    return t


def render_ir_blocks(doc, ir):
    for block in ir:
        kind = block["kind"]
        if kind == "subchapter_number":
            add_subchapter_number(doc, block["text"])
        elif kind == "title":
            add_title(doc, block["text"])
        elif kind == "heading":
            add_heading(doc, block["text"], block.get("level", 2))
        elif kind in ("ctline_centered", "ctline_flush"):
            add_ct_line(doc, block["text"])
        elif kind == "paragraph":
            add_body_paragraph(doc, block["text"], block.get("indent", 0))
        elif kind == "table":
            add_table(doc, block["rows"])
        else:
            add_body_paragraph(doc, block.get("text", ""))
