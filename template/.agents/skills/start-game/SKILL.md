---
name: start-game
description: Start a new game from an idea or design document. Use to define the first playable outcome, choose engineering and test conventions, and prepare the first milestone and feature cards before implementation.
---

# Start a game

Act as the main session. Read the project steering, GDD.md, IMPLEMENTATION_PLAN.md and docs/WORKFLOW.md. Inspect existing work first. Preserve the team's decisions. If the project is already underway, plan only the requested additions and use the implement skill for approved feature work.

## Discover the game

Ask for the missing decisions that change scope. Cover the intended player, core action and feedback, what ends or repeats a session, target devices and inputs, constraints, accessibility needs and explicit exclusions. Offer a small first playable outcome when the scope is broad. Separate firm requirements from proposals.

Delegate the concept to `game-designer`. Ask for a concise design proposal that fits the GDD headings, including a complete player loop, edge cases, failure and recovery, scope boundaries and observable success. Distinguish proposed values from established ones. Return it for the human owner to adopt in GDD.md. Never treat blank prompts as approvals or use rulings to create an entire missing design.

## Prepare the delivery plan

Use the adopted design. Ask `developer` for a read-only feasibility assessment of engine, language, target platforms, build commands, automated tests, runtime isolation and costly dependencies. When the owner chooses Godot or Unreal Engine, the developer reads the matching engine skill for what can run without a window, how tests fail and what needs a display or device. If the game needs 3D models, ask `modeler` to compare the available backends, such as Blender and Sculta, and recommend one with its version, units, axes, budgets and asset paths. If the game has a story, run the `story-interview` skill with the owner first, so docs/narrative/FOUNDATION.md and a draft for GDD §8 exist. Then ask `writer` to fill any open structure with clearly labelled proposals and to recommend the dialogue format, such as Ink, with its pinned compiler, file paths, line-ID convention and launch languages. The human adopts the story in GDD.md. Ask `play-tester` to propose how to observe the player outcome and replay failures. Mark assumptions and missing tools. Avoid installing packages, creating accounts or choosing a distribution channel on the user's behalf.

Write the project contract and smallest coherent milestone into IMPLEMENTATION_PLAN.md. State what can run headlessly and what needs rendered, device or human evidence. Define the seed or input set, target metrics, platform matrix and gate before the first build. Include measurement units and target citations.

Decompose work into narrow cards with unique IDs, named systems, dependencies and concrete pass conditions. Include a no-brief bootstrap card when the project has no runner. Flag model work `asset` and give it its own card ahead of the gameplay card that uses it. Flag story work `narrative` the same way. Split each cutscene into a `narrative` card for script and beats, an `asset` card and a developer card for engine work. Keep gameplay and content work behind the necessary checks. Plan one complete player loop before expanding content. End each milestone with its own gate row. Use the exact table in the plan and the conventions in docs/WORKFLOW.md.

## Verify readiness

Request an independent planning check from `reviewer` for missing criteria, exclusions, impossible gates, conflicting dependencies and untestable assumptions. This is advice only. It cannot supply a feature verdict. Resolve or disclose any blockers.

Run `python3.13 scripts/harness.py index` after design changes, then `python3.13 scripts/harness.py check` and `python3.13 scripts/harness.py next`. Report the first playable outcome, unresolved human decisions, runtime prerequisites and first eligible card. A fresh project needs a reviewed Git baseline on main before feature work. Respect the user's scope. Proceed to the implement skill only when implementation was requested and prerequisites hold.
