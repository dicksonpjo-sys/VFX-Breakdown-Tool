# Handoff — the project's standing state

Updated 11 Dec 2026 14:33 IST. Only the Desk writes this file; under 25 lines. Now / next step: `docs/board.md`.

- **What this is:** Offline desktop tool that turns a plate, assets and final comp into a client-ready VFX breakdown video.
- **Rules now:** `CLAUDE.md` and `docs/build-plan.md`.
- **Built and live:** nothing on main. v0.1 (Phase 1, 10 Dec) and v0.3 (new interface, options window, offline wheels, handover ZIP, 10 Dec) are on branch `claude/great-babbage-49sell`, plus 11 Dec fixes (render.log, visible wipes, frame-count checks). v0.1 is installed on Dickson's PC; the v0.3 ZIP awaits the artist's test. The tool runs locally; nothing is hosted.
- **Chats:** one front door, `VFX Breakdown Tool · Desk`, with working chats under it (`docs/chats.md`,
  `docs/desk.md`). Every job has a task card in `docs/tasks/`. Only the Desk merges into the main branch.
- **Live services:** none yet (GitHub holds the code; the tool itself is fully offline).
  (For each one the Desk notes here: what it is for, what has and has not been applied to it, and
  whether a chat can reach it by a saved access key. Never the key itself.)
- **Running cost:** No paid services.
- **Real data:** invented data only until Dickson says a backup exists and real data may go in.
- **Off on purpose / parked:** v0.5 ideas in `docs/plan-v0.4.md`. Audio is dropped from the breakdown. Label bar allowed as an option (Dickson, 10 Dec), off by default, breakdown part only.
- **Not in the repo:** `.env.local` and anything secret. Never ask for a password or key in chat.
- **Tests:** `python tools/make_test_shot.py t && python -m breakdown_tool.cli t --template X` for X in A..G; each must print "Final comp section verified: identical". See `CLAUDE.md` Commands.
