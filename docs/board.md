# Board — now

Written by the Desk only, rewritten every session. Last written 12 Dec 2026 03:06 IST.

## Your next step

**Test v0.5 test ZIP 4** (sent in the Desk chat, 03:06 IST): unzip over your install, run `run_windows.bat`, do rows 1-6,
tell the Desk what worked. Then (any time) `check_ffmpeg.bat` -> send `ffmpeg_check.txt`.

For the next Desk:
- 12 Dec 2026 03:06 IST: **Fix round 1 = `build-v0.5-ship` 9bbb372** (B). Desk re-run on a clean worktree: pytest 166/2,
  window 89/89, cp3 149/149 at 1.0 and 1.25, check_ui_round1 48/48 at 1.0 and 1.25, check_projects 10/10, CLI A-G
  identical, section-0 diff empty; screenshot of the window and the Settings menu looked at (match the picks) = B's report.
  B's deviations: drag cause **not reproduced** (Windows message, likely OLE drag); B replaced the OS drag with plain
  mouse reorder inside the panel; Dickson asked by B's pop-up: **asset order waits for Save** (Project.dirty).
  Test ZIP 4 `dist/VFX_Breakdown_Tool_v0.5_test4.zip` (1.55 MB, 67 files; unzipped copy renders D identical) sent with
  rows 1-6. Next: his rows -> pop-up checklist -> merge question (main) -> archive Plan v0.5 UI.
- 12 Dec 2026 02:38 IST: Dickson: ZIP 3 **rows 1 (icon) and 2 (About) pass**; row 4 (`check_ffmpeg.bat`) tomorrow. Item (e)
  of the fix round = nothing to add. v0.6 still waits for his `ffmpeg_check.txt`.
- 12 Dec 2026 02:37 IST: Dickson (pop-up): **start the fix round now**, his ZIP 3 rows 1, 2, 4 added later as item (e).
  Fix round 1 written on `docs/tasks/build-v0.5-ship.md` section 5 ((a) drag, (b) U1-U6, (c) release notes, (d) close
  pop-up) and sent to Build v0.5 B. Then: Desk re-run, test ZIP 4 with rows 1-3, R1-R4, row 5.
- 12 Dec 2026 02:35 IST: Dickson asked for a save-or-discard pop-up when the tool closes. Pop-up: **ask only if unsaved**
  (clicks keep saving at once as today; on close, if the project has changes not yet saved by Save project, or a render
  is running, ask Save / Don't save / Cancel; nothing unsaved = close at once). Goes into the v0.5 fix round as item
  **(d)**; Build B first lists what Project.save writes that is not autosaved, and tests all three buttons offscreen.
- 12 Dec 2026 02:19 IST: **Plan v0.5 UI done** (`spec-v0.5-ui` eddd704, joined into the working branch). Design page
  https://claude.ai/artifact/UKQf86EiKZes6QpaVC5yH4. Dickson's picks: steps Option A (amber 1/2 boxes + segmented bar),
  Settings menu = Fine-tune + small-screen choice + About (About leaves the tabs, own window), About fold row, Assets
  buttons in one row with short words "Add…" / "A–Z order" / "Open folder" (his change 02:30 IST); **U6 project box** (left panel: "Saved in <folder>", full path as tooltip; his pick 02:33 IST) + row R4 (8559c91). Spec U1-U4 + rows R1-R3 in `docs/tasks/plan-v0.5-ui.md`; **U5 (release notes) accepted by the
  Desk**. How-to note placed in `docs/about-dickson.md`. Fix round for B = drag (a) + U1-U6 (U4 replaces (b)) + his ZIP 3
  rows. Plan chat idle; offer to archive at the v0.5 merge.
- 12 Dec 2026 02:03 IST: Dickson asked: the Step 1 / Step 2 headings look like plain text (make them button-like), a
  Settings menu next to File, About shows only the 3 latest updates (rest folded), plus UI/UX research and how he can
  ask for small look changes. Pop-ups: **these go into the v0.5 fix round** (one test ZIP 4, so the fix round waits for
  the plan); **Settings contents: the Plan chat proposes**. Card `docs/tasks/plan-v0.5-ui.md`, started
  `VFX Breakdown Tool · Plan v0.5 UI` (session_01SRrqnTitY5TN24jHG72oTj, Opus medium, `spec-v0.5-ui` 659bc6c). When it
  reports: copy its "UI items" into the ship card's fix round with the drag fix, cut-off buttons and his ZIP 3 rows.
- 12 Dec 2026 00:44 IST: the 5th Desk (session_01SRrqnSwcVcnL6tjTPnettw) took over. Tidy pass: archived the 4th Desk (work
  pushed, f6c4802); told Build v0.5 A and B to report to this session from now on (A: stay parked; B: wait for the fix
  round). Branches unchanged since the handover (ship 44df4d2, b 1cac414, a 0d751df). Handover items 1-6 below still stand.
- 12 Dec 2026 00:43 IST: **HANDOVER from the 4th Desk (244k tokens, over the 150k setting).** State:
  1. **v0.5 ship** = `build-v0.5-ship` 44df4d2 (B), Desk-checked (see 00:5x note below), test ZIP 3 on Dickson's PC (window
     shows v0.5). **Dickson's test so far:** row 3 **FAILED: "Unable to move the files in the assets"** (real mouse drag on
     Windows; B's test used a synthetic drop event, so the drag start/mime path on Windows is unproven). Row "buttons cut
     off" parked by him. He is testing rows 1, 2 and 4 now and wants **everything fixed together** afterwards.
  2. Next: when he reports, write ONE fix round on `docs/tasks/build-v0.5-ship.md` for Build v0.5 B (session_01SRrqnU7KQtTsFm9BhbzQnz):
     (a) drag works with a real mouse on Windows (QDrag from the row on mouseMove past the threshold; check the
     row's mousePressEvent/mouseMoveEvent, the panel's dragEnterEvent/dragMoveEvent accept, and that the list widget does
     not swallow the press; add a Windows-independent test that drives QTest mouse events, not a synthetic QDropEvent),
     (b) the three Assets buttons fit at his window width, (c) anything else he reports. Then Desk re-run (kit as in the
     00:5x note; section-0 diff must stay 0), test ZIP 4, his rows again, pop-up checklist, merge question for main.
  3. Build v0.5 A (session_01SRrqnQq4YTDgWHfHRToVi5) is idle with v0.6 material (`build-v0.5-a` 0d751df, merged in
     `build-v0.5-b` 1cac414). Do not archive A or B (unmerged work) without Dickson's yes.
  4. **v0.6 (speed) starts only after his `ffmpeg_check.txt`** is read: it answers whether the Windows FFmpeg select read
     is empty (known) and whether a piped encode is off by one frame (Lane A's hypothesis, card 3b). v0.4/v0.5 verify
     also fails silently on his PC; the comp itself is copied untouched. ProRes default (aw vs ks -bits_per_mb) still open.
  5. Shipping ZIP (complete, with FFmpeg) is rebuilt with `tools/build_handover_zip.py --ffmpeg-dir ... --ffmpeg-source ...`
     (BtbN build; see the 21:02 note). Tool-only test ZIPs: the Desk builds them by hand (code, fonts, assets, bats; 1.5 MB).
  6. Tell both build chats the new Desk's session id first thing.
- 12 Dec 2026 00:42 IST: Dickson installed test ZIP 3 (window shows v0.5). Screenshot shows the Assets panel's three bottom buttons cut off at his window width (new "Reset to name order" button). Pop-up: fix **later** (merge v0.5 as is) -> parked for the next version. He asked where Settings is: the About is the last tab of the SHOT SETTINGS column.
- 12 Dec 2026 00:34 IST: **v0.5 ship = `build-v0.5-ship` 44df4d2** (B; from main). Desk full re-run on a clean worktree: section-0 render files
  byte-identical to main (diff 0 lines; no parallel/accel/speed_test), pytest 165/2, window 89/89, cp3 149/149 at 1.0 and
  1.25, check_projects 17/17 x10, CLI A-G identical, check_ffmpeg.py 5/5 MATCHES + comp at position 24, About looked at.
  = B's report. Test ZIP 3 `dist/VFX_Breakdown_Tool_v0.5_test3.zip` (1.5 MB, 67 files) sent with rows 1-4 of the ship card.
  Next: Dickson's rows -> pop-up checklist -> merge question (main). Then v0.6 only after his ffmpeg_check.txt.
- 12 Dec 2026 00:15 IST: **Test ZIP 2 failed too** (Old 26.1 s, New 39.7 s). render.log with DIAG: v0.4's `select` read returns 0 frames on
  Dickson's Windows BtbN FFmpeg; seek and all-frames read 72 but do not match the comp. So **v0.4 on his PC also fails the
  verify silently** (same single read); comp itself is copied untouched. **Dickson's decision (pop-up):** ship v0.5 = v0.4 +
  icon + About + drag-to-reorder, no speed/GPU code; speed parked as v0.6 (`build-v0.5-b` 1cac414 is its base); one-run
  `check_ffmpeg.bat` included in the ZIP, Dickson sends `ffmpeg_check.txt` before any v0.6 work. Card
  `docs/tasks/build-v0.5-ship.md` -> Build v0.5 B (same chat; it wrote 4.9-4.11), branch `build-v0.5-ship` from main.
  He said "I don't want to keep troubleshooting like this" and "Make no mistakes": no v0.6 build without his diagnostic.
- 11 Dec 2026 22:11 IST: B merged A's fix: 1cac414. Desk re-run: pytest 204/2, window 89/89, CLI A/D/G identical (= B). Test ZIP 2 `dist/VFX_Breakdown_Tool_v0.5_test2.zip` sent; Dickson to rerun speed_test (row 1.1), send render.log if not clean.
- 11 Dec 2026 21:56 IST: A fix 0d751df: could NOT reproduce (BtbN linux64 master and apt 6.1.1 both give 72/72); tail read 3 ways, 0 frames = "could not verify" (no fallback), HASH/DIAG lines in render.log. Merge into B conflicts in render.py -> sent to B to merge + full check. Then Desk re-run, new test ZIP; Dickson runs speed_test and sends render.log if it still says could not verify.
- 11 Dec 2026 21:48 IST: **Dickson row 1.1 FAILED on Windows**: Old 19.8 s, New 32.1 s, "Something did not check out". render.log: comp verify
  reads **0 output-tail hashes** on both plain and fast paths (BtbN ffmpeg, path with spaces); the fast path itself drew in
  7.2 s vs 17.9 s but then fell back to plain. Fix round sent to Lane A (verify with BtbN build, never report 0 hashes as a
  plain mismatch, log stderr). Then B merges A's fix, Desk re-runs, new test ZIP. Rows 1.2-2.6 paused.
- 11 Dec 2026 21:39 IST: B fix ecbe537 (ZIP recipe adds speed_test.bat + tools/speed_test.py; Desk re-ran its 12 tests: pass). v0.5 final = ecbe537 (code unchanged from the tested ZIP).
- 11 Dec 2026 21:39 IST: B final da20482 (merged A 8f43e20 + working 59c3f6c; 4.9 icon, 4.10 About, 4.11 reorder; __version__ 0.5 accepted).
  Desk full re-run on a clean worktree: pytest 202/2, window 89/89, cp3 149/149 at 1.0 and 1.25, CLI A-G identical = B's
  report. About tab and drag looked at offscreen: fine. Tool-only test ZIP `dist/VFX_Breakdown_Tool_v0.5_test.zip` (1.6 MB,
  71 files, incl. speed_test.bat; unzipped copy renders, comp identical) sent to Dickson with rows 1.1-1.3, 2.1-2.6.
  Fix round to B: shipping ZIP recipe lacks speed_test.bat + tools/speed_test.py. Waiting: Dickson's rows, then checklist,
  ProRes pop-up, merge question.
- 11 Dec 2026 21:11 IST: Dickson asked for drag-to-reorder in the assets panel. Pop-ups: list order = video reveal order, always (random
  shuffle goes; reveal order changes from v0.4 by his word), saved per shot, Lane B in v0.5 -> card item 4.11, row 2.6.
- 11 Dec 2026 21:07 IST: A final 8f43e20 (every row faster than v0.4; numbers in card section 11 addendum). B told to go (merge A, then the
  working branch at ee8d472). **ProRes choice open**: Dickson skipped the pop-up (aw fastest but ~1.7x bigger files on
  grain / ks -bits_per_mb 1500 / ks as v0.4); default stays aw; ask again with the v0.5 review. Dickson asked for an
  **About section in Settings** (developer card, release notes); pop-up: Lane B adds it in v0.5 -> card item 4.10, row 2.5.
- 11 Dec 2026 21:03 IST: the 4th Desk (`VFX Breakdown Tool · Desk`, session_01SRrqnSe7HAbzEAyxNNjqVh) took over. Tidy pass: archived the
  3rd Desk (all its work pushed, a1b27ce); told Build v0.5 A and B to report to this session from now on (A: 20:42 rulings
  restated, send numbers, Desk picks; B: wait for A's final). A last at ca73522 (WIP), B last at 35d2874. Open items
  1-5 of the handover below still stand.
- 11 Dec 2026 21:02 IST: **HANDOVER from the 3rd Desk (457k tokens, over the 150k setting).** Open work:
  1. **v0.5 Lane A** (`VFX Breakdown Tool · Build v0.5 A`, session_01SRrqnQq4YTDgWHfHRToVi5, `build-v0.5-a`, last ca73522
     WIP): doing the Desk rulings of 20:42 IST (never slower than v0.4: workers=C for x264/x265, single piece for previews
     and short plans; measure prores_ks-in-chunks vs prores_aw at higher quality on noisy + clean, 1080p + 4K; **the Desk
     picks** — if it is a real speed/quality trade-off, ask Dickson by pop-up; previews accepted if faster than v0.4).
  2. **v0.5 Lane B** (`· Build v0.5 B`, session_01SRrqnU7KQtTsFm9BhbzQnz, `build-v0.5-b`, last 35d2874): waits for A's
     final; then merges A, merges the working branch (3252bc9: app icon assets + card 4.9), wires accel into render,
     icon everywhere (window, taskbar, desktop shortcut incl. existing one, spec, ZIP), full check 5.1-5.6.
     B's caveat: app-start GPU probe runs one black frame even with the fast switch off (detection only); Dickson not asked.
  3. Then: Desk full re-run of B's final; build a **tool-only test ZIP** (rule in desk.md; libraries unchanged since
     v0.3, so Dickson's install works) and send it with the card's Dickson rows (section 6, incl. 2.4 icon) and
     `speed_test.bat`; pop-up checklist; merge question for main.
  4. v0.4 shipping ZIP (complete, 280 MB) is NOT in the repo: rebuild with `tools/build_handover_zip.py --ffmpeg-dir <dir>
     --ffmpeg-source "BtbN FFmpeg-Builds, ffmpeg-master-latest-win64-gpl (GPL, with libx264): https://github.com/BtbN/FFmpeg-Builds/releases"`;
     FFmpeg from https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip
     (gyan.dev answers 503 from the cloud). Linux re-runs need `apt-get install libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1`.
  5. Parked: timeline tab, batch mode, Phase 2 and 3 (build-plan "Later"); open questions: Nuke alpha, EXR comps, GPU model.
- 11 Dec 2026 20:44 IST: v0.5 A reported CP1 (9db9575): same picture 0 diffs, v0.4 kit green; 1080p ProRes 25.3->9.8 s, 4K ProRes
  82.7->37.0 s, but 1080p H.264 15.0->16.2 s (slower) and prores_aw 43 dB on noisy clip (target 48). Desk rulings sent:
  never slower than v0.4 (workers=C for x264/x265, single path when chunking won't win); measure prores_ks-in-chunks vs
  prores_aw at higher quality, Desk decides; preview targets relaxed to "faster than v0.4"; A's 3 deviations accepted.
- 11 Dec 2026 20:43 IST: main = 432a19b (v0.4 merged). Archived Build v0.4 A-D, Plan v0.4 rev4, Plan v0.5 (Dickson's yes in the merge pop-up).
- 11 Dec 2026 20:42 IST: Dickson tested v0.4 tool-only ZIP on Windows: rows 1-6 all ticked. Merge into main = yes. v0.4 merged to main.
- 11 Dec 2026 20:02 IST: Dickson asked for a tool-only test ZIP (sent, 0.9 MB; rule in desk.md). Then "can u give v0.5" = yes to build
  (large). Desk reviewed `build-v0.5.md` (2c6585c), confirmed readings 1-13, joined `spec-v0.5`, started Build v0.5 A
  (CPU speed, `build-v0.5-a`) and B (GPU + window, `build-v0.5-b`), Sonnet, base = working branch. Risk noted to Dickson:
  v0.4 not yet tested by him on Windows; v0.5 builds on it.
- 11 Dec 2026 19:11 IST: D fix 729f0ff (StillWorker kept alive until done; Desk 10/10 clean). Desk final re-run on 729f0ff: pytest
  150/2, window 89/89, cp3 149/149 at 1.0 and 1.5, CLI A-G identical. ZIP rebuilt at 729f0ff (280.2 MB, BtbN FFmpeg)
  in `dist/` (not committed), sent to Dickson with 6 rows. build-v0.4-d joined into the working branch. Plan v0.5
  done (2c6585c on `spec-v0.5`; 13 readings in build-v0.5.md section 10, not yet Desk-reviewed).
- 11 Dec 2026 18:59 IST: D final 9ac9e86 -> +`--ffmpeg-source` 50fec65 -> exe deflated 6a44da5. Desk full re-run on 9ac9e86: pytest
  148/2, window 89/89, cp3 149/149 at 1.0 and 1.5, CLI A-G all verified identical; **check_projects flaky: 2 of 6 runs
  abort (QThread destroyed while running; projects_screen.py ~147 replaces StillWorker without wait)** -> sent to D,
  must be 10/10 before shipping. ZIP built at 6a44da5 with BtbN FFmpeg: 280.2 MB, 68 files, unpacks, ffmpeg.exe sha256
  40b300db…, CLI export verified + preview from the unzipped folder (Linux ffmpeg). Rebuild the ZIP after D's fix.
- 11 Dec 2026 18:48 IST: C reported CP3 final fa7ea8c; Desk re-run 136/2, window 89/89, cp3 149/149 (match). D joined C at 476d0b5:
  148/2, window 89, projects 17, cp3 145/4 (4 = test expects shot page, CP4 opens on Projects; Desk let D fix
  tools/check_cp3.py, and add `--ffmpeg-source` to build_handover_zip.py). gyan.dev refuses this cloud (503): FFmpeg
  for the ZIP = BtbN ffmpeg-master-latest-win64-gpl (exes ~173 MB each, ZIP ~300 MB), downloaded to the Desk scratchpad.
  Dickson asked for GPU speed: v0.5 "speed" added to build-plan; Plan v0.5 started in parallel (`docs/tasks/plan-v0.5.md`,
  branch `spec-v0.5`).
- 11 Dec 2026 18:12 IST: Dickson watched the 3 CP1 videos: "All good I checked good to go". CP1 seen by him; real-shot test with the final v0.4 ZIP.
- 11 Dec 2026 18:11 IST: rev4 reported (2a2e1f1): prototype rev4 approved 17:53 IST, Bottle stand-in, CP3 rewritten, CP4 added,
  lanes C/D. Desk checked the card, joined `spec-v0.4-rev4` into the working branch. Dickson by pop-up: two lanes =
  yes (reading 30), start CP3 + CP4 now = yes. Started Build v0.4 C (`build-v0.4-c`) and D (`build-v0.4-d`), Sonnet.
  He asked for a link to the 3 CP1 videos.
- 11 Dec 2026 17:38 IST: Dickson cannot prepare a shot to test (no real shot folder; "ANT" was only the prototype). Desk rendered
  the CP1 rows on the synthetic test shot and sent 3 preview videos (clear, ltr, ttb; export verified identical).
  New asks -> `docs/tasks/plan-v0.4-rev4.md`, chat `Plan v0.4 rev4` (branch `spec-v0.4-rev4`): new stand-in concept
  (ant rejected), built-in moving previews for every choice, no stretch + multi-monitor, dim removed, FFmpeg in ZIP,
  Python = direct link https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe (he chose link, not bundle),
  fewest clicks to install, welcome screen + project dashboard = **CP4 in v0.4**. Lanes A+B (7348f3a) merged into the
  working branch (not main). CP1/CP2 rows to be redone in easier form by rev4's card.
- 11 Dec 2026 17:14 IST: Dickson's asks for **checkpoint 3** (add to `build-v0.4.md` CP3 when its Build chat starts; card lives on
  `build-v0.4-b`): (1) **remove the dim/desaturate "before" side entirely** ("Remove it entirely. Don't change any color
  in between"): drop `before_dim`/`before_saturation` from the video and the Fine-tune rows; no colour change anywhere;
  this reverses an 11 Dec fix, by his word. (2) **pack ffmpeg.exe + ffprobe.exe (with licence) inside the v0.4 ZIP**
  so nothing is copied by hand (pop-up "Yes, pack FFmpeg inside"). He has NOT yet done the CP1/CP2 rows (unsure how);
  CP3 waits until he has tested the window (pop-up "Wait until I test the window").
- 11 Dec 2026 16:34 IST: lanes joined. A fix 17d27b7 (skip tiny measured at full size; Desk reproduced the crash and verified the
  fix). B final 7348f3a (merged A final): Desk full re-run on a clean worktree = pytest 111 passed / 2 skipped,
  check_window 89/89 (needs apt libegl1 etc.), same as B's report. B fixed: GENERATE after a preview restores the
  last-style state so the seed gives the same plan. Review step 1 sent to Dickson (link + 6 rows, CP1 + CP2). Next:
  he says done -> pop-up checklist of the 6 rows -> then start CP3 (fresh Build chat) on his yes. No merge to main
  before CP3 (card).
- 11 Dec 2026 16:12 IST: Build v0.4 A reported CP1 final at 192fb11. Desk re-run on a clean worktree: 110 passed, 2 skipped (angled
  up/down = straight line, reading 4), same as A's report; frames ltr/ttb/before-after looked at, correct. Desk told B to
  merge A final, wire real preview + GENERATE + history.json (5.10, left by A), run full check. Waiting on B.
- 11 Dec 2026 15:56 IST: on Dickson's ask, archived the 5 finished chats (Plan v0.4, research v1, rev2, rev3, Windows troubleshooting). Open: Desk, Build v0.4 A, Build v0.4 B.
- 11 Dec 2026 15:54 IST: Build v0.4 B reported CP2 at 3dac16c (`build-v0.4-b`, merged A's ca1dab3): 81 window checks, 25 of A's tests,
  A-G identical, 9 screenshots (Desk looked at v04_main_look: matches the prototype). QUICK PREVIEW is a stub and
  GENERATE is still v0.3's renderer until A's final is merged into B. When A reports: message B to merge
  `origin/build-v0.4-a` and run its full check, then the Desk re-run, then Dickson's 6 rows.
- 11 Dec 2026 15:38 IST: rev3 reported (78367ea): prototype approved, `build-v0.4.md` rewritten, one v0.4 in 3 checkpoints. Desk checked
  the card and joined `spec-v0.4-rev2` into the working branch (5c7bbca). Dickson by pop-up: panel order Plate, Assets,
  Final comp (reading 15 confirmed); **presets keep Style/Shape/Direction** (reading 5 changed, card 2.2 now seven
  keys); readings 1-4, 6-19 confirmed; start checkpoint 1 = yes; **two lanes** = yes (card 6.0). Started Build v0.4 A
  (CP1, `build-v0.4-a`) and Build v0.4 B (CP2, `build-v0.4-b`), both Sonnet. A joins first; B merges A then runs its
  full check; CP3 after both, fresh chat. build-plan v0.4 entry and CLAUDE.md design link updated.
- 11 Dec 2026 15:11 IST: Plan v0.4 rev2 handed over at a29fdd6 (`spec-v0.4-rev2`): prototype rounds 1-2, 9 decisions in the card's
  Report, not yet approved, build card not rewritten. On Dickson's ask it started `Plan v0.4 rev3` (Fable, medium;
  Dickson's own choice of model), same card and branch. Desk told rev3 to report to the Desk directly. Desk-confirm
  readings 1-4 in the card when rev3 reports. Note: default preset is now "Clear change", so test 6.1 becomes
  "Clean preset = v0.3's plan".
- 11 Dec 2026 14:45 IST: Dickson tested v0.3 on a real shot (ant cut made bigger): wipes show, but what changed is not clear. Asks:
  before/after + full final at the end, a picture per setting, one-click presets, compact plate/comp boxes, a small
  preview, a compressed preview file, settings in one place; wipe direction wrong (naming: "horizontal" = horizontal
  line moving top to bottom). Decisions: fresh Plan chat makes a prototype then rewrites v0.4 (card
  `docs/tasks/plan-v0.4-rev2.md`, branch `spec-v0.4-rev2`); separate preview file allowed (CLAUDE.md, desk.md);
  size/split of v0.4 decided in the Plan chat; direction fix folded into v0.4; timeline tab parked in "Later".
- 11 Dec 2026 14:36 IST: the 3rd Desk (`VFX Breakdown Tool · Desk`) started. Tidy pass: archived both closed Desks; renamed the
  two Plan chats to the scheme (`VFX Breakdown Tool · Plan v0.4`, `· Plan research v1`), tagged Plan v0.4 `v0.4`.
  Artist form `reports`: still empty. main still holds only the initial commit; everything is on the branch.
- 11 Dec 2026 14:35 IST: the Desk started 10 Dec 20:45 UTC renewed itself (293k tokens, over the 150k
  setting) right after Dickson chose it as the one Desk. It is renamed `VFX Breakdown Tool · Desk (10-11 Dec, closed)`.
  Artist test form (db, collection `reports`, empty at 14:35 IST): https://claude.ai/artifact/HG3JnMMCCm4QEYjdGPckWa
  Read it with ArtifactData `list` on `reports` when Dickson says "check the report". It only opens for people in
  Dickson's organisation; if the artist is outside it, make a file-based version (Forms chat).
  Plan v0.4 and research chats are done but their work is not on main, so they stay until the merge.
- 11 Dec 2026 14:33 IST: the Desk method pages (this board, handoff, chats, desk, build plan, cards README, recap) were
  added by the original build chat, which found afterwards that a second Desk (started 10 Dec 20:45 UTC from the
  troubleshooting chat) had already built v0.3 and planned v0.4 without these pages. Both histories are now in
  the repo. The original chat also pushed on 11 Dec: `render.log`, strict frame-count checks after the join,
  dimmed/desaturated "before" side and a glow edge line so wipes read between near-identical layers, a Settings
  button beside GENERATE, a step-by-step README install section. These must be kept by the v0.4 build (they
  do not change `plan.summary()`, so test 6.1 of the v0.4 card still holds).
- 10 Dec 2026 (IST 02:xx on 11 Dec): v0.3 built and Desk-checked (`docs/tasks/build-v0.3.md` section 6);
  v0.4 planned and approved (`docs/plan-v0.4.md`, `docs/tasks/build-v0.4.md`). v0.3 not yet merged to main.
- **Rule change by Dickson (10 Dec):** the brief said no text in the video; he chose a label bar "as an option,
  off by default", breakdown part only. Written into `docs/desk.md` rules and the build plan.

## Waiting on you

1. ProRes default (asked once, skipped; ask with the v0.5 review). Next: the v0.5 test ZIP and its rows, after both lanes report and the Desk re-runs.
2. Open questions still undecided (`docs/open-questions.md`): Nuke alpha, EXR comps, GPU model.

## The chats

| Chat | State | Doing |
|---|---|---|
| `VFX Breakdown Tool · Desk` (the 5th) | open, THE Desk | Waiting for Dickson's test ZIP 3 rows and `ffmpeg_check.txt` |
| `VFX Breakdown Tool · Plan v0.5 UI` | done, idle | Spec U1-U5 + rows R1-R3 (`spec-v0.5-ui` 8559c91, joined) |
| `VFX Breakdown Tool · Build v0.5 A` | done, parked | CPU speed (`build-v0.5-a` 0d751df) = v0.6 material |
| `VFX Breakdown Tool · Build v0.5 B` | fix round 1 done, idle | v0.5 ship at `build-v0.5-ship` 9bbb372 (test ZIP 4); drag fails on Windows; `build-v0.5-b` 1cac414 = v0.6 base |

Archived: everything else, incl. the 3rd and 4th Desks, Build v0.4 A-D, Plan v0.4 rev2-rev4, Plan v0.5. Do not start work in an archived chat; ask the Desk.

## Where to see it

- On Dickson's PC: `D:\01 VFX STUDIO CONSOLE\VFXBreakdownTool`, `run_windows.bat` (v0.4 installed and tested there, 11 Dec).
- Shipping ZIP: rebuild with `python tools/build_handover_zip.py --ffmpeg-dir <dir> --ffmpeg-source ...` (~280 MB, not committed; see item 4 above).
- v0.4 prototype: https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89
- Artist test form: https://claude.ai/artifact/HG3JnMMCCm4QEYjdGPckWa
- Designs: v0.1 https://claude.ai/artifact/Ha9erc6qX9tVRASjssiuDD · v0.3 https://claude.ai/artifact/78FpVNAAFhRiGoSGAZLKuR · v0.4 https://claude.ai/artifact/WKSidgZbgLNSW8yTXWksMx
- Code: https://github.com/dicksonpjo-sys/VFX-Breakdown-Tool/tree/claude/great-babbage-49sell

## Tasks

| Card | Chat | State |
|---|---|---|
| `docs/tasks/build-v0.4.md` | Build v0.4 A-D (archived) | done, on main (432a19b) |
| `docs/tasks/build-v0.5.md` | Build v0.5 A and B | A parked (v0.6 material) |
| `docs/tasks/build-v0.5-ship.md` | Build v0.5 B | fix round 1 done (9bbb372); test ZIP 4 with Dickson |
| `docs/tasks/plan-v0.5-ui.md` | Plan v0.5 UI | done; items go into the ship fix round |

## Coming after that

v0.5 test ZIP and Dickson's rows, then merge to main. Later: timeline tab, batch mode, Phase 2 and 3 (`docs/build-plan.md` "Later").
