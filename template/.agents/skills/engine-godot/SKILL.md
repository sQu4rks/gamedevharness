---
name: engine-godot
description: Build, run, test and export a Godot 4 game from the command line. Use for developer, reviewer, play-tester and modeler work when the implementation plan names Godot as the engine.
---

# Build with Godot

Read this together with your role. The role defines the principles and the evidence. This skill covers Godot 4 commands and pitfalls. The plan's project contract binds each capability in the [testing contract](../../../docs/SCENARIOS.md) to a real API. This skill suggests how, but the plan decides.

## Setup

The plan pins the exact Godot version, the edition and the executable path. The standard edition runs GDScript. The .NET edition is a separate download and is needed for C#. Check the binary with `godot --version` before work and compare the full string, including the edition. Never install or upgrade Godot, export templates, the .NET SDK or a test add-on without the owner's approval. Options and project settings change between 4.x releases. Look them up with `godot --help` and the class reference for the pinned version before relying on them.

The commands and behavior below were checked against Godot 4.8-stable (standard edition on Linux), GUT 9.7.1 and GdUnit4 6.2.3. Recheck anything marked as version-dependent on the pinned versions.

For the .NET edition, build the C# solution before a run. `godot --headless --build-solutions --quit` does it through the editor. A plain `dotnet build` also works when the plan names it.

## Project files

- Keep scenes and resources as text `.tscn` and `.tres`. They diff and merge. Binary `.scn` and `.res` files do not.
- Ignore `.godot/`. It holds the import cache, the global class cache and editor state. The editor's generated `.gitignore` lists `.godot/` and `/android/`.
- Commit every `<asset>.import` file next to its source. It holds the import options and the resource UID.
- Godot 4.4 and later write `<file>.uid` files next to scripts and shaders. Commit them with the file they belong to. A missing `.uid` breaks `uid://` references in other files. Check which files the pinned version writes after a first import.
- Commit `export_presets.cfg` when the plan has export presets. Since 4.1 credentials go to `.godot/export_credentials.cfg`, which stays ignored.
- Keep `project.godot` under review. The editor rewrites it when settings change, so commit only intended changes.

## Command line runs

Run every command from the project root or with `--path`. Use the same binary for play, editor and tests.

```sh
godot --headless --path . --import                       # import assets, build caches, quit
godot --headless --path . -s res://tests/run_suite.gd -- --out=/tmp/run1
godot --headless --path . --check-only -s res://tests/run_suite.gd
godot --headless --path . --export-release "Linux" build/linux/game.x86_64
```

- A fresh clone has no `.godot/`. Run `--import` before tests, or `class_name` lookups and imported resources fail. `--import` exists in recent 4.x releases. On an older pinned version check `--help` and use `--editor --quit` if it is missing. Allow one import or export at a time per checkout.
- `--headless` sets the headless display driver and the dummy audio driver. Use it for every suite run that does not need pixels.
- A script run with `-s` must extend `SceneTree` or `MainLoop`. End it with `quit(exit_code)`. Read your own arguments after `--` with `OS.get_cmdline_user_args()`.
- `--quit` stops after the first iteration and `--quit-after N` after N iterations. Use them as a watchdog for scene launches, together with a wall-clock timeout in the suite command.
- `--export-release` and `--export-debug` need the export templates for the pinned version and a preset in `export_presets.cfg`. A relative output path is relative to `project.godot`, not to the working directory, and the target folder must exist.
- `--log-file <path>` writes a per-run log. Give each run its own file.

The exit code alone is not evidence:

- A runtime error in a `-s` script prints `SCRIPT ERROR:` and aborts the current function, so a later `quit()` never runs. Without a watchdog the process hangs. With `--quit-after N` it exits 0. Always wrap runs in a wall-clock timeout and treat a timeout as a failure.
- `push_error()` prints `ERROR:` and the process still exits with whatever code `quit()` gives.
- A parse error makes `--check-only` exit 1. Run it on every test entry script before the suite.

The suite command must scan the run's output and fail on lines starting with `ERROR:` or `SCRIPT ERROR:`, and on `SHADER ERROR:`. Treat these exit messages as teardown failures: `ObjectDB instances were leaked at exit`, `RID allocations of type`, `Leaked instance dependency` and `Pages in use exist at exit`. Name any allowed warning explicitly in the plan, such as the V-Sync warning under a virtual display.

## Test runner

The plan picks one runner. Each one needs a wrapper that checks the result positively.

- **GUT** (`addons/gut`): `godot --headless --path . -d -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit -gjunit_xml_file=<run>/results.xml`. It returns 1 on failures. Pending tests, tests without an assert (marked risky) and a run that finds no tests at all exit 0. The JUnit file records `skipped` per suite and `assertions` per test case, which the wrapper can check.
- **GdUnit4** (`addons/gdUnit4`): `godot --headless --path . -d -s res://addons/gdUnit4/bin/GdUnitCmdTool.gd --ignoreHeadlessMode -c -a res://tests -rd <run>/report`. Under `--headless` it refuses to run and exits 103 unless `--ignoreHeadlessMode` is given. Without `-c` it stops a suite at its first failure. It returns 100 for failures and 101 for warnings. Skipped tests and a run with no tests exit 0. The JUnit report is written to `<run>/report/report_<n>/results.xml`. Treat every nonzero code as a failure. Write test functions on several lines. Its parser cannot read some one-line function bodies.
- **Custom runner**: a `SceneTree` script that loads the scenario files, runs each case on a fresh world and quits with a nonzero code on any failure. It suits small projects and keeps the dependency count at zero.

Whatever the runner, the wrapper reads the JUnit XML or the runner's own result file and fails when the case count is zero, an expected suite is missing, or any case is skipped, pending, risky or errored. Pin the add-on version in the plan and commit it under `addons/`. Test the wrapper with a broken assertion, a deleted case and an invalid tuning file, as the testing contract asks.

## Determinism

- Keep game rules in plain scripts that take an explicit step or delta. Call them from `_physics_process` in play and from a loop in tests. Never read `Time` or the frame delta inside rule code.
- Set `physics/common/physics_ticks_per_second` in the project and record it in the plan. `--fixed-fps <fps>` disables real-time synchronization for a whole launched scene. Use it when a test must run real scenes frame by frame.
- Physics engine results are not guaranteed identical across machines or versions. Do not let a scored rule depend on a physics contact unless the plan defines a tolerance.
- Use one `RandomNumberGenerator` per named stream, seeded from the run's configuration. Save `seed` and `state` together. Setting `seed` resets `state`, so restore `seed` first and `state` second. Never call the global `randi()`, `randf()` or `randomize()` in game code.
- Iterate dictionaries in a defined order when the order reaches state or events. Serialize canonical state with sorted keys, for example `JSON.stringify(state, "", true)`.

## Tuning reader

Load `data/tuning.json` once at startup through one loader. Use `JSON.new()` and `parse()` so the error line and message reach the log. `JSON.parse_string()` only returns null. JSON numbers arrive as `float`, so check integers explicitly and convert. Validate every required key, its type and its range against the plan. Refuse unknown keys. On failure push an error, quit with a nonzero code in tests and keep no partial state. When tuning is read from `res://`, an export includes it only if the preset's filters keep `.json` files. Check this in the exported build.

## Test hooks for the play-tester

- Drive input through the real input map. Build an `InputEventAction` with `action` and `pressed`, or a key or mouse event, and pass it to `Input.parse_input_event()`. Input accumulation is on by default. Call `Input.flush_buffered_events()` or advance a frame before you observe. Events injected this way reach `_input` and `_unhandled_input` in headless mode, despite GdUnit4's general warning about headless input.
- Expose one small test driver, such as an autoload that is only active with a test argument. It resets the world, submits actions, advances N fixed steps, returns canonical state and the ordered event list, and saves or loads. Keep it out of release behavior and list it in the plan.
- Isolate saves per run. Prefer a save root the game reads from its arguments, such as `-- --save-root=<run>/saves`. On Linux, `XDG_DATA_HOME` also moves `user://`, but it moves the editor data folder with it, including export templates. Use it only for test runs. `application/config/use_custom_user_dir` changes the folder name, not the isolation.
- For save, load and continue, launch a second fresh process on the saved file. Reloading inside the same process does not prove a fresh host.

## glTF import from the modeler

Godot is right-handed and Y-up with -Z as camera forward. glTF uses the same axes, and assets face +Z. One glTF unit is one meter, which is one Godot unit. Keep `nodes/root_scale` at 1 unless the plan says otherwise.

- Import options live in the `.import` file, for example `nodes/root_type`, `nodes/apply_root_scale`, `meshes/generate_lods` and per-node or per-mesh settings under `_subresources`. Commit the `.import` file with the export. Change options in the file or through a reviewed editor session, then run `godot --headless --path . --import`.
- Node name suffixes create nodes on import: `-col`, `-convcol`, `-colonly` and `-convcolonly` for collision, `-noimp` to drop a node, `-occ`, `-navmesh`, `-rigid` and `-loop` for looping animation. Agree the names with the modeler in the plan. Check whether the pinned version has `nodes/use_node_type_suffixes` and how it is set.
- The asset check loads every export through the real import path. Instantiate the scene in a headless test and assert node names, mesh bounds as an `AABB` in engine units, collision shapes, material count and the gameplay dimensions in tuning.

## Rendered evidence

Headless mode uses a dummy renderer. Reading a viewport texture returns null and logs an `ERROR:` line, `RenderingServer.frame_post_draw` never fires, shaders do not run and visibility notifiers never report a node on screen. State, input handling and logic can be checked headlessly. Pixels, visibility, legibility and perceived timing cannot.

For screenshots, run without `--headless` on a real display or a virtual framebuffer, at a fixed window size:

```sh
xvfb-run --auto-servernum godot --path . --rendering-driver opengl3 \
  --audio-driver Dummy --resolution 1280x720 -- --capture=<run>/shots
```

Pass `--audio-driver Dummy` on machines without a sound device, or the audio driver logs `ERROR:` lines that fail the log scan. On a Linux server Xvfb with Mesa's llvmpipe software rasterizer works with the `opengl3` driver. Capture after `await RenderingServer.frame_post_draw` with `get_viewport().get_texture().get_image().save_png(path)`. `--write-movie <file>.png` records numbered frames at a fixed frame rate and needs a renderer too. Record the renderer, driver, resolution and GPU or software rasterizer with each image. Software rendering can differ from the target devices, so the plan names which rendered claims need a real device or a human checkpoint.

## Optional: community MCP servers

Godot has no official MCP server. Community servers exist, for example Coding-Solo/godot-mcp on GitHub, which launches the editor, runs the project and returns debug output. Use one only when the plan allows it and pins its version. Installing it and configuring the host's MCP servers belong to the owner.

- A live editor or game session is a sketchpad. Copy what you keep into committed scripts, scenes and `.import` files. Only the command line suite run counts as evidence, and the reviewer repeats it.
- Tools that run code or edit scenes act with the user's permissions. Do not let one save over scenes or `project.godot` without the card asking for it.
- Never copy server or plugin code into the game without checking its license.

## Pitfalls

- An editor left open on the same checkout rewrites `project.godot`, `.import` and `.uid` files and races a headless import. Close it before suite runs.
- Renaming or moving a file outside the editor can leave stale UIDs. Move the `.import` and `.uid` files with it and run an import.
- `@onready` and `_ready` do not run until a node enters the tree. Add test scenes to the tree before asserting.
- `queue_free()` takes effect at the end of the frame. Advance a frame before checking for leaks.
- Export templates must match the editor version exactly. Do not trust the export's exit code alone. Check that the output file exists, is fresh and launches.
