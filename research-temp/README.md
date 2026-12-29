# Temporary research resources

This directory contains temporary original game resources and readable derivatives used during reverse-engineering. It is a working area, not a permanent project dependency. Samples may be removed after the relevant findings have been extracted and documented.

## Layout

- `fbs/` — original FBS database files (`_fb0x00.fbs`–`_fb0x06.fbs`).
- `scripts/npc/` — TOML representations of individual NPC records/scripts decoded from FBS05. These are for readability and navigation; they are not original game files and do not replace the FBS source.
- `scripts/shared/` — shared/system TOML records (for example Guardian, Player, Pixie, and other common definitions).
- `scripts/triggers/` — TOML representations of trigger-related records.
- `tables/` — XLSX workbooks containing previously extracted/annotated data. Treat workbook contents as secondary research notes, not unquestionable ground truth.

## Source priority and handling

1. Original binary FBS samples are the primary data source.
2. TOML files are human-readable decoded representations. Their mapping back to the FBS row, field, and script slot must be checked where relevant.
3. XLSX workbooks are prior analysis/annotations. They may contain incomplete, outdated, or inaccurate interpretations; verify claims against the FBS bytes, TOML, and original EXE where appropriate.
4. External references such as zzdocs and zzio are comparison material, not proof of identical original-game behavior.

Preserve original filenames and byte contents. Do not edit source FBS files in place. If a TOML or workbook is corrected, record what was changed and why; do not silently present a correction as original source data.

## Cleanup

After a research task is complete, move durable findings into the appropriate `docs/` or `references/` document. Record the source filename and SHA-256 for important findings, plus any decoding steps needed to reproduce them. Then remove no-longer-needed temporary samples from this directory.

## Exporting XLSX tables for analysis

A helper script is available at `tools/export_research_xlsx.py`. It exports every worksheet from the workbooks in `research-temp/tables/` into separate UTF-8 CSV files under `research-temp/tables/csv/`. It also writes a `manifest.json` per workbook with the source SHA-256 and worksheet metadata. Original XLSX files are not modified.

On Windows, open a terminal in the repository folder and run:

```powershell
py -m pip install openpyxl
py tools/export_research_xlsx.py
```

By default, formulas are exported as formula expressions. To export cached formula results instead, run:

```powershell
py tools/export_research_xlsx.py --data-only
```

CSV does not preserve Excel formatting, column widths, images, or the visual layout of merged cells. The manifest records merged ranges and other structural metadata. Keep the XLSX originals as the authoritative copy of the prior workbook annotations.

