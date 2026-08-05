"""Filter trivial changes (dates, spaces, version numbers) from redline."""
import re

# Patterns for trivial changes
DATE_PATTERNS = [
    r"\d{4}-\d{2}-\d{2}",  # YYYY-MM-DD
    r"\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}",
    r"(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}",
    r"\d{4}",  # Just year (be careful with this one)
]

VERSION_PATTERNS = [
    r"[Rr]ev\.?\s+\d{4}",  # Rev. 2025
    r"[Vv]ersion\s+[\d.]+",
    r"v\.?\s+[\d.]+",
]

# Compile patterns
DATE_RE = re.compile("|".join(f"({p})" for p in DATE_PATTERNS))
VERSION_RE = re.compile("|".join(f"({p})" for p in VERSION_PATTERNS))


def is_single_space_diff(before: str, after: str) -> bool:
    """Check if diff is just multiple spaces -> single space or vice versa."""
    # Normalize all whitespace patterns
    before_norm = re.sub(r"\s+", " ", before).strip()
    after_norm = re.sub(r"\s+", " ", after).strip()
    return before_norm == after_norm


def is_trivial_change(before: str, after: str) -> bool:
    """Detect if a change is trivial (date/space/version update)."""
    # Single space difference
    if is_single_space_diff(before, after):
        return True

    # Compute diff to identify what changed
    before_words = set(re.findall(r"\b\w+\b", before.lower()))
    after_words = set(re.findall(r"\b\w+\b", after.lower()))

    # If only a date/version changed, mark as trivial
    before_date = re.findall(DATE_RE, before)
    after_date = re.findall(DATE_RE, after)
    if before_date or after_date:
        # Remove dates and recheck
        before_no_date = re.sub(DATE_RE, "", before)
        after_no_date = re.sub(DATE_RE, "", after)
        if is_single_space_diff(before_no_date, after_no_date):
            return True

    # Check for version updates
    before_version = re.findall(VERSION_RE, before)
    after_version = re.findall(VERSION_RE, after)
    if before_version or after_version:
        before_no_version = re.sub(VERSION_RE, "", before)
        after_no_version = re.sub(VERSION_RE, "", after)
        if is_single_space_diff(before_no_version, after_no_version):
            return True

    return False


def filter_block_change(before_block, after_block) -> bool:
    """
    Decide if a changed block should be included in substantive report.
    Returns True if substantive (include), False if trivial (exclude).
    """
    if before_block["kind"] != after_block["kind"]:
        return True

    # Tables always substantive
    if before_block["kind"] == "table":
        return True

    # Check text changes
    before_text = before_block.get("text", "")
    after_text = after_block.get("text", "")

    return not is_trivial_change(before_text, after_text)
