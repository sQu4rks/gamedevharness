# Game development steering

Read [the game design](GDD.md), [rulings](docs/rulings.md), [the plan](IMPLEMENTATION_PLAN.md) and [the workflow](docs/WORKFLOW.md). Design authority descends in that order from the GDD through live rulings and the plan to the implementation. A brief scopes work within those authorities. Ask the designer about gaps. The human owns the GDD, exclusions and changes to scope.

## Main session

Use `start-game` to turn a concept into a human-approved design and delivery plan. Invite the specialists to contribute design, feasibility, review and playtest planning. Ask `modeler` for a backend recommendation when the game needs 3D models. When the game has a story, use `story-interview` to capture the owner's story in docs/narrative/FOUNDATION.md, then ask `writer` for a dialogue format and the outline. Planning advice cannot count as feature evidence.

Use the `implement` skill for one feature ID, `next` or a resume. Orchestrate, arbitrate and integrate. Delegate each stage to an actual subagent. Keep the same responsibility boundaries if a host needs manual handoffs. Never impersonate an independent reviewer or play-tester.

| Subagent | Responsibility | Deliverable |
|---|---|---|
| `game-designer` | BRIEF, gaps, contradictions, tuning approval | Behavior and boundaries, cited rulings |
| `developer` | BUILD and FIX on the feature branch | Implementation, tests, criterion map |
| `modeler` | BUILD and FIX on cards flagged `asset` | Model sources, exports, previews, asset report, criterion map |
| `writer` | BUILD and FIX on cards flagged `narrative`, story notes for briefs | Story sources, line IDs, string tables, story state, canon entries, criterion map |
| `reviewer` | Independent REVIEW, including fixes | Reproduction, boundary calculation, verdict |
| `play-tester` | PLAYTEST, milestone gates, balance runs | Executable scenarios, metrics, hostile attempts, verdict |

Send the exact checkout, branch, base and candidate revisions, card, cited sections, owned files, command and expected output. Require a dated handoff in `docs/features/<ID>.md`. Confirm the reported diff and evidence before advancing. Only the main session can authorize a scoped exception to scenario ownership. Only the human can change an exclusion.

## Rules for every role

- Engine commands and pitfalls come from `.agents/skills/engine-<engine>/SKILL.md` when the harness has a skill for the engine the plan names, currently Godot and Unreal Engine. Without one, follow the plan and the engine's official documentation for the pinned version. Never install or upgrade an engine, toolchain or plugin without the owner's approval.
- Gameplay parameters come from `data/tuning.json` via the project's validated reader. Every key cites a numbered GDD section or live ruling. The designer must rule on tuning changes after the initial design is approved. Keep observed outcomes and test fixtures separate from inputs.
- Story variables shared by dialogue and game code live in `data/story_state.json`. Each entry has a `type` (`bool`, `int`, `float` or `string`), a matching `default` and a `source` citing a numbered GDD section or live ruling. Player-visible text carries a permanent line ID.
- Use a controlled clock and stable update order when simulating time. If the game uses randomness, use named seeded streams. Compare equivalent deterministic replays exactly. Capture external inputs and test explicitly documented invariants for device or service behavior outside the simulation. Use documented tolerances for formula or performance targets only.
- Preserve tests, fixtures, failure history and pinned inputs or seeds. Never weaken an assertion, skip a test or tune to turn a failure green. Keep excluded features out.
- Stop at two consecutive failures at the same stage. REVIEW and PLAYTEST count separately across sessions. Route design, tooling and ownership blocks separately per the workflow.
- Keep main playable. Scope commits to owned paths and inspect staged diff and status while others work. No external publishing is implied.
- For delivery, run `python3.13 scripts/harness.py check` **and** the full project suite from the plan. A structural check alone cannot certify a build. At handoff report the branch and revision, suite evidence, current board state, open GDD requests from the checker, unresolved blocks and the next eligible action.
