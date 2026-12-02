"""Build the breadth-check assets from common graphics test models into out/breadth.blend.

The OBJ files come from https://github.com/alecjacobson/common-3d-test-models (data/), whose
README lists each model's source. They are downloaded into out/ext_models/raw/, which Git
ignores, and are not redistributed. Download them first, for example:

    curl -sSfL -o out/ext_models/raw/spot.obj \\
        https://raw.githubusercontent.com/alecjacobson/common-3d-test-models/master/data/spot.obj

Run: blender5 -b --factory-startup -P make_breadth.py

Each model is merged by distance (1e-6), decimated to about 10,000 faces if larger (so the
trial's Python measures stay quick), scaled to fit a 2-unit box at the origin, and stripped
of UVs and seams. Object names use underscores, e.g. stanford_bunny.
"""

import os

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "out", "ext_models", "raw")
OUT = os.path.join(HERE, "out", "breadth.blend")
MAX_FACES = 10000
# Shape type, for grouping results: organic scans and characters, hard-surface / CAD, a smooth
# man-made surface (teapot), or flat 2D demo meshes (every vertex has z = 0, so any unwrap
# is trivially distortion-free; kept only as a sanity check).
KINDS = {
    "spot": "organic",
    "cow": "organic",
    "homer": "organic",
    "cheburashka": "organic",
    "alligator": "flat",
    "woody": "flat",
    "stanford-bunny": "organic",
    "max-planck": "organic",
    "armadillo": "organic",
    "horse": "organic",
    "fandisk": "hard",
    "rocker-arm": "hard",
    "beetle": "hard",
    "teapot": "smooth",
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for model, kind in KINDS.items():
        path = os.path.join(RAW, f"{model}.obj")
        if not os.path.exists(path):
            print(f"missing {path}")
            continue
        bpy.ops.wm.obj_import(filepath=path)
        obj = bpy.context.selected_objects[0]
        obj.name = obj.data.name = model.replace("-", "_")
        obj["kind"] = kind
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bm.to_mesh(obj.data)
        bm.free()
        faces = len(obj.data.polygons)
        if faces > MAX_FACES:
            mod = obj.modifiers.new("decimate", "DECIMATE")
            mod.ratio = MAX_FACES / faces
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=mod.name)
        while obj.data.uv_layers:
            obj.data.uv_layers.remove(obj.data.uv_layers[0])
        corners = [obj.matrix_world @ v.co for v in obj.data.vertices]
        lo = [min(c[i] for c in corners) for i in range(3)]
        hi = [max(c[i] for c in corners) for i in range(3)]
        size = max(top - low for top, low in zip(hi, lo, strict=True))
        centre = [(top + low) / 2 for top, low in zip(hi, lo, strict=True)]
        for v in obj.data.vertices:
            w = obj.matrix_world @ v.co
            v.co = [(w[i] - centre[i]) * 2 / size for i in range(3)]
        obj.matrix_world.identity()
        for e in obj.data.edges:
            e.use_seam = False
        print(f"{obj.name}: {kind}, {faces} -> {len(obj.data.polygons)} faces")
    bpy.ops.wm.save_as_mainfile(filepath=OUT)


main()
