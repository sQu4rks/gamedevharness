---
name: narrative-ink
description: Write, compile and check Ink dialogue, mission and cutscene scripts with the inklecate compiler. Use for writer work when the implementation plan names Ink as the narrative format.
---

# Write dialogue in Ink

Read this together with the writer role. The role defines the principles and the delivery record. This skill covers Ink commands, conventions and pitfalls. Ink is inkle's scripting language for branching text. The language, compiler and reference runtime are MIT licensed. Engine plugins have their own licenses. Record each one in the plan.

## Setup

The plan pins the Ink release tag, for example `v1.2.1`, and the path to its `inklecate` binary. inklecate prints no version number, so record the release tag and a checksum of the binary. The v1.2.1 Linux release (`inklecate_linux.zip`) is a self-contained build that runs without a .NET runtime. Check the other platforms' archives for the pinned version. The behavior below was checked against v1.2.1 on Linux. The compiled JSON carries an `inkVersion` format number. The runtime refuses a story built by a newer format and warns on any mismatch, so the compiler and every runtime in the project must use the same Ink release. An engine plugin often bundles its own compiler and runtime. Check that they match the pin. Never install or upgrade inklecate, a plugin or a helper tool without the owner's approval.

## File layout

Record these paths in the plan. The defaults are:

- `narrative/ink/main.ink` is the root. It holds only global `VAR` declarations, `INCLUDE` lines and the entry divert.
- `narrative/ink/<act or area>/<scene>.ink` holds one mission, scene or cutscene script per file, included from the root.
- `narrative/strings/<lang>.json` maps each line ID to its text, one table per language. The source language table is generated.
- `narrative/strings/retired_ids.txt` lists deleted line IDs, one per line. It only grows.
- Compiled JSON is a build output, for example `build/narrative/main.json`. Do not commit it unless the plan says so. Engine plugins usually compile `.ink` on import. If the plan commits it, the suite recompiles and compares.

## Compile

```sh
inklecate -o build/narrative/main.json narrative/ink/main.ink
```

inklecate exits nonzero on an error but exits zero with warnings. It has no warnings-as-errors switch. The project check therefore treats every line starting with `WARNING:` or `TODO:` as a failure. With `-j` the output is a stream of JSON objects printed back to back, such as `{"compile-success": true}`, then `{"issues": [...]}` with the same prefixed strings, then `{"export-complete": true}`. Parse it object by object, not as one document. Warnings include an apparent loose end where the flow runs out, a blank choice and a read count used where a function call was meant. Add `-c` to count visits to every knot and stitch, which the reachability check needs. Use the same flags in the build and in the check.

## Structure

- One knot per mission or scene, named after it. Use stitches for its parts. Keep knot and stitch names stable, because saves and the game refer to them by path.
- The game enters a scene with `ChoosePathString("knot")` or `"knot.stitch"`. List every entry path in the mission or cutscene spec. Gather and choice labels cannot be entry points.
- End every branch with a divert, `-> DONE` or `-> END`. Prefer gathers (`-`) to rejoin branches over chains of diverts.
- Use tunnels (`->->`) for reusable exchanges that return to the caller. Use threads (`<-`) only when the plan's runtime and save tests cover them.
- A cutscene script is a linear knot with one line per beat and a tag for each staging cue, for example `#cue:door_opens`. The developer maps cues to engine events. Agree the cue names in the cutscene spec.
- Call game code through `EXTERNAL` functions only where the plan lists them. Give each one an Ink fallback function so the story runs in the compiler's player and in Inky.

## Line IDs

Use the convention of the MIT-licensed Ink-Localiser tool: a tag `#id:<file>_<knot>[_<stitch>]_<code>` at the end of each line of player-visible text and each choice, where `<code>` is four letters or digits unique within that knot or stitch. For example `Mara: The tide is turning. #id:harbor_dock_arrival_K3P9`. IDs use letters, digits and underscores only.

- Put a choice's ID inside the brackets so it belongs to the choice alone, for example `* [Ask about the map #id:harbor_dock_X7Q2]`. Give the output line its own ID.
- Write ID tags literally. A tag may contain inline logic in Ink, but an ID tag must not.
- The prefix only helps people find a line. A moved line keeps its ID even when the prefix no longer matches. Never regenerate IDs, for example with the tool's `--retag` option.
- Ink-Localiser can add missing IDs and export the tables. It rewrites the `.ink` files and needs the Ink compiler DLLs. Use it only after the owner approves and the plan pins it. Otherwise assign IDs by hand.

The project's narrative check enforces stability. It scans every `.ink` file outside comments and fails when a text or choice line has no ID or more than one, an ID repeats in any file, an ID from `retired_ids.txt` reappears, or an ID in the committed source table disappeared without being added to `retired_ids.txt`. The choice-path runner also fails when a line or choice reaches the player without an `#id:` tag, which catches text the static scan cannot see.

## String tables and localization

Generate the source language table from the sources as `{"<id>": "<text>"}`. Commit it. The game shows text from the table for the player's language and uses Ink for flow, tags and variables. The check fails when a translated table has an ID the source table lacks, or when a translation changes the set of `{placeholder}` names in a line. It reports missing translations by language. Translate whole lines. A line built with glue (`<>`), alternatives inside a sentence or text split across a choice's brackets cannot be translated or recorded as one line. Keep such constructs out of player-visible text. Voice-over files use the line ID as their name. Recording scripts and subtitle timing files are later work unless the plan says otherwise.

## Story variables

Declare every global with `VAR` in `main.ink`. Every `VAR` has an entry of the same name in `data/story_state.json`, and every entry has a `VAR`. The check reads each declaration with a pattern such as `^\s*VAR\s+(\w+)\s*=\s*(.+?)\s*(//.*)?$` and maps the literal to a registry type: `true` or `false` is `bool`, an integer is `int`, a number with a decimal point is `float` and a quoted string is `string`. Type and default must both match. A divert target as a `VAR` default has no registry type, so do not use one. Keep `LIST` declarations and `temp` variables inside Ink unless a ruling adds them to the registry. Use `CONST` for fixed story values, never for gameplay numbers.

## Test the story

- **Compile clean.** Every root compiles with the pinned flags and no warning.
- **Choice-path replay.** Pin each path as an entry path plus a list of choice line IDs, for example in `tests/scenarios/features/<card ID>/paths.json`. The runner selects each choice by ID and fails if that choice is not offered. A runner that uses indexes breaks silently when choices are reordered. Record the emitted line IDs, tags and final variables, and compare two runs exactly. Run the runner through the game's own Ink runtime where possible. `inklecate -p` reads 1-based choice numbers from standard input. With `-p -j` it prints each line's text and tags and each offered choice with its own tags as separate JSON objects, so a small runner can pick choices by ID through the compiler itself. Prefer the game's runtime for the suite, because it also covers external functions and save state.
- **Reachability.** Across all pinned paths, every knot and stitch has a visit count above zero and every ending is reached. A knot that only the game enters must appear in the spec's entry list. No path stops with neither choices nor an ending.
- **Variables.** Every variable is set or defaulted before a branch reads it, and the end state of each path matches the spec.
- **Save and load.** Save with the runtime's state JSON in the middle of a scene, load it in a fresh runtime and compare the rest of the path with an uninterrupted run.

The play-tester runs the same runner with independent paths under `tests/scenarios/playtest/`.

## Engine integration

Keep integration short here. Engine commands, editor setup and test launch belong to the engine skill (`engine-godot` or `engine-unreal`) when the project has one. Check every fact below in the pinned version.

- **Godot with godot-ink** (paulloz/godot-ink, MIT). Needs the Godot .NET edition and a C# project that imports `addons/GodotInk/GodotInk.props`. GDScript can call its story methods. It imports `.ink` files with the Ink compiler in the editor. Its build downloads the Ink release DLLs named in that props file, so the first build needs network access and the props file's Ink version must match the pin.
- **Godot with inkgd** (ephread/inkgd, MIT). A pure GDScript runtime that avoids .NET but runs slower. Its main branch targets Godot 3. Godot 4 support lives on a `godot4` branch without an official release. Pin a commit and get the owner's approval.
- **Unreal with Inkpot** (The Chinese Room, MIT). Actively released. Version 1.42.21 states Unreal Engine 5.7 or later and has built with 5.8. Earlier releases cover earlier engine versions. It imports `.ink` sources as story assets with its own bundled inklecate and runs a C++ port of the runtime. Its bundled inklecate is a framework-dependent .NET build, so the editor machine needs a matching .NET runtime. Check that its Ink version matches the pin.

The developer implements the story state reader, the runtime wiring and the string table lookup. The writer delivers sources, tables and checks.

## Pitfalls

- `RANDOM`, shuffle sequences and `LIST_RANDOM` use a story seed taken from the clock when the story starts. Call `~ SEED_RANDOM(n)` from a test entry, or set the runtime's story seed from the game's named stream, before every replay. The seed is saved with the state.
- Ink collapses and trims whitespace. Glue and inline logic can join or drop spaces between fragments. Check emitted lines in the replay transcript, not only the source.
- A `#` in text starts a tag. Escape a literal one with a backslash, `\#`.
- Loading a save keeps saved values only for variables the current story still declares and gives new ones their defaults. By default a variable still equal to its default is not saved, so changing a `VAR` default also changes old saves. Position and visit counts are stored by path, so renaming or removing a knot or stitch can break a save made inside it. Keep a genuine old save as a fixture and load it in the suite.
- The compiler's player and Inky always allow external function fallbacks, which hides a missing binding. The game's tests disable fallbacks so a missing binding fails.
- The game and Ink can both store a fact. Store each fact once. Story facts live in Ink variables declared in the registry.
