---
name: modeling-blender
description: Build, check and export game models with headless Blender and Python scripts. Use for modeler work when the implementation plan names Blender as the modeling backend.
---

# Model with headless Blender

Read this together with the modeler role. The role defines the principles and the delivery record. This skill covers Blender commands and pitfalls. Choose Blender for organic shapes, characters, rigging, animation, sculpted detail, texture baking and import or cleanup of existing assets.

## Setup

The plan pins the exact Blender version and executable path. Check them before work with `blender --version`. Never install or upgrade Blender without the owner's approval. The Python API and exporter options change between releases. Look up an option in the pinned version, for example with `help(bpy.ops.export_scene.gltf)`, before relying on it.

## Run a source script

Keep one Python script per asset or asset family under the plan's source path. Run it the same way every time:

```sh
blender --background --factory-startup --python-exit-code 1 \
  --python assets/models/src/crate.py -- --out assets/models/export/crate.glb
```

- `--python-exit-code 1` is required. Without it Blender exits 0 after a Python exception and a broken build looks green.
- `--factory-startup` ignores the user's preferences and add-ons. Enable a required add-on inside the script and record it in the plan.
- Read script arguments after `--` with `sys.argv[sys.argv.index("--") + 1:]`.
- Start from an empty scene with `bpy.ops.wm.read_factory_settings(use_empty=True)` so the default cube, camera and light never leak into an export.
- Build geometry through `bpy.data` and `bmesh` where possible. Many `bpy.ops` operators depend on UI context and fail or behave differently in background mode.
- Seed every procedural step, including `random` and modifier seeds.

A `.blend` file may serve as source when the shape is hand-sculpted. Store it as the project's binary-asset policy states, keep an export script beside it and never treat the `.blend` alone as the deliverable.

## Frame and export

Blender is right-handed and Z-up with -Y as forward. The glTF exporter converts to Y-up by default. Choose the export options for the engine's convention once, record them in the plan and keep them in a shared helper used by every script.

- Bake object transforms and evaluate modifiers before export. Read the evaluated mesh with `obj.evaluated_get(depsgraph)`.
- Set the scene unit scale explicitly. Measure bounds in the exported file, not only in the scene.
- Prefer the EXACT boolean solver. Check the result for manifold edges after every boolean.

## Check the asset

Write an asset report as JSON from the same run or a separate check script. Compute it from the evaluated mesh:

- Triangle count from `mesh.loop_triangles`, material slots, bounds and file size.
- Non-manifold edges with `not edge.is_manifold`, boundary edges, degenerate faces with an area near zero and loose vertices with bmesh.
- Inconsistent normals by comparing with a copy after `bmesh.ops.recalc_face_normals`.
- Object, mesh and material names against the contract.

Fail the command with a nonzero exit when a required check or budget fails.

## Previews

Render the pinned views with a fixed camera, resolution and seed. EEVEE and Workbench need a GPU context and can fail on headless servers. Cycles on the CPU with a low fixed sample count works everywhere. Record the engine and samples in the report. Previews support review but do not replace an import check in the game engine.

## Pitfalls

- An exporter option name that is missing in the pinned version raises an error. Do not guess names from another release.
- Applying a modifier through `bpy.ops` without an active object fails in background mode. Use the evaluated mesh or set the context explicitly.
- The exported file can embed the Blender version as its generator. Compare the asset report rather than bytes across versions.
