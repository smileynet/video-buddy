# Spike Report: Code-First CAD, BIM, and Headless Blender Pipeline (Ticket 76)

**Date:** 2026-12-16
**Host environment:** Windows 11 x64, `Python 3.13.14`, `Blender 5.2.5 LTS` (build `5f2fd03c4701`), `uv` ephemeral `--no-project --with ...` environments.
**Constraint verified:** `pyproject.toml` and `uv.lock` were NOT modified (`git diff pyproject.toml uv.lock` is empty).

## Summary

All three local open-source code-first geometry/BIM/mesh probes executed cleanly on Python 3.13.14 without compiling from source or polluting the `video-buddy` virtualenv:

1. **Parametric CAD → Rhino `.3dm` (`build123d` `0.14.0` + `rhino3dm` `9.2.0`):** Built a parametric `4.0 m × 0.25 m × 2.8 m` exterior wall panel with a centered `1.4 m × 1.2 m` window cutout, exported `.step` (`30,252` bytes) and `.stl` (`1,684` bytes), wrote `wall_panel.3dm` (`8,875` bytes, `UnitSystem.Meters`), and reloaded `.3dm` with exact verified bounds `[4.0, 0.25, 2.8] m` in `0.028 s`.
2. **Semantic BIM IFC4 (`ifcopenshell` `0.9.0.post1`):** Authored an IFC4 project hierarchy (`IfcProject` → `IfcSite` → `IfcBuilding` → `IfcBuildingStorey`) containing `IfcWall`, `IfcOpeningElement`, and `IfcWindow`, saved `wall_window.ifc` (`4,949` bytes), and verified round-trip semantic links (`wall.HasOpenings` and `window.FillsVoids` both referencing opening `GlobalId` `3BEUoBMIvCiBF9ZWXZFRID`) in `0.136 s`.
3. **Headless Blender mesh/GLB audit (`Blender 5.2.5 LTS`):** Imported `wall_panel.stl` (`10.43 ms` via `bpy.ops.wm.stl_import`), verified `1` mesh object (`16` vertices, `32` triangles, `[4.0, 0.25, 2.8] m` bounding box), and exported `wall_panel.glb` (`2,132` bytes in `0.032 s`).

## Probe Runs & Observations

### Probe A — `build123d` + `rhino3dm`

Command:

```powershell
uv run --no-project --with build123d --with rhino3dm python .references/cad-spatial-spike/probe_cad_3dm.py
```

Observed output:

```json
{
  "python": "3.13.14",
  "build123d_version": "0.14.0",
  "rhino3dm_version": "9.2.0",
  "elapsed_s": 0.028,
  "step_bytes": 30252,
  "stl_bytes": 1684,
  "three_dm_bytes": 8875,
  "tess_vertices": 48,
  "tess_triangles": 32,
  "reloaded_objects": 1,
  "reloaded_name": "parametric_wall_panel",
  "reloaded_unit_system": "UnitSystem.Meters",
  "reloaded_bbox_m": [4.0, 0.25, 2.8]
}
```

### Probe B — `ifcopenshell` IFC4 Semantic Graph

Command:

```powershell
uv run --no-project --with ifcopenshell python .references/cad-spatial-spike/probe_ifc.py
```

Observed output:

```json
{
  "python": "3.13.14",
  "ifcopenshell_version": "0.9.0.post1",
  "schema": "IFC4",
  "elapsed_s": 0.136,
  "ifc_bytes": 4949,
  "walls": 1,
  "openings": 1,
  "windows": 1,
  "wall_has_openings": ["3BEUoBMIvCiBF9ZWXZFRID"],
  "window_fills_voids": ["3BEUoBMIvCiBF9ZWXZFRID"]
}
```

### Probe C — Headless Blender `.stl` → `.glb` Audit

Command:

```powershell
blender --background --factory-startup --python .references/cad-spatial-spike/probe_blender_glb.py -- .references/cad-spatial-spike/wall_panel.stl .references/cad-spatial-spike/wall_panel.glb
```

Observed output:

```json
{
  "blender_version": "5.2.5 LTS",
  "stl_input": "wall_panel.stl",
  "glb_output": "wall_panel.glb",
  "glb_bytes": 2132,
  "mesh_objects": 1,
  "vertices": 16,
  "triangles": 32,
  "bbox_dims_m": [4.0, 0.25, 2.8]
}
```

## Real-World API Caveats Caught During Execution

1. **`ifcopenshell` `0.9.0.post1` replaced `ifcopenshell.api.void`:** Calling `ifcopenshell.api.run("void.add_opening", ...)` raises `ModuleNotFoundError: No module named 'ifcopenshell.api.void'`. In `0.9.x`, use `feature.add_feature(model, feature=opening, element=wall)` and `feature.add_filling(model, opening=opening, element=window)`.
2. **`rhino3dm` `File3dmObjectTable` and `Mesh.GetBoundingBox`:** `reloaded.Objects` is iterable (`list(reloaded.Objects)[0]`) rather than subscriptable (`[0]` raises `TypeError`), and `Mesh.GetBoundingBox(True)` requires the `accurate: bool` argument.
3. **Blender 4.x/5.x STL import operator:** Use `bpy.ops.wm.stl_import(filepath=...)`; legacy `bpy.ops.import_mesh.stl` was removed in modern Blender LTS releases.
4. **Heavy transitive wheel download (`~86 MB`+):** Installing `build123d` fetches `cadquery-ocp-novtk` (`45.5 MiB`) and `threejs-materials` (`85.6 MiB`). Keep CAD/BIM dependencies in isolated `uv run --no-project --with ...` invocations instead of `video-buddy`'s main `pyproject.toml`.

## Readiness Boundary for Ticket 77

- **Tested and ready to ship as companion scripts:** `build123d` + `rhino3dm`, `ifcopenshell` `0.9` semantic IFC4 generation, and headless Blender `5.2.5 LTS` `.stl` → `.glb` verification.
- **Researched only (not executed locally):** `COLMAP + gsplat + SuperSplat` multi-view splat reconstruction, `openPlan3D` SvelteKit walkthrough app, and `OSMnx + 3DTilesRendererJS` urban context tiles remain documented external OSS stacks requiring site photos or npm/GIS setup.
