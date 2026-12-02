"""Build three stand-in test assets (organic, hard-surface, cloth) into out/assets.blend.

Run: blender -b -P make_assets.py
Replace these with your own assets by saving a .blend with mesh objects named
organic, hard_surface and cloth (or edit ASSETS in uv_trial.py).
"""

import os

import bmesh
import bpy

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def apply_all(obj):
    bpy.context.view_layer.objects.active = obj
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def organic():
    bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = "organic"
    obj.modifiers.new("sub", "SUBSURF").levels = 2
    apply_all(obj)
    return obj


def hard_surface():
    bpy.ops.mesh.primitive_cube_add(size=2, location=(4, 0, 0))
    body = bpy.context.object
    body.name = "hard_surface"
    body.scale = (1.4, 0.9, 0.7)
    bpy.ops.object.transform_apply(scale=True)
    cutters = []
    for x in (-0.7, 0.0, 0.7):
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.22, depth=3, location=(4 + x, 0, 0.2), vertices=24
        )
        c = bpy.context.object
        c.rotation_euler = (1.5708, 0, 0)
        cutters.append(c)
    for c in cutters:
        b = body.modifiers.new("cut", "BOOLEAN")
        b.object = c
        b.operation = "DIFFERENCE"
        apply_all(body)
        bpy.data.objects.remove(c)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.12, depth=2.0, location=(4, 0, 1.05), vertices=16
    )
    handle = bpy.context.object
    handle.rotation_euler = (0, 1.5708, 0)
    bev = body.modifiers.new("bevel", "BEVEL")
    bev.width = 0.04
    bev.segments = 2
    bev.limit_method = "ANGLE"
    apply_all(body)
    bpy.ops.object.select_all(action="DESELECT")
    handle.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    return body


def cloth():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.8, location=(-4, 0, 0))
    collider = bpy.context.object
    collider.modifiers.new("col", "COLLISION")
    bpy.ops.mesh.primitive_grid_add(
        x_subdivisions=48, y_subdivisions=48, size=2.6, location=(-4, 0, 1.2)
    )
    obj = bpy.context.object
    obj.name = "cloth"
    sim = obj.modifiers.new("cloth", "CLOTH")
    sim.settings.quality = 6
    sim.collision_settings.use_self_collision = False
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 40
    sim.point_cache.frame_end = 40
    for f in range(1, 41):
        scene.frame_set(f)
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    obj.modifiers.clear()
    old = obj.data
    obj.data = mesh
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(collider)
    scene.frame_set(1)
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs = [organic(), hard_surface(), cloth()]
    for obj in objs:
        while obj.data.uv_layers:
            obj.data.uv_layers.remove(obj.data.uv_layers[0])
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        for e in bm.edges:
            e.seam = False
        bm.to_mesh(obj.data)
        bm.free()
        print(f"{obj.name}: {len(obj.data.polygons)} faces")
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "assets.blend"))


main()
