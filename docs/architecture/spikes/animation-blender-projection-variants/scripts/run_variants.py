"""Ticket 71: factorial variants of G4's projected set, rendered and measured.

BLENDER_USER_RESOURCES=<folder with fSpy importer + Ucupaint> \
  blender -b -P run_variants.py -- V2_DIR FSPY OUT CONFIGS
V2_DIR holds layers/ and surf/; CONFIGS is "all", "nm" (normal-map checks) or a
comma-separated list of config ids. Finished configs (metrics.json present) are skipped.

Per config and camera move it writes a beauty render and measures, from a coverage
pass and a painting-UV pass:
  smear   - texture looked up outside its image (edge pixels stretched to infinity)
  hole    - no geometry
  stretch - painting pixels magnified more than 2x in some direction (grazing faces)
  fill    - the rough fill behind a cut-out object
  synth   - texture synthesized beyond the painting (mirror, procedural or LaMa)
"""

import itertools
import json
import math
import os
import sys
import time

import addon_utils
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

V = Vector
argv = sys.argv[sys.argv.index("--") + 1 :]
V2, FSPY, OUT, WHICH = argv[0], argv[1], argv[2], argv[3]
LAY, SURF = os.path.join(V2, "layers"), os.path.join(V2, "surf")
SJ = json.load(open(os.path.join(SURF, "surfaces.json")))
LJ = json.load(open(os.path.join(LAY, "layers.json")))
os.makedirs(OUT, exist_ok=True)

FACTORS = {
    "door": ["card", "slab"],
    "leaf": ["floor", "fit"],
    "reveal": ["none", "proj", "flat"],
    "chair": ["wall", "card", "fold"],
    "surf": ["proj", "pad", "flat", "lama", "flatlama"],
}
DOOR_T, WALL_T = 0.04, 0.25  # assumed door and wall thickness (m)
MOVES = [
    ("locked", "orbit", 0, 1.0),
    ("orbit_-4", "orbit", -4, 1.0),
    ("orbit_+4", "orbit", 4, 1.0),
    ("orbit_-8", "orbit", -8, 1.0),
    ("orbit_+8", "orbit", 8, 1.0),
    ("orbit_-15", "orbit", -15, 1.0),
    ("orbit_+15", "orbit", 15, 1.0),
    ("small_6deg_push0.92", "orbit", 6, 0.92),
    ("large_35deg_push0.80", "orbit", 35, 0.80),
    ("dolly_15pct", "orbit", 0, 0.85),
    ("dolly_30pct", "orbit", 0, 0.70),
    ("truck_right_0.5m", "move", (0.5, 0, 0), None),
    ("crane_up_0.4m", "move", (0, 0, 0.4), None),
]


def cid(c):
    return "-".join(c[k] for k in FACTORS) + (
        "" if c.get("extra", "none") == "none" else "-" + c["extra"]
    )


# ---- one-time setup: add-ons and the fSpy camera ------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("fspy_blender", default_set=True)
uc = [m.__name__ for m in addon_utils.modules() if m.__name__.endswith("ucupaint")]
addon_utils.enable(uc[0], default_set=True)
scene = bpy.context.scene
bpy.ops.fspy_blender.import_project(filepath=FSPY, import_background_image=False)
cam = bpy.data.objects[os.path.basename(FSPY)]
W, H = scene.render.resolution_x, scene.render.resolution_y
scene.render.resolution_percentage = 100
move = cam.copy()
move.data = cam.data.copy()
move.name = "MoveCam"
scene.collection.objects.link(move)
scene.camera = move
KEEP = {cam.name, move.name}
bpy.context.view_layer.update()


def ray(px, py):
    tr, br, bl, tl = cam.data.view_frame(scene=scene)
    u, v = (px + 0.5) / W, 1 - (py + 0.5) / H
    p = bl + u * (br - bl) + v * (tl - bl)
    return cam.matrix_world.translation.copy(), (
        cam.matrix_world.to_3x3() @ p
    ).normalized()


def hit_plane(px, py, point, normal):
    o, d = ray(px, py)
    t = (V(point) - o).dot(V(normal)) / d.dot(V(normal))
    return o + t * d


def floor_pt(px, py):
    return hit_plane(px, py, (0, 0, 0), (0, 0, 1))


def proj_px(p):
    q = world_to_camera_view(scene, cam, V(p))
    return q.x * W, (1 - q.y) * H


# fixed scene measurements (same as ticket 54)
D = floor_pt(480, 815).y
D2 = floor_pt(420, 690).y
dl, dr = floor_pt(318, 815).x, floor_pt(522, 815).x
door_top = hit_plane(420, 340, (0, D, 0), (0, 1, 0)).z
ZC = SJ["ZCEIL"]
X0, X1 = -6.0, 6.0
r0, r1 = floor_pt(686, 929), floor_pt(960, 935)
r1 = r0 + (r1 - r0) * 1.15
rh = hit_plane(691, 275, r0, (r1 - r0).cross(V((0, 0, 1))).normalized()).z
# left leaf from a floor point (ticket 54)
lf0, hinge = floor_pt(266, 897), V((dl, D, 0))
lfh = hit_plane(259, 277, lf0, (hinge - lf0).cross(V((0, 0, 1))).normalized()).z
# left leaf constrained: doorway-wide, door-high, hinged on the jamb; angle fitted so
# the free edge lands on the painted free edge (x ~262 at mid height)
w_leaf = dr - dl
best = None
for i in range(200, 1700):
    a = math.radians(i / 10)
    fe = hinge + V((w_leaf * math.cos(a), -w_leaf * math.sin(a), 0))
    x, _ = proj_px(fe + V((0, 0, 1.2)))
    if fe.y > 0.5 and (best is None or abs(x - 262.5) < best[0]):
        best = (abs(x - 262.5), a, fe)
leaf_fit_err, leaf_fit_angle, lfit0 = best
# chair depths from its feet, seat height from the seat front edge
Zf, Zb = floor_pt(94, 866).y, floor_pt(33, 835).y
zs = hit_plane(60, 760, (0, Zf, 0), (0, 1, 0)).z
zt_b = hit_plane(60, 622, (0, Zb, 0), (0, 1, 0)).z
zt_f = hit_plane(60, 622, (0, Zf, 0), (0, 1, 0)).z


def xr_at(depth, x_px):
    return hit_plane(x_px, 700, (0, depth, 0), (0, 1, 0)).x


GEO_META = dict(
    D=D,
    D2=D2,
    doorway=[dl, dr],
    door_top=door_top,
    right_door_h=rh,
    leaf_floor=dict(width=(hinge - lf0).length, height=lfh),
    leaf_fit=dict(
        width=w_leaf,
        height=door_top,
        angle_deg=math.degrees(leaf_fit_angle),
        x_err_px=leaf_fit_err,
    ),
    chair=dict(front_depth=Zf, back_depth=Zb, seat_h=zs, back_top=zt_b),
)

# ---- images -------------------------------------------------------------------


def img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    return im


def L(name, **k):
    return img(os.path.join(LAY, name), **k)


def SF(name, **k):
    return img(os.path.join(SURF, name), **k)


# ---- geometry -------------------------------------------------------------------
def quad(name, p00, p10, p11, p01, n=24, m=None):
    m = m or n
    verts = [
        p00.lerp(p10, i / n).lerp(p01.lerp(p11, i / n), j / m)
        for j in range(m + 1)
        for i in range(n + 1)
    ]
    faces = [
        (
            j * (n + 1) + i,
            j * (n + 1) + i + 1,
            (j + 1) * (n + 1) + i + 1,
            (j + 1) * (n + 1) + i,
        )
        for j in range(m)
        for i in range(n)
    ]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def slab(name, p00, p10, p11, p01, t, n=24):
    """Card plus back face and four edges, thickness t away from the camera."""
    nrm = (p10 - p00).cross(p01 - p00).normalized()
    if nrm.dot(cam.matrix_world.translation - p00) > 0:
        nrm = -nrm
    off = nrm * t
    parts = [
        quad(name, p00, p10, p11, p01, n),
        quad(name + "_back", p10 + off, p00 + off, p01 + off, p11 + off, n),
        quad(name + "_e0", p00 + off, p00, p01, p01 + off, 2, n),
        quad(name + "_e1", p10, p10 + off, p11 + off, p11, 2, n),
        quad(name + "_e2", p01, p11, p11 + off, p01 + off, n, 2),
        quad(name + "_e3", p00 + off, p10 + off, p10, p00, n, 2),
    ]
    return parts


def build(c):
    g = {}  # name -> (objects, role)
    g["floor"] = (
        [
            quad(
                "floor",
                V((X0, 0.2, 0)),
                V((X1, 0.2, 0)),
                V((X1, D, 0)),
                V((X0, D, 0)),
                48,
            )
        ],
        "floor",
    )
    g["wall"] = (
        [
            quad(
                "wall_l",
                V((X0, D, 0)),
                V((dl, D, 0)),
                V((dl, D, ZC)),
                V((X0, D, ZC)),
                24,
            ),
            quad(
                "wall_r",
                V((dr, D, 0)),
                V((X1, D, 0)),
                V((X1, D, ZC)),
                V((dr, D, ZC)),
                24,
            ),
            quad(
                "wall_top",
                V((dl, D, door_top)),
                V((dr, D, door_top)),
                V((dr, D, ZC)),
                V((dl, D, ZC)),
                8,
            ),
        ],
        "wall",
    )
    g["ceiling"] = (
        [
            quad(
                "ceiling",
                V((X0, D, ZC)),
                V((X1, D, ZC)),
                V((X1, 0.2, ZC)),
                V((X0, 0.2, ZC)),
                24,
            )
        ],
        "ceiling",
    )
    g["inner"] = (
        [
            quad(
                "inner_floor",
                V((dl - 3, D, 0)),
                V((dr + 3, D, 0)),
                V((dr + 3, D2, 0)),
                V((dl - 3, D2, 0)),
                24,
            ),
            quad(
                "inner_back",
                V((dl - 3, D2, 0)),
                V((dr + 3, D2, 0)),
                V((dr + 3, D2, 3)),
                V((dl - 3, D2, 3)),
                24,
            ),
        ],
        "inner",
    )
    if c["reveal"] != "none":
        T = WALL_T
        g["reveal"] = (
            [
                quad(
                    "rev_l",
                    V((dl, D, 0)),
                    V((dl, D + T, 0)),
                    V((dl, D + T, door_top)),
                    V((dl, D, door_top)),
                    4,
                    12,
                ),
                quad(
                    "rev_r",
                    V((dr, D + T, 0)),
                    V((dr, D, 0)),
                    V((dr, D, door_top)),
                    V((dr, D + T, door_top)),
                    4,
                    12,
                ),
                quad(
                    "rev_top",
                    V((dl, D, door_top)),
                    V((dr, D, door_top)),
                    V((dr, D + T, door_top)),
                    V((dl, D + T, door_top)),
                    12,
                    4,
                ),
            ],
            "reveal",
        )

    def up(p, h):
        return p + V((0, 0, h))

    def mk(nm, a, b, h):
        if c["door"] == "slab":
            return slab(nm, a, b, up(b, h), up(a, h), DOOR_T)
        return [quad(nm, a, b, up(b, h), up(a, h))]

    g["door_r"] = (mk("door_r", r0, r1, rh), "door_r")
    if c["leaf"] == "floor":
        g["door_l"] = (mk("door_l", lf0, hinge, lfh), "door_l")
    else:
        g["door_l"] = (mk("door_l", lfit0, hinge, door_top), "door_l")
    if c["chair"] != "wall":
        xa, xb = (
            -260,
            135,
        )  # image x range: past the frame's left edge to the chair's right
        if c["chair"] == "card":
            a, b = V((xr_at(Zf, xa), Zf, 0)), V((xr_at(Zf, xb), Zf, 0))
            g["chair"] = ([quad("chair", a, b, up(b, zt_f), up(a, zt_f), 24)], "chair")
        else:
            fa, fb = V((xr_at(Zf, xa), Zf, 0)), V((xr_at(Zf, xb), Zf, 0))
            ba, bb = V((xr_at(Zb, xa), Zb, zs)), V((xr_at(Zb, xb), Zb, zs))
            g["chair"] = (
                [
                    quad("chair_front", fa, fb, up(fb, zs), up(fa, zs), 24),
                    quad("chair_seat", up(fa, zs), up(fb, zs), bb, ba, 24, 8),
                    quad(
                        "chair_back", ba, bb, up(bb, zt_b - zs), up(ba, zt_b - zs), 24
                    ),
                ],
                "chair",
            )
    return g


# ---- UVs ------------------------------------------------------------------------
PX, PY = SJ["PAD"]
FL, WL = SJ["FLOOR"], SJ["WALL"]


def add_uvs(ob, tex_space):
    me = ob.data
    pj = me.uv_layers.new(name="Projected")
    tx = me.uv_layers.new(name="Tex")
    for loop in me.loops:
        co = ob.matrix_world @ me.vertices[loop.vertex_index].co
        q = world_to_camera_view(scene, cam, co)
        pj.data[loop.index].uv = (q.x, q.y)
        if tex_space == "padded":
            uv = ((q.x * W + PX) / (W + 2 * PX), (q.y * H + PY) / (H + 2 * PY))
        elif tex_space == "floor":
            uv = (
                (co.x - FL["x0"]) / (FL["x1"] - FL["x0"]),
                (co.y - FL["y0"]) / (FL["y1"] - FL["y0"]),
            )
        elif tex_space == "const":
            uv = (0.5, 0.5)  # flat colour: never "outside" its texture
        elif tex_space == "wall":
            uv = (
                (co.x - WL["x0"]) / (WL["x1"] - WL["x0"]),
                (co.z - WL["z0"]) / (WL["z1"] - WL["z0"]),
            )
        else:
            uv = (q.x, q.y)
        tx.data[loop.index].uv = uv


# ---- materials ----------------------------------------------------------------------
def srgb_to_lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def new_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return mat, nt


def with_alpha(nt, shader_out, alpha_socket, out):
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha_socket, mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(shader_out, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def beauty_mat(name, image=None, colour=None, alpha_image=None):
    mat, nt = new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    if image is not None:
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "Tex"
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image, tex.extension = image, "EXTEND"
        nt.links.new(uvn.outputs[0], tex.inputs[0])
        nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    else:
        emit.inputs["Color"].default_value = (*colour, 1)
    if alpha_image is not None:
        with_alpha(nt, emit.outputs[0], tex.outputs["Alpha"], out)
    else:
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def cover_mat(name, cls_image=None, const_cls=(0, 0, 0), alpha_image=None):
    """R = texture lookup outside [0,1], G/B from the class image (fill, synthesized)."""
    mat, nt = new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "Tex"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs[0], sep.inputs[0])
    flags = []
    for axis in ("X", "Y"):
        for op, val in (("LESS_THAN", 0.0), ("GREATER_THAN", 1.0)):
            m = nt.nodes.new("ShaderNodeMath")
            m.operation, m.inputs[1].default_value = op, val
            nt.links.new(sep.outputs[axis], m.inputs[0])
            flags.append(m)
    acc = flags[0]
    for f in flags[1:]:
        mx = nt.nodes.new("ShaderNodeMath")
        mx.operation = "MAXIMUM"
        nt.links.new(acc.outputs[0], mx.inputs[0])
        nt.links.new(f.outputs[0], mx.inputs[1])
        acc = mx
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(acc.outputs[0], comb.inputs[0])
    if cls_image is not None:
        ct = nt.nodes.new("ShaderNodeTexImage")
        ct.image, ct.extension, ct.interpolation = cls_image, "EXTEND", "Closest"
        nt.links.new(uvn.outputs[0], ct.inputs[0])
        cs = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(ct.outputs["Color"], cs.inputs[0])
        nt.links.new(cs.outputs[1], comb.inputs[1])
        nt.links.new(cs.outputs[2], comb.inputs[2])
    else:
        comb.inputs[1].default_value, comb.inputs[2].default_value = (
            const_cls[1],
            const_cls[2],
        )
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(comb.outputs[0], emit.inputs["Color"])
    if alpha_image is not None:
        at = nt.nodes.new("ShaderNodeTexImage")
        at.image, at.extension = alpha_image, "EXTEND"
        nt.links.new(uvn.outputs[0], at.inputs[0])
        with_alpha(nt, emit.outputs[0], at.outputs["Alpha"], out)
    else:
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def uv_mat(name, alpha_image=None):
    """Emits the painting-projection UV, for measuring magnification."""
    mat, nt = new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "Projected"
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(uvn.outputs[0], emit.inputs["Color"])
    if alpha_image is not None:
        at = nt.nodes.new("ShaderNodeTexImage")
        at.image, at.extension = alpha_image, "EXTEND"
        tx = nt.nodes.new("ShaderNodeUVMap")
        tx.uv_map = "Tex"
        nt.links.new(tx.outputs[0], at.inputs[0])
        with_alpha(nt, emit.outputs[0], at.outputs["Alpha"], out)
    else:
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def ucupaint_door(obs, image):
    """G4 step 6 via Ucupaint's operators; the material is shared by all slab faces."""
    ob = obs[0]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.y_quick_ypaint_node_setup(
        type="EMISSION",
        enable_alpha=True,
        enable_metallic=False,
        enable_roughness=False,
        enable_height=False,
        enable_normal=False,
        switch_to_material_view=False,
    )
    bpy.ops.wm.y_open_existing_data_as_layer(
        type="IMAGE", image_name=image.name, uv_map="Projected"
    )
    mat = ob.active_material
    for o in obs[1:]:
        o.data.materials.append(mat)
    return mat


def surface_spec(c, role):
    """(tex_space, beauty image, class image, const colour) for a non-alpha surface."""
    v = "chair" if c["chair"] != "wall" else "base"
    canvas = {
        "proj": (None, f"bg_{v}.png", f"projcls_{v}.png"),
        "pad": ("padded", f"pad_{v}.png", f"padcls_{v}.png"),
        "lama": ("padded", f"lama_{v}.png", f"padcls_{v}.png"),
    }
    s = c["surf"]
    if s in ("flat", "flatlama") and role in ("floor", "wall", "ceiling"):
        if role == "ceiling":
            return (
                "const",
                None,
                None,
                [srgb_to_lin(x) for x in SJ[f"ceiling_rgb_{v}"]],
            )
        tag = "" if s == "flat" else "lama"
        cls = f"{role}{tag}cls_{v}.png" if role == "floor" else f"wallcls_{v}.png"
        return (role, f"{role}{tag}_{v}.png", cls, None)
    space, im, cls = canvas[s if s in canvas else "proj"]
    if role == "reveal" and c["reveal"] == "flat":
        return ("const", None, None, [srgb_to_lin(x) for x in LJ["reveal_rgb"]])
    if im.startswith("bg_"):
        return ("proj", os.path.join(LAY, im), cls, None)
    return (space, im, cls, None)


def apply(c, g, mode):
    """Assign beauty / cover / uv materials for the whole set."""
    for key, (obs, role) in g.items():
        for o in obs:
            o.data.materials.clear()
        if role in ("door_r", "door_l", "chair"):
            alpha = L(f"{role}.png")
            if mode == "beauty":
                if role.startswith("door"):
                    ucupaint_door(obs, alpha)
                    continue
                m = beauty_mat(f"b_{role}", alpha, alpha_image=alpha)
            elif mode == "cover":
                m = cover_mat(f"c_{role}", alpha_image=alpha)
            else:
                m = uv_mat(f"u_{role}", alpha)
        else:
            space, im, cls, colour = surface_spec(c, role)
            if mode == "beauty":
                image = (img(im) if os.path.isabs(im) else SF(im)) if im else None
                m = beauty_mat(f"b_{key}", image, colour)
            elif mode == "cover":
                m = cover_mat(
                    f"c_{key}",
                    SF(cls, non_color=True) if cls else None,
                    const_cls=(0, 0, 1),
                )
            else:
                m = uv_mat(f"u_{key}")
        for o in obs:
            o.data.materials.append(m)


def tex_space_for(c, role):
    if role in ("door_r", "door_l", "chair"):
        return "proj"
    return surface_spec(c, role)[0]


# ---- render + measure -----------------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.cycles.pixel_filter_type = "BOX"
scene.cycles.max_bounces = 0
scene.cycles.transparent_max_bounces = 8
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
pivot = V(((dl + dr) / 2, D, 1.3))
base = cam.matrix_world.copy()


def set_world(strength=0.0):
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    for n in w.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs["Color"].default_value = (1, 1, 1, 1)
            n.inputs["Strength"].default_value = strength
    scene.world = w


def place(kind, a, push):
    if kind == "orbit":
        m = (
            Matrix.Translation(pivot)
            @ Matrix.Rotation(math.radians(a), 4, "Z")
            @ Matrix.Translation(-pivot)
            @ base
        )
        m.translation = pivot + (m.translation - pivot) * push
    else:
        m = base.copy()
        m.translation = base.translation + V(a)
    move.matrix_world = m


def render_to(path, fmt, samples, filt=1.0, transparent=False, depth="8"):
    s = scene.render.image_settings
    s.file_format = fmt
    s.color_depth = depth
    s.color_mode = "RGBA" if transparent else "RGB"
    if fmt == "JPEG":
        s.quality = 92
    scene.render.film_transparent = transparent
    scene.cycles.samples = samples
    scene.cycles.filter_width = filt
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def pixels(path):
    im = bpy.data.images.load(path)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    w, h = im.size
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1]


def measure(cover_path, uv_path):
    cv = pixels(cover_path)
    hole = cv[..., 3] < 0.5
    smear = (cv[..., 0] > 0.5) & ~hole
    fill = (cv[..., 1] > 0.5) & ~hole & ~smear
    synth = (cv[..., 2] > 0.5) & ~hole & ~smear & ~fill
    uv = pixels(uv_path)
    U, Vv, A = uv[..., 0] * W, uv[..., 1] * H, uv[..., 3] > 0.5
    dux, dvx = U[:-1, 1:] - U[:-1, :-1], Vv[:-1, 1:] - Vv[:-1, :-1]
    duy, dvy = U[1:, :-1] - U[:-1, :-1], Vv[1:, :-1] - Vv[:-1, :-1]
    ok = A[:-1, :-1] & A[:-1, 1:] & A[1:, :-1]
    ok &= (
        (np.abs(dux) < 20)
        & (np.abs(dvx) < 20)
        & (np.abs(duy) < 20)
        & (np.abs(dvy) < 20)
    )
    # smallest singular value of the 2x2 Jacobian (painting px per screen px)
    a, b, c_, d = dux, duy, dvx, dvy
    s1 = a * a + b * b + c_ * c_ + d * d
    det = np.abs(a * d - b * c_)
    smin = np.sqrt(
        np.maximum(0, (s1 - np.sqrt(np.maximum(0, s1 * s1 - 4 * det * det))) / 2)
    )
    stretch = np.zeros_like(hole)
    stretch[:-1, :-1] = ok & (smin < 0.5)
    stretch &= ~hole & ~smear
    broken = smear | hole | stretch

    def pct(m):
        return round(float(m.mean() * 100), 3)

    return dict(
        smear=pct(smear),
        hole=pct(hole),
        stretch=pct(stretch),
        fill=pct(fill & ~stretch),
        synth=pct(synth & ~stretch),
        broken=pct(broken),
    )


def clear_scene():
    for o in list(bpy.data.objects):
        if o.name not in KEEP:
            bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights):
        for x in list(coll):
            if x.users == 0:
                coll.remove(x)
    for ng in list(bpy.data.node_groups):
        bpy.data.node_groups.remove(ng)
    for w in list(bpy.data.worlds):
        bpy.data.worlds.remove(w)


def lit_floor(c, g, normal_on, kind):
    """Normal-map checks on the flat floor: specular-only (painting stays emission) or lit albedo."""
    floor = g["floor"][0][0]
    floor.data.materials.clear()
    v = "chair" if c["chair"] != "wall" else "base"
    mat, nt = new_mat("lit_floor")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "Tex"
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.extension = SF(f"floor_{v}.png"), "EXTEND"
    nt.links.new(uvn.outputs[0], tex.inputs[0])
    if kind == "spec":
        bs.inputs["Base Color"].default_value = (0, 0, 0, 1)
        nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = 1.0
        bs.inputs["Roughness"].default_value = 0.3
    else:
        nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.8
    if normal_on:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nmt = nt.nodes.new("ShaderNodeTexImage")
        nmt.image = SF("floor_normal.png", non_color=True)
        nt.links.new(uvn.outputs[0], nmt.inputs[0])
        nt.links.new(nmt.outputs["Color"], nm.inputs["Color"])
        nm.inputs["Strength"].default_value = 1.0
        nt.links.new(nm.outputs[0], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    floor.data.materials.append(mat)
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("Sun", sun)
    scene.collection.objects.link(so)
    so.rotation_euler = (
        math.radians(55),
        0,
        math.radians(-120),
    )  # low light from the right, like the painting
    scene.cycles.max_bounces = 2
    set_world(0.3 if kind == "lit" else 0.0)


def run_config(c):
    name = cid(c)
    d = os.path.join(OUT, name)
    if os.path.exists(os.path.join(d, "metrics.json")):
        return
    os.makedirs(d, exist_ok=True)
    t0 = time.time()
    clear_scene()
    scene.cycles.max_bounces = 0
    set_world(0.0)
    g = build(c)
    for key, (obs, role) in g.items():
        for o in obs:
            add_uvs(o, tex_space_for(c, role))
    apply(c, g, "beauty")
    extra = c.get("extra", "none")
    if extra != "none":
        lit_floor(
            c,
            g,
            normal_on=not extra.endswith("_off"),
            kind="spec" if "spec" in extra else "lit",
        )
    res = {"config": c, "moves": {}}
    for mv, kind, a, push in MOVES:
        place(kind, a, push)
        ext = "png" if mv == "locked" else "jpg"
        render_to(
            os.path.join(d, f"beauty_{mv}.{ext}"), "PNG" if ext == "png" else "JPEG", 16
        )
    if extra == "none":
        scene.cycles.max_bounces = 0
        set_world(0.0)
        apply(c, g, "cover")
        for mv, kind, a, push in MOVES:
            place(kind, a, push)
            render_to(os.path.join(d, f"cover_{mv}.png"), "PNG", 4, transparent=True)
        apply(c, g, "uv")
        for mv, kind, a, push in MOVES:
            place(kind, a, push)
            up = os.path.join(d, f"uv_{mv}.exr")
            render_to(up, "OPEN_EXR", 1, filt=0.01, transparent=True, depth="32")
            res["moves"][mv] = measure(os.path.join(d, f"cover_{mv}.png"), up)
            os.remove(up)
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(d, "metrics.json"), "w"), indent=1)
    print("CONFIG_DONE", name, res["seconds"], flush=True)


if WHICH == "all":
    configs = [
        dict(zip(FACTORS, vals)) for vals in itertools.product(*FACTORS.values())
    ]
elif WHICH == "nm":
    configs = [
        dict(door="slab", leaf="fit", reveal="flat", chair="fold", surf="flat", extra=e)
        for e in ("nm_spec", "nm_spec_off", "nm_lit", "nm_lit_off")
    ]
else:
    configs = []
    for s in WHICH.split(","):
        parts = s.split("-")
        c = dict(zip(FACTORS, parts[:5]))
        if len(parts) > 5:
            c["extra"] = "-".join(parts[5:])
        configs.append(c)
json.dump(
    {
        "blender": bpy.app.version_string,
        "geometry": GEO_META,
        "moves": MOVES,
        "factors": FACTORS,
        "door_thickness_m": DOOR_T,
        "wall_thickness_m": WALL_T,
    },
    open(os.path.join(OUT, f"run_{bpy.app.version_string.split()[0]}.json"), "w"),
    indent=1,
    default=str,
)
for c in configs:
    run_config(c)
print("VARIANTS_DONE", len(configs))
