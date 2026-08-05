# What's up (with the) FAM?

To the American public, the Foreign Affairs Manual (FAM) - the operating manual for the State Department - has always been edited silently. State of the art for granular diffs has been something along the lines of a manual side-by-side of two 10,000 page documents that are each split across 1,000 webpages. This opacity prevents accountability, as not knowing what changes have been made to State Department policy makes it harder to oppose them.

This tool makes these changes transparent. It shows exactly what changed and at what times, so decisions that affect American foreign policy can't hide behind de facto secrecy anymore. Input two dates and the Internet Archive compiles the full FAM for each and redlines it for you, as well as showing you the most substantive changes, how many changes were made per subsection, and other relevant analytics.

## Quick Start

```bash
git clone https://github.com/shinyben/whats-up-fam.git
cd whats-up-fam
pip install -r requirements.txt
python -m fam_redline
```

When prompted:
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

Or install for development:
```bash
pip install -e .
fam-redline
```

## Usage Examples

Compare policy before/after specific events or time periods:

```bash
# Before/after Trump administration transition
Start date: 2025-01-20
End date: 2025-06-01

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

1. **Fetch**: Wayback Machine (historical dates) + live fam.state.gov (current)
2. **Parse**: HTML → normalized IR (blocks: headings, paragraphs, tables)
3. **Diff**: Block-level comparison with word-level diffs for modified content
4. **Redline**: OOXML `<w:ins>/<w:del>` tracking for native Word tracked changes
5. **Filter**: Blacklist trivial changes (dates, spaces, version numbers)
6. **Output**: DOCX documents + Excel analytics

## Use Cases

- **Policy transparency**: Track what changed and when across State Department policy
- **Academic research**: Analyze administrative policy evolution over time
- **FOIA analysis**: Compare archived vs current policy versions
- **Advocacy**: Document policy shifts for public interest work

## Limitations

- Requires Internet Archive captures (some FAM volumes unavailable before May 2025)
- Cannot track changes to links/references (text content only)
- Table changes marked as whole-table add/remove, not cell-level diffs
- Performance: ~15-30 minutes for full 1,160+ subchapters on first run

## Contributing

This tool works best with community improvements:

- Add support for other State Dept policy manuals
- Improve date/version pattern detection for better filtering
- Better table diffing strategies
- Performance optimizations for large runs
- Bug reports and edge cases

MIT licensed — fork, modify, and submit PRs.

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

To the American public, the Foreign Affairs Manual (FAM) - the operating manual for the State Department - has always been edited silently. State of the art for granular diffs has been something along the lines of a manual side-by-side of two 10,000 page documents that are each split across 1,000 webpages. This opacity prevents accountability, as not knowing what changes have been made to State Department policy makes it harder to oppose them.

This tool makes these changes transparent. It shows exactly what changed and at what times, so decisions that affect American foreign policy can't hide behind de facto secrecy anymore. Input two dates and the Internet Archive compiles the full FAM for each and redlines it for you, as well as showing you the most substantive changes, how many changes were made per subsection, and other relevant analytics.
