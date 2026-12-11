# Chats: who does what

Every chat starts on a fresh machine from this repo. The only shared memory between chats is what
is written into the repo. This page is the short table; **`docs/desk.md` is the long version**
(the loop, task cards, the approval gate, the credit rules).

Front door: **`VFX Breakdown Tool · Desk`**. Dickson starts there and nowhere else.

| Chat | Job | Model | Writes |
|---|---|---|---|
| `VFX Breakdown Tool · Desk` | Keeps the board and the handoff, writes the task cards, names and tags the chats, starts and archives them, merges into the main branch, guides live steps | Stronger (Opus class) | `board.md`, `handoff.md`, `chats.md`, `desk.md`, `build-plan.md`, the brief half of `docs/tasks/` |
| `VFX Breakdown Tool · Plan <version>` | Writes one release's spec: every decision closed with Dickson by pop-up, the check targets worked out first, Dickson's rows (about three), the readings it took for the Desk to confirm. No app code | Stronger (Opus class), medium effort | the spec, on a `spec-<version>` branch |
| `VFX Breakdown Tool · Design` | Takes Dickson's look and layout asks, draws today beside proposed on one design page, asks his choices by pop-up, lists them in `docs/look-asks.md`. No code, no spec | Stronger (Opus class), medium effort | `docs/look-asks.md`, the design page |
| `VFX Breakdown Tool · Build <version>` | One release (one checkpoint at a time) of code from the build plan and the plan's drawings; runs the checks; sends a preview link | Cheaper (Sonnet class) | the app's code, `build-log.md` |
| `VFX Breakdown Tool · Live <version>` | One job on a live service from a Live card (checksums, look before, run once, check file, undo only on a yes), started by the Desk and archived the same day | Cheaper (Sonnet class) | the card's result, on a `live-<version>` branch |
| `VFX Breakdown Tool · Forms` | Optional keeper: one question form for people outside the build; puts new questions on it and reads the answers back for the Desk | Cheaper (Sonnet class) | the form and its answers |

Only the Desk is needed from day one. The others are started by the Desk when a job calls for them.
Every working chat also writes the **report half of its own task card** in `docs/tasks/`.

Rules:

1. A working chat works from its task card and the build plan, never from a verbal brief. If
   something is unclear it stops and says what is missing; it never decides an open question.
2. Each chat works on its own branch and pushes it. The Desk merges into the main branch after
   Dickson has tested. Nobody else pushes to it.
3. Anything that touches a live service is done only after the chat asks Dickson.
4. Before each task, say its token cost: small, medium or large.
5. When a chat drifts from its job, it says so once, offers a copy-paste block for the Desk, and stops.
6. One job per chat, then archive it. A Build chat ends with its release and is never reused.
7. A working chat stops by filling in the report on its task card, pushing, and messaging the Desk
   (`send_message` to `@parent`) with the branch, the commit and the numbers. That report, not the
   conversation, is what the Desk reads, and the Desk checks it before believing it.
8. **Questions before code:** before changing anything, a working chat lists every point it would
   have to decide or guess and asks them all in one pop-up (up to four at a time); then it works
   without stopping. It runs the full check once, at the end; while fixing, only the failing kit.
9. Every time written for Dickson is in IST (UTC+5:30).

## First message for a working chat

The Desk writes the task card, then starts the chat with this message already loaded (or hands it
to Dickson to paste). It is the same for every role; the card carries the difference.

> You are VFX Breakdown Tool · <Role> <version>. Read CLAUDE.md and the files it lists, then your card:
> `docs/tasks/<card>.md`. Do that and only that. Say the token cost before you start.
> Before you change anything, list every point of the card you would have to decide or guess, and
> ask them all in one pop-up (up to four at a time). Then work without stopping. When you stop, fill
> in the Report section of the card, push your branch, message @parent with the commit and the
> numbers, and tell me my next step is the Desk.

## First message for a new Desk

> You are the Desk for this project (VFX Breakdown Tool · Desk), the <n>th. Read CLAUDE.md and the files it
> lists, then docs/desk.md and docs/board.md, do the tidy pass, and tell Dickson the one next step.
