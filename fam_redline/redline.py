"""Build tracked-change redlines by diffing two IRs via OOXML injection."""
import difflib
import itertools
from datetime import datetime, timezone
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches
from . import styles

AUTHOR = "FAM-diff"
DATE = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

_id_counter = itertools.count(1)
_counts = {"ins_words": 0, "del_words": 0}


def _run(text, action=None):
    r = OxmlElement("w:r")
    tag = "w:delText" if action == "del" else "w:t"
    t = OxmlElement(tag)
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r.append(t)
    if action in ("ins", "del"):
        wrap = OxmlElement(f"w:{action}")
        wrap.set(qn("w:id"), str(next(_id_counter)))
        wrap.set(qn("w:author"), AUTHOR)
        wrap.set(qn("w:date"), DATE)
        wrap.append(r)
        return wrap
    return r


def _append_run(paragraph, text, action=None):
    if not text:
        return
    if action == "ins":
        _counts["ins_words"] += len(text.split())
    elif action == "del":
        _counts["del_words"] += len(text.split())
    paragraph._p.append(_run(text, action))


def word_diff_into_paragraph(paragraph, before_text: str, after_text: str):
    """Word-level diff with tracked changes."""
    before_words = before_text.split(" ")
    after_words = after_text.split(" ")
    sm = difflib.SequenceMatcher(None, before_words, after_words, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            _append_run(paragraph, " ".join(after_words[j1:j2]))
        elif tag == "delete":
            _append_run(paragraph, " ".join(before_words[i1:i2]), "del")
        elif tag == "insert":
            _append_run(paragraph, " ".join(after_words[j1:j2]), "ins")
        elif tag == "replace":
            _append_run(paragraph, " ".join(before_words[i1:i2]), "del")
            _append_run(paragraph, " ".join(after_words[j1:j2]), "ins")
        if tag != "equal" or (i2 < len(before_words)):
            _append_run(paragraph, " ")


def _block_text(block):
    return block.get("text", "")


def _table_key(block):
    return tuple(tuple(r) for r in block["rows"])


def _block_key(block):
    if block["kind"] == "table":
        return ("table", _table_key(block))
    return (block["kind"], block.get("level"), _block_text(block))


def add_block_paragraph(doc, block, action=None, before_text=None):
    """Add a block as paragraph(s) to document."""
    if block["kind"] == "table":
        rows = block["rows"]
        ncols = max(len(r) for r in rows)
        t = doc.add_table(rows=len(rows), cols=ncols)
        t.style = "Table Grid"
        for i, row in enumerate(rows):
            for j, cell_text in enumerate(row):
                prefix = ""
                if action == "ins":
                    prefix = "[ADDED TABLE] "
                elif action == "del":
                    prefix = "[REMOVED TABLE] "
                t.cell(i, j).text = (prefix if i == 0 and j == 0 else "") + cell_text
                if action == "ins":
                    _counts["ins_words"] += len(cell_text.split())
                elif action == "del":
                    _counts["del_words"] += len(cell_text.split())
        return

    p = doc.add_paragraph()
    indent = block.get("indent", 0)
    if indent:
        p.paragraph_format.left_indent = Inches(0.22 * indent)

    if action is None and before_text is not None:
        word_diff_into_paragraph(p, before_text, _block_text(block))
    elif action == "ins":
        _append_run(p, _block_text(block), "ins")
    elif action == "del":
        _append_run(p, _block_text(block), "del")
    else:
        _append_run(p, _block_text(block))


def build_redline(ir_before: list, ir_after: list) -> Document:
    """Build redline document from two IRs. Returns Document and word counts."""
    global _id_counter, _counts
    _id_counter = itertools.count(1)
    _counts = {"ins_words": 0, "del_words": 0}

    before_keys = [_block_key(b) for b in ir_before]
    after_keys = [_block_key(b) for b in ir_after]
    sm = difflib.SequenceMatcher(None, before_keys, after_keys, autojunk=False)

    doc = Document()
    styles.build_base_styles(doc)

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for j in range(j1, j2):
                add_block_paragraph(doc, ir_after[j])
        elif tag == "delete":
            for i in range(i1, i2):
                add_block_paragraph(doc, ir_before[i], action="del")
        elif tag == "insert":
            for j in range(j1, j2):
                add_block_paragraph(doc, ir_after[j], action="ins")
        elif tag == "replace":
            before_slice = ir_before[i1:i2]
            after_slice = ir_after[j1:j2]
            paired = min(len(before_slice), len(after_slice))
            for k in range(paired):
                b, a = before_slice[k], after_slice[k]
                if a["kind"] == "table" or b["kind"] == "table":
                    add_block_paragraph(doc, b, action="del")
                    add_block_paragraph(doc, a, action="ins")
                else:
                    add_block_paragraph(doc, a, action=None, before_text=_block_text(b))
            for b in before_slice[paired:]:
                add_block_paragraph(doc, b, action="del")
            for a in after_slice[paired:]:
                add_block_paragraph(doc, a, action="ins")

    return doc, dict(_counts)
