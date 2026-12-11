# Task card: Build v0.4 (one window for every choice, presets, clear ending, quick preview)

Rewritten by Plan v0.4 rev3, 11 Dec 2026 15:34 IST, on Dickson's approvals by pop-up the same day (prototype
"Approved" and "One v0.4, 3 checkpoints", both between 15:28 and 15:31 IST). It replaces the v0.4 card of 10 Dec. What stays from that card is
marked "(kept)". History of the decisions: `docs/tasks/plan-v0.4-rev2.md`, Report.

**Updated by Plan v0.4 rev4, 11 Dec 2026 17:53 IST**, on Dickson's pop-up answers and prototype approval the same day
(17:44 to 17:53 IST; history in `docs/tasks/plan-v0.4-rev4.md`, Report): the drawn ant is replaced by the built-in
**Bottle** stand-in; pictures never stretch and the window re-fits on any screen; the dim / desaturate "before" side is
**removed**; FFmpeg ships **inside the ZIP**; Python is the only install, by a direct link; checkpoint 3 is rewritten
and **checkpoint 4 (Projects screen)** is new. Checkpoints 1 and 2 stay as built.

Type: Build. Size: large, in **four checkpoints** (1 to 3 large, 4 medium). One Build chat per checkpoint is fine.
Branch: the one this session is given; the Desk merges. Nothing merges to main before all three checkpoints pass.
Owner: Dickson, a film editor who does not code, on Windows. Plain words in every message and every label.

Read first: README.md, this card, then **the approved prototype** (it is the drawing; match it closely):
https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89 (rev4, approved 11 Dec 2026 17:53 IST), source in
`docs/design/v0.4-rev4-prototype/`: `Welcome.dc.html` (Projects screen, checkpoint 4), `Main.dc.html` (main window;
layout in the markup; every label, sub-line, preset value, stage order, preview timing and the Bottle stand-in's shapes
in the script at the end), `Sizes.dc.html` (resize rules). The rev2 source in `docs/design/v0.4-rev2-prototype/` is history.
Then breakdown_tool/settings.py, templates.py, compositor.py, render.py, cli.py, app.py (MainWindow, DropCard,
FileRow, GenerateDialog, SettingsDialog, ColorButton, RenderWorker), tools/make_test_shot.py,
tools/build_handover_zip.py. Colours = v0.3 tokens (docs/tasks/build-v0.3.md 1.1), unchanged; font changes (1.2).

## 0. Rules that do not move

- The final comp in the export is joined with `ffmpeg -c copy`, never decoded or re-encoded, then hash-verified.
  Everything new happens in the breakdown part before it. **Only exception (Dickson, 11 Dec): the separate quick
  preview file (5.11) re-encodes everything, the comp included. It is never the export.**
- 24 fps, export codec and resolution from the comp, upscale only, 2D wipes, offline (no network call anywhere).
- No text in the video except the optional label bar (off by default, breakdown part only).
- Keep the 11 Dec fixes: `render.log`, the frame-count checks after the join, the glow edge line.
- **No colour change anywhere in the video** (Dickson, 11 Dec 2026: "Remove it entirely. Don't change any color in
  between"): the dimmed and desaturated "before" side of the 11 Dec fixes is removed (checkpoint 3, 5.12). The README
  install section is rewritten for the shorter install (section 7).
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
   with the **built-in Bottle stand-in** (4.3), not the real files. They play the moment the tool opens: no files, no
   extra step (Dickson, 11 Dec 2026 17:44 IST: "Yes, built-in only"; no sample shot, no sample project).
   **Pictures never stretch**, on any window size or screen (4.4).
7. From the 10 Dec card (kept): comp teaser, pacing presets, skip tiny assets, grading wipe, slide / scale movement,
   difference flash, label bar, the colour-button fix.
8. **Projects screen** (checkpoint 4): the tool opens on a screen listing every project, with "New project" (4.5).
9. **Easiest install**: FFmpeg inside the ZIP; Python is the only thing installed, from a direct link; a desktop
   shortcut after the first start (section 7).

Not in v0.4 (do NOT build): dissolve, end hold and loop, asset order by size, motion-aware freeze,
picture-in-picture, card stack, timeline tab, a small preview made from the real shot's frames.

### 1.1 The approved window (prototype, 1366 x 696)

Minimum client size **1366 x 696** (fits a 1366x768 laptop with the taskbar). At that size **no scroll bar appears
anywhere**, on any tab, in any state. Bigger windows: the settings column takes most of the extra width and the tiles
widen, but **their pictures keep 16:9** (4.4); the small preview column grows too (4.4). Top bar (checkpoint 4): a
"‹ Projects" button after the version badge goes back to the Projects screen.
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
**Gone in checkpoint 3 (rev4):** `before_dim`, `before_saturation` (5.12). An old `settings.json` holding them still
loads (unknown keys are ignored); v0.3 reading a file without them uses its own defaults, as today.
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
- **Fine-tune numbers** (`SettingsDialog`, renamed; in checkpoint 3 also drop "Dim to" and "Desaturate to", 5.12, and add the choice "On a screen too small for the window", 4.4): remove Wipe type, Direction, Template, pacing preset and every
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
- **It plays at once:** the small preview starts playing as soon as the main window shows, and the picked tiles of the
  open tab move, with no file loaded and no button pressed. Opening the window stays instant (pictures are drawn lazily,
  frame by frame, not all before the window shows).
- Every choice must visibly show: each style A to G (B replays, C runs back, D stops, E shows plate left of a fixed
  divider, F a white matte, G quick cuts), each shape, direction and movement, the pace (real wipe lengths), teaser,
  difference flash (asset on black), skip tiny (three wipes, dust_cleanup greyed), before | after, label bar
  ("SH010 | label", bottom left, never on the final comp part).
- Strip: up to four parts (PLATE · YOUR WORK, 1 BY 1 · BEFORE | AFTER · FINAL COMP), widths by play time with a
  minimum so every label is readable, a marker that moves, click a part to jump there. Corner tags (PLATE, WIPE 2/4,
  CHANGED PIXELS, GRADE, COMP…) show in the preview only.
- One 30 fps timer for the window; pictures not on screen (other tabs) do not animate. Opening the window and
  switching tabs must stay instant.

### 4.3 The stand-in shot: Bottle (`ui/standin.py`) (rev4; Dickson, 11 Dec 2026 17:53 IST: "Bottle")
Replaces the ant. Drawn with QPainter in code, no image files, at 16:9, from the prototype script's constants (`rect`,
`ell`, `soft`, `back`, `SCENES.bottle`, `INFO`; coordinates are % of width and height, so they port one to one):
- **Plate:** a cool grey studio backdrop (radial `#5d646e` to `#2c3036`, floor `#202328` below 80 %), a dark green
  glass bottle in the middle (`#1f4a33`, lip `#123323`) with its shadow, and one small dust speck at 73 % / 24 %.
- **Four assets, in this order** (names, files and info lines as the prototype's Assets panel):
  `label` (cream label `#eadfc4` with a red band `#b3261e`; "PNG still with alpha"), `shine` (two white highlights on
  glass and neck; "PNG still · 1280x720 · will be upscaled"), `splash` (blue droplets around the base; "ProRes 4444"),
  `dust_cleanup` (a soft backdrop-coloured patch that removes the speck; the "tiny" one, 0.3 %).
- **Comp:** label, shine and splash on the bottle over a warmer backdrop (`#8a7458` to `#3b3026`, floor `#2b2219`), no speck.
- Mattes (style F) are each asset's shapes in white. The difference flash shows the asset's own pixels on black.
- The stand-in is only ever drawn in the window (tiles, small preview), never written into a video or a project.

### 4.4 Pictures keep their shape; any window, any screen (checkpoint 3; board `Sizes.dc.html`)
- **Every picture is 16:9 and never stretches.** A tile's picture box keeps its height (presets 26, tiles 32,
  add-ons 58 px) and full tile width; the 16:9 picture sits centred inside it at the largest size that fits, and the
  spare room is dark bars (`#0d0e10`, radius 4). Diagrams that are not frames (Style, Speed) fill the box but keep
  their little frames at 16:9. The same rule for the small preview, the file-row thumbnails and the Projects cards.
- **The small preview grows with the window:** preview column width = 330 + 17 % of the window width above 1366,
  at most 480; the player is the column width − 26 at 16:9, height rounded (304 x 171 at 1366, 398 x 224 at 1920). The
  settings column takes the rest. Heights stay as today; the text rows below the player never get cut.
- **Minimise, maximise, drag the edge:** the layout follows at once; at the smallest size (1366 x 696) still no scroll bar.
- **Two screens (per-monitor DPI):** moving the window to a screen with another resolution or Windows scaling (100,
  125, 150, 175 %) re-fits text, tiles and pictures at once, sharp, with no restart. Use Qt's per-monitor awareness
  (PySide6 default) with `QGuiApplication.setHighDpiScaleFactorRoundingPolicy(PassThrough)` set before the app starts;
  draw pictures into pixmaps at the screen's `devicePixelRatio` and redraw them when the window's screen changes.
  Every size in this card is in logical pixels. The 1366 x 696 minimum is logical too: on a screen too small for it
  (a 1366 x 768 laptop at 125 % scaling is about 1093 x 614) the window fits the screen and does what the new Fine-tune
  choice says (Dickson, 11 Dec 2026, by pop-up): **"On a screen too small for the window"**: **Scroll the Shot settings**
  (default: only that column scrolls, text stays its size) or **Shrink everything to fit** (the whole window is drawn
  smaller, no scroll bar). Settings key `small_screen` = `"scroll"` (default) / `"shrink"`; on a screen big enough
  it changes nothing.
- Applies to the Projects screen and the Fine-tune window too.

### 4.5 Projects screen (checkpoint 4; board `Welcome.dc.html`) (Dickson, 11 Dec 2026 17:44 IST: "One screen, every start")
- **Every start opens on it.** One screen: welcome and project list in one. Same window as the main window (a stacked
  page, so size, position and screen are kept). Top bar: "VFX BREAKDOWN TOOL", badge, "Projects", the offline note.
- **Cards** in a grid, 5 per row at 1366 wide (more on wider windows), card 214 px high: first the **New project**
  card (amber dashed border, "+", "Name it, then drop in the plate, assets and final comp"), then every project, **last
  opened first**: a 16:9 still (the first frame of the first shot's newest plate; dark bars, 4.4), the name, "N shots ·
  last opened <today, 17:40 | yesterday | 8 Dec 2026>", the folder path in grey, and an "other folder" tag for projects
  outside the projects folder. Click a card: the main window opens on that project's first shot. Up to 9 projects show
  without a scroll bar at 1366 x 696; with more, only the card grid scrolls.
- **Which projects** (Dickson, 11 Dec 2026 17:46 IST: "Projects folder + opened ones"): every project in the tool's
  projects folder (`projects.list_projects(default_projects_root())`), plus every project opened from another folder,
  remembered in `known_projects.json` beside `settings.json` (`[{path, last_opened}]`). Opening any project writes its
  `last_opened` there. A remembered folder that no longer has a `project.json` (deleted, drive unplugged) shows its
  card **greyed** with "Folder not found", cannot be opened, and has a "Remove from list" button that only takes it
  off this list (Dickson, 11 Dec 2026, by pop-up). When the folder is back, the card is normal again.
  **Nothing on this screen deletes or moves a file.**
- Header row: "Your projects", grey "N projects · last opened first · click one to open it", and on the right the button
  "Open a project from another folder…" (folder picker; the folder must hold `project.json`, else the message "This
  folder is not a VFX Breakdown Tool project."; it is then remembered and opened).
- **New project** box: Project name (empty, focused), First shot (prefilled `SH010`), grey line "Saved in the projects
  folder. You can add more shots later.", Cancel, Create (amber). Create makes `projects/<name>/project.json` and the
  first shot folder with `projects.Project.create` + `add_shot`, then opens the main window on it. A name already used:
  "A project with this name already exists." Characters Windows does not allow in folder names are refused with
  "Use letters, numbers, - and _ only."
- **First start (no projects):** centred "Welcome. Your projects will show here.", the grey line from the prototype, a
  New project card, and "Open a project from another folder…".
- Footer: "Projects folder: <full path>" and the version.
- Main window: "‹ Projects" (top bar) saves the project and goes back. The sidebar's New / Open open the same New
  project box and folder picker; Save stays.
- Stills are made in the worker thread with ffprobe/ffmpeg (one frame, small) and cached in the app's own cache folder,
  not in the project; until ready a card shows its dark picture box. The screen itself appears at once.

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
- **5.12 No colour change (checkpoint 3, rev4):** remove `before_dim`, `before_saturation` from `Settings`, `WipeSpec`
  and `wipe_choice.py`, the `emphasize_before` calls in `segments.py` (both export and preview), the two Fine-tune rows
  and `tests/plan_signature.py`. During a wipe the not-yet-revealed side is the previous frame's pixels exactly. The
  glow edge line stays (it is a line, not a colour change of a side). The before | after ending was never dimmed.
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

### Checkpoint 3: moving pictures, Bottle stand-in, no stretch, no colour change, easy install (large) [x] built 11 Dec 2026 (Lane C) (rewritten by rev4)
Sections 4.2, 4.3 (Bottle), 4.4, 5.12, then section 7. Keep everything checkpoints 1 and 2 built. Worth doing first:
split `window.py` (458 lines), `filepanel.py`, `shotsettings.py` below about 250 lines each (CP2 report).

Check targets, worked out before any code:

| Target | Value |
|---|---|
| Tile picture shape | 16:9 (± 1 px) inside its box at window widths 1366, 1600, 1920, 2560; bars only on the spare side |
| Small preview player | 304 x 171 at 1366 wide; 398 x 224 at 1920 (column 424); 454 x 255 from 2249 wide on (column capped at 480) |
| Screen scaling | at 100 %, 125 %, 150 % (`QT_SCALE_FACTOR` offscreen): 1366 x 696 logical, no scroll bar, nothing cut except file names. A screen of 1093 x 614 logical: "scroll" = only the Shot settings column scrolls; "shrink" = no scroll bar anywhere |
| No colour change | a wipe frame's not-yet-revealed side equals the previous frame exactly (max pixel difference 0), every shape except grading's soft band and the edge line / glow pixels |
| Settings | `before_dim` / `before_saturation` gone from `Settings`, Fine-tune and render.log; an old file holding them loads |
| Clean equals v0.3 | still identical (the comparison leaves out only the two removed keys) |
| ZIP | holds `VFXBreakdownTool/bin/ffmpeg.exe`, `ffprobe.exe`, `FFMPEG_LICENSE.txt`, `FFMPEG_SOURCE.txt`; size reported |
| Python link | `https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe` is the only Python link in README.md, README.txt and run_windows.bat |
| Clicks, ZIP received to first breakdown | 14 or fewer (count in section 7), plus at most 2 Windows safety prompts |

Tests: with a fake clock, step the small preview through every style × two shapes × all add-ons on and off: the stage
list equals the prototype's for the same choices (port 6 fixed cases from the prototype script as expected lists), it
stops at the end, restarts on a change, the strip parts and marker are right; it starts playing when the window opens
with no shot loaded; hovered and picked tiles animate, others rest on their middle frame; with the window minimised no
timer runs. Resize the window offscreen to the four widths and three scales of the table and measure every picture.
Render a wipe with the old 11 Dec settings file and check the no-colour-change target. Build the ZIP, unzip it into a
temp folder, check the tree, the two exe files' sha256 against `FFMPEG_SOURCE.txt`, and that it imports.
Full check kit, all tests of checkpoints 1 and 2 again, once.
Screenshots: `v04_preview_wipe`, `v04_preview_split_E`, `v04_preview_before_after`, `v04_preview_label_bar`,
`v04_preview_ended`, `v04_tiles_hover`, `v04_main_1920_letterbox`, `v04_main_scale150`, `v04_frame_no_dim`.
**Dickson's rows** (no files to prepare):
1. Unzip `VFX_Breakdown_Tool_v0.4.zip` to a new folder, double-click `run_windows.bat` (nothing to copy into `bin`).
   It opens by itself; the desktop now has a "VFX Breakdown Tool" icon. Note how many clicks it took.
2. Open your ANT_SPOT shot (or any project). Without pressing anything, the small preview plays a bottle shot and the
   picked tiles move; hover any tile and it plays what it does. Switch on Label bar and Skip tiny, pick Scale up: each
   shows in the preview at once.
3. Maximise, restore and drag the window edge, then (if you have two screens) drag it to the other screen: no picture
   ever looks squashed or stretched, nothing is cut, and the preview is bigger when the window is bigger.
(Row for the artist, later: installs from the ZIP on a fresh PC with only the Python link, and renders a shot.)

### Checkpoints 3 and 4 in two lanes (Dickson, 11 Dec 2026, by pop-up: "run in multi lane")
- **Lane C** = checkpoint 3, branch `build-v0.4-c`. Owns everything checkpoint 3 names, including the 16:9 picture
  helper (`ui/letterbox.py`, suggested), which it **pushes first**, at once, so Lane D can merge it.
- **Lane D** = checkpoint 4, branch `build-v0.4-d`. Owns `ui/projects_screen.py`, `ui/project_card.py`,
  `ui/new_project.py`, `known_projects.py`; in `window.py` only the stacked page and the "‹ Projects" button; in the
  sidebar only New / Open wiring. Merges `origin/build-v0.4-c` (the helper first, then C's final); never edits C's files.
- **Order of joining:** C joins first. D then merges C's final, runs the full check of checkpoints 1 to 4, and reports.
  A contract question: stop and message the Desk. The Desk starts both lanes from the joined `build-v0.4-b` state.

### Checkpoint 4: Projects screen (medium) [x] built 11 Dec 2026 (Lane D), joined with Lane C's final (new in rev4)
Section 4.5. It uses 4.4's picture rules through Lane C's helper. New files under `breakdown_tool/ui/` (suggested:
`projects_screen.py`, `project_card.py`, `new_project.py`) and `breakdown_tool/known_projects.py`; the main window only
gains the "‹ Projects" button and the page switch.

Check targets:

| Target | Value |
|---|---|
| List | N project folders + M remembered from elsewhere = N + M cards + the New project card, last opened first |
| Fits | 9 projects at 1366 x 696: no scroll bar; 20 projects: only the card grid scrolls |
| Create | "New project" with `TEST_A` / `SH010` makes `projects/TEST_A/project.json` and the shot folder, opens the main window; restart: TEST_A is the first card |
| Safety | no file is deleted, moved or renamed by anything on this screen (test compares the folder trees before and after) |
| Missing | a remembered folder that was deleted: greyed card "Folder not found"; "Remove from list" removes only the list entry; folder back = normal card |

Tests: drive the screen offscreen with a temp projects folder (0, 3, 9, 20 projects; 2 remembered from another
folder, one of them deleted): card count and order, "other folder" tags, the first-start view at 0, New project
(good name, used name, bad characters), Open from another folder (good and not-a-project), "‹ Projects" back and
forth keeps the window size, stills appear later without blocking. Checkpoints 1 to 3 tests again, once.
Screenshots: `v04_projects`, `v04_projects_first_start`, `v04_projects_new`.
**Dickson's rows** (no files to prepare):
1. Start the tool: it opens on Projects, with your projects as cards, the last one you opened first.
2. Click New project, type `TEST_A`, Create: the main window opens, already playing its preview. Press "‹ Projects":
   TEST_A is now the first card.
3. Close the tool and start it again from the desktop icon: Projects again, TEST_A first. (Delete the TEST_A folder
   yourself afterwards if you like; the tool never deletes anything.)

### Easier rows for the earlier checkpoints (rev4 note)
The six rows of checkpoints 1 and 2 need the ant shot and the two .bat files. Once checkpoint 3 is in, they can be
replaced by: CP1 row 3 (direction .bat) → hover the four Direction tiles and watch the small preview; CP1 row 1
(presets .bat) → click each preset tile and watch the small preview; CP2 rows 1 and 2 stay (no files); CP1 row 2 and
CP2 row 3 (a real QUICK PREVIEW and GENERATE) stay, on a shot he already has. The Desk decides which set to send.

**Rollback:** every checkpoint is its own commits on the build branch; nothing is on main until the Desk merges after
checkpoint 4. To go back: keep using the v0.3 ZIP (a v0.4 `settings.json` is safe for it), or revert that
checkpoint's commits. `known_projects.json` is a new file v0.3 ignores; projects made by v0.4 open in v0.3. No live
service, no data change.

## 7. Version, docs and ZIP (checkpoint 3; install part rewritten by rev4)

- `breakdown_tool/__init__.py` `__version__ = "0.4"` (badge and footer read it).
- README.md: v0.4 status; "How to use" rewritten for the one window (preset first, tabs, QUICK PREVIEW, GENERATE);
  the label-bar wording (5.8); the quick preview file and that it is never the export; Files list.
- README.txt (CRLF): version 0.4, "New in 0.4", the same How-to, and the **short install** below.
- CLAUDE.md "Commands": add `--preset`, `--set`, `--preview`.
- `tools/build_handover_zip.py` writes `dist/VFX_Breakdown_Tool_v0.4.zip` (version from `__version__`), same tree
  and CRLF rules as v0.3, plus `breakdown_tool/fonts/`, the new modules, and **FFmpeg**: `bin/ffmpeg.exe`,
  `bin/ffprobe.exe`, `bin/FFMPEG_LICENSE.txt` (the build's own licence file) and `bin/FFMPEG_SOURCE.txt` (where the
  build came from, its version, the sha256 of both exe files, and where its source code is offered). Drop
  `PUT_FFMPEG_HERE.txt`. The exe files are not committed to git (size): the build script reads them from a local
  folder given with `--ffmpeg-dir` and refuses to build without them. Do not commit the ZIP.
  **Which FFmpeg:** the Windows 64-bit "release essentials" build from gyan.dev (the build README.txt already named;
  it has libx264, which 5.11 needs). **Stop and ask if** it cannot be fetched in the build session or has no libx264.
- **Python, the only install** (Dickson, 11 Dec 2026): every Python link anywhere (README.md, README.txt,
  run_windows.bat messages) is the direct installer, which downloads the moment it is opened:
  `https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe`. No "Add python.exe to PATH" tick: the
  installer's defaults install the `py` launcher, which run_windows.bat already tries first (Dickson, 17:46 IST:
  "Yes, no tick needed"). Its "Python was not found" message gives the link and says "install it with the default
  settings, then double-click run_windows.bat again".
- **run_windows.bat:** the FFmpeg check now looks only in `bin` and, if missing, says "The bin folder is incomplete:
  unzip the whole ZIP again." First start, after the libraries install: create a desktop shortcut "VFX Breakdown
  Tool" to `run_windows.bat` (start in the program folder, the tool's icon if one exists), only if none exists; offline
  (PowerShell `WScript.Shell`, no download). Dickson, 17:46 IST: "Yes, make a shortcut".
- **Click count, "ZIP received" to "first breakdown"** (write the real count in the report, measured in a Windows run
  if one is possible, else counted from the steps):

  | Step | Clicks |
  |---|---|
  | Open the Python link (it downloads) | 1 |
  | Open the downloaded installer | 1 |
  | Install Now | 1 |
  | Windows asks "allow changes?" → Yes (only if it asks) | (1) |
  | Close | 1 |
  | Right-click the ZIP → Extract All… → Extract (the folder opens by itself) | 3 |
  | Double-click `run_windows.bat` (Windows may warn once about a downloaded file → Run) | 1 (+1) |
  | First start sets up for 1 to 3 minutes, then opens on Projects. New project → type a name → Create | 2 |
  | Drop the plate, the assets, the final comp on their panels | 3 |
  | GENERATE | 1 |
  | **Total** | **14**, plus at most 2 Windows prompts |

  Before rev4 the same path also needed the FFmpeg download page, a second ZIP, finding two files, copying them into
  `bin`, finding Python on a download page and ticking PATH: about 30 clicks.
- Unzip the ZIP into a temp folder, check the tree and that it imports.

## 8. Report

Fill a "Report" section at the end of this card after each checkpoint, as in build-v0.3.md section 5: commits,
screenshots and what you saw in them, test results with numbers, ZIP size, choices made where this card was open,
what could not be tested here.

### Report: checkpoint 3 (Lane C, Build v0.4 C, 11 Dec 2026, IST afternoon), branch `build-v0.4-c`
**Built:** `ui/letterbox.py` (16:9 helper, pushed first), Bottle stand-in (`standin.py`), `motion.py` (prototype keyframes),
moving tile pictures (`pics.py`, `tiles.py`), `animator.py` (one 30 fps timer, stops when nothing plays or the window is
minimised), `preview_player.py`, `stage_frame.py`, `strip.py`, preview column growing 330 to 480, `small_screen.py`
(scroll / shrink, Fine-tune choice `small_screen`), PassThrough DPI policy, 5.12 (dim keys removed everywhere), section 7
(version 0.4, README.md, README.txt, CLAUDE.md commands, `run_windows.bat`, ZIP script with `--ffmpeg-dir`).
`window.py`, `filepanel.py`, `shotsettings.py` split (now 189 / 240 / 232 lines).
**Tests:** pytest 136 passed, 2 skipped (incl. new: stage lists vs the prototype's own `stages()` run in node, 7 cases;
no-colour-change max pixel difference 0 for 4 shape/direction cases; old settings file with dim keys loads; ZIP; letterbox).
`tools/check_window.py` (checkpoint 2) 89/89. `tools/check_cp3.py` 149/149 at scale 1, 1.25 and 1.5: player 304x171 /
398x224 / 454x255 at 1366 / 1920 / 2249+; tile pictures 16:9 at 1366, 1600, 1920, 2249, 2560; no scroll bar at 1366x696 on
all tabs; 1093x614 screen: scroll = only the Shot settings column scrolls, shrink = no bar, drawn at 0.80.
CLI templates A to G, seed 7: all "Final comp section verified: identical".
**Screenshots** (`docs/screenshots/`, looked at): v04_preview_wipe, _split_E, _before_after, _label_bar, _ended, v04_tiles_hover,
v04_main_1920_letterbox, v04_main_scale150. **Not saved:** `v04_frame_no_dim` (the numeric test covers it).
**Choices where the card was open:** (1) FFmpeg could not be fetched (gyan.dev 503, GitHub 403 via the proxy); Dickson chose
"script + stand-in test": the ZIP was tested only with DUMMY exe files (144.5 MB with wheels; size will change with the real
build). The real ZIP still has to be built with `--ffmpeg-dir`. (2) Python rounding made 12.5 to 12; stage times now round
halves up like the prototype. (3) Shrink mode uses a scaled graphics view; drag-and-drop of files inside it is untested.
(4) The desktop shortcut is made at each start only if missing (also covers a OneDrive desktop).
**Could not test here:** Windows (run_windows.bat, shortcut, two-screen DPI move, real click count; 14 is counted from the card,
and assumes Lane D's Projects screen, until then "New" costs more clicks). README first-start wording needs a touch when Lane D joins.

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

### Report: checkpoint 4 (Lane D), 11 Dec 2026 (IST, written ~18:25)

**Branch** `build-v0.4-d`. Merged `origin/build-v0.4-c` twice: the helper `5483afc`, then C's final `fa7ea8c`. No file of Lane C was edited. **Join with C's final (11 Dec 2026, later).** Conflicts in `window.py` (C split it) and `build-log.md`. I took C's files and
re-applied my small edits: stacked page and close handling in `window.py`; the "‹ Projects" button in `window_chrome.py`;
`show_projects`, `open_project_path`, New / Open and `load_project` in `window_projects.py`. Numbers, final run: pytest
148 passed, 2 skipped; `check_window.py` 89 / 0 failed; `check_projects.py` 17 / 0 failed; `check_cp3.py` first ran 145 passed, **4 failed**:
the four checks that open `MainWindow()` and expect the shot window as the start page (CP4 makes Projects the start page).
**The Desk then allowed me to edit `tools/check_cp3.py` for this one change:** one line after `w.show()`,
`w.pages.setCurrentIndex(1)`, with a comment saying why; nothing else of C's was touched. Final numbers: `check_cp3.py`
149 passed, 0 failed at 100 % and at `--scale 1.5`; `check_window.py` 89 / 0; `check_projects.py` 17 / 0; pytest
148 passed, 2 skipped.
Fixed on my side: `known_projects.json` and the stills cache now sit beside `settings.json` read at call time, so test homes
(`settings_mod.SETTINGS_FILE = ...`) no longer leak into the repo folder or into each other.

**Built** (new files, all under 250 lines): `breakdown_tool/known_projects.py` (the list logic, no windows),
`ui/projects_screen.py`, `ui/project_card.py` (card, 16:9 picture box using C's `paint_picture`, still worker),
`ui/new_project.py`. In `window.py` only: a stacked page (Projects / shot window), the "‹ Projects" top-bar button,
`show_projects`, `open_project_path`, `New` / `Open` (menu and sidebar) now reach the same box and folder picker,
`load_project` notes the time and opens on the **first** shot (was the last). The window no longer auto-opens the last
project: every start opens on Projects.

**Tests.** `tests/test_projects_screen.py` 12 passed (0, 3, 9, 20 projects; 2 remembered, one deleted; "other folder" tag;
order; New project good / used / bad characters; open from another folder good / not a project; nothing deleted, moved or
renamed; dates; stills arrive later). `tools/check_projects.py` 17 checks, 0 failed (real `MainWindow`: opens on Projects,
first-start view, 7 cards with stills, TEST_A / SH010 made and opened, "‹ Projects" and a card keep 1366 x 696, no file
changes going back and forth, sidebar New / Open use the same box and picker, restart shows the last opened first).
`tools/check_window.py` (CP2) 89 checks, 0 failed. Fits: 9 projects = 10 cards = 2 rows of 5, no scroll bar at 1366 x 696;
20 projects: only the card grid scrolls. Full pytest (all of `tests/`): 123 passed, 2 skipped. Check kit: templates A to G through the CLI each print "Final comp section verified: identical".

**Screenshots** (`docs/screenshots/`): `v04_projects`, `v04_projects_first_start`, `v04_projects_new`. Match the prototype in
layout, card size (214 px), 5 per row, amber dashed New card, tags, footer. Looked at `v04_projects`: stills show with bars.

**Desk's extra change in C's ZIP script (same ruling).** `tools/build_handover_zip.py` gets an optional
`--ffmpeg-source "<text or url>"`: it replaces the gyan.dev text in `FFMPEG_SOURCE.txt` (the "What it is", "Taken from" and
source-code lines); without it the note is unchanged, and the GPL v3 line and the ffmpeg.org source line stay either way.
Tested with dummy exe files (`tests/test_zip.py::test_ffmpeg_source_option`: default has gyan.dev; with the BtbN text it has
BtbN and no gyan.dev; both keep "GPL v3"). `tests/test_zip.py` 4 passed. The real BtbN build was not fetched or bundled here.

**Desk's second change in the ZIP script.** Only `.whl` files are stored uncompressed now; `.exe` files are deflated (the Desk's
figure for the real BtbN `ffmpeg.exe`: 165 MB to about 64 MB, ZIP about 490 MB to about 290 MB; not measured here, the real
build was not fetched). `tests/test_zip.py` checks an `.exe` entry is deflated and a `.whl` is stored: 4 passed.

**Bug fix after the Desk's re-run (QThread destroyed while running).** `ProjectsScreen.refresh()` asked the still worker to stop
and then replaced it, so the old `QThread` was garbage-collected while running (abort, exit 134; 2 of 6 Desk runs). Now an
interrupted worker is kept in `_retired` until its `finished` signal, its `ready` signal is disconnected, and `stop()` (window
close) waits for every worker. Other QThreads looked at: `ThumbWorker` (kept in `FilePanel._workers`, waited in `stop_workers`)
and the window's Preview / Render worker (only replaced when not busy) do not have the pattern; unchanged. New test
`test_refresh_twice_while_stills_load` (slow still, two quick refreshes, then `stop()`): fails with the abort on the old code
(3 of 3), passes now. `check_projects.py` 10 runs in a row: 10 exit 0, 0 aborts, 17/0 each. `tests/test_projects_screen.py`
13 passed five times in a row; `check_window.py` 89/0.

**Choices** (pop-up, 11 Dec): own tiny picture box until C's helper arrived (then swapped to it); spaces refused in project
and shot names ("Use letters, numbers, - and _ only."); a project never opened here sorts by the date of its `project.json`.
By reading: the version badge still says v0.3 (the bump is C's); `known_projects.json` and the stills `cache/` sit beside
`settings.json` and are in `.gitignore`; the old "turn this folder into a project?" question is gone (a folder
without `project.json` gets the card's message).
**Not covered here:** a real Windows run, two screens, a real folder picker click.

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

From rev4 (11 Dec 2026, Plan v0.4 rev4; Dickson answered by pop-up: Bottle, built-in only, one Projects screen every
start, projects folder + opened ones, preview grows, desktop shortcut, no PATH tick, two lanes, small-screen choice,
greyed missing projects, prototype approved):
20. Bottle stand-in colours, shapes and asset names are read off the approved prototype script (`SCENES.bottle`); the
    tiny asset is a clean-up patch that removes a dust speck (instead of adding one).
21. Tile pictures letterbox inside the current box heights (26 / 32 / 58 px); the boxes keep their heights, so pictures
    are smaller than the stretched ones of checkpoint 2.
22. Preview column grows by 17 % of the extra width, capped at 480 (player 454 x 255 at most).
23. Per-monitor scaling through Qt's own support (PassThrough rounding); all sizes logical.
24. FFmpeg = gyan.dev "release essentials" 64-bit build, with its licence and a source note, kept out of git and fed
    to the ZIP script by `--ffmpeg-dir`.
25. Click count 14 (plus at most 2 Windows prompts), from the steps in section 7; the real count is measured on Windows.
26. Remembered projects live in `known_projects.json` beside `settings.json`; stills are cached outside the project.
27. New project asks a name and a first shot (`SH010`); names allow letters, numbers, - and _ only.
28. The sidebar keeps New / Open / Save; New and Open open the same box and picker as the Projects screen.
29. Checkpoint 1 and 2 rows can be replaced by easier in-window rows once checkpoint 3 is in (section 6 note).
30. (Confirmed by Dickson 11 Dec 2026 18:11 IST: "Two lanes at once"; readings 20-29 accepted by the Desk.) Dickson first chose "one after the other" for checkpoints 3 and 4, then, in his next answer, "run in multi lane";
    the card follows the later answer (two lanes C and D). The Desk may confirm.
