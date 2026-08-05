"""CLI entry point for FAM redline tool."""
import os
import sys
import json
from datetime import datetime
from pathlib import Path
import urllib.request

from . import parser, cdx, converter, redline, toc, filter as fam_filter
from .styles import OXBLOOD, INK, INK_SOFT
from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def date_to_wayback_format(date_str: str) -> str:
    """Convert YYYY-MM-DD to YYYYMMDD."""
    if date_str.lower() == "today":
        date_str = datetime.now().strftime("%Y-%m-%d")
    return date_str.replace("-", "")


def prompt_for_dates():
    """Ask user for start and end dates."""
    print("\n=== FAM Redline Generator ===")
    start = input("Start date (YYYY-MM-DD, or 'today') [default: today]: ").strip() or "today"
    end = input("End date (YYYY-MM-DD, or 'today') [default: today]: ").strip() or "today"

    if start.lower() == "today":
        start = datetime.now().strftime("%Y-%m-%d")
    if end.lower() == "today":
        end = datetime.now().strftime("%Y-%m-%d")

    return start, end


def fetch_fam_html(url: str, wayback_timestamp: str = None) -> str:
    """Fetch FAM HTML from live or Wayback Machine."""
    if wayback_timestamp:
        url = cdx.get_wayback_url(url, wayback_timestamp)

    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return resp.read().decode("utf-8")
    except Exception as e:
        return None


def fetch_subchapter(volume: str, subchapter_id: str, wayback_date: str = None) -> dict:
    """Fetch a subchapter as HTML and parse to IR."""
    url = f"https://fam.state.gov/FAM/{volume}/{subchapter_id}.html"

    # Try Wayback if historical date requested
    html = None
    wayback_ts = None
    if wayback_date:
        wayback_ts = date_to_wayback_format(wayback_date)
        html = fetch_fam_html(url, wayback_ts)

    # Fall back to live or if no wayback date
    if not html:
        html = fetch_fam_html(url)

    if not html:
        return None

    ir = parser.html_to_ir(html)
    return {
        "subchapter_id": subchapter_id,
        "volume": volume,
        "ir": ir,
        "wayback_timestamp": wayback_ts,
    }


def build_per_volume_redline(volume: str, toc_data: dict, before_date: str, after_date: str, output_dir: str):
    """Build a redline document for a single volume."""
    print(f"  Building redline for {volume}...")
    output_volume_dir = os.path.join(output_dir, volume, "redline")
    os.makedirs(output_volume_dir, exist_ok=True)

    results = []
    for sub_id in toc_data.get("subchapter_ids", []):
        before = fetch_subchapter(volume, sub_id, before_date)
        after = fetch_subchapter(volume, sub_id, after_date)

        if not before or not after:
            results.append({
                "subchapter": sub_id,
                "status": "error",
                "error": "fetch failed",
            })
            continue

        # Build redline
        doc, counts = redline.build_redline(before["ir"], after["ir"])

        # Save redline DOCX
        redline_path = os.path.join(output_volume_dir, f"{sub_id}_redline.docx")
        doc.save(redline_path)

        results.append({
            "subchapter": sub_id,
            "volume": volume,
            "status": "modified" if counts["ins_words"] + counts["del_words"] > 0 else "unchanged",
            "insertions_words": counts["ins_words"],
            "deletions_words": counts["del_words"],
        })

    return results


def run_pipeline(start_date: str, end_date: str, output_base: str = "output"):
    """Execute full FAM redline pipeline."""
    # Create dated output directory
    date_range = f"{start_date.replace('-', '')}_to_{end_date.replace('-', '')}"
    output_dir = os.path.join(output_base, date_range)
    os.makedirs(output_dir, exist_ok=True)

    print(f"\nOutput directory: {output_dir}")
    print(f"Date range: {start_date} to {end_date}")

    # Fetch all TOCs
    print("\nFetching table of contents for all volumes...")
    all_results = []

    for volume, title in toc.VOLUME_TITLES.items():
        print(f"  Processing {volume}...")
        try:
            toc_data = toc.fetch_toc(volume)
            if not toc_data:
                continue

            # Build redlines for this volume
            results = build_per_volume_redline(volume, toc_data, start_date, end_date, output_dir)
            all_results.extend(results)
        except Exception as e:
            print(f"    Error: {e}")

    # Generate change index
    print("\nGenerating change indices...")
    build_change_index(all_results, output_dir, include_substantive=True)

    print(f"\n✓ Complete. Output: {output_dir}")
    return output_dir


def build_change_index(results: list, output_dir: str, include_substantive: bool = True):
    """Generate both full and substantive change indices."""
    # Full index
    full_path = os.path.join(output_dir, "change_index_full.xlsx")
    _write_index_xlsx(results, full_path, substantive_only=False)

    # Substantive index
    if include_substantive:
        subst_path = os.path.join(output_dir, "change_index_substantive.xlsx")
        _write_index_xlsx(results, subst_path, substantive_only=True)


def _write_index_xlsx(results: list, path: str, substantive_only: bool = False):
    """Write an index XLSX file."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Change Index"

    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    modified_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    unchanged_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    error_fill = PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid")
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    headers = ["Volume", "Subchapter", "Status", "Insertions", "Deletions", "Total Changes"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border

    row = 2
    total_modified = 0
    total_insertions = 0
    total_deletions = 0

    for r in sorted(results, key=lambda x: (x.get("volume", ""), x.get("subchapter", ""))):
        status = r.get("status", "error")
        ins = r.get("insertions_words", 0)
        dels = r.get("deletions_words", 0)
        total = ins + dels

        # Skip unchanged if substantive-only
        if substantive_only and (status == "unchanged" or total == 0):
            continue

        vol = r.get("volume", "")
        sub = r.get("subchapter", "")
        fill = error_fill if r.get("error") else (modified_fill if status == "modified" else unchanged_fill)

        ws.cell(row=row, column=1).value = vol
        ws.cell(row=row, column=2).value = sub
        ws.cell(row=row, column=3).value = status
        ws.cell(row=row, column=4).value = ins
        ws.cell(row=row, column=5).value = dels
        ws.cell(row=row, column=6).value = total

        for col in range(1, 7):
            cell = ws.cell(row=row, column=col)
            cell.fill = fill
            cell.border = border
            if col in [4, 5, 6]:
                cell.alignment = Alignment(horizontal="right")

        if status == "modified" and not r.get("error"):
            total_modified += 1
            total_insertions += ins
            total_deletions += dels

        row += 1

    # Summary
    row += 1
    summary_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

    ws.cell(row=row, column=1).value = "SUMMARY"
    ws.cell(row=row, column=1).font = Font(bold=True, size=11)
    row += 1

    summary_data = [
        ("Modified", total_modified),
        ("Total Insertions", total_insertions),
        ("Total Deletions", total_deletions),
    ]

    for label, value in summary_data:
        ws.cell(row=row, column=1).value = label
        ws.cell(row=row, column=2).value = value
        ws.cell(row=row, column=1).fill = summary_fill
        ws.cell(row=row, column=2).fill = summary_fill
        ws.cell(row=row, column=1).border = border
        ws.cell(row=row, column=2).border = border
        ws.cell(row=row, column=2).alignment = Alignment(horizontal="right")
        row += 1

    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 12
    ws.column_dimensions["E"].width = 12
    ws.column_dimensions["F"].width = 14

    wb.save(path)
    print(f"  Wrote {path}")


def main():
    """Main entry point."""
    start_date, end_date = prompt_for_dates()
    run_pipeline(start_date, end_date)


if __name__ == "__main__":
    main()
