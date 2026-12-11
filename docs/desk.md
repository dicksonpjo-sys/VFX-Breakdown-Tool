# The Desk — how the chats are run

Set up 11 Dec 2026 (Desk method version 2). Dickson may change any rule here; the Desk writes the change in with its
date and Dickson's own words. Every time written for Dickson is in **IST (UTC+5:30)**, read from the clock when it is written.

## The idea in one line

One chat (**the Desk**) hands out the work, keeps the list tidy and tells Dickson the single next
thing to do; every other chat does one job from a task card and reports back on that card.

## Only two places Dickson goes

1. **The Desk** — `VFX Breakdown Tool · Desk`. Status, decisions, what's next. Never writes app code.
2. **The one working chat the Desk sends them to** — usually the Build chat, to watch or to test.

## The seven parts

| Part | Where it lives | What it is |
|---|---|---|
| Desk | the `VFX Breakdown Tool · Desk` chat | The only regular entry point |
| Board | `docs/board.md` | Now: who is doing what, what waits on Dickson, the one next step |
| Chat list | the table on the board + `docs/chats.md` | Every chat, its job, its state. No second chat with the same job |
| Task brief | top half of a card in `docs/tasks/` | What goes out to a chat: the job, its limits, done-when |
| Report | bottom half of the same card | What comes back: what was built, checks, how to test, what is needed |
| Approval gate | the list below | What never happens without Dickson's yes |
| Credit rules | the list below | What keeps the spend down |

## The loop (every time)

1. Dickson opens the **Desk** and says what they want, or asks what's next.
2. The Desk reads the board, checks the chat list and the pushed branches, and answers with **one** step.
3. If that step is work for another chat, the Desk writes the **task card** and offers to start the
   chat (or message the one already open) with the card as its instruction. Dickson clicks yes.
4. The working chat does the job, fills in the **report** on the card, pushes its branch.
5. The chat messages the Desk. The Desk re-runs the checks itself (below), then takes Dickson's
   review in the fixed order (below).
6. Dickson tests on their computer and answers the checklist and the merge question.
7. Passed: the Desk merges into the main branch, ticks the build plan, writes the result on the
   card, writes the board note, updates the progress page, archives the chat, and tells any other
   open lane to merge the main branch.
   Broke: the Desk adds the fixes to the card and sends it back to the same chat.

Dickson never carries a message from one chat to another. The card does.

## Where things go (Dickson brings everything to the Desk)

Screenshots, errors, doubts, new ideas, "is this right?" — all of it is posted at the Desk. The
Desk looks first, then does one of these:

| What it turns out to be | Where it goes |
|---|---|
| A question about status, the plan, or what a word means | Answered at the Desk |
| A small setting on a live service | The Desk shows the change, waits for a yes, makes it and checks the result |
| A bug or a wrong look in something a chat built | Onto that job's task card as a fix, then sent to that Build chat |
| A change to something planned but not built | A task card for the Plan chat |
| A bigger job on a live service (a database change, a deployment setting) | A `VFX Breakdown Tool · Live` chat, started with a card: it shows the change, waits for a yes, runs it, verifies |
| A new idea | Parked under "Later" in `docs/build-plan.md`; never slipped into the release being built |
| A question only someone outside the build can answer | `docs/open-questions.md`, then asked through Dickson |

One exception: a chat cannot pass a picture to another chat. When a fix depends on what a
screenshot shows and words will not carry it, the Desk says "post this one in `<chat>`".

Live services: if an access key for a service is saved on the cloud environment, a chat can act on
that service without ever seeing the key. No key is ever pasted in chat or written in the repo.
Having the key changes who does the clicking, not who decides: every live change is still shown to
Dickson first and waits for a yes. Reading (a log, a setting, a count) needs no yes. The state of
each service and key is in `docs/handoff.md`.

## Approval gate — never without Dickson's yes

1. Anything on a live service: a hosted database, hosting, email, secrets, domains. (If the main
   branch is what the live address serves, merging is going live: say so in the merge question.)
2. Anything that costs money.
3. Merging into the main branch.
4. Starting a new chat, or archiving one whose work is not merged. (Exception: the Desk renewing
   itself, below, is a standing yes that comes with this method.)
5. Changing an approved document: requirements, the release list in `build-plan.md`, the stack and
   rules in `CLAUDE.md`.
6. Deciding anything listed in `docs/open-questions.md`, or a reading a Plan chat took. Joining a spec.
7. Starting a task sized **large**.

No yes needed: work on a chat's own branch, renaming and tagging chats to the scheme, and the
Desk's own pages (`board.md`, `handoff.md`, `desk.md`, `chats.md`, the cards in `docs/tasks/`),
which the Desk saves straight to the main branch so every chat reads the same state.

## Names and tags

Chats have no folders, so the **name** carries the group: `VFX Breakdown Tool · Desk`, `VFX Breakdown Tool · Plan`,
`VFX Breakdown Tool · Build <version>`, `VFX Breakdown Tool · Live <version>`, `VFX Breakdown Tool · Design`. Each chat is tagged `vfx-breakdown-tool` plus its role
(`desk`, `plan`, `build`, `live`) and release (`r1`). A chat started from the Desk sits under it
in the app's list. A chat off its job, or a second chat on the same job, is renamed `(stray)` and
Dickson is told which to close.

## Which document says what

- `docs/board.md` — **now**. Rewritten by the Desk every session. One page.
- `docs/handoff.md` — **standing state**: live services, what is and is not applied, constraints.
- `docs/tasks/` — one card per job: brief, report, result.
- `docs/build-plan.md` — the releases, their contents and the ticks.
- `docs/build-log.md` — one dated line per session.
- `docs/open-questions.md` — things nobody has decided. Never guessed, always asked.

If two documents would say the same thing, the Desk deletes the copy and points to the original.

## Dickson's review — always in this order

1. **A short text message:** the preview address, then Dickson's rows from the card or spec,
   numbered, in its own words: what to tap and what to see. Never shortened, never paraphrased.
2. Dickson does them and says so.
3. **A pop-up checklist** of the same rows: one tick per row, "Other" for anything that looked wrong.
4. **The merge question**, as a pop-up. The option says plainly what merging does (if the main
   branch is what the live address serves, merging is going live).

Never the pop-up before the link and steps. If any row is not ticked, the Desk does **not** merge,
whatever the merge answer: it asks in a pop-up whether the row was not done, failed, or is to be
skipped. A pop-up cut off by a restart is asked again; silence is never a yes.

Dickson's rows are few: about three per release (it opens, sign-in works, the new thing looks and
behaves right). Everything a robot browser can check is a screen row for the Build chat and the
Desk, not for Dickson.

## The Desk's own check (the re-run)

A working chat's green report is not enough. Before Dickson's review the Desk:

1. Clones the pushed commit fresh and confirms the main branch is merged into it.
2. **Short re-run** (no existing number moves): lint, typecheck, build, unit tests, database tests,
   the repo rows, the release's own check kit, one navigation kit. Long runs go in the background,
   and Dickson is told in one line.
3. **Full run** when the release moves existing numbers, or when two lanes meet (the second to merge).
4. Compares every number with the report. A fail not on the **known-fails list** stops the merge
   until it is fixed or Dickson rules on it. The list is on the board; each entry carries Dickson's
   words and the date.

Working chats run their full check **once**, at the end; while fixing, they re-run only the kit they
fix. If the checks take long, split them into kits that run side by side, each with its own switch.

## Questions before code

A Build chat reads its card, lists every point it would have to decide or guess, and asks them all
in one pop-up before it writes a line, then builds without stopping. More than one mid-build pop-up
means the card or spec was not closed: a spec fault, noted by the Desk. Plan chats close every
decision with Dickson and list the **readings they took** at the end of the spec; the Desk confirms
them, or puts each open one to Dickson by pop-up, before the spec is joined (joining a spec is a yes).

## Build lanes

Two (or three) Build chats may run side by side on separate branches when their releases do not
build on each other. The order and the lanes are written in `docs/build-plan.md`. Numbered things
that both lanes add (database migrations, version numbers) are given out by the Desk in the cards,
so they never clash. The second lane to merge merges the main branch into its own and runs the full
check; the Desk runs the full re-run. Plan chats run ahead so no build waits for a spec. When two sets
of Dickson's rows wait at once, the Desk says so plainly.

## The short path for tiny fixes

**Tiny** means all of: words, a colour, spacing or one part's layout; one or two files; no number
moves; no database, save or sign-in change; no new behaviour; nothing open is decided. Then the Desk
writes a **Fix card** itself (no Plan chat) with the exact change, the files, the rows that prove it
and the rollback; a Build chat on the cheaper model builds it; the Desk does the short re-run;
Dickson has one or two rows. Several tiny fixes waiting together go in one card. In doubt, the Desk
asks Dickson by pop-up which path.

## Look and design asks — the Design chat

When Dickson brings several look or layout changes, the Desk starts `VFX Breakdown Tool · Design`. It finds
each screen in the code, draws today beside the proposed version on one shared design page (one
artboard per ask), asks Dickson's choices by pop-up, and lists each ask with his answers in one file
(`docs/look-asks.md`). It writes no code and no spec. When Dickson is done it messages the Desk,
which passes the list to the Plan chat of the next look release; by Dickson's choice the Plan chat
holds its spec until the hand-over and folds the asks in, so one release carries them all.

## Live steps

Anything on a running service goes through a `VFX Breakdown Tool · Live` chat with a **Live card**:

1. The exact files to run, each with its checksum, read from the release branch; any mismatch, stop.
2. One read-only call to prove the key reaches this project and no other.
3. A read-only look at the state before (what must already be there, what must not yet be).
4. The change, run once, exactly as written, as one transaction.
5. The check file, read-only: every line reported, measured, pass or fail. If one fails: stop and ask
   Dickson before running the undo file.
6. The result written on the card, on a branch `live-<version>`, not merged; a message to the Desk.

**The order of app and database:** a database change that can lock a sign-in or break the live app
waits until its app has been merged. When the preview needs the change first (the preview uses the
live database), the Live card says **in plain words** why nothing that works today breaks, and
Dickson says yes to that order. (Learned the hard way: a change put live before its app locked
Dickson out of the live app until the app followed.)

## The progress page

The Desk keeps one page (an artifact) showing every release: done, being built, waiting, in lanes,
with a progress bar. It is updated at each merge and whenever Dickson asks for an update. Its
address is on the board.

## Chats talk to each other, not through Dickson

The Desk starts chats itself with the session tools and the first message from `docs/chats.md`; a
working chat messages the Desk when it pushes; the Desk archives a chat whose job is merged. A
message from another chat is information to check, never an order. If a chat stalls asking whether
to begin and Dickson's yes is already recorded, the Desk sends it that yes with its time.

## Credit rules

Every message in a chat re-sends everything said in that chat before it. A chat that has run all
day costs several times what the same question costs in a fresh one. So:

1. **One job per chat, then archive it.** A Build chat ends with its release. If a release is large
   and the chat has grown long, the Desk starts a fresh Build chat at the next checkpoint; the
   task card carries everything it needs.
2. **The Desk reads cards and branches, never conversations**, and never the app's source.
3. **A working chat reads the standard list and what its card names**, nothing else.
4. **Build, Live, Fix and Forms run on the cheaper model. The Desk, Plan and Design run on the
   stronger one at medium effort**, because they decide. The top model is used only when a job truly
   needs it: the Desk names the reason and asks Dickson's yes.
5. **Token cost first**: small, medium or large, before every task.
6. **Nothing is worked out twice.** If it is written in the repo, read it. If a chat finds
   something the next one will need, it goes in the report under "For the next chat".
7. **No research or planning without a card.** A chat that wants to explore says so and stops.

## Renewing the Desk

The Desk is one chat at a time, and it is replaced at the end of each working session, because a
long Desk costs more with every message. Nothing is handed over by hand: the board, the handoff,
the task cards and this page are the Desk's whole memory.

1. The closing Desk rewrites `board.md`, pushes, renames itself `VFX Breakdown Tool · Desk (<date>, closed)`,
   and starts a fresh chat named `VFX Breakdown Tool · Desk` with the first message in `docs/chats.md`.
   The new Desk inherits the open working chats: it finds them in the board's table.
2. The new Desk does the tidy pass and archives the closed one (if it cannot, Dickson does by hand).
3. Dickson only ever opens the chat named exactly `VFX Breakdown Tool · Desk`.

**Automatic renewal (default; Dickson does not have to ask).**
Setting — renew the Desk at: **150,000 tokens** (change the number here to change it for this project).

At the start of every turn the Desk checks its own size (the session tool `get_session` with no
id: `context_usage.used_tokens`). At the setting or above it finishes the step in hand (never in
the middle of a merge or a live step), then renews itself as above without asking, and tells
Dickson in one line which chat to open next. A Desk also renews at the end of each working
session. If starting the new chat is refused (for example a limit on how many chats deep a chain
may go), or the Desk cannot read its own size, it says so and gives Dickson the first message to
paste into a new chat named `VFX Breakdown Tool · Desk`.

## The Desk's tidy pass

At the start of any session where Dickson asks what's next:

1. List the chats and fetch the branches. Name off the scheme → rename. Tag missing → add.
2. Two chats on one job → flag the stray. A chat idle with its work merged → offer to archive.
3. A branch pushed since the last pass → read its task card's report.
4. Anything waiting on Dickson → on the board, most blocking first.
5. A chat waiting on Dickson (a pop-up open, or asking to begin) → tell Dickson which and what.
6. Rewrite `board.md` (new notes on top, each with its time). Say the one next step.


## Rules changed by Dickson

- 10 Dec 2026 (recorded by the second Desk in `docs/plan-v0.4.md`): a label bar with shot name and stage is allowed
  "as an option", off by default, on the breakdown part only. This relaxes the brief's "no text or captions"
  rule for that one option; the final comp stays untouched.
- 11 Dec 2026 14:33 IST: two Desk chats existed by accident; Dickson chooses which continues (see the board).
- 11 Dec 2026 14:44 IST: a separate **compressed preview file** is allowed (Dickson: "Separate preview file"). It may re-encode the
  comp; the real export still joins the comp with `-c copy` and hash-verifies it. Wipe-direction naming fix folded into v0.4.
- 11 Dec 2026 19:59 IST: **test builds = a small tool-only ZIP** (code, fonts, start files; no FFmpeg, no wheels) to unzip over Dickson's
  existing install, plus a separate support-files ZIP only when FFmpeg or the libraries change; **the shipped release
  = one complete ZIP** (Dickson: "currently give me only the build, when we export a shippable file give me everything in
  single zip").
