# Game testing contract

Use the production game host and command path. Choose the evidence that fits the game. Keep deterministic simulation separate from device timing, remote services and live participants. Only require capabilities that apply to the approved scope. For each external dependency, name the input capture method, observable invariant or allowed range, and the live run needed to confirm it. A project may expose these capabilities directly or through a small test driver. The interface names below describe operations. Bind each to an actual API in the project contract.

| Capability | Required observation |
|---|---|
| Start and reset | Fresh world, named random streams seeded, explicit configuration, clean isolated saves |
| Submit an action | Recorded player input and acceptance or refusal at a defined step |
| Advance | Fixed simulation steps or turns without waiting on wall time |
| Observe | Canonical world state, ordered events, player-visible result and relevant metrics |
| Save, load and continue | Fresh host, restored time and stream state, same next action and later outcome |
| Tear down | Services reset, no leaked objects or cross-test state |

## Evidence that survives a restart

1. Pin planned actions and applicable seeds before measuring. Specify a limit and units for each metric from the card or design. Test exact boundaries and the closest representable neighbors.
2. Play through the configured entry point. Repeat from a fresh state on the same runtime. For deterministic behavior, compare canonical bytes and event order exactly. A stable end state can hide two wrong intermediate events.
3. If saves exist, checkpoint immediately before a transition. Continue once uninterrupted and once after loading in a fresh host. Compare the rest of the transcript, next action and later save. Keep a genuine old release fixture for migration. Pair a one-field invalid edit with a valid near-neighbor. Refusal must preserve the live world, its next action and subsequent reread.
4. Assert the measured bands in the scenario. Preserve the inputs, any seed, steps, runtime, source commit, fixture digest and expected vs observed outcome in the record. Link a small reproducible artifact by project-relative path. Scrub credentials, personal save data and machine paths. Document authorized storage and integrity checks for larger artifacts.
5. Confirm rendered claims using the actual viewport, input device or a named human checkpoint. Record resolution and relevant settings. A headless state probe cannot prove visibility, focus behavior, legibility or perceived timing.

Developer scenarios live in `tests/scenarios/features/`. The independent tester owns `tests/scenarios/playtest/` and `tests/scenarios/gates/`. The orchestrator handles exceptions. Add the scenarios to ordinary test discovery.

## Asset checks when the game has 3D models

Run asset checks in the full suite. Regenerate each export from its source with the pinned backend and compare it with the committed export, or with the canonical asset report the plan names. Assert bounds in engine units, pivot, names, triangle and material budgets, manifold status where required and gameplay dimensions against their tuning keys. Load every export through the engine's real import path. Rendered previews from pinned views support review but cannot prove that the asset loads or looks right in the game.

## Narrative checks when the game has a story

Run narrative checks in the full suite with the format and compiler pinned in the plan. Compile every story root and fail on any warning. Check that every line and choice has a unique, permanent line ID, that retired IDs stay retired and that story variables match `data/story_state.json` in name, type and default. Replay pinned choice paths through the game's own story runtime, selecting choices by line ID. Compare emitted line IDs, tags and final variables exactly across two runs. Across all paths every knot or scene and every ending must be reached, with no dead end. Save in the middle of a scene and continue in a fresh host. Confirm subtitles, speaker labels, cutscene skips and reading speed in the running game or with a named human checkpoint.

## Balance runs when the game calls for them

Use deterministic scripted policies representing different supported playstyles. Define allowed actions, starting inventory and disallowed state injection for each. Run all policies on the same pinned inputs or seeds. Emit one machine-readable result per attempt with policy version, build, inputs, any seed, relevant state changes and time to outcome. Distinguish a missed target from an unreachable prerequisite. Report each miss and plausible lever to design. Tuning requires a ruling and rerunning the original comparison.

## Reliable launch and tests

Resolve the same toolchain for play, editor and tests. Pin versions and check outputs positively. Require a fresh build where applicable, a real boot, nonzero executed cases, every expected suite and no skipped, dropped, flaky or failed cases. Fail on engine diagnostics even when the process exits zero. Test the runner in a disposable copy with an intentionally broken assertion, missing case, no-op launcher and invalid tuning input.

Use per-run logs and isolated save roots, a bounded watchdog and one writer per engine import or build cache. A focused run is useful evidence during diagnosis. The complete suite gates handoff. Keep timestamps for logs separate from simulation time.
