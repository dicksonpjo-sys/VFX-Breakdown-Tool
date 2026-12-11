# v0.4 plan (owner's decision, 10 Dec 2026, 21:2x UTC)

Source: docs/research-breakdowns.md ("Ideas for the tool, ranked").

Owner's words, from the pick-list pop-up:
- Quick wins: "Giv user to choose the style before each shot"
- Bigger ideas: "Give user the option to select begore generating"
- Label bar: "Yes, as an option"

Reading (for the Plan chat to confirm with the owner): none of the ideas is forced. Each one
becomes a choice in the Breakdown options window that opens before every render, with the
current behaviour as the default. Candidates, all selectable per shot:

1. Comp teaser first (play 1-2 s of the comp before the plate). On/off.
2. Pacing preset: fast / normal / slow, with later wipes getting shorter.
3. Side-by-side finale before the full comp. On/off.
4. Dissolve as an extra transition type; end hold length; loop version. On/off.
5. Motion-aware freeze: auto / always freeze / always play.
6. Slide and scale transitions in the transition list.
7. Asset order: random / biggest change first / biggest change last; skip tiny assets on/off.
8. Card-stack explode as a new style (large job).
9. Label bar with shot name and asset count. Off by default.

Status: parked until v0.3 is reviewed and joined. Next step then: a Plan chat writes the spec.

Extras found in the full-page research (not yet offered to the owner, to ask in the Plan chat):
10. Picture-in-picture plate inset (Image Engine's variety trick). On/off.
11. Difference-view flash (Breakdown_Tool's "Differencer"): shows only the pixels that changed. On/off.

## Decisions closed with the owner (Plan chat, 10 Dec 2026)
- In v0.4: comp teaser, side-by-side finale, pacing preset, skip tiny assets, grading wipe, slide and scale
  (as a separate "Movement" choice, no Random), difference flash, label bar.
- Later: dissolve, end hold and loop, asset order, motion-aware freeze, picture-in-picture, card stack (v0.5).
- Layout: main choices visible, the rest under a "More options" fold-out (closed by default).
- Random only on looks (wipe type keeps its Random mix; grading wipe is never picked at random).
- Choices remembered for all shots. All new extras off by default.
- Label bar: shot name + stage, bottom left, breakdown part only (final comp stays untouched).
- Pacing speeds: fast 0.9 s, normal 1.4 s, slow 2.0 s first wipe; later wipes 15 % (slow 10 %) shorter.
- Design approved: https://claude.ai/artifact/WKSidgZbgLNSW8yTXWksMx
- Build card: docs/tasks/build-v0.4.md
