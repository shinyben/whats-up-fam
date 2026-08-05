"""Convert intermediate representation (IR) to Word documents."""
from docx import Document
from . import styles


def ir_to_docx(ir_blocks: list) -> Document:
    """Convert IR blocks to a python-docx Document."""
    doc = Document()
    styles.build_base_styles(doc)
    styles.render_ir_blocks(doc, ir_blocks)
    return doc
