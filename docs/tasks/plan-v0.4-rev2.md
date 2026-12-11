# Task card: Plan v0.4 rev2 (click-through prototype, then the revised v0.4 build card)

Written by the Desk (3rd), 11 Dec 2026 14:44 IST, on Dickson's yes (11 Dec 2026 14:44 IST: "Fresh Plan chat").
Type: Plan. Size: medium. Model: Opus class, medium effort. Branch: `spec-v0.4-rev2` (push there; the Desk merges).
Owner: Dickson, a film editor who does not code, on Windows. Plain words. Decisions by pop-up, recommended first.

## Read first
CLAUDE.md and its list, docs/plan-v0.4.md, docs/tasks/build-v0.4.md (the approved v0.4 card), docs/tasks/build-v0.3.md
section 1.1 (style tokens), the v0.3 design https://claude.ai/artifact/78FpVNAAFhRiGoSGAZLKuR and the v0.4 design
https://claude.ai/artifact/WKSidgZbgLNSW8yTXWksMx. In code, search only: breakdown_tool/settings.py (wipe_style_choice,
direction), templates.py (pick_wipe_specs), app.py (GenerateDialog, SettingsDialog). Do not read the app's code whole.

## What Dickson found testing v0.3 on a real shot (11 Dec, his words summarised by the Desk)
Shot: an ant with a small cut; the director asked for a bigger cut; the asset is the bigger cut. The video renders and
the wipes show, but **what changed in the shot is not clear**.
1. At the end, after the breakdown: show a clear before/after (plate vs comp), then the **whole final video**. (v0.4
   already has a side-by-side finale, 5.2; make it clearer and check with him whether the full final comp is visibly there.)
2. **Every setting needs a picture**: a small thumbnail/animation showing what that choice gives, not only words.
3. **One-click presets** for the usual choices; the many settings are too hectic.
4. **Input (plate) and Output (final comp) boxes hold one file each**: make them compact. Assets keep their big list.
   Use the freed space for the settings buttons and a **small preview** (placeholder icons that stand for the video).
5. **Compressed quick preview** before the full render, so space is not wasted (decision below).
6. **Settings centralised and simplified**: one place, not two (the options window and the Settings window both set
   direction today).
7. **Wipe direction bug** (Desk reading): he picked "horizontal" + left-to-right and got top-to-bottom. In code,
   "horizontal" means the wipe *line* is horizontal (so it moves top to bottom), and "forward" means left-to-right *or*
   top-to-bottom depending on the style. Fix by naming choices by movement ("Left → Right", "Top → Bottom", ...),
   one place to set them, each with a picture. Dickson chose: fold into v0.4, no separate fix.

## Decisions already made by Dickson (11 Dec 2026 14:44 IST)
- One fresh Plan chat makes the prototype and then rewrites the v0.4 card.
- Compressed preview = **a separate preview file** (small H.264, about half size, fast to play). The real export is
  unchanged: comp still joined with `-c copy` and hash-verified. Only the preview file re-encodes the comp.
- Size and split of v0.4 (one release in checkpoints, or split window/render into v0.4/v0.5): **decide with Dickson by
  pop-up after he has clicked through the prototype.**
- Timeline tab (all shots of a project on a timeline, basic editing): **future, not v0.4.** Parked in build-plan "Later".

## The job
1. **Prototype first (no code, no spec yet):** one interactive artifact that behaves like dummy software: the main
   window with compact plate/comp boxes, the asset list, the settings panel with one-click presets and a picture for
   every choice, the small preview with placeholder icons that changes as choices change, the quick-preview step,
   then the full GENERATE. Every step clickable. Keep the v0.3 style tokens. Show the end of the video (before/after,
   then the full final) in the preview storyboard.
2. Walk Dickson through it; ask his choices by pop-up; revise until he says it is approved.
3. Then ask the size/split question (pop-up), and **rewrite `docs/tasks/build-v0.4.md`** (and v0.5 if split) so it
   holds: the new window, presets, thumbnails, preview file, direction fix, the clearer finale, plus what stays from
   the approved v0.4 card. Check targets worked out first, about three Dickson rows per checkpoint, the rollback,
   the sizes. Keep test 6.1 and the 11 Dec fixes (render.log, frame-count checks, dimmed before-side, glow line).
4. Rules that do not move: offline, final comp never re-encoded in the export, 24 fps, match codec/resolution, upscale
   only, 2D wipes, no text in the video except the optional label bar (Dickson, 10 Dec).

Decide nothing open: pop-ups. Changing the approved v0.4 card is allowed by this card on Dickson's yes above, but every
change of meaning is shown to him first.

## Done when
The prototype link is approved by Dickson, the rewritten card(s) are pushed on `spec-v0.4-rev2`, the readings you took
are listed in a numbered "Readings for the Desk" section at the end of the card, and you have messaged @parent.

## Report (filled in by the Plan chat)

### Rev2 chat (11 Dec 2026, 14:45 to 15:10 IST): prototype rounds 1 and 2, then handed over
Status: **prototype NOT yet approved; card NOT yet rewritten.** Dickson asked (15:10 IST) to continue in a new
chat, "Plan v0.4 rev3", on Fable at medium effort (this chat could not switch models). Same card, same branch.

Prototype (Design canvas, one interactive artboard): https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89
Source copy in the repo: `docs/design/v0.4-rev2-prototype/` (`canvas.json`, `Main.dc.html`). To edit it, read the
artifact first (it may have changed), then publish to the same url.

Decisions Dickson made by pop-up (11 Dec 2026, 14:50 to 15:05 IST):
1. All shot choices live on the **main window**; the options pop-up after GENERATE goes away; the Settings window keeps
   only rare fine-tune numbers, no duplicates (direction is no longer there).
2. **Four one-click presets:** Clean (as v0.3) · Clear change (difference flash + before/after) · Showcase (teaser,
   slide-in, before/after) · Quick (fast pacing, no extras). Changing anything by hand shows "Custom".
3. **Two buttons:** QUICK PREVIEW (half-size H.264 file, fast, kept next to the export as `..._preview.mp4`) and
   GENERATE (the real export).
4. **Wipe = Shape + Direction.** Shape: Random / Hard edge / Soft edge / Angled / Grading. Direction by movement:
   Random / Left → Right / Right → Left / Top → Bottom / Bottom → Top. "Vertical/horizontal" words disappear.
5. **Ending:** before/after split (plate left, comp right), the divider sweeps across and back, then slides away; then
   the full final comp plays untouched.
6. **Clear ending is ON by default** (the "Clear change" preset is the default). This breaks the old card's promise that
   defaults equal v0.3 (old test 6.1): the new card must say "the Clean preset gives v0.3's plan" instead.
7. **Every choice has a small looping picture** (plays on hover or when picked).
8. **Small preview = one video, one strip:** plays the whole breakdown once from the current choices, then stops on
   "Play again"; replays after any change; a 4-part strip (Plate · Your work · Before/after · Final comp) with a moving
   marker; one plain "Now:" line. (Replaced a changing stage list that confused him.)
9. **Stand-in pictures = a drawn ant** (plate: small cut, green-grey; comp: bigger cut, warmer grade), corner tags
   (PLATE, WIPE 2/4, COMP) in the preview only, never in the video.

Dickson's notes on round 2 (15:10 IST), for rev3 to do:
a. In the small preview the plate plays about 4 s; make it about 1 s in the preview so the time goes to "Your work,
   one by one", where every choice must be clearly visible. (Preview only; the real video's plate length is unchanged
   unless he says so: ask.)
b. Double-check every choice really shows in the preview (he thought Scale up did not show, then saw it did).
c. **No scroll bar** in the settings tile area (Style, Wipe, Movement & pace, Start & end, Extras): make the window
   bigger so everything fits in one space.
d. Review the grouping so a newcomer can use it right away; simplify where possible.
Then: get his approval by pop-up, ask the size/split question, rewrite `docs/tasks/build-v0.4.md` as this card says.

Readings so far (not heard from Dickson, for the Desk to confirm):
1. "Random" style in the prototype preview shows template D as "this time".
2. Preset values: Clean/Quick use Custom or Fast pacing; Clear change and Showcase use Normal pacing.
3. Before/after length 4.2 s; quick preview file named `<shot>_breakdown_v###_preview.mp4`, 960x540 H.264.
4. Angled wipes only go Left → Right or Right → Left in the pictures; Top/Bottom use a straight line.


### Rev3 chat (11 Dec 2026, 15:11 to 15:36 IST): prototype approved, card rewritten
Status: **done.** Prototype approved by Dickson by pop-up; `docs/tasks/build-v0.4.md` rewritten (no v0.5 card: no split).
Prototype (same link, round 3 + tidy pass): https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89 · source copy updated
in `docs/design/v0.4-rev2-prototype/`.

Decisions Dickson made by pop-up in this chat (11 Dec 2026):
10. Note a: the **real video's plate length stays as today**; only the small preview shortens it (about 1 s).
11. The small preview also shortens the **final comp to about 1.5 s** (preview only).
12. Notes c and d: **three tabs**: Style & speed · Wipe (shape, direction, movement) · Add-ons (five ON/OFF switches:
    comp teaser, difference flash, skip tiny, before | after ending, label bar).
13. The window must fit **1366x768 laptops with no scroll bar** (he chose this over my Full HD recommendation). So the
    small preview moved to its own right-hand column; the design is 1366 x 696.
14. His message after round 3: "tidy and alignment", "a better font". Done as a tidy pass (one type scale, matching
    file panels in the order 1 Plate, 2 Assets, 3 Final comp, even spacing). Then **"Approved"**.
15. Font in the real tool: **Inter, shipped inside** (not Segoe UI).
16. Size / split: **one v0.4 in three checkpoints** (1 the video, 2 the new window, 3 moving pictures and the small
    preview), each large. No v0.5 card.
17. The small preview and tile pictures in the real tool use the **drawn stand-in ant**, not the real shot's frames.

What was done for note b: every choice now shows in the small preview (each stand-in asset adds its own visible
thing; label bar, skip tiny, split screen, flicker, matte and angled right-to-left did not really show before).
Checked by opening the prototype and clicking the three tabs, the add-on switches, Split screen and the
quick-preview state: no overflow, no errors. Not re-opened after the tidy pass: the other styles, Fine-tune.
Inter itself could not load in that check (web fonts blocked there), so it was sized with spare room.

Not done / for the Desk:
- `docs/build-plan.md` still describes the old v0.4 ("all new choices off by default; with defaults the plan is
  identical to v0.3") and its design link; the Desk owns that file. New truth: Clear change is the default, the
  Clean preset equals v0.3, three checkpoints, design = the prototype link above.
- CLAUDE.md lists the 10 Dec interface design as approved; the v0.4 design is now the prototype link.
- Check targets were worked out from the formulas; the tool was not run here (its libraries are not installed in a Plan chat).

## Readings for the Desk
The full numbered list (19 points, 4 from rev2 and 15 from rev3) is section 9 of `docs/tasks/build-v0.4.md`. The ones
most worth a look: 5 (a preset also resets style, shape and direction to Random), 6 (a v0.3 user starts v0.4 on Clear
change), 8 (GENERATE right after a quick preview reuses its seed), 10 (checkpoint 1 is tested with two drop-a-folder
.bat files), 15 (file panels reordered to 1, 2, 3).
