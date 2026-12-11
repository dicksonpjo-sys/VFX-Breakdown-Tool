# Task card: Plan v0.4 rev4 (new stand-in picture idea, welcome screen, easy install; updates CP3 and adds CP4)

Written by the Desk (3rd), 11 Dec 2026 17:37 IST, on Dickson's yes (11 Dec 2026 17:37 IST: "Fresh Plan chat").
Type: Plan. Size: medium. Model: Opus class, medium effort. Branch: `spec-v0.4-rev4` (push there; the Desk merges).
Owner: Dickson, a film editor who does not code, on Windows. Plain words. Decisions by pop-up, recommended first.

## Read first
CLAUDE.md and its list; `docs/tasks/build-v0.4.md` (the v0.4 build card; CP1 and CP2 are built and Desk-checked, CP3
not started; read its Report); `docs/tasks/plan-v0.4-rev2.md` (history of decisions); the approved prototype
https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89 (source `docs/design/v0.4-rev2-prototype/`; read the artifact first, it
may have changed). In code, search only: `breakdown_tool/ui/` (standin, pics, previewpanel, sidebar), `projects.py`,
`tools/build_handover_zip.py`, `run_windows.bat`. Do not read large files whole.

## What Dickson asked (11 Dec 2026, after seeing CP1 + CP2; his words summarised by the Desk)
1. **The ant stand-in is not good enough.** Make a different concept for the built-in pictures that show before,
   after and every transition/choice in the tool. Show him 2 or 3 ideas on the prototype; he picks.
2. **Previews of all the tools are built into the software**: the moving picture on every choice and the small
   preview play the moment the tool opens, with no user files and no extra steps. (Desk reading of his words "not a
   sample project, a preview of all the tools": **confirm this reading with him by pop-up first.**) This is CP3's
   moving pictures, with the new concept.
3. **Pictures never stretch**: on minimise, maximise or any window size they keep their proportions (letterbox, not
   stretch). **Multi-monitor**: moving the window between screens of different resolution or scaling adjusts everything
   (per-monitor DPI), still with no scroll bar at 1366x768.
4. **Remove the dim / desaturate "before" side entirely** (Dickson: "Remove it entirely. Don't change any color in
   between"). No colour change anywhere in the video; drop `before_dim`/`before_saturation` and their Fine-tune rows.
5. **Easiest install, fewest clicks — the main goal when shipping.** FFmpeg (`ffmpeg.exe`, `ffprobe.exe`, licence)
   is **inside the ZIP**; nothing is copied by hand. **Python is the only thing installed**, and every Python link
   given anywhere (README, run_windows.bat messages, chats) is the **direct installer**:
   https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe (opening it downloads it at once). Count the
   clicks from "ZIP received" to "first breakdown" and make it as few as possible; write the count in the card.
6. **Welcome screen + project dashboard** (Dickson: in v0.4, as **checkpoint 4**): when the tool opens, a welcome
   screen shows all created projects; the project dashboard has a "new project" choice and the list of existing
   projects. Draw it on the prototype first.
7. **Future, not now:** timeline tab (already parked in build-plan "Later").

## Decisions already made by Dickson (11 Dec 2026 17:37 IST)
- Python: direct download link (not bundled).
- FFmpeg: bundled in the ZIP.
- Welcome screen + dashboard: v0.4 checkpoint 4.
- No colour change: dim/desaturate removed entirely.

## The job
1. Confirm reading of ask 2 by pop-up. Then update the **prototype** (same artifact): 2-3 new stand-in concepts to
   pick from, the welcome screen and the project dashboard, resize behaviour. Click-through; ask by pop-up; revise
   until Dickson says approved.
2. Update `docs/tasks/build-v0.4.md`: rewrite **checkpoint 3** (moving pictures and small preview with the new concept,
   no stretch, multi-monitor, dim removed, FFmpeg in ZIP, Python link, click count) and add **checkpoint 4** (welcome
   screen and dashboard). Check targets first, about three Dickson rows each, written so he can do them **without
   preparing any files** (the built-in previews and, if needed, a shot the tool makes itself), rollback, sizes.
   Keep everything CP1 and CP2 built. Note where the old 6 rows can be replaced by easier ones.
3. Rules that do not move: offline app, final comp never re-encoded in the export, match codec/resolution, upscale
   only, 2D wipes, no text in the video except the optional label bar.

Decide nothing open: pop-ups. Changing the approved card is allowed by this card for the asks above; show each change
of meaning to Dickson first.

## Done when
Prototype approved; card updated and pushed on `spec-v0.4-rev4`; numbered "Readings for the Desk" at the end of the
card; message the Desk (session `session_01SRrqnUhwGjK2S1JuBifcpk`).

## Report (filled in by the Plan chat)
(empty)
