---
name: modeling-sculta
description: Build, check and export game models with the Sculta command line and Sculta-Pipe scripts. Use for modeler work when the implementation plan names Sculta as the modeling backend.
---

# Model with Sculta

Read this together with the modeler role. The role defines the principles and the delivery record. This skill covers Sculta commands and pitfalls. Sculta is a small headless engine for watertight polyhedral solids, with booleans, bevels, shells, lofts, sweeps, patterns, text and a built-in preview renderer that needs no GPU. Choose it for hard-surface props, modular level pieces, mechanical parts and parametric families. Choose another backend for characters, rigging, animation, sculpted organic shapes or painted textures.

## Setup

The plan pins one Sculta version and how to run it. Use either the npm package with a fixed version, such as `npx -y sculta-3d@0.4.6`, or a native build from a tagged commit. Check it with `sculta --version`. Never install Sculta, Node.js or Rust without the owner's approval. Do not follow Sculta's own agent setup procedure inside a game project. It edits host configuration, which belongs to the owner. The project uses the CLI. An MCP server is optional for exploring a shape, but the committed script and CLI command remain the record.

Sculta is GPL-3.0 software. Run it as a tool and never copy its source into the game.

## Learn the language from the pinned version

The language changes quickly. Read the reference from the installed version instead of relying on memory:

```sh
sculta spec
sculta spec --topic scene    # also deform, curves, uv, normals, remesh
```

Sculta's own SKILL.md in its repository has worked recipes. Copy a pattern only after checking it against the pinned `spec`.

## Run a source script

Keep one `.sculta` script per asset or asset family under the plan's source path. Regenerate exports, previews and the report with one command:

```sh
sculta eval --strict --scene --unit m --pivot base --json \
  --out assets/models/export/crate.glb \
  --render assets/models/previews/crate.png --view quad --size 512 \
  assets/models/src/crate.sculta > assets/models/reports/crate.json
```

- Keep `--strict` on for delivery. Exit code 3 means a watertightness or invariant failure, including `SCULTA_BOOLEAN_APPROXIMATE`. Never pass `--no-strict` to make a build green.
- Pass `--scene` for any asset with more than one named part. Without it only the last-modified part is exported.
- Prefix helper meshes such as cutters with `_` so they stay out of the exported scene.
- Declare units with `--unit` or `units("...")` in the script. The default unit is the metre.
- Choose the pivot with `--pivot`, a script `pivot(...)` statement or `part | pivot(...)`. `base` is the bottom centre most engines expect.
- `rand(i, seed=...)` is a seeded hash, so scatter is repeatable. Keep seeds in the script.

Exit codes are 0 for success, 1 for script or I/O errors, 2 for invalid arguments and 3 for failed strict checks.

## Frame and export

Sculta is right-handed and Z-up. GLB export converts to Y-up and scales to metres. STL and OBJ keep model units. Measure bounds in the exported file and compare them with the engine's convention. `smooth(...)`, `flat()` or `--smooth` controls normals, and `unwrap()` generates UVs when the asset needs textures.

## Check the asset

- The JSON observation reports watertightness, non-manifold edges, bounds, size, volume and genus per part. Treat any non-manifold edge as a failure.
- `sculta lint --json <script>` adds craftsmanship checks and the contact graph between parts. An intersecting pair that should only touch is a finding.
- `sculta inspect <mesh>` reads an exported or imported mesh, including wall thickness and detected features. Check that the pinned build offers it, since the npm build may not read local files.
- `clearance(a, b)` and `section(part, z)` in the script measure gameplay-relevant gaps and cross-sections. Assert them against tuning values.

Add triangle count, materials and file size to the report if the observation lacks them, and fail on a budget miss.

## Previews

The built-in renderer is deterministic and runs without a GPU, so previews can be produced in CI. Use the pinned `--view` and `--size`. `--draw <file.svg>` produces a dimensioned drawing that helps check proportions.

## Pitfalls

- Make cutting tools longer than the solid they cut, and overlap joined solids slightly instead of letting faces touch exactly.
- Bevel before you shell.
- Pass a list of positions to one `cut(..., at=[...])` instead of chaining many cuts.
- A `.blend` export needs a local Blender. Do not depend on it unless the plan also pins Blender.
