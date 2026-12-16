# Code-First CAD & Spatial Walkthroughs (`build123d` + `rhino3dm` + `IfcOpenShell` + `Blender`)

Body B implementation walkthrough accompanying [`spatial-3d-from-photos-and-plans`](../spatial-3d-from-photos-and-plans/guide.html), keeping heavy CAD/BIM wheels isolated from the main repository environment via `uv run --no-project --with ...`.

## Files

- [`guide.html`](guide.html) — Self-contained dark-blue Body B walkthrough.
- [`companion/build123d_to_3dm.py`](companion/build123d_to_3dm.py) — Builds a parameterized wall panel in `build123d` and exports `.step`, `.stl`, and verified Rhino `.3dm`.
- [`companion/ifc_wall_window.py`](companion/ifc_wall_window.py) — Authors an IFC4 `IfcWall` + `IfcOpeningElement` + `IfcWindow` model via `ifcopenshell 0.9` (`feature.add_feature` / `feature.add_filling`) and verifies inverse relations.
- [`companion/blender_audit_glb.py`](companion/blender_audit_glb.py) — Headless Blender LTS STL import, meters/triangle audit, and glTF 2.0 (`.glb`) export.
- [`provenance.json`](provenance.json) — Execution and open-source licensing ledger.

## Verification

```powershell
uv run --no-project --with build123d --with rhino3dm python docs/guides/code-first-cad-and-spatial-walkthroughs/companion/build123d_to_3dm.py --out-dir .references/cad-spatial-spike/verify
uv run --no-project --with ifcopenshell python docs/guides/code-first-cad-and-spatial-walkthroughs/companion/ifc_wall_window.py --out-dir .references/cad-spatial-spike/verify
blender --background --factory-startup --python docs/guides/code-first-cad-and-spatial-walkthroughs/companion/blender_audit_glb.py -- .references/cad-spatial-spike/verify/wall_panel.stl .references/cad-spatial-spike/verify/wall_panel.glb
uv run python tools/validate_guides.py --pages docs/guides/code-first-cad-and-spatial-walkthroughs/guide.html --provenance docs/guides/code-first-cad-and-spatial-walkthroughs/provenance.json
```
