# Build log

One dated line per session, newest last: date — which chat (and card) — what changed.

- 10 Dec 2026 — single chat (pre-Desk): brief read, four pop-up questions answered, interface designed as an artifact, Phase 1 built and tested on synthetic shots, pushed on `claude/great-babbage-49sell`.
- 10 Dec 2026 — troubleshooting chat: removed an ffmpeg option newer builds reject.
- 11 Dec 2026 — single chat: render.log, frame-count checks, visible wipes between near-identical layers, Settings button, README install guide.
- 10 Dec 2026 (late, UTC) — second Desk + Plan research v1 + Build v0.3 + Plan v0.4: research report, v0.3 window redesign, options dialog, matching.py (still assets wiped on their matching plate frame), offline wheels, handover ZIP, Desk check, v0.4 plan and build card.
- 11 Dec 2026 — Desk (original chat): the Desk method set up (board, handoff, chats, desk, task cards, build plan, open questions, recap).
- 11 Dec 2026 — Desk (3rd): tidy pass (closed Desks archived, Plan chats renamed to the scheme), board rewritten.
- 11 Dec 2026 — Desk (3rd): Dickson's v0.3 real-shot feedback routed to Plan v0.4 rev2 (prototype first); preview-file exception recorded; timeline parked.
- 11 Dec 2026 — Plan v0.4 rev2: click-through prototype (2 rounds, 9 decisions by pop-up), source in docs/design/v0.4-rev2-prototype/; handed to Plan v0.4 rev3 (Fable) on Dickson's ask.
- 11 Dec 2026 — Plan v0.4 rev3: prototype round 3 + tidy pass approved by Dickson (3 tabs, fits 1366x768, Inter); docs/tasks/build-v0.4.md rewritten as one v0.4 in three checkpoints.
- 11 Dec 2026 — Desk (3rd): v0.4 spec joined; presets keep wipe picks; Build v0.4 A (CP1) and B (CP2) started as two lanes.
- 11 Dec 2026 — Desk (3rd): v0.4 lanes A and B joined on build-v0.4-b (7348f3a); Desk re-run 111 pass / 2 skip, window 89/89; Dickson's 6 rows sent.
- 11 Dec 2026 — Build v0.4 B (Lane B): checkpoint 2 built on `build-v0.4-b`: new one-window UI under breakdown_tool/ui/, Inter bundled, Lane A first commit merged; 81 window checks pass; real preview/render tests wait for Lane A final.
- 11 Dec 2026 — Build v0.4 A (checkpoint 1): settings keys + migration + presets (first commit `ca1dab3`), wipe shape x direction, teaser / difference flash / before | after ending / skip tiny / slide and scale / grading / label bar, quick preview file, CLI `--preset --set --preview`, two test .bat files, pytest suite.
- 11 Dec 2026 18:10 IST: Plan v0.4 rev4: prototype rev4 approved (Bottle stand-in, Projects screen, no-stretch rules); build-v0.4 card CP3 rewritten, CP4 added, two lanes C/D; dim/desaturate removed; FFmpeg in ZIP; 14-click install.
- 11 Dec 2026 — Build v0.4 C (Lane C): checkpoint 3 on `build-v0.4-c`: Bottle stand-in, moving tiles, playing small preview, 16:9 no-stretch, small-screen choice, dim removed, FFmpeg-in-ZIP script (tested with dummy exes), README/run_windows.bat; 136 pytest, 89 + 149 window checks pass.
- 11 Dec 2026 18:25 IST: Build v0.4 D (Lane D): checkpoint 4 (Projects screen) built on `build-v0.4-d`: known_projects, projects_screen, project_card, new_project, stacked page + ‹ Projects; 12 pytest + 17 window checks pass; waits for Lane C's final for the full 1-4 check.
- 11 Dec 2026 — Build v0.4 D (Lane D): merged Lane C's final (`fa7ea8c`), re-applied the Projects page on C's split window files; pytest 148/2 skipped, window 89, projects 17, cp3 145 + 4 that expect the old start page (one-line fix in C's check).
- 11 Dec 2026 — Build v0.4 D (Lane D): one line added to tools/check_cp3.py (Desk allowed it) to open the shot page; check_cp3 149/0 at 100 % and 1.5x, window 89, projects 17, pytest 148 + 2 skipped.
- 11 Dec 2026 — Build v0.4 D (Lane D): build_handover_zip.py gets --ffmpeg-source (Desk allowed; gyan.dev refuses the cloud, BtbN build to be used); dummy-exe test added.
- 11 Dec 2026 — Build v0.4 D (Lane D): build_handover_zip.py deflates .exe files (only .whl stored); test added.
- 11 Dec 2026 — Build v0.4 D (Lane D): fixed the Projects screen's still worker being dropped while running (QThread abort); test added; check_projects 10 runs, 0 aborts.
- 11 Dec 2026 — Desk (3rd): v0.4 CP3 (C) + CP4 (D) joined, Projects crash fixed, final re-run green; ZIP 280 MB with FFmpeg sent to Dickson. Plan v0.5 done.
- 11 Dec 2026 19:01 IST: Plan v0.5: measured every render stage on v0.4-d (720p/1080p/4K, ProRes/H.264, preview/export; `docs/v0.5-measurements.md`), 5 decisions by pop-up, wrote `docs/tasks/build-v0.5.md` (2 checkpoints / lanes). No app code.
- 11 Dec 2026 — Desk (3rd): Dickson tested v0.4 on Windows (all rows ticked); v0.4 merged into main.
- 11 Dec 2026 — Desk (3rd): v0.5 A CP1 reported, rulings sent; app icon assets added; Desk renewed (4th).
- 11 Dec 2026 — Desk (4th): took over; tidy pass, 3rd Desk archived, v0.5 lanes A and B now report to the 4th Desk.
- 12 Dec 2026 — Desk (4th): v0.5 speed failed twice on Dickson's PC (Windows FFmpeg select read = 0 frames; v0.4 has it too); Dickson: ship v0.5 without speed; speed = v0.6.
- 12 Dec 2026 — Desk (4th): v0.5 ship (icon, About, drag) built on v0.4 and Desk-checked; Dickson: drag fails on Windows, buttons cut off; fix round after his test; Desk renewed (5th).
- 12 Dec 2026 00:44 IST: the 5th Desk took over; tidy pass (4th Desk archived, Build v0.5 A and B re-pointed). Waiting on Dickson's test ZIP 3 rows.
- 12 Dec 2026 02:03 IST: Plan v0.5 UI started (button-like steps, Settings menu, About folded); goes into the v0.5 fix round.
- 12 Dec 2026 02:22 IST: Plan v0.5 UI: design page (steps, Settings menu, About fold, Assets buttons), Dickson picked A / recommended x3; spec U1-U4 + rows R1-R3 on `docs/tasks/plan-v0.5-ui.md`.
- 12 Dec 2026 02:19 IST: Desk joined spec-v0.5-ui (eddd704) into the working branch; U5 release notes accepted; how-to note placed in about-dickson.md.
- 12 Dec 2026 02:31 IST: Plan v0.5 UI: Dickson changed the Assets buttons to option B (one row: Add… / A–Z order / Open folder); U4 and R3 rewritten, measured 235 of ~266 px.
- 12 Dec 2026 02:33 IST: Plan v0.5 UI: Dickson asked for the crowded left-panel project box; option B (folder name, full path on hover) -> U6, row R4.
- 12 Dec 2026 02:35 IST: Dickson: save-or-discard pop-up on close, only when unsaved -> v0.5 fix round item (d).
- 12 Dec 2026 02:37 IST: Fix round 1 for v0.5 ship written (drag, U1-U6, release notes, close pop-up) and sent to Build v0.5 B.
