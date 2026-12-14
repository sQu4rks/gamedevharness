# GameDevHarness

GameDevHarness is a starting point for building a new game with AI agents. You bring an idea and choose the engine, language, target devices and creative direction. The harness supplies a way to turn that idea into a playable milestone, divide the work among six specialist subagents and verify what they deliver.

**Start with [setup](#set-up-a-new-game)** if you are creating a project. Read [the development flow](#how-a-feature-moves-through-the-team) to see how the agents work together.

## Set up a new game

You need Git, Python 3.13 or newer and an agent host. The installer and project checks use only the Python standard library. The package includes project files for Codex and Claude Code. Other hosts can use the same role instructions in separate sessions.

From the root of this repository, choose a new sibling directory for the game. Replace `MyGame` with your project folder.

```sh
python3.13 setup_harness.py ../MyGame --dry-run
python3.13 setup_harness.py ../MyGame
cd ../MyGame
git init -b main
python3.13 scripts/harness.py check
```

On Windows you can use `py -3.13` in place of `python3.13`. Both the distribution and installed projects pin Python 3.13 in `.python-version`. If you use uv, `uv run --no-project --python 3.13 python` also works as the command prefix. This is the runtime for the harness tools. Your game's implementation language remains your choice.

The installer previews or copies a fixed set of files, including hidden agent directories. It refuses collisions before writing and leaves Git, package installation and engine setup to the project. If you already have a project with conflicting files, generate into an empty sibling and merge what you need deliberately.

A fresh installation reports **SETUP REQUIRED**. The empty board, tuning and story state registries and decision log are intentional. The project has no preselected game, runtime or test suite.

Open **the new game's directory** in your agent host. Start a fresh session with project instructions, skills and subagents enabled. Confirm the host can see all six roles before delegating work.

| Intent | Codex | Claude Code |
|---|---|---|
| Turn a concept into a plan | `$start-game` | `/start-game` |
| Start the next eligible feature | `$implement next` | `/implement next` |
| Select or resume a specific card | `$implement F-001` | `/implement F-001` |
| Capture the story from the owner | `$story-interview` | `/story-interview` |

You can also ask the main session in plain language to use the project's **start-game** or **implement** skill. The host runs the agents. The Python commands validate local files and recommend the next action. They do not call an AI service, launch a game or merge branches.

## From an idea to the first playable build

1. **Describe the experience.** Tell the main session what the player does, who the game is for, where it should run and what is outside scope. Bring any existing design notes. Use [start-game](template/.agents/skills/start-game/SKILL.md) to identify the few decisions that affect the first playable build.
2. **Approve the design.** The game-designer proposes a player loop, feedback, failure and recovery, accessibility constraints and measurable outcomes. The human owner adopts the design in [GDD.md](template/GDD.md), the Game Design Document. Keep the version line and numbered sections. The owner controls edits and exclusions.
3. **Choose the technical approach.** The developer assesses the engine, platform, tools, asset pipeline and tests. The play-tester identifies what can be checked automatically and what needs a device or human. Put the decisions and exact commands in the [implementation plan](template/IMPLEMENTATION_PLAN.md).
4. **Define the first milestone.** Describe the smallest complete player journey. Pick inputs or seeds, measurable assertions and an end-to-end scenario. This checkpoint is the **milestone gate**. Divide the work into small feature cards that each state scope, design references and testable outcomes. The reviewer challenges omissions before implementation starts.
5. **Establish a baseline.** Run the checks below from the game root. Inspect the plan and commit the agreed starting files. The initial setup can be reviewed and committed before any gameplay exists.

```sh
python3.13 scripts/harness.py index
python3.13 scripts/harness.py check
python3.13 scripts/harness.py next
git status --short
git add -- .python-version .agents .claude .codex AGENTS.md CLAUDE.md GDD.md IMPLEMENTATION_PLAN.md data docs scripts
git diff --cached --stat
git commit -m "chore: establish project design and development workflow"
```

For a new game without a runner, make the first card a `no-brief` engineering card. It must establish a real test entry point, verify that an intentionally failing case makes the command fail and document how to run the game. Record the missing initial baseline. The new command must pass during BUILD, independent REVIEW and PLAYTEST. Every later feature starts with a passing full suite on main.

## Who does what

The **main session is the orchestrator**. It selects one card, checks dependencies, delegates each stage, arbitrates ownership, verifies evidence and integrates the result. It keeps the implementation and independent sign-offs in separate hands.

| Subagent | During planning | During delivery |
|---|---|---|
| [game-designer](template/.claude/agents/game-designer.md) | Proposes the player experience and scope | Writes feature briefs, resolves design gaps and approves tuning changes |
| [developer](template/.claude/agents/developer.md) | Assesses tools, platforms and feasibility | Implements the card, adds acceptance tests and fixes confirmed issues |
| [modeler](template/.claude/agents/modeler.md) | Recommends a modeling backend, units, budgets and asset paths | Builds and fixes `asset` cards: model sources, exports, previews and asset reports |
| [writer](template/.claude/agents/writer.md) | Proposes what the story foundation leaves open, a dialogue format, line-ID convention and languages | Builds and fixes `narrative` cards: story sources, line IDs, string tables, story state and canon |
| [reviewer](template/.claude/agents/reviewer.md) | Challenges assumptions and missing acceptance criteria | Independently runs the build, checks the diff and tries to disprove its claims |
| [play-tester](template/.claude/agents/play-tester.md) | Defines how to measure player outcomes | Exercises real interactions, probes edge cases, records metrics and runs gates |

Each handoff names the checkout, base and candidate revisions, feature ID, design citations, allowed paths, commands and required evidence. If automatic delegation is unavailable, assign separate sessions or people the linked role instructions. The implementer cannot supply an independent verdict. Planning feedback never counts as a completed feature review.

## How a feature moves through the team

The [implement skill](template/.agents/skills/implement/SKILL.md) runs one card at a time. The full operating procedure, including exact result lines, is in [WORKFLOW.md](template/docs/WORKFLOW.md).

```mermaid
flowchart TD
    Pick[Select or resume a card] --> Brief[BRIEF · game-designer]
    Pick -->|no-brief engineering| Build[BUILD · developer]
    Brief --> Build
    Build --> Review[REVIEW · reviewer]
    Review -->|PASS| Play[PLAYTEST · play-tester]
    Review -->|FAIL| Count{Second failure at this stage?}
    Play -->|FAIL| Count
    Count -->|No| Fix[FIX · developer]
    Fix --> Review
    Count -->|Yes| Stop[Stop and split or escalate]
    Play -->|PASS| Merge[MERGE · orchestrator]
    Merge --> Verify[Verify main and update the board]
    Verify -->|Milestone complete| Gate[Run the milestone gate]
```

1. **BRIEF.** Resolve the player-visible behavior and edge cases. Identify affected systems, design authority and tuning keys. Only explicitly marked engineering work can skip this stage.
2. **BUILD.** The developer builds, the modeler on a card flagged `asset` or the writer on a card flagged `narrative`. Work on `feature/<ID>` in an isolated checkout. Map each acceptance criterion to a named test or scenario. Record the tested code revision and full suite result.
3. **REVIEW.** A separate reviewer runs the suite, checks actual assertions and recomputes a boundary or challenges an engineering assumption. Major findings require a fix.
4. **FIX.** Preserve the failure case, correct the issue and rerun the suite. Any material change needs a new review. A playtest fix or missing hook receives a focused review of the changes plus the full suite.
5. **PLAYTEST.** Drive the real player path. Measure results against agreed targets, make at least three hostile attempts and replay controlled inputs. Record what could only be verified on a device or by a person.
6. **MERGE.** Require both independent passes on the tested code, all criteria covered, a green branch and no unresolved major issues. Integrate on main, record the actual merge hash, mark the board row done and rerun checks after the board update.

Every stage appends evidence to one [feature record](template/docs/features/TEMPLATE.md). Resume from the latest valid exit artifact. The record keeps failed attempts and the history of fixes.

## How decisions and failures are handled

**Design authority** runs from the human-owned GDD through [live design rulings](template/docs/rulings.md) and the plan to the implementation. A ruling answers a specific gap. A correction links both entries, changes only the necessary clauses and preserves history. The generated index distinguishes open, resolved and moot human edit requests.

| Situation | Response |
|---|---|
| Missing rule or unclear behavior | The designer cites existing authority or writes a numbered ruling. Publish it on main and refresh the feature branch. |
| Missing tool or observation | The developer adds a hook. Review the change independently and return to the interrupted stage. |
| Someone needs to change a tester-owned scenario | The orchestrator records an explicit file-specific arbitration. Never weaken a test to pass. |
| REVIEW or PLAYTEST fails twice in succession at that stage | Stop. Preserve the evidence and split the scope or escalate to the owner. A pass at the other stage does not reset the count. |
| A milestone gate fails | Open a dedicated correction card against the failed assertions. After the fix, a second gate failure goes to the owner. |
| The integrated build regresses | Stop new work. Use the [recovery procedure](template/docs/WORKFLOW.md) appropriate to the existing dependents and passed gates. |

The board uses milestone IDs starting at `M0`, feature IDs such as `F-001` and a closing `M0-GATE` row. A dependency on a milestone requires its gate. Cards move through `open`, `active`, `blocked`, `stopped` and `done`. The default is serial delivery. Up to three `P` cards may run concurrently in separate checkouts when the systems they touch are disjoint. Inspect each branch's record before resuming.

## Connect your engine and test runner

The [scenario contract](template/docs/SCENARIOS.md) describes capabilities to bind to the game. A terminal command, a gamepad action and an automated input can all drive a production command path. Use the approach that fits the project.

- Provide one command for the complete suite. Verify actual startup, positive case counts and expected suites. Fail on missing, skipped or failed cases. Use isolated saves and logs.
- Use controlled simulation time and named seeded random streams when applicable. Compare deterministic state and ordered events exactly. For external services or device-specific behavior, record inputs, define observable invariants and keep the required live checks explicit.
- Store numeric and Boolean gameplay inputs in `data/tuning.json`. Each entry has a `value` and a `source` containing a live ruling ID or numbered GDD section. The game supplies a typed reader that checks required keys, valid ranges and cross-key constraints. Measurements and test fixtures stay separate.
- Keep developer acceptance scenarios under `tests/scenarios/features/` and independent scenarios under `tests/scenarios/playtest/` and `tests/scenarios/gates/`. Document platform-specific paths if the engine requires a different layout.
- When a milestone closes, the play-tester runs every pinned input on main and writes a [gate report](template/docs/features/GATE_TEMPLATE.md). For release, include installation, packaging, supported devices, accessibility, save compatibility and human playability checks relevant to the game.

## Game engines

The harness never picks an engine. When the plan names one the harness knows, the developer, reviewer, play-tester and modeler read its skill for commands and pitfalls. For any other engine they follow the plan and the engine's official documentation.

| Engine | Skill | Covers |
|---|---|---|
| [Godot 4](https://godotengine.org/) | [engine-godot](template/.agents/skills/engine-godot/SKILL.md) | Headless runs and exports, GUT or GdUnit4, fixed steps and seeded streams, glTF import, what a headless run cannot render, optional community MCP servers |
| [Unreal Engine 5](https://www.unrealengine.com/) | [engine-unreal](template/.agents/skills/engine-unreal/SKILL.md) | Builds and automation tests without a UI, binary assets and locking, Interchange and FBX import, the official Unreal MCP with one editor per role, evidence from the command line and no MCP in shipped builds |

To add an engine, create `template/.agents/skills/engine-<engine>/SKILL.md` with the same sections, add it to `SKILLS` in [sync_agents.py](template/scripts/sync_agents.py) and regenerate the mirrors.

## 3D models and modeling backends

The modeler role holds principles that apply to every tool: reproducible sources, units and pivots, gameplay dimensions from tuning, budgets, topology, stable names, determinism, evidence and provenance. Tool-specific commands and pitfalls live in one skill per backend, which the role reads for the backend named in the plan.

| Backend | Skill | Suited to |
|---|---|---|
| [Blender](https://www.blender.org/) | [modeling-blender](template/.agents/skills/modeling-blender/SKILL.md) | Organic shapes, characters, rigging, animation, texture baking and cleanup of existing assets |
| [Sculta](https://github.com/wrong-nebula/sculta) | [modeling-sculta](template/.agents/skills/modeling-sculta/SKILL.md) | Watertight hard-surface props, modular pieces and parametric families with GPU-free previews |

To add a backend, create `template/.agents/skills/modeling-<backend>/SKILL.md` with the same sections, add it to `SKILLS` in [sync_agents.py](template/scripts/sync_agents.py) and regenerate the mirrors. Flag model work `asset` on the board, for example `| F-002 | M0 | F-001 | models | asset | open | - |`. `next` marks such a card so the orchestrator hands BUILD to the modeler.

## Story and dialogue

The writer role holds principles that apply to every dialogue format: the human owns the story, a canon register, story variables declared in `data/story_state.json`, permanent line IDs, localization-safe text, accessible subtitles and skippable cutscenes, sound branching and provenance. Format-specific commands and pitfalls live in one skill per format, which the role reads for the format named in the plan.

| Format | Skill | Suited to |
|---|---|---|
| [Ink](https://github.com/inkle/ink) | [narrative-ink](template/.agents/skills/narrative-ink/SKILL.md) | Branching dialogue, missions with choices and cutscene scripts, with plugins for Godot and Unreal |

Each entry in `data/story_state.json` names a story variable with its `type` (`bool`, `int`, `float` or `string`), a `default` of that type and a `source` citing a numbered GDD section or live ruling. `check` validates it like the tuning registry. An empty registry is valid. Templates for the story foundation, the canon register and mission and cutscene specs are in `docs/narrative/`.

Start story work with the [story-interview](template/.agents/skills/story-interview/SKILL.md) skill (`$story-interview` in Codex, `/story-interview` in Claude Code). The main session interviews the owner in short rounds about premise, tone, themes, characters, world, structure and production scope. It records the answers in the owner's words in `docs/narrative/FOUNDATION.md`, separates decided answers from open questions and drafts GDD §8 for the owner to adopt. The interview stays in the main session because subagents cannot talk to the owner. The writer then builds the outline and specs on top of it.

Flag story work `narrative` on the board, for example `| F-003 | M0 | - | dialogue | narrative | open | - |`. `next` marks such a card so the orchestrator hands BUILD to the writer. Split a cutscene into a `narrative` card for script and beats, an `asset` card and a developer card for engine work. A card cannot carry both `asset` and `narrative`. To add a format, create `template/.agents/skills/narrative-<format>/SKILL.md` with the same sections, add it to `SKILLS` in [sync_agents.py](template/scripts/sync_agents.py) and regenerate the mirrors.

## Everyday commands

Run these inside the **game project**.

| Command | Effect |
|---|---|
| `python3.13 scripts/harness.py check` | Verify design, tuning and story state references, generated index, role mirrors, dependencies, splits, stage order and failure counts. Show open design edits. |
| `python3.13 scripts/harness.py next` | Report the eligible card, resume point, block, stop, due gate or completion. |
| `python3.13 scripts/harness.py index` | Validate the design, tuning and story state inputs, then regenerate `data/spec_index.json`. Commit the index with its source changes. |
| `python3.13 scripts/sync_agents.py` | Detect differences between host definitions. Add `--write` to regenerate derived files after reviewing the editable sources. |

A structural pass verifies recorded state in the current checkout. It cannot authenticate a verdict, prove that a Git hash exists, check other worktrees or show that the game runs. The orchestrator verifies those directly before integrating.

## Maintain and share the harness

This **distribution repository** contains [the installer](setup_harness.py), [project files](template/), [automated checks](tests/) and [review findings and recommendations](docs/REVIEW.md). The installed game is independent of this repository.

Edit [AGENTS.md](template/AGENTS.md), [skill definitions](template/.agents/skills) and [role definitions](template/.claude/agents) in the template. Regenerate `CLAUDE.md`, the Claude skills and the [Codex roles](template/.codex/agents). Run the distribution tests from this root.

```sh
python3.13 template/scripts/sync_agents.py --write
python3.13 -m unittest discover -s tests -v
```

Share the repository or build an archive from a reviewed commit. Git includes the hidden agent directories and omits local caches and repository metadata.

```sh
git archive --format=zip --prefix=GameDevHarness/ -o ../GameDevHarness.zip HEAD
```
