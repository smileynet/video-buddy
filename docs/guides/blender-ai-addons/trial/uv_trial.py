"""Unwrap each test asset with one method, time it, measure UV quality and render checker views.

Run: blender -b out/assets.blend -P uv_trial.py -- METHOD [key=value ...]

Methods (fields after ":" are optional):
  smart_uv                     Smart UV Project, 66°
  smart_slim[:ANGLE[:ITERS]]   Smart UV cuts, then Minimum Stretch (SLIM)
  sharp_abf[:DEG]              seams on edges sharper than DEG, Angle Based, axis-aligned pack
  sharp_slim[:DEG[:ITERS]]     seams on edges sharper than DEG, Minimum Stretch
  slim_weighted[:DEG[:FACTOR]] sharp_slim with a "uv_importance" vertex group on the head's face
  boundary_slim[:ITERS]        no seams (open borders only), Minimum Stretch with fill holes
  smart_slim:ANGLE:ITERS:FACTOR  the same, with the head-front importance weight at FACTOR
  mirror_smart[:ANGLE]         head only: cut in half, Smart UV seams on that half, Mirror
                               modifier, Mio3 UV's Unwrap Virtual Mirror, then apply the modifier
  mirror_uvgami:mio3|modifier  head only: cut in half, UVgami Less Stretch on the half, then
                               Mio3 Unwrap Virtual Mirror, or a plain Mirror modifier that copies
                               the UVs onto the other side
  split_parts:uvgami|smartslim composite only: separate by material, unwrap each part with its
                               own method (head: UVgami Less Stretch or Smart UV 80 + Minimum
                               Stretch 30; crate: Smart UV; cloth: border-only Minimum Stretch),
                               join, average island scale and pack once
  two_layer:UV0:UV1            UV0 for textures (uvgami or smartslim), plus a "Lightmap" layer
                               (xatlas, lightmap or smart); bakes ambient occlusion into it and
                               exports glTF to check both layers survive
  BASE+FINISH[+FINISH]         a finishing step after any method: Mio3 UV gridify, rectify or
                               orient (then an axis-aligned re-pack); pack:SHAPE:ROTATE:MARGIN
                               (Pack Islands, FRACTION margin) or avgpack:... (Average Islands
                               Scale first); split:ANGLE (cut the largest island along Smart UV
                               Project's seams, then Minimum Stretch on that island)
  mio3_seam, smart_mio3_relax  the first trial's Mio3 UV attempts
  uvgami[:ENGINE[:PRIORITY[:MODE]]] [margin=..] [proxy_mode=..]
                               UVgami in the profile BLENDER_USER_RESOURCES points to
  existing:LABEL               measure UVs already in the .blend (made by au_runner.py, or saved
                               with TRIAL_SAVE=path.blend by an earlier run)
  operator <bpy.ops idname> [key=value ...]   any add-on unwrap operator

Set TRIAL_ASSETS=organic,cloth to run a subset, TRIAL_TAG=r2 to keep a repeat run apart. Results go to out/b<Blender major>/<method>/:
metrics.json, checker_<asset>.png and uv_<asset>.png. Every asset is also re-packed the same
way afterwards (S1 in next-spikes.md) and measured again under "repacked", so UV coverage
compares unwraps rather than each tool's packer.
"""

import json
import math
import os
import sys
import time

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from uv_metrics import measure, vertex_importance

ASSETS = os.environ.get("TRIAL_ASSETS", "organic,hard_surface,cloth").split(",")
MARGIN = 0.01
IMPORTANCE = "uv_importance"
HERE = os.path.dirname(os.path.abspath(__file__))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :]
    method = argv[0]
    op = None
    if method == "operator":
        op, argv = argv[1], argv[1:]
        method = op.replace(".", "_")
    kwargs = {}
    for kv in argv[1:]:
        k, v = kv.split("=", 1)
        try:
            kwargs[k] = json.loads(v)
        except json.JSONDecodeError:
            kwargs[k] = v
    return method, op, kwargs


def fields(method, defaults):
    """'name:a:b' -> [a, b], padded with defaults."""
    given = method.split(":")[1:]
    return given + list(defaults[len(given) :])


# Every setting is passed explicitly: uv.unwrap reads unpassed settings from the scene's
# tool settings and writes passed ones back, so omitted ones can leak between runs.
def smart_project(angle):
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(angle),
        margin_method="SCALED",
        rotate_method="AXIS_ALIGNED_Y",
        island_margin=MARGIN,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=False,
    )


def unwrap_uv(
    method,
    iterations=10,
    fill_holes=False,
    no_flip=False,
    use_weights=False,
    weight_factor=1.0,
):
    bpy.ops.uv.unwrap(
        method=method,
        fill_holes=fill_holes,
        correct_aspect=True,
        use_subsurf_data=False,
        margin_method="SCALED",
        margin=MARGIN,
        no_flip=no_flip,
        iterations=iterations,
        use_weights=use_weights,
        weight_group=IMPORTANCE,
        weight_factor=weight_factor,
    )


def pack(
    rotate_method="ANY",
    margin_method="SCALED",
    margin=MARGIN,
    shape_method="CONCAVE",
    merge_overlap=False,
):
    bpy.ops.uv.pack_islands(
        udim_source="CLOSEST_UDIM",
        rotate=True,
        rotate_method=rotate_method,
        scale=True,
        merge_overlap=merge_overlap,
        margin_method=margin_method,
        margin=margin,
        pin=False,
        shape_method=shape_method,
    )


def mark_sharp_seams(obj, degrees):
    # Same test as Select Sharp Edges (face angle above the limit); open borders need no seam.
    bm = bmesh.from_edit_mesh(obj.data)
    limit = math.radians(degrees)
    for e in bm.edges:
        e.seam = len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit
    bmesh.update_edit_mesh(obj.data)


def add_face_importance(obj):
    group = obj.vertex_groups.get(IMPORTANCE) or obj.vertex_groups.new(name=IMPORTANCE)
    for v in obj.data.vertices:
        group.add([v.index], vertex_importance(v.normal), "REPLACE")


def select_only(obj):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def mark_seams_from_uv_splits(obj):
    # uv.seams_from_islands relies on UV-editor selection, which is empty in background mode.
    bm = bmesh.from_edit_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        ends = [
            {
                lp.vert.index: tuple(round(c, 6) for c in lp[uv].uv)
                for lp in f.loops
                if lp.vert in e.verts
            }
            for f in e.link_faces
        ]
        e.seam = ends[0] != ends[1]
    bmesh.update_edit_mesh(obj.data)


def unwrap_uvgami(obj, method, options):
    import uvgami_driver

    engine, priority, mode = fields(method, ["OPTCUTS", "BALANCED", "AUTO"])
    props = bpy.context.scene.uvgami
    props.engine = engine.upper()
    props.priority = priority.upper()
    if engine.upper() == "OPTCUTS":
        props.optcuts.mode = mode.upper()
    for key, value in options.items():  # e.g. margin=0.001 proxy_mode=OFF
        setattr(props, key, value)
    prefs = uvgami_driver.preferences()
    prefs.show_progress_bar = prefs.show_popup = prefs.autosave = False
    select_only(obj)
    t0 = time.perf_counter()
    result = bpy.ops.uvgami.start()
    if result != {"FINISHED"}:
        raise RuntimeError(f"uvgami.start on {obj.name}: {result}")
    m = uvgami_driver.manager()
    try:
        uvgami_driver.pump(lambda: not m.is_active)
    except TimeoutError:
        # Cancel, or every later asset in this run fails with "Finish or cancel the
        # current unwrap first" instead of being tried.
        m.end_session()
        raise
    seconds = time.perf_counter() - t0
    out = bpy.data.objects.get(f"{obj.name}_unwrapped")
    if out is None:
        raise RuntimeError(f"UVgami produced no {obj.name}_unwrapped object")
    return seconds, out


def replace_object(old, new):
    """Give new the old object's name, so later steps and saved files find it."""
    name = old.name
    bpy.data.objects.remove(old)
    new.name = name
    return new


def edit_all(obj):
    select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.context.tool_settings.use_uv_select_sync = True
    bpy.ops.mesh.select_all(action="SELECT")


def unwrap(obj, method, op, kwargs):
    """Run the base method; returns (seconds, object holding the result)."""
    name = method.split(":")[0]
    if name == "existing":
        # UVs already made by another run (au_runner.py, TRIAL_SAVE or a saved result.blend);
        # no unwrap time here. A saved mirrored result carries its half for measuring.
        half = bpy.data.objects.get(f"{obj.name}_half")
        if half is not None:
            HALVES[obj.name] = half
        return float("nan"), obj
    if name == "uvgami":
        seconds, out = unwrap_uvgami(obj, method, kwargs)
        return seconds, replace_object(obj, out)
    if name == "mirror_uvgami":
        return mirror_uvgami(obj, method)
    if name == "split_parts":
        return split_parts(obj, method)
    if name == "two_layer":
        return two_layer(obj, method)
    select_only(obj)
    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
    if name == "slim_weighted" or (name == "smart_slim" and len(method.split(":")) > 3):
        add_face_importance(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    t0 = time.perf_counter()
    if name == "smart_uv":
        smart_project(66)
    elif name == "smart_slim":
        # Smart UV Project picks the cuts; Minimum Stretch (SLIM, Blender 4.3+) relaxes each
        # island. An optional third field turns on the head-front importance weight.
        angle, iters, factor = fields(method, [66, 10, None])
        smart_project(float(angle))
        mark_seams_from_uv_splits(obj)
        unwrap_uv(
            "MINIMUM_STRETCH",
            iterations=int(iters),
            use_weights=factor is not None,
            weight_factor=float(factor) if factor is not None else 1.0,
        )
        pack()
    elif name == "sharp_abf":
        (deg,) = fields(method, [30])
        mark_sharp_seams(obj, float(deg))
        unwrap_uv("ANGLE_BASED")
        pack(rotate_method="CARDINAL")
    elif name in ("sharp_slim", "slim_weighted"):
        deg, extra = fields(method, [30, 30 if name == "sharp_slim" else 1.0])
        mark_sharp_seams(obj, float(deg))
        if name == "sharp_slim":
            unwrap_uv("MINIMUM_STRETCH", iterations=int(extra), no_flip=True)
        else:
            unwrap_uv(
                "MINIMUM_STRETCH",
                iterations=30,
                no_flip=True,
                use_weights=True,
                weight_factor=float(extra),
            )
        pack()
    elif name == "boundary_slim":
        (iters,) = fields(method, [50])
        boundary_slim(obj, int(iters))
    elif name == "mirror_smart":
        (angle,) = fields(method, [80])
        mirror_smart(obj, float(angle))
    elif name == "mio3_seam":
        # Mio3 UV's "Mark Seam by Angle" rule (50°, no Box Mode). The operator itself reads
        # the 3D viewport's view matrix, which background mode lacks, so call its rule directly.
        from bl_ext.user_default.mio3_uv.operators import seam as mio3_seam

        # Class renamed between Mio3 UV 1.5 (MIO3UV_OT_seam) and 2.x (UV_OT_mio3_seam).
        seam_op = (
            getattr(mio3_seam, "UV_OT_mio3_seam", None) or mio3_seam.MIO3UV_OT_seam
        )
        bm = bmesh.from_edit_mesh(obj.data)
        seam_op.mark_seam_by_angle(set(bm.faces), math.radians(50))
        bmesh.update_edit_mesh(obj.data)
        unwrap_uv("MINIMUM_STRETCH")
        pack()
    elif name == "smart_mio3_relax":
        bpy.context.tool_settings.use_uv_select_sync = True
        smart_project(66)
        result = bpy.ops.uv.mio3_relax()
        print(f"mio3_relax on {obj.name}: {result}")
        pack()
    elif op:
        mod, opname = op.split(".", 1)
        result = getattr(getattr(bpy.ops, mod), opname)(**kwargs)
        print(f"{op} on {obj.name}: {result}")
    else:
        raise SystemExit(f"unknown method {method!r}")
    seconds = time.perf_counter() - t0
    bpy.ops.object.mode_set(mode="OBJECT")
    return seconds, obj


def boundary_slim(obj, iters):
    mark_sharp_seams(obj, 180)  # clears every seam
    unwrap_uv("MINIMUM_STRETCH", iterations=iters, fill_holes=True, no_flip=True)
    pack()


MIO3_FINISHERS = {
    "gridify": lambda: bpy.ops.uv.mio3_gridify(),
    "rectify": lambda: bpy.ops.uv.mio3_rectify(),
    "orient": lambda: bpy.ops.uv.mio3_orient_world(axis="Z"),
}


def finish(obj, steps):
    """Apply finishing steps in order; returns their total seconds."""
    if not steps:
        return 0.0
    edit_all(obj)
    t0 = time.perf_counter()
    for step in steps:
        name, *args = step.split(":")
        if name in MIO3_FINISHERS:
            select_all_uv(obj)
            run_changing(obj, f"mio3 {name}", MIO3_FINISHERS[name])
            bpy.ops.mesh.select_all(action="SELECT")
            pack(rotate_method="CARDINAL")
        elif name in ("pack", "avgpack"):
            shape, rotate, margin = (args + ["concave", "any", "0.001"])[:3]
            if name == "avgpack":
                bpy.ops.uv.average_islands_scale(scale_uv=False, shear=False)
            pack(
                rotate_method=rotate.upper(),
                margin_method="FRACTION",
                margin=float(margin),
                shape_method=shape.upper(),
            )
        elif name == "split":
            split_largest_island(obj, float(args[0]) if args else 80.0)
        else:
            raise SystemExit(f"unknown finishing step {step!r}")
        bpy.ops.mesh.select_all(action="SELECT")
    seconds = time.perf_counter() - t0
    bpy.ops.object.mode_set(mode="OBJECT")
    return seconds


def smart_seam_edges(obj, angle):
    """Edge indices Smart UV Project would cut at this angle, found on a throwaway copy."""
    bpy.ops.object.mode_set(mode="OBJECT")
    tmp = obj.copy()
    tmp.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(tmp)
    edit_all(tmp)
    smart_project(angle)
    bm = bmesh.from_edit_mesh(tmp.data)
    uv = bm.loops.layers.uv.active
    from uv_metrics import seam_edges

    cut = {e.index for e in seam_edges(bm, uv)}
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = tmp.data
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(mesh)
    edit_all(obj)
    return cut


def split_largest_island(obj, angle):
    """Cut the largest island (by 3D area) along Smart UV Project's seams, re-unwrap it alone."""
    from uv_metrics import face_islands

    cut = smart_seam_edges(obj, angle)
    mark_seams_from_uv_splits(obj)
    bm = bmesh.from_edit_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    uv = bm.loops.layers.uv.active
    island_of = face_islands(bm, uv)
    area = {}
    for f, i in zip(bm.faces, island_of, strict=True):
        area[i] = area.get(i, 0.0) + f.calc_area()
    big = max(area, key=area.get)
    faces = {f for f, i in zip(bm.faces, island_of, strict=True) if i == big}
    for e in bm.edges:
        if e.index in cut and all(f in faces for f in e.link_faces):
            e.seam = True
    for f in bm.faces:
        f.select_set(f in faces)
    bmesh.update_edit_mesh(obj.data)
    unwrap_uv("MINIMUM_STRETCH", iterations=30, no_flip=True)
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale(scale_uv=False, shear=False)
    pack(margin_method="FRACTION", margin=0.001)


def select_all_uv(obj):
    """Flag every UV corner selected (in Edit Mode). Some add-on operators act only on
    UV-selected corners and report FINISHED without changing anything otherwise."""
    bm = bmesh.from_edit_mesh(obj.data)
    for f in bm.faces:
        for lp in f.loops:
            lp.uv_select_vert = True
    bmesh.update_edit_mesh(obj.data)


def uv_digest(obj):
    """Hash of the active UV layer as the edit mesh holds it now, to check that an add-on
    operator really changed the UVs."""
    import hashlib

    bm = bmesh.from_edit_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    flat = [round(c, 6) for f in bm.faces for lp in f.loops for c in lp[uv].uv]
    return hashlib.sha1(repr(flat).encode()).hexdigest()


def run_changing(obj, label, op):
    """Run an add-on operator and fail loudly if the UVs did not change."""
    before = uv_digest(obj)
    result = op()
    print(f"{label} on {obj.name}: {result}", flush=True)
    if uv_digest(obj) == before:
        raise RuntimeError(f"{label} reported {result} but left the UVs unchanged")


def bisect_half(obj):
    """Keep the +X half of obj, cut exactly on the symmetry plane."""
    edit_all(obj)
    bm = bmesh.from_edit_mesh(obj.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(
        bm,
        geom=geom,
        dist=1e-5,
        plane_co=(0, 0, 0),
        plane_no=(-1, 0, 0),
        clear_inner=True,
    )
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.mesh.select_all(action="SELECT")


HALVES = {}  # asset -> copy of the unwrapped half, measured separately


def keep_half(obj, asset):
    bpy.ops.object.mode_set(mode="OBJECT")
    half = obj.copy()
    half.data = obj.data.copy()
    half.modifiers.clear()
    half.name = f"{asset}_half"
    bpy.context.scene.collection.objects.link(half)
    HALVES[asset] = half


def add_mirror(obj):
    mod = obj.modifiers.new("Mirror", "MIRROR")
    mod.use_clip = mod.use_mirror_merge = True
    mod.merge_threshold = 1e-4
    return mod


def mirror_smart(obj, angle):
    """Unwrap one half and mirror it, the way Mio3 UV's Unwrap Virtual Mirror is meant to be used."""
    asset = obj.name
    bisect_half(obj)
    smart_project(angle)
    mark_seams_from_uv_splits(obj)
    bpy.ops.object.mode_set(mode="OBJECT")
    mod = add_mirror(obj)
    edit_all(obj)
    select_all_uv(obj)
    run_changing(obj, "mio3_unwrap_mirrored", bpy.ops.uv.mio3_unwrap_mirrored)
    keep_half(obj, asset)
    select_only(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")


def mirror_uvgami(obj, method):
    """S7: UVgami Less Stretch on the +X half, then mirror it one of two ways."""
    (how,) = fields(method, ["modifier"])
    asset = obj.name
    bisect_half(obj)
    bpy.ops.object.mode_set(mode="OBJECT")
    seconds, half = unwrap_uvgami(obj, "uvgami:optcuts:less_stretch", {})
    half = replace_object(obj, half)
    t0 = time.perf_counter()
    if how == "mio3":
        # Virtual Mirror re-unwraps the half (Angle Based) with UVgami's seams.
        edit_all(half)
        mark_seams_from_uv_splits(half)
        bpy.ops.object.mode_set(mode="OBJECT")
        mod = add_mirror(half)
        edit_all(half)
        # Virtual Mirror copies UVs back only to UV-selected corners; UVgami's output has
        # none selected, so without this the operator reports FINISHED and changes nothing.
        select_all_uv(half)
        run_changing(half, "mio3_unwrap_mirrored", bpy.ops.uv.mio3_unwrap_mirrored)
    else:
        # A plain Mirror modifier copies each face's UVs to its mirror image, so both
        # sides share UVgami's layout untouched.
        mod = add_mirror(half)
    keep_half(half, asset)
    select_only(half)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return seconds + time.perf_counter() - t0, half


PART_METHODS = {
    "organic": {
        "uvgami": "uvgami:optcuts:less_stretch",
        "smartslim": "smart_slim:80:30",
    },
    "hard_surface": "smart_uv",
    "cloth": "boundary_slim:50",
}


def part_name(obj):
    return obj.material_slots[obj.data.polygons[0].material_index].material.name


def split_parts(obj, method):
    """S8: separate a composite by material, unwrap each part its own way, join, pack once."""
    (organic_route,) = fields(method, ["uvgami"])
    name = obj.name
    edit_all(obj)
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = list(bpy.context.selected_objects)
    seconds = 0.0
    done = []
    for part in parts:
        kind = part_name(part)
        recipe = PART_METHODS[kind]
        recipe = recipe[organic_route] if isinstance(recipe, dict) else recipe
        s, result = unwrap(part, recipe, None, {})
        seconds += s
        done.append(result)
        print(f"split_parts: {kind} -> {recipe} in {s:.1f}s", flush=True)
    if bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    for part in done:
        part.select_set(True)
    bpy.context.view_layer.objects.active = done[0]
    t0 = time.perf_counter()
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = name
    edit_all(joined)
    bpy.ops.uv.average_islands_scale(scale_uv=False, shear=False)
    pack()
    bpy.ops.object.mode_set(mode="OBJECT")
    return seconds + time.perf_counter() - t0, joined


LIGHTMAP = "Lightmap"
# Shared re-pack, the same for every method. Fraction 0.002 measured only 3 px gaps at 1024²;
# 0.003 gives at least 4 px (Unreal and Unity ask for 4 px).
REPACK_MARGIN = 0.003
LIGHTMAP_MARGIN = 0.01  # 5 px at 512: above the 4 px gap the bake check asks for


def copy_uvs_by_face(src, dst, layer):
    """Copy src's active UVs into dst's layer, where every dst face lies inside one src face
    and dst has no vertices src lacks (xatlas, through UVgami, only splits faces).

    Each dst vertex is matched to the src vertex at the same position; each dst face is
    matched to the src face that contains all of its vertices (best normal on ties). The UV
    of each corner is then that src face's UV at that vertex, so the copy is exact.
    """
    from mathutils.kdtree import KDTree

    sm, dm = src.data, dst.data
    tree = KDTree(len(sm.vertices))
    for v in sm.vertices:
        tree.insert(v.co, v.index)
    tree.balance()
    vmap, worst = {}, 0.0
    for v in dm.vertices:
        _, idx, dist = tree.find(v.co)
        vmap[v.index] = idx
        worst = max(worst, dist)
    faces_of = {}
    for p in sm.polygons:
        for vi in p.vertices:
            faces_of.setdefault(vi, set()).add(p.index)
    suv = sm.uv_layers.active.data
    duv = dm.uv_layers[layer].data
    unmatched = 0
    for p in dm.polygons:
        verts = [vmap[vi] for vi in p.vertices]
        cands = set.intersection(*(faces_of.get(vi, set()) for vi in verts))
        if not cands:
            unmatched += 1
            continue
        sp = sm.polygons[max(cands, key=lambda c: sm.polygons[c].normal.dot(p.normal))]
        corner = {sm.loops[li].vertex_index: li for li in sp.loop_indices}
        for li, vi in zip(p.loop_indices, verts, strict=True):
            duv[li].uv = suv[corner[vi]].uv
    print(
        f"copy_uvs_by_face: {len(sm.polygons)} -> {len(dm.polygons)} faces,"
        f" worst vertex distance {worst:.2e}, unmatched faces {unmatched}",
        flush=True,
    )
    if worst > 1e-6 or unmatched:
        raise RuntimeError(f"UV copy is not exact ({unmatched} faces unmatched)")


def two_layer(obj, method):
    """S9: UV0 for textures, plus a Lightmap layer with no overlap and wide gaps."""
    uv0, uv1 = fields(method, ["uvgami", "xatlas"])
    recipe = {"uvgami": "uvgami:optcuts:less_stretch", "smartslim": "smart_slim:80:30"}[
        uv0
    ]
    seconds, obj = unwrap(obj, recipe, None, {})
    t0 = time.perf_counter()
    uv0_name = obj.data.uv_layers.active.name
    if uv1 == "xatlas":
        # xatlas (through UVgami) returns a new object whose faces are the original ones,
        # some split along a diagonal, with no new vertices. So the lightmap object is
        # xatlas's mesh, and UV0 is copied onto it from the original (exact: every new face
        # lies inside one original face). The other direction can't represent a chart
        # boundary that runs along a split diagonal.
        tmp = obj.copy()
        tmp.data = obj.data.copy()
        tmp.name = f"{obj.name}_lm"
        bpy.context.scene.collection.objects.link(tmp)
        # The lightmap gets its own cuts. Seams left marked by UV0 (68 islands' worth after
        # Smart UV + Minimum Stretch) made UVgami's xatlas run hang past 600 s, twice.
        for e in tmp.data.edges:
            e.use_seam = False
        s, out = unwrap_uvgami(tmp, "uvgami:xatlas", {})
        seconds += s
        out.data.uv_layers.active.name = LIGHTMAP
        if uv0_name not in out.data.uv_layers:
            out.data.uv_layers.new(name=uv0_name)
        copy_uvs_by_face(obj, out, uv0_name)
        tmp_mesh = tmp.data
        bpy.data.objects.remove(tmp)
        bpy.data.meshes.remove(tmp_mesh)
        obj = replace_object(obj, out)
        obj.data.uv_layers.active = obj.data.uv_layers[LIGHTMAP]
        edit_all(obj)
    elif uv1 == "lightmap":
        obj.data.uv_layers.new(name=LIGHTMAP)
        obj.data.uv_layers.active = obj.data.uv_layers[LIGHTMAP]
        edit_all(obj)
        bpy.ops.uv.lightmap_pack(
            PREF_CONTEXT="ALL_FACES",
            PREF_PACK_IN_ONE=True,
            PREF_NEW_UVLAYER=False,
            PREF_BOX_DIV=12,
            PREF_MARGIN_DIV=0.2,
        )
    elif uv1 == "smart":
        obj.data.uv_layers.new(name=LIGHTMAP)
        obj.data.uv_layers.active = obj.data.uv_layers[LIGHTMAP]
        edit_all(obj)
        smart_project(66)
    else:
        raise SystemExit(f"unknown lightmap source {uv1!r}")
    if uv1 != "lightmap":  # Lightmap Pack packs one island per face with its own margin
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale(scale_uv=False, shear=False)
        pack(margin_method="FRACTION", margin=LIGHTMAP_MARGIN)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.data.uv_layers.active = obj.data.uv_layers[uv0_name]
    obj.data.uv_layers[uv0_name].active_render = True
    return seconds + time.perf_counter() - t0, obj


def bake_lightmap(obj, out_dir, asset, size=512):
    """Bake ambient occlusion into the Lightmap layer; compare texel jumps at its seams with
    jumps across its interior edges, sampled 1.5 px inside each face."""
    import numpy as np
    from uv_metrics import seam_edges

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 128
    scene.render.bake.margin = 4
    img = bpy.data.images.new(f"lm_{asset}", size, size, float_buffer=True)
    mat = bpy.data.materials.new(f"bake_{asset}")
    mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    mat.node_tree.nodes.active = node
    saved = list(obj.data.materials)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    layers = obj.data.uv_layers
    layers.active = layers[LIGHTMAP]
    for o in scene.objects:
        o.hide_render = o is not obj and o.type == "MESH"
    select_only(obj)
    t0 = time.perf_counter()
    bpy.ops.object.bake(type="AO", margin=4, use_clear=True)
    bake_s = time.perf_counter() - t0
    img.filepath_raw = os.path.join(out_dir, f"lightmap_{asset}.png")
    img.file_format = "PNG"
    img.save()
    px = np.array(img.pixels[:]).reshape(size, size, 4)[:, :, 0]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv[LIGHTMAP]
    seams = set(seam_edges(bm, uv))

    def sample(face, edge):
        pts = {lp.vert: lp[uv].uv for lp in face.loops}
        centre = sum((lp[uv].uv for lp in face.loops), Vector((0, 0))) / len(face.loops)
        mid = (pts[edge.verts[0]] + pts[edge.verts[1]]) / 2
        step = centre - mid
        if step.length == 0:
            return None
        p = mid + step.normalized() * min(1.5 / size, step.length * 0.5)
        x, y = int(p.x * size), int(p.y * size)
        if not (0 <= x < size and 0 <= y < size):
            return None
        return px[y, x]

    jumps = {True: [], False: []}
    for e in bm.edges:
        # Only nearly flat edges: across a crease ambient occlusion changes for real.
        if len(e.link_faces) != 2 or e.calc_face_angle(0.0) > math.radians(20):
            continue
        a, b = (sample(f, e) for f in e.link_faces)
        if a is not None and b is not None:
            jumps[e in seams].append(abs(a - b))
    bm.free()
    obj.data.materials.clear()
    for m in saved:
        obj.data.materials.append(m)
    layers.active = next(lay for lay in layers if lay.name != LIGHTMAP)
    seam_j, inner_j = np.array(jumps[True]), np.array(jumps[False])
    return {
        "bake_seconds": round(bake_s, 1),
        "seam_jump_mean": round(float(seam_j.mean()), 4) if len(seam_j) else None,
        "interior_jump_mean": round(float(inner_j.mean()), 4) if len(inner_j) else None,
        "seam_jump_p95": round(float(np.percentile(seam_j, 95)), 4)
        if len(seam_j)
        else None,
        "interior_jump_p95": round(float(np.percentile(inner_j, 95)), 4)
        if len(inner_j)
        else None,
    }


def gltf_layers(obj, out_dir, asset):
    """Export obj alone to glTF and list the texture-coordinate sets it carries."""
    path = os.path.join(out_dir, f"{asset}.gltf")
    select_only(obj)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLTF_SEPARATE", use_selection=True
    )
    with open(path) as fh:
        doc = json.load(fh)
    sets = sorted(
        {
            k
            for mesh in doc.get("meshes", [])
            for prim in mesh["primitives"]
            for k in prim["attributes"]
            if k.startswith("TEXCOORD")
        }
    )
    for f in os.listdir(out_dir):  # keep only the answer, not the exported files
        if f.startswith(f"{asset}.") and f.split(".")[-1] in ("gltf", "bin"):
            os.remove(os.path.join(out_dir, f))
    return sets


def repack(obj, asset, mirrored=False):
    """S1: give every method the same island scaling and packer, then measure again.

    Mirrored results keep their deliberately shared (overlapping) halves together."""
    edit_all(obj)
    bpy.ops.uv.average_islands_scale(scale_uv=False, shear=False)
    pack(
        rotate_method="CARDINAL" if asset == "hard_surface" else "ANY",
        margin_method="FRACTION",
        margin=REPACK_MARGIN,
        merge_overlap=mirrored,
    )
    bpy.ops.object.mode_set(mode="OBJECT")


def measure_repacked(obj, asset):
    """Re-pack a throwaway copy, so the object keeps the UVs as delivered."""
    copy = obj.copy()
    copy.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    repack(copy, asset, mirrored=asset in HALVES)
    m = measure(copy, full=False)
    mesh = copy.data
    bpy.data.objects.remove(copy)
    bpy.data.meshes.remove(mesh)
    return m


def checker_material():
    img = bpy.data.images.new("uv_grid", 1024, 1024)
    img.generated_type = "UV_GRID"
    mat = bpy.data.materials.new("checker")
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def render_checker(obj, path):
    scene = bpy.context.scene
    for o in scene.objects:
        o.hide_render = o is not obj and o.type == "MESH"
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    radius = max((c - centre).length for c in corners)
    cam_data = bpy.data.cameras.get("trial_cam") or bpy.data.cameras.new("trial_cam")
    cam = bpy.data.objects.get("trial_cam") or bpy.data.objects.new(
        "trial_cam", cam_data
    )
    if cam.name not in scene.collection.objects:
        scene.collection.objects.link(cam)
    cam.location = centre + Vector((radius * 1.6, -radius * 2.2, radius * 1.4))
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "TEXTURE"
    scene.display.shading.light = "STUDIO"
    scene.render.resolution_x = scene.render.resolution_y = 720
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def export_layout(obj, path):
    select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    try:
        bpy.ops.uv.export_layout(
            filepath=path, mode="PNG", size=(1024, 1024), opacity=0.4, export_all=True
        )
    except RuntimeError as err:
        print(f"UV layout export skipped for {obj.name}: {err}")
    bpy.ops.object.mode_set(mode="OBJECT")


def render_with_checker(obj, mat, path):
    """Render the checker in every material slot, keeping part labels intact."""
    saved = list(obj.data.materials)
    if saved:
        for i in range(len(saved)):
            obj.data.materials[i] = mat
    else:
        obj.data.materials.append(mat)
    render_checker(obj, path)
    if saved:
        for i, m in enumerate(saved):
            obj.data.materials[i] = m
    else:
        obj.data.materials.clear()


def measure_parts(obj):
    """Per-part measures and texel density spread between parts, for the composite asset."""
    parts, density = {}, {}
    for i, slot in enumerate(obj.material_slots):
        if slot.material is None:
            continue
        m = measure(obj, full=False, material_index=i)
        parts[slot.material.name] = m
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    a3, au = {}, {}
    for f in bm.faces:
        pts = [lp[uv].uv for lp in f.loops]
        area = 0.5 * abs(
            sum(
                pts[j].x * pts[j - 1].y - pts[j - 1].x * pts[j].y
                for j in range(len(pts))
            )
        )
        a3[f.material_index] = a3.get(f.material_index, 0.0) + f.calc_area()
        au[f.material_index] = au.get(f.material_index, 0.0) + area
    bm.free()
    for i, slot in enumerate(obj.material_slots):
        if slot.material is not None and a3.get(i):
            density[slot.material.name] = round(math.sqrt(au[i] / a3[i]), 4)
    vals = list(density.values())
    spread = round(max(vals) / min(vals), 3) if vals and min(vals) > 0 else None
    return {
        "parts": parts,
        "part_density": density,
        "part_density_max_over_min": spread,
    }


def main():
    method, op, kwargs = parse_args()
    if "uvgami" in method:
        import uvgami_driver

        uvgami_driver.install_timer_shim()
        uvgami_driver.disable_drawing()
    label = "_".join([method] + [f"{k}-{v}" for k, v in kwargs.items() if not op])
    tag = os.environ.get("TRIAL_TAG")
    out = os.path.join(
        HERE,
        "out",
        f"b{bpy.app.version[0]}",
        label.replace(":", "_").replace(".", "p").replace("+", "-").lower()
        + (f"__{tag}" if tag else ""),
    )
    out = os.environ.get("TRIAL_OUTDIR") or out  # re-measuring a saved result in place
    os.makedirs(out, exist_ok=True)
    mat = checker_material()
    base, *steps = method.split("+")
    # When re-measuring a saved result in place, keep its method name and unwrap times.
    old_path = os.path.join(out, "metrics.json")
    old = {}
    if os.environ.get("TRIAL_OUTDIR") and os.path.exists(old_path):
        with open(old_path) as fh:
            old = json.load(fh)
    results = {
        "method": old.get("method", method),
        "operator": op,
        "kwargs": kwargs,
        "blender": bpy.app.version_string,
        "load_average": [round(x, 1) for x in os.getloadavg()],
        "tag": old.get("tag", tag),
        "assets": {},
    }
    for name in ASSETS:
        try:
            seconds, obj = unwrap(bpy.data.objects[name], base, op, kwargs)
            seconds += finish(obj, steps)
        except (RuntimeError, TimeoutError, FileNotFoundError) as err:
            # A failed unwrap is a result too (UVgami merge failures, timeouts).
            results["assets"][name] = {"failed": f"{type(err).__name__}: {err}"}
            print(name, results["assets"][name], flush=True)
            if bpy.context.object and bpy.context.object.mode != "OBJECT":
                bpy.ops.object.mode_set(mode="OBJECT")
            continue
        if os.environ.get("TRIAL_TIME_ONLY"):
            # Timing repeats: no measures or renders, so runs stay short.
            results["assets"][name] = {"seconds": round(seconds, 3)}
            print(name, results["assets"][name], flush=True)
            continue
        m = measure(obj)
        m["seconds"] = round(seconds, 3)
        if math.isnan(seconds) and "seconds" in old.get("assets", {}).get(name, {}):
            m["seconds"] = old["assets"][name]["seconds"]
        results["assets"][name] = m
        if name in HALVES:
            m["half"] = measure(HALVES[name])
        if name == "composite":
            m.update(measure_parts(obj))
        if LIGHTMAP in obj.data.uv_layers:
            m["lightmap"] = measure(obj, uv_name=LIGHTMAP)
            m["lightmap"]["bake"] = bake_lightmap(obj, out, name)
            m["lightmap"]["gltf_texcoords"] = gltf_layers(obj, out, name)
        render_with_checker(obj, mat, os.path.join(out, f"checker_{name}.png"))
        export_layout(obj, os.path.join(out, f"uv_{name}.png"))
        m["repacked"] = measure_repacked(obj, name)
        print(name, m, flush=True)
    with open(os.path.join(out, "metrics.json"), "w") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")
    # Keep every result, so measures can be recomputed later without unwrapping again.
    if os.environ.get("TRIAL_TIME_ONLY"):
        return
    keep = set(ASSETS) | {h.name for h in HALVES.values()}
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name not in keep:
            bpy.data.objects.remove(o)
    for path in filter(
        None, (os.environ.get("TRIAL_SAVE"), os.path.join(out, "result.blend"))
    ):
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)


if __name__ == "__main__":
    main()
