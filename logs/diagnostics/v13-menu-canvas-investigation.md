# v13: menu canvas, central-tile Blt and unresolved crop

**Source conversation:** «Модульная архитектура модов (12)», Conversation ID `6b1eaac0-711c-83e9-bfa5-a0950175591a`, user message `e87c3aca-1f9c-4b99-8c5b-075ac041f154`.  
**Reported build:** ZanzarahRecompile v13 diagnostic DLL.  
**Reported build status:** DLL compiled with zero warnings.  
**Runtime status:** user explicitly stated that the game was not launched with this build; no runtime result is established.  
**Purpose:** preserve the technical report pasted into the conversation about menu rendering and the next diagnostic capture.  
**Evidence limitation:** the full v13 ZIP/README and raw logs are not present in this report. The observations below are historical report contents, not independently re-verified measurements in this pass.

## 1. Reported observations

The pasted report stated:

- An offscreen surface of 1920×1440, 32-bit, in system memory was created as a 3×3 sheet of 640×480 tiles.
- The menu's main Blt from caller `0x507B42` selected the central tile, source rectangle `(640,480)-(1280,960)`, and copied it to logical destination `(0,0,640,480)`.
- Glyph and sprite Blts followed in logical 640×480 coordinates; the report said the v13 code also scaled those operations.
- No traced Blt wrote into the 1920×1440 canvas. The report did not trace whether the canvas was filled through Lock, BltFast, GetDC or CPU writes.
- `0x564E0A` was identified as a video-frame playback path; its function `0x564D35` performed Lock, decode, Unlock and Blt. The report stated that this path was not called by the menu.
- Six skipped Blts in `0x507B42` were attributed to building a 256×256 font texture atlas, so skipping them was considered correct and unrelated to menu cropping.
- `0x4F44AB` was classified as a startup self-test, not a menu/UI rendering callsite. This is consistent with the later correction in the mixed literary-analysis segment, but the exact v13 report itself remains historical evidence.

## 2. Unresolved crop hypotheses

The report explicitly said that the crop cause was unknown. It listed three unproven hypotheses:

1. The menu may extend beyond the central 640×480 tile into neighboring tiles.
2. Part of the menu may be rendered through D3D in pixel coordinates outside the current Blt scaling path.
3. Logical, canvas and screen coordinates may be mixed.

The report noted that the existing v13 changes scaled destination rectangles but did not modify the source rectangle selected by the game. That would not solve a crop caused by source selection or by a separate D3D path.

None of these hypotheses is a confirmed root cause.

## 3. Proposed diagnostic capture (not confirmed as executed)

The report requested a capture with:

- `[Debug] DumpFrames=1`;
- `Logging=1`, `TraceUIBlt=1`, `PresentTrace=1`;
- first `AspectMode=2`, then a second run with `AspectMode=1`;
- BMP dumps of the 1920×1440 canvas and backbuffer before Flip, plus `Zanzarah.log` and a screenshot.

The stated purpose was to determine whether content existed in neighboring canvas tiles and whether cropping had already occurred before Flip. The conversation excerpt does not confirm that the user performed this capture or supplied the requested files.

## 4. Status

- **Preserved:** report-level observations, negative tracing result, hypotheses and proposed experiment.
- **Not independently verified:** raw CreateSurface/Blt events, function classifications and v13 code behavior.
- **Not performed/confirmed:** requested DumpFrames capture and runtime test.
- **Not established:** exact source of menu crop, full tile atlas contents, any D3D-side menu path and a working v13 menu fix.

Do not merge these results with the separate System(1).zip PresentTrace run or the later AspectMode v10 geometric tests. They are different diagnostic contexts.
