---
name: engine-unreal
description: Build, test, import and observe an Unreal Engine 5 game from the command line. Use for developer, reviewer, play-tester and modeler work when the implementation plan names Unreal Engine as the engine.
---

# Work in Unreal Engine 5

Read this together with your role. The role defines the principles and the evidence. This skill covers Unreal commands, project files and pitfalls. Flags and APIs change between releases. Where this file says "check in the pinned version", confirm the name in that version's documentation or engine source before relying on it.

## Setup

The plan pins the engine version and whether it is an installed launcher build or a source build at a named tag or changelist. It also pins the toolchain, such as the Visual Studio and MSVC versions, Xcode or the clang toolchain for Linux, and the platform SDKs. Check them before work. Never install or upgrade the engine, a toolchain or an SDK without the owner's approval. Unreal's EULA and royalty terms are the owner's decision. Agents never accept a license.

## Project files and version control

- `<Game>.uproject`, `Config/*.ini` and `Source/` are text. Review them as ordinary diffs.
- `Content/` holds binary `.uasset` and `.umap` files. Store them with Git LFS or Perforce as the plan states.
- Never commit `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/` or generated IDE project files.
- Binary assets cannot be merged. Only one card edits an asset at a time. Use LFS locks or Perforce checkouts as the team policy states, and list touched assets in the handoff.
- Use World Partition with one file per actor so map edits by different cards land in separate files.

## Build and run without a UI

Use absolute paths. Build the editor target and the game the same way every time:

```sh
<Engine>/Engine/Build/BatchFiles/Build.bat <Game>Editor Win64 Development \
  -Project="<abs>/<Game>.uproject" -WaitMutex
<Engine>/Engine/Build/BatchFiles/RunUAT.bat BuildCookRun -project="<abs>/<Game>.uproject" \
  -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive -archivedirectory="<abs>/out"
```

On Linux and macOS use `Build.sh` and `RunUAT.sh` from the matching folders. Run the editor without UI through `UnrealEditor-Cmd`. A commandlet runs with `-run=<Name>`:

```sh
UnrealEditor-Cmd "<abs>/<Game>.uproject" -unattended -nullrhi -nosplash -nopause \
  -stdout -FullStdOutLogOutput -abslog="<run>/editor.log" -run=<Commandlet>
```

`-unattended` suppresses dialogs that would otherwise hang a run. `-nullrhi` disables rendering. Epic's reference lists the stdout option as `fullstdoutlogoutputs`, so check the spelling in the pinned version.

## Tests

The plan picks the frameworks:

- Automation Spec (`BEGIN_DEFINE_SPEC`, `Describe`, `It`) or simple automation tests in C++ for unit and feature tests.
- Functional Tests placed in a test map for gameplay through the real level.
- Editor tests in Python where the Python plugin is enabled.
- Gauntlet through `RunUAT RunUnreal` for full sessions of a cooked game, client or server.

Run tests in a fresh process with a per-run report:

```sh
UnrealEditor-Cmd "<abs>/<Game>.uproject" -unattended -nullrhi -nosplash -nopause -stdout \
  -abslog="<run>/editor.log" -ReportExportPath="<run>/report" \
  -ExecCmds="Automation RunTests <Game>.;Quit" -TestExit="Automation Test Queue Empty"
```

Epic's page writes the command as `Automation RunTest` and also accepts `Group:<name>` filters. Use the form the pinned version accepts. The exit code alone does not prove success. The suite wrapper must:

- Read the JSON report in `-ReportExportPath` and fail when it is missing, when zero tests ran, when the expected test count or suite list differs, or when any test failed, was skipped or did not run. Check the report's field names in the pinned version.
- Scan the log and fail on `Error:` lines, `Ensure condition failed`, crashes and the warning categories the plan bans, even at exit 0.
- Delete or isolate earlier reports so a stale report never passes a new run.

## Determinism

- Run the simulation on a fixed step. `-UseFixedTimeStep` with `-FPS=<n>` fixes the engine tick, and `-deterministic` is a shortcut for `-UseFixedTimeStep -FixedSeed`. Prefer a game-owned fixed-step loop that the test driver can advance explicitly.
- Use one `FRandomStream` per named stream with an explicit seed from configuration. Never call `FMath::Rand`, `FMath::FRand` or `rand` in game logic. `-FixedSeed` only sets unseeded streams to 0.
- Chaos physics is not guaranteed to replay bit-exactly across machines, frame rates or thread counts. Keep authoritative rules out of physics or document the tolerance in the plan.
- Order events by simulation step and a stable sequence number, never by actor iteration order or wall time.

## Tuning reader

Read `data/tuning.json` at startup with `FJsonSerializer` or `FJsonObjectConverter` from the JsonUtilities module, or import it into a DataTable or DataAsset through a validating step. `FJsonObjectConverter` ignores unknown keys and leaves missing fields at their defaults, so check the key set, every type and every range yourself. Fail startup with a clear log error on any bad value. In a packaged build, stage the file as a non-asset directory and test the cooked game reads it.

## Play-tester hooks

- Drive player input through Enhanced Input. `InjectInputForAction` on the local player's Enhanced Input subsystem feeds actions through the same mappings. Use the Automation Driver for UI input.
- Drive the real game with Functional Tests or Gauntlet. A test-only console command or subsystem may expose canonical state and the ordered event list as JSON to the run folder.
- Give every run its own save slot and saved directory. `-saveddirsuffix=<run>` may keep `Saved/` apart per run. Check in the pinned version and verify no file lands in the shared `Saved/`.

## Import models from the modeler

- Import glTF and GLB through Interchange, or FBX through the FBX pipeline the plan names. Record the import settings in the plan and reuse them.
- Unreal is Z-up and left-handed, and one unit is one centimetre. glTF is Y-up, right-handed and in metres. Check the converted bounds and pivot in Unreal units after import, not only the source file.
- Name assets with the plan's prefixes, such as `SM_` static meshes, `SK_` skeletal meshes, `M_` materials, `MI_` instances and `T_` textures.
- For FBX, collision meshes named `UCX_<Mesh>`, `UBX_<Mesh>`, `USP_<Mesh>` or `UCP_<Mesh>` become convex, box, sphere or capsule collision. Check whether the pinned Interchange honours these names for glTF.
- Import headless with an editor Python script, such as `unreal.AssetImportTask` with `automated=True`, run through `UnrealEditor-Cmd ... -run=pythonscript -script=<abs>/import.py`. Check the script entry flag in the pinned version.
- Re-import is deliberate. Replace an existing asset only when the card asks for it, and commit the new binary with the source export it came from.

## Rendered evidence

`-nullrhi` cannot render, so a null-RHI run never proves visibility. Screenshots need a real GPU. `-RenderOffScreen` renders without a window. Pin resolution with `-ResX` and `-ResY`. Use the Automation screenshot comparison tests with committed ground truth and record the GPU, driver and scalability settings. Where no GPU runner exists, name a human checkpoint.

## Optional: Unreal MCP

Unreal MCP is Epic's Experimental MCP server, documented from UE 5.8. Use it only when the plan allows it and pins the engine version. Enabling plugins, writing the host's MCP configuration and choosing the analytics setting belong to the owner.

- The server runs inside the editor process over Streamable HTTP or SSE at `http://127.0.0.1:8000/mcp`. There is no stdio transport and no authentication. Any local process or a browser page on an allowed origin can call its tools.
- The "Unreal MCP" plugin is on by default. Tools come from "All Toolsets" or individual toolset plugins. With tool search on, agents see `list_toolsets`, `describe_toolsets`, `describe_tools` and `call_tool`. Each tool has a Read, Write or Execute access mode.
- Calls run one at a time on the game thread. Claude Code stops waiting after about 120 seconds, so split long automation runs and builds.
- Commandlets start it only with `-ModelContextProtocolStartServer`. `-ModelContextProtocolPort=<port>` gives an extra editor its own port.
- The initialize result carries instance ID, process ID, engine version, project name and engine and project folders in `_meta["com.epicgames.unrealengine/instance"]`.
- `GenerateClientConfig` merges into `.mcp.json`, in the engine root for source builds. The Codex `.codex/config.toml` is write-once. Edit these files only with the owner's approval.
- `execute_python` runs arbitrary editor Python. `ImportFile` tools default to `bReplaceExisting=false` and `bSave=false`. Keep those defaults unless the card asks.
- `ModelContextProtocol.EnableAnalytics` defaults to true.
- Project instructions in Project Settings are stored in `DefaultGame.ini`. Point them at `AGENTS.md` instead of copying rules. Unreal also loads Markdown skills from `<Project>/Skills/<folder>/SKILL.md`. Keep this harness's skills in `.agents/skills/`.

Harness rules:

1. One editor per role and checkout, each on its own port. Before acting, compare the instance's project folder and process ID with your assigned checkout. A reviewer or play-tester never connects to the builder's editor.
2. Evidence is committed assets plus command-line automation runs that the reviewer and play-tester execute themselves. MCP results during work are not evidence. Read-only MCP tools are encouraged for inspecting binary assets during review.
3. Shipping builds must not start the MCP server or contain write-capable `AIRuntimeCallable` tools. Cooked games are not read-only. Add a release check that fails on either.

For UE 5.7 and earlier, community servers such as runreal/unreal-mcp exist. They are out of scope unless the plan pins one.

## Pitfalls

- A test filter that matches nothing can still exit 0. Always assert the executed count.
- An editor left open holds file locks and the DDC. Use one writer per checkout and close editors before switching branches.
- Hot reload and Live Coding can leave stale binaries. Build from the command line before a delivery run.
- Redirectors remain after moving or renaming assets. Fix them up in the same card and commit them.
- Config layering means `Saved/Config` or user settings can override `Config/`. Run tests with isolated saved directories.
- A Development build hides problems a Shipping build shows. Run the plan's packaged smoke test before a gate.
