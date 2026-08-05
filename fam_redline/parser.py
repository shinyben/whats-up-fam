"""Parse FAM HTML pages to normalized intermediate representation (IR)."""
import re
from bs4 import BeautifulSoup

SKIP_CLASSES = {"HeaderFooterClassificationIndicator"}

HEADING_CLASSES = {
    "FAMHeading20SubchapterNumber": ("subchapter_number", 0),
    "FAMHeading20": ("title", 0),
    "FAMHeading18": ("heading", 2),
    "FAMHeading16": ("heading", 3),
    "FAMHeading14": ("heading", 4),
}
CTLINE_CLASSES = {"FAMCTLineCentered": "ctline_centered", "FAMCTLineFlush": "ctline_flush"}
INDENT_CLASSES = {
    "FAMBodyTexta": 1,
    "FAMBodyTextabc": 1,
    "FAMBodyTexti": 2,
    "FAMBodyBlockquote": 1,
    "FAMBullet": 1,
}


def norm_text(s: str) -> str:
    """Collapse whitespace and strip."""
    return re.sub(r"\s+", " ", s).strip()


def iter_content_blocks(node):
    """Yield p/table elements, transparently descending through div wrappers."""
    for child in node.find_all(recursive=False):
        if child.name in ("p", "table"):
            yield child
        elif child.name == "div":
            yield from iter_content_blocks(child)


def parse_table(table_tag):
    """Extract table rows as lists of cell text."""
    rows = []
    for tr in table_tag.find_all("tr"):
        cells = []
        for cell in tr.find_all(["td", "th"]):
            cells.append(norm_text(cell.get_text(" ", strip=True)))
        if cells:
            rows.append(cells)
    return rows


def html_to_ir(html: str) -> list:
    """Parse FAM HTML to intermediate representation."""
    soup = BeautifulSoup(html, "lxml")
    section = soup.find("div", class_="WordSection1")
    if section is None:
        section = soup.body

    blocks = []
    for el in iter_content_blocks(section):
        if el.name == "table":
            rows = parse_table(el)
            if rows:
                blocks.append({"kind": "table", "rows": rows})
            continue

        classes = el.get("class") or []
        if any(c in SKIP_CLASSES for c in classes):
            continue

        text = norm_text(el.get_text(" ", strip=True))
        if not text:
            continue

        matched = False
        for c in classes:
            if c in HEADING_CLASSES:
                kind, level = HEADING_CLASSES[c]
                blocks.append({"kind": kind, "level": level, "class": c, "text": text})
                matched = True
                break
            if c in CTLINE_CLASSES:
                blocks.append({"kind": CTLINE_CLASSES[c], "class": c, "text": text})
                matched = True
                break
        if matched:
            continue

        indent = 0
        for c in classes:
            if c in INDENT_CLASSES:
                indent = INDENT_CLASSES[c]
                break
        blocks.append({"kind": "paragraph", "class": (classes[0] if classes else None), "indent": indent, "text": text})

    return blocks
