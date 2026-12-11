# VFX Breakdown Tool

Offline desktop tool that turns a plate, assets and final comp into a client-ready VFX breakdown video.

Read these before any work, in this order:
0. `docs/board.md` — what is happening now and the one next step (written by the Desk chat)
0b. `docs/handoff.md` — the project's standing state: live services, what is applied, parked items
0c. `docs/chats.md` — which chat you are and what it may do (long version: `docs/desk.md`);
   `docs/about-dickson.md` — how Dickson works
1. `docs/build-plan.md` — what we are building now, release by release, and where we are
2. `docs/open-questions.md` — things not decided yet. Never guess these; ask.

3. `README.md` — install, use, templates, the files
4. `docs/brief.md` — Dickson's original brief: the hard rules (offline, untouched final comp, 24 fps,
   match codec and resolution, upscale only, no text), the templates, the phases
5. The interface design: https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89 (v0.4 prototype, approved 11 Dec 2026;
   the 10 Dec design https://claude.ai/artifact/Ha9erc6qX9tVRASjssiuDD is history)

## How to work with Dickson

- Dickson is the owner of this repo and decides what gets built.
- Say what you are about to do before doing it, in plain words. Work one release of
  `docs/build-plan.md` at a time (large ones in checkpoints). Stop after each and tell Dickson how
  to test it on their computer.
- Ask decisions as click-through choices (the pop-up question tool) with a recommended option.
  Before changing anything, ask every open point of your card in one pop-up, then work without stopping.
- Every time written for Dickson is in IST (UTC+5:30), read from the clock when written.
- Stay in your chat's job (`docs/chats.md`). If the work drifts, say so once and offer a
  copy-paste block for the right chat.
- **End every long reply with a recap block**, and nothing after it: **What happened** (at most three
  short lines, outcomes only), **What matters** (decisions, risks, anything failed or skipped; leave
  out if none), **Your next step** (one action and where to do it, or "Nothing needed from you").
  Never leave a question in the text: ask it as a pop-up choice. Replies of a line or two need no
  block. `/recap` gives this summary for the whole chat at any time.
- Before each task, say its token cost: small, medium or large.
- Ask before anything that costs money, touches a live or remote service (creating a project,
  changing a hosted database, deploying, adding secrets), or is hard to undo. Local work in the
  repo does not need permission.
- When a release or checkpoint is verified, commit with a clear message and tick it in
  `docs/build-plan.md`. Add one dated line per session to `docs/build-log.md`.
- If a requirement is missing or contradictory, add it to `docs/open-questions.md` and ask Dickson.

## Stack (do not change without asking)

- Python 3.12, FFmpeg (ffmpeg.exe and ffprobe.exe in `bin/`), OpenCV, numpy, PySide6; Windows packaging with PyInstaller.

## Architecture rules

- Keep files small and focused (aim under ~250 lines). One component or module per file.
- Permissions are enforced where the data lives, not only in the screens.
- Built computer first.
- Running cost: No paid services. Core functions must not depend on a paid service unless Dickson agrees.
- The final comp is never decoded or re-encoded: it is joined with `ffmpeg -c copy` and hash-verified.
  Exception (Dickson, 11 Dec 2026): an optional separate compressed preview file may re-encode it; the real export may not.
- Export codec, resolution and frame rate come from the final comp. Never downscale an asset.
- No text or captions are drawn into a video. All wipes are 2D.
- 100% offline: no network call anywhere in the app. No cloud AI; local models only (Phase 3).
- If placement of an asset is not confident, reveal it full-frame. A wrong placement must never appear.

## Commands

- Install: `pip install -r requirements.txt` (Linux CI also needs `apt-get install libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1`)
- Run the window: `python VFXBreakdownTool.py` (Windows: `run_windows.bat`)
- Headless render: `python -m breakdown_tool.cli <shot folder> [--template A..G] [--seed N] [--dry-run] [--preset clean|clear|show|quick] [--set key=value] [--preview]`
- Synthetic test shot: `python tools/make_test_shot.py test_shot`
- Check kit (run before pushing): render every template on the test shot with the CLI and confirm
  "Final comp section verified: identical" for each; open the window offscreen with `QT_QPA_PLATFORM=offscreen`.
- Handover ZIP: `python tools/build_handover_zip.py --ffmpeg-dir <folder with ffmpeg.exe, ffprobe.exe, licence>`
- Window checks: `QT_QPA_PLATFORM=offscreen python tools/check_window.py` and `tools/check_cp3.py [--scale 1.25]`; unit tests: `python -m pytest tests`
- Windows exe: `build_exe.bat` (needs a Windows machine)

## Never

- Never commit secrets (`.env`, keys, passwords). Use `.env.example` with placeholders.
- Never paste or ask for a key or password in chat.
- Never put real customer data or private files in the repo.
