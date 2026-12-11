# Task cards

One small file per job. The Desk writes the top half (the **brief**) before a chat starts; the
working chat writes the bottom half (the **report**) when it stops. The card is how work goes out
and how it comes back, so nobody has to read a conversation to know what happened.

Name: `T<number>-<what>.md`, numbered in the order the jobs were handed out, e.g.
`T02-r1-checkpoint-2.md`. Cards are never deleted; a finished one is the record of that job.

A brief points at the build plan and the plan's drawings, it does not copy them. If a brief grows
past about 15 lines, the job is too big and the Desk splits it.

## Template

```
# T<number> — <what, in a few words>

## Brief (written by the Desk)
- **Chat:** VFX Breakdown Tool · <Role>            **Size:** small / medium / large
- **Branch:** <branch to create or continue>
- **Do:** <one or two lines; "docs/build-plan.md, release 1, checkpoint 2" is a complete answer>
- **Read:** <only the files this job needs beyond the standard list>
- **Do not touch:** <what is out of bounds>
- **Stop and ask if:** <the decision this chat must not make alone>
- **Done when:** <the checks Dickson does on their computer, plus the automated ones>

## Report (written by the chat when it stops)
- **Status:** done / partly done / blocked
- **What was built:** <at most five lines>
- **Checks run:** <each check: pass or fail with the number>
- **Test it:** <preview address, then numbered steps>
- **Not done or changed from the brief:** <or "nothing">
- **Needs Dickson:** <a decision, a live click, or "nothing">
- **For the next chat:** <anything the next job must know that is not in the code>

## Result (written by the Desk)
- <date> — <passed on Dickson's computer and merged / sent back with these fixes>
```

## Other kinds of card

The same brief-and-report shape, with these differences:

- **Plan card** (`VFX Breakdown Tool · Plan <version>`): the job is a spec, not code. It lists what to read,
  what the spec must hold (the decisions, the check targets worked out before any code, Dickson's
  rows, the rollback, the size and lane), and "decide nothing open: pop-ups". Done when the spec is
  pushed on `spec-<version>` and its readings for the Desk are listed.
- **Fix card** (the short path): written by the Desk itself for a tiny fix. The exact change, the
  files, the rows that prove it (no target moves), the rollback.
- **Live card**: the exact files with their checksums and the branch to read them from; the state
  to find before (read-only); the one run; the check file; "undo only after Dickson's yes"; the
  result on a `live-<version>` branch. If the change runs before its app is merged, the card says
  in plain words why nothing that works today breaks.
- **Design card**: where the design page is, the list file, "no code, no spec, pop-ups only", and
  "message the Desk when Dickson is done".

Every card starts with who wrote it, when (in IST (UTC+5:30)), and on which yes of Dickson's.
