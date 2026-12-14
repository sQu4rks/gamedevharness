---
name: implement
description: Orchestrate one game feature by card ID, select the next eligible card, or resume its recorded stage. Use for a project with IMPLEMENTATION_PLAN.md and the game-development subagents.
---

# Implement one feature

Act as the orchestrator. Read the project steering, IMPLEMENTATION_PLAN.md and docs/WORKFLOW.md in the game root. Use real specialist subagents. If unavailable, prepare an explicit handoff from the installed role file and wait for independent work. Never substitute the implementing session's own sign-off.

1. **Resolve.** Check status, active branches and worktrees. On main run `python3.13 scripts/harness.py check` and `python3.13 scripts/harness.py next`. For an explicit ID apply the same dependency, gate, stop and overlap checks. Gates are separate actions. Read the feature record on its branch too. Reconcile differences before resuming. Run the plan's full suite on main. Follow the documented bootstrap or recovery path if necessary.
2. **Prepare.** Reserve the card on the board and use `feature/<ID>` in an isolated checkout. Copy the card to docs/features/<ID>.md using TEMPLATE.md once. For a resume use the existing branch, last evidenced result, both failure counts and unresolved blocks. Send each specialist the exact checkout, input revisions, citations, scope, allowed paths, commands and expected evidence.
3. **Delegate.** Call `game-designer` for BRIEF unless the card explicitly says no-brief. On a card with story content, first ask `writer` for story notes and give them to the designer. Call `developer` for BUILD, `modeler` when the card is flagged `asset` or `writer` when it is flagged `narrative`. Call a separate `reviewer` on the candidate. After REVIEW PASS call a separate `play-tester` to play it. Inspect each returned record and actual diff before moving on. Require each specialist to use docs/WORKFLOW.md and the record template.
4. **Resolve interruptions.** Follow the routing table in docs/WORKFLOW.md. Publish rulings on main immediately. For FAIL, inspect that stage's consecutive count before any further call. At two stop and split or escalate. Otherwise call the BUILD owner for FIX, `reviewer` for re-review, then `play-tester` after PASS. A hook fix or playtest fix gets a delta review. Never count a block as a verdict.
5. **Integrate.** Check every Definition of Done item. Merge only the approved candidate with its evidence. On main record the actual merge hash, update the board and re-run structural and full game checks after the board edit. Follow recovery on failure. When a gate is due, task `play-tester` on main for every pinned input or seed. Apply the gate outcome without starting another feature.
6. **Report.** Give the ID, revision, stage verdicts, evidence paths, expected vs measured results, rulings, open GDD edits, blocks and current next action. Keep local work local unless the user asks to publish.
