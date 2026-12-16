"""Author an IFC4 IfcWall + IfcOpeningElement + IfcWindow model using ifcopenshell 0.9+."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import version
from pathlib import Path

import ifcopenshell
import ifcopenshell.api


def build_ifc_wall_window(out_dir: Path) -> dict[str, object]:
    """Create wall_window.ifc with semantic HasOpenings/FillsVoids links and verify reload."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ifc_path = out_dir / "wall_window.ifc"

    model = ifcopenshell.api.run("project.create_file", version="IFC4")
    project = ifcopenshell.api.run(
        "root.create_entity",
        model,
        ifc_class="IfcProject",
        name="DIY_Spatial_Walkthrough",
    )
    ifcopenshell.api.run("unit.assign_unit", model)

    context = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=context,
    )

    site = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcSite", name="Site"
    )
    building = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcBuilding", name="Building"
    )
    storey = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcBuildingStorey", name="Level 0"
    )
    ifcopenshell.api.run(
        "aggregate.assign_object", model, relating_object=project, products=[site]
    )
    ifcopenshell.api.run(
        "aggregate.assign_object", model, relating_object=site, products=[building]
    )
    ifcopenshell.api.run(
        "aggregate.assign_object", model, relating_object=building, products=[storey]
    )

    wall = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcWall", name="ExteriorWall_01"
    )
    ifcopenshell.api.run(
        "spatial.assign_container", model, relating_structure=storey, products=[wall]
    )
    wall_rep = ifcopenshell.api.run(
        "geometry.add_wall_representation",
        model,
        context=body,
        length=4.0,
        height=2.8,
        thickness=0.25,
    )
    ifcopenshell.api.run(
        "geometry.assign_representation", model, product=wall, representation=wall_rep
    )

    opening = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcOpeningElement", name="WinOpening_01"
    )
    opening_rep = ifcopenshell.api.run(
        "geometry.add_wall_representation",
        model,
        context=body,
        length=1.4,
        height=1.2,
        thickness=0.35,
    )
    ifcopenshell.api.run(
        "geometry.assign_representation",
        model,
        product=opening,
        representation=opening_rep,
    )
    ifcopenshell.api.run("feature.add_feature", model, feature=opening, element=wall)

    window = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcWindow", name="Window_01"
    )
    ifcopenshell.api.run(
        "spatial.assign_container", model, relating_structure=storey, products=[window]
    )
    window_rep = ifcopenshell.api.run(
        "geometry.add_window_representation",
        model,
        context=body,
        overall_height=1.2,
        overall_width=1.4,
        partition_type="SINGLE_PANEL",
    )
    ifcopenshell.api.run(
        "geometry.assign_representation",
        model,
        product=window,
        representation=window_rep,
    )
    ifcopenshell.api.run("feature.add_filling", model, opening=opening, element=window)

    model.write(str(ifc_path))

    reloaded = ifcopenshell.open(str(ifc_path))
    walls = reloaded.by_type("IfcWall")
    openings = reloaded.by_type("IfcOpeningElement")
    windows = reloaded.by_type("IfcWindow")
    has_openings = [rel.RelatedOpeningElement.GlobalId for rel in walls[0].HasOpenings]
    fills_voids = [rel.RelatingOpeningElement.GlobalId for rel in windows[0].FillsVoids]
    if (
        openings[0].GlobalId not in has_openings
        or openings[0].GlobalId not in fills_voids
    ):
        raise AssertionError("Semantic HasOpenings / FillsVoids links missing")

    return {
        "python": sys.version.split()[0],
        "ifcopenshell_version": version("ifcopenshell"),
        "schema": reloaded.schema,
        "ifc_bytes": ifc_path.stat().st_size,
        "wall_has_openings": has_openings,
        "window_fills_voids": fills_voids,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    print(json.dumps(build_ifc_wall_window(args.out_dir), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
