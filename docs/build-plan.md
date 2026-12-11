# Build plan

Started 11 Dec 2026. Once Dickson approves the release list, it changes only with their yes.

## Shipped

- Nothing merged to main yet. Release 1 (Phase 1) is built and pushed on branch `claude/great-babbage-49sell`, awaiting Dickson's test and the merge.

## Where we are

- [x] Release 1 — Phase 1, built (10 Dec 2026), on Dickson's PC, first test in progress
- [ ] Release 2 — Phase 2: random variations, grading wipes, Re-roll, template lock
- [ ] Release 3 — Phase 3: smart asset placement and frame selection, full-frame fallback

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

### Release 2 — Phase 2, variety and control   · size: medium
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
