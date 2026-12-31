# Temporary research resources

This directory is a temporary research area, not a permanent project dependency. It contains the retained 211 TOML script representations, this README, and `Logs_dump/`, a filtered conversation export containing only Zanzarah-related conversations and their associated attachments. Original FBS resources and all 17 classified CSV/XLSX derivatives have been removed. The per-file review, exact pre-deletion Git blob SHAs, sizes, content categories and documentation references remain recorded below. The TOML corpus is outside the FBS/table cleanup and requires a separate content/necessity review.

## Filtered conversation export

`Logs_dump/` was filtered on 2027-01-01 from all 375 conversation records in the export. A conversation was retained when the case-insensitive string `Zanzarah` appeared anywhere in its serialized record (title, message text, or embedded search metadata). This deliberately preserves incidental/title/search-result mentions rather than applying a subjective relevance threshold. The whole conversation was retained, along with attachments whose `origination_thread_id` matches one of the retained conversation IDs.

- 45 conversations retained across seven `conversations-zanzarah-XX.json` files; 330 unrelated conversations removed.
- 80 associated `.dat` attachments retained; 52 unrelated/unassociated `.dat` files removed.
- 103 associated library metadata records retained; the filename map contains 66 explicit original-name mappings.
- The filtered export contains 90 files, including its updated manifest. The previous all-conversation HTML view, user/settings/ads metadata, global summaries and third-party notice file were removed because they were not required to preserve the selected conversation corpus.
- The retained conversations span 2026-10-30 through 2026-12-29 UTC and contain 4,818 messages (865 user messages).

The 45 conversations fall into these title-derived navigation groups (groups describe conversation threads, not mutually exclusive technical topics):

| Group | Conversations | Messages |
|---|---:|---:|
| Early Zanzarah research | 7 | 2,698 |
| Modular architecture | 18 | 869 |
| Modification catalogue | 14 | 949 |
| Branch / related discussions | 4 | 237 |
| Cross-chat reference | 1 | 35 |
| Incidental mention | 1 | 30 |

The JSON is raw historical evidence, not an authoritative technical specification. User statements, assistant-generated hypotheses and claims of completed work must be checked against the repository and original EXE before being promoted into project documentation. The retention commit is `67df4ec30b40e24319d66163d0da3a04306d846a`.

## Layout

- Original `fbs/` files (`_fb0x00.fbs`–`_fb0x06.fbs`) were removed in cleanup commit `6cbab9b24002cdca7b36a3ef53916f694e3805d2`; their pre-deletion inventory is preserved below.
- `scripts/npc/` — TOML representations of individual NPC records/scripts decoded from FBS05. These are for readability and navigation; they are not original game files and do not replace the FBS source.
- `scripts/` — a small number of additional decoded records kept at the root of this directory; see the script-language reference for the current inventory and their identifiers.
- `scripts/shared/` — shared/system TOML records (for example Guardian, Player, Pixie, and other common definitions).
- `scripts/triggers/` — TOML representations of trigger-related records.
- Original `tables/` CSV/XLSX derivatives (17 files) were removed in the same cleanup commit; their per-file inventory and content classification are preserved below. No workbook or CSV is now a live source of truth.

## Source priority and handling

1. Original binary FBS samples were the primary inputs for the completed audit; they are no longer stored in GitHub after the reviewed cleanup.
2. TOML files are human-readable decoded representations. Because they can reproduce NPC script content, do not automatically classify them as safe merely because they are text files.
3. The reviewed CSV/XLSX files contained row-level resource data, dialogue/script content or record-level annotations and were removed. Their classifications are historical metadata below, not retained datasets.
4. External references such as zzdocs and zzio are comparison material, not proof of identical original-game behavior.

Do not recreate deleted source FBS or derivative tables from memory. If retained TOML content is corrected, record what was changed and why; do not silently present a correction as original source data.

## Retention review (2026-12-31)

The review covers all 24 non-TOML research inputs in the repository tree: seven original FBS files and 17 CSV/XLSX derivatives. Each file was checked by its path, exact Git blob SHA, size, paired export (where applicable), and the contents/role described by the research audit. Git blob SHA is recorded as a repository object identifier, not represented as a SHA-256 checksum.

**Decision executed:** all 7 original FBS files and all 17 CSV/XLSX files were removed in dedicated cleanup commit `6cbab9b24002cdca7b36a3ef53916f694e3805d2`. The durable aggregate findings and limitations are retained in the documentation references listed below. The 211 TOML files remain for a separate corpus-level review; this cleanup did not delete or rewrite them.

### Per-file inventory and decision

| File | Size (bytes) | Git blob SHA | Content category / documentation reference | Decision |
|---|---:|---|---|---|
| `fbs/_fb0x00.fbs` | 739 | `e405705213b3d8648a58a41924a2610b17ccfcf7` | Original FBS index/directory data; aggregate structure in [FBS audit](../references/fbs-original-resource-audit.md), §§1–3 | Remove |
| `fbs/_fb0x01.fbs` | 35,730 | `2d2c030d7e5bb01c52a87bdce7149c7b2c9a64f4` | Original Fairy rows and packed fields; aggregate results in FBS audit, §6 | Remove |
| `fbs/_fb0x02.fbs` | 86,159 | `c24f47e2c322d5ea62493a0084822eee89c47d0f` | Original Text rows; cross-resource and text findings in FBS audit, §§4, 7 | Remove |
| `fbs/_fb0x03.fbs` | 27,724 | `7efa6b2da4d2929ca6fd2da753fc33103db6ac41` | Original Spell rows; aggregate field mapping in FBS audit, §§4, 7 | Remove |
| `fbs/_fb0x04.fbs` | 7,647 | `c24be08b77ace7ae8203131760d903972242ae17` | Original Item rows; aggregate item/resource findings in FBS audit, §§4, 7 | Remove |
| `fbs/_fb0x05.fbs` | 71,904 | `83c81cf7cd13d4115d1510e55485f29564f5dbc7` | Original NPC rows and script payloads; script structure notes in [script language](../references/script-language.md) | Remove |
| `fbs/_fb0x06.fbs` | 163,652 | `9de96d4cf25a76699ef473b610f8377cd8766e48` | Original Dialog rows and text; aggregate UID/reference findings in FBS audit, §4 | Remove |
| `tables/fairy_xp_coefficient_map.csv` | 3,608 | `172c1c80a68a52035c04c0242de173288aa9ab6a` | 79-row Fairy/CardId/UID/Mesh/XP coefficient crosswalk; summary retained in FBS audit, §6 | Remove |
| `tables/fb0x001_fairies_raw_cells.csv` | 163,366 | `5bb2a2b542d7072758f233485c3d38482ba113ae` | 2,133 row-level FBS01 cells with raw bytes, ColumnIndex and decoded values; aggregate distributions retained in FBS audit, §6 | Remove |
| `tables/fb0x002_rasshifrovka.csv` | 184,812 | `85b58d276bab4c7db8cc36dd75cea7b8c5322bd3` | 943 decoded Text rows, including resource strings; aggregate counts/cross-links retained in FBS audit, §§4, 7 | Remove |
| `tables/fb0x002_rasshifrovka.xlsx` | 109,489 | `6435782f0bc6c6a63c8e4c315e3459081a372442` | Workbook counterpart of the decoded FBS02 Text table above | Remove |
| `tables/fb0x003_rasshifrovka.csv` | 84,972 | `0074e9503a80273a4584ce3030fb06fa133935bd` | 120 decoded Spell rows with IDs, parameters and text references; aggregate mappings retained in FBS audit, §§4, 7 | Remove |
| `tables/fb0x003_rasshifrovka.xlsx` | 57,320 | `5b3750478411746c36ec264e882415d4081d2af0` | Workbook counterpart of the decoded FBS03 Spell table above | Remove |
| `tables/fb0x004_rasshifrovka.csv` | 37,226 | `e37b23ae12bde13693fb24a1a29b094685265696` | 74 decoded Item rows plus annotations/descriptions; aggregate findings retained in FBS audit, §§4, 7 | Remove |
| `tables/fb0x004_rasshifrovka.xlsx` | 29,768 | `a054855e4b84c809b1bfadb5a35c87a6d2a82c9c` | Workbook counterpart of the decoded FBS04 Item table above | Remove |
| `tables/fb0x006_dialogs.csv` | 149,809 | `3037e27a4f119cc298368cdfa345874171954490` | 1,140 dialogue rows with text, NPC references and names; aggregate UID/link findings retained in FBS audit, §4 | Remove |
| `tables/fb0x05.csv` | 99,620 | `e97a0769e67ce090c3032007ac13cf2980aa3bfb` | 211 row-level NPC/script payload representations; script-structure conclusions retained in [script language](../references/script-language.md) | Remove |
| `tables/fb0x05.xlsx` | 321,788 | `25d8373f6b3ebbe39e5eee8802a9f940c16526a7` | Workbook counterpart of the FBS05 NPC/script table above | Remove |
| `tables/fbx0s01.csv` | 152,124 | `8c1a66f649c7882d6608955bbc3ce97ac290569d` | Annotated Fairy inventory with record-level stats, evolution, spell slots and model fields; aggregate crosswalk retained in FBS audit, §6 | Remove |
| `tables/fbx0s01.xlsx` | 449,657 | `388ec2d345554a7c5143c0b1338b7194406a0601` | Workbook counterpart of the annotated Fairy inventory above | Remove |
| `tables/Таблица скриптов.csv` | 23,535 | `ef7b78f47b92b6356aa52e125ef7ceb7dc6ca574` | 211-entry NPC/script annotation catalogue with IDs, locations and descriptions; structural findings retained in [script language](../references/script-language.md) | Remove |
| `tables/Таблица скриптов.xlsx` | 78,440 | `804da692037c43ffc2f566950e1dee4de6eef97b` | Workbook counterpart of the NPC/script annotation catalogue above | Remove |
| `tables/Таблица эффектов заклинаний.csv` | 12,461 | `6d4c379888f4ffaab14c0b4d32a43fdf11238a2d` | 97 annotated spell-effect entries; only aggregate ranges and provenance caveats retained in [FBS schema reference](../references/fbs-schema.md) and FBS audit | Remove |
| `tables/Таблица эффектов заклинаний.xlsx` | 15,334 | `37b48982c2bd625a413db15cd94e67bb3902847e` | Workbook counterpart of the annotated spell-effect catalogue above | Remove |

The per-file content categories are based on the CSV headers/sample rows and the existing audit descriptions. XLSX files are paired by basename with their CSV exports; workbook internals were not independently parsed in this review, and the XLSX files are not treated as independent sources of truth. No CSV/XLSX derivative is being reclassified as a safe aggregate. The 211 TOML corpus is explicitly outside this cleanup.

## Historical FBS coverage and retained findings

The seven raw FBS files and their derivatives were present during the research audit and were removed from GitHub in cleanup commit `6cbab9b24002cdca7b36a3ef53916f694e3805d2`; all 17 CSV/XLSX tables were removed in the same commit. The 211 TOML files are a distinct research corpus, not merely disposable text exports: they were created to derive a working description of the script language and understand how scripts are organized and may execute. The earlier blanket default-to-removal treatment is withdrawn. Keep the corpus pending a separate assessment of content and research value; do not delete it as part of the raw-FBS/table cleanup.

Their aggregate row counts, parsing results, cross-resource findings and limitations are documented in [the FBS original-resource audit](../references/fbs-original-resource-audit.md). The durable documentation preserves the distinction between row-cell position and stored ColumnIndex. Do not infer a field's meaning from ColumnIndex alone.

The detailed list of derivative filenames is intentionally not repeated here: the corresponding post-row exports are temporary research artifacts, not permanent project dependencies.

## Cleanup

Durable findings from the deleted FBS inputs and derivatives are recorded in the appropriate `docs/` or `references/` documents. The retained 211 TOML files require a separate corpus-level review before any removal or rewriting; do not treat this completed cleanup as blanket authorization to delete them.