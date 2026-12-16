"""Headless Blender script to audit STL dimensions and export verified glTF 2.0 (.glb)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def main() -> int:
    """Import an STL mesh in Blender 4.x/5.x, print bbox/triangle audit, and write GLB."""
    argv = sys.argv
    args = argv[argv.index("--") + 1 :] if "--" in argv else []
    if len(args) < 2:
        raise SystemExit(
            "Usage: blender -b --factory-startup -P blender_audit_glb.py -- in.stl out.glb"
        )

    stl_path = Path(args[0]).resolve()
    glb_path = Path(args[1]).resolve()
    glb_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=str(stl_path))

    mesh_objs = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not mesh_objs:
        raise RuntimeError(f"No mesh objects found after importing {stl_path}")

    obj = mesh_objs[0]
    obj.data.calc_loop_triangles()
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    xs, ys, zs = [c.x for c in corners], [c.y for c in corners], [c.z for c in corners]
    dims = [
        round(max(xs) - min(xs), 4),
        round(max(ys) - min(ys), 4),
        round(max(zs) - min(zs), 4),
    ]

    bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB")
    report = {
        "blender_version": bpy.app.version_string,
        "vertices": len(obj.data.vertices),
        "triangles": len(obj.data.loop_triangles),
        "bbox_dims_m": dims,
        "glb_bytes": glb_path.stat().st_size,
    }
    print("BLENDER_AUDIT_JSON:" + json.dumps(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
