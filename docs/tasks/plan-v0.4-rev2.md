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
(empty)
