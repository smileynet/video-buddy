"""Shared building blocks for the starter: scene, toon materials, character, world, shots, acting.

Run only inside Blender (it imports bpy). Entry scripts add this folder to sys.path.
"""

import json
import math
import sys
from pathlib import Path
from typing import ClassVar

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
FPS = 24


def script_args():
    """Arguments after Blender's `--` separator."""
    return sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def load_json(name):
    return json.loads((HERE / name).read_text())


# ---------------------------------------------------------------- scene


def new_scene(width=540, height=960, sky=(0.36, 0.62, 0.95)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"  # Blender 4.2–4.5
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE"  # Blender 5.x renamed it back
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.fps = FPS
    # Standard keeps flat cartoon colours as authored; AgX/Filmic would grey them.
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (*sky, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    scene.world = world
    return scene


def add_sun(rotation_deg=(50, 0, 30), energy=3.5):
    bpy.ops.object.light_add(
        type="SUN", rotation=[math.radians(a) for a in rotation_deg]
    )
    sun = bpy.context.object
    sun.name = "Sun"
    sun.data.energy = energy
    sun.data.angle = math.radians(3)
    return sun


# ------------------------------------------------------------- materials

_materials = {}


def toon(name, rgb):
    """Two-tone cel material: lit colour plus a painted blue-ish shadow tone."""
    key = (name, rgb)
    if key in _materials:
        return _materials[key]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    diffuse = nodes.new("ShaderNodeBsdfDiffuse")
    to_rgb = nodes.new("ShaderNodeShaderToRGB")
    ramp = nodes.new("ShaderNodeValToRGB")
    emit = nodes.new("ShaderNodeEmission")
    out = nodes.new("ShaderNodeOutputMaterial")
    ramp.color_ramp.interpolation = "CONSTANT"
    shadow = (rgb[0] * 0.55, rgb[1] * 0.6, min(1.0, rgb[2] * 0.75 + 0.08))
    ramp.color_ramp.elements[0].color = (*shadow, 1)
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (*rgb, 1)
    links.new(diffuse.outputs[0], to_rgb.inputs[0])
    links.new(to_rgb.outputs["Color"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], emit.inputs["Color"])
    links.new(emit.outputs[0], out.inputs["Surface"])
    mat.diffuse_color = (*rgb, 1)
    _materials[key] = mat
    return mat


def ink():
    """Black back-face-culled material for the inverted-hull outline."""
    if "Ink" in bpy.data.materials:
        return bpy.data.materials["Ink"]
    mat = bpy.data.materials.new("Ink")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (0.02, 0.015, 0.01, 1)
    out = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(emit.outputs[0], out.inputs["Surface"])
    mat.use_backface_culling = True
    mat.diffuse_color = (0, 0, 0, 1)
    return mat


def finish(obj, name, rgb, outline=0.0, parent=None, smooth=True):
    """Name, colour, optionally outline and parent a freshly added primitive."""
    obj.name = name
    obj.data.materials.append(toon(name.split(".")[0], rgb))
    if smooth and obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True
    if outline:
        # Inverted hull: a slightly larger, flipped shell drawn only from behind = thick ink line.
        obj.data.materials.append(ink())
        mod = obj.modifiers.new("Ink", "SOLIDIFY")
        mod.thickness = outline
        mod.offset = 1
        mod.use_flip_normals = True
        mod.use_rim = False
        mod.material_offset = 1
    if parent is not None:
        obj.parent = parent
    return obj


def bake_transform(obj):
    """Apply rotation/scale so the ink outline keeps the same thickness on every part."""
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def sphere(name, rgb, loc, scale=(1, 1, 1), r=1.0, outline=0.0, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16)
    obj = bpy.context.object
    obj.scale = scale
    bake_transform(obj)
    finish(obj, name, rgb, outline, parent)
    obj.location = loc
    return obj


def cylinder(
    name, rgb, loc, r, depth, rot=(0, 0, 0), outline=0.0, parent=None, verts=24
):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts)
    obj = bpy.context.object
    obj.rotation_euler = rot
    bake_transform(obj)
    finish(obj, name, rgb, outline, parent, smooth=verts > 8)
    obj.location = loc
    return obj


def box(name, rgb, loc, size, rot=(0, 0, 0), outline=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.scale = size
    obj.rotation_euler = rot
    bake_transform(obj)
    finish(obj, name, rgb, outline, parent, smooth=False)
    obj.location = loc
    return obj


def empty(name, loc, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    return obj


# ------------------------------------------------------------- character

INK = 0.025

CHARACTERS = {
    # One body plan; costume, colours and props make the role. Add roles here.
    "otis": {
        "skin": (0.96, 0.82, 0.68),
        "coat": (0.78, 0.55, 0.18),
        "legs": (0.08, 0.07, 0.07),
        "hat": "flat_cap",
        "hat_rgb": (0.45, 0.32, 0.2),
        "glasses": True,
        "prop": "brush",
    },
    "mortimer": {
        "skin": (0.95, 0.78, 0.64),
        "coat": (0.33, 0.42, 0.58),
        "legs": (0.08, 0.07, 0.07),
        "hat": "peaked_cap",
        "hat_rgb": (0.33, 0.42, 0.58),
        "glasses": False,
        "prop": "stick",
    },
}


class Character:
    """A code-drawn character: a root empty plus pivots for arms/legs and swappable mouths."""

    def __init__(self, role, location=(0, 0, 0)):
        spec = CHARACTERS[role]
        self.role = role
        self.root = empty(f"{role}", location)
        root = self.root
        self.body = sphere(
            f"{role}.body",
            spec["coat"],
            (0, 0, 0.98),
            (0.34, 0.27, 0.42),
            outline=INK,
            parent=root,
        )
        self.head = sphere(
            f"{role}.head",
            spec["skin"],
            (0, 0, 1.68),
            (0.4, 0.37, 0.4),
            outline=INK,
            parent=root,
        )
        white, black = (0.98, 0.98, 0.96), (0.03, 0.03, 0.03)
        for side in (-1, 1):
            # Face parts sit just on the head surface so they stay inside the outline when turned.
            sphere(
                f"{role}.eye",
                white,
                (0.12 * side, -0.32, 1.76),
                (0.08, 0.03, 0.09),
                outline=0.012,
                parent=root,
            )
            sphere(
                f"{role}.pupil",
                black,
                (0.12 * side, -0.345, 1.75),
                (0.033, 0.015, 0.038),
                parent=root,
            )
            if spec["glasses"]:
                bpy.ops.mesh.primitive_torus_add(
                    major_radius=0.095,
                    minor_radius=0.012,
                    rotation=(math.radians(90), 0, 0),
                )
                finish(
                    bpy.context.object, f"{role}.glasses", black, parent=root
                ).location = (0.12 * side, -0.335, 1.76)
        sphere(
            f"{role}.moustache",
            (0.36, 0.22, 0.14),
            (0, -0.37, 1.6),
            (0.16, 0.05, 0.045),
            outline=0.01,
            parent=root,
        )
        # Mouth "drawings": only one renders at a time; acting swaps them on words.
        self.mouths = {
            "closed": box(
                f"{role}.mouth_closed",
                black,
                (0, -0.37, 1.5),
                (0.12, 0.02, 0.018),
                parent=root,
            ),
            "open": sphere(
                f"{role}.mouth_open",
                (0.55, 0.12, 0.14),
                (0, -0.36, 1.49),
                (0.075, 0.03, 0.06),
                outline=0.012,
                parent=root,
            ),
            "shout": sphere(
                f"{role}.mouth_shout",
                (0.55, 0.12, 0.14),
                (0, -0.36, 1.48),
                (0.11, 0.03, 0.085),
                outline=0.012,
                parent=root,
            ),
        }
        self._hat(spec, root)
        self.pivots = {}
        for side, label in ((1, "R"), (-1, "L")):
            hip = empty(f"{role}.hip_{label}", (0.12 * side, 0, 0.62), root)
            cylinder(f"{role}.leg", spec["legs"], (0, 0, -0.3), 0.035, 0.6, parent=hip)
            sphere(
                f"{role}.foot", black, (0, -0.06, -0.62), (0.09, 0.13, 0.05), parent=hip
            )
            shoulder = empty(f"{role}.shoulder_{label}", (0.3 * side, 0, 1.17), root)
            cylinder(f"{role}.arm", black, (0, 0, -0.24), 0.02, 0.48, parent=shoulder)
            sphere(
                f"{role}.hand", black, (0, 0, -0.5), (0.05, 0.05, 0.05), parent=shoulder
            )
            self.pivots[f"hip_{label}"] = hip
            self.pivots[f"shoulder_{label}"] = shoulder
        self._prop(spec, self.pivots["shoulder_R"])
        self.set_mouth("closed", 1)

    def _hat(self, spec, root):
        rgb, role = spec["hat_rgb"], self.role
        if spec["hat"] == "flat_cap":
            sphere(
                f"{role}.hat",
                rgb,
                (0, 0.02, 1.98),
                (0.42, 0.42, 0.14),
                outline=INK,
                parent=root,
            )
            sphere(
                f"{role}.brim",
                rgb,
                (0, -0.3, 1.95),
                (0.26, 0.16, 0.04),
                outline=INK,
                parent=root,
            )
        else:
            cylinder(
                f"{role}.hat", rgb, (0, 0, 2.02), 0.44, 0.18, outline=INK, parent=root
            )
            cylinder(
                f"{role}.band",
                (0.1, 0.1, 0.12),
                (0, 0, 1.92),
                0.41,
                0.06,
                outline=INK,
                parent=root,
            )
            box(
                f"{role}.brim",
                (0.08, 0.08, 0.08),
                (0, -0.36, 1.9),
                (0.42, 0.2, 0.03),
                outline=0.012,
                parent=root,
            )
            sphere(
                f"{role}.badge",
                (0.95, 0.75, 0.2),
                (0, -0.45, 2.0),
                (0.05, 0.02, 0.05),
                parent=root,
            )

    def _prop(self, spec, hand_pivot):
        role = self.role
        if spec["prop"] == "brush":
            # Props are drawn oversized so they read at phone size.
            cylinder(
                f"{role}.brush_handle",
                (0.55, 0.33, 0.16),
                (0, -0.2, -0.52),
                0.03,
                0.45,
                rot=(math.radians(90), 0, 0),
                outline=0.015,
                parent=hand_pivot,
            )
            box(
                f"{role}.brush_head",
                (0.95, 0.75, 0.3),
                (0, -0.48, -0.52),
                (0.14, 0.12, 0.09),
                outline=0.02,
                parent=hand_pivot,
            )
        elif spec["prop"] == "stick":
            cylinder(
                f"{role}.stick",
                (0.4, 0.25, 0.12),
                (0, -0.25, -0.5),
                0.017,
                0.55,
                rot=(math.radians(90), 0, 0),
                outline=0.01,
                parent=hand_pivot,
            )

    # Poses are rotations (degrees, XYZ) per pivot. Unlisted pivots return to rest.
    POSES: ClassVar[dict] = {
        "idle": {},
        # Arms swing sideways (Y axis) so poses read from the front; X swings toward camera.
        "point": {"shoulder_R": (-15, -95, 0)},
        "gesture": {"shoulder_R": (0, -45, 0), "shoulder_L": (0, 30, 0)},
        "glue": {"shoulder_R": (-35, -65, 0), "shoulder_L": (0, 15, 0)},
        "walk_a": {
            "hip_R": (25, 0, 0),
            "hip_L": (-25, 0, 0),
            "shoulder_R": (-20, 0, 0),
            "shoulder_L": (20, 0, 0),
        },
        "walk_b": {
            "hip_R": (-25, 0, 0),
            "hip_L": (25, 0, 0),
            "shoulder_R": (20, 0, 0),
            "shoulder_L": (-20, 0, 0),
        },
    }

    def set_pose(self, pose, frame):
        target = self.POSES[pose]
        for name, pivot in self.pivots.items():
            pivot.rotation_euler = [
                math.radians(a) for a in target.get(name, (0, 0, 0))
            ]
            pivot.keyframe_insert("rotation_euler", frame=frame)

    def set_mouth(self, mouth, frame):
        for name, obj in self.mouths.items():
            obj.hide_render = obj.hide_viewport = name != mouth
            obj.keyframe_insert("hide_render", frame=frame)
            obj.keyframe_insert("hide_viewport", frame=frame)

    def set_facing(self, degrees, frame):
        self.root.rotation_euler.z = math.radians(degrees)
        self.root.keyframe_insert("rotation_euler", index=2, frame=frame)

    def move_to(self, loc, frame):
        self.root.location = loc
        self.root.keyframe_insert("location", frame=frame)

    def head_points(self):
        """World-space points around the head and hat, for framing checks."""
        points = []
        for obj in self.root.children_recursive:
            if (
                obj.name.split(".")[1].startswith(("head", "hat", "brim"))
                and obj.type == "MESH"
            ):
                points += [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        return points


# ----------------------------------------------------------------- world

BRICK, ROOF, WOOD = (0.72, 0.36, 0.26), (0.55, 0.22, 0.18), (0.86, 0.62, 0.34)


def build_workshop_street():
    """One location built to the guide's checklist; each part is tagged in the returned dict."""
    parts = {}
    ground = box("ground", (0.42, 0.66, 0.3), (0, 10, -0.05), (80, 80, 0.1))
    road = box("road", (0.68, 0.6, 0.52), (0, 0, -0.04), (30, 5, 0.1))
    parts["ground"] = [ground, road]

    # Hero prop: a wooden plane with planks running along the fuselage, not around it.
    plane = empty("plane", (-2.6, 1.2, 0))
    cylinder(
        "plane.fuselage",
        WOOD,
        (0, 0, 1.0),
        0.42,
        4.2,
        rot=(0, math.radians(90), 0),
        outline=INK,
        parent=plane,
    )
    for i in range(-3, 4):
        cylinder(
            "plane.plank_line",
            (0.55, 0.36, 0.18),
            (0, math.sin(i * 0.45) * 0.425, 1.0 + math.cos(i * 0.45) * 0.425),
            0.012,
            4.1,
            rot=(0, math.radians(90), 0),
            parent=plane,
            verts=6,
        )
    box("plane.wing", WOOD, (0.2, 0, 1.05), (1.0, 4.2, 0.09), outline=INK, parent=plane)
    box(
        "plane.tail", WOOD, (-2.0, 0, 1.45), (0.5, 0.08, 0.8), outline=INK, parent=plane
    )
    box(
        "plane.stabiliser",
        WOOD,
        (-2.0, 0, 1.15),
        (0.5, 1.8, 0.06),
        outline=INK,
        parent=plane,
    )
    sphere(
        "plane.nose",
        (0.3, 0.3, 0.32),
        (2.15, 0, 1.0),
        (0.18, 0.3, 0.3),
        outline=INK,
        parent=plane,
    )
    prop = empty("plane.propeller", (2.32, 0, 1.0), plane)
    box(
        "plane.blade",
        (0.25, 0.2, 0.18),
        (0, 0, 0),
        (0.04, 0.12, 1.3),
        outline=0.012,
        parent=prop,
    )
    for side in (-1, 1):
        cylinder(
            "plane.wheel",
            (0.1, 0.1, 0.1),
            (0.8, 0.9 * side, 0.3),
            0.28,
            0.14,
            rot=(math.radians(90), 0, 0),
            outline=INK,
            parent=plane,
        )
    parts["hero_prop"] = [plane]

    # A few smaller things around it.
    smalls = [
        box(
            "crate",
            WOOD,
            (0.7, 2.2, 0.3),
            (0.6, 0.6, 0.6),
            rot=(0, 0, 0.3),
            outline=INK,
        ),
        box("crate", WOOD, (1.15, 2.4, 0.22), (0.45, 0.45, 0.45), outline=INK),
        cylinder(
            "glue_pot", (0.85, 0.85, 0.8), (0.9, 1.6, 0.2), 0.18, 0.4, outline=INK
        ),
        box("plank_stack", WOOD, (-4.9, 2.6, 0.15), (1.6, 0.5, 0.3), outline=INK),
    ]
    parts["smaller_things"] = smalls

    # Workshop with a sign you can read.
    shop = [
        box("workshop.wall", BRICK, (0, 5, 1.6), (9, 2.5, 3.2), outline=INK),
        box("workshop.roof", ROOF, (0, 5, 3.45), (9.4, 2.9, 0.5), outline=INK),
        box(
            "workshop.door",
            (0.3, 0.2, 0.14),
            (0.0, 3.74, 1.0),
            (1.4, 0.05, 2.0),
            outline=0.012,
        ),
    ]
    for x in (-3, -1.6, 1.6, 3):
        shop.append(
            box(
                "workshop.window",
                (0.55, 0.75, 0.9),
                (x, 3.74, 1.9),
                (0.9, 0.05, 1.0),
                outline=0.012,
            )
        )
    shop.append(
        box(
            "workshop.signboard",
            (0.12, 0.2, 0.32),
            (0, 3.68, 2.75),
            (4.2, 0.08, 0.6),
            outline=INK,
        )
    )
    bpy.ops.object.text_add(location=(0, 3.62, 2.75), rotation=(math.radians(90), 0, 0))
    sign = bpy.context.object
    sign.name = "workshop.sign_text"
    sign.data.body = "PLYWOOD WORKS"
    sign.data.align_x, sign.data.align_y = "CENTER", "CENTER"
    sign.data.size = 0.42
    sign.data.extrude = 0.01
    sign.data.materials.append(toon("sign_paint", (0.98, 0.9, 0.55)))
    parts["readable_sign"] = [sign]
    parts["buildings"] = shop

    # Something far away for depth.
    far = []
    for i, (x, y, s) in enumerate(((-30, 45, 14), (5, 55, 18), (35, 48, 12))):
        far.append(
            sphere("hill", (0.36, 0.56, 0.32), (x, y, -s * 0.55), (s * 1.6, s, s))
        )
    far.append(
        cylinder(
            "radio_mast",
            (0.75, 0.2, 0.15),
            (14, 40, 7),
            0.25,
            14,
            verts=6,
            outline=0.05,
        )
    )
    for x, y in ((-8, 9), (-11, 13), (8, 10), (11, 14), (6, 16)):
        cylinder("tree.trunk", (0.38, 0.24, 0.14), (x, y, 0.8), 0.18, 1.6, outline=INK)
        sphere(
            "tree.crown", (0.25, 0.5, 0.22), (x, y, 2.4), (1.3, 1.3, 1.5), outline=INK
        )
    parts["far_depth"] = far

    # Something that moves: windsock, spinning propeller, drifting clouds.
    pole = cylinder(
        "windsock.pole", (0.85, 0.85, 0.85), (5.6, 2.8, 1.8), 0.04, 3.6, outline=0.012
    )
    sock_pivot = empty("windsock.pivot", (5.6, 2.8, 3.5))
    sock = cylinder(
        "windsock.sock",
        (0.95, 0.45, 0.15),
        (0.45, 0, 0),
        0.16,
        0.9,
        rot=(0, math.radians(90), 0),
        outline=0.012,
        parent=sock_pivot,
    )
    clouds = []
    for x, y, z in ((-10, 35, 13), (8, 38, 15), (22, 34, 11)):
        c = empty("cloud", (x, y, z))
        for dx, s in ((-1.4, 1.6), (0, 2.2), (1.5, 1.5)):
            sphere(
                "cloud.puff",
                (0.98, 0.98, 1.0),
                (dx, 0, 0),
                (s, s * 0.8, s * 0.8),
                parent=c,
            )
        clouds.append(c)
    parts["moving"] = [prop, sock_pivot, *clouds]
    parts["_pole"] = [pole, sock]
    return parts


def animate_world(parts, frame_end):
    prop = parts["moving"][0]
    prop.rotation_euler = (0, 0, 0)
    prop.keyframe_insert("rotation_euler", index=0, frame=1)
    prop.rotation_euler.x = math.radians(360 * frame_end / 6)  # one turn every 6 frames
    prop.keyframe_insert("rotation_euler", index=0, frame=frame_end)
    sock = parts["moving"][1]
    for f in range(1, frame_end + 1, 12):
        sock.rotation_euler = (
            0,
            math.radians(8 * math.sin(f / 7)),
            math.radians(25 * math.sin(f / 9)),
        )
        sock.keyframe_insert("rotation_euler", frame=f)
    for cloud in parts["moving"][2:]:
        cloud.keyframe_insert("location", frame=1)
        cloud.location.x += 2.5
        cloud.keyframe_insert("location", frame=frame_end)
    linear(prop)
    for cloud in parts["moving"][2:]:
        linear(cloud)


def linear(obj):
    if obj.animation_data and obj.animation_data.action:
        for fcurve in fcurves(obj):
            for key in fcurve.keyframe_points:
                key.interpolation = "LINEAR"


def fcurves(obj):
    action = obj.animation_data.action
    if hasattr(action, "fcurves") and len(action.fcurves):
        return action.fcurves
    # Blender 5 layered actions keep curves in channelbags.
    curves = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                curves += list(bag.fcurves)
    return curves


def constant(obj):
    if obj.animation_data and obj.animation_data.action:
        for fcurve in fcurves(obj):
            for key in fcurve.keyframe_points:
                key.interpolation = "CONSTANT"


# ------------------------------------------------------------ shots/acting


def seconds(t):
    return round(t * FPS) + 1


def build_camera(shots):
    """One camera on a track-to target. Holds drift; gaps between shots are fast whips."""
    cam_data = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    target = empty("camera.target", (0, 0, 1))
    track = cam.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    bpy.context.scene.camera = cam
    for shot in shots:
        start, end = seconds(shot["start"]), seconds(shot["end"])
        for frame, cam_loc, look in (
            (start, shot["cam_from"], shot["look_from"]),
            (end, shot["cam_to"], shot["look_to"]),
        ):
            cam.location, target.location = cam_loc, look
            cam_data.lens = shot.get("lens", 35)
            cam.keyframe_insert("location", frame=frame)
            target.keyframe_insert("location", frame=frame)
            cam_data.keyframe_insert("lens", frame=frame)
    for obj in (cam, target):
        for fcurve in fcurves(obj):
            for key in fcurve.keyframe_points:
                key.interpolation = "BEZIER"
                key.easing = "AUTO"
    return cam


def apply_acting(characters, acting):
    for event in acting:
        who = characters[event["character"]]
        frame = seconds(event["time"])
        if "pose" in event:
            who.set_pose(event["pose"], frame)
        if "facing" in event:
            who.set_facing(event["facing"], frame)
        if "location" in event:
            who.move_to(event["location"], frame)
        if "word" in event:
            who.set_mouth(event.get("face", "open"), frame)
            who.set_mouth("closed", frame + max(2, round(event.get("hold", 0.2) * FPS)))
    for who in characters.values():
        for obj in who.mouths.values():
            constant(obj)


def build_short():
    """Whole starter short from shots.json and acting.json. Returns (scene, characters, parts, shots)."""
    shots = load_json("shots.json")
    acting = load_json("acting.json")
    scene = new_scene()
    end = seconds(shots["shots"][-1]["end"])
    scene.frame_start, scene.frame_end = 1, end
    add_sun(tuple(shots["sun_rotation_deg"]))
    parts = build_workshop_street()
    animate_world(parts, end)
    characters = {
        role: Character(role, tuple(loc)) for role, loc in shots["cast"].items()
    }
    apply_acting(characters, acting)
    build_camera(shots["shots"])
    return scene, characters, parts, shots["shots"]


# -------------------------------------------------------------- rendering


def render_still(path, frame=None, note=None):
    scene = bpy.context.scene
    if frame is not None:
        scene.frame_set(frame)
    scene.render.use_stamp = note is not None
    if note is not None:
        r = scene.render
        for flag in (
            "date",
            "time",
            "render_time",
            "frame",
            "frame_range",
            "memory",
            "hostname",
            "camera",
            "lens",
            "scene",
            "marker",
            "filename",
            "sequencer_strip",
        ):
            setattr(r, f"use_stamp_{flag}", False)
        r.use_stamp_note = True
        r.stamp_note_text = note
        r.stamp_font_size = 22
        r.stamp_foreground = (1, 1, 1, 1)
        r.stamp_background = (0, 0, 0, 0.75)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return Path(path)


def read_rgb(path):
    """Image as an (height, width, 3) array of 0–255 sRGB values, top row first."""
    img = bpy.data.images.load(str(path), check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1, :, :3] * 255.0


def tile(paths, out, cols, gap=12, bg=(30, 34, 44)):
    """Contact sheet: images left to right, top to bottom."""
    imgs = [read_rgb(p) for p in paths]
    h, w = imgs[0].shape[:2]
    rows = math.ceil(len(imgs) / cols)
    sheet = np.empty(
        (rows * h + (rows + 1) * gap, cols * w + (cols + 1) * gap, 3), dtype=np.float32
    )
    sheet[:] = bg
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        y, x = gap + r * (h + gap), gap + c * (w + gap)
        sheet[y : y + h, x : x + w] = im
    H, W = sheet.shape[:2]
    rgba = np.ones((H, W, 4), dtype=np.float32)
    rgba[:, :, :3] = sheet[::-1] / 255.0
    image = bpy.data.images.new("sheet", W, H)
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = str(out)
    image.file_format = "PNG"
    image.save()
    return Path(out)


def head_in_frame(character, frame):
    """'ok' (whole head in frame), 'out' (none of it) or 'cropped' (partly in, partly out)."""
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    pts = [
        world_to_camera_view(scene, scene.camera, p) for p in character.head_points()
    ]
    inside = [0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0 for v in pts]
    return "ok" if all(inside) else "out" if not any(inside) else "cropped"


def camera_faces_sun(frame, limit=0.35):
    """True when the camera looks into the sunlight (light travelling toward the lens)."""
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    sun = bpy.data.objects["Sun"]
    light_dir = (sun.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    view_dir = (scene.camera.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    return view_dir.dot(-light_dir) > limit
