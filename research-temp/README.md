# Temporary research resources

This directory is reserved for original game resources temporarily added for reverse-engineering and documentation work.

## Purpose

Files placed here are working inputs for research, not permanent project assets. After the relevant information has been extracted and documented, the original samples may be removed from this repository.

## File handling

- Add resources as individual files in their original, unpacked form whenever the game format provides standalone files.
- Preserve original filenames, extensions, and byte contents.
- Do not rename files based on an assumed format.
- Do not modify the original samples in place. Put converted, decoded, or otherwise transformed outputs outside this directory and document how they were produced.
- Keep archives only when the archive itself is an original game resource or when its internal structure is part of the research; otherwise extract it before adding the files.
- Do not add generated build outputs, executables, or unrelated project files here.

## Suggested grouping

Create subdirectories only when files are actually added:

- `fbs/` — database resources such as Fairy, Spell, Item, NPC, and Dialog tables.
- `scn/` — scene resources.
- `save/` — save-game samples, if needed.
- `other/` — other original resources not covered above.

## Research record and cleanup

For each sample used to support a finding, record its original filename and SHA-256 in the relevant research document or test notes. Record any necessary extraction or decoding steps so that findings can be understood and, where possible, reproduced.

When a research task is complete, move durable findings into the appropriate `docs/` or `references/` document, then remove no-longer-needed binary samples from this directory. Do not treat an unverified interpretation as an established format fact.
