"""Build a parametric architectural wall panel in build123d and export STEP, STL, and Rhino .3dm."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import version
from pathlib import Path

import build123d as b3d
import rhino3dm as r3d


def build_wall_and_export(
    out_dir: Path,
    wall_len: float = 4.0,
    wall_thick: float = 0.25,
    wall_h: float = 2.8,
    win_w: float = 1.4,
    win_h: float = 1.2,
    sill_z: float = 0.9,
) -> dict[str, object]:
    """Build a parameterized wall with window cutout, write STEP/STL/.3dm, and verify readback."""
    out_dir.mkdir(parents=True, exist_ok=True)
    with b3d.BuildPart() as builder:
        b3d.Box(
            wall_len,
            wall_thick,
            wall_h,
            align=(b3d.Align.CENTER, b3d.Align.CENTER, b3d.Align.MIN),
        )
        with b3d.Locations((0.0, 0.0, sill_z + win_h / 2.0)):
            b3d.Box(win_w, wall_thick + 0.1, win_h, mode=b3d.Mode.SUBTRACT)

    part = builder.part
    if part is None:
        raise RuntimeError("build123d returned an empty part")

    step_path = out_dir / "wall_panel.step"
    stl_path = out_dir / "wall_panel.stl"
    three_dm_path = out_dir / "wall_panel.3dm"

    b3d.export_step(part, str(step_path))
    b3d.export_stl(part, str(stl_path))

    verts, tris = part.tessellate(0.01)
    mesh = r3d.Mesh()
    for vx, vy, vz in verts:
        mesh.Vertices.Add(float(vx), float(vy), float(vz))
    for i0, i1, i2 in tris:
        mesh.Faces.AddFace(int(i0), int(i1), int(i2))
    mesh.Normals.ComputeNormals()
    mesh.Compact()

    model = r3d.File3dm()
    model.Settings.ModelUnitSystem = r3d.UnitSystem.Meters
    attrs = r3d.ObjectAttributes()
    attrs.Name = "parametric_wall_panel"
    attrs.SetUserString("source", "build123d")
    attrs.SetUserString("window_width_m", str(win_w))
    model.Objects.AddMesh(mesh, attrs)
    if not model.Write(str(three_dm_path), 7):
        raise RuntimeError(f"Failed writing {three_dm_path}")

    reloaded = r3d.File3dm.Read(str(three_dm_path))
    objs = list(reloaded.Objects)
    if len(objs) != 1:
        raise AssertionError(f"Expected 1 object on reload, found {len(objs)}")
    bbox = objs[0].Geometry.GetBoundingBox(True)
    dims = [
        round(bbox.Max.X - bbox.Min.X, 4),
        round(bbox.Max.Y - bbox.Min.Y, 4),
        round(bbox.Max.Z - bbox.Min.Z, 4),
    ]
    return {
        "python": sys.version.split()[0],
        "build123d_version": version("build123d"),
        "rhino3dm_version": version("rhino3dm"),
        "step_bytes": step_path.stat().st_size,
        "stl_bytes": stl_path.stat().st_size,
        "three_dm_bytes": three_dm_path.stat().st_size,
        "triangles": len(tris),
        "reloaded_bbox_m": dims,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    print(json.dumps(build_wall_and_export(args.out_dir), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
