"""Ticket 54: run G4's steps on a real painting in headless Blender.

Needs the fSpy importer and Ucupaint installed, so no --factory-startup:
BLENDER_USER_RESOURCES=<user folder> blender -b -P run_g4.py -- WORK OUT [gif]
WORK holds strandgade.fspy and layers/; the painting is WORK/../painting/c2.png.
"""

import json
import math
import os
import sys
import time

import addon_utils
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1 :]
WORK, OUT = argv[0], argv[1]
MAKE_GIF = "gif" in argv[2:]
os.makedirs(OUT, exist_ok=True)
LAY = os.path.join(WORK, "layers")
log = {"blender": bpy.app.version_string, "steps": {}, "failures": []}


def note(step, **kw):
    log["steps"].setdefault(step, {}).update(kw)


# ---- step 3: import the .fspy with the fSpy importer add-on -----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
for mod in ("fspy_blender",):
    addon_utils.enable(mod, default_set=True)
fspy_ver = [
    m.bl_info.get("version")
    for m in addon_utils.modules()
    if m.__name__ == "fspy_blender"
]
scene = bpy.context.scene
try:
    res = bpy.ops.fspy_blender.import_project(
        filepath=os.path.join(WORK, "strandgade.fspy"), import_background_image=True
    )
    note("3_import", result=list(res), background_image=True)
except Exception as e:  # headless has no 3D view; record and retry without it
    log["failures"].append(f"import with background image: {type(e).__name__}: {e}")
    res = bpy.ops.fspy_blender.import_project(
        filepath=os.path.join(WORK, "strandgade.fspy"), import_background_image=False
    )
    note("3_import", result=list(res), background_image=False)
cam = bpy.data.objects["strandgade.fspy"]
scene.camera = cam
note(
    "3_import",
    importer_version=fspy_ver,
    angle_deg=math.degrees(cam.data.angle),
    lens_mm=cam.data.lens,
    sensor_fit=cam.data.sensor_fit,
    shift=[cam.data.shift_x, cam.data.shift_y],
    matrix=[list(r) for r in cam.matrix_world],
    resolution=[scene.render.resolution_x, scene.render.resolution_y],
    units=[scene.unit_settings.system, scene.unit_settings.length_unit],
)
W, H = scene.render.resolution_x, scene.render.resolution_y
scene.render.resolution_percentage = 100
bpy.context.view_layer.update()


# ---- helpers ----------------------------------------------------------------
def ray(px, py):
    tr, br, bl, tl = cam.data.view_frame(scene=scene)
    u, v = (px + 0.5) / W, 1 - (py + 0.5) / H
    p = bl + u * (br - bl) + v * (tl - bl)
    o = cam.matrix_world.translation.copy()
    return o, (cam.matrix_world.to_3x3() @ p).normalized()


def hit_plane(px, py, point, normal):
    o, d = ray(px, py)
    t = (Vector(point) - o).dot(Vector(normal)) / d.dot(Vector(normal))
    return o + t * d


def floor_pt(px, py):
    return hit_plane(px, py, (0, 0, 0), (0, 0, 1))


def quad(name, p00, p10, p11, p01, n=24):
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            a, b = i / n, j / n
            bot = p00.lerp(p10, a)
            top = p01.lerp(p11, a)
            verts.append(bot.lerp(top, b))
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            faces.append((k, k + 1, k + n + 2, k + n + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


V = Vector
# ---- step 4: block shapes from hand-read painting points --------------------
D = floor_pt(480, 815).y  # back-wall base line
D2 = floor_pt(420, 690).y  # inner room back-wall base, seen through the door
dl, dr = floor_pt(318, 815).x, floor_pt(522, 815).x  # doorway jambs
door_top = hit_plane(420, 340, (0, D, 0), (0, 1, 0)).z
X0, X1, ZT = -6.0, 6.0, 6.0
geo = {}
geo["floor"] = quad(
    "floor", V((X0, 0.2, 0)), V((X1, 0.2, 0)), V((X1, D, 0)), V((X0, D, 0))
)
geo["wall_l"] = quad(
    "wall_l", V((X0, D, 0)), V((dl, D, 0)), V((dl, D, ZT)), V((X0, D, ZT))
)
geo["wall_r"] = quad(
    "wall_r", V((dr, D, 0)), V((X1, D, 0)), V((X1, D, ZT)), V((dr, D, ZT))
)
geo["wall_top"] = quad(
    "wall_top",
    V((dl, D, door_top)),
    V((dr, D, door_top)),
    V((dr, D, ZT)),
    V((dl, D, ZT)),
    n=8,
)
geo["inner_floor"] = quad(
    "inner_floor",
    V((dl - 1, D, 0)),
    V((dr + 1, D, 0)),
    V((dr + 1, D2, 0)),
    V((dl - 1, D2, 0)),
    n=12,
)
geo["inner_back"] = quad(
    "inner_back",
    V((dl - 1, D2, 0)),
    V((dr + 1, D2, 0)),
    V((dr + 1, D2, 3)),
    V((dl - 1, D2, 3)),
    n=12,
)
# right door: vertical plane through two floor points, height from its top corner
r0, r1 = floor_pt(686, 929), floor_pt(960, 935)
r1 = r0 + (r1 - r0) * 1.15  # carry past the frame edge; the door continues
nrm = (r1 - r0).cross(V((0, 0, 1))).normalized()
rh = hit_plane(691, 275, r0, nrm).z
geo["door_r"] = quad("door_r", r0, r1, r1 + V((0, 0, rh)), r0 + V((0, 0, rh)))
# left door leaf: hinge on the doorway jamb at the wall, free edge on the floor
l0, l1 = floor_pt(266, 897), V((dl, D, 0))
nrm = (l1 - l0).cross(V((0, 0, 1))).normalized()
lh = hit_plane(259, 277, l0, nrm).z
geo["door_l"] = quad("door_l", l0, l1, l1 + V((0, 0, lh)), l0 + V((0, 0, lh)))
note(
    "4_block",
    back_wall_depth_m=D,
    inner_wall_depth_m=D2,
    doorway_width_m=dr - dl,
    doorway_height_m=door_top,
    right_door_height_m=rh,
    left_door_height_m=lh,
    right_door_angle_deg=math.degrees(math.atan2((r1 - r0).y, (r1 - r0).x)),
    left_leaf_width_m=(l1 - l0).length,
)

# ---- step 5: project UVs through the locked camera ---------------------------
for ob in geo.values():
    me = ob.data
    uv = me.uv_layers.new(name="Projected")
    for loop in me.loops:
        p = world_to_camera_view(
            scene, cam, ob.matrix_world @ me.vertices[loop.vertex_index].co
        )
        uv.data[loop.index].uv = (p.x, p.y)


def img(name):
    return bpy.data.images.load(os.path.join(LAY, name), check_existing=True)


def emission_mat(name, image, alpha=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.extension = image, "EXTEND"
    emit = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(emit.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


bg = emission_mat("Projected_bg", img("bg.png"))
for k in ("floor", "wall_l", "wall_r", "wall_top", "inner_floor", "inner_back"):
    geo[k].data.materials.append(bg)

# ---- step 6: doors as alpha layers via Ucupaint Quick Node Setup -------------
uc = [m for m in addon_utils.modules() if m.__name__.endswith("ucupaint")]
note("6_ucupaint", module=[m.__name__ for m in uc])
ucupaint_ok = {}
if uc:
    addon_utils.enable(uc[0].__name__, default_set=True)
for k in ("door_r", "door_l"):
    ob = geo[k]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    try:
        r1_ = bpy.ops.wm.y_quick_ypaint_node_setup(
            type="EMISSION",
            enable_alpha=True,
            enable_metallic=False,
            enable_roughness=False,
            enable_height=False,
            enable_normal=False,
            switch_to_material_view=False,
        )
        image = img(f"{k}.png")
        r2_ = bpy.ops.wm.y_open_existing_data_as_layer(
            type="IMAGE", image_name=image.name, uv_map="Projected"
        )
        mat = ob.active_material
        groups = [n for n in mat.node_tree.nodes if n.type == "GROUP"]
        ucupaint_ok[k] = {
            "quick_setup": list(r1_),
            "open_layer": list(r2_),
            "material": mat.name,
            "nodes": sorted(n.bl_idname for n in mat.node_tree.nodes),
            "group": groups[0].node_tree.name if groups else None,
            "layers": [layer.name for layer in groups[0].node_tree.yp.layers]
            if groups
            else None,
            "channels": [c.name for c in groups[0].node_tree.yp.channels]
            if groups
            else None,
        }
    except Exception as e:
        log["failures"].append(f"ucupaint {k}: {type(e).__name__}: {e}")
        ob.data.materials.clear()
        ob.data.materials.append(
            emission_mat(f"Projected_{k}", img(f"{k}.png"), alpha=True)
        )
        ucupaint_ok[k] = {"fallback": "manual Mix Shader(Transparent, Emission)"}
note("6_ucupaint", doors=ucupaint_ok)

# ---- render settings ----------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = False
scene.cycles.pixel_filter_type = "BOX"
scene.cycles.filter_width = 1.0
scene.cycles.max_bounces = 0
scene.cycles.transparent_max_bounces = 8
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.world = bpy.data.worlds.new("Black")
scene.world.color = (0, 0, 0)
# Blender 5.x gives a new world a node tree with a grey Background, and
# world.color no longer reaches the render; set the node too.
note(
    "render",
    world_use_nodes_default=bool(
        getattr(scene.world, "use_nodes", False) or scene.world.node_tree
    ),
)
if scene.world.node_tree:
    for n in scene.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs["Color"].default_value = (0, 0, 0, 1)
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

# ---- step 8: never move the projection camera; move a copy -------------------
move = cam.copy()
move.data = cam.data.copy()
move.name = "MoveCam"
scene.collection.objects.link(move)
scene.camera = move
pivot = V(((dl + dr) / 2, D, 1.3))
base = cam.matrix_world.copy()


def place(deg=0.0, push=1.0):
    m = (
        Matrix.Translation(pivot)
        @ Matrix.Rotation(math.radians(deg), 4, "Z")
        @ Matrix.Translation(-pivot)
        @ base
    )
    loc = m.translation
    m.translation = pivot + (loc - pivot) * push
    move.matrix_world = m


def render(name):
    scene.render.filepath = os.path.join(OUT, name)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return round(time.time() - t, 2)


MOVES = [
    ("locked", 0, 1.0),
    ("orbit_-15", -15, 1.0),
    ("orbit_-8", -8, 1.0),
    ("orbit_-4", -4, 1.0),
    ("orbit_+4", 4, 1.0),
    ("orbit_+8", 8, 1.0),
    ("orbit_+15", 15, 1.0),
    ("starter_small_6deg_push0.92", 6, 0.92),
    ("starter_large_35deg_push0.80", 35, 0.80),
    ("dolly_in_15pct", 0, 0.85),
    ("dolly_in_30pct", 0, 0.70),
]
times = {}
for name, deg, push in MOVES:
    place(deg, push)
    times[name] = render(f"beauty_{name}.png")
note("8_moves", pivot=list(pivot), render_seconds=times, moves=MOVES)

# ---- coverage pass: what each move shows that the painting never painted ------
# R = UV outside the painting (edge smear), G = inside the rough fill behind a
# door (revealed occlusion), B = 0.2 on any geometry (B = 0 means a hole).
fillmask = img("fillmask.png")
fillmask.colorspace_settings.name = "Non-Color"


def debug_mat(name, alpha_image=None, use_fill=True):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "Projected"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs[0], sep.inputs[0])
    outside = None
    for axis in ("X", "Y"):
        lo = nt.nodes.new("ShaderNodeMath")
        lo.operation = "LESS_THAN"
        lo.inputs[1].default_value = 0.0
        hi = nt.nodes.new("ShaderNodeMath")
        hi.operation = "GREATER_THAN"
        hi.inputs[1].default_value = 1.0
        nt.links.new(sep.outputs[axis], lo.inputs[0])
        nt.links.new(sep.outputs[axis], hi.inputs[0])
        s = nt.nodes.new("ShaderNodeMath")
        s.operation = "MAXIMUM"
        nt.links.new(lo.outputs[0], s.inputs[0])
        nt.links.new(hi.outputs[0], s.inputs[1])
        if outside is None:
            outside = s
        else:
            s2 = nt.nodes.new("ShaderNodeMath")
            s2.operation = "MAXIMUM"
            nt.links.new(outside.outputs[0], s2.inputs[0])
            nt.links.new(s.outputs[0], s2.inputs[1])
            outside = s2
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    comb.inputs[2].default_value = 0.2
    nt.links.new(outside.outputs[0], comb.inputs[0])
    if use_fill:
        ft = nt.nodes.new("ShaderNodeTexImage")
        ft.image, ft.extension, ft.interpolation = fillmask, "EXTEND", "Closest"
        nt.links.new(uvn.outputs[0], ft.inputs[0])
        nt.links.new(ft.outputs["Color"], comb.inputs[1])
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(comb.outputs[0], emit.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if alpha_image:
        at = nt.nodes.new("ShaderNodeTexImage")
        at.image, at.extension = alpha_image, "EXTEND"
        nt.links.new(uvn.outputs[0], at.inputs[0])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(at.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(emit.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


saved = {k: list(ob.data.materials) for k, ob in geo.items()}
dbg_bg = debug_mat("dbg_bg")
for k, ob in geo.items():
    ob.data.materials.clear()
    if k.startswith("door"):
        ob.data.materials.append(debug_mat(f"dbg_{k}", img(f"{k}.png"), use_fill=False))
    else:
        ob.data.materials.append(dbg_bg)
scene.cycles.samples = 8
for name, deg, push in MOVES:
    place(deg, push)
    render(f"cover_{name}.png")
for k, ob in geo.items():
    ob.data.materials.clear()
    for m in saved[k]:
        ob.data.materials.append(m)
scene.cycles.samples = 32

# ---- control: one unsplit painting projected on everything -------------------
if MAKE_GIF:
    plain = emission_mat(
        "Projected_plain",
        bpy.data.images.load(os.path.join(WORK, "..", "painting", "c2.png")),
    )
    for k, ob in geo.items():
        ob.data.materials.clear()
        ob.data.materials.append(plain)
    for name, deg, push in MOVES:
        if name in ("orbit_-8", "orbit_+8", "locked"):
            place(deg, push)
            render(f"control_unsplit_{name}.png")
    for k, ob in geo.items():
        ob.data.materials.clear()
        for m in saved[k]:
            ob.data.materials.append(m)


# ---- overlay data: projected edges and a 0.5 m floor grid --------------------
def proj(p):
    q = world_to_camera_view(scene, cam, p)
    return [q.x * W, (1 - q.y) * H, q.z]


segs = {"floor_grid": [], "shapes": {}}
for i in range(-12, 13):
    x = i * 0.5
    segs["floor_grid"].append([proj(V((x, 0.5, 0))), proj(V((x, D, 0)))])
y = 1.0
while y <= D + 1e-6:
    segs["floor_grid"].append([proj(V((X0, y, 0))), proj(V((X1, y, 0)))])
    y += 0.5
for k, ob in geo.items():
    me = ob.data
    n = int(round(math.sqrt(len(me.vertices)))) - 1
    c = [
        ob.matrix_world @ me.vertices[i].co
        for i in (0, n, (n + 1) * (n + 1) - 1, n * (n + 1))
    ]
    segs["shapes"][k] = [proj(c[i]) for i in range(4)]
json.dump(segs, open(os.path.join(OUT, "overlay.json"), "w"))

# ---- step 7 + gif: small orbit while the left door leaf swings ----------------
if MAKE_GIF:
    scene.render.resolution_percentage = 50
    scene.cycles.samples = 16
    leaf = geo["door_l"]
    hinge = l1.copy()
    leaf_base = leaf.matrix_world.copy()
    N = 36
    for f in range(N):
        s = math.sin(2 * math.pi * f / N)
        place(8 * s, 1.0)
        ang = 12 * (1 - math.cos(2 * math.pi * f / N)) / 2
        leaf.matrix_world = (
            Matrix.Translation(hinge)
            @ Matrix.Rotation(math.radians(-ang), 4, "Z")
            @ Matrix.Translation(-hinge)
            @ leaf_base
        )
        render(f"gif/frame_{f:02d}.png")
    leaf.matrix_world = leaf_base
    note(
        "7_animate",
        element="left door leaf swings up to 12 deg about its hinge",
        frames=N,
        orbit_deg=8,
    )

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "projected_set.blend"))
json.dump(log, open(os.path.join(OUT, "log.json"), "w"), indent=1, default=str)
print("G4_DONE", json.dumps(log["failures"]))
