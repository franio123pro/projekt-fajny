"""
Faza 4A (v2 High-Craft): Modelowanie 1:1 głównego Pałacu PZS Nr 1 w Krzyżowicach w Blenderze 5.3!
Tworzy:
  - blender/02_palace_exterior.blend
  - blender/03_palace_interiors.blend
  - app/public/models/palace_exterior.glb
  - app/public/models/palace_interiors.glb
  - app/public/models/palace_doors.json

Nowości w v2:
  - Pełna zgodność ŚCIANA-W-ŚCIANĘ z rzutami 1:200 Białej Karty (str. 23 parter + str. 25 I piętro!)
  - Autentyczne fototekstury obiektu (tynk, łupek rybi, kostka, cegła + kamień wieży, herb 122254,
    boazerie dębowe/miodowe, sztukaterie rokokowe, turkusowo-złota kopuła klatki schodowej,
    kominki Sali Kominkowej i Historycznej, 15 portretów królów Polski, kafle z Delft, drzwi barokowe)
  - Znacznie wyższy detal 3D: boniowania narożne, głębokie ościeża z ciemnymi drewnianymi oknami,
    gzyms ząbkowy, mur pruski wykusza, dwukolorowa wieża 29.86m z zegarem i balkonem, kominy z blankami,
    prawdziwe 3D sklepienia krzyżowe (add_cross_vault), wieloramienne żyrandole, piece kaflowe, grzejniki, listwy!
"""
import json
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from blender_materials import create_material_palette

GRAPH_PATH = ROOT / "docs" / "rooms_graph.json"
MODELS_OUT = ROOT / "app" / "public" / "models"
MODELS_OUT.mkdir(parents=True, exist_ok=True)


class PalaceFrame:
    def __init__(self, tr: dict):
        self.ox, self.oy, self.oz = tr["origin_world"]
        self.vx_x, self.vx_y = tr["vx"]
        self.vy_x, self.vy_y = tr["vy"]
        self.theta = tr["theta_rad"]

    def pt(self, u: float, v: float, z: float) -> Vector:
        return Vector((
            self.ox + u * self.vx_x + v * self.vy_x,
            self.oy + u * self.vx_y + v * self.vy_y,
            self.oz + z,
        ))


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def new_collection(name: str):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def add_box_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, u0, v0, z0, u1, v1, z1, mat_idx=0, uv_tile=2.0, fit_uv=False):
    """Axis-aligned box in Palace local (u, v, z) with metric or 0..1 fitted UVs."""
    if abs(u1 - u0) < 1e-4 or abs(v1 - v0) < 1e-4 or abs(z1 - z0) < 1e-4:
        return
    ua, ub = min(u0, u1), max(u0, u1)
    va, vb = min(v0, v1), max(v0, v1)
    za, zb = min(z0, z1), max(z0, z1)
    corners = [
        pf.pt(ua, va, za), pf.pt(ub, va, za), pf.pt(ub, vb, za), pf.pt(ua, vb, za),
        pf.pt(ua, va, zb), pf.pt(ub, va, zb), pf.pt(ub, vb, zb), pf.pt(ua, vb, zb),
    ]
    vs = [bm.verts.new(c) for c in corners]
    faces_spec = [
        ((0, 3, 2, 1), (ub - ua, vb - va)),  # bottom
        ((4, 5, 6, 7), (ub - ua, vb - va)),  # top
        ((0, 1, 5, 4), (ub - ua, zb - za)),  # south (-v)
        ((2, 3, 7, 6), (ub - ua, zb - za)),  # north (+v)
        ((1, 2, 6, 5), (vb - va, zb - za)),  # east (+u)
        ((3, 0, 4, 7), (vb - va, zb - za)),  # west (-u)
    ]
    uv_layer = bm.loops.layers.uv.verify()
    for idxs, (w, h) in faces_spec:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        su, sv = (1.0, 1.0) if fit_uv else (w / uv_tile, h / uv_tile)
        for loop, uv in zip(f.loops, [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]):
            loop[uv_layer].uv = uv


def add_quad_fit(bm: bmesh.types.BMesh, pf: PalaceFrame, p00, p10, p11, p01, mat_idx=0):
    """Single textured quad fitted 0..1 cleanly (for real photos: portraits, fireplaces, stucco ceilings, crests!)."""
    vs = [bm.verts.new(pf.pt(*p)) for p in (p00, p10, p11, p01)]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    uv_layer = bm.loops.layers.uv.verify()
    for loop, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        loop[uv_layer].uv = uv


def add_cylinder_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, uc, vc, r_bot, r_top, z0, z1, mat_idx=0, segs=12, cap=True):
    uv_l = bm.loops.layers.uv.verify()
    bot, top = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        bot.append(bm.verts.new(pf.pt(uc + r_bot * math.cos(a), vc + r_bot * math.sin(a), z0)))
        top.append(bm.verts.new(pf.pt(uc + r_top * math.cos(a), vc + r_top * math.sin(a), z1)))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mat_idx
        f.smooth = True
        for loop, uv in zip(f.loops, [(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, 1.0), (i / segs, 1.0)]):
            loop[uv_l].uv = uv
    if cap:
        ft = bm.faces.new(top)
        ft.material_index = mat_idx
        fb = bm.faces.new(list(reversed(bot)))
        fb.material_index = mat_idx


def add_prism_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat_idx=0, uv_tile=2.0):
    n = len(poly_uv)
    if n < 3:
        return
    uv_layer = bm.loops.layers.uv.verify()
    bot = [bm.verts.new(pf.pt(u, v, z0)) for u, v in poly_uv]
    top = [bm.verts.new(pf.pt(u, v, z1)) for u, v in poly_uv]
    f_bot = bm.faces.new(list(reversed(bot)))
    f_bot.material_index = mat_idx
    for loop, (u, v) in zip(f_bot.loops, reversed(poly_uv)):
        loop[uv_layer].uv = (u / uv_tile, v / uv_tile)
    f_top = bm.faces.new(top)
    f_top.material_index = mat_idx
    for loop, (u, v) in zip(f_top.loops, poly_uv):
        loop[uv_layer].uv = (u / uv_tile, v / uv_tile)
    dz = (z1 - z0) / uv_tile
    for i in range(n):
        j = (i + 1) % n
        seg_l = math.hypot(poly_uv[j][0] - poly_uv[i][0], poly_uv[j][1] - poly_uv[i][1]) / uv_tile
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, [(0, 0), (seg_l, 0), (seg_l, dz), (0, dz)]):
            loop[uv_layer].uv = uv


def add_wall_with_openings(
    bm, pf: PalaceFrame,
    axis: str, fixed_coord: float, t: float,
    span_a: float, span_b: float, z0: float, z1: float,
    openings: list[tuple[float, float, float, float]],
    mat_idx: int, uv_tile: float = 2.5
):
    """Exact 2D wall cutout engine: supports vertically stacked Ground & First Floor windows cleanly!"""
    def box(s0, s1, za, zb):
        if s1 - s0 < 0.02 or zb - za < 0.02:
            return
        if axis == "u":
            add_box_uv(bm, pf, s0, fixed_coord - t * 0.5, za, s1, fixed_coord + t * 0.5, zb, mat_idx, uv_tile)
        else:
            add_box_uv(bm, pf, fixed_coord - t * 0.5, s0, za, fixed_coord + t * 0.5, s1, zb, mat_idx, uv_tile)

    # Clip all openings to wall domain
    clipped = []
    xs = {span_a, span_b}
    for s0, s1, oz0, oz1 in openings:
        a, b = max(span_a, s0), min(span_b, s1)
        za, zb = max(z0, oz0), min(z1, oz1)
        if b - a > 0.03 and zb - za > 0.03:
            clipped.append((a, b, za, zb))
            xs.add(a)
            xs.add(b)

    sorted_x = sorted(xs)
    for i in range(len(sorted_x) - 1):
        xa, xb = sorted_x[i], sorted_x[i + 1]
        if xb - xa < 0.02:
            continue
        xm = 0.5 * (xa + xb)
        # Collect all vertical opening bands spanning this horizontal strip
        z_holes = sorted([(za, zb) for (a, b, za, zb) in clipped if a <= xm <= b], key=lambda p: p[0])
        # Merge overlapping z holes
        merged = []
        for za, zb in z_holes:
            if merged and za <= merged[-1][1] + 0.01:
                merged[-1] = (merged[-1][0], max(merged[-1][1], zb))
            else:
                merged.append((za, zb))
        z_cur = z0
        for za, zb in merged:
            if za > z_cur + 0.02:
                box(xa, xb, z_cur, za)
            z_cur = max(z_cur, zb)
        if z1 > z_cur + 0.02:
            box(xa, xb, z_cur, z1)


def add_corner_quoins(bm, pf, u_c, v_c, z_bot, z_top, mat_sand, du=0.42, dv=0.42):
    """Authentic 3D alternating sandstone corner rustication blocks (boniowanie narożne)."""
    step = 0.42
    z = z_bot
    idx = 0
    while z < z_top - 0.12:
        zh = min(step - 0.04, z_top - z)
        # Alternate longer/shorter stone blocks for authentic Baroque rhythm
        su = du * (1.28 if idx % 2 == 0 else 0.78)
        sv = dv * (0.78 if idx % 2 == 0 else 1.28)
        add_box_uv(bm, pf, u_c - su * 0.5, v_c - sv * 0.5, z, u_c + su * 0.5, v_c + sv * 0.5, z + zh, mat_sand, 1.0)
        z += step
        idx += 1


def add_urn_finial(bm, pf, uc, vc, z_base, mat_sand, scale=1.0):
    """Sculpted Baroque sandstone urn/obelisk finial on gables & balustrades."""
    add_box_uv(bm, pf, uc - 0.16 * scale, vc - 0.16 * scale, z_base, uc + 0.16 * scale, vc + 0.16 * scale, z_base + 0.14 * scale, mat_sand, 0.8)
    add_cylinder_uv(bm, pf, uc, vc, 0.08 * scale, 0.15 * scale, z_base + 0.14 * scale, z_base + 0.40 * scale, mat_sand, 10)
    add_cylinder_uv(bm, pf, uc, vc, 0.15 * scale, 0.06 * scale, z_base + 0.40 * scale, z_base + 0.62 * scale, mat_sand, 10)
    add_cylinder_uv(bm, pf, uc, vc, 0.06 * scale, 0.01 * scale, z_base + 0.62 * scale, z_base + 0.86 * scale, mat_sand, 8)


def add_baroque_window(bm, pf, axis, coord, s_center, w, z_bot, z_top, mat_frame, mat_glass, mat_sand, outward_sign=1.0):
    """High-detail Baroque 6-pane window: deep reveal, dark brown wood mullions, sandstone ears & sculpted keystone!"""
    s0, s1 = s_center - w * 0.5, s_center + w * 0.5
    ft = 0.075
    rec = coord - outward_sign * 0.06  # recessed glass & wood frame inside deep masonry wall!
    if axis == "u":
        y_out = coord + outward_sign * 0.30
        y_in = coord + outward_sign * 0.16
        # Molded projecting sandstone sill + corbel brackets under sill
        add_box_uv(bm, pf, s0 - 0.22, min(y_in, y_out) - 0.06, z_bot - 0.15, s1 + 0.22, max(y_in, y_out) + 0.10, z_bot + 0.03, mat_sand, 1.0)
        for cs in (s0 + 0.08, s1 - 0.08):
            add_box_uv(bm, pf, cs - 0.08, min(y_in, y_out), z_bot - 0.30, cs + 0.08, max(y_in, y_out) + 0.06, z_bot - 0.14, mat_sand, 0.8)
        # Side surrounds + Baroque top/bottom "ears" (uszka)
        add_box_uv(bm, pf, s0 - 0.14, min(y_in, y_out), z_bot, s0 + 0.02, max(y_in, y_out), z_top + 0.12, mat_sand, 1.0)
        add_box_uv(bm, pf, s1 - 0.02, min(y_in, y_out), z_bot, s1 + 0.14, max(y_in, y_out), z_top + 0.12, mat_sand, 1.0)
        add_box_uv(bm, pf, s0 - 0.22, min(y_in, y_out), z_top - 0.18, s1 + 0.22, max(y_in, y_out) + 0.03, z_top + 0.14, mat_sand, 1.0)
        # Crown cornice & center keystone (zwornik)
        add_box_uv(bm, pf, s0 - 0.24, min(y_in, y_out) - 0.04, z_top + 0.08, s1 + 0.24, max(y_in, y_out) + 0.11, z_top + 0.22, mat_sand, 1.0)
        add_box_uv(bm, pf, s_center - 0.12, min(y_in, y_out), z_top - 0.04, s_center + 0.12, max(y_in, y_out) + 0.13, z_top + 0.28, mat_sand, 0.8)
        # Recessed dark brown wood casement + 6-pane mullions
        add_box_uv(bm, pf, s0, rec - 0.045, z_bot, s1, rec + 0.045, z_bot + ft, mat_frame, 1.0)
        add_box_uv(bm, pf, s0, rec - 0.045, z_top - ft, s1, rec + 0.045, z_top, mat_frame, 1.0)
        add_box_uv(bm, pf, s0, rec - 0.045, z_bot, s0 + ft, rec + 0.045, z_top, mat_frame, 1.0)
        add_box_uv(bm, pf, s1 - ft, rec - 0.045, z_bot, s1, rec + 0.045, z_top, mat_frame, 1.0)
        add_box_uv(bm, pf, s_center - 0.035, rec - 0.04, z_bot, s_center + 0.035, rec + 0.04, z_top, mat_frame, 1.0)
        for frac in (0.34, 0.68):
            zt = z_bot + (z_top - z_bot) * frac
            add_box_uv(bm, pf, s0, rec - 0.03, zt - 0.025, s1, rec + 0.03, zt + 0.025, mat_frame, 1.0)
        add_box_uv(bm, pf, s0 + ft, rec - 0.01, z_bot + ft, s1 - ft, rec + 0.01, z_top - ft, mat_glass, 2.0)
    else:
        x_out = coord + outward_sign * 0.30
        x_in = coord + outward_sign * 0.16
        add_box_uv(bm, pf, min(x_in, x_out) - 0.06, s0 - 0.22, z_bot - 0.15, max(x_in, x_out) + 0.10, s1 + 0.22, z_bot + 0.03, mat_sand, 1.0)
        for cs in (s0 + 0.08, s1 - 0.08):
            add_box_uv(bm, pf, min(x_in, x_out), cs - 0.08, z_bot - 0.30, max(x_in, x_out) + 0.06, cs + 0.08, z_bot - 0.14, mat_sand, 0.8)
        add_box_uv(bm, pf, min(x_in, x_out), s0 - 0.14, z_bot, max(x_in, x_out), s0 + 0.02, z_top + 0.12, mat_sand, 1.0)
        add_box_uv(bm, pf, min(x_in, x_out), s1 - 0.02, z_bot, max(x_in, x_out), s1 + 0.14, z_top + 0.12, mat_sand, 1.0)
        add_box_uv(bm, pf, min(x_in, x_out), s0 - 0.22, z_top - 0.18, max(x_in, x_out) + 0.03, s1 + 0.22, z_top + 0.14, mat_sand, 1.0)
        add_box_uv(bm, pf, min(x_in, x_out) - 0.04, s0 - 0.24, z_top + 0.08, max(x_in, x_out) + 0.11, s1 + 0.24, z_top + 0.22, mat_sand, 1.0)
        add_box_uv(bm, pf, min(x_in, x_out), s_center - 0.12, z_top - 0.04, max(x_in, x_out) + 0.13, s_center + 0.12, z_top + 0.28, mat_sand, 0.8)
        add_box_uv(bm, pf, rec - 0.045, s0, z_bot, rec + 0.045, s1, z_bot + ft, mat_frame, 1.0)
        add_box_uv(bm, pf, rec - 0.045, s0, z_top - ft, rec + 0.045, s1, z_top, mat_frame, 1.0)
        add_box_uv(bm, pf, rec - 0.045, s0, z_bot, rec + 0.045, s0 + ft, z_top, mat_frame, 1.0)
        add_box_uv(bm, pf, rec - 0.045, s1 - ft, z_bot, rec + 0.045, s1, z_top, mat_frame, 1.0)
        add_box_uv(bm, pf, rec - 0.04, s_center - 0.035, z_bot, rec + 0.04, s_center + 0.035, z_top, mat_frame, 1.0)
        for frac in (0.34, 0.68):
            zt = z_bot + (z_top - z_bot) * frac
            add_box_uv(bm, pf, rec - 0.03, s0, zt - 0.025, rec + 0.03, s1, zt + 0.025, mat_frame, 1.0)
        add_box_uv(bm, pf, rec - 0.01, s0 + ft, z_bot + ft, rec + 0.01, s1 - ft, z_top - ft, mat_glass, 2.0)


def add_gable_roof(bm, pf, u0, v0, u1, v1, z_eave, z_ridge, ridge_axis, mat_roof, mat_gable, mat_copper, overhang=0.45):
    uv_layer = bm.loops.layers.uv.verify()
    ua, ub = u0 - overhang, u1 + overhang
    va, vb = v0 - overhang, v1 + overhang
    if ridge_axis == "u":
        vm = 0.5 * (v0 + v1)
        p_sw, p_se = bm.verts.new(pf.pt(ua, va, z_eave)), bm.verts.new(pf.pt(ub, va, z_eave))
        p_nw, p_ne = bm.verts.new(pf.pt(ua, vb, z_eave)), bm.verts.new(pf.pt(ub, vb, z_eave))
        p_rw, p_re = bm.verts.new(pf.pt(ua, vm, z_ridge)), bm.verts.new(pf.pt(ub, vm, z_ridge))
        slope_l = math.hypot(vm - va, z_ridge - z_eave) / 2.2
        span_l = (ub - ua) / 2.2
        for verts in [(p_sw, p_se, p_re, p_rw), (p_ne, p_nw, p_rw, p_re)]:
            f = bm.faces.new(verts)
            f.material_index = mat_roof
            for loop, uv in zip(f.loops, [(0, 0), (span_l, 0), (span_l, slope_l), (0, slope_l)]):
                loop[uv_layer].uv = uv
        for verts in [(p_nw, p_sw, p_rw), (p_se, p_ne, p_re)]:
            f = bm.faces.new(verts)
            f.material_index = mat_gable
        # Copper ridge cap & eave gutters!
        add_box_uv(bm, pf, ua, vm - 0.14, z_ridge - 0.08, ub, vm + 0.14, z_ridge + 0.12, mat_copper, 1.0)
        add_box_uv(bm, pf, ua, va - 0.10, z_eave - 0.12, ub, va + 0.04, z_eave + 0.04, mat_copper, 1.0)
        add_box_uv(bm, pf, ua, vb - 0.04, z_eave - 0.12, ub, vb + 0.10, z_eave + 0.04, mat_copper, 1.0)
    else:
        um = 0.5 * (u0 + u1)
        p_sw, p_se = bm.verts.new(pf.pt(ua, va, z_eave)), bm.verts.new(pf.pt(ub, va, z_eave))
        p_nw, p_ne = bm.verts.new(pf.pt(ua, vb, z_eave)), bm.verts.new(pf.pt(ub, vb, z_eave))
        p_rs, p_rn = bm.verts.new(pf.pt(um, va, z_ridge)), bm.verts.new(pf.pt(um, vb, z_ridge))
        slope_l = math.hypot(um - ua, z_ridge - z_eave) / 2.2
        span_l = (vb - va) / 2.2
        for verts in [(p_nw, p_sw, p_rs, p_rn), (p_se, p_ne, p_rn, p_rs)]:
            f = bm.faces.new(verts)
            f.material_index = mat_roof
            for loop, uv in zip(f.loops, [(0, 0), (span_l, 0), (span_l, slope_l), (0, slope_l)]):
                loop[uv_layer].uv = uv
        for verts in [(p_sw, p_se, p_rs), (p_ne, p_nw, p_rn)]:
            f = bm.faces.new(verts)
            f.material_index = mat_gable
        add_box_uv(bm, pf, um - 0.14, va, z_ridge - 0.08, um + 0.14, vb, z_ridge + 0.12, mat_copper, 1.0)
        add_box_uv(bm, pf, ua - 0.10, va, z_eave - 0.12, ua + 0.04, vb, z_eave + 0.04, mat_copper, 1.0)
        add_box_uv(bm, pf, ub - 0.04, va, z_eave - 0.12, ub + 0.10, vb, z_eave + 0.04, mat_copper, 1.0)


def add_ogee_dome(bm, pf, u_c, v_c, rx, ry, z_base, height, mat_dome, mat_finial, segs=20):
    """Smooth Baroque bell cupola (hełm dzwonowy) with copper ribs & finial spire!"""
    profile = [
        (0.00, 1.04), (0.08, 1.07), (0.20, 0.99), (0.34, 0.84), (0.48, 0.64),
        (0.62, 0.44), (0.76, 0.28), (0.88, 0.16), (0.96, 0.08), (1.00, 0.025),
    ]
    uv_l = bm.loops.layers.uv.verify()
    rings = []
    for fz, sc in profile:
        z = z_base + height * fz
        rings.append([
            bm.verts.new(pf.pt(u_c + rx * sc * math.cos(2.0 * math.pi * i / segs),
                               v_c + ry * sc * math.sin(2.0 * math.pi * i / segs), z))
            for i in range(segs)
        ])
    for r in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]])
            f.material_index = mat_dome
            f.smooth = True
            for loop, uv in zip(f.loops, [(i / segs * 4, r * 0.4), ((i + 1) / segs * 4, r * 0.4),
                                          ((i + 1) / segs * 4, (r + 1) * 0.4), (i / segs * 4, (r + 1) * 0.4)]):
                loop[uv_l].uv = uv
    # Copper globe & tall finial spire
    add_cylinder_uv(bm, pf, u_c, v_c, 0.18, 0.18, z_base + height - 0.05, z_base + height + 0.28, mat_finial, 12)
    add_cylinder_uv(bm, pf, u_c, v_c, 0.045, 0.015, z_base + height + 0.28, z_base + height + 1.65, mat_finial, 10)


def add_baroque_volute_gable(bm, pf, u_center, v_plane, width, z_base, height, mat_plaster, mat_sand, mat_frame, mat_glass):
    """Smooth 16-slice Neo-Baroque scrolled volute gable with sculpted urn finials & molded oculi (page_26.jpg)."""
    slices = [
        (0.00, 0.08, 1.00), (0.08, 0.16, 0.96), (0.16, 0.24, 0.89), (0.24, 0.32, 0.80),
        (0.32, 0.40, 0.72), (0.40, 0.48, 0.66), (0.48, 0.56, 0.59), (0.56, 0.64, 0.52),
        (0.64, 0.72, 0.44), (0.72, 0.80, 0.37), (0.80, 0.88, 0.30), (0.88, 0.95, 0.22), (0.95, 1.00, 0.14),
    ]
    for f0, f1, wf in slices:
        hw = width * 0.5 * wf
        za, zb = z_base + height * f0, z_base + height * f1
        add_box_uv(bm, pf, u_center - hw, v_plane - 0.24, za, u_center + hw, v_plane + 0.24, zb, mat_plaster, 2.5)
        add_box_uv(bm, pf, u_center - hw - 0.15, v_plane - 0.32, za, u_center - hw + 0.06, v_plane + 0.32, zb + 0.05, mat_sand, 1.0)
        add_box_uv(bm, pf, u_center + hw - 0.06, v_plane - 0.32, za, u_center + hw + 0.15, v_plane + 0.32, zb + 0.05, mat_sand, 1.0)
    # Pilaster strips dividing gable bays + horizontal stringcourses + carved urn finials!
    for pu in (-width * 0.18, width * 0.18):
        add_box_uv(bm, pf, u_center + pu - 0.16, v_plane - 0.30, z_base, u_center + pu + 0.16, v_plane + 0.30, z_base + height * 0.68, mat_sand, 1.0)
    for fy, wf in [(0.32, 0.84), (0.68, 0.48), (1.00, 0.20)]:
        hw = width * 0.5 * wf
        zc = z_base + height * fy
        add_box_uv(bm, pf, u_center - hw - 0.14, v_plane - 0.36, zc - 0.10, u_center + hw + 0.14, v_plane + 0.36, zc + 0.10, mat_sand, 1.0)
        if fy < 0.95:
            for side in (-1.0, 1.0):
                add_urn_finial(bm, pf, u_center + side * (hw - 0.02), v_plane, zc + 0.10, mat_sand, scale=0.95)
    add_urn_finial(bm, pf, u_center, v_plane, z_base + height + 0.08, mat_sand, scale=1.25)
    for du, dz in [(-width * 0.28, height * 0.19), (0.0, height * 0.19), (width * 0.28, height * 0.19), (0.0, height * 0.54)]:
        add_box_uv(bm, pf, u_center + du - 0.48, v_plane - 0.32, z_base + dz - 0.36, u_center + du + 0.48, v_plane + 0.32, z_base + dz + 0.36, mat_sand, 1.0)
        add_box_uv(bm, pf, u_center + du - 0.36, v_plane - 0.35, z_base + dz - 0.24, u_center + du + 0.36, v_plane + 0.35, z_base + dz + 0.24, mat_frame, 0.8)
        add_box_uv(bm, pf, u_center + du - 0.30, v_plane - 0.37, z_base + dz - 0.18, u_center + du + 0.30, v_plane + 0.37, z_base + dz + 0.18, mat_glass, 1.0)


def add_baroque_dormer(bm, pf, u_c, v_c, z_base, facing_dir, mat_ochre, mat_sand, mat_roof, mat_frame, mat_glass):
    """Authentic Krzyżowice dormer with ochre plaster front, curled volute cheeks & dark brown window (SM Krzyżowice 2019!)."""
    w, d, h = 2.2, 2.3, 2.45
    if facing_dir in ("N", "S"):
        sgn = 1.0 if facing_dir == "N" else -1.0
        v0, v1 = (v_c - d, v_c) if facing_dir == "N" else (v_c, v_c + d)
        add_box_uv(bm, pf, u_c - w * 0.5, v0, z_base, u_c + w * 0.5, v1, z_base + h, mat_ochre, 2.0)
        vf = v_c
        # Volute scroll cheeks on left & right of dormer
        for side in (-1.0, 1.0):
            add_box_uv(bm, pf, u_c + side * (w * 0.52) - 0.18, vf - 0.14, z_base, u_c + side * (w * 0.52) + 0.18, vf + 0.14, z_base + h * 0.65, mat_sand, 1.0)
            add_box_uv(bm, pf, u_c + side * (w * 0.44) - 0.14, vf - 0.12, z_base + h * 0.65, u_c + side * (w * 0.44) + 0.14, vf + 0.14, z_base + h, mat_sand, 1.0)
        # Molded curved pediment + top finial
        add_box_uv(bm, pf, u_c - w * 0.64, vf - 0.16, z_base + h, u_c + w * 0.64, vf + 0.20, z_base + h + 0.28, mat_sand, 1.0)
        add_box_uv(bm, pf, u_c - w * 0.36, vf - 0.14, z_base + h + 0.28, u_c + w * 0.36, vf + 0.18, z_base + h + 0.88, mat_ochre, 1.5)
        add_urn_finial(bm, pf, u_c, vf, z_base + h + 0.88, mat_sand, scale=0.65)
        # Recessed dark brown wood window
        add_box_uv(bm, pf, u_c - 0.60, vf + sgn * 0.02 - 0.05, z_base + 0.32, u_c + 0.60, vf + sgn * 0.02 + 0.05, z_base + h - 0.32, mat_frame, 1.0)
        add_box_uv(bm, pf, u_c - 0.48, vf + sgn * 0.04 - 0.02, z_base + 0.42, u_c + 0.48, vf + sgn * 0.04 + 0.02, z_base + h - 0.42, mat_glass, 1.0)
        add_box_uv(bm, pf, u_c - w * 0.58, v0 - 0.10, z_base + h - 0.05, u_c + w * 0.58, v1 + 0.10, z_base + h + 0.26, mat_roof, 2.0)
    else:
        sgn = 1.0 if facing_dir == "E" else -1.0
        u0, u1 = (u_c - d, u_c) if facing_dir == "E" else (u_c, u_c + d)
        add_box_uv(bm, pf, u0, v_c - w * 0.5, z_base, u1, v_c + w * 0.5, z_base + h, mat_ochre, 2.0)
        uf = u_c
        for side in (-1.0, 1.0):
            add_box_uv(bm, pf, uf - 0.14, v_c + side * (w * 0.52) - 0.18, z_base, uf + 0.14, v_c + side * (w * 0.52) + 0.18, z_base + h * 0.65, mat_sand, 1.0)
        add_box_uv(bm, pf, uf - 0.16, v_c - w * 0.64, z_base + h, uf + 0.20, v_c + w * 0.64, z_base + h + 0.28, mat_sand, 1.0)
        add_box_uv(bm, pf, uf - 0.14, v_c - w * 0.36, z_base + h + 0.28, uf + 0.18, v_c + w * 0.36, z_base + h + 0.88, mat_ochre, 1.5)
        add_urn_finial(bm, pf, uf, v_c, z_base + h + 0.88, mat_sand, scale=0.65)
        add_box_uv(bm, pf, uf + sgn * 0.02 - 0.05, v_c - 0.60, z_base + 0.32, uf + sgn * 0.02 + 0.05, v_c + 0.60, z_base + h - 0.32, mat_frame, 1.0)
        add_box_uv(bm, pf, uf + sgn * 0.04 - 0.02, v_c - 0.48, z_base + 0.42, uf + sgn * 0.04 + 0.02, v_c + 0.48, z_base + h - 0.42, mat_glass, 1.0)
        add_box_uv(bm, pf, u0 - 0.10, v_c - w * 0.58, z_base + h - 0.05, u1 + 0.10, v_c + w * 0.58, z_base + h + 0.26, mat_roof, 2.0)


def build_palace_exterior(pf: PalaceFrame, mats: dict, col):
    mat_list = [
        mats["plaster_cream"],        # 0  - Real palace plaster photo
        mats["sandstone"],            # 1  - Real dressed sandstone photo
        mats["brick_gothic"],         # 2  - Real red brick tower crown photo
        mats["roof_slate"],           # 3  - Real dark fish-scale slate photo
        mats["copper_aged"],          # 4  - Patinated copper cupola / gutters
        mats["window_frame_wood"],    # 5  - Authentic dark brown wood mullions (SM Krzyżowice 2019!)
        mats["glass_window"],         # 6  - Deep reflective slate architectural glass
        mats["wrought_iron"],         # 7  - Wrought iron balconies & lanterns
        mats["oak_dark"],             # 8  - Dark oak timber framing (Erker mur pruski)
        mats["coat_of_arms"],         # 9  - REAL sculpted sandstone coat-of-arms (122254.jpg!)
        mats["lamp_warm"],            # 10 - Warm soft lantern glow
        mats["cobble_granite"],       # 11 - Real granite steps & belvedere deck
        mats["tower_stone"],          # 12 - Real weathered lower tower rubble stone (page_38 photo 53!)
        mats["plaster_ochre_dormer"], # 13 - Warm yellow-ochre Baroque dormer plaster
        mats["stained_glass"],        # 14 - Stained glass staircase window
    ]
    bm = bmesh.new()

    z_base = -0.60
    z_g = 0.35
    z_f1 = 4.15
    z_eave = 7.75
    z_ridge_main = 15.05
    z_ridge_wing = 13.85
    wt = 0.56

    win_g = (z_g + 0.88, z_g + 2.82)
    win_f1 = (z_f1 + 0.85, z_f1 + 2.85)

    # 1. CENTRAL SOUTH CORPS (u=9.85..40.40, v=0.30..12.20)
    s_win_us = [12.4, 15.1, 24.4, 30.8, 33.8, 36.8, 39.2]
    s_ops = [(17.9, 22.0, z_g, z_eave - 0.3), (24.0, 26.2, z_g, z_g + 2.95)]  # Erker open + Garden portal at OGROD-0 (u=25.1)
    for u in s_win_us:
        if abs(u - 25.1) > 1.3:
            s_ops.append((u - 0.72, u + 0.72, win_g[0], win_g[1]))
        s_ops.append((u - 0.72, u + 0.72, win_f1[0], win_f1[1]))
    s_ops.append((24.3, 25.9, win_f1[0], win_f1[1]))
    add_wall_with_openings(bm, pf, "u", 0.30, wt, 9.85, 40.40, z_base, z_eave, s_ops, 0, 3.0)
    for u in s_win_us:
        if abs(u - 25.1) > 1.3:
            add_baroque_window(bm, pf, "u", 0.30, u, 1.44, win_g[0], win_g[1], 5, 6, 1, -1.0)
        add_baroque_window(bm, pf, "u", 0.30, u, 1.44, win_f1[0], win_f1[1], 5, 6, 1, -1.0)
    add_baroque_window(bm, pf, "u", 0.30, 25.1, 1.60, win_f1[0], win_f1[1], 5, 6, 1, -1.0)

    # North Courtyard Wall of Central Corps (v=12.15, u=10.35..40.40) — Main Entrance Portal at HALL-0 (u=25.3)!
    n_win_us = [13.2, 16.0, 30.4, 33.6, 36.8, 39.0]
    n_ops = [(17.9, 23.2, z_g, z_eave - 0.2), (24.1, 26.5, z_g, z_g + 2.95)]
    for u in n_win_us:
        n_ops.append((u - 0.72, u + 0.72, win_g[0], win_g[1]))
        n_ops.append((u - 0.72, u + 0.72, win_f1[0], win_f1[1]))
    n_ops.append((24.3, 26.3, win_f1[0], win_f1[1]))
    add_wall_with_openings(bm, pf, "u", 12.15, wt, 10.35, 40.40, z_base, z_eave, n_ops, 0, 3.0)
    for u in n_win_us:
        add_baroque_window(bm, pf, "u", 12.15, u, 1.44, win_g[0], win_g[1], 5, 6, 1, 1.0)
        add_baroque_window(bm, pf, "u", 12.15, u, 1.44, win_f1[0], win_f1[1], 5, 6, 1, 1.0)
    add_baroque_window(bm, pf, "u", 12.15, 25.3, 2.0, win_f1[0], win_f1[1], 5, 6, 1, 1.0)

    # 2. WEST BAROQUE WING (u=0.05..10.38, v=7.75..34.95)
    w_vs = [10.4, 13.8, 17.2, 20.6, 24.0, 27.4, 30.8, 33.4]
    w_ops = []
    for v in w_vs:
        w_ops.append((v - 0.70, v + 0.70, win_g[0], win_g[1]))
        w_ops.append((v - 0.70, v + 0.70, win_f1[0], win_f1[1]))
    add_wall_with_openings(bm, pf, "v", 0.05, wt, 7.75, 34.95, z_base, z_eave, w_ops, 0, 3.0)
    for v in w_vs:
        add_baroque_window(bm, pf, "v", 0.05, v, 1.40, win_g[0], win_g[1], 5, 6, 1, -1.0)
        add_baroque_window(bm, pf, "v", 0.05, v, 1.40, win_f1[0], win_f1[1], 5, 6, 1, -1.0)

    # West Wing Inner Courtyard Wall (u=10.35, v=12.15..34.95) — EXACT page_23 projecting Bay at v=24.2..28.2 & side door at v=28.8!
    wi_vs = [15.4, 19.8, 22.4, 32.0]
    wi_ops = [
        (24.2, 27.8, z_g, z_eave - 0.35),  # Projecting West Courtyard Bay opening (page_23 & BDOT10k!)
        (28.0, 29.6, z_g, z_g + 2.65),     # West Wing Courtyard Door right at SCHODY-W!
        (28.1, 29.5, win_f1[0], win_f1[1]),
    ]
    for v in wi_vs:
        wi_ops.append((v - 0.70, v + 0.70, win_g[0], win_g[1]))
        wi_ops.append((v - 0.70, v + 0.70, win_f1[0], win_f1[1]))
    add_wall_with_openings(bm, pf, "v", 10.35, wt, 12.15, 34.95, z_base, z_eave, wi_ops, 0, 3.0)
    for v in wi_vs:
        add_baroque_window(bm, pf, "v", 10.35, v, 1.40, win_g[0], win_g[1], 5, 6, 1, 1.0)
        add_baroque_window(bm, pf, "v", 10.35, v, 1.40, win_f1[0], win_f1[1], 5, 6, 1, 1.0)
    add_baroque_window(bm, pf, "v", 10.35, 28.8, 1.40, win_f1[0], win_f1[1], 5, 6, 1, 1.0)
    # Build the projecting West Courtyard Bay Window (BDOT10k u=10.35..11.87, v=23.6..28.0!)
    bay_poly = [(10.35, 23.6), (11.85, 24.4), (11.85, 27.2), (10.35, 28.0)]
    add_prism_uv(bm, pf, bay_poly, z_base, z_g + 0.9, 1, 1.8)
    add_box_uv(bm, pf, 10.35, 23.55, z_g + 0.9, 11.88, 24.45, z_eave, 0, 2.5)
    add_box_uv(bm, pf, 10.35, 27.15, z_g + 0.9, 11.88, 28.05, z_eave, 0, 2.5)
    add_wall_with_openings(bm, pf, "v", 11.82, 0.32, 24.3, 27.3, z_g + 0.9, z_eave,
                           [(25.0, 26.6, win_g[0], win_g[1]), (25.0, 26.6, win_f1[0], win_f1[1])], 0, 2.5)
    add_baroque_window(bm, pf, "v", 11.82, 25.8, 1.60, win_g[0], win_g[1], 5, 6, 1, 1.0)
    add_baroque_window(bm, pf, "v", 11.82, 25.8, 1.60, win_f1[0], win_f1[1], 5, 6, 1, 1.0)
    add_prism_uv(bm, pf, bay_poly, z_eave, z_eave + 1.6, 3, 2.0)  # Slate bay hip roof

    # West Wing South & North Ends
    add_wall_with_openings(bm, pf, "u", 7.75, wt, 0.05, 9.90, z_base, z_eave,
                           [(2.8, 4.2, win_g[0], win_g[1]), (2.8, 4.2, win_f1[0], win_f1[1])], 0, 3.0)
    add_baroque_window(bm, pf, "u", 7.75, 3.5, 1.40, win_g[0], win_g[1], 5, 6, 1, -1.0)
    add_baroque_window(bm, pf, "u", 7.75, 3.5, 1.40, win_f1[0], win_f1[1], 5, 6, 1, -1.0)
    wn_ops = [(2.6, 4.0, win_g[0], win_g[1]), (6.4, 7.8, win_g[0], win_g[1]),
              (2.6, 4.0, win_f1[0], win_f1[1]), (6.4, 7.8, win_f1[0], win_f1[1])]
    add_wall_with_openings(bm, pf, "u", 34.95, wt, 0.05, 10.38, z_base, z_eave, wn_ops, 0, 3.0)
    for uc in (3.3, 7.1):
        add_baroque_window(bm, pf, "u", 34.95, uc, 1.40, win_g[0], win_g[1], 5, 6, 1, 1.0)
        add_baroque_window(bm, pf, "u", 34.95, uc, 1.40, win_f1[0], win_f1[1], 5, 6, 1, 1.0)

    # 3. EAST BAROQUE WING (u=40.40..51.55, v=0.10..35.10) — EXACT page_23 & page_28!
    e_vs = [3.6, 7.8, 12.0, 16.2, 20.4, 24.6, 28.8, 32.6]
    e_ops = []
    for v in e_vs:
        e_ops.append((v - 0.72, v + 0.72, win_g[0], win_g[1]))
        e_ops.append((v - 0.72, v + 0.72, win_f1[0], win_f1[1]))
    add_wall_with_openings(bm, pf, "v", 51.55, wt, 0.10, 35.10, z_base, z_eave, e_ops, 0, 3.0)
    for v in e_vs:
        add_baroque_window(bm, pf, "v", 51.55, v, 1.44, win_g[0], win_g[1], 5, 6, 1, 1.0)
        add_baroque_window(bm, pf, "v", 51.55, v, 1.44, win_f1[0], win_f1[1], 5, 6, 1, 1.0)

    # East Wing Inner Courtyard Wall (u=40.40, v=12.15..35.10) — Courtyard Door at exact page_23 SCHODY-E (v=25.0)!
    ei_vs = [15.4, 19.6, 29.2, 32.6]
    ei_ops = [(24.2, 25.8, z_g, z_g + 2.65), (24.3, 25.7, win_f1[0], win_f1[1])]
    for v in ei_vs:
        ei_ops.append((v - 0.70, v + 0.70, win_g[0], win_g[1]))
        ei_ops.append((v - 0.70, v + 0.70, win_f1[0], win_f1[1]))
    add_wall_with_openings(bm, pf, "v", 40.40, wt, 12.15, 35.10, z_base, z_eave, ei_ops, 0, 3.0)
    for v in ei_vs:
        add_baroque_window(bm, pf, "v", 40.40, v, 1.40, win_g[0], win_g[1], 5, 6, 1, -1.0)
        add_baroque_window(bm, pf, "v", 40.40, v, 1.40, win_f1[0], win_f1[1], 5, 6, 1, -1.0)
    add_baroque_window(bm, pf, "v", 40.40, 25.0, 1.40, win_f1[0], win_f1[1], 5, 6, 1, -1.0)
    # Sandstone surround for East & West courtyard side doors!
    add_box_uv(bm, pf, 39.95, 23.95, 0.0, 40.30, 24.25, z_g + 2.85, 1, 1.0)
    add_box_uv(bm, pf, 39.95, 25.75, 0.0, 40.30, 26.05, z_g + 2.85, 1, 1.0)
    add_box_uv(bm, pf, 39.88, 23.85, z_g + 2.75, 40.35, 26.15, z_g + 3.15, 1, 1.0)
    add_box_uv(bm, pf, 10.45, 27.75, 0.0, 10.80, 28.05, z_g + 2.85, 1, 1.0)
    add_box_uv(bm, pf, 10.45, 29.55, 0.0, 10.80, 29.85, z_g + 2.85, 1, 1.0)
    add_box_uv(bm, pf, 10.40, 27.65, z_g + 2.75, 10.88, 29.95, z_g + 3.15, 1, 1.0)

    # East Wing South & North Gable Ends
    for v_end, sgn in [(0.10, -1.0), (35.10, 1.0)]:
        end_ops = [(43.1, 44.5, win_g[0], win_g[1]), (47.5, 48.9, win_g[0], win_g[1]),
                   (43.1, 44.5, win_f1[0], win_f1[1]), (47.5, 48.9, win_f1[0], win_f1[1])]
        add_wall_with_openings(bm, pf, "u", v_end, wt, 40.40, 51.55, z_base, z_eave, end_ops, 0, 3.0)
        for uc in (43.8, 48.2):
            add_baroque_window(bm, pf, "u", v_end, uc, 1.40, win_g[0], win_g[1], 5, 6, 1, sgn)
            add_baroque_window(bm, pf, "u", v_end, uc, 1.40, win_f1[0], win_f1[1], 5, 6, 1, sgn)

    # 4. SANDSTONE PLINTH, DENTIL STRINGCOURSE, EAVE CORNICES, CORNER QUOINS & COPPER DOWNSPOUTS!
    cornice_bands = [
        (z_base, 0.68, 0.11),
        (z_f1 - 0.22, z_f1 + 0.06, 0.14),
        (z_eave - 0.28, z_eave + 0.12, 0.24),
    ]
    for za, zb, proj in cornice_bands:
        add_box_uv(bm, pf, 9.6, 0.30 - wt * 0.5 - proj, za, 51.55 + wt * 0.5 + proj, 0.30, zb, 1, 2.0)
        add_box_uv(bm, pf, 10.35, 12.15, za, 40.40, 12.15 + wt * 0.5 + proj, zb, 1, 2.0)
        add_box_uv(bm, pf, 0.05 - wt * 0.5 - proj, 7.75 - wt * 0.5 - proj, za, 0.05, 34.95 + wt * 0.5 + proj, zb, 1, 2.0)
        add_box_uv(bm, pf, 0.05 - wt * 0.5 - proj, 34.95, za, 10.38 + wt * 0.5 + proj, 34.95 + wt * 0.5 + proj, zb, 1, 2.0)
        add_box_uv(bm, pf, 10.35, 12.15, za, 10.35 + wt * 0.5 + proj, 34.95 + wt * 0.5 + proj, zb, 1, 2.0)
        add_box_uv(bm, pf, 51.55, 0.10 - wt * 0.5 - proj, za, 51.55 + wt * 0.5 + proj, 35.10 + wt * 0.5 + proj, zb, 1, 2.0)
        add_box_uv(bm, pf, 40.40 - wt * 0.5 - proj, 35.10, za, 51.55 + wt * 0.5 + proj, 35.10 + wt * 0.5 + proj, zb, 1, 2.0)
        add_box_uv(bm, pf, 40.40 - wt * 0.5 - proj, 12.15, za, 40.40, 35.10 + wt * 0.5 + proj, zb, 1, 2.0)
    # 3D Alternating Sandstone Corner Quoins (boniowania) on ALL outer building corners (kept flush outside interior rooms!)
    for qu, qv in [(0.05, 7.75), (0.05, 34.95), (10.35, 34.95), (40.40, 35.10), (51.55, 35.10), (51.55, 0.10)]:
        add_corner_quoins(bm, pf, qu, qv, 0.68, z_eave - 0.25, 1, du=0.72, dv=0.72)
    # Vertical Copper Downspouts at courtyard inner corners & wing ends
    for du, dv in [(10.75, 12.55), (40.00, 12.55), (10.75, 34.80), (40.00, 34.95), (51.95, 12.0), (51.95, 28.0)]:
        add_cylinder_uv(bm, pf, du, dv, 0.065, 0.065, 0.0, z_eave, 4, 8, cap=False)

    # 5. MAIN COURTYARD ENTRANCE PORTAL (u=23.9..26.7, v=12.15) — Fluted Columns, Balustraded Balcony, Lantern (122254.jpg!)
    for si in range(3):
        add_box_uv(bm, pf, 23.6 - si * 0.25, 12.35, -0.15, 27.0 + si * 0.25, 13.15 + si * 0.35, z_g - si * 0.12, 11, 1.0)
    # Paired fluted sandstone columns & projecting porch piers
    for cu in (23.75, 24.18, 26.42, 26.85):
        add_box_uv(bm, pf, cu - 0.16, 12.25, 0.0, cu + 0.16, 13.25, z_g + 0.65, 1, 1.0)
        add_cylinder_uv(bm, pf, cu, 12.95, 0.15, 0.135, z_g + 0.65, z_g + 3.05, 1, 12)
    # Portal entablature + balustraded stone balcony right on top of portal (SM Krzyżowice 2019 & 122254.jpg!)
    add_box_uv(bm, pf, 23.45, 12.20, z_g + 3.05, 27.15, 13.40, z_g + 3.60, 1, 1.2)
    add_box_uv(bm, pf, 23.50, 13.20, z_g + 4.35, 27.10, 13.42, z_g + 4.52, 1, 1.0)  # Balcony handrail
    for bi in range(9):
        bu = 23.68 + bi * 0.40
        add_cylinder_uv(bm, pf, bu, 13.30, 0.06, 0.08, z_g + 3.60, z_g + 4.38, 1, 8)
    # Wrought-iron historic bracket lantern beside entrance
    add_box_uv(bm, pf, 27.05, 12.60, z_g + 2.65, 27.78, 12.72, z_g + 2.75, 7, 1.0)
    add_box_uv(bm, pf, 27.55, 12.50, z_g + 2.15, 27.90, 12.84, z_g + 2.65, 10, 1.0)

    # 6. SEMI-OCTAGONAL GRAND STAIRCASE TURRET (u=17.7..23.4, v=12.15..15.95, SM Krzyżowice 2019 & 122254.jpg!)
    turret_poly = [(17.7, 12.15), (17.7, 14.05), (19.3, 15.90), (21.9, 15.90), (23.4, 14.05), (23.4, 12.15)]
    add_prism_uv(bm, pf, turret_poly, z_base, z_g + 1.1, 1, 2.0)
    # Full watertight octagonal side & chamfered diagonal walls up to cupola base!
    add_box_uv(bm, pf, 17.65, 12.15, z_g + 1.05, 18.30, 14.10, z_eave + 1.85, 0, 2.5)
    add_box_uv(bm, pf, 22.80, 12.15, z_g + 1.05, 23.45, 14.10, z_eave + 1.85, 0, 2.5)
    add_prism_uv(bm, pf, [(17.68, 14.02), (19.30, 15.92), (19.72, 15.48), (18.25, 13.88)], z_g + 1.05, z_eave + 1.85, 0, 2.5)
    add_prism_uv(bm, pf, [(21.90, 15.92), (23.42, 14.02), (22.85, 13.88), (21.48, 15.48)], z_g + 1.05, z_eave + 1.85, 0, 2.5)
    add_box_uv(bm, pf, 19.05, 15.35, z_g + 1.05, 22.05, 15.95, z_g + 1.38, 0, 2.0)
    add_box_uv(bm, pf, 18.80, 15.40, z_eave - 0.50, 22.30, 16.02, z_eave + 2.10, 0, 2.0)
    # Corner sandstone quoins on turret edges (seen clearly in 122254.jpg!)
    for qu, qv in [(17.75, 14.05), (19.25, 15.85), (21.90, 15.85), (23.35, 14.05)]:
        add_corner_quoins(bm, pf, qu, qv, z_g + 1.1, z_eave + 1.75, 1, du=0.45, dv=0.45)
    # Giant tripartite arched stained-glass staircase window
    add_baroque_window(bm, pf, "u", 15.65, 20.55, 2.55, z_g + 1.38, z_eave - 0.50, 5, 14, 1, 1.0)
    # REAL SCULPTED SANDSTONE HERALDIC COAT-OF-ARMS CARTOUCHE above staircase window (fitted 0..1 from 122254.jpg!)
    add_box_uv(bm, pf, 19.55, 15.96, z_eave - 0.05, 21.55, 16.22, z_eave + 1.95, 1, 1.2)
    add_quad_fit(bm, pf, (21.50, 16.24, z_eave + 0.02), (19.60, 16.24, z_eave + 0.02),
                 (19.60, 16.24, z_eave + 1.88), (21.50, 16.24, z_eave + 1.88), 9)
    # Smooth Baroque ogee bell cupola in dark slate/copper over staircase turret (SM Krzyżowice 2019!)
    add_ogee_dome(bm, pf, 20.55, 13.85, 2.95, 2.35, z_eave + 1.8, 4.5, 3, 4, segs=20)

    # 7. SOUTH GARDEN ERKER BAY WINDOW (u=17.8..22.1, v=-1.7..0.35, page_27.jpg!)
    erker_poly = [(17.8, 0.35), (17.8, -0.75), (18.4, -1.70), (21.5, -1.70), (22.1, -0.75), (22.1, 0.35)]
    add_prism_uv(bm, pf, erker_poly, z_base, z_g + 0.72, 1, 1.8)
    add_box_uv(bm, pf, 17.75, -1.65, z_g + 0.72, 18.45, 0.35, z_eave + 1.1, 0, 2.2)
    add_box_uv(bm, pf, 21.45, -1.65, z_g + 0.72, 22.15, 0.35, z_eave + 1.1, 0, 2.2)
    add_box_uv(bm, pf, 18.25, -1.72, z_g + 0.72, 21.65, -1.25, win_g[0] - 0.14, 0, 2.0)
    add_corner_quoins(bm, pf, 18.05, -1.55, z_g + 0.72, z_eave, 1, du=0.45, dv=0.45)
    add_corner_quoins(bm, pf, 21.85, -1.55, z_g + 0.72, z_eave, 1, du=0.45, dv=0.45)
    add_box_uv(bm, pf, 18.25, -1.72, z_f1 - 0.45, 21.65, -1.25, z_f1 + 0.85, 0, 2.0)
    # Authentic 3D Half-Timbered Frieze (Mur Pruski) on upper Erker (page_27.jpg!)
    add_box_uv(bm, pf, 18.25, -1.70, z_eave - 0.45, 21.65, -1.25, z_eave + 1.10, 0, 2.0)
    add_box_uv(bm, pf, 18.20, -1.76, z_eave - 0.48, 21.70, -1.66, z_eave - 0.34, 8, 1.0)
    add_box_uv(bm, pf, 18.20, -1.76, z_eave + 0.96, 21.70, -1.66, z_eave + 1.12, 8, 1.0)
    for tu in [18.30 + k * 0.55 for k in range(7)]:
        add_box_uv(bm, pf, tu - 0.06, -1.76, z_eave - 0.36, tu + 0.06, -1.66, z_eave + 0.98, 8, 1.0)
    add_baroque_window(bm, pf, "u", -1.55, 19.95, 2.85, win_g[0], win_g[1], 5, 6, 1, -1.0)
    add_baroque_window(bm, pf, "u", -1.55, 19.95, 2.85, win_f1[0], win_f1[1], 5, 6, 1, -1.0)
    add_ogee_dome(bm, pf, 19.95, -0.55, 2.38, 1.48, z_eave + 1.08, 4.65, 3, 4, segs=20)

    # South Garden Portal Steps & Ornate Surround (at OGROD-0 u=25.1)
    for si in range(4):
        add_box_uv(bm, pf, 23.4 - si * 0.25, -0.75 - si * 0.35, -0.30, 26.8 + si * 0.25, 0.20, z_g - si * 0.14, 1, 1.2)
    add_box_uv(bm, pf, 23.55, -0.20, 0.0, 24.05, 0.25, z_g + 3.25, 1, 1.2)
    add_box_uv(bm, pf, 26.15, -0.20, 0.0, 26.65, 0.25, z_g + 3.25, 1, 1.2)
    add_box_uv(bm, pf, 23.35, -0.28, z_g + 3.25, 26.85, 0.28, z_g + 3.85, 1, 1.2)

    # 8. EAST WING STONE BALUSTRADE TERRACE (page_23 & page_28 — along East facade v=0..16.5, u=51.6..55.3)
    add_box_uv(bm, pf, 51.6, 0.0, -0.6, 55.25, 16.5, z_g - 0.05, 1, 2.0)
    add_box_uv(bm, pf, 54.9, 0.0, z_g + 0.85, 55.28, 16.5, z_g + 1.02, 1, 1.0)
    add_box_uv(bm, pf, 51.6, -0.15, z_g + 0.85, 55.28, 0.18, z_g + 1.02, 1, 1.0)
    for bv in [v * 0.95 for v in range(18)]:
        add_cylinder_uv(bm, pf, 55.09, bv, 0.07, 0.09, z_g - 0.05, z_g + 0.88, 1, 8)
    for si in range(4):
        add_box_uv(bm, pf, 52.0, 16.5 + si * 0.35, -0.4, 54.8, 16.9 + si * 0.35, z_g - si * 0.12, 1, 1.0)

    # 9. ICONIC 29.86m TWO-TONE NEO-GOTHIC BELVEDERE TOWER (SM Krzyżowice 2019 & page_38 photo 51-53!)
    # Lower 75% (0..22.5m): Weathered stone-rubble shaft (`tower_stone`, mat 12) + round clock face + iron balcony!
    # Upper 25% (22.5..29.86m): Projecting red-brick machicolated battlement crown (`brick_gothic`, mat 2)!
    tu0, tu1, tv0, tv1 = 5.75, 10.05, 0.30, 5.20
    # Solid lower base + hollow upper stone-rubble shaft (0..22.6m)
    add_box_uv(bm, pf, tu0, tv0, z_base, tu1, tv0 + 0.60, 22.6, 12, 2.8)
    add_box_uv(bm, pf, tu0, tv1 - 0.60, z_base, tu1, tv1, 22.6, 12, 2.8)
    add_box_uv(bm, pf, tu0, tv0 + 0.60, z_base, tu0 + 0.60, tv1 - 0.60, 22.6, 12, 2.8)
    add_box_uv(bm, pf, tu1 - 0.60, tv0 + 0.60, z_base, tu1, tv1 - 0.60, 22.6, 12, 2.8)
    # Sandstone quoins along the lower stone shaft corners
    for qu, qv in [(tu0, tv0), (tu1, tv0), (tu0, tv1), (tu1, tv1)]:
        add_corner_quoins(bm, pf, qu, qv, 7.6, 22.2, 1, du=0.45, dv=0.45)
    # Projecting South iron viewing balcony at z=14.8m (page_27.jpg!)
    add_box_uv(bm, pf, 6.8, tv0 - 1.15, 14.55, 9.0, tv0 + 0.05, 14.82, 1, 1.2)
    add_box_uv(bm, pf, 6.8, tv0 - 1.15, 15.72, 9.0, tv0 - 1.07, 15.80, 7, 1.0)
    for bi in range(10):
        bx = 6.85 + bi * 0.23
        add_box_uv(bm, pf, bx - 0.02, tv0 - 1.13, 14.82, bx + 0.02, tv0 - 1.09, 15.75, 7, 1.0)
    # Gothic pointed lancet windows + Round Clock Face on courtyard (North) face (SM Krzyżowice 2019!)
    for lz in (15.5, 18.2):
        add_box_uv(bm, pf, 6.65, tv1 - 0.04, lz, 7.35, tv1 + 0.12, lz + 1.90, 1, 1.0)
        add_box_uv(bm, pf, 6.80, tv1 + 0.02, lz + 0.12, 7.20, tv1 + 0.14, lz + 1.75, 6, 1.0)
        add_box_uv(bm, pf, 8.45, tv1 - 0.04, lz, 9.15, tv1 + 0.12, lz + 1.90, 1, 1.0)
        add_box_uv(bm, pf, 8.60, tv1 + 0.02, lz + 0.12, 9.00, tv1 + 0.14, lz + 1.75, 6, 1.0)
    # Round white/sandstone clock dial at z=20.6m facing North courtyard!
    add_box_uv(bm, pf, 7.25, tv1 - 0.02, 20.0, 8.55, tv1 + 0.14, 21.3, 1, 1.0)
    add_box_uv(bm, pf, 7.45, tv1 + 0.12, 20.2, 8.35, tv1 + 0.19, 21.1, 5, 1.0)  # Clock bezel
    add_box_uv(bm, pf, 7.55, tv1 + 0.16, 20.3, 8.25, tv1 + 0.22, 21.0, 0, 1.0)  # Clock face
    # Sandstone corbelled machicolation band at z=22.4..23.3m (page_38 photo 53!)
    add_box_uv(bm, pf, tu0 - 0.24, tv0 - 0.24, 22.85, tu1 + 0.24, tv1 + 0.24, 23.35, 1, 1.5)
    for k in range(8):
        cu = tu0 - 0.26 + k * ((tu1 - tu0 + 0.52) / 7.0)
        add_box_uv(bm, pf, cu - 0.11, tv0 - 0.30, 22.15, cu + 0.11, tv0 + 0.05, 22.90, 1, 0.8)
        add_box_uv(bm, pf, cu - 0.11, tv1 - 0.05, 22.15, cu + 0.11, tv1 + 0.30, 22.90, 1, 0.8)
    for k in range(8):
        cv = tv0 - 0.26 + k * ((tv1 - tv0 + 0.52) / 7.0)
        add_box_uv(bm, pf, tu0 - 0.30, cv - 0.11, 22.15, tu0 + 0.05, cv + 0.11, 22.90, 1, 0.8)
        add_box_uv(bm, pf, tu1 - 0.05, cv - 0.11, 22.15, tu1 + 0.30, cv + 0.11, 22.90, 1, 0.8)
    # Upper overhanging RED-BRICK machicolation crown (23.35m -> 28.55m, SM Krzyżowice 2019!)
    add_box_uv(bm, pf, tu0 - 0.32, tv0 - 0.32, 23.35, tu1 + 0.32, tv0 + 0.32, 28.55, 2, 2.2)
    add_box_uv(bm, pf, tu0 - 0.32, tv1 - 0.32, 23.35, tu1 + 0.32, tv1 + 0.32, 28.55, 2, 2.2)
    add_box_uv(bm, pf, tu0 - 0.32, tv0 + 0.32, 23.35, tu0 + 0.32, tv1 - 0.32, 28.55, 2, 2.2)
    add_box_uv(bm, pf, tu1 - 0.32, tv0 + 0.32, 23.35, tu1 + 0.32, tv1 - 0.32, 28.55, 2, 2.2)
    # Walkable belvedere roof deck (z=28.15m)
    add_box_uv(bm, pf, tu0 + 0.20, tv0 + 0.20, 27.85, tu1 - 0.20, tv1 - 0.20, 28.15, 11, 1.5)
    # Crenellated Gothic brick battlements (blanki) with sandstone coping caps reaching exact LiDAR 29.86m!
    for k in range(5):
        mu = tu0 - 0.32 + k * ((tu1 - tu0 + 0.64 - 0.56) / 4.0)
        add_box_uv(bm, pf, mu, tv0 - 0.34, 28.55, mu + 0.56, tv0 + 0.30, 29.74, 2, 1.2)
        add_box_uv(bm, pf, mu - 0.04, tv0 - 0.38, 29.74, mu + 0.60, tv0 + 0.34, 29.86, 1, 1.0)
        add_box_uv(bm, pf, mu, tv1 - 0.30, 28.55, mu + 0.56, tv1 + 0.34, 29.74, 2, 1.2)
        add_box_uv(bm, pf, mu - 0.04, tv1 - 0.34, 29.74, mu + 0.60, tv1 + 0.38, 29.86, 1, 1.0)
    for k in range(5):
        mv = tv0 - 0.32 + k * ((tv1 - tv0 + 0.64 - 0.56) / 4.0)
        add_box_uv(bm, pf, tu0 - 0.34, mv, 28.55, tu0 + 0.30, mv + 0.56, 29.74, 2, 1.2)
        add_box_uv(bm, pf, tu0 - 0.38, mv - 0.04, 29.74, tu0 + 0.34, mv + 0.60, 29.86, 1, 1.0)
        add_box_uv(bm, pf, tu1 - 0.30, mv, 28.55, tu1 + 0.34, mv + 0.56, 29.74, 2, 1.2)
        add_box_uv(bm, pf, tu1 - 0.34, mv - 0.04, 29.74, tu1 + 0.38, mv + 0.60, 29.86, 1, 1.0)

    # 10. STEEP DARK FISH-SCALE SLATE ROOFS + BAROQUE VOLUTE GABLES + OCHRE DORMERS + RED-BRICK CHIMNEYS
    add_gable_roof(bm, pf, 9.6, 0.10, 41.0, 12.40, z_eave, z_ridge_main, "u", 3, 0, 4, overhang=0.45)
    add_gable_roof(bm, pf, 0.0, 7.75, 10.45, 35.0, z_eave, z_ridge_wing, "v", 3, 0, 4, overhang=0.40)
    add_gable_roof(bm, pf, 40.35, 0.10, 51.60, 35.15, z_eave, z_ridge_wing, "v", 3, 0, 4, overhang=0.40)

    add_baroque_volute_gable(bm, pf, 5.22, 34.95, 10.6, z_eave, 6.2, 0, 1, 5, 6)
    add_baroque_volute_gable(bm, pf, 45.98, 35.10, 11.4, z_eave, 6.4, 0, 1, 5, 6)
    add_baroque_volute_gable(bm, pf, 45.98, 0.10, 11.4, z_eave, 6.2, 0, 1, 5, 6)

    for du in (14.5, 27.5, 35.5):
        add_baroque_dormer(bm, pf, du, 11.8, z_eave + 0.6, "N", 13, 1, 3, 5, 6)
    for du in (13.8, 30.5, 36.5):
        add_baroque_dormer(bm, pf, du, 0.7, z_eave + 0.6, "S", 13, 1, 3, 5, 6)
    for dv in (14.0, 24.5):
        add_baroque_dormer(bm, pf, 51.0, dv, z_eave + 0.5, "E", 13, 1, 3, 5, 6)
    for dv in (15.5, 26.5):
        add_baroque_dormer(bm, pf, 0.6, dv, z_eave + 0.5, "W", 13, 1, 3, 5, 6)

    # Authentic Red-Brick Crenellated Chimneys (SM Krzyżowice pałac 2019.jpg!)
    for cu, cv, zr in [(14.0, 6.2, 16.5), (25.5, 6.2, 16.7), (34.5, 6.2, 16.5),
                       (5.2, 18.0, 15.3), (5.2, 28.5, 15.3), (46.0, 13.0, 15.4), (46.0, 25.0, 15.4)]:
        add_box_uv(bm, pf, cu - 0.60, cv - 0.45, z_eave + 3.0, cu + 0.60, cv + 0.45, zr, 2, 1.5)
        add_box_uv(bm, pf, cu - 0.72, cv - 0.56, zr - 0.12, cu + 0.72, cv + 0.56, zr + 0.08, 2, 1.0)
        for ci in (-0.48, 0.0, 0.48):
            add_box_uv(bm, pf, cu + ci - 0.14, cv - 0.52, zr + 0.08, cu + ci + 0.14, cv + 0.52, zr + 0.34, 2, 0.8)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Palace_Exterior_Shell")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Palace_Exterior_Shell", mesh)
    for m in mat_list:
        obj.data.materials.append(m)
    col.objects.link(obj)
    print(f"  [BLENDER] Built High-Detail Palace_Exterior_Shell ({len(mesh.polygons):,} faces)")
    return obj


# --- High-Craft Interior Architectural Helpers ---
def add_chandelier(bm, pf, uc, vc, z_ceil, mat_brass, mat_lamp, radius=0.46, arms=6):
    """Multi-arm historic brass chandelier (NOT a flat glowing block!)."""
    z_hub = z_ceil - 0.78
    add_cylinder_uv(bm, pf, uc, vc, 0.16, 0.12, z_ceil - 0.06, z_ceil, mat_brass, 10)  # Ceiling rosette
    add_cylinder_uv(bm, pf, uc, vc, 0.022, 0.022, z_hub, z_ceil - 0.04, mat_brass, 8)  # Central drop rod
    add_cylinder_uv(bm, pf, uc, vc, 0.10, 0.05, z_hub - 0.12, z_hub + 0.14, mat_brass, 10)  # Turned brass hub
    for i in range(arms):
        a = 2.0 * math.pi * i / arms
        ax, ay = uc + radius * math.cos(a), vc + radius * math.sin(a)
        mx, my = uc + radius * 0.5 * math.cos(a), vc + radius * 0.5 * math.sin(a)
        add_box_uv(bm, pf, min(uc, ax) - 0.015, min(vc, ay) - 0.015, z_hub - 0.03,
                   max(uc, ax) + 0.015, max(vc, ay) + 0.015, z_hub + 0.01, mat_brass, 0.5)
        add_cylinder_uv(bm, pf, ax, ay, 0.065, 0.03, z_hub - 0.02, z_hub + 0.04, mat_brass, 8)  # Candle bobeche
        add_cylinder_uv(bm, pf, ax, ay, 0.026, 0.034, z_hub + 0.04, z_hub + 0.18, mat_lamp, 8)   # Warm candle globe


def add_cross_vault(bm, pf, u0, v0, u1, v1, z_spring, z_crown, mat_vault, segs=6):
    """REAL 3D curved groin/cross vault ceiling mesh (sklepienie krzyżowe — page_23 & page_46-47!)."""
    # Split long rectangular rooms into near-square vault bays
    w, d = u1 - u0, v1 - v0
    nx = max(1, int(round(w / max(3.6, min(w, d)))))
    ny = max(1, int(round(d / max(3.6, min(w, d)))))
    uv_l = bm.loops.layers.uv.verify()
    du = w / nx
    dv = d / ny
    for ix in range(nx):
        for iy in range(ny):
            xa, xb = u0 + ix * du, u0 + (ix + 1) * du
            ya, yb = v0 + iy * dv, v0 + (iy + 1) * dv
            grid = []
            for gx in range(segs + 1):
                tx = (gx / segs) * 2.0 - 1.0  # -1..+1
                row = []
                for gy in range(segs + 1):
                    ty = (gy / segs) * 2.0 - 1.0  # -1..+1
                    # True groin vault height: max of two intersecting parabolic/circular barrel arches!
                    zu = math.sqrt(max(0.0, 1.0 - tx * tx))
                    zv = math.sqrt(max(0.0, 1.0 - ty * ty))
                    h_frac = max(zu, zv) * 0.88 + min(zu, zv) * 0.12
                    z = z_spring + (z_crown - z_spring) * h_frac
                    u = xa + (gx / segs) * du
                    v = ya + (gy / segs) * dv
                    row.append(bm.verts.new(pf.pt(u, v, z)))
                grid.append(row)
            for gx in range(segs):
                for gy in range(segs):
                    # Downward-facing interior ceiling winding!
                    f = bm.faces.new([grid[gx][gy], grid[gx][gy + 1], grid[gx + 1][gy + 1], grid[gx + 1][gy]])
                    f.material_index = mat_vault
                    f.smooth = True
                    for loop, uv in zip(f.loops, [(gx / segs, gy / segs), (gx / segs, (gy + 1) / segs),
                                                  ((gx + 1) / segs, (gy + 1) / segs), ((gx + 1) / segs, gy / segs)]):
                        loop[uv_l].uv = uv


def add_tiled_stove(bm, pf, uc, vc, z_fl, mat_tile, mat_brass, mat_iron):
    """Historic cylindrical green-glazed Silesian tiled stove (piec kaflowy — page_47 photo 91!)."""
    add_box_uv(bm, pf, uc - 0.56, vc - 0.56, z_fl, uc + 0.56, vc + 0.56, z_fl + 0.16, mat_tile, 0.8)
    add_cylinder_uv(bm, pf, uc, vc, 0.46, 0.46, z_fl + 0.16, z_fl + 1.05, mat_tile, 14)
    add_cylinder_uv(bm, pf, uc, vc, 0.50, 0.44, z_fl + 1.05, z_fl + 1.22, mat_tile, 14)  # Waist molding
    add_cylinder_uv(bm, pf, uc, vc, 0.42, 0.42, z_fl + 1.22, z_fl + 2.55, mat_tile, 14)
    add_cylinder_uv(bm, pf, uc, vc, 0.48, 0.34, z_fl + 2.55, z_fl + 2.88, mat_tile, 14)  # Crown cornice
    add_cylinder_uv(bm, pf, uc, vc, 0.14, 0.04, z_fl + 2.88, z_fl + 3.12, mat_tile, 10)  # Finial urn
    # Brass cast-iron firebox door
    add_box_uv(bm, pf, uc - 0.16, vc - 0.48, z_fl + 0.34, uc + 0.16, vc - 0.42, z_fl + 0.68, mat_iron, 0.5)
    add_box_uv(bm, pf, uc - 0.18, vc - 0.49, z_fl + 0.32, uc + 0.18, vc - 0.46, z_fl + 0.36, mat_brass, 0.5)


def add_radiator(bm, pf, axis, coord, s_c, z_fl, mat_steel, length=1.15):
    """Ribbed cast-iron radiator tucked beneath windows."""
    n_ribs = 10
    s0 = s_c - length * 0.5
    for i in range(n_ribs):
        s = s0 + (i + 0.5) * (length / n_ribs)
        if axis == "u":
            add_box_uv(bm, pf, s - 0.032, coord - 0.07, z_fl + 0.14, s + 0.032, coord + 0.07, z_fl + 0.74, mat_steel, 0.5)
        else:
            add_box_uv(bm, pf, coord - 0.07, s - 0.032, z_fl + 0.14, coord + 0.07, s + 0.032, z_fl + 0.74, mat_steel, 0.5)


def build_palace_interiors(pf: PalaceFrame, graph: dict, mats: dict, col):
    """
    Build ALL walkable Ground Floor & First Floor rooms matching page_23.jpg & page_25.jpg 1:1!
    """
    mat_list = [
        mats["plaster_cream"],            # 0
        mats["plaster_white"],            # 1
        mats["plaster_lime"],             # 2
        mats["marble_checker"],           # 3
        mats["marble_white"],             # 4
        mats["marble_grey"],              # 5
        mats["parquet_oak"],              # 6
        mats["oak_dark"],                 # 7
        mats["oak_honey"],                # 8
        mats["delft_panel_wall"],         # 9
        mats["delft_full_wall"],          # 10
        mats["tile_modern"],              # 11
        mats["stone_tile"],               # 12
        mats["wood_desk"],                # 13
        mats["chalkboard_green"],         # 14
        mats["screen_black"],             # 15
        mats["whiteboard"],               # 16
        mats["brass"],                    # 17
        mats["lamp_warm"],                # 18
        mats["wrought_iron"],             # 19
        mats["chair_blue"],               # 20
        mats["chair_red"],                # 21
        mats["chair_green"],              # 22
        mats["steel_lab"],                # 23
        mats["portraits_gallery"],        # 24 - REAL 15 Polish Monarch Portraits rectified!
        mats["book_red"],                 # 25
        mats["book_blue"],                # 26
        mats["book_green"],               # 27
        mats["sandstone"],                # 28
        mats["stucco_rococo_ceiling"],    # 29 - REAL Rococo stucco ceiling (page_43 photo 67!)
        mats["staircase_dome_turquoise"], # 30 - REAL turquoise & gold half-dome (page_45 photo 76!)
        mats["staircase_marble_wall"],    # 31 - REAL marble-plastered staircase walls (page_44 photo 74!)
        mats["fireplace_historyczna"],    # 32 - REAL marbled baroque fireplace (page_45 photo 81!)
        mats["fireplace_ballroom"],       # 33 - REAL ballroom stone/brick fireplace (page_47 photo 89!)
        mats["door_baroque_oak"],         # 34 - REAL carved baroque double oak doors (page_46 photo 82!)
        mats["plaster_terracotta"],       # 35 - Real terracotta red ballroom pilasters (page_47 photo 88-89!)
        mats["tile_stove_green"],         # 36 - Historic glazed ceramic tiled stove (page_47 photo 91!)
        mats["logistics_charts"],         # 37 - Real classroom wall charts
    ]
    bm = bmesh.new()
    doors_meta = []

    z_g = 0.35
    z_f1 = 4.15

    # 1. SOLID CONTINUOUS FLOOR SLABS (Ground Floor z=0.35, First Floor z=4.15 with EXACT page_23/25 stairwell cutouts!)
    add_box_uv(bm, pf, 0.20, 7.80, -0.15, 10.30, 34.90, z_g, 6, 2.4)       # West Wing G
    add_box_uv(bm, pf, 40.40, 0.25, -0.15, 51.45, 34.95, z_g, 6, 2.4)      # East Wing G
    add_box_uv(bm, pf, 9.90, 0.40, -0.15, 40.45, 12.10, z_g, 6, 2.4)       # Central Corps G
    add_box_uv(bm, pf, 18.0, 11.8, -0.15, 23.2, 15.7, z_g, 4, 2.0)         # Grand Staircase turret G
    add_box_uv(bm, pf, 18.0, -1.55, -0.15, 22.0, 0.45, z_g, 6, 2.0)        # South Erker G
    add_box_uv(bm, pf, 10.30, 23.8, -0.15, 11.82, 27.8, z_g, 12, 1.8)      # West Courtyard Bay G
    add_box_uv(bm, pf, 5.95, 0.50, -0.15, 10.0, 5.20, z_g, 12, 2.0)        # Tower base G

    # Authentic signature floor finishes (1.5cm above structural slab)
    add_box_uv(bm, pf, 22.4, 6.2, z_g - 0.01, 28.2, 12.05, z_g + 0.015, 3, 1.8)   # Sień Główna Marble Checker
    add_box_uv(bm, pf, 23.0, 0.42, z_g - 0.01, 26.8, 6.22, z_g + 0.015, 3, 1.8)   # Sień Ogrodowa Marble Checker
    add_box_uv(bm, pf, 10.3, 6.2, z_g - 0.01, 22.4, 12.05, z_g + 0.015, 11, 2.0)  # West vestibule & WC tiles
    add_box_uv(bm, pf, 40.4, 6.4, z_g - 0.01, 51.4, 16.6, z_g + 0.015, 12, 2.0)   # Wielka Sala Kominkowa stone flagstones!
    add_box_uv(bm, pf, 40.4, 22.2, z_g - 0.01, 51.4, 27.6, z_g + 0.015, 12, 2.0)  # East staircase stone floor
    add_box_uv(bm, pf, 0.25, 24.2, z_g - 0.01, 10.3, 29.6, z_g + 0.015, 12, 2.0)  # West staircase stone floor

    # First floor slab (z=3.92..4.15m) with EXACT openings for the 3 walkable staircases!
    # A) Grand Staircase stairwell: u=18.2..23.2, v=11.0..15.7
    # B) West Wing Staircase (page_23/25 SCHODY-W): u=3.6..7.2, v=24.4..28.8
    # C) East Wing Staircase (page_23/25 SCHODY-E): u=44.4..48.6, v=22.4..26.6
    add_box_uv(bm, pf, 10.2, 0.40, 3.92, 40.45, 11.0, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 10.2, 11.0, 3.92, 18.2, 12.10, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 23.2, 11.0, 3.92, 40.45, 12.10, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 18.0, -1.55, 3.92, 22.0, 0.45, z_f1, 6, 2.0)        # South Erker F1 (Sala Historyczna!)
    add_box_uv(bm, pf, 10.30, 23.8, 3.92, 11.82, 27.8, z_f1, 6, 2.0)       # West Courtyard Bay F1
    # West Wing F1 around SCHODY-W stairwell (u=3.6..7.2, v=24.4..28.8)
    add_box_uv(bm, pf, 0.25, 7.80, 3.92, 10.30, 24.4, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 0.25, 28.8, 3.92, 10.30, 34.90, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 0.25, 24.4, 3.92, 3.6, 28.8, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 7.2, 24.4, 3.92, 10.30, 28.8, z_f1, 6, 2.4)
    # East Wing F1 around SCHODY-E stairwell (u=44.4..48.6, v=22.4..26.6)
    add_box_uv(bm, pf, 40.40, 0.25, 3.92, 51.45, 22.4, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 40.40, 26.6, 3.92, 51.45, 34.95, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 40.40, 22.4, 3.92, 44.4, 26.6, z_f1, 6, 2.4)
    add_box_uv(bm, pf, 48.6, 22.4, 3.92, 51.45, 26.6, z_f1, 6, 2.4)

    # First Floor Ceiling Slab (z=7.70..7.90m — leaving turret open up to turquoise dome!)
    add_box_uv(bm, pf, 0.25, 7.80, 7.68, 10.30, 34.90, 7.90, 1, 3.0)
    add_box_uv(bm, pf, 40.40, 0.25, 7.68, 51.45, 34.95, 7.90, 1, 3.0)
    add_box_uv(bm, pf, 9.90, 0.40, 7.68, 40.45, 12.10, 7.90, 1, 3.0)
    add_box_uv(bm, pf, 18.0, -1.55, 7.68, 22.0, 0.45, 7.90, 1, 2.5)

    # 2. THREE PHYSICALLY WALKABLE STAIRCASES + TURQUOISE GRAND DOME!
    # A) GRAND MARBLE STAIRCASE (SCHODY-G: u=18.2..23.2, v=11.0..15.65, page_44-45 photo 73-79!)
    # Marble-plastered interior walls lining turret (staircase_marble_wall, mat 31)
    add_box_uv(bm, pf, 18.18, 12.0, z_g, 18.30, 15.65, 8.6, 31, 2.5)
    add_box_uv(bm, pf, 23.10, 12.0, z_g, 23.22, 15.65, 8.6, 31, 2.5)
    n1 = 12
    dz1, dv1 = 1.90 / n1, 3.20 / n1
    for i in range(n1):
        zb = z_g + (i + 1) * dz1
        add_box_uv(bm, pf, 21.0, 11.1 + i * dv1, z_g, 23.10, 11.1 + (i + 1) * dv1 + 0.02, zb, 4, 1.4)
    add_box_uv(bm, pf, 18.25, 14.30, 2.00, 23.10, 15.65, z_g + 1.90, 4, 1.8)
    for i in range(n1):
        zb = z_g + 1.90 + (i + 1) * dz1
        v_front = 14.30 - (i + 1) * dv1
        add_box_uv(bm, pf, 18.30, v_front - 0.02, z_g + 1.85, 20.55, 14.30 - i * dv1, zb, 4, 1.4)
    # Marble balustrade + carved console pedestal & marble lion sculpture (page_44 photo 73!)
    add_box_uv(bm, pf, 20.55, 11.10, z_g, 21.00, 14.30, z_f1 + 0.96, 5, 1.4)
    add_box_uv(bm, pf, 20.44, 10.90, z_g, 21.12, 11.58, z_g + 1.38, 4, 1.0)
    add_cylinder_uv(bm, pf, 20.78, 11.24, 0.22, 0.18, z_g + 1.38, z_g + 1.82, 4, 10)  # Marble lion torso
    add_cylinder_uv(bm, pf, 20.78, 11.20, 0.14, 0.11, z_g + 1.82, z_g + 2.08, 4, 10)  # Lion head
    add_box_uv(bm, pf, 20.6, 10.90, z_f1, 23.3, 11.08, z_f1 + 1.00, 4, 1.2)
    add_box_uv(bm, pf, 23.15, 11.0, z_f1, 23.32, 12.2, z_f1 + 1.00, 4, 1.2)
    # REAL 3D CURVED TURQUOISE-AND-GOLD HALF-DOME CEILING OVER GRAND STAIRCASE (page_45 photo 76!)
    # Curved concave vault overhead from z=7.65 to z=9.15 mapped 0..1 with staircase_dome_turquoise.jpg!
    uv_l = bm.loops.layers.uv.verify()
    d_segs = 10
    d_grid = []
    for ix in range(d_segs + 1):
        fu = ix / d_segs
        tu = fu * 2.0 - 1.0
        row = []
        for iy in range(d_segs + 1):
            fv = iy / d_segs
            tv = fv * 2.0 - 1.0
            r2 = min(1.0, tu * tu * 0.72 + tv * tv * 0.72)
            z = 7.65 + 1.45 * math.sqrt(max(0.0, 1.0 - r2))
            row.append(bm.verts.new(pf.pt(18.20 + fu * 5.00, 11.10 + fv * 4.55, z)))
        d_grid.append(row)
    for ix in range(d_segs):
        for iy in range(d_segs):
            f = bm.faces.new([d_grid[ix][iy], d_grid[ix][iy + 1], d_grid[ix + 1][iy + 1], d_grid[ix + 1][iy]])
            f.material_index = 30
            f.smooth = True
            for loop, uv in zip(f.loops, [(ix / d_segs, iy / d_segs), (ix / d_segs, (iy + 1) / d_segs),
                                          ((ix + 1) / d_segs, (iy + 1) / d_segs), ((ix + 1) / d_segs, iy / d_segs)]):
                loop[uv_l].uv = uv
    add_chandelier(bm, pf, 20.65, 13.35, 8.95, 17, 18, radius=0.55, arms=8)

    # B) WEST WING WALKABLE STAIRCASE (SCHODY-W: u=3.6..7.2, v=24.4..28.8 — EXACT page_23/25 location!)
    for i in range(10):
        zb = z_g + (i + 1) * 0.19
        add_box_uv(bm, pf, 3.65, 24.5 + i * 0.29, z_g, 5.30, 24.5 + (i + 1) * 0.29, zb, 12, 1.4)
    add_box_uv(bm, pf, 3.65, 27.4, 2.0, 7.15, 28.75, z_g + 1.90, 12, 1.4)
    for i in range(10):
        zb = z_g + 1.90 + (i + 1) * 0.19
        add_box_uv(bm, pf, 5.50, 27.4 - (i + 1) * 0.29, z_g + 1.85, 7.15, 27.4 - i * 0.29, zb, 12, 1.4)
    add_box_uv(bm, pf, 5.30, 24.5, z_g, 5.50, 27.4, z_f1 + 0.96, 7, 1.2)
    add_box_uv(bm, pf, 3.60, 28.75, z_f1, 7.20, 28.90, z_f1 + 0.96, 7, 1.2)

    # C) EAST WING WALKABLE STAIRCASE (SCHODY-E: u=44.4..48.6, v=22.4..26.6 — EXACT page_23/25 location!)
    for i in range(10):
        zb = z_g + (i + 1) * 0.19
        add_box_uv(bm, pf, 44.45 + i * 0.29, 22.5, z_g, 44.45 + (i + 1) * 0.29, 24.4, zb, 12, 1.4)
    add_box_uv(bm, pf, 47.35, 22.5, 2.0, 48.55, 26.55, z_g + 1.90, 12, 1.4)
    for i in range(10):
        zb = z_g + 1.90 + (i + 1) * 0.19
        add_box_uv(bm, pf, 47.35 - (i + 1) * 0.29, 24.6, z_g + 1.85, 47.35 - i * 0.29, 26.55, zb, 12, 1.4)
    add_box_uv(bm, pf, 44.45, 24.4, z_g, 47.35, 24.6, z_f1 + 0.96, 7, 1.2)
    add_box_uv(bm, pf, 44.45, 26.55, z_f1, 48.60, 26.70, z_f1 + 0.96, 7, 1.2)

    # 3. EXACT 1:200 INTERIOR PARTITION WALLS & INTERACTIVE DOORS!
    def register_door(did, label, axis, coord, s_center, z_fl, width=1.36, height=2.50, double=False):
        s0, s1 = s_center - width * 0.5, s_center + width * 0.5
        if axis == "u":
            add_box_uv(bm, pf, s0 - 0.10, coord - 0.18, z_fl, s0 + 0.02, coord + 0.18, z_fl + height + 0.10, 7, 1.0)
            add_box_uv(bm, pf, s1 - 0.02, coord - 0.18, z_fl, s1 + 0.10, coord + 0.18, z_fl + height + 0.10, 7, 1.0)
            add_box_uv(bm, pf, s0 - 0.14, coord - 0.20, z_fl + height, s1 + 0.14, coord + 0.20, z_fl + height + 0.18, 7, 1.0)
            hinge = pf.pt(s0 + 0.03, coord, z_fl)
            yaw = pf.theta
        else:
            add_box_uv(bm, pf, coord - 0.18, s0 - 0.10, z_fl, coord + 0.18, s0 + 0.02, z_fl + height + 0.10, 7, 1.0)
            add_box_uv(bm, pf, coord - 0.18, s1 - 0.02, z_fl, coord + 0.18, s1 + 0.10, z_fl + height + 0.10, 7, 1.0)
            add_box_uv(bm, pf, coord - 0.20, s0 - 0.14, z_fl + height, coord + 0.20, s1 + 0.14, z_fl + height + 0.18, 7, 1.0)
            hinge = pf.pt(coord, s0 + 0.03, z_fl)
            yaw = pf.theta + math.pi * 0.5
        doors_meta.append({
            "id": did, "label": label,
            "hinge_world": [round(hinge.x, 3), round(hinge.y, 3), round(hinge.z, 3)],
            "yaw_rad": round(yaw, 4), "width_m": width, "height_m": height, "double": double,
        })

    # Exterior Entrance Doors (EXACT page_23 coordinates!)
    register_door("door_palace_main", "Wejście Główne do Pałacu (Portal)", "u", 12.15, 25.3, z_g, 2.20, 2.85, True)
    register_door("door_palace_garden", "Wyjście do Parku (Sień Ogrodowa)", "u", 0.30, 25.1, z_g, 2.10, 2.85, True)
    register_door("door_palace_west_yard", "Wejście Boczne — Skrzydło Zachodnie", "v", 10.35, 28.8, z_g, 1.50, 2.55, True)
    register_door("door_palace_east_yard", "Wejście Boczne — Skrzydło Wschodnie", "v", 40.40, 25.0, z_g, 1.50, 2.55, True)

    # --- GROUND FLOOR WALLS (EXACTLY MATCHING page_23.jpg!) ---
    # Central Corps Spine Wall (v=6.20, u=10.3..40.4)
    g_spine_ops = [
        (13.0, 14.4, z_g, z_g + 2.50),  # GAB-W0 <-> KOR-0W
        (18.6, 20.1, z_g, z_g + 2.55),  # GAB-DYR <-> KOR-0W
        (24.0, 26.2, z_g, z_g + 2.85),  # HALL-0 <-> OGROD-0 (grand open archway!)
        (30.2, 31.6, z_g, z_g + 2.55),  # DELFT <-> Sala 5
        (36.4, 37.8, z_g, z_g + 2.55),  # SAL-E0 <-> SEKR
    ]
    add_wall_with_openings(bm, pf, "u", 6.20, 0.34, 10.3, 40.4, z_g, 3.92, g_spine_ops, 0, 2.5)
    register_door("door_g_gab_w", "Gabinet Zachodni (Sufit Belkowy)", "u", 6.20, 13.7, z_g, 1.35, 2.45, False)
    register_door("door_g_gab_dyr", "Gabinet Dyrektora z Wykuszem", "u", 6.20, 19.35, z_g, 1.45, 2.50, True)
    register_door("door_g_s05_delft", "Sala 5 / Pokój Holenderski", "u", 6.20, 30.9, z_g, 1.35, 2.50, False)
    register_door("door_g_sekr_sal", "Sekretariat / Salon Wschodni", "u", 6.20, 37.1, z_g, 1.35, 2.50, False)

    # Central Corps North Tract Dividers (v=6.2..12.1): u=15.8 (WC/KOR-0W), u=22.4 (KOR-0W/HALL-0), u=28.2 (HALL-0/DELFT), u=33.6 (DELFT/SAL-E0)
    add_wall_with_openings(bm, pf, "v", 15.8, 0.28, 6.2, 12.1, z_g, 3.92, [(8.0, 9.3, z_g, z_g + 2.40)], 0, 2.5)
    register_door("door_g_wc", "Sanitariaty Parteru", "v", 15.8, 8.65, z_g, 1.25, 2.35, False)
    add_wall_with_openings(bm, pf, "v", 22.4, 0.32, 6.2, 12.1, z_g, 3.92, [(7.2, 9.4, z_g, z_g + 2.80)], 7, 2.0)  # Open oak arch to stairs/KOR-0W
    add_wall_with_openings(bm, pf, "v", 28.2, 0.32, 6.2, 12.1, z_g, 3.92, [(8.2, 9.8, z_g, z_g + 2.65)], 7, 2.0)
    register_door("door_g_delft", "Pokój Holenderski (Kafle z Delft)", "v", 28.2, 9.0, z_g, 1.55, 2.60, True)
    add_wall_with_openings(bm, pf, "v", 33.6, 0.30, 6.2, 12.1, z_g, 3.92, [(8.2, 9.7, z_g, z_g + 2.60)], 0, 2.5)
    register_door("door_g_sal_e0", "Salon Narożny ze Sztukaterią", "v", 33.6, 8.95, z_g, 1.45, 2.55, True)

    # Central Corps South Tract Dividers (v=0.4..6.2): u=10.3 (Tower/GAB-W0), u=16.5 (GAB-W0/GAB-DYR), u=23.0 (GAB-DYR/OGROD-0), u=26.8 (OGROD-0/5), u=34.4 (5/SEKR)
    add_wall_with_openings(bm, pf, "v", 10.3, 0.42, 0.4, 6.2, z_g, 3.92, [(2.3, 3.6, z_g, z_g + 2.40)], 0, 2.5)
    register_door("door_g_tower", "Przyziemie Wieży Neogotyckiej", "v", 10.3, 2.95, z_g, 1.25, 2.35, False)
    add_wall_with_openings(bm, pf, "v", 16.5, 0.28, 0.4, 6.2, z_g, 3.92, [(2.4, 3.8, z_g, z_g + 2.50)], 8, 2.0)
    register_door("door_g_gab_link", "Gabinet Dyrektora / Gabinet Zach.", "v", 16.5, 3.1, z_g, 1.35, 2.45, False)
    add_wall_with_openings(bm, pf, "v", 23.0, 0.30, 0.4, 6.2, z_g, 3.92, [(2.4, 3.8, z_g, z_g + 2.50)], 10, 2.2)
    register_door("door_g_ogrod_w", "Gabinet Dyrektora (od Sieni Ogrodowej)", "v", 23.0, 3.1, z_g, 1.35, 2.45, False)
    add_wall_with_openings(bm, pf, "v", 26.8, 0.30, 0.4, 6.2, z_g, 3.92, [(2.4, 3.8, z_g, z_g + 2.50)], 10, 2.2)
    register_door("door_g_s05", "Sala 5 (od Sieni Ogrodowej)", "v", 26.8, 3.1, z_g, 1.35, 2.45, False)
    add_wall_with_openings(bm, pf, "v", 34.4, 0.28, 0.4, 6.2, z_g, 3.92, [(2.4, 3.8, z_g, z_g + 2.50)], 0, 2.5)
    register_door("door_g_sekr", "Sekretariat Szkoły", "v", 34.4, 3.1, z_g, 1.35, 2.45, False)

    # Junction walls into West & East Wings Ground Floor (u=10.3 & u=40.4)
    add_wall_with_openings(bm, pf, "v", 10.3, 0.34, 6.2, 12.1, z_g, 3.92, [(8.0, 9.6, z_g, z_g + 2.65)], 0, 2.5)
    register_door("door_g_west_wing", "Skrzydło Zachodnie — Sala 7", "v", 10.3, 8.8, z_g, 1.50, 2.60, True)
    add_wall_with_openings(bm, pf, "v", 40.4, 0.36, 0.3, 12.1, z_g, 3.92,
                           [(2.5, 4.0, z_g, z_g + 2.55), (8.2, 9.9, z_g, z_g + 2.65)], 0, 2.5)
    register_door("door_g_bibl", "Biblioteka Szkolna", "v", 40.4, 3.25, z_g, 1.45, 2.50, True)
    register_door("door_g_komink", "Wielka Sala Kominkowa z Filarem", "v", 40.4, 9.05, z_g, 1.65, 2.60, True)

    # EAST WING GROUND FLOOR WALLS (EXACT page_23.jpg — NO FAKE CORRIDOR!)
    # v=6.4 (BIBL / KOMINK), v=16.6 (KOMINK / 12 & 13), v=22.2 (12 & 13 / SCHODY-E), v=27.6 (SCHODY-E / 14 & SKLEP-E)
    add_wall_with_openings(bm, pf, "u", 6.4, 0.34, 40.4, 51.4, z_g, 3.92, [(44.8, 46.6, z_g, z_g + 2.65)], 0, 2.5)
    register_door("door_g_bibl_komink", "Biblioteka / Sala Kominkowa", "u", 6.4, 45.7, z_g, 1.70, 2.60, True)
    add_wall_with_openings(bm, pf, "u", 16.6, 0.34, 40.4, 51.4, z_g, 3.92,
                           [(42.4, 43.8, z_g, z_g + 2.50), (47.8, 49.2, z_g, z_g + 2.50)], 0, 2.5)
    register_door("door_g_s12", "Sala 12", "u", 16.6, 43.1, z_g, 1.35, 2.45, False)
    register_door("door_g_s13", "Sala 13", "u", 16.6, 48.5, z_g, 1.35, 2.45, False)
    add_wall_with_openings(bm, pf, "v", 45.9, 0.28, 16.6, 22.2, z_g, 3.92, [(18.6, 20.0, z_g, z_g + 2.45)], 0, 2.5)
    add_wall_with_openings(bm, pf, "u", 22.2, 0.32, 40.4, 51.4, z_g, 3.92,
                           [(42.2, 43.8, z_g, z_g + 2.55), (48.8, 50.2, z_g, z_g + 2.50)], 0, 2.5)
    add_wall_with_openings(bm, pf, "u", 27.6, 0.34, 40.4, 51.4, z_g, 3.92,
                           [(42.2, 43.7, z_g, z_g + 2.50), (47.8, 49.2, z_g, z_g + 2.50)], 0, 2.5)
    register_door("door_g_s14", "Sala 14 (Sklepiona)", "u", 27.6, 42.95, z_g, 1.40, 2.45, False)
    register_door("door_g_sklep_e", "Komnata Sklepiona NE", "u", 27.6, 48.5, z_g, 1.35, 2.45, False)
    add_wall_with_openings(bm, pf, "v", 45.6, 0.30, 27.6, 34.9, z_g, 3.92, [(30.4, 31.8, z_g, z_g + 2.45)], 0, 2.5)

    # WEST WING GROUND FLOOR WALLS (EXACT page_23.jpg!)
    # v=15.6 (7 / KOR-W0), v=18.8 (KOR-W0 / SKLEP-W), v=24.2 (SKLEP-W / SCHODY-W), v=29.6 (SCHODY-W / 8)
    for vw, did, lbl in [(15.6, "door_g_kor_w0", "Sień Skrzydła Zach."), (18.8, "door_g_sklep_w", "Komnata Sklepiona Zach."),
                         (24.2, "door_g_schody_w", "Klatka Schodowa Zach."), (29.6, "door_g_s08", "Sala 8")]:
        add_wall_with_openings(bm, pf, "u", vw, 0.32, 0.25, 10.3, z_g, 3.92, [(7.2, 8.7, z_g, z_g + 2.55)], 0, 2.5)
        register_door(did, lbl, "u", vw, 7.95, z_g, 1.45, 2.50, False)

    # --- FIRST FLOOR WALLS (EXACTLY MATCHING page_25.jpg!) ---
    # Central Corps Spine Wall (v=6.20, u=10.3..40.4)
    f1_spine_ops = [
        (11.6, 13.0, z_f1, z_f1 + 2.50),  # Sala 16
        (19.6, 21.6, z_f1, z_f1 + 2.75),  # SALA HISTORYCZNA grand double oak doors!
        (29.4, 30.8, z_f1, z_f1 + 2.50),  # Sala 15
        (36.0, 37.4, z_f1, z_f1 + 2.50),  # Sala 17 (Chemia) <-> Sala 24
    ]
    add_wall_with_openings(bm, pf, "u", 6.20, 0.32, 10.3, 40.4, z_f1, 7.68, f1_spine_ops, 0, 2.5)
    register_door("door_f1_s16", "Sala 16", "u", 6.20, 12.3, z_f1, 1.35, 2.45, False)
    register_door("door_f1_hist", "Sala Historyczna (Salon Neorokokowy)", "u", 6.20, 20.6, z_f1, 1.90, 2.70, True)
    register_door("door_f1_s15", "Sala 15", "u", 6.20, 30.1, z_f1, 1.35, 2.45, False)
    register_door("door_f1_s17", "Sala 17 — Pracownia Chemiczna", "u", 6.20, 36.7, z_f1, 1.35, 2.45, False)

    # Central Corps First Floor Dividers: South (u=14.4, 26.8, 33.4) — doorway at u=26.8 shifted North (v=4.4..5.7) clear of marbled fireplace!
    add_wall_with_openings(bm, pf, "v", 14.4, 0.28, 0.35, 6.2, z_f1, 7.68, [(2.4, 3.8, z_f1, z_f1 + 2.55)], 0, 2.5)
    add_wall_with_openings(bm, pf, "v", 26.8, 0.28, 0.35, 6.2, z_f1, 7.68, [(4.3, 5.6, z_f1, z_f1 + 2.55)], 0, 2.5)
    add_wall_with_openings(bm, pf, "v", 33.4, 0.28, 0.35, 6.2, z_f1, 7.68, [(2.4, 3.8, z_f1, z_f1 + 2.50)], 0, 2.5)
    add_wall_with_openings(bm, pf, "v", 28.6, 0.28, 6.2, 12.1, z_f1, 7.68, [(8.3, 9.9, z_f1, z_f1 + 2.65)], 0, 2.5)
    register_door("door_f1_s18", "Sala 18", "v", 28.6, 9.1, z_f1, 1.55, 2.60, True)
    add_wall_with_openings(bm, pf, "v", 33.4, 0.28, 6.2, 12.1, z_f1, 7.68, [(8.3, 9.9, z_f1, z_f1 + 2.65)], 0, 2.5)
    register_door("door_f1_s24", "Sala 24 — Salon Sztukateryjny", "v", 33.4, 9.1, z_f1, 1.55, 2.60, True)
    # Junction passages into West & East Wings F1
    add_wall_with_openings(bm, pf, "v", 10.3, 0.30, 6.2, 12.1, z_f1, 7.68, [(8.0, 10.0, z_f1, z_f1 + 2.75)], 0, 2.5)
    add_wall_with_openings(bm, pf, "v", 40.4, 0.30, 0.35, 12.1, z_f1, 7.68,
                           [(2.5, 4.0, z_f1, z_f1 + 2.50), (8.2, 9.9, z_f1, z_f1 + 2.65)], 0, 2.5)
    register_door("door_f1_s23", "Sala 23", "v", 40.4, 3.25, z_f1, 1.40, 2.45, False)
    register_door("door_f1_inf", "Pracownia Informatyczna (INF)", "v", 40.4, 9.05, z_f1, 1.60, 2.60, True)

    # EAST WING FIRST FLOOR WALLS (EXACT page_25.jpg!)
    add_wall_with_openings(bm, pf, "u", 6.4, 0.28, 40.4, 51.4, z_f1, 7.68, [(44.8, 46.2, z_f1, z_f1 + 2.50)], 0, 2.5)
    add_wall_with_openings(bm, pf, "u", 13.5, 0.28, 40.4, 51.4, z_f1, 7.68, [(42.0, 43.8, z_f1, z_f1 + 2.65)], 0, 2.5)
    # Longitudinal East corridor wall at u=45.2 (v=13.5..22.0) separating SCHODY-E1 passage & Sala 25!
    add_wall_with_openings(bm, pf, "v", 45.2, 0.25, 13.5, 22.0, z_f1, 7.68, [(17.0, 18.4, z_f1, z_f1 + 2.50)], 0, 2.5)
    register_door("door_f1_s25", "Sala 25", "v", 45.2, 17.7, z_f1, 1.35, 2.45, False)
    add_wall_with_openings(bm, pf, "u", 22.0, 0.28, 45.2, 51.4, z_f1, 7.68, [], 0, 2.5)
    add_wall_with_openings(bm, pf, "u", 27.4, 0.30, 40.4, 51.4, z_f1, 7.68, [(42.2, 43.9, z_f1, z_f1 + 2.60)], 0, 2.5)
    register_door("door_f1_pn", "Pokój Nauczycielski (Sztukateria i Piece)", "u", 27.4, 43.05, z_f1, 1.60, 2.55, True)

    # WEST WING FIRST FLOOR WALLS (EXACT page_25.jpg!)
    for vw, did, lbl in [(13.6, "door_f1_s21", "Sala 21 — Diagnostyka Wet."),
                         (18.8, "door_f1_s22", "Sala 22 — Pracownia Językowa"),
                         (24.4, "door_f1_schody_w1", "Podest I Piętra (Zach.)"),
                         (29.8, "door_f1_s22a", "Sala 22a")]:
        add_wall_with_openings(bm, pf, "u", vw, 0.28, 0.25, 10.3, z_f1, 7.68, [(7.6, 9.0, z_f1, z_f1 + 2.55)], 0, 2.5)
        register_door(did, lbl, "u", vw, 8.3, z_f1, 1.35, 2.50, False)

    # 4. SIGNATURE MUSEUM-QUALITY HISTORIC ROOMS (WITH REAL PHOTOS & HIGH 3D DETAIL!)
    # A) SIEŃ GŁÓWNA / WIELKI HALL PARTERU (u=22.4..28.2, v=6.2..12.1 — page_39 photo 54-55!)
    add_box_uv(bm, pf, 22.56, 6.40, z_g, 22.64, 11.90, z_g + 2.75, 7, 1.6)
    add_box_uv(bm, pf, 27.98, 6.40, z_g, 28.06, 11.90, z_g + 2.75, 7, 1.6)
    for bu in [23.1, 24.3, 25.5, 26.7, 27.7]:
        add_box_uv(bm, pf, bu - 0.14, 6.32, 3.60, bu + 0.14, 11.95, 3.92, 7, 1.4)
    add_box_uv(bm, pf, 22.55, 6.35, 3.86, 28.05, 11.95, 3.92, 8, 1.8)
    add_chandelier(bm, pf, 25.3, 9.15, 3.86, 17, 18, radius=0.52, arms=8)

    # B) POKÓJ HOLENDERSKI / JADALNIA Z KAFLAMI Z DELFT (u=28.2..33.6, v=6.2..12.1 — page_39 photo 56-57!)
    # REAL Rococo Stucco Ceiling fitted cleanly to room ceiling!
    add_quad_fit(bm, pf, (28.35, 6.35, 3.88), (28.35, 11.95, 3.88), (33.45, 11.95, 3.88), (33.45, 6.35, 3.88), 29)
    # Real Delft-panel walls + 3D wainscoting moldings
    add_box_uv(bm, pf, 28.36, 6.35, z_g, 28.44, 11.90, 3.86, 9, 2.2)
    add_box_uv(bm, pf, 33.36, 6.35, z_g, 33.44, 11.90, 3.86, 9, 2.2)
    add_box_uv(bm, pf, 28.40, 6.36, z_g, 33.40, 6.44, 3.86, 9, 2.2)
    # Corner Delft-tiled fireplace with dark firebox hearth + gilt beveled mirror (page_39 photo 57!)
    add_box_uv(bm, pf, 32.0, 6.44, z_g, 33.35, 7.42, z_g + 1.48, 10, 1.1)
    add_box_uv(bm, pf, 32.35, 6.65, z_g, 33.00, 7.46, z_g + 0.92, 19, 1.0)
    add_box_uv(bm, pf, 31.92, 6.44, z_g + 1.48, 33.38, 7.50, z_g + 1.62, 4, 1.0)
    add_box_uv(bm, pf, 32.22, 6.44, z_g + 1.66, 33.24, 6.56, z_g + 3.06, 17, 0.8)
    add_box_uv(bm, pf, 32.32, 6.52, z_g + 1.76, 33.14, 6.60, z_g + 2.96, 23, 1.0)
    # Banquet table + 4-legged wooden chairs + 2 ornate brass chandeliers!
    add_box_uv(bm, pf, 29.8, 7.8, z_g + 0.73, 32.6, 10.4, z_g + 0.80, 4, 1.5)
    for lx in (29.95, 32.45):
        for ly in (7.95, 10.25):
            add_box_uv(bm, pf, lx - 0.05, ly - 0.05, z_g, lx + 0.05, ly + 0.05, z_g + 0.73, 7, 1.0)
    for cy in (8.25, 9.10, 9.95):
        for cx, bdx in [(29.35, -0.20), (33.05, 0.20)]:
            add_box_uv(bm, pf, cx - 0.19, cy - 0.19, z_g + 0.44, cx + 0.19, cy + 0.19, z_g + 0.49, 13, 1.0)
            add_box_uv(bm, pf, cx + bdx - 0.03, cy - 0.19, z_g + 0.44, cx + bdx + 0.03, cy + 0.19, z_g + 0.94, 13, 1.0)
            for ldx in (-0.15, 0.15):
                for ldy in (-0.15, 0.15):
                    add_box_uv(bm, pf, cx + ldx - 0.02, cy + ldy - 0.02, z_g, cx + ldx + 0.02, cy + ldy + 0.02, z_g + 0.44, 7, 1.0)
    add_chandelier(bm, pf, 30.9, 8.2, 3.86, 17, 18, radius=0.40, arms=6)
    add_chandelier(bm, pf, 30.9, 10.1, 3.86, 17, 18, radius=0.40, arms=6)

    # C) WIELKA SALA KOMINKOWA Z FILAREM (East Wing u=40.4..51.4, v=6.4..16.6 — page_47 photo 88-89!)
    # Smooth white plastered ceiling directly beneath F1 structural slab (matching page_47 photo 88!)
    add_box_uv(bm, pf, 40.55, 6.55, 3.86, 51.25, 16.45, 3.92, 1, 3.0)
    # Central white square structural pillar with marble plinth & capital!
    add_box_uv(bm, pf, 45.35, 11.05, z_g, 46.35, 12.05, z_g + 0.28, 5, 1.0)
    add_box_uv(bm, pf, 45.45, 11.15, z_g + 0.28, 46.25, 11.95, 3.70, 1, 2.0)
    add_box_uv(bm, pf, 45.32, 11.02, 3.70, 46.38, 12.08, 3.88, 1, 1.0)
    # REAL Grand Stone/Brick Fireplace on West (courtyard) wall flanked by terracotta pilasters (clear of courtyard window at v=15.4!)
    add_box_uv(bm, pf, 40.58, 10.25, z_g, 41.32, 12.75, z_g + 2.35, 4, 1.2)
    add_quad_fit(bm, pf, (41.34, 12.68, z_g + 0.02), (41.34, 10.32, z_g + 0.02),
                 (41.34, 10.32, z_g + 2.30), (41.34, 12.68, z_g + 2.30), 33)  # REAL ballroom fireplace photo!
    add_box_uv(bm, pf, 40.55, 10.15, z_g + 2.35, 41.45, 12.85, z_g + 2.52, 4, 1.0)  # Mantel shelf
    # Terracotta red decorative pilaster bands framing fireplace & doorway cleanly (page_47 photo 88-89!)
    for pv in (7.4, 9.9, 13.1, 14.3):
        add_box_uv(bm, pf, 40.58, pv - 0.24, z_g, 40.70, pv + 0.24, 3.86, 35, 1.5)
    for chu, chv in [(43.2, 9.0), (48.6, 9.0), (43.2, 14.0), (48.6, 14.0)]:
        add_chandelier(bm, pf, chu, chv, 3.86, 17, 18, radius=0.46, arms=6)

    # D) GABINET DYREKTORA Z WYKUSZEM (u=16.5..23.0, v=0.4..6.2 + Erker — page_43 photo 64-67!)
    add_quad_fit(bm, pf, (16.65, 0.55, 3.88), (16.65, 6.02, 3.88), (22.85, 6.02, 3.88), (22.85, 0.55, 3.88), 29)
    add_box_uv(bm, pf, 16.66, 5.96, z_g, 22.82, 6.04, z_g + 2.55, 8, 1.8)
    add_box_uv(bm, pf, 16.66, 0.55, z_g, 16.74, 6.02, z_g + 2.55, 8, 1.8)
    add_box_uv(bm, pf, 18.6, 2.2, z_g + 0.74, 21.0, 3.3, z_g + 0.82, 7, 1.2)
    add_box_uv(bm, pf, 18.65, 2.25, z_g, 19.25, 3.25, z_g + 0.74, 7, 1.2)
    add_box_uv(bm, pf, 20.35, 2.25, z_g, 20.95, 3.25, z_g + 0.74, 7, 1.2)
    add_chandelier(bm, pf, 19.8, 3.2, 3.86, 17, 18, radius=0.44, arms=6)

    # E) GABINET ZACHODNI (Beamed white timber ceiling, u=10.3..16.5, v=0.4..6.2 — page_43 photo 68-69!)
    for bu in [11.0 + i * 0.95 for i in range(6)]:
        add_box_uv(bm, pf, bu - 0.10, 0.55, 3.68, bu + 0.10, 6.02, 3.92, 1, 1.5)
    add_box_uv(bm, pf, 10.50, 5.96, z_g, 16.35, 6.04, z_g + 2.20, 7, 1.6)
    add_chandelier(bm, pf, 13.4, 3.3, 3.85, 17, 18, radius=0.38, arms=5)

    # F) SALA HISTORYCZNA (First Floor u=14.4..26.8, v=0.3..6.2 + South Erker — 4_sala_hostoryczna_03 & page_45 photo 80-81!)
    # REAL Neo-Rococo Stucco Ceiling framed by dark oak coffered beams!
    add_quad_fit(bm, pf, (14.6, 0.55, 7.64), (14.6, 6.02, 7.64), (26.6, 6.02, 7.64), (26.6, 0.55, 7.64), 29)
    for bu in [15.4 + i * 2.1 for i in range(6)]:
        add_box_uv(bm, pf, bu - 0.12, 0.52, 7.42, bu + 0.12, 6.06, 7.66, 7, 1.5)
    # Dark oak wainscoting (1.28m high) + REAL 15 POLISH MONARCH PORTRAITS GALLERY in carved oak wall frame!
    add_box_uv(bm, pf, 14.55, 5.96, z_f1, 19.55, 6.04, z_f1 + 1.28, 7, 1.6)
    add_box_uv(bm, pf, 21.65, 5.96, z_f1, 26.65, 6.04, z_f1 + 1.28, 7, 1.6)
    # Left & Right large perspective-rectified portrait gallery boards (15 real Polish Kings from 4_sala_hostoryczna_03!)
    for pu0, pu1 in [(14.95, 19.25), (22.05, 26.35)]:
        add_box_uv(bm, pf, pu0 - 0.08, 5.94, z_f1 + 1.38, pu1 + 0.08, 6.03, z_f1 + 3.22, 7, 1.0)
        add_quad_fit(bm, pf, (pu0, 5.92, z_f1 + 1.45), (pu1, 5.92, z_f1 + 1.45),
                     (pu1, 5.92, z_f1 + 3.15), (pu0, 5.92, z_f1 + 3.15), 24)
    # REAL Marbled Baroque Pseudo-Fireplace (page_45 photo 81!) on East wall of Sala Historyczna!
    add_box_uv(bm, pf, 25.95, 2.05, z_f1, 26.65, 3.85, z_f1 + 1.58, 4, 1.2)
    add_quad_fit(bm, pf, (25.93, 2.10, z_f1 + 0.02), (25.93, 3.80, z_f1 + 0.02),
                 (25.93, 3.80, z_f1 + 1.54), (25.93, 2.10, z_f1 + 1.54), 32)
    add_box_uv(bm, pf, 25.85, 1.98, z_f1 + 1.58, 26.68, 3.92, z_f1 + 1.72, 4, 1.0)
    # 3 Multi-arm brass chandeliers + seminar tables & wooden chairs!
    for chu in (17.0, 20.6, 24.2):
        add_chandelier(bm, pf, chu, 3.3, 7.64, 17, 18, radius=0.48, arms=6)
    for row_v in (2.0, 3.9):
        for tu in (16.8, 19.8, 22.8):
            add_box_uv(bm, pf, tu - 0.85, row_v - 0.38, z_f1 + 0.74, tu + 0.85, row_v + 0.38, z_f1 + 0.80, 7, 1.2)
            for lx in (tu - 0.78, tu + 0.78):
                for ly in (row_v - 0.32, row_v + 0.32):
                    add_box_uv(bm, pf, lx - 0.03, ly - 0.03, z_f1, lx + 0.03, ly + 0.03, z_f1 + 0.74, 7, 1.0)

    # G) REAL ROCOCO STUCCO CEILINGS in all remaining stucco rooms per page_23 & page_25!
    stucco_rooms = ["palac_g_salon_wsch", "palac_g_s05", "palac_g_sekretariat", "palac_g_biblioteka",
                    "palac_f1_s16", "palac_f1_s24", "palac_f1_nauczycielski"]
    for r in graph["rooms"]:
        if r["id"] in stucco_rooms and "local_uv_box" in r:
            u0, v0, u1, v1 = r["local_uv_box"]
            zc = 3.88 if r["floor"] == 0 else 7.64
            add_quad_fit(bm, pf, (u0 + 0.25, v0 + 0.25, zc), (u0 + 0.25, v1 - 0.25, zc),
                         (u1 - 0.25, v1 - 0.25, zc), (u1 - 0.25, v0 + 0.25, zc), 29)

    # H) REAL 3D CURVED GROIN / CROSS VAULTS in EVERY vaulted room per page_23!
    for r in graph["rooms"]:
        if r["building"] != "palac" or r.get("ceiling_type") != "cross_vault" or "local_uv_box" not in r:
            continue
        u0, v0, u1, v1 = r["local_uv_box"]
        zf = z_g if r["floor"] == 0 else z_f1
        add_cross_vault(bm, pf, u0 + 0.18, v0 + 0.18, u1 - 0.18, v1 - 0.18, zf + 2.55, zf + 3.55, 1, segs=6)

    # 5. HIGH-DETAIL CLASSROOM, LAB, STAFF ROOM (TILED STOVES!), LIBRARY & TRIM FURNISHING!
    def add_room_trim(u0, v0, u1, v1, zf):
        """3D oak baseboards & ceiling crown moldings around room perimeter."""
        # Baseboards (height 14cm, depth 4cm)
        add_box_uv(bm, pf, u0 + 0.20, v0 + 0.18, zf, u1 - 0.20, v0 + 0.23, zf + 0.14, 7, 1.5)
        add_box_uv(bm, pf, u0 + 0.20, v1 - 0.23, zf, u1 - 0.20, v1 - 0.18, zf + 0.14, 7, 1.5)
        # Crown molding
        zc = zf + 3.46
        add_box_uv(bm, pf, u0 + 0.20, v0 + 0.18, zc, u1 - 0.20, v0 + 0.26, zc + 0.10, 1, 2.0)
        add_box_uv(bm, pf, u0 + 0.20, v1 - 0.26, zc, u1 - 0.20, v1 - 0.18, zc + 0.10, 1, 2.0)

    def furnish_classroom(u0, v0, u1, v1, zf, preset, lime_accent=False):
        w, d = u1 - u0, v1 - v0
        if w < 3.4 or d < 3.4:
            return
        add_room_trim(u0, v0, u1, v1, zf)
        if lime_accent:
            add_box_uv(bm, pf, u0 + 0.22, v0 + 0.20, zf + 0.14, u1 - 0.22, v0 + 0.26, zf + 3.42, 2, 2.0)
        uc = 0.5 * (u0 + u1)
        # Chalkboard with wooden frame & chalk tray + 75" Interactive Screen
        add_box_uv(bm, pf, uc - 1.65, v0 + 0.24, zf + 1.02, uc + 0.25, v0 + 0.30, zf + 2.22, 14, 1.5)
        add_box_uv(bm, pf, uc - 1.68, v0 + 0.28, zf + 0.98, uc + 0.28, v0 + 0.38, zf + 1.04, 13, 1.0)  # Chalk tray
        add_box_uv(bm, pf, uc + 0.45, v0 + 0.24, zf + 1.08, uc + 1.75, v0 + 0.32, zf + 2.05, 15, 1.0)
        # Real educational wall chart on side wall
        add_quad_fit(bm, pf, (u0 + 0.26, v0 + 1.5, zf + 1.35), (u0 + 0.26, v0 + 3.4, zf + 1.35),
                     (u0 + 0.26, v0 + 3.4, zf + 2.40), (u0 + 0.26, v0 + 1.5, zf + 2.40), 37)
        # Ribbed cast-iron radiator under window wall
        add_radiator(bm, pf, "u", v1 - 0.32, uc, zf, 23, length=1.25)
        # Teacher desk
        add_box_uv(bm, pf, u0 + 0.85, v0 + 1.05, zf + 0.74, u0 + 2.25, v0 + 1.80, zf + 0.80, 13, 1.2)
        for lx in (u0 + 0.92, u0 + 2.18):
            add_box_uv(bm, pf, lx - 0.04, v0 + 1.12, zf, lx + 0.04, v0 + 1.74, zf + 0.74, 19, 1.0)
        # Student desks & 4-legged chairs
        cols = 2 if w >= 5.2 else 1
        rows = min(3, max(1, int((d - 2.6) / 1.50)))
        for ci in range(cols):
            dx = u0 + 0.95 + ci * ((w - 1.9) / max(1, cols)) + (0.55 if cols == 2 else (w - 3.0) * 0.5)
            for ri in range(rows):
                dy = v0 + 2.25 + ri * 1.42
                if dx + 1.32 > u1 - 0.45 or dy + 0.95 > v1 - 0.45:
                    continue
                add_box_uv(bm, pf, dx, dy, zf + 0.73, dx + 1.28, dy + 0.60, zf + 0.77, 13, 1.2)
                for lx in (dx + 0.06, dx + 1.22):
                    add_box_uv(bm, pf, lx - 0.025, dy + 0.06, zf, lx + 0.025, dy + 0.54, zf + 0.73, 19, 1.0)
                cmat = 20 if preset in ("classroom_computer", "classroom_language") else 22
                for ox_c in (0.28, 0.94):
                    add_box_uv(bm, pf, dx + ox_c - 0.18, dy + 0.66, zf + 0.43, dx + ox_c + 0.18, dy + 1.00, zf + 0.47, cmat, 1.0)
                    add_box_uv(bm, pf, dx + ox_c - 0.18, dy + 0.96, zf + 0.47, dx + ox_c + 0.18, dy + 1.02, zf + 0.84, cmat, 1.0)
                    for clx in (-0.15, 0.15):
                        for cly in (0.69, 0.97):
                            add_box_uv(bm, pf, dx + ox_c + clx - 0.015, dy + cly - 0.015, zf, dx + ox_c + clx + 0.015, dy + cly + 0.015, zf + 0.43, 19, 1.0)
                if preset in ("classroom_computer", "classroom_language"):
                    for ox_m in (0.30, 0.94):
                        add_box_uv(bm, pf, dx + ox_m - 0.21, dy + 0.12, zf + 0.77, dx + ox_m + 0.21, dy + 0.18, zf + 1.12, 15, 1.0)
        if preset == "classroom_chemistry":
            add_box_uv(bm, pf, u1 - 1.3, v0 + 0.8, zf, u1 - 0.3, v0 + 2.6, zf + 0.90, 1, 1.5)
            add_box_uv(bm, pf, u1 - 1.25, v0 + 0.85, zf + 0.90, u1 - 0.32, v0 + 2.55, zf + 2.25, 23, 1.2)
        elif preset == "classroom_vet":
            add_box_uv(bm, pf, u1 - 1.2, v0 + 1.0, zf, u1 - 0.35, v0 + 3.2, zf + 0.92, 23, 1.2)
            add_box_uv(bm, pf, u1 - 1.1, v0 + 1.4, zf + 0.92, u1 - 0.5, v0 + 2.6, zf + 1.38, 28, 1.0)
        add_chandelier(bm, pf, uc, v0 + d * 0.5, zf + 3.52, 17, 18, radius=0.40, arms=5)

    for r in graph["rooms"]:
        if r["building"] != "palac" or "local_uv_box" not in r or r["floor"] > 1:
            continue
        u0, v0, u1, v1 = r["local_uv_box"]
        zf = z_g if r["floor"] == 0 else z_f1
        preset = r["furniture_preset"]
        if preset.startswith("classroom_"):
            furnish_classroom(u0, v0, u1, v1, zf, preset, lime_accent=(r["wall_style"] == "plaster_lime"))
        elif preset == "library":
            add_room_trim(u0, v0, u1, v1, zf)
            for bi, bu in enumerate([u0 + 1.0, u0 + 3.0, u0 + 5.0, u0 + 7.0, u0 + 9.0]):
                if bu + 1.4 < u1 - 0.3:
                    add_box_uv(bm, pf, bu, v0 + 0.28, zf, bu + 1.35, v0 + 0.72, zf + 2.40, 7, 1.2)
                    for sz in (0.38, 0.84, 1.30, 1.76):
                        add_box_uv(bm, pf, bu + 0.08, v0 + 0.32, zf + sz, bu + 1.27, v0 + 0.68, zf + sz + 0.28, 25 + ((bi + int(sz * 3)) % 3), 1.0)
            add_box_uv(bm, pf, u0 + 3.0, v0 + 2.6, zf + 0.74, u0 + 7.5, v0 + 4.0, zf + 0.82, 13, 1.2)
            for chu in (u0 + 3.2, u0 + 7.6):
                add_chandelier(bm, pf, chu, v0 + 3.2, zf + 3.52, 17, 18, radius=0.42, arms=6)
        elif preset == "staff_room_stoves":
            # Pokój Nauczycielski (page_47 photo 90-91!): Stucco ceiling + TWO sculpted ceramic tiled stoves + conference table with legs!
            add_room_trim(u0, v0, u1, v1, zf)
            add_tiled_stove(bm, pf, u0 + 1.1, v0 + 1.1, zf, 36, 17, 19)
            add_tiled_stove(bm, pf, u1 - 1.1, v0 + 1.1, zf, 36, 17, 19)
            uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
            add_box_uv(bm, pf, uc - 2.6, vc - 0.9, zf + 0.74, uc + 2.6, vc + 0.9, zf + 0.81, 8, 1.2)
            for lx in (uc - 2.45, uc, uc + 2.45):
                for ly in (vc - 0.78, vc + 0.78):
                    add_box_uv(bm, pf, lx - 0.05, ly - 0.05, zf, lx + 0.05, ly + 0.05, zf + 0.74, 7, 1.0)
            for chu in (uc - 2.2, uc + 2.2):
                add_chandelier(bm, pf, chu, vc, zf + 3.50, 17, 18, radius=0.44, arms=6)
        elif preset in ("corridor_school", "grand_hall_f1"):
            add_room_trim(u0, v0, u1, v1, zf)
            uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
            span = max(u1 - u0, v1 - v0)
            n_l = max(2, int(span / 5.2))
            for li in range(n_l):
                t = (li + 0.5) / n_l
                lu = u0 + (u1 - u0) * t if (u1 - u0) >= (v1 - v0) else uc
                lv = vc if (u1 - u0) >= (v1 - v0) else v0 + (v1 - v0) * t
                add_chandelier(bm, pf, lu, lv, zf + 3.52, 17, 18, radius=0.40, arms=6)
            add_box_uv(bm, pf, u0 + 0.25, v0 + 0.45, zf + 1.10, u0 + 0.45, v0 + 1.05, zf + 1.75, 21, 1.0)
        elif preset == "office_secretariat":
            add_room_trim(u0, v0, u1, v1, zf)
            uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
            add_box_uv(bm, pf, uc - 1.4, vc - 0.75, zf + 0.74, uc + 1.4, vc + 0.75, zf + 0.80, 8, 1.2)
            add_chandelier(bm, pf, uc, vc, zf + 3.50, 17, 18, radius=0.38, arms=5)
        elif preset == "restroom":
            for sx in (u0 + 1.2, u0 + 2.6, u0 + 4.0):
                add_box_uv(bm, pf, sx, v1 - 1.6, zf + 0.15, sx + 0.08, v1 - 0.15, zf + 2.15, 1, 1.0)
                add_box_uv(bm, pf, sx - 0.6, v0 + 0.25, zf + 0.80, sx - 0.1, v0 + 0.65, zf + 0.90, 1, 1.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Palace_Interiors_1to1")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Palace_Interiors_1to1", mesh)
    for m in mat_list:
        obj.data.materials.append(m)
    col.objects.link(obj)
    print(f"  [BLENDER] Built High-Detail 1:200 Palace_Interiors_1to1 ({len(mesh.polygons):,} faces, {len(doors_meta)} interactive doors)")
    return obj, doors_meta


def export_glb(filepath: Path):
    bpy.ops.export_scene.gltf(
        filepath=str(filepath),
        export_format="GLB",
        use_selection=False,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_image_quality=88,
        export_yup=True,
    )
    print(f"  [GLB] Exported {filepath.name} ({filepath.stat().st_size / 1e6:.2f} MB)")


def main():
    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    pf = PalaceFrame(graph["palace_transform"])

    clear_scene()
    mats = create_material_palette()
    col_ext = new_collection("Palace_Exterior")
    build_palace_exterior(pf, mats, col_ext)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "02_palace_exterior.blend"))
    export_glb(MODELS_OUT / "palace_exterior.glb")

    clear_scene()
    mats = create_material_palette()
    col_int = new_collection("Palace_Interiors")
    _, doors_meta = build_palace_interiors(pf, graph, mats, col_int)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "03_palace_interiors.blend"))
    export_glb(MODELS_OUT / "palace_interiors.glb")

    (MODELS_OUT / "palace_doors.json").write_text(json.dumps(doors_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[DONE] Phase 4A v2 Palace 1:1 exterior & interiors complete!")


if __name__ == "__main__":
    main()
