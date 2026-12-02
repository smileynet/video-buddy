"""UV quality measures for the unwrap trial (imported by uv_trial.py inside Blender).

measure(obj) reads one UV layer of a mesh object and returns a dict of measures. Areas are
3D surface areas unless stated; UV scale is normalised so total UV area equals total 3D
area before any stretch measure, so packing scale doesn't change distortion numbers.
"""

import math

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import convex_hull_2d

RASTER = 1024  # pixels per side for overlap and gap measures
MAX_GAP = 16  # gaps are searched up to this many pixels at RASTER
CLIP = 10.0  # per-triangle distortion clip, as PartUV does
# 26 directions: the cube's faces, edges and corners, for seam visibility rays.
DIRECTIONS = [
    Vector((x, y, z)).normalized()
    for x in (-1, 0, 1)
    for y in (-1, 0, 1)
    for z in (-1, 0, 1)
    if (x, y, z) != (0, 0, 0)
]


def vertex_importance(normal):
    """The head's front (facing -Y, where a face texture would go) is 1, fading to 0 sideways."""
    return max(0.0, min(1.0, -normal.y * 1.5))


def face_importance(face):
    return sum(vertex_importance(v.normal) for v in face.verts) / len(face.verts)


def _uv_key(uv):
    return lambda lp: (lp.vert.index, round(lp[uv].uv.x, 6), round(lp[uv].uv.y, 6))


def face_islands(bm, uv):
    """Island index per face: faces sharing a UV-connected vertex are in one island."""
    key = _uv_key(uv)
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for f in bm.faces:
        ks = [key(lp) for lp in f.loops]
        for k in ks[1:]:
            parent[find(k)] = find(ks[0])
    roots = {}
    return [roots.setdefault(find(key(f.loops[0])), len(roots)) for f in bm.faces]


def seam_edges(bm, uv):
    """Edges with two faces whose UVs differ across the edge."""
    out = []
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
        if ends[0] != ends[1]:
            out.append(e)
    return out


def _openness(bvh, point, normal, reach, eps):
    """Share of the 26 directions in the normal's hemisphere that escape the mesh."""
    seen = total = 0
    origin = point + normal * eps
    for d in DIRECTIONS:
        if d.dot(normal) <= 0.05:
            continue
        total += 1
        if bvh.ray_cast(origin, d, reach)[0] is None:
            seen += 1
    return seen / total if total else 0.0


def seam_openness(bm, seams):
    """Seam length weighted by openness, as a share of all edge length weighted the same way.

    This is local openness (rays in the normal's hemisphere), not view-dependent visibility.

    A seam in a crease or socket that few directions can see counts for little; one across
    an open, convex area counts fully. Same units as seam_length_pct, so the two compare.
    """
    bvh = BVHTree.FromBMesh(bm)
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    diag = (hi - lo).length
    seam_set = set(seams)
    vis_all = vis_seam = 0.0
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        n = (e.link_faces[0].normal + e.link_faces[1].normal).normalized()
        if n.length == 0:
            continue
        mid = (e.verts[0].co + e.verts[1].co) / 2
        w = e.calc_length() * _openness(bvh, mid, n, diag * 2, diag * 1e-4)
        vis_all += w
        if e in seam_set:
            vis_seam += w
    return round(100 * vis_seam / vis_all, 2) if vis_all else None


def stretch_measures(bm, uv, island_of):
    """Singular-value measures per triangle, area-weighted (Sander et al. 2001 and successors).

    J maps each 3D triangle to UV; s1 >= s2 are its singular values after global scale
    normalisation. Perfect isometry gives 1 for every measure here. The "_island" versions
    normalise each island's scale on its own, separating stretch inside islands from islands
    packed at different sizes. As in PartUV, every per-triangle value is clipped at CLIP, and
    triangles with (near) zero UV area take the clipped value instead of being dropped, so a
    collapsed region counts as badly distorted rather than vanishing from the percentiles.
    """
    tris = bm.calc_loop_triangles()
    P = np.empty((len(tris), 2, 2))
    Q = np.empty((len(tris), 2, 2))
    A3 = np.empty(len(tris))
    isl = np.array([island_of[tri[0].face.index] for tri in tris])
    for i, (l0, l1, l2) in enumerate(tris):
        p0, p1, p2 = l0.vert.co, l1.vert.co, l2.vert.co
        e1, e2 = p1 - p0, p2 - p0
        n = e1.cross(e2)
        A3[i] = n.length / 2
        x = e1.normalized() if e1.length else Vector((1, 0, 0))
        y = n.cross(x).normalized() if n.length else Vector((0, 1, 0))
        P[i] = ((e1.dot(x), e2.dot(x)), (e1.dot(y), e2.dot(y)))
        u0, u1, u2 = l0[uv].uv, l1[uv].uv, l2[uv].uv
        Q[i] = ((u1.x - u0.x, u2.x - u0.x), (u1.y - u0.y, u2.y - u0.y))
    detq = np.linalg.det(Q)
    major = 1 if (detq > 0).sum() >= (detq < 0).sum() else -1
    flipped_tris = int(((detq * major) < 0).sum())
    # Folds: triangles facing against their own island's majority. A whole island mirrored on
    # purpose (Virtual Mirror, a Mirror modifier) is not a fold.
    folded = 0
    folded_area = 0.0
    for i in np.unique(isl):
        sel = isl == i
        d = detq[sel]
        m = 1 if (d > 0).sum() >= (d < 0).sum() else -1
        bad = (d * m) < 0
        folded += int(bad.sum())
        folded_area += float(A3[sel][bad].sum())
    folded_area_pct = round(100 * folded_area / max(float(A3.sum()), 1e-30), 4)
    Auv = np.abs(detq) / 2
    # Degenerate: UV area under a millionth of what the triangle's 3D share would give it.
    expected = A3 / max(A3.sum(), 1e-30) * Auv.sum()
    ok = (A3 > 1e-12) & (Auv > 1e-6 * expected)
    degenerate = int(((A3 > 1e-12) & ~ok).sum())
    degenerate_area = float(A3[(A3 > 1e-12) & ~ok].sum() / max(A3.sum(), 1e-30))
    if not ok.any():
        return {
            "flipped_triangles": flipped_tris,
            "folded_triangles": folded,
            "folded_area_pct": folded_area_pct,
            "degenerate_uv_triangles": degenerate,
            "degenerate_area_pct": round(100 * degenerate_area, 3),
        }
    A3_degenerate = A3[(A3 > 1e-12) & ~ok]
    P, Q, A3, Auv, isl = P[ok], Q[ok], A3[ok], Auv[ok], isl[ok]
    Jraw = Q @ np.linalg.inv(P)
    J = Jraw * math.sqrt(A3.sum() / Auv.sum())
    s = np.linalg.svd(J, compute_uv=False)
    s1, s2 = s[:, 0], np.maximum(s[:, 1], 1e-9)
    a3_isl = np.bincount(isl, weights=A3)
    auv_isl = np.bincount(isl, weights=Auv)
    scale_isl = np.sqrt(a3_isl / np.maximum(auv_isl, 1e-30))
    si = np.linalg.svd(Jraw * scale_isl[isl][:, None, None], compute_uv=False)
    i1, i2 = si[:, 0], np.maximum(si[:, 1], 1e-9)
    area_ratio_isl = i1 * i2  # local UV/3D area ratio, island-normalised
    l2_isl = np.sqrt((1 / i1**2 + 1 / i2**2) / 2)
    # Sander's stretch measures the texture-to-surface map, whose singular values are 1/s.
    l2_tri = np.sqrt((1 / s1**2 + 1 / s2**2) / 2)
    linf_tri = 1 / s2
    conformal = s1 / s2
    dirichlet = (s1**2 + s1**-2 + s2**2 + s2**-2) / 4
    bad_isl = np.abs(np.log2(area_ratio_isl)) > 0.5
    # Degenerate triangles join every distribution at the clip value.
    w = np.concatenate([A3, A3_degenerate])
    w = w / w.sum()
    pad = np.full(len(A3_degenerate), CLIP)

    def full(v):
        return np.concatenate([np.minimum(v, CLIP), pad])

    l2_tri, linf_tri, conformal, dirichlet, l2_isl = (
        full(v) for v in (l2_tri, linf_tri, conformal, dirichlet, l2_isl)
    )
    bad_isl = np.concatenate([bad_isl, np.ones(len(A3_degenerate), bool)])

    def wpct(v, q):
        order = np.argsort(v)
        cum = np.cumsum(w[order])
        return float(v[order][np.searchsorted(cum, q)])

    return {
        "flipped_triangles": flipped_tris,
        "folded_triangles": folded,
        "folded_area_pct": folded_area_pct,
        "stretch_l2": round(float(np.sqrt((w * l2_tri**2).sum())), 3),
        "stretch_linf_p95": round(wpct(linf_tri, 0.95), 3),
        "conformal_mean": round(float((w * conformal).sum()), 3),
        "conformal_p95": round(wpct(conformal, 0.95), 3),
        "sym_dirichlet_mean": round(float((w * dirichlet).sum()), 3),
        "sym_dirichlet_p95": round(wpct(dirichlet, 0.95), 3),
        "stretch_l2_island": round(float(np.sqrt((w * l2_isl**2).sum())), 3),
        "within_island_badly_scaled_pct": round(float(100 * w[bad_isl].sum()), 2),
        "degenerate_uv_triangles": degenerate,
        "degenerate_area_pct": round(100 * degenerate_area, 3),
    }


def raster_measures(bm, uv, island_of):
    """Rasterise UV triangles at RASTER² to find overlap, true coverage and island gaps."""
    n = RASTER
    count = np.zeros((n, n), np.uint16)
    label = np.full((n, n), -1, np.int32)
    outside = 0
    for tri in bm.calc_loop_triangles():
        pts = np.array([(lp[uv].uv.x * n, lp[uv].uv.y * n) for lp in tri])
        if (pts < 0).any() or (pts > n).any():
            outside += 1
        x0, y0 = np.clip(np.floor(pts.min(0)).astype(int), 0, n - 1)
        x1, y1 = np.clip(np.ceil(pts.max(0)).astype(int), 0, n - 1)
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        a, b, c = pts
        area2 = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area2) < 1e-12:
            continue
        if area2 < 0:  # make counter-clockwise, so "inside" is the left of every edge
            b, c = c, b
        inside = np.ones(xs.shape, bool)
        for p0, p1 in ((a, b), (b, c), (c, a)):
            e = (p1[0] - p0[0]) * (ys - p0[1]) - (p1[1] - p0[1]) * (xs - p0[0])
            # Top-left fill rule: a pixel centre exactly on a shared edge belongs to one
            # triangle only, so abutting triangles never count as overlap.
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            top_left = dy < 0 or (dy == 0 and dx < 0)
            inside &= (e > 0) | ((e == 0) & top_left)
        if not inside.any():
            continue
        isl = island_of[tri[0].face.index]
        sub_c = count[y0 : y1 + 1, x0 : x1 + 1]
        sub_l = label[y0 : y1 + 1, x0 : x1 + 1]
        sub_c[inside] += 1
        clash = inside & (sub_l >= 0) & (sub_l != isl)
        sub_l[inside & (sub_l == -1)] = isl
        sub_l[clash] = -2
    covered = count > 0
    overlap = count > 1
    # Smallest gap between two different islands: the first Chebyshev ring distance at which
    # a pixel of one island sees a pixel of another. Touching or overlapping islands give 0.
    gap = None
    if (label == -2).any():
        gap = 0
    else:
        for r in range(1, MAX_GAP + 1):
            hit = False
            for dx in range(-r, r + 1):
                for dy in (-r, r) if abs(dx) != r else range(-r, r + 1):
                    a = label[max(0, dy) : n + min(0, dy), max(0, dx) : n + min(0, dx)]
                    b = label[
                        max(0, -dy) : n + min(0, -dy), max(0, -dx) : n + min(0, -dx)
                    ]
                    if ((a >= 0) & (b >= 0) & (a != b)).any():
                        hit = True
                        break
                if hit:
                    break
            if hit:
                gap = r - 1
                break
    return {
        "raster_coverage_pct": round(float(100 * covered.mean()), 2),
        "overlap_pct_of_covered": round(
            float(100 * overlap.sum() / max(1, covered.sum())), 3
        ),
        "triangles_outside_0_1": outside,
        "min_island_gap_px_1024": gap if gap is not None else f">{MAX_GAP - 1}",
    }


def density_and_hull(bm, uv, island_of, areas3, areasuv):
    """Texel density spread across islands, and how well islands fill their convex hulls."""
    k = max(island_of) + 1
    a3 = np.zeros(k)
    au = np.zeros(k)
    pts = [[] for _ in range(k)]
    for f, i, x3, xu in zip(bm.faces, island_of, areas3, areasuv, strict=True):
        a3[i] += x3
        au[i] += xu
        pts[i].extend(lp[uv].uv.to_tuple() for lp in f.loops)
    keep = a3 > 0
    rho = np.sqrt(au[keep] / a3[keep])
    w = a3[keep] / a3[keep].sum()
    mean = (w * rho).sum()
    cv = math.sqrt((w * (rho - mean) ** 2).sum()) / mean if mean > 0 else None
    hull_area = 0.0
    for p in pts:
        if len(p) < 3:
            continue
        vs = [Vector(q) for q in p]
        h = [vs[j] for j in convex_hull_2d(vs)]
        hull_area += 0.5 * abs(
            sum(h[j].x * h[j - 1].y - h[j - 1].x * h[j].y for j in range(len(h)))
        )
    return {
        "texel_density_cv": round(cv, 3) if cv is not None else None,
        "island_hull_fill_pct": round(100 * au.sum() / hull_area, 1)
        if hull_area
        else None,
    }


def measure(obj, uv_name=None, full=True, material_index=None):
    """Measure one UV layer of obj (the active one by default).

    full=False skips the slower raster and visibility measures (used for re-packed copies,
    which only need packing numbers). material_index limits the measure to one part.
    """
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if material_index is not None:
        bmesh.ops.delete(
            bm,
            geom=[f for f in bm.faces if f.material_index != material_index],
            context="FACES",
        )
        bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.faces.index_update()
    bm.normal_update()
    uv = bm.loops.layers.uv[uv_name] if uv_name else bm.loops.layers.uv.active
    island_of = face_islands(bm, uv)
    seams = seam_edges(bm, uv)
    total_len = sum(e.calc_length() for e in bm.edges)
    seam_len = sum(e.calc_length() for e in seams)

    areas3, areasuv, signs = [], [], []
    ang_err = 0.0
    for f in bm.faces:
        a3 = f.calc_area()
        pts = [lp[uv].uv.copy() for lp in f.loops]
        signed = 0.5 * sum(
            pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y
            for i in range(len(pts))
        )
        areas3.append(a3)
        areasuv.append(abs(signed))
        signs.append(signed)
        for i, lp in enumerate(f.loops):
            p0, p1, p2 = (
                lp.link_loop_prev.vert.co,
                lp.vert.co,
                lp.link_loop_next.vert.co,
            )
            q0, q1, q2 = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
            try:
                a = (p0 - p1).angle(p2 - p1)
                b = (Vector((q0.x - q1.x, q0.y - q1.y, 0))).angle(
                    Vector((q2.x - q1.x, q2.y - q1.y, 0))
                )
            except ValueError:
                continue
            ang_err += abs(a - b) * a3 / len(f.loops)
    # Grid regularity, for rectify/gridify-style tools: how far UV quad corners are from 90°
    # (weighted by 3D size) and how far UV edges are from the U/V axes (weighted by length).
    corner_dev = corner_w = axis_dev = axis_w = 0.0
    for f in bm.faces:
        if len(f.loops) != 4:
            continue
        pts = [lp[uv].uv for lp in f.loops]
        w = f.calc_area()
        for i in range(4):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % 4]
            u, v = (a - b), (c - b)
            if u.length == 0 or v.length == 0:
                continue
            corner_dev += abs(math.degrees(u.angle(v)) - 90) * w
            corner_w += w
            ang = math.degrees(math.atan2(v.y, v.x)) % 90
            axis_dev += min(ang, 90 - ang) * v.length
            axis_w += v.length
    importance = front_density = None
    tot3, totuv = sum(areas3), sum(areasuv)
    if obj.name.startswith("organic"):
        # Badly scaled share of the head's front (the faces slim_weighted protects).
        imp_area = imp_bad = 0.0
        for f, a3, au in zip(bm.faces, areas3, areasuv, strict=True):
            if face_importance(f) < 0.5 or a3 <= 0:
                continue
            imp_area += a3
            r = (au / totuv) / (a3 / tot3) if au > 0 else 1e-6
            if abs(math.log2(r)) > 0.5:
                imp_bad += a3
        importance = round(100 * imp_bad / imp_area, 2) if imp_area else None
        # What importance weights are for: more texels on the face. Linear texel density on
        # the face front relative to the rest of the head (1 = same, 2 = twice as sharp).
        front3 = front_uv = rest3 = rest_uv = 0.0
        for f, a3, au in zip(bm.faces, areas3, areasuv, strict=True):
            if face_importance(f) >= 0.5:
                front3, front_uv = front3 + a3, front_uv + au
            else:
                rest3, rest_uv = rest3 + a3, rest_uv + au
        if front3 and rest3 and rest_uv:
            front_density = round(math.sqrt((front_uv / front3) / (rest_uv / rest3)), 3)
    major = 1 if sum(1 for s in signs if s > 0) >= len(signs) / 2 else -1
    flipped = sum(1 for s in signs if s * major < 0)
    log_err = bad_area = 0.0
    for a3, au in zip(areas3, areasuv, strict=True):
        if a3 <= 0:
            continue
        r = (au / totuv) / (a3 / tot3) if au > 0 else 1e-6
        e = abs(math.log2(r))
        log_err += e * a3
        if e > 0.5:
            bad_area += a3
    out = {
        "faces": len(areas3),
        "islands": max(island_of) + 1 if island_of else 0,
        "seam_length_pct": round(100 * seam_len / total_len, 2),
        "seam_length_per_sqrt_area": round(seam_len / math.sqrt(tot3), 3)
        if tot3
        else None,
        "area_distortion_log2": round(log_err / tot3, 3),
        "pct_area_over_41pct_scaled": round(100 * bad_area / tot3, 2),
        "angle_distortion_deg": round(math.degrees(ang_err / tot3), 2),
        "flipped_faces": flipped,
        "uv_coverage_pct": round(100 * totuv, 2),
        "quad_corner_dev_deg": round(corner_dev / corner_w, 2) if corner_w else None,
        "edge_axis_dev_deg": round(axis_dev / axis_w, 2) if axis_w else None,
        "importance_badly_scaled_pct": importance,
        "face_front_density_ratio": front_density,
    }
    out.update(stretch_measures(bm, uv, island_of))
    out.update(density_and_hull(bm, uv, island_of, areas3, areasuv))
    out.update(raster_measures(bm, uv, island_of))
    if full:
        out["seam_openness_pct"] = seam_openness(bm, seams)
    bm.free()
    return out
