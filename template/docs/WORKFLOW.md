# Running the feature pipeline

The main session owns the plan, reservations, arbitrations, integration and reports. The designer, developer, modeler, writer, reviewer and play-tester work in separate contexts. If your tool cannot spawn subagents, open independent sessions with the installed role definitions or assign the review to a colleague. Give them the evidence and the exact revision. A missing independent verdict keeps the stage open.

## Before work

1. The human supplies [the GDD](../GDD.md) and exclusions. Fill in the project contract, gate assertions, fixed inputs or seeds and cards in [the plan](../IMPLEMENTATION_PLAN.md). Keep the GDD above live [rulings](rulings.md), then the plan, then code. Ask the designer to resolve conflicts.
2. Run `python3.13 scripts/harness.py index` after changes to design headings or ruling status. Commit the generated file with its inputs. `check` verifies the index, tuning and story state sources, agent mirrors, board and stage transitions. `next` checks the same data and suggests an action. Both are read-only and work from a single checkout. They cannot inspect other branches, confirm Git ancestry, judge a citation's meaning, run the game or authenticate a verdict.
3. Check status and worktrees. Inspect the current records in active branches. Run the full game suite on main before starting. If red, trace the regression by board hash. Follow the recovery procedure below before starting unrelated work. For a corrective card whose purpose is to repair an existing failure, record the exact failing baseline and enter BUILD. All delivery checks must pass before that card can merge. **Bootstrap.** When a new game has no test runner, use a no-brief engineering card to deliver a test command that fails on missing or broken cases. Record the missing baseline. BUILD, independent REVIEW and PLAYTEST must each run the new command.
4. For an eligible card reserve `active` in the main plan. Use branch `feature/<ID>` in an isolated checkout, including for serial work when a person is playing main. Copy [the template](features/TEMPLATE.md) once. Bring current main into the branch before BUILD and every FIX. Keep the tested game available on main.

## Board format

End the plan with the exact starter table. Each feature row needs a corresponding `### F-001 — Title` heading outside code fences. Set dependencies, systems and flags as comma-separated lists. Use a single `-` for an empty cell. Use a consistent, case-sensitive vocabulary for systems. Gate rows close each nonempty milestone starting with M0. IDs can acquire suffixes when split. Membership follows the Milestone column.

```text
| F-001 | M0 | - | runner | no-brief | open | - |
| M0-GATE | M0 | - | - | - | open | - |
| F-101a | M1 | M0 | input | P | open | - |
| F-101b | M1 | F-101a | input, camera | - | open | - |
| M1-GATE | M1 | - | - | - | open | - |
```

- States are `open`, `active`, `blocked`, `stopped` and `done`. Only done rows have a commit. An active reservation on main may have no results yet. Consult the branch record before proceeding. Publish blocked and stopped dispositions promptly. Preserve both counters.
- Resolve the first open feature in board order with all dependencies done and the prior gate passed. `M0` in Dependencies means M0-GATE. A due gate is reported separately. A stop, block or existing reservation takes priority over automatic selection. An explicit card still needs its prerequisites and conflict checks.
- The `asset` flag hands BUILD and FIX to `modeler`. It owns the model source, export, preview and report paths named in the plan. Wiring an asset into gameplay belongs to the developer on a card that depends on the asset card. REVIEW and PLAYTEST stay independent, and the play-tester checks the asset in the running game.
- The `narrative` flag hands BUILD and FIX to `writer`. It owns the story source, string table, line ID, canon register and `data/story_state.json` paths named in the plan. The game-designer still records the brief and cites the writer's story notes. Wiring the compiled story into the game belongs to the developer on a dependent card. A card carries `asset` or `narrative`, never both.
- Split a cutscene into separate cards: script and beats (`narrative`), assets (`asset`) and engine work (developer). The asset and engine cards depend on the narrative card and cite its cutscene spec.
- Up to three simultaneous features, all flagged `P`, each with its own checkout and disjoint systems in both card and brief. Recheck after BRIEF. Shared plan, log and index updates are serialized by the orchestrator. Stage owned paths individually and inspect status and staged diff. Merge in ID order. Have the later developer resolve conflicts and delta-review the result.

## Evidence and resumption

Append each dated stage, including failed attempts, to `docs/features/<ID>.md`. End completed stages with a plain result line outside code fences. Use real Git IDs of 7–64 lowercase hexadecimal characters. Use the same spelling of a hash throughout. The sample hashes below are illustrative.

```text
RESULT BRIEF READY
RESULT BUILD GREEN aaaaaaa
RESULT REVIEW FAIL aaaaaaa
RESULT FIX GREEN bbbbbbb
RESULT REVIEW PASS bbbbbbb
RESULT PLAYTEST PASS bbbbbbb
RESULT MERGE ccccccc
```

| Stage | Owner | Required evidence |
|---|---|---|
| BRIEF | game-designer | Observable behavior, decisions for edges, touchpoints, UI, keys, citations and no open design question. Skip only on an explicit no-brief engineering card. |
| BUILD | developer, modeler on `asset` cards or writer on `narrative` cards | Tested code revision, diff scope, tuning keys, each criterion mapped to a named assertion, suite command and result. |
| REVIEW | reviewer | Independent suite, complete diff, actual assertions, boundary calculation, adversarial probe with valid control, findings with severity, location and violated authority. |
| FIX | the BUILD owner | Disposition for each finding, preserved reproduction, revision and complete green run. Return to REVIEW. |
| PLAYTEST | play-tester | Running game, three hostile attempts, metric assertions, pinned inputs or seeds, repeat comparison and relevant load continuation. For infrastructure use smoke, abuse and deterministic repeat of the delivered API. |
| MERGE | orchestrator | Verified checklist, actual integration hash, updated board, suite on updated main and any follow-up. |

For REVIEW and PLAYTEST use `PASS` or `FAIL` and the tested **code** commit. Separate later evidence-only commits may add reports and independent scenarios. Inspect those diffs and run all of them. Any material code, hook, tuning, acceptance or integration change invalidates old approvals. Record a fresh FIX GREEN and review again. Resume at the first incomplete stage using recorded exits in file order. A heading or unsubstantiated result never completes a stage.

### Failures and interruptions

A MAJOR includes wrong behavior, an unasserted criterion, broken project rules, deterministic replay divergence, an out-of-band metric or an unapproved deviation. Any MAJOR means FAIL. A MINOR requires disposition. A block is recorded in prose with its owner, next action and resolution, never as a PASS or FAIL.

| Situation | Route |
|---|---|
| Design gap or NEEDS-RULING | Designer rules or cites authority. Orchestrator publishes the entry on main immediately with any annotations, retags and regenerated index. Bring it back to the branch before resuming. |
| Missing hook, test tool or observable | Developer FIX, full suite, independent delta REVIEW and return to the interrupted stage. |
| Edit to tester-owned files requested | Only the orchestrator can authorize a specific path and reason in the record. Send a bundled design question separately to the designer. No weakening. |
| Disputed finding | Developer supplies counterevidence and a citation. Reviewer reassesses. Orchestrator records arbitration. Conflicting rulings require a designer correction. |
| Excluded scope | Record the request and refer it to the human. |

After a REVIEW failure fix and re-review. After a PLAYTEST failure fix, delta-review and replay, preserving the original probe and input. Delta review covers changes since the last reviewed revision and the disposition of all findings. Always run the full suite. A conceded finding may reuse the same code revision with a documented rebuttal and new independent verdict.

**Stop after two consecutive FAILs at one stage.** Only a PASS at that stage resets its count. REVIEW PASS between two PLAYTEST FAILs leaves the playtest count intact. Record `stopped` with the second failure, preserve the full evidence on main and split or escalate to the human. No automatic third attempt, renamed retries or counter resets.

### Splitting a card

Keep the parent card in the historical plan with its original criteria. Remove its board row. Add child cards, for example F-101a and F-101b. Inherit dependencies, sequence the children and redirect downstream dependencies. Map every criterion, scenario and tuning reader to its real successor. Mark owner-approved planning splits distinctly and preserve deferred work. Never invent failures.

End the archived parent record with a line listing the immediate successors, for example `RESULT SPLIT F-101a F-101b`. When splitting a gate correction, preserve the original GATE FAIL line. Each leaf keeps the `gate-fix` flag and stays in that milestone. The checker follows archived split links and rejects cards that disappeared without a board row or a recorded split.

Publish the complete parent record, decisions, annotations and generated index on main even if its code branch will never merge. Compare branch-only additions against main and check that no decision or evidence is stranded. Retain open findings as child regression cases and rerun the board-aware suite.

## Integration and gates

Before integration verify every criterion has a meaningful named assertion, all changes have authority, the latest code has independent REVIEW and PLAYTEST PASS, no unresolved MAJOR remains, and the full branch suite including tester scenarios passes. Verify actual hashes and paths in Git, including changes since each verdict. Never merge unreviewed conflict resolutions.

Integrate with a merge commit on main. In a follow-up record `RESULT MERGE <merge-hash>` and set the row to done with that hash. Run structural checks and the full suite on **the updated board**. If red, stop new work. For an integration with no dependent work and no passed gate, revert the offending integration with a history-preserving revert when authorized, append `RESULT REVERT <revert-hash>`, restore active and `-` on the row, and reopen FIX. Preserve the original record. Do not rewrite shared history.

For a regression discovered later, preserve the historical verdicts. Coordinate recovery with the owner, add a corrective card to the first open milestone and include the failing assertion in its gate. If the plan is complete, add a maintenance milestone.

After all rows in a milestone are done, the play-tester runs the entire gate on main. Use [the gate template](features/GATE_TEMPLATE.md) in `docs/features/M0-GATE.md` or the corresponding milestone. Record the tested main revision and date.

- Success on **every** pinned input or seed permits `RESULT GATE PASS <tested-main-hash>` and a done row with the same hash. Commit scenarios and evidence, then verify the updated main suite again.
- On first failure record e.g. `RESULT GATE FAIL aaaaaaa F-090`. Leave the gate open and insert a new `gate-fix` feature in the same milestone before its gate. Use the failing assertions as its acceptance criteria. Follow the full feature pipeline. No retries with substitute inputs or seeds.
- Rerun on the corrected main revision. A second failure uses `RESULT GATE FAIL <tested-main-hash>` with no new card. Mark the gate stopped and escalate with metrics.

Report the board, revisions, full-suite outcome, rulings, only the open edit requests from the checker, all unresolved blocks and next action. If a step could not run, say exactly which evidence is missing.
