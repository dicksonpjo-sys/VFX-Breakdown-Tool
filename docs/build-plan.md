# Build plan

Started 11 Dec 2026. Once Dickson approves the release list, it changes only with their yes.

## Shipped

- Nothing merged to main yet. v0.1 (Phase 1) and v0.3 are built and pushed on branch `claude/great-babbage-49sell`, awaiting Dickson's and the artist's tests and the merge.

## Where we are

- [x] v0.1 — Phase 1, built 10 Dec 2026, on Dickson's PC
- [x] v0.3 — interface redesign, options window before each render, offline wheels, handover ZIP; built and Desk-checked 10 Dec 2026; not merged
- [x] v0.4 — one window for every choice: presets (Clear change default; Clean = v0.3), wipes named by movement, before/after ending, quick preview file, moving pictures; 3 checkpoints, CP1 and CP2 in two lanes
- [ ] v0.5 (ship) — app icon, About section in Settings, drag-to-reorder assets, check_ffmpeg.bat; no speed code (Dickson, 12 Dec 2026 00:3x IST). Card `docs/tasks/build-v0.5-ship.md`.
- [ ] v0.5.1 or v0.6 — Assets panel: the three bottom buttons (Add files / Reset to name order / Open folder) are cut off at Dickson's window width (seen 12 Dec 2026; he chose to merge v0.5 first).
- [ ] v0.6 — speed (CPU chunks, GPU encoders, Fine-tune Speed; built on `build-v0.5-b` 1cac414, parked: comp verify reads 0 frames on Dickson's Windows FFmpeg, v0.4 has the same latent fault; needs his `ffmpeg_check.txt` first). Card `docs/tasks/build-v0.5.md`.
- [ ] v0.5 (old plan) — parked ideas from the research (dissolve, end hold and loop, asset order, motion-aware freeze, picture-in-picture, card stack)
- [ ] Phase 3 — smart asset placement and frame selection, full-frame fallback

## How a release works

1. If the release has screens or rules to settle, the Plan chat works them out first and Dickson
   approves them on their computer.
2. The Build chat builds that release on its own branch and runs the project's checks.
3. Dickson tests through the branch's preview and tells the Desk. Fixes, then the Desk merges.
4. Anything live (a hosted database, settings, secrets) is done only after asking Dickson.
5. One release at a time. New ideas during a release are parked under "Later" in this file.
6. A large release is built in checkpoints. The Build chat stops at each one, pushes, and Dickson
   tests before the next begins.
7. When a release ships, add it to "Shipped" above.

Sizes are token cost for the Build chat: small, medium, large. No calendar dates are promised.

## Releases

### Release 1 — Phase 1, the working tool   · size: large (built)
- Projects, shots and file versions; three drop cards; GENERATE; settings panel.
- Templates A to G; one 2D wipe per asset; upscale-only fitting; export matching the comp.
- Final comp joined untouched and hash-verified; render.log for troubleshooting.
- Windows launcher (`run_windows.bat`) and exe recipe (`build_exe.bat`).
- **Done when:** Dickson drops his plate, assets and comp, presses GENERATE, sees "Final comp untouched, verified", and the video shows plate, visible wipes, morph, comp.

### v0.3 — interface and handover   · size: large (built)
- Card: `docs/tasks/build-v0.3.md`. Approved design: https://claude.ai/artifact/78FpVNAAFhRiGoSGAZLKuR
- **Done when:** the artist installs from the ZIP on a fresh Windows PC and renders a shot; Dickson sees the new window and a verified breakdown.

### v0.4 — breakdown choices before each shot   · size: large
- Card: `docs/tasks/build-v0.4.md` (rewritten 11 Dec by Plan v0.4 rev3). History: `docs/tasks/plan-v0.4-rev2.md`, `docs/plan-v0.4.md`.
  Design (approved prototype, 11 Dec): https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89
- **Done when:** the card's section 6 tests pass and Dickson's rows (to be written by the Desk from the card) pass on his computer.
- **Shipped 11 Dec 2026 20:42 IST:** 4 checkpoints (video, window, moving pictures + install, Projects screen), Desk-checked, tested by
  Dickson on Windows (4/4 rows), merged into main.

### v0.5 — speed (Dickson, 11 Dec 2026 18:46 IST: "generate the preview and the final render as fast as possible", "use 60 to 70% of system resources")   · size: medium-large, not yet planned
- Measure first: time each stage of a real render (drawing frames, encoding, joining).
- Draw breakdown frames on several CPU cores at once, capped at about 65 % of the cores (a setting); keep the PC usable.
- GPU encoding where the codec allows it: NVIDIA NVENC, Intel QuickSync, AMD AMF, auto-detected, CPU fallback.
  Helps the quick preview (H.264) and H.264/H.265 finals; ProRes finals stay CPU (no GPU ProRes encoder on Windows).
- GPU decoding of plate and assets where available. GPU drawing of the wipes only if the above is not enough
  (would need a new dependency: ask Dickson).
- Rules unchanged: offline, final comp copied untouched and hash-verified, codec/resolution from the comp.
- Dickson does not know his or the artist's GPU, and comps are mixed (ProRes, H.264/H.265, EXR?): auto-detect, all cases.

### Phase 2 of the brief (now folded into v0.4 and later)   · size: medium
- Re-roll button (new random look, same files) and template lock in the window, as on artboard 2 of the design.
- Zoom in or out during a wipe; speed variation; simple outline reveal.
- Grading wipes toward the comp: grain, noise, chromatic aberration, matched from the comp.
- Reel rule across shots: never the same template twice in a row (already in the engine; expose in the window).
- **Done when:** two runs of one shot look different, a locked template is obeyed, and the morph into the comp no longer shows a visible colour jump.

### Release 3 — Phase 3, intelligence   · size: large
- Detect roughly where each asset sits in the comp; place it, or reveal full-frame when not confident.
- Pick the frame where each asset is clearest; artist slider to override.
- Detect assets that come from the AI department (smaller than the plate) and upscale them (already done for size; add the UI note).
- Local models only; must run offline.
- **Done when:** on three real shots, placed assets land correctly or fall back, and no wrong placement appears.

## Later (parked ideas, not promised)

- Batch mode: one parent folder with many shots, one video per shot plus a joined reel.
- macOS and Linux launchers.
- Audio carried from the comp into the breakdown.
- Timeline tab (Dickson, 11 Dec): every shot of a project laid on a timeline, seen all at once, with basic editing.
