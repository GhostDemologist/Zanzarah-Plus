# Temporary research resources

This directory contains temporary original game resources and readable derivatives used during reverse-engineering. It is a working area, not a permanent project dependency. Samples may be removed after the relevant findings have been extracted and documented.

## Layout

- `fbs/` — original FBS database files (`_fb0x00.fbs`–`_fb0x06.fbs`).
- `scripts/npc/` — TOML representations of individual NPC records/scripts decoded from FBS05. These are for readability and navigation; they are not original game files and do not replace the FBS source.
- `scripts/` — a small number of additional decoded records kept at the root of this directory; see the script-language reference for the current inventory and their identifiers.
- `scripts/shared/` — shared/system TOML records (for example Guardian, Player, Pixie, and other common definitions).
- `scripts/triggers/` — TOML representations of trigger-related records.
- `tables/` — XLSX workbooks and CSV representations used for searching and comparing extracted/annotated data. Treat workbook contents and annotations as secondary research notes, not unquestionable ground truth.

## Source priority and handling

1. Original binary FBS samples are the primary data source.
2. TOML files are human-readable decoded representations. Their mapping back to the FBS row, field, and script slot must be checked where relevant.
3. XLSX workbooks are prior analysis/annotations. They may contain incomplete, outdated, or inaccurate interpretations; verify claims against the FBS bytes, TOML, and original EXE where appropriate.
4. External references such as zzdocs and zzio are comparison material, not proof of identical original-game behavior.

Preserve original filenames and byte contents. Do not edit source FBS files in place. If a TOML or workbook is corrected, record what was changed and why; do not silently present a correction as original source data.

## Cleanup

After a research task is complete, move durable findings into the appropriate `docs/` or `references/` document. Record the source filename and SHA-256 for important findings, plus any decoding steps needed to reproduce them. Then remove no-longer-needed temporary samples from this directory.

