# Handoff — the project's standing state

Updated 11 Dec 2026. Only the Desk writes this file; under 25 lines. Now / next step: `docs/board.md`.

- **What this is:** Offline desktop tool that turns a plate, assets and final comp into a client-ready VFX breakdown video.
- **Rules now:** `CLAUDE.md` and `docs/build-plan.md`.
- **Built and live:** nothing on main. Release 1 (Phase 1) is complete on branch `claude/great-babbage-49sell` (commit a2295f9 and later), installed on Dickson's PC, under test. The tool runs locally; there is nothing hosted.
- **Chats:** one front door, `VFX Breakdown Tool · Desk`, with working chats under it (`docs/chats.md`,
  `docs/desk.md`). Every job has a task card in `docs/tasks/`. Only the Desk merges into the main branch.
- **Live services:** none yet (GitHub holds the code; the tool itself is fully offline).
  (For each one the Desk notes here: what it is for, what has and has not been applied to it, and
  whether a chat can reach it by a saved access key. Never the key itself.)
- **Running cost:** No paid services.
- **Real data:** invented data only until Dickson says a backup exists and real data may go in.
- **Off on purpose / parked:** Re-roll and template lock buttons (release 2). Audio is dropped from the breakdown.
- **Not in the repo:** `.env.local` and anything secret. Never ask for a password or key in chat.
- **Tests:** `python tools/make_test_shot.py t && python -m breakdown_tool.cli t --template X` for X in A..G; each must print "Final comp section verified: identical". See `CLAUDE.md` Commands.
