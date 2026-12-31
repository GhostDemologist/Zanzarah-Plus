# AspectMode v10 — historical implementation notes

**Status:** obsolete prototype; retained for provenance only.  
**Source package:** `ZanzarahRecompile_v10_aspect_mode2.zip`.  
**Package date:** 2026-12-14 (archive timestamps).

This document records one historical DLL prototype. It is not the current graphics implementation, not a specification for the Launcher, and not a technical contract for future resolution handling. The current Launcher follows a different approach. The complete resolution mechanism is intended to be implemented and documented in the Launcher; its future technical report is the authoritative source for that implementation.

## What the v10 package contained

- `source/Hook.cpp` — DirectDraw `SetDisplayMode` hook and scene/UI rectangle transformations.
- `source/Zanzarah.ini.example` — prototype configuration.
- `test_tools/aspect_test.cpp` and `test_tools/aspect_extracted.inc` — standalone geometry test.
- `logs/aspect_test_output.txt` — test output.
- `logs/sha256.txt` — hashes.
- `bin/Zanzarah.dll` — built binary, not imported as the current DLL source project.

## Scope of the recorded experiment

The prototype described three values of `AspectMode`:
- `0`: no rectangle transformation;
- `1`: preserve 4:3 with letterboxing;
- `2`: stretch to the full target surface.

It also contained optional UI Blt scaling using a callsite whitelist. The supplied test checked extracted geometry for 1366×768, 1920×1080, 1280×1024 and 1024×768. It did not validate DirectDraw hook behavior in a running game.

The package README reported a successful MinGW-w64 i686 build. A game run, a real successful mode-2 trace, an MSVC build, and cursor/input coordinate correction were not confirmed by that package.

## Evidence and limitations

- ZIP SHA-256: `037421e7584f6b646e01f3b6a8048c194a9770fb568a7e5106b15ff3ce681ebd`.
- `Hook.cpp` SHA-256: `22a1294e106e16a7d96e8a46fac3874e4a9d421cd395675cf7743361c9a9542e`.
- `Zanzarah.ini.example` SHA-256: `b02ae95564e336006542aaf10c85ce9a749d17e143d2e91b512b575295bbba6c`.
- `Zanzarah.dll` SHA-256: `ff166ce2cba44480718ec26c5f007a50ba5c053e25c8f002af3a54960f3e3e08`.

The test establishes only the tested mathematical transformations, not their integration into the game. No implementation details from this prototype should be carried forward as current Launcher requirements without independent confirmation.

## Related files

- [Experiment package README](README.md).
- [Geometry test output](aspect_test_output.txt).
- Exact pre-classification documentation: [archived AspectMode document](../../../docs/archive/pre-restructure-2026-12-30/modifications/graphics/aspect-mode.md).
