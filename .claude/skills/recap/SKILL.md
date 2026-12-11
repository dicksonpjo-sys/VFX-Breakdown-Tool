---
name: recap
description: Give Dickson a short recap of this chat so far - what happened, what matters, the one next step - and ask any open questions as pop-up choices. Use when they type /recap, ask "what happened", "what should I do next", "summarise", or say they lost track of a long chat.
---

# Recap

In a long chat it is hard to tell which messages matter. Give the short version.

1. Look back over the whole chat, not only the last message. If work was pushed, check the repo
   state (`git log --oneline -5`, `docs/handoff.md`) so the recap matches what is really there.
2. Reply with exactly this block and nothing after it:

   **What happened** — at most three short lines. Outcomes, not the steps taken to get them.
   **What matters** — decisions Dickson needs to know about, risks, anything that failed or was
   skipped. Leave the heading out when there is nothing.
   **Your next step** — one action, the most useful one, with where to do it (which chat, which
   screen). If nothing is needed, write "Nothing needed from you."

3. If anything is waiting on a decision, do not write the question in the text. Ask it with the
   pop-up question tool: two to four choices, the recommended one first and marked, each choice
   understandable without having read the chat.
4. Plain words, no code, no file paths unless that file must be opened. State the token cost
   (small, medium, large) of whatever the next step would start.
