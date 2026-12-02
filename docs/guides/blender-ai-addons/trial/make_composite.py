"""Build the S8 composite asset: the head, crate and cloth joined into one object.

Run: blender5 -b out/assets.blend -P make_composite.py
Writes out/composite.blend with one mesh object, "composite", whose faces carry one material
per part ("organic", "hard_surface", "cloth") so a split-by-part unwrap can find them.
"""

import os

import bpy

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "composite.blend")
PARTS = ["organic", "hard_surface", "cloth"]


def main():
    copies = []
    for i, name in enumerate(PARTS):
        src = bpy.data.objects[name]
        obj = src.copy()
        obj.data = src.data.copy()
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.clear()
        obj.data.materials.append(bpy.data.materials.new(name))
        while obj.data.uv_layers:
            obj.data.uv_layers.remove(obj.data.uv_layers[0])
        # Side by side, so the parts never touch and seam-visibility rays stay comparable.
        obj.location.x += (i - 1) * 4.0
        copies.append(obj)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in copies:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    composite = bpy.context.view_layer.objects.active
    composite.name = composite.data.name = "composite"
    for name in PARTS:
        bpy.data.objects.remove(bpy.data.objects[name])
    print(f"composite: {len(composite.data.polygons)} faces")
    bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)


main()
