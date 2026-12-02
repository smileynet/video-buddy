"""Toy 2.5D projected set: our example of the guide's steps, not the creator's file.

Run from this folder:  blender -b -P projected_set.py
Writes to out/:
  painting.png      a flat "illustration" rendered from simple coloured shapes
  move_00.png       the projected set seen from the locked projection camera
  move_small.png    a duplicate camera after a small move (the illusion holds)
  move_large.png    the same camera after a large move (stretching shows)

Stage 1 stands in for your painting. Stage 2 is the technique: grey blocking
geometry, UVs projected through the locked camera, an emission shader so the
painting supplies all the lighting, then a duplicate camera that moves.
"""

import math
import os

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
RES = (960, 540)

# (name, location, scale, colour) — a room corner with a fridge, counter and box
SHAPES = [
    ("floor", (0, 0, -0.05), (4, 4, 0.05), (0.55, 0.42, 0.30)),
    ("wall_back", (0, 4, 2), (4, 0.05, 2), (0.75, 0.70, 0.55)),
    ("wall_left", (-4, 0, 2), (0.05, 4, 2), (0.65, 0.62, 0.50)),
    ("fridge", (-2.6, 2.9, 1.6), (0.8, 0.7, 1.6), (0.85, 0.88, 0.92)),
    ("counter", (0.6, 3.3, 0.9), (1.8, 0.6, 0.9), (0.35, 0.55, 0.45)),
    ("box", (0.4, 1.0, 0.4), (0.4, 0.4, 0.4), (0.80, 0.35, 0.25)),
]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = RES
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    return scene


def add_shapes(colour):
    objs = []
    for name, loc, scale, rgb in SHAPES:
        bpy.ops.mesh.primitive_cube_add(location=loc)
        ob = bpy.context.active_object
        ob.name = name
        ob.scale = scale
        bpy.ops.object.transform_apply(scale=True)
        if colour:
            ob.color = (*rgb, 1)
        objs.append(ob)
    return objs


def add_camera(scene):
    bpy.ops.object.camera_add(location=(2.8, -4.2, 2.0))
    cam = bpy.context.active_object
    cam.name = "ProjectionCam"
    direction = Vector((-0.6, 2.4, 1.0)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28
    scene.camera = cam
    return cam


def render(scene, name):
    scene.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    return scene.render.filepath


# Stage 1: make a flat, outlined "painting" with Workbench.
scene = reset()
add_shapes(colour=True)
add_camera(scene)
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light = "FLAT"
shading.color_type = "OBJECT"
shading.show_object_outline = True
shading.object_outline_color = (0.05, 0.04, 0.03)
shading.show_cavity = True
shading.cavity_type = "SCREEN"
painting_path = render(scene, "painting.png")

# Stage 2: project the painting back onto grey blocking from the same camera.
scene = reset()
objs = add_shapes(colour=False)
proj_cam = add_camera(scene)
bpy.context.view_layer.update()
painting = bpy.data.images.load(painting_path)

mat = bpy.data.materials.new("Projected")
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
nodes.clear()
tex = nodes.new("ShaderNodeTexImage")
tex.image = painting
tex.extension = "EXTEND"
emit = nodes.new("ShaderNodeEmission")
out = nodes.new("ShaderNodeOutputMaterial")
links.new(tex.outputs["Color"], emit.inputs["Color"])
links.new(emit.outputs["Emission"], out.inputs["Surface"])

for ob in objs:
    # Subdivide so the projection doesn't warp across large faces (the video's fix).
    mod = ob.modifiers.new("Subdiv", "SUBSURF")
    mod.subdivision_type = "SIMPLE"
    mod.levels = mod.render_levels = 3
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mesh = ob.data
    uv = mesh.uv_layers.new(name="Projected")
    mesh.uv_layers.active = uv
    uv.active_render = True  # cubes already carry a default "UVMap"; render with ours
    for loop in mesh.loops:
        co = ob.matrix_world @ mesh.vertices[loop.vertex_index].co
        p = world_to_camera_view(scene, proj_cam, co)
        uv.data[loop.index].uv = (
            p.x,
            p.y,
        )  # same result as UV > Project From View (Camera Bounds)
    mesh.materials.append(mat)

scene.render.engine = "CYCLES"
scene.cycles.samples = 8
scene.cycles.device = "CPU"
scene.view_settings.view_transform = "Standard"  # keep painting colours unchanged
scene.world = bpy.data.worlds.new("Black")

# Never move the projection camera: duplicate it and move the copy.
move_cam = proj_cam.copy()
move_cam.data = proj_cam.data.copy()
move_cam.name = "MoveCam"
scene.collection.objects.link(move_cam)
scene.camera = move_cam
render(scene, "move_00.png")

pivot = Vector((-0.6, 2.4, 1.0))


def orbit(degrees, push_in):
    offset = proj_cam.location - pivot
    angle = math.radians(degrees)
    x = offset.x * math.cos(angle) - offset.y * math.sin(angle)
    y = offset.x * math.sin(angle) + offset.y * math.cos(angle)
    move_cam.location = pivot + Vector((x, y, offset.z)) * push_in
    move_cam.rotation_euler = (
        (pivot - move_cam.location).to_track_quat("-Z", "Y").to_euler()
    )


orbit(6, 0.92)
render(scene, "move_small.png")
orbit(35, 0.8)
render(scene, "move_large.png")
print("PROJECTED_SET_DONE", OUT)
