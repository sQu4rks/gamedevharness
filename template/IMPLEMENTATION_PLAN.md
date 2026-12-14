# Implementation plan

## Project contract

Fill this in before activating work. Follow the [workflow](docs/WORKFLOW.md) and [scenario contract](docs/SCENARIOS.md). Keep the delivery plan focused on engineering decisions. Cite game rules by section.

| Decision | Project choice |
|---|---|
| Engine or framework, pinned version and edition, toolchain, language, build tool and test add-on | |
| Binary asset storage and locking, such as Git LFS or Perforce, and which paths are binary | |
| Agent access to the editor, such as an engine MCP server: allowed or not, pinned version, one port per role and checkout, and the release check that keeps it out of shipped builds | |
| Target devices, input methods, performance budgets and accessibility | |
| Source layout, component ownership and code conventions | |
| Asset sources, permissions, import settings and export pipeline | |
| 3D modeling backend and pinned version, units, axes, pivots, naming, budgets per asset class, preview views and asset source, export and report paths | |
| Narrative format and pinned compiler version, story source, string table and compiled output paths, line-ID convention, launch and later languages, engine integration plugin and license | |
| Install, build, launch, editor and packaging commands | |
| Full suite command, positive success markers and negative self-check | |
| Controlled clock, randomness, deterministic state and external input capture | |
| Tuning reader, required types, valid ranges and source validation | |
| Save isolation, schema, compatibility, replay and cleanup commands | |
| Rendered checks, renderer or display used for screenshots, device tests and human sign-offs | |

For a new game without a suite, the first engineering card can establish the runner under the bootstrap rule. Mark commands that do not exist yet and name the responsible card.

## Milestones

Define M0's playable outcome or infrastructure proof, gate scenario, fixed inputs or seeds, assertions, target platforms and evidence location. Repeat for later milestones. Membership follows the board's Milestone column. A milestone closes only after its gate passes.

## Feature cards

Use a level-three heading beginning with the exact ID. State scope and explicit exclusions, GDD citations and numbered observable acceptance criteria. Record dependencies, systems and flags once in the board. Keep historical split-parent cards here with a criterion-to-child map.

```text
### F-NNN — Title
Design authority and scope
1. Given a stated setup and action, assert the visible outcome.
2. State the nearest boundary, refusal or recovery and how to observe it.
```

## Board

| Item | Milestone | Dependencies | Systems | Flags | State | Commit |
|---|---|---|---|---|---|---|
