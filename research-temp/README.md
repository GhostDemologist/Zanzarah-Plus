# Temporary research resources

This directory is a temporary research area, not a permanent project dependency. It currently contains original game resources and derivatives that may reproduce game data or script content. The project owner has stated that original FBS resources should eventually be removed from GitHub; decoded material may remain only to the extent that it does not amount to retaining game content. No deletion should be performed until the per-file retention review is complete and recorded.

## Layout

- `fbs/` — original FBS database files (`_fb0x00.fbs`–`_fb0x06.fbs`).
- `scripts/npc/` — TOML representations of individual NPC records/scripts decoded from FBS05. These are for readability and navigation; they are not original game files and do not replace the FBS source.
- `scripts/` — a small number of additional decoded records kept at the root of this directory; see the script-language reference for the current inventory and their identifiers.
- `scripts/shared/` — shared/system TOML records (for example Guardian, Player, Pixie, and other common definitions).
- `scripts/triggers/` — TOML representations of trigger-related records.
- `tables/` — XLSX workbooks and CSV representations used for searching and comparing extracted/annotated data. Treat workbook contents and annotations as secondary research notes, not unquestionable ground truth. The legacy pair `Таблица эффектов заклинаний.csv/.xlsx` contains 97 annotated entries: 43 A entries with codes 0–42 and 54 P entries with codes 1–54. These ranges structurally match the 43-entry critical-hit and nonzero 54-entry support Behavior ranges described by zzdocs, but the table's provenance and the correctness of its descriptions are not yet established.

## Source priority and handling

1. Original binary FBS samples are primary research inputs, but are temporary and scheduled for removal from GitHub after the review described below.
2. TOML files are human-readable decoded representations. Because they can reproduce NPC script content, do not automatically classify them as safe merely because they are text files.
3. CSV/XLSX files vary: some contain row-level game data, dialogue text, or extracted strings; others may be neutral aggregate/crosswalk data or annotations. Classify each file by its actual contents, not by extension.
4. External references such as zzdocs and zzio are comparison material, not proof of identical original-game behavior.

Do not edit source FBS files in place. If a TOML or workbook is corrected, record what was changed and why; do not silently present a correction as original source data.

## Retention review (2026-12-30)

A repository-tree inventory found 236 files under this directory: 7 original FBS files, 211 TOML script representations, and 15 CSV/XLSX research tables, plus this README. This is a path/count inventory, not yet a full content-level retention classification.

| Group | Current treatment | Reason / next action |
|---|---|---|
| `fbs/*.fbs` (7) | Remove in a separate cleanup commit after preserving permitted hashes/metadata and checking documentation dependencies | Original game resources; owner explicitly requested eventual removal |
| `scripts/**/*.toml` (211) | Retain pending a separate corpus-level content/necessity review; no blanket removal decision | Created specifically as a decoded research corpus to study script organization, slots, instruction/argument forms and execution contexts; see `references/script-language.md` |
| `tables/*` (15 remaining) | Classified for removal in a later cleanup commit | Content review found row-level resource data, extracted strings/dialogue, script payloads or record-level annotations across the remaining tables; see `docs/documentation-audit.md` §10.42. The reconciled `Таблица скриптов.csv/.xlsx` pair was removed on 2026-12-30 after its command-language notes were transferred to `references/script-command-catalog.md`. |
| `README.md` | Retain | Neutral inventory and handling policy |

Do not delete files as part of this inventory update. Before cleanup, record each file's path, size, Git blob SHA, content category, documentation references, and decision (`remove`, `retain as neutral methodology/aggregate`, or `replace with a sanitized aggregate`). Preserve only information the owner has approved. If a derivative's status is genuinely unclear, ask before retaining it. After removal, update links and counts and make a dedicated commit listing all deleted paths.


## Historical FBS coverage and retained findings

The seven raw FBS files and their derivatives were present during the research audit. The raw files are scheduled for removal in a separate cleanup commit; all 17 CSV/XLSX tables were classified for removal, and the reconciled `Таблица скриптов.csv/.xlsx` pair has since been deleted. The 211 TOML files are a distinct research corpus, not merely disposable text exports: they were created to derive a working description of the script language and understand how scripts are organized and may execute. The earlier blanket default-to-removal treatment is withdrawn. Keep the corpus pending a separate assessment of content and research value; do not delete it as part of the raw-FBS/table cleanup.

Their aggregate row counts, parsing results, cross-resource findings and limitations are documented in [the FBS original-resource audit](../references/fbs-original-resource-audit.md). The durable documentation preserves the distinction between row-cell position and stored ColumnIndex. Do not infer a field's meaning from ColumnIndex alone.

The detailed list of derivative filenames is intentionally not repeated here: the corresponding post-row exports are temporary research artifacts, not permanent project dependencies.

## Cleanup

After a research task is complete, move durable findings into the appropriate `docs/` or `references/` document. Record the source filename and SHA-256 for important findings, plus any decoding steps needed to reproduce them. Then remove no-longer-needed temporary samples from this directory.

