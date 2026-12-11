# Task card: Build v0.4 (one window for every choice, presets, clear ending, quick preview)

Rewritten by Plan v0.4 rev3, 11 Dec 2026 15:34 IST, on Dickson's approvals by pop-up the same day (prototype
"Approved" and "One v0.4, 3 checkpoints", both between 15:28 and 15:31 IST). It replaces the v0.4 card of 10 Dec. What stays from that card is
marked "(kept)". History of the decisions: `docs/tasks/plan-v0.4-rev2.md`, Report.

Type: Build. Size: large, in **three checkpoints, each large**. One Build chat per checkpoint is fine.
Branch: the one this session is given; the Desk merges. Nothing merges to main before all three checkpoints pass.
Owner: Dickson, a film editor who does not code, on Windows. Plain words in every message and every label.

Read first: README.md, this card, then **the approved prototype** (it is the drawing; match it closely):
https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89, source in `docs/design/v0.4-rev2-prototype/Main.dc.html`
(layout in the markup; every label, sub-line, preset value, stage order and preview timing in the script at the end).
Then breakdown_tool/settings.py, templates.py, compositor.py, render.py, cli.py, app.py (MainWindow, DropCard,
FileRow, GenerateDialog, SettingsDialog, ColorButton, RenderWorker), tools/make_test_shot.py,
tools/build_handover_zip.py. Colours = v0.3 tokens (docs/tasks/build-v0.3.md 1.1), unchanged; font changes (1.2).

## 0. Rules that do not move

- The final comp in the export is joined with `ffmpeg -c copy`, never decoded or re-encoded, then hash-verified.
  Everything new happens in the breakdown part before it. **Only exception (Dickson, 11 Dec): the separate quick
  preview file (5.11) re-encodes everything, the comp included. It is never the export.**
- 24 fps, export codec and resolution from the comp, upscale only, 2D wipes, offline (no network call anywhere).
- No text in the video except the optional label bar (off by default, breakdown part only).
- Keep the 11 Dec fixes: `render.log`, the frame-count checks after the join, the dimmed and desaturated "before"
  side, the glow edge line, the step-by-step README install section.
- Choices are remembered for all shots in `settings.json`, as today (not per shot).
- New code goes in new small files (aim under about 250 lines each); do not grow `app.py` (1664 lines today).
  Suggested: `breakdown_tool/presets.py`, `preview_file.py`, and a `breakdown_tool/ui/` folder (`main_window.py`,
  `file_panels.py`, `settings_panel.py`, `tiles.py`, `standin.py`, `preview_player.py`, `fine_tune.py`, `style.py`).

## 1. What v0.4 is

1. **One main window holds every shot choice.** The options pop-up after GENERATE is gone. The Settings window
   becomes "Fine-tune numbers": rare numbers only, nothing that is also on the main window.
2. **Four one-click presets**: Clean · Clear change (the default) · Showcase · Quick. Any change by hand to pace or add-ons shows "Custom"; Style, Shape and Direction are kept by presets.
3. **Wipe = Shape + Direction, named by movement** (fixes the direction bug: "horizontal" + "forward" gave top to
   bottom). The words vertical / horizontal / forward / reverse disappear from the window.
4. **Clear ending**: before | after split that sweeps, then the full final comp. On by default.
5. **Two buttons**: QUICK PREVIEW (small H.264 file) and GENERATE (the real export).
6. **A picture on every choice** and a **small preview** that plays the whole video from the current choices, drawn
   with a stand-in shot (a drawn ant), not the real files.
7. From the 10 Dec card (kept): comp teaser, pacing presets, skip tiny assets, grading wipe, slide / scale movement,
   difference flash, label bar, the colour-button fix.

Not in v0.4 (do NOT build): dissolve, end hold and loop, asset order by size, motion-aware freeze,
picture-in-picture, card stack, timeline tab, a small preview made from the real shot's frames.

### 1.1 The approved window (prototype, 1366 x 696)

Minimum client size **1366 x 696** (fits a 1366x768 laptop with the taskbar). At that size **no scroll bar appears
anywhere**, on any tab, in any state. Bigger windows: the settings column takes the extra width, the tiles stretch.
Top to bottom: menu (24), top bar (36), main area, action bar (54), footer (20). Main area, left to right:

| Column | Width | Holds |
|---|---|---|
| Sidebar | 176 | Project, New / Open / Save, shot list, + Add shot, Open shot folder (as v0.3) |
| Files | 290 | Three matching panels in the order **1 Plate · 2 Assets · 3 Final comp**. Each: header (number chip, name, grey hint, right-side control) and file rows of one style (56x32 thumbnail, name, info line, optional amber note). Plate and Final comp hold one file ("1 file · v001 ▾", Change…). Assets takes the spare height (Add files…, Open folder). All three still accept drops. |
| Shot settings | rest (about 524) | "SHOT SETTINGS", Fine-tune numbers… · **Step 1 · Pick a preset** (4 tiles, a pill at the right: "Preset: Clear change (default)" green, or "Custom (changed by hand)" amber) · **Step 2 · Or change any choice** with three tabs (below) |
| Small preview | 330 | "SMALL PREVIEW", "Real video ≈ N s" · the 304x171 player · the 4-part strip · the "Now:" line (3 lines high) · "Your video will do this" (7 rows) · one grey foot line |

Tabs (the Add-ons tab label counts: "Add-ons · 2 on" / "Add-ons · all off"):

| Tab | Groups (bold name + grey hint) | Tiles |
|---|---|---|
| Style & speed | STYLE "how the shot is laid out · pick one" (4 x 2) · SPEED "how long each wipe takes · pick one" (4) | Random, A · Direct jump, B · Replay, C · Reverse, D · Play-stop-wipe, E · Split screen, F · Matte flash, G · Flicker · Custom, Fast, Normal, Slow |
| Wipe | SHAPE (5) · DIRECTION (5) · MOVEMENT (3, same tile size, left-aligned) | Random, Hard edge, Soft edge, Angled, Grading · Random, Left → Right, Right → Left, Top → Bottom, Bottom → Top · No movement, Slide in, Scale up |
| Add-ons | ADD-ONS "click a tile to switch it on or off" (5 switches with an ON / OFF pill, in video order) + the note "…the full final comp always plays last, untouched." | Comp teaser first · Difference flash · Skip tiny assets · Before \| after ending · Label bar |

A "pick one" tile: picture (32 high), name (12 px, semi-bold), one grey line (11 px, cut with "…" if too long), amber
border and an amber dot when picked. Tile names and grey lines: copy them from the prototype script (`groups()`).

Action bar: status dot, title and one grey line (exact texts for the five states ready / making preview / preview
ready / rendering / done are in the prototype script, object `T`), a progress bar and percent with Cancel while
busy, "Play preview file" once a preview exists, "Open video" and "Show in folder" when done, then QUICK PREVIEW
(outlined amber) and GENERATE (solid amber; "GENERATE AGAIN" when done).

### 1.2 Font (Dickson, 11 Dec 2026, by pop-up: "Inter, shipped inside")

Bundle Inter (SIL Open Font License): the static TTFs Regular, Medium, SemiBold, Bold plus `OFL.txt` in
`breakdown_tool/fonts/`, loaded at start with `QFontDatabase.addApplicationFont`; fall back to Segoe UI if loading
fails. Three sizes only: 11 px labels and captions, 12 px body, 13 px titles; tabular numbers. Add the folder to the
PyInstaller data and to the handover ZIP. **Stop and ask if** the font files cannot be fetched in the build session.

## 2. Settings and presets

### 2.1 Keys (breakdown_tool/settings.py). `load()` already ignores unknown keys and fills missing ones.

| Key | Type | Default | Meaning |
|-----|------|---------|---------|
| `wipe_shape_choice` | str | `"random"` | `random` / `hard` / `soft` / `angled` / `grading` |
| `wipe_move_choice` | str | `"random"` | `random` / `ltr` / `rtl` / `ttb` / `btt` (the way the wipe travels) |
| `movement_choice` | str | `"none"` | `none` / `slide` / `scale` (kept) |
| `pacing_preset` | str | `"normal"` | `custom` / `fast` / `normal` / `slow` (kept; default changed) |
| `teaser_on` / `teaser_seconds` | bool / float | `False` / `1.5` | Comp teaser first, 0.5 to 5 s (kept) |
| `ending_on` | bool | `True` | Before \| after ending (replaces `finale_on`) |
| `ending_seconds` | float | `4.2` | 1.5 to 10, the whole before \| after move (replaces `finale_seconds`, `finale_slide_seconds`) |
| `diff_flash_on` / `diff_flash_seconds` | bool / float | `True` / `0.3` | Difference flash, 0.1 to 2 s (kept; default now on) |
| `skip_tiny_on` / `skip_tiny_percent` | bool / float | `False` / `1.0` | Skip tiny assets, 0.1 to 10 % (kept) |
| `label_bar_on` | bool | `False` | Label bar (kept) |
| `grading_softness` / `grading_slowdown` | float | `0.6` / `1.3` | Grading wipe feather and slowdown (kept) |
| `settings_tab` | str | `"look"` | Last open tab: `look` / `wipe` / `addons` |

Gone from the old card: `finale_*`, `more_options_open`. `template_choice` stays as it is.
`wipe_style_choice` and `direction` stay in the dataclass so old files load, but nothing reads them after load:
**migration, once, when a loaded file has no `wipe_shape_choice`**: the two old keys are mapped
(`vertical`, `horizontal` → `hard`; `angled` → `angled`; `soft_*` → `soft`; a fixed old direction on a vertical-line
style → `ltr` / `rtl`, on `horizontal` → `ttb` / `btt`; anything else → `random`), every other new key takes its
default. So a v0.3 user starts v0.4 on "Clear change", keeping any wipe style they had fixed.
Going back to v0.3 with a v0.4 file works: v0.3 ignores the keys it does not know.

Pacing table (`PACING_PRESETS`), `Settings.wipe_seconds(i)`, `Settings.hold_after_seconds()`: as the 10 Dec card
(kept): fast 0.9 s / 15 % shorter / min 0.5 s / hold 0.30 s; normal 1.4 / 15 % / 0.7 / 0.50; slow 2.0 / 10 % / 1.0 /
0.70; custom = `wipe_duration` and `hold_after_wipe` for every asset. A preset never overwrites the custom values.

### 2.2 Presets (`breakdown_tool/presets.py`)

A preset is a fixed set of the **seven keys** below; picking one writes those seven only. **It never changes
`template_choice`, `wipe_shape_choice` or `wipe_move_choice`**: the Style, Shape and Direction picked by hand are kept
(Dickson, 11 Dec 2026 15:37 IST, by pop-up: "Keep my wipe picks"). The current preset is **not stored**: it is whichever preset
equals the seven current values, else "Custom". Changing Style, Shape or Direction never turns the pill to "Custom".

| Key | Clean | Clear change (default) | Showcase | Quick |
|---|---|---|---|---|
| `movement_choice` | none | none | slide | none |
| `pacing_preset` | custom | normal | normal | fast |
| `teaser_on` | off | off | on | off |
| `ending_on` | off | on | on | off |
| `diff_flash_on` | off | on | off | off |
| `skip_tiny_on` | off | off | off | off |
| `label_bar_on` | off | off | off | off |

Tile sub-lines: "Plain wipes, as v0.3" · "Flash + before/after" · "Teaser, slide, ending" · "Fast, no add-ons".
The dataclass defaults equal Clear change (with Style, Shape and Direction on Random). **Clean, with Style, Shape and
Direction on Random, gives v0.3's plan** (test 6.1); it replaces the old promise
"defaults equal v0.3".

## 3. Wipe shape and direction (templates.py `pick_wipe_specs`, compositor.py)

The engine keeps its styles (`vertical` = an upright line that travels sideways, `horizontal` = a level line that
travels up or down, `angled`, `soft_vertical`, `soft_angled`) and `direction` +1 / -1. Add `soft_horizontal` and
`grading`. Only the choosing changes:

| Shape | ltr | rtl | ttb | btt |
|---|---|---|---|---|
| hard | `vertical`, +1 | `vertical`, -1 | `horizontal`, +1 | `horizontal`, -1 |
| soft | `soft_vertical`, +1 | `soft_vertical`, -1 | `soft_horizontal`, +1 | `soft_horizontal`, -1 |
| angled | `angled`, +1 | `angled`, -1 | as hard (straight line) | as hard (straight line) |
| grading | grading field sideways, +1 | sideways, -1 | up-down, +1 | up-down, -1 |

- **Shape Random and Direction Random: run today's v0.3 code path unchanged** (same random calls in the same order,
  `wipe_styles()` pool, never grading). This is what makes Clean equal v0.3.
- Shape fixed, Direction Random: per asset a direction from a shuffled `[ltr, rtl, ttb, btt]` (angled: `[ltr, rtl]`),
  cycling, so no direction repeats until all were used.
- Shape Random, Direction fixed: per asset a shape from a shuffled `[hard, soft, angled]` (`[hard, soft]` for ttb / btt),
  cycling. Grading is never picked at random.
- `WipeSpec.label()` and render.log name the movement in words: "hard edge, Left → Right" (never forward / reverse).
- Check the real travel once per direction on a rendered frame (test 6.4); do not trust the names.

## 4. The window

### 4.1 Checkpoint 2: the window, with still pictures
Build 1.1 exactly, wired to the settings of section 2: every tile click saves `settings.json` at once; the preset
pill follows; `settings_tab` is remembered. Tile pictures and the small preview are drawn with the stand-in (4.3) but
**do not move yet**: each tile shows its picture's middle frame, the small preview shows the plate still with a
"Preview plays here in the next step" line; the strip, "Now:" and "Your video will do this" rows are live text.
- GENERATE renders at once from the main-window choices. `GenerateDialog` is deleted.
- QUICK PREVIEW runs 5.11 in the worker thread; "Play preview file" opens the file with the system player.
- With Grading picked, the Movement tiles are greyed with the hint "Grading wipes do not move" and the stored
  `movement_choice` is kept. With Angled + Top / Bottom, the Angled tile's grey line reads "Straight for up / down".
- Skip tiny on: an asset the last render or preview skipped shows greyed in the Assets panel with the amber note
  "Skipped: only 0.3 % change" (the measured number).
- **Fine-tune numbers** (`SettingsDialog`, renamed): remove Wipe type, Direction, Template, pacing preset and every
  on / off that is now a tile. Keep the numbers; add Comp teaser length, Before | after length, Difference flash
  length, Skip limit, Grading wipe feather, Grading wipe slowdown; "Custom wipe length" and "Custom hold after wipe"
  are the old wipe duration and hold. Its head line: "Rarely needed. Style, wipe shape, direction, movement, speed
  and every on / off choice live on the main window only; nothing here repeats them." Restore defaults covers all
  numbers and leaves the main-window choices alone.
- **Colour button fix (kept):** `ColorButton` never clips its text; minimum width from the font
  (`18 + 8 + horizontalAdvance("#WWWWWW") + 28`); "#FF8800" and "#FFFFFF" show all six digits.

### 4.2 Checkpoint 3: moving pictures and the small preview
- **Tiles:** each picture is a short loop (about 2.6 s; Grading 1.3 times longer) of what that choice does. It plays
  while the pointer is over the tile and while the tile is picked; otherwise it rests on its middle frame.
  Direction tiles show the picked shape; Shape and Movement tiles show the picked direction (Random shows Left → Right).
- **Small preview:** plays the whole breakdown once from the current choices, then stops with a "▶ Play again"
  button; starts again from the top after any change. Stage order, labels, corner tags and times: port the prototype's
  `stages()` one to one. Preview-only shortening: plate 1.0 s, replay / reverse 0.9 s, final comp 1.5 s (the "Now:"
  line then ends "· cut short here, 4.0 s in the real video"); every other stage plays its real length, at least 0.9 s.
  "Real video ≈ N s" is the real plan length for the stand-in (4 assets, 4.0 s plate and comp).
- The four stand-in assets each add their own visible thing (4.3), so "one by one" reads; the asset being wiped in is
  outlined amber in the Assets panel with the note "In the preview now" (stand-in names match by position).
- Every choice must visibly show: each style A to G (B replays, C runs back, D stops, E shows plate left of a fixed
  divider, F a white matte, G quick cuts), each shape, direction and movement, the pace (real wipe lengths), teaser,
  difference flash (asset on black), skip tiny (three wipes, dust_fix greyed), before | after, label bar
  ("SH010 | cut_bigger", bottom left, never on the final comp part).
- Strip: up to four parts (PLATE · YOUR WORK, 1 BY 1 · BEFORE | AFTER · FINAL COMP), widths by play time with a
  minimum so every label is readable, a marker that moves, click a part to jump there. Corner tags (PLATE, WIPE 2/4,
  CHANGED PIXELS, GRADE, COMP…) show in the preview only.
- One 30 fps timer for the window; pictures not on screen (other tabs) do not animate. Opening the window and
  switching tabs must stay instant.

### 4.3 The stand-in shot (`ui/standin.py`)
Drawn with QPainter at start, no image files: plate = dark ant on a green-grey ground with a small red cut; four
asset layers: `cut_bigger` (bigger bright cut), `blood_drip` (drip under the cut), `leg_cleanup` (one more leg),
`dust_fix` (a small speck, the "tiny" one, 0.3 %); comp = all four on a warmer grade. Shapes and colours: constants
at the top of the prototype script (`ANT`, `cutG`, `dripG`, `legG`, `dustG`, `SKY_P`, `SKY_C`).

## 5. What each option does in the video (templates.py, compositor.py, render.py)

All new pictures are in the breakdown part, written by the same `FrameWriter` (codec, size, fps of the comp).
`Shot.name`, `Segment.label` and the stage names: as the 10 Dec card (kept): `Plate`, the asset file name without
extension and `_v###`, `<asset> matte`, `<asset> difference`, `Final comp` (teaser, morph, comp hold),
`Plate | Final comp` (before | after).

- **5.1 Comp teaser (kept):** `CompPlay(frames=_f(teaser_seconds), start=0)` first, hard cut to the plate, clamped
  to the comp's length, all templates.
- **5.2 Before | after ending (new, replaces the side-by-side finale):** segment `BeforeAfter(frames)`,
  `frames = _f(ending_seconds)`. Plate and comp play in lockstep from frame 0 (hold the last frame if one runs out).
  Left of the divider = plate, right = comp, each its own part of the frame, **neither side dimmed**. Divider = the
  edge line from the settings (none if width 0). Divider position (share of the width from the left), eased
  (smoothstep) between these points of the segment's length: 0 to 8 % rests at 0.50 · 30 % at 0.88 · 60 % at 0.12 ·
  78 % at 0.50 · 92 % at 0.00 · to 100 % stays 0.00 (the comp fills the frame, no line). When `ending_on`: the last
  segment of the plan, after the morph and the comp hold; the copied comp then starts at its frame 0 as today.
- **5.3 Pacing (kept):** wipe i lasts `_f(st.wipe_seconds(i))`, every hold after `_f(st.hold_after_seconds())`,
  template E's split schedule too.
- **5.4 Skip tiny assets (kept):** share of pixels whose largest channel difference to the plate is above 6/255
  after a 3x3 blur, on the asset's own frame; below `skip_tiny_percent` the asset is left out with a note (also in
  render.log); never skip all (keep the largest). The result (name, percent) is returned to the window for 4.1.
- **5.5 Grading wipe (kept):** very soft field (`grading_softness`), no line, no glow, "before" side not dimmed,
  length × `grading_slowdown`, follows Direction, never random, no movement.
- **5.6 Movement (kept):** `WipeSpec.movement`; slide = the new layer shifted by `(1 − e) × 0.15 ×` frame width
  (height for up / down), coming from the side the wipe starts on; scale = about the centre from 0.6 to 1.0;
  `cv2.warpAffine` with transparent border; identity at e = 1 so the last wipe frame equals the hold frame.
- **5.7 Difference flash (kept):** `DiffFlash` before every asset wipe (after the matte flash in F, before the
  split wipe in E): the after picture where it differs from the before picture, black elsewhere.
- **5.8 Label bar (kept):** `compositor.draw_label`, `<shot name>  |  <stage>`, bottom left, 3.5 % of the height,
  breakdown part only, look as the 10 Dec card. README wording: "No text is drawn, unless you switch on the label
  bar; even then the final comp section has none."
- **5.9 Full order, everything on (template A, 2 assets):** CompPlay → Play plate → Hold → [MatteFlash only in F]
  → DiffFlash → Wipe (with movement) → Hold → DiffFlash → Wipe → Hold → MorphToComp → Hold (comp frame) →
  BeforeAfter → [copied comp, untouched].
- **5.10 Also (kept):** `history.json` logs the preset name (or "Custom"), the ten choices, the seed and skipped
  assets; `cli.py` gets `--set key=value` (repeatable) and `--preset clean|clear|show|quick`;
  `tools/make_test_shot.py --tiny` adds an asset changing about 0.3 %.
- **5.11 Quick preview file (new, `preview_file.py`):** one small file of the **whole** video, breakdown part plus
  the comp, next to the export: `<comp name>_breakdown_v###_preview.mp4`, where v### is the number the next GENERATE
  will use (the preview does not use a number up; a same-named preview is overwritten). Size = half the comp's width
  and height, each rounded down to an even number. H.264 (libx264, `-preset veryfast -crf 26`, yuv420p), 24 fps, no
  sound. Render the breakdown part straight at the small size with the same plan code (do not render full size and
  shrink), then encode it together with the comp scaled down by ffmpeg into the one mp4. No hash check (it is
  re-encoded by design); do check the frame count = plan frames + comp frames. The window keeps the preview's seed:
  **GENERATE right after a preview, with no choice changed, uses the same seed**, so the export looks like the
  preview; any change of choice clears it. CLI: `--preview`. **Stop and ask if** the bundled `ffmpeg.exe` has no
  libx264 (check `ffmpeg -encoders`).

## 6. Checkpoints, tests and Dickson's rows

### 6.0 Two lanes (Dickson, 11 Dec 2026 15:38 IST, by pop-up: "Two lanes")
- **Lane A** = `VFX Breakdown Tool · Build v0.4 A`, branch `build-v0.4-a`: **checkpoint 1**. Owns `settings.py`,
  `presets.py`, `templates.py`, `compositor.py`, `render.py`, `preview_file.py`, `cli.py`, the test .bat files, and in
  `app.py` only the two `GenerateDialog` rows checkpoint 1 removes. **First commit, pushed at once:** `settings.py`
  keys + migration (2.1) and `presets.py` (2.2) with their tests, so Lane B can merge them.
- **Lane B** = `VFX Breakdown Tool · Build v0.4 B`, branch `build-v0.4-b`: **checkpoint 2**. Owns `breakdown_tool/ui/`,
  the fonts, the window wiring in `app.py`/`VFXBreakdownTool.py`, the screenshots. Never edits Lane A's files: treats
  2.1 and 2.2 as the fixed contract; merges `origin/build-v0.4-a` (A's first commit) as soon as it is pushed. Until
  A's preview and render exist, the QUICK PREVIEW / GENERATE test may use a stub, marked as such in the report.
- **Order of joining:** A joins first. B then merges `origin/build-v0.4-a` (final), runs its full check (including the
  real QUICK PREVIEW then GENERATE test and the Clean-equals-v0.3 test) and reports. A contract question = stop and
  message the Desk (session `session_01SRrqnUhwGjK2S1JuBifcpk`); never change the other lane's files.
- **Checkpoint 3** starts after both have joined, in a fresh Build chat.

Run with `QT_QPA_PLATFORM=offscreen`. Test shots: `python tools/make_test_shot.py`. At each checkpoint: run its
tests, save the screenshots, commit, tick it here, push, stop, and tell Dickson his rows in plain words.

Check targets, worked out before any code:

| Target | Value |
|---|---|
| Normal pace, 4 assets, wipe lengths | 1.40 / 1.19 / 1.01 / 0.86 s (± 1 frame) |
| Fast pace, 4 assets | 0.90 / 0.77 / 0.65 / 0.55 s; a 5th and later 0.50 s |
| Slow pace, 4 assets | 2.00 / 1.80 / 1.62 / 1.46 s |
| Before \| after, default | 101 frames (4.2 s at 24 fps); divider at 0.50 on frame 0, 0.88 on frame 30, 0.12 on frame 61, 0.50 on frame 79, 0.00 from frame 93 (each ± 1 frame, ± 0.01) |
| Preview size | 1920x1080 → 960x540 · 3840x2160 → 1920x1080 · 2048x858 → 1024x428 |
| Preview frames | plan frames + comp frames, exactly |
| Export frames | plan frames + comp frames, exactly, and "Final comp section verified: identical" |
| Window | 1366 x 696: no scroll bar on any of the 3 tabs; no text cut off except file names and info lines ("…") |

### Checkpoint 1: the video (large) [x]
Sections 2, 3, 5 and the CLI. The v0.3 window stays, with one change: in `GenerateDialog` the Wipe type and
Direction rows are removed and a grey line says "Wipe shape, direction and presets come with the new window. This
build uses the preset: Clear change." Add `test_presets.bat` (drop a shot folder on it: four quick previews named
`…_preview_clean.mp4`, `_clear`, `_showcase`, `_quick`, then one full export with Clear change) and
`test_direction.bat` (four quick previews, hard edge, one per direction, named `_ltr`, `_rtl`, `_ttb`, `_btt`).
Tests:
1. **Clean equals v0.3.** For seeds 1, 2, 42 and templates A to G plus Random, `plan.summary()` with the Clean preset
   (Style, Shape and Direction on Random) equals v0.3's with default settings (check out v0.3's templates.py and settings.py into a temp folder). Identical.
2. Each choice alone on template A, seed 42, through `--set`: every shape × every direction, slide, scale, each
   pace, teaser, ending, difference flash, skip tiny (`--tiny` shot), label bar. Each export ends "Final comp section
   verified: identical"; total frames = plan + comp.
3. Each preset on templates A, D, E, F; everything on, once with slide and once with scale: all verify.
4. **Direction truth.** For hard edge and each of ltr / rtl / ttb / btt, take the frame at 25 % of the first wipe: the
   revealed area is at the left / right / top / bottom. Same for soft and grading. Angled ltr / rtl: left / right.
5. Pacing, before | after and preview targets from the table. No-jump check for slide and scale (max pixel
   difference ≤ 1 between the last wipe frame and the hold). Label bar never in the comp section.
6. A v0.3 `settings.json` loads and migrates as 2.1 says; a v0.4 file loads in v0.3's `load()` without error.
7. `--preview` writes the mp4 next to the export, plays in ffprobe as h264 yuv420p 24 fps, and leaves the export alone.
Video frames to save (960 px wide, look at each): `v04_before_after_rest`, `_sweep_right`, `_sweep_left`,
`_slide_away`, `v04_dir_ltr`, `_rtl`, `_ttb`, `_btt`, `v04_teaser`, `v04_slide_mid`, `v04_scale_mid`,
`v04_grading_mid`, `v04_diff_flash`, `v04_label_plate`, `v04_label_asset`.
**Dickson's rows:**
1. Drop your ant shot folder on `test_presets.bat`. Five videos appear in the shot's BREAKDOWN folder and the black
   window ends with "Final comp untouched, verified".
2. Play the `_clear` one: each asset flashes its changed pixels, then wipes in; at the end the plate | comp split
   sweeps across and back, then the whole final comp plays. Is what changed in the shot clear now?
3. Drop the folder on `test_direction.bat` and play `_ltr`: every wipe travels left to right. `_ttb`: top to bottom.

### Checkpoint 2: the new window (large) [x] built 11 Dec 2026 (Lane B), joined with Lane A and tested
Sections 1.1, 1.2, 4.1, 4.3 (stills). Remove both test .bat files' mention from the README (keep the files).
Tests: drive the window offscreen at 1366x696 and at 1920x1040: click every tile on every tab, every preset
(the seven keys equal 2.2, the pill reads right, Style/Shape/Direction picked before are unchanged), change one Speed or
Add-ons tile (pill "Custom"), change Shape (pill unchanged), restart (choices and tab are back),
QUICK PREVIEW then GENERATE through the worker (same seed, export verified), Fine-tune opens with no duplicate row,
Restore defaults. Assert no scroll bar is visible and no widget is wider or taller than its parent. None may
raise; no "Could not parse stylesheet". Old-settings and Clean-equals-v0.3 tests still pass.
Screenshots (`docs/screenshots/`, look at each, compare with the prototype): `v04_main_look`, `v04_main_wipe`,
`v04_main_addons_all_on`, `v04_main_custom`, `v04_main_preview_ready`, `v04_main_rendering`, `v04_main_done`,
`v04_main_1920`, `v04_finetune` (colour button shows "#FF8800" in full).
**Dickson's rows:**
1. Open the tool. One window, no scroll bar, three tabs; Plate, Assets and Final comp are three matching panels.
2. Pick Wipe → Left → Right, then click each preset: Left → Right stays picked. Change one Add-on: the pill says "Custom". Close and reopen: your choices are still there.
3. Pick Wipe → Left → Right, press QUICK PREVIEW, play it, then GENERATE: no options pop-up, the wipes travel
   left to right in both, and it ends "Final comp untouched, verified".

### Checkpoint 3: moving pictures, small preview, handover (large) [ ]
Section 4.2, then section 7. Tests: with a fake clock, step the small preview through every style × two shapes ×
all add-ons on and off: the stage list equals the prototype's for the same choices (port 6 fixed cases from the
prototype script as expected lists), it stops at the end, restarts on a change, the strip parts and marker are right;
tiles animate only when hovered or picked; CPU of the idle window stays low (no timer work with nothing animating).
Full check kit, all tests of checkpoints 1 and 2 again, once.
Screenshots: `v04_preview_wipe`, `v04_preview_split_E`, `v04_preview_before_after`, `v04_preview_label_bar`,
`v04_preview_ended`, `v04_tiles_hover`.
**Dickson's rows:**
1. Move the mouse over the tiles: each picture plays what that choice does.
2. The small preview plays your whole video once, then "Play again". Switch on Label bar and Skip tiny, pick Scale
   up: each one shows in the preview straight away.
3. The artist installs from `VFX_Breakdown_Tool_v0.4.zip` on a fresh PC, sees the same window and font, and renders a shot.

**Rollback:** every checkpoint is its own commits on the build branch; nothing is on main until the Desk merges after
checkpoint 3. To go back: keep using the v0.3 ZIP (a v0.4 `settings.json` is safe for it), or revert that
checkpoint's commits. No live service, no data change.

## 7. Version, docs and ZIP (checkpoint 3)

- `breakdown_tool/__init__.py` `__version__ = "0.4"` (badge and footer read it).
- README.md: v0.4 status; "How to use" rewritten for the one window (preset first, tabs, QUICK PREVIEW, GENERATE);
  the label-bar wording (5.8); the quick preview file and that it is never the export; Files list.
- README.txt (CRLF): version 0.4, "New in 0.4", the same How-to.
- CLAUDE.md "Commands": add `--preset`, `--set`, `--preview`.
- `tools/build_handover_zip.py` writes `dist/VFX_Breakdown_Tool_v0.4.zip` (version from `__version__`), same tree
  and CRLF rules as v0.3, plus `breakdown_tool/fonts/` and the new modules. Do not commit the ZIP. Unzip into a temp
  folder, check the tree and that it imports.

## 8. Report

Fill a "Report" section at the end of this card after each checkpoint, as in build-v0.3.md section 5: commits,
screenshots and what you saw in them, test results with numbers, ZIP size, choices made where this card was open,
what could not be tested here.

### Report: checkpoint 2 (Lane B), 11 Dec 2026 16:00 IST

**Commits** on `build-v0.4-b`: window work (first commit), then the merge of `origin/build-v0.4-a` (A's first commit `ca1dab3`:
real `settings.py` keys, migration, `presets.py`), then the swap of my temporary stand-in for A's real files. No file of
Lane A was edited.

**What was built.** New window in small files under `breakdown_tool/ui/`: `window.py` (wiring), `sidebar.py`, `filepanel.py`
(three matching panels), `shotsettings.py` (presets + three tabs), `tiles.py`, `pics.py` + `reveal.py` + `standin.py`
(still pictures drawn from the stand-in ant), `previewpanel.py` (resting small preview, strip, "Now:", 7 summary rows),
`stages.py` (port of the prototype's `stages()`, text only for now), `actionbar.py`, `finetune.py`, `contract.py` (only
forwards to A's settings/presets), `workers.py` (quick preview worker). Inter (4 static TTFs + OFL) in `breakdown_tool/fonts/`, loaded at
start, Segoe UI fallback; added to the PyInstaller spec. `app.py` shrank from 1664 to ~640 lines: `GenerateDialog`,
`DropCard`, old `MainWindow` and `SettingsDialog` are deleted; `ColorButton` and `GroupPanel` fixed so "#FF8800" shows in full.

**Tests** (`tools/check_window.py`, offscreen, 81 checks, 0 failed; `tests/` from A, 25 passed): no scroll bar and no widget
bigger than its parent on all 3 tabs at 1366x696 and at 1920x1040; every tile on every tab clicked and stored; every preset
writes exactly the seven keys, pill follows, Style / Shape / Direction untouched; one add-on change gives "Custom"; Shape
change leaves the pill alone; Grading greys Movement and keeps the stored choice; Angled + Top / Bottom hint; restart keeps
choices and tab; v0.3 settings file opens as Clear change (vertical + forward -> hard edge, Left -> Right, old numbers kept);
Fine-tune has no duplicate and none of the banned rows; Restore defaults resets numbers, keeps choices; QUICK PREVIEW (stub)
then GENERATE through the workers finished with "Final comp untouched, verified (identical)"; skipped-asset note.
Check kit: templates A to G through the CLI each print "Final comp section verified: identical". The window starts offscreen.

**Screenshots** (`docs/screenshots/v04_*.png`, looked at each against the prototype): main_look, main_wipe,
main_addons_all_on, main_custom, main_preview_ready, main_rendering, main_done, main_1920, finetune (shows "#FF8800" in
full). They match the prototype in layout, columns, tiles, pill, strip and bars. Differences: tile pictures are drawn
by my stand-in code, so they are close to, not pixel-equal with, the prototype's CSS pictures; at 1920 the pictures
stretch with the tile.

**Join with Lane A's final (11 Dec 2026, later):** merged `origin/build-v0.4-a` twice (final, then the skip-tiny fix `17d27b7`).
Merge conflicts only in the two docs and in `app.py` (A's two `GenerateDialog` rows; I took my deletion). QUICK PREVIEW now runs
A's `make_preview` (`ui/workers.py`, `quickstub.py` deleted); GENERATE runs A's renderer through `RenderWorker`; `history.json`
gets the preset name (or "Custom"), the ten choices, the seed and the skipped assets (5.10). Numbers, final run:
`tools/check_window.py` 89 checks, 0 failed; pytest (A's tests, incl. Clean equals v0.3) 111 passed, 2 skipped. The window
test drove, through the real workers: Left -> Right + hard edge + skip tiny on, QUICK PREVIEW (half size, frames = plan +
comp, no warnings, every wipe Left -> Right, one asset skipped and greyed with "Skipped: only N % change"), then GENERATE:
same seed as the preview, export frames = preview frames, "Final comp untouched, verified (identical)", history entry written.
Two things found on the way: (1) skip tiny + preview crashed in A's `templates.py` (fixed by A); (2) "Never the same style twice"
reads a saved "last style used" that the preview moves, so a GENERATE with the preview's seed drew another style. Fixed on my
side without touching A's files: the window restores that saved state before GENERATE (`remember_template`). Worth A knowing:
a locked style and a Random style draw the random stream differently, so passing the previewed style explicitly would not give
the same plan.
**Still not covered here:** a real Windows run, and playing the preview in a system player (only that the file exists and
probes right).

**Choices where the card was open** (asked in the pop-up, 11 Dec): build against a temporary stand-in until A pushed (done, then
removed); stub preview + old render; new window in `ui/`, old dialogs deleted; Inter downloaded from the official release.
Others, decided by reading: the "Change…" button adds a file to the panel's folder (like Add files), the "v001 ▾" hint
opens a version menu; the Assets list gets a scroll bar only when more assets than fit (4 never scroll); tabs and Add-ons
tiles let the name wrap to two lines so no name is cut; version badge still shows v0.3 (version bump is checkpoint 3).
Not done here, belongs later: README text for the new window and removing the two test .bat mentions (no mention exists
yet, A adds the files), ZIP, small-preview movement. Three of my files are over the ~250 line aim (`window.py` 426,
`filepanel.py` 312, `shotsettings.py` 285); worth a split in checkpoint 3.
### Report: Checkpoint 1 (Build v0.4 A, 11 Dec 2026, IST 16:30)

Branch `build-v0.4-a`. Commits: `ca1dab3` (first commit, pushed at once for Lane B: settings keys + migration,
`presets.py`, tests) and the checkpoint-1 commit that follows it (hash in the message to the Desk).

**Built.** `settings.py` (keys 2.1, `PACING_PRESETS`, `wipe_seconds`, `hold_after_seconds`, v0.3 migration),
`presets.py` (`PRESETS`, `apply_preset`, `current_preset`, `PRESET_LABELS`, `PRESET_HINTS`, ids = CLI names
`clean|clear|show|quick`), `wipe_choice.py` (shape x direction, section 3), `templates.py` (teaser, difference
flash, before | after, skip tiny, pacing, labels), `compositor.py` (`soft_horizontal`, `grading`, movement words),
`effects.py` (label bar, difference, divider, slide / scale), `segments.py` (the drawing loop shared by export and
preview), `render.py` (now thin), `preview_file.py`, `cli.py` (`--preset`, `--set`, `--preview`, `--preview-tag`),
`project.py` (`Shot.name`), `tools/make_test_shot.py` (`--tiny`, `--small`), `tools/save_v04_frames.py`,
`test_presets.bat`, `test_direction.bat`, and in `app.py` only the two `GenerateDialog` rows (replaced by the grey line).

**Tests** (`pytest tests`, ffmpeg + OpenCV needed; `requirements-dev.txt`): full run 110 passed, 2 skipped (angled up / down is a straight line, checked as hard) in 312 s.
1. Clean equals v0.3: 24 plans (seeds 1, 2, 42 x templates A-G + Random) compared segment by segment against v0.3's
   code from commit `5c7bbca`: identical. (Compared as plan data, not `summary()` text, because the wipe labels now
   name the movement in words, as 3 requires.)
2. Each choice alone (16 shape x direction, slide, scale, 3 paces, teaser, no ending, no flash, label bar, skip tiny)
   on template A, seed 42: every export "Final comp section verified: identical", frames = plan + comp.
3. 4 presets x templates A D E F, and everything on with slide / scale x A D E F, plus B C G: all verify.
4. Direction truth: for hard, soft, angled (left / right only) and grading, each direction: the first frame where
   8 % or more has changed has its centre on the named side. **Deviation:** the card says "25 % of the first wipe";
   at 25 % of the time a grading wipe has revealed nothing yet (its feather is 0.6 of the frame), so the check
   uses "first frame with 8 % revealed" for every shape.
5. Pacing 1.40 / 1.19 / 1.01 / 0.86, fast and slow (planned wipe frames, 4 assets, within one frame); before | after =
   101 frames with the divider at 0.50 / 0.88 / 0.12 / 0.50 / 0.00 on frames 0 / 30 / 61 / 79 / 93; preview sizes
   960x540, 1920x1080, 1024x428; slide / scale no-jump (max difference <= 1); label bar position and size at 1080p.
6. A v0.3 `settings.json` migrates (11 cases); a v0.4 file loads in the real v0.3 `settings.py` (checked from git).
7. `--preview` writes h264 yuv420p 24 fps, half size, plan + comp frames exactly, and the export's frame hashes
   are unchanged. Preview names follow `<comp>_breakdown_v###_preview[_tag].mp4`.

**Video frames** (`docs/screenshots/v04_*.png`, all 15 looked at): each direction reveals from the named side
(`v04_dir_ltr/rtl/ttb/btt`); the before | after frames show plate left, comp right, divider at the expected places,
neither side dimmed; teaser = comp; slide and scale show the new layer moving in; grading is a wide soft band with
no line; the difference flash shows only changed pixels on black; the label bar is bottom left ("shot1 | ai_fire_small").
Frames come from the synthetic test shot; Dickson's ant shot is not available here.

**Choices where the card was open** (Dickson answered by pop-up 11 Dec, before work): tests in `tests/` with pytest;
a fixed old direction migrates for every old style except `horizontal` (which gives `ttb` / `btt`); `presets.py` is
plain functions.
Also decided here, without asking, because small and reversible:
- The edge line is no longer drawn on the very last frame of a wipe (progress 1): it used to sit on the last pixel
  column and made the last wipe frame differ from the hold. The plans are unchanged; only that one frame.
- The ending's divider uses the edge line and glow from the settings (width, colour, brightness, glow).
- Skip tiny measures each asset on its anchor frame, or the shot's default asset frame when none was matched.
- The quick preview scales the fitted full-size asset picture down (the export never downscales an asset; the
  preview is half size by design). `Layer` got an optional `out_size`.
- `Plan` carries `skipped`, `label_bar`, `out_size`, `ending_line` so `render()` keeps its old signature for Lane B.
- `test_presets.bat` and `test_direction.bat` are added to the handover ZIP list in `tools/build_handover_zip.py`
  (the checkpoint-3 ZIP work will rebuild it; nothing else there changed).

**Not done here / for Lane B or the Desk.**
- `history.json` (card 5.10): logging the preset name, the ten choices, the seed and skipped assets is app work
  (`app.py on_done`, Lane B). It can use `plan.skipped`, `plan.seed` and `presets.current_preset(settings)`.
- The old v0.3 options window still shows "Wipe duration" and "Hold after each wipe"; with the default pace
  (Normal) they no longer change anything. Lane B's new window replaces that dialog.
- Not tested: Windows (the `.bat` files), Dickson's real ant shot, a 4K / non-24 fps comp, and the window beyond
  "it opens offscreen and the dialog shows the new grey line".

**Fix after the Desk's bug report (11 Dec, IST evening, commit below).** QUICK PREVIEW with Skip tiny assets on crashed in
`build_plan`: the skip percentage compared the full-size plate with a preview-size layer. It is now always measured at full
size, so the preview skips exactly the assets the export skips. New test `test_skip_tiny_same_in_preview_and_export`.
Re-run: skip tiny / preview tests (4), Clean-equals-v0.3, video truth, settings and presets: all pass.

## 9. Readings for the Desk

Points decided by reading, not heard from Dickson. The Desk may confirm or change them.

From the rev2 chat (still open):
1. "Random" style in the small preview shows template D as "this time".
2. Preset values (2.2): Clean uses Custom pace, Quick uses Fast, Clear change and Showcase use Normal.
3. Before | after length 4.2 s; preview file named `<comp>_breakdown_v###_preview.mp4`, half size, H.264.
4. Angled wipes only travel Left → Right or Right → Left; with Top / Bottom they use a straight line.

From rev3:
5. ~~Picking a preset also sets Style, Shape and Direction back to Random.~~ Changed by Dickson (11 Dec 2026 15:37 IST): a preset keeps
   them; it writes seven keys (2.2). Readings 1-4 and 6-19 confirmed by Dickson as written, same time.
6. A v0.3 user starts v0.4 on Clear change (old wipe style / direction are migrated; a fixed old style gives "Custom").
7. The before | after divider path (the six points in 5.2) is read off the prototype's animation; neither side is dimmed.
8. Quick preview: `-crf 26 -preset veryfast`; it does not use up a version number; GENERATE right after it reuses
   its seed so the export matches what was previewed; no hash check on the preview.
9. Shape fixed + Direction Random cycles through all four directions; Shape Random + fixed Direction mixes hard,
   soft and angled (no angled for up / down). Shape and Direction both Random = v0.3's own mix (this keeps Clean = v0.3).
10. Checkpoint 1 is tested by Dickson with two drop-a-folder .bat files, and the old options window loses its Wipe
    type and Direction rows for that one checkpoint.
11. Checkpoint 2 shows still pictures and a resting small preview; they move in checkpoint 3.
12. The stand-in shot is drawn in code (no image files); its four assets are cut_bigger, blood_drip, leg_cleanup,
    dust_fix, each adding one visible thing; dust_fix is the "tiny" one at 0.3 %.
13. Small-preview shortening: plate 1.0 s, replay / reverse 0.9 s, final comp 1.5 s, every other stage at least 0.9 s.
14. Window: minimum 1366 x 696, extra width goes to the settings column; column widths 176 / 290 / rest / 330.
15. The file panels are ordered 1 Plate, 2 Assets, 3 Final comp (rev2 showed Plate, Final comp, Assets); the hint
    reads "1 file · v001 ▾".
16. Inter is bundled as four static TTFs with its licence; fallback Segoe UI.
17. Fine-tune keeps every rare number the Settings window has today and drops only what is now a tile.
18. With Grading picked the Movement tiles grey out; the tab label counts the add-ons that are on.
19. Kept from the 10 Dec card's readings without change: teaser from comp frame 0 with a hard cut; slide 15 %, scale
    from 60 %; grading feather 0.6 and 1.3x slower; skip-tiny measure and 1 % limit, never skip all; difference flash
    0.3 s on black; label bar text, "|" separator, size; pacing presets also set the hold after each wipe; presets do
    not overwrite the Custom values; `--set` and `--tiny` are for testing.
