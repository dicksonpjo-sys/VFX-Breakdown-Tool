# Task card: Build v0.4 (breakdown choices before each shot)

Type: Build. Size: large. Branch: push to the branch this session is given; the Desk merges.
Owner: a film editor who does not code, on Windows. Plain words in every message and every label.

Read first: README.md, docs/plan-v0.4.md, docs/research-breakdowns.md (ideas 1, 2, 4, 5, 7, 11, 12 and the
difference view), this card, then breakdown_tool/settings.py, templates.py, compositor.py, render.py, app.py
(GenerateDialog, SettingsDialog, ColorButton), cli.py, tools/make_test_shot.py, tools/build_handover_zip.py.

Approved design (canvas): https://claude.ai/artifact/WKSidgZbgLNSW8yTXWksMx
Boards: "Options window · More options closed", "Options window · More options open",
"What each new choice does to the video" (storyboards). Match them closely. Style = v0.3 tokens
(docs/tasks/build-v0.3.md 1.1), unchanged.

## 0. Rules that do not move

- The final comp is joined with `ffmpeg -c copy`, never decoded or re-encoded, then hash-verified. Nothing in
  this card touches the copied comp section. Everything new happens in the breakdown part before it.
- Nothing is forced. Every new choice is OFF (or "as today") by default. With all defaults, the same shot, seed
  and template must give exactly the same plan as v0.3 (test 6.1).
- Choices are remembered for all shots in `settings.json`, as today (not per shot).
- Assets are never downscaled (rule 5). Slide and scale move the asset, they never shrink the final picture:
  the last frame of every wipe is identical to the "hold after" frame (no jump).

## 1. Scope

In v0.4 (owner's picks, 10 Dec 2026):
1. Comp teaser first
2. Side-by-side finale
3. Pacing preset (fast / normal / slow, later wipes shorter)
4. Skip tiny assets
5. Grading wipe
6. Movement: slide in / scale up (a separate choice that combines with the wipe)
7. Difference flash
8. Label bar (off by default)
9. Fix: Settings > Wipe look, the colour button clips the last hex digit ("#FF880").

Not in v0.4 (later, do NOT build): dissolve, end hold and loop version, asset order by size, motion-aware
freeze, picture-in-picture, card stack.

## 2. Settings (breakdown_tool/settings.py)

New keys in the `Settings` dataclass, with these exact names and defaults. `load()` already ignores unknown
keys and fills missing ones, so old settings.json files keep working.

| Key | Type | Default | Meaning |
|-----|------|---------|---------|
| `movement_choice` | str | `"none"` | `none` / `slide` / `scale` (no Random: owner's decision) |
| `pacing_preset` | str | `"custom"` | `custom` / `fast` / `normal` / `slow`. Custom = today's `wipe_duration` and `hold_after_wipe` |
| `teaser_on` | bool | `False` | Comp teaser first |
| `teaser_seconds` | float | `1.5` | 0.5 to 5 |
| `finale_on` | bool | `False` | Side-by-side finale |
| `finale_seconds` | float | `2.0` | 0.5 to 6, time the split rests mid-frame while both play |
| `finale_slide_seconds` | float | `0.6` | 0.2 to 3, time the divider takes to slide away |
| `diff_flash_on` | bool | `False` | Difference flash before each asset wipe |
| `diff_flash_seconds` | float | `0.3` | 0.1 to 2 |
| `skip_tiny_on` | bool | `False` | Skip assets that barely change the picture |
| `skip_tiny_percent` | float | `1.0` | 0.1 to 10, share of the picture an asset must change |
| `label_bar_on` | bool | `False` | Thin label bar, bottom left, breakdown part only |
| `grading_softness` | float | `0.6` | Feather of the grading wipe (fraction of the frame) |
| `grading_slowdown` | float | `1.3` | Grading wipes last this many times the normal wipe length |
| `more_options_open` | bool | `False` | Whether the "More options" fold-out was open last time |

`wipe_style_choice` gains the value `"grading"`. `wipe_styles()` does NOT add grading to the random pool:
grading only happens when picked by hand.

Pacing table (constant in settings.py, `PACING_PRESETS`):

| Preset | First wipe | Each next wipe | Shortest wipe | Hold after each wipe |
|--------|-----------|----------------|---------------|----------------------|
| fast   | 0.9 s | 15 % shorter | 0.5 s | 0.30 s |
| normal | 1.4 s | 15 % shorter | 0.7 s | 0.50 s |
| slow   | 2.0 s | 10 % shorter | 1.0 s | 0.70 s |

Add `Settings.wipe_seconds(i)` (i = 0-based index in reveal order) and `Settings.hold_after_seconds()`:
custom returns `wipe_duration` / `hold_after_wipe` for every i; a preset returns
`max(shortest, first * (1 - decay) ** i)` and its hold. Choosing a preset never overwrites `wipe_duration` /
`hold_after_wipe`, so going back to Custom restores the owner's own values.

## 3. Breakdown options window (app.py, GenerateDialog)

Width stays 600. Layout from top to bottom (see the two "Options window" boards):

- Chips (Plate, Comp, Assets): unchanged.
- **1 BREAKDOWN STYLE**: unchanged.
- **2 TRANSITION**
  - Wipe type: today's list plus a new last item "Grading wipe (soft, no edge line)" (`grading`).
  - Movement (new, right under Wipe type): combo "None (wipe only, as today)" / "Slide in from the wipe side" /
    "Scale up from the centre". Data `none` / `slide` / `scale`.
  - Direction: unchanged.
  - Edge line + Line width + Colour: unchanged, except when Wipe type = grading: the check box and the width /
    colour controls are disabled and the check box text reads "Off for the grading wipe". This does not change
    the stored `line_width_px`; picking another wipe type brings the old state back.
- **3 TIMING**
  - Pacing (new, first row): "Custom (the two values below)" / "Fast (later wipes get shorter)" /
    "Normal (later wipes get shorter)" / "Slow (later wipes get shorter)".
  - Under it a muted hint, for presets only, e.g. "First wipe 1.4 s, each next one 15% shorter. 4 assets ≈ 7 s
    of wipes." (computed from the shot's asset count; hidden for Custom).
  - Wipe duration and Hold after each wipe: enabled for Custom; for a preset they are disabled and show the
    preset's first-wipe and hold values.
  - Asset frames: unchanged.
- **MORE OPTIONS** fold-out bar (40 px, panel style, full width): "▶ MORE OPTIONS" bold, "Opening, ending,
  extras" muted, and on the right a pill: "all off" (muted, #2b2c30) or "N on" (green text on #1f3328), N =
  number of the five check boxes below that are on. Click toggles; arrow becomes ▼, the bar's bottom corners
  square off and the box below opens (bg #1f2023, border BORDER_HI). Remember the open state in
  `more_options_open`. Closed by default.
  - **4 OPENING AND ENDING**
    - Comp teaser: check box "Show the finished comp first for" + spin box (s, 84 px) = `teaser_on`, `teaser_seconds`.
    - Side-by-side finale: check box "Plate | comp split before the comp plays" + spin box = `finale_on`, `finale_seconds`.
  - **5 EXTRAS**
    - Difference flash: check box "Flash only the changed pixels before each wipe" = `diff_flash_on`.
    - Skip tiny assets: check box "Leave out assets that change less than" + spin box (%, 84 px) =
      `skip_tiny_on`, `skip_tiny_percent`; muted hint "of the picture. Skipped assets are listed in render.log."
    - Label bar: check box "Thin bar, bottom left: shot name · stage" = `label_bar_on`; muted hint "Shows during
      the breakdown only. The final comp at the end stays untouched (no text on it)."
  - Each spin box is disabled while its check box is off.
- Bottom row: unchanged ("More settings…", Cancel, GENERATE).
- When the fold-out opens, `adjustSize()`. If the dialog would be taller than 90 % of the available screen
  height, put everything between the chips and the bottom row in a QScrollArea (transparent background) so the
  buttons always stay visible (artist laptops are 1366x768).
- `result_settings()` writes every new key. The window title, chips and wording follow the design boards.

## 4. Settings window (SettingsDialog)

- Pacing tab: new group "OPENING, ENDING AND EXTRAS" with: Teaser length, Side-by-side rest, Divider slide
  time, Difference flash length, Skip limit (%). Wipe look tab, "ANGLES AND FEATHER": add "Grading wipe feather"
  (`grading_softness`) and "Grading wipe slowdown" (`grading_slowdown`, suffix "x"). Restore defaults covers all.
- **Colour button fix:** `ColorButton` must never clip its text. Set its minimum width from the font:
  `18 (swatch) + 8 + fontMetrics().horizontalAdvance("#WWWWWW") + 28 (padding)`, and do not squeeze it with a
  fixed field width in the Settings panel (let that row's field grow, or give the button its own row width).
  Check in the screenshot that "#FF8800" and "#FFFFFF" show all six digits, both in Settings and in the
  Breakdown options window.

## 5. What each option does (templates.py, compositor.py, render.py)

All new pictures are made in the breakdown part and written by the same `FrameWriter` (same codec, size and
fps as the comp). The copied comp section is not touched.

Add `name: str = ""` to `Shot` (project.py), filled with the shot folder name (e.g. `SH0420`) where the shot is
loaded; the CLI fills it from the folder name too.

Add a `label: str = ""` field to `Segment`. The planner fills it (used by the label bar only).
Stage names: `Plate`, the asset file name without extension and without a trailing `_v###` (e.g.
`sky_matte_v003.png` → `sky_matte`), `<asset> matte` for a matte flash, `<asset> difference` for a difference
flash, `Final comp` for the teaser, the morph and the comp hold, `Plate | Final comp` for the side-by-side finale.

### 5.1 Comp teaser first
- New segment `CompPlay(frames, start)`: decodes the comp from `start` and writes `frames` frames
  (re-encoded, inside the breakdown part; pad with the last frame if the comp is shorter).
- When `teaser_on`: the plan starts with `CompPlay(frames=_f(teaser_seconds), start=0)`, then a hard cut to the
  plate. Clamp to the comp's length. Applies to all templates A to G. Note in plan.notes.

### 5.2 Side-by-side finale
- New segment `SideBySide(frames, slide_frames)`: plate and comp both play from frame 0 in lockstep (same
  index; hold the last frame if one runs out). Picture = vertical split: left of the divider = plate, right =
  comp (each side shows its own half of the frame, not squeezed). Divider = the edge line from the settings
  (width, colour, brightness, glow; none if line width is 0). For `frames` the divider rests at 50 %; then for
  `slide_frames` it eases from 50 % to 0 %, so the comp fills the frame.
- When `finale_on`: appended after the final comp hold (`Hold(stack=None)`), as the last segment of the plan.
  The copied comp then starts at its frame 0 right after it, exactly as today.
- Reuse `WipeMaskBuilder` (style `vertical`, progress = 1 − divider position) and `blend()` for the split.

### 5.3 Pacing preset
- In `build_plan`, the wipe length for the i-th revealed asset is `_f(st.wipe_seconds(i))` and every
  "hold after" is `_f(st.hold_after_seconds())`. Template E's split schedule uses the same per-asset length.
  Custom gives exactly today's numbers (test 6.1).

### 5.4 Skip tiny assets
- When `skip_tiny_on`, before the reveal order is built: for each asset, compose plate + that asset alone on
  its frame (matched anchor frame, else the default target frame) and measure the share of pixels whose largest
  channel difference to the plate is above 6/255 (after a 3x3 blur, to ignore noise). Below
  `skip_tiny_percent` % → the asset is left out of the plan, and a note says
  `Asset 'dust_fix' skipped: changes 0.3 % of the picture (limit 1 %).` (also in render.log via the summary).
- Never skip all: if every asset is below the limit, keep the one with the largest change and say so.
- The planner reads plate frames with `read_single_frame` (one read per distinct frame). Video assets are
  measured on their frame at that plate index.

### 5.5 Grading wipe
- New style `grading` in WIPE_STYLES: progress field as `soft_vertical`, softness = `grading_softness`, no edge
  line, no glow, `before_dim` and `before_saturation` = 1.0 (the "before" side is shown as it is, because the
  colour change is the point). Wipe length = normal length × `grading_slowdown`. Direction follows the Direction
  choice. Only used when picked; never in the random mix.

### 5.6 Movement: slide in / scale up
- Add `movement: str = "none"` to `WipeSpec`; `pick_wipe_specs` copies `st.movement_choice` into every spec,
  except grading wipes, which always get `none`.
- In render.py's Wipe branch (both still and moving wipes), when movement is not `none`: build the after picture
  per frame as `before stack composed without dimming` + the newly added layer (`seg.after.layers[-1]`)
  transformed, instead of the static `after.compose()`:
  - slide: the layer is shifted by `(1 − e) × 0.15 × frame width` (horizontal wipes: × height), coming from the
    side the wipe starts on; e = eased wipe progress.
  - scale: the layer is scaled about the centre from 0.6 to 1.0 with e.
  - Use `cv2.warpAffine` on the layer's RGBA with transparent border (alpha 0), Lanczos/cubic as the upscale
    setting, then `over()`. Layers without alpha get alpha 255 inside the moved rectangle, so the plate shows in
    the gap.
  - At e = 1 the transform is exactly identity, so the last wipe frame equals the "hold after" frame
    (assert this in a test).
- The wipe mask still sweeps as before; the movement rides along with it.
- `WipeSpec.label()` adds " + slide" / " + scale" so render.log shows it.

### 5.7 Difference flash
- New segment `DiffFlash(frames, index, before, after)`: picture = the after picture where it differs from the
  before picture (largest channel difference above 6/255 after a 3x3 blur), black everywhere else.
- When `diff_flash_on`: inserted right before every asset Wipe (after the matte flash in template F; before
  the split wipe in template E, where the plate freezes on `index` for the flash), length `_f(diff_flash_seconds)`.

### 5.8 Label bar
- When `label_bar_on`, render.py draws the bar on every frame of the breakdown part, just before
  `writer.write()`. Never on the copied comp section (it is not decoded).
- Text: `<shot name>  |  <segment label>`, e.g. `SH0420  |  Plate` (OpenCV's Hershey font has no "·", so the
  separator is "|"). If the shot name is empty, the stage alone.
- Look: bottom-left corner. Bar height = 3.5 % of frame height (38 px at 1080p); margin from the left and bottom
  edges = 3 % of frame height; black at 75 % opacity, 4 px radius at 1080p (scale with height); text
  `cv2.FONT_HERSHEY_DUPLEX`, anti-aliased, white at 90 %, size so that the cap height is about 45 % of the bar,
  12 px side padding at 1080p. Bar width fits the text.
- Function `compositor.draw_label(pic, text, height)` so it can be unit-tested.
- README "No text or captions are drawn into the video" becomes: "No text is drawn, unless you switch on the
  label bar; even then the final comp section has none."

### 5.9 Order of a full plan with everything on (template A, 2 assets on one frame)
CompPlay (teaser) → Play plate → Hold → [MatteFlash only in F] → DiffFlash → Wipe (with movement) → Hold →
DiffFlash → Wipe → Hold → MorphToComp → Hold (comp frame) → SideBySide → [copied comp, untouched].

### 5.10 Also
- `history.json`: log the new choices (movement, pacing, the five extras, skipped assets) with each render.
- `cli.py`: add `--set key=value` (repeatable) to override any Settings key for one run, e.g.
  `--set teaser_on=true --set movement_choice=slide`. Parse bools/ints/floats by the field's type.
- `tools/make_test_shot.py`: add `--tiny` that adds one extra asset changing about 0.3 % of the picture, so
  "Skip tiny assets" can be tested.

## 6. Tests and proof

Run everything here with `QT_QPA_PLATFORM=offscreen`. Build test shots with `python tools/make_test_shot.py`.

1. **No change by default.** With default settings, for seeds 1, 2, 42 and templates A to G, `plan.summary()`
   from v0.4 equals v0.3's (check out v0.3's templates.py into a temp folder and compare). Must be identical.
2. **Each option alone**, template A, seed 42, through the CLI with `--set`: teaser, finale, each pacing preset,
   skip tiny (`--tiny` shot), grading, slide, scale, difference flash, label bar. Each render must end with
   "Final comp section verified: identical to the original". Check the total frame count = plan frames + comp
   frames.
3. **Everything on** with templates A, D, E and F (slide), and once with scale: all verify.
4. **No-jump check** for slide and scale: the last wipe frame equals the following hold frame (pixel max
   difference ≤ 1).
5. **Pacing numbers**: with 4 assets, Normal gives wipe lengths 1.4 / 1.19 / 1.01 / 0.86 s (± 1 frame).
6. **Label bar** never appears in the comp section: the hash check covers it; also grab the first comp frame
   and confirm the bottom-left corner equals the original.
7. **Old settings.json** (a v0.3 file) loads without error and gives defaults for the new keys.
8. `python -m breakdown_tool.cli /tmp/shot --template A` (no `--set`) still verifies.
9. Drive the window offscreen: open the options dialog, toggle More options open/closed, switch every new
   control, pick Grading (edge line greys out, comes back after), pick each Pacing preset (spin boxes grey out
   with the preset values), GENERATE once with everything on through the worker thread. None may raise. No
   "Could not parse stylesheet".

Screenshots (save to `docs/screenshots/`, look at each with the Read tool, fix what is wrong):
- Window: `v04_options_closed`, `v04_options_open` (all five on), `v04_options_grading` (edge line off),
  `v04_options_pacing_normal`, `v04_settings_pacing`, `v04_settings_wipelook` (colour button shows "#FF8800" in
  full), `v04_main_ready` (v0.4 badge).
- Video frames (PNG via ffmpeg from the rendered files, 960 px wide): `v04_teaser`, `v04_finale_split`,
  `v04_finale_slide`, `v04_slide_mid`, `v04_scale_mid`, `v04_grading_mid`, `v04_diff_flash`,
  `v04_label_plate`, `v04_label_asset`, `v04_label_comp_hold`.

## 7. Version, docs and ZIP

- `breakdown_tool/__init__.py` `__version__ = "0.4"` (top bar badge and footer read it).
- README.md: v0.4 status line; "How to use" step 5 lists the new choices in plain words and says they are all
  off until switched on; Rules section: the label-bar wording from 5.8; Files list unchanged plus any new file.
- README.txt (CRLF): version 0.4; a short "New in 0.4" paragraph; the How-to step for Breakdown options mentions
  "More options".
- `tools/build_handover_zip.py` writes `dist/VFX_Breakdown_Tool_v0.4.zip` (take the version from `__version__`),
  same tree and CRLF rules as v0.3 (docs/tasks/build-v0.3.md section 4). Do not commit the ZIP. Unzip into a
  temp folder, check the tree and that it imports.

## 8. Report

Fill a "Report" section at the end of this card, as in build-v0.3.md section 5: commits, screenshots and what
you saw in them, test results with numbers, ZIP size, choices you made where this card was open, and what could
not be tested here.

## 9. Readings for the Desk

Points the Plan chat decided by reading, not heard from the owner. The Desk may confirm or change them.

1. Teaser plays the comp from its frame 0 (not from the asset frame), with a hard cut to the plate.
2. Side-by-side finale: plate left, comp right; both play from frame 0; the divider slides to the left; 2.0 s
   rest + 0.6 s slide. It comes after the morph and the comp hold, right before the copied comp.
3. Slide distance 15 % of the frame, scale from 60 %; slide comes from the side the wipe starts on.
4. Grading wipe: no edge line, feather 0.6 of the frame, 1.3x slower, and the "before" side is not dimmed or
   desaturated (so the colour difference reads). Movement is ignored for grading wipes.
5. Skip tiny assets: "change" = pixels that differ from the plate by more than 6/255; limit 1 % of the picture;
   never skip every asset. Measured on each asset's own frame.
6. Difference flash: 0.3 s, shows the changed pixels in colour on black; in template F it comes after the matte
   flash.
7. Label bar text uses "|" instead of "·" because the video font lacks that sign; stage names drop the file
   extension and `_v###`; size and margins as in 5.8; the bar is also on the teaser and the finale (they are
   breakdown part), never on the copied comp.
8. Pacing presets set the hold after each wipe too (fast 0.30 s, normal 0.50 s, slow 0.70 s); hold before each
   wipe and the morph stay as in Settings.
9. Presets do not overwrite the owner's own Custom values.
10. The "More options" fold-out remembers whether it was open; the pill counts the five check boxes.
11. New lengths (teaser, finale rest, divider slide, flash, skip limit, grading feather and slowdown) are also
    in the Settings window, so "Restore defaults" covers them.
12. The CLI gets `--set key=value` and the test-shot maker gets `--tiny`, for testing only.
13. The dialog scrolls if it gets taller than 90 % of the screen (1366x768 laptops).
