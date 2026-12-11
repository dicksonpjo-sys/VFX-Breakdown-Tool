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

## Report (filled in by the Plan chat), 11 Dec 2026 18:10 IST

**Prototype** (same artifact, https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89, now 3 boards; source copied to
`docs/design/v0.4-rev4-prototype/`): 1 Welcome / Projects (new, opens first), 2 Main window (ant replaced, pictures
letterboxed, "‹ Projects" button, dim rows gone from Fine-tune), 3 Sizes (resize and two-screen rules). Round 1 showed
three product stand-ins (Bottle, Perfume, Sneaker) with a switcher; Dickson picked Bottle and approved the whole
prototype (11 Dec 2026 17:53 IST); the switcher and the other two scenes were then removed. Checked how it looks in
the viewer: Projects, Main (Style tab) and Main (Wipe tab) render with no errors.

**Dickson's answers by pop-up, 11 Dec 2026 (17:44 to 18:08 IST):**
1. Ask 2 reading confirmed: "Yes, built-in only" (no sample shot, no sample project).
2. Stand-in: product shot; 2-3 versions drawn; picked **Bottle**.
3. Welcome + dashboard = one screen, every start. Lists projects folder + projects opened elsewhere.
4. Small preview grows with the window, keeps 16:9.
5. Desktop shortcut on first start: yes. Python without the PATH tick: yes.
6. Projects screen, resize rules, whole prototype: approved.
7. Small screens (e.g. 1366x768 at 125 %): a Fine-tune choice, default "scroll the Shot settings".
8. Missing remembered project: greyed card "Folder not found" + "Remove from list".
9. Checkpoints 3 and 4: first "one after the other", then "run in multi lane"; the card follows the later answer
   (Lanes C and D), reading 30 asks the Desk to confirm.

**Card `docs/tasks/build-v0.4.md` changes:** header (rev4, four checkpoints); rules (no colour change; dimming removed);
1 (items 6, 8, 9); 1.1 (pictures keep 16:9, preview grows, "‹ Projects"); 2.1 (two keys gone, `small_screen` added
in 4.4); 4.1 Fine-tune note; 4.2 (plays at once; Bottle names); 4.3 rewritten (Bottle); new 4.4 (no stretch, sizes,
per-monitor DPI, small screens) and 4.5 (Projects screen); new 5.12 (no colour change); checkpoint 3 rewritten with a
check-target table and three no-files rows; lanes C/D; new checkpoint 4 with targets and three no-files rows; note on
easier replacements for the six CP1/CP2 rows; rollback; section 7 (FFmpeg in ZIP, Python direct link, shortcut,
click count); readings 20-30. Checkpoints 1 and 2 untouched.

**Numbers:** clicks from "ZIP received" to "first breakdown": **14** (plus at most 2 Windows prompts), was about 30.
Small preview 304x171 at 1366, 398x224 at 1920, at most 454x255.

**Not decided here / for the Desk:** confirm reading 30 (two lanes); which set of CP1/CP2 rows to send Dickson; FFmpeg
build source (reading 24) is a stop-and-ask in the build if it cannot be fetched.

## Readings for the Desk
The numbered readings are in `docs/tasks/build-v0.4.md` section 9, items 20 to 30.
