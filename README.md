# What's up (with the) FAM?

To the American public, the Foreign Affairs Manual (FAM) - the operating manual for the State Department - has always been edited silently. State of the art for granular comparison has been something along the lines of a manual side-by-side of two 10,000+ page documents that are each split across 1,000+ webpages. In other words, granular comparison was not feasible. This opacity prevents accountability, as not knowing what changes have been made to State Department policy makes those changes harder to oppose.

The tool that I provide here makes Foreign Affairs Manual changes transparent. It shows exactly what changed and at what times, so decisions that affect American foreign policy can't hide behind de facto secrecy anymore. Input two dates and and this tool, in conjunction with the Internet Archive, compiles the full FAM for each and redlines it for you, as well as showing you the most substantive changes, how many changes were made per subsection, and other relevant analytics.

## Quick Start

```bash
git clone https://github.com/shinyben/whats-up-fam.git
cd whats-up-fam
pip install -r requirements.txt
python -m fam_redline
```

When prompted, e.g.:
- Start date: `2025-01-19`
- End date: `2026-08-03`

Results appear in `output/20250119_to_20260803/`

## Installation

Requires Python 3.8+

```bash
git clone https://github.com/shinyben/whats-up-fam.git
cd whats-up-fam
pip install -r requirements.txt
python -m fam_redline
```

## Usage Examples

Compare policy before/after specific events or time periods:

```bash
# Before Trump administration vs. current version
Start date: 2025-01-19
End date: [Today's date]

# Specific quarterly comparison
Start date: 2025-01-01
End date: 2025-04-01
```

## Output Format

The tool generates three types of outputs in `output/YYYYMMDD_to_YYYYMMDD/`:

- **change_index_full.xlsx** — All subchapters with insertion/deletion counts
- **change_index_substantive.xlsx** — Policy changes only (dates/versions filtered out)
- **Per-volume redlines/** — Individual DOCX files with Microsoft Word tracked changes

Open redline DOCX files in Microsoft Word to review, accept/reject, or print clean versions.

## Understanding the Output

**Tracked changes:**
- <u style="color:red">Red underlined text</u> = inserted content
- ~~Strikethrough text~~ = deleted content

**Excel indices:**
- "Status" column: modified, unchanged, or error
- "Insertions/Deletions": word counts for each subchapter
- "Substantive" index excludes trivial updates (dates, version numbers, single-space diffs)

## How It Works

0. **Claude**: 'nuff said
1. **Fetch**: Wayback Machine (historical dates) + live fam.state.gov (current)
2. **Parse**: HTML → normalized IR (blocks: headings, paragraphs, tables)
3. **Diff**: Block-level comparison with word-level diffs for modified content
4. **Redline**: OOXML `<w:ins>/<w:del>` tracking for native Word tracked changes
5. **Filter**: Blocklist trivial changes (dates, spaces, version numbers)
6. **Output**: DOCX documents + Excel analytics

## Limitations

- Requires Internet Archive captures
- Cannot track changes to linked/referenced materials (text content only)
- Table changes marked as whole-table add/remove, not cell-level diffs
- Performance: ~15-30 minutes for full 1,160+ subchapters on first run

## Citation

If you use this tool in research or journalism:

```bibtex
@software{whats_up_fam,
  title={What's up (with the) FAM: FAM Policy Transparency Tool},
  author={Gardner, Ben},
  url={https://github.com/shinyben/whats-up-fam},
  year={2026}
}
```

## License

MIT License — see LICENSE file.

## Questions & Feedback

Found a bug? Interested in using this for your research or newsroom? Open an issue or reach out.
