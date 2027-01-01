# Arena 0221 — BSP lighting artifact investigation

**Task ID:** RES-BSP-0221-LIGHTING (archive-derived tracking label; not yet registered as a confirmed EXE task)  
**Source conversation:** `6ae24a3b-7d2c-83ea-9a91-950ffda826ed`, 2026-10-28 UTC.  
**Source segment:** [bsp-lighting-artifact-6ae24a3b.md](../conversation-archive/segments/bsp-lighting-artifact-6ae24a3b.md).  
**Status:** historical experiment chain preserved; no fix established and no current binary/resource re-analysis claimed.

## Question

Investigate square-shaped over/under-lit regions reported on arena 0221, absent (or less visible) on arena 0421. The original discussion considered BSP world geometry, material assignment, UVs, vertex pre-lighting and world flags. The goal here is to preserve the experiment sequence and evidence limits, not to select a cause prematurely.

## User-reported observations and experiments

1. Replacing `SD_0221.BSP` with `SD_0421.BSP` (renaming the latter to the former) removed the visual artifact, but also changed the arena's texture/material content. This is evidence that the relevant difference is present in the BSP data, not proof that the root cause is lighting.
2. A bulk copy experiment retained data in 0221 up to the marker `abl05th`, then used data from 0421 starting at `aai21th`. The square artifact disappeared, while texture assignment/UV appearance became corrupted. Exact byte boundaries were not recorded in the user message. This implicates some data in the copied region but does not isolate a field.
3. A world-header flag experiment changed the first byte at HxD row `00000040`, described as file offset `0x48`, from `7C` to `5C` (clearing mask `0x20`, labelled Light in the discussion). The user reported no visible change.
4. A second proposed one-byte change `7C` → `3C` (clearing mask `0x40`, labelled ModulateMaterialColor) was suggested, but the archive does not contain a distinct user result attributable to that isolated test. Do not mark it tested.
5. An early instruction alternated between offset `0x48` and the HxD row `00000040`; these are consistent if the first byte is at column +8, but the semantic interpretation of the field and mask still requires independent validation.

## Prior structural observations in the conversation — unverified in this log

An earlier assistant response reported:
- BSP version 11 for both files;
- three geometry sectors per file;
- 0221: 1810 triangles / 4876 vertices; 0421: 1700 triangles / 4628 vertices;
- 15 materials in each file;
- a material record near 0221 offset `0x7C0` referencing `_invisibt` / `_invisibm`, unlike the corresponding material in 0421;
- no invalid triangle indices or non-finite UVs in the examined sectors.

These are **historical assistant-reported analysis results**, not independently revalidated in the present pass. They must not be promoted to confirmed facts until the original BSP files are re-read and the parser/method is recorded. In particular, the different vertex/triangle counts conflict with the user's early visual impression that the arena geometry is identical; the actual files and the meaning of “same geometry” need to be distinguished.

## Current interpretation

- The bulk-copy experiment establishes correlation between a broad copied region and disappearance of the artifact, while simultaneously damaging texture mapping. It does not identify vertex colors, normals, material flags, triangle indices or UVs as the cause.
- The `7C → 5C` experiment is a negative user-reported result for that one-byte modification under the tested conditions.
- The `7C → 3C` experiment has no independently attributable result in the preserved chronology.
- The material at `0x7C0` and the invisible texture names are leads only; no evidence links that material to the exact visible square.
- zzdocs, RenderWare references and zanzarah-tools are format/reimplementation references. They do not prove the original game's exact runtime interpretation.

## Next research step

If the BSP inputs are reintroduced for a new pass, preserve originals and identify their hashes first. Then:
1. locate exact marker offsets and reconstruct the exact copied range;
2. parse nested RenderWare structures and map changed subranges to materials, triangle indices, UVs, vertex colors and normals;
3. identify the problem square in world coordinates and map its triangles to material indices;
4. isolate one data class at a time and record separate runtime outcomes.

Do not issue another byte-replacement recommendation until the exact field, file offset, original bytes and effect have been independently verified.
