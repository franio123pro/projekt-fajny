"""
Faza 4A (V4 — Dokładne Ściany, Otwory, Schody i Sklepienia 1:1 z PLAN_V4_PALACE_WALLS.md):
Tworzy:
  - blender/02_palace_exterior.blend
  - blender/03_palace_interiors.blend
  - app/public/models/palace_exterior.glb
  - app/public/models/palace_interiors.glb
  - app/public/models/palace_doors.json
"""
import json
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from blender_materials import create_material_palette
from spec_loader import load_levels_spec, load_palace_plans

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


# --- Pure-Python 2D Polygon Helpers (no shapely inside Blender) ---
def poly_bbox(ring: list[list[float]]) -> tuple[float, float, float, float]:
    us = [p[0] for p in ring]
    vs = [p[1] for p in ring]
    return (min(us), min(vs), max(us), max(vs))


def point_in_poly_uv(u: float, v: float, ring: list[list[float]], bbox: tuple[float, float, float, float] | None = None) -> bool:
    if bbox is not None:
        if u < bbox[0] or u > bbox[2] or v < bbox[1] or v > bbox[3]:
            return False
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        ui, vi = ring[i][0], ring[i][1]
        uj, vj = ring[j][0], ring[j][1]
        if ((vi > v) != (vj > v)) and (u < (uj - ui) * (v - vi) / ((vj - vi) if abs(vj - vi) > 1e-12 else 1e-12) + ui):
            inside = not inside
        j = i
    return inside


def point_in_any_poly(u: float, v: float, polys: list[tuple[list[list[float]], tuple[float, float, float, float]]]) -> bool:
    for ring, bbox in polys:
        if point_in_poly_uv(u, v, ring, bbox):
            return True
    return False


def nearest_room_codes(u: float, v: float, rooms: list[dict], count: int = 2) -> list[str]:
    scored = []
    for r in rooms:
        ru, rv = r["spawn_uv"]
        d = math.hypot(u - ru, v - rv)
        # Also check vertex proximity
        for pt in r["polygon_uv"]:
            dv = math.hypot(u - pt[0], v - pt[1])
            if dv < d:
                d = dv
        scored.append((d, r["code"]))
    scored.sort(key=lambda x: x[0])
    return [c for _, c in scored[:count]]


# --- 2D Curve -> Mesh -> Extrude -> Weld & Normals ---
def extrude_poly_2d_local(ring_uv: list[list[float]], holes_uv: list[list[list[float]]], z0: float, z1: float) -> bmesh.types.BMesh | None:
    """Extrude any 2D polygon with holes in local (u, v, z) space using Blender 5.3 Curve->Mesh, welded & normal-recalculated."""
    if len(ring_uv) < 3 or (z1 - z0) < 1e-4:
        return None
    curve_data = bpy.data.curves.new(name="__tmp_poly2d", type="CURVE")
    curve_data.dimensions = "2D"
    curve_data.fill_mode = "BOTH"
    curve_data.extrude = (z1 - z0) * 0.5

    def add_spline(pts):
        sp = curve_data.splines.new("POLY")
        if len(pts) > 1:
            sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p[0], p[1], 0.0, 1.0)
        sp.use_cyclic_u = True

    add_spline(ring_uv)
    for h in holes_uv:
        if len(h) >= 3:
            add_spline(h)

    obj = bpy.data.objects.new("__tmp_poly2d_obj", curve_data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (0.0, 0.0, 0.5 * (z0 + z1))
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")

    mesh_data = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh_data)
    # Apply object translation to local vertices
    dz = 0.5 * (z0 + z1)
    for v in bm.verts:
        v.co.z += dz
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    bpy.data.objects.remove(obj, do_unlink=True)
    if mesh_data.users == 0:
        bpy.data.meshes.remove(mesh_data)
    return bm


def extract_classified_faces(
    bm_local: bmesh.types.BMesh,
    pf: PalaceFrame,
    classify_fn,
    ext_faces: list,
    int_faces: list,
    mat_ext: int = 0,
    mat_int: int = 0,
    uv_tile: float = 2.5,
):
    """Classify every face of a local (u, v, z) bmesh into exterior or interior world-space face records."""
    bm_local.faces.ensure_lookup_table()
    bm_local.normal_update()
    for f in bm_local.faces:
        if len(f.verts) < 3:
            continue
        target_name = classify_fn(f)
        pts_uvz = [(v.co.x, v.co.y, v.co.z) for v in f.verts]
        pts_w = [pf.pt(u, v, z) for (u, v, z) in pts_uvz]
        n = f.normal
        if abs(n.z) >= 0.5:
            uvs = [(u / uv_tile, v / uv_tile) for (u, v, z) in pts_uvz]
        elif abs(n.x) >= abs(n.y):
            uvs = [(v / uv_tile, z / uv_tile) for (u, v, z) in pts_uvz]
        else:
            uvs = [(u / uv_tile, z / uv_tile) for (u, v, z) in pts_uvz]

        if target_name == "ext":
            ext_faces.append((pts_w, uvs, mat_ext))
        else:
            int_faces.append((pts_w, uvs, mat_int))


def write_face_records_to_bm(bm: bmesh.types.BMesh, face_records: list):
    uv_layer = bm.loops.layers.uv.verify()
    for pts_w, uvs, mat_idx in face_records:
        vs = [bm.verts.new(p) for p in pts_w]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            continue
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv


def append_local_bm_to_world_bm(bm_local: bmesh.types.BMesh, bm_world: bmesh.types.BMesh, pf: PalaceFrame,
                                mat_idx: int = 0, uv_tile: float = 2.5, bottom_mat_idx: int | None = None):
    uv_layer = bm_world.loops.layers.uv.verify()
    bm_local.normal_update()
    v_map = {}
    for v in bm_local.verts:
        v_map[v.index] = bm_world.verts.new(pf.pt(v.co.x, v.co.y, v.co.z))
    for f in bm_local.faces:
        if len(f.verts) < 3:
            continue
        try:
            nf = bm_world.faces.new([v_map[v.index] for v in f.verts])
        except ValueError:
            continue
        n = f.normal
        nf.material_index = bottom_mat_idx if (bottom_mat_idx is not None and n.z < -0.5) else mat_idx
        for loop, v in zip(nf.loops, f.verts):
            u, vv, z = v.co.x, v.co.y, v.co.z
            if abs(n.z) >= 0.5:
                loop[uv_layer].uv = (u / uv_tile, vv / uv_tile)
            elif abs(n.x) >= abs(n.y):
                loop[uv_layer].uv = (vv / uv_tile, z / uv_tile)
            else:
                loop[uv_layer].uv = (u / uv_tile, z / uv_tile)


# --- Standard Geometric Primitives ---
def add_box_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, u0, v0, z0, u1, v1, z1, mat_idx=0, uv_tile=2.0, fit_uv=False):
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
        ((0, 3, 2, 1), (ub - ua, vb - va)),
        ((4, 5, 6, 7), (ub - ua, vb - va)),
        ((0, 1, 5, 4), (ub - ua, zb - za)),
        ((2, 3, 7, 6), (ub - ua, zb - za)),
        ((1, 2, 6, 5), (vb - va, zb - za)),
        ((3, 0, 4, 7), (vb - va, zb - za)),
    ]
    uv_layer = bm.loops.layers.uv.verify()
    for idxs, (w, h) in faces_spec:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        su, sv = (1.0, 1.0) if fit_uv else (w / uv_tile, h / uv_tile)
        for loop, uv in zip(f.loops, [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]):
            loop[uv_layer].uv = uv


def add_quad_fit(bm: bmesh.types.BMesh, pf: PalaceFrame, p00, p10, p11, p01, mat_idx=0):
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


def add_beveled_box_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, u0, v0, z0, u1, v1, z1, inset=0.03, mat_idx=0, uv_tile=1.5):
    """Frustum/beveled box tapering inward at top by `inset` (great for plinth caps, sills, coping stones)."""
    if abs(u1 - u0) < 1e-4 or abs(v1 - v0) < 1e-4 or abs(z1 - z0) < 1e-4:
        return
    ua, ub = min(u0, u1), max(u0, u1)
    va, vb = min(v0, v1), max(v0, v1)
    za, zb = min(z0, z1), max(z0, z1)
    ins_u = min(inset, (ub - ua) * 0.35)
    ins_v = min(inset, (vb - va) * 0.35)
    corners = [
        pf.pt(ua, va, za), pf.pt(ub, va, za), pf.pt(ub, vb, za), pf.pt(ua, vb, za),
        pf.pt(ua + ins_u, va + ins_v, zb), pf.pt(ub - ins_u, va + ins_v, zb),
        pf.pt(ub - ins_u, vb - ins_v, zb), pf.pt(ua + ins_u, vb - ins_v, zb),
    ]
    vs = [bm.verts.new(c) for c in corners]
    faces_spec = [
        ((0, 3, 2, 1), (ub - ua, vb - va)),
        ((4, 5, 6, 7), (ub - ua, vb - va)),
        ((0, 1, 5, 4), (ub - ua, zb - za)),
        ((2, 3, 7, 6), (ub - ua, zb - za)),
        ((1, 2, 6, 5), (vb - va, zb - za)),
        ((3, 0, 4, 7), (vb - va, zb - za)),
    ]
    uv_layer = bm.loops.layers.uv.verify()
    for idxs, (w, h) in faces_spec:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        su, sv = w / uv_tile, h / uv_tile
        for loop, uv in zip(f.loops, [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]):
            loop[uv_layer].uv = uv


def add_disc_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, axis: str, coord: float, s_c: float, z_c: float,
                rx: float, rz: float, mat_idx: int = 0, segs: int = 24, outward_sign: float = 1.0, fit_uv: bool = True):
    """Flat elliptical/circular disc on a vertical wall plane (axis='u' -> normal along v; axis='v' -> normal along u)."""
    uv_layer = bm.loops.layers.uv.verify()
    pts = []
    uvs = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ds, dz = rx * ca, rz * sa
        if axis == "u":
            # Looking from +v toward -v, +u is to the left; flip x UV when outward_sign > 0 so clock reads left-to-right!
            pts.append(bm.verts.new(pf.pt(s_c + ds, coord, z_c + dz)))
            u_uv = 0.5 - 0.5 * ca * (1.0 if outward_sign > 0 else -1.0)
        else:
            pts.append(bm.verts.new(pf.pt(coord, s_c + ds, z_c + dz)))
            u_uv = 0.5 + 0.5 * ca * (1.0 if outward_sign > 0 else -1.0)
        v_uv = 0.5 + 0.5 * sa
        uvs.append((u_uv, v_uv) if fit_uv else (ds / 1.5, dz / 1.5))
    if (axis == "u" and outward_sign > 0) or (axis == "v" and outward_sign < 0):
        pts.reverse()
        uvs.reverse()
    f = bm.faces.new(pts)
    f.material_index = mat_idx
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv


def add_ring_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, axis: str, c0: float, c1: float, s_c: float, z_c: float,
                r_in_x: float, r_in_z: float, r_out_x: float, r_out_z: float, mat_idx: int = 0, segs: int = 24, uv_tile: float = 1.5):
    """3D extruded elliptical/circular ring/bezel between coord c0 and c1."""
    uv_layer = bm.loops.layers.uv.verify()
    ca0, ca1 = min(c0, c1), max(c0, c1)
    def mk_pt(c, s, z):
        return pf.pt(s, c, z) if axis == "u" else pf.pt(c, s, z)
    in0, in1, out0, out1 = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        cs, sn = math.cos(a), math.sin(a)
        in0.append(bm.verts.new(mk_pt(ca0, s_c + r_in_x * cs, z_c + r_in_z * sn)))
        in1.append(bm.verts.new(mk_pt(ca1, s_c + r_in_x * cs, z_c + r_in_z * sn)))
        out0.append(bm.verts.new(mk_pt(ca0, s_c + r_out_x * cs, z_c + r_out_z * sn)))
        out1.append(bm.verts.new(mk_pt(ca1, s_c + r_out_x * cs, z_c + r_out_z * sn)))
    dc = (ca1 - ca0) / uv_tile
    perim_step = (2.0 * math.pi * max(r_out_x, r_out_z) / segs) / uv_tile
    rw = max(r_out_x - r_in_x, r_out_z - r_in_z) / uv_tile
    for i in range(segs):
        j = (i + 1) % segs
        for quad, (su, sv) in [
            ([out0[i], out0[j], out1[j], out1[i]], (perim_step, dc)),
            ([in1[i], in1[j], in0[j], in0[i]], (perim_step, dc)),
            ([in0[i], in0[j], out0[j], out0[i]], (perim_step, rw)),
            ([out1[i], out1[j], in1[j], in1[i]], (perim_step, rw)),
        ]:
            f = bm.faces.new(quad)
            f.material_index = mat_idx
            for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                loop[uv_layer].uv = uv


def add_arch_band_uv(bm: bmesh.types.BMesh, pf: PalaceFrame, axis: str, c0: float, c1: float, s_c: float, z_spring: float,
                     r_in_x: float, r_in_z: float, r_out_x: float, r_out_z: float, mat_idx: int = 0,
                     segs: int = 12, a_start: float = 0.0, a_end: float = math.pi, uv_tile: float = 1.5):
    """3D extruded arched stone molding / archivolt from angle a_start to a_end."""
    uv_layer = bm.loops.layers.uv.verify()
    ca0, ca1 = min(c0, c1), max(c0, c1)
    def mk_pt(c, s, z):
        return pf.pt(s, c, z) if axis == "u" else pf.pt(c, s, z)
    in0, in1, out0, out1 = [], [], [], []
    for i in range(segs + 1):
        a = a_start + (a_end - a_start) * (i / segs)
        cs, sn = math.cos(a), math.sin(a)
        in0.append(bm.verts.new(mk_pt(ca0, s_c + r_in_x * cs, z_spring + r_in_z * sn)))
        in1.append(bm.verts.new(mk_pt(ca1, s_c + r_in_x * cs, z_spring + r_in_z * sn)))
        out0.append(bm.verts.new(mk_pt(ca0, s_c + r_out_x * cs, z_spring + r_out_z * sn)))
        out1.append(bm.verts.new(mk_pt(ca1, s_c + r_out_x * cs, z_spring + r_out_z * sn)))
    dc = (ca1 - ca0) / uv_tile
    seg_l = ((a_end - a_start) * max(r_out_x, r_out_z) / segs) / uv_tile
    rw = max(r_out_x - r_in_x, r_out_z - r_in_z) / uv_tile
    for i in range(segs):
        j = i + 1
        for quad, (su, sv) in [
            ([out0[i], out0[j], out1[j], out1[i]], (seg_l, dc)),
            ([in1[i], in1[j], in0[j], in0[i]], (seg_l, dc)),
            ([in0[i], in0[j], out0[j], out0[i]], (seg_l, rw)),
            ([out1[i], out1[j], in1[j], in1[i]], (seg_l, rw)),
        ]:
            f = bm.faces.new(quad)
            f.material_index = mat_idx
            for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                loop[uv_layer].uv = uv
    # End caps
    for quad in ([in0[0], out0[0], out1[0], in1[0]], [out0[-1], in0[-1], in1[-1], out1[-1]]):
        f = bm.faces.new(quad)
        f.material_index = mat_idx


def add_corner_quoins(bm, pf, u_c, v_c, z_bot, z_top, mat_sand, du=0.46, dv=0.46, proj=0.045, step=0.38):
    """Authentic subtle Silesian sandstone corner quoins (thin crisp relief, never bulky Lego blocks)."""
    z = z_bot
    idx = 0
    while z < z_top - 0.10:
        zh = min(step - 0.045, z_top - z)
        su = (du * 1.32 if idx % 2 == 0 else du * 0.78) + proj * 2.0
        sv = (dv * 0.78 if idx % 2 == 0 else dv * 1.32) + proj * 2.0
        add_box_uv(bm, pf, u_c - su * 0.5, v_c - sv * 0.5, z, u_c + su * 0.5, v_c + sv * 0.5, z + zh, mat_sand, 1.5)
        z += step
        idx += 1


def add_urn_finial(bm, pf, uc, vc, z_base, mat_sand, scale=1.0):
    """Classical sculpted sandstone ball/urn finial with square plinth, neck, and spherical/oval body."""
    s = scale
    add_box_uv(bm, pf, uc - 0.14 * s, vc - 0.14 * s, z_base, uc + 0.14 * s, vc + 0.14 * s, z_base + 0.10 * s, mat_sand, 1.5)
    add_cylinder_uv(bm, pf, uc, vc, 0.10 * s, 0.06 * s, z_base + 0.10 * s, z_base + 0.22 * s, mat_sand, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.06 * s, 0.13 * s, z_base + 0.22 * s, z_base + 0.36 * s, mat_sand, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.13 * s, 0.12 * s, z_base + 0.36 * s, z_base + 0.48 * s, mat_sand, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.12 * s, 0.05 * s, z_base + 0.48 * s, z_base + 0.60 * s, mat_sand, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.05 * s, 0.012 * s, z_base + 0.60 * s, z_base + 0.72 * s, mat_sand, 10)


def add_obelisk_finial(bm, pf, uc, vc, z_base, mat_sand, scale=1.0):
    """Slender Baroque stone obelisk finial (used on wing volute gables & dormers)."""
    s = scale
    add_box_uv(bm, pf, uc - 0.12 * s, vc - 0.12 * s, z_base, uc + 0.12 * s, vc + 0.12 * s, z_base + 0.14 * s, mat_sand, 1.5)
    add_beveled_box_uv(bm, pf, uc - 0.09 * s, vc - 0.09 * s, z_base + 0.14 * s, uc + 0.09 * s, vc + 0.09 * s, z_base + 0.82 * s, inset=0.065 * s, mat_idx=mat_sand, uv_tile=1.5)
    add_cylinder_uv(bm, pf, uc, vc, 0.045 * s, 0.01 * s, z_base + 0.80 * s, z_base + 0.94 * s, mat_sand, 10)


def add_baroque_window_v4(bm, pf, axis, outer_face, recess_coord, s_center, w, z_bot, z_top,
                          mat_frame, mat_glass, mat_sand, outward_sign=1.0, slim_tower=False):
    """Authentic Krzyżowice recessed window: slim crisp pale-sandstone sill & reveal trim, deep recessed dark-wood 6-pane casement & reflective glass."""
    s0, s1 = s_center - w * 0.5, s_center + w * 0.5
    ft = 0.055 if not slim_tower else 0.040
    rec = recess_coord
    if axis == "u":
        y_wall = outer_face - outward_sign * 0.02
        y_trim = outer_face + outward_sign * (0.032 if not slim_tower else 0.025)
        y_sill = outer_face + outward_sign * (0.095 if not slim_tower else 0.055)
        # Beveled pale sandstone sill
        add_box_uv(bm, pf, s0 - 0.09, min(y_wall, y_sill), z_bot - 0.085, s1 + 0.09, max(y_wall, y_sill), z_bot - 0.005, mat_sand, 1.5)
        if not slim_tower:
            # Subtle, clean stone reveal trim (5.5cm wide, projecting only 3.2cm — faithful to SM Krzyżowice pałac 2019.jpg!)
            add_box_uv(bm, pf, s0 - 0.065, min(y_wall, y_trim), z_bot - 0.01, s0 + 0.01, max(y_wall, y_trim), z_top + 0.065, mat_sand, 1.5)
            add_box_uv(bm, pf, s1 - 0.01, min(y_wall, y_trim), z_bot - 0.01, s1 + 0.065, max(y_wall, y_trim), z_top + 0.065, mat_sand, 1.5)
            add_box_uv(bm, pf, s0 - 0.075, min(y_wall, y_trim), z_top - 0.01, s1 + 0.075, max(y_wall, y_trim), z_top + 0.075, mat_sand, 1.5)
            # Subtle thin upper drip molding
            y_drip = outer_face + outward_sign * 0.055
            add_box_uv(bm, pf, s0 - 0.09, min(y_wall, y_drip), z_top + 0.065, s1 + 0.09, max(y_wall, y_drip), z_top + 0.105, mat_sand, 1.5)
        else:
            add_box_uv(bm, pf, s0 - 0.05, min(y_wall, y_trim), z_top, s1 + 0.05, max(y_wall, y_trim), z_top + 0.055, mat_sand, 1.5)
        # Recessed dark-wood outer frame + slender central mullion + horizontal muntins + glass
        add_box_uv(bm, pf, s0, rec - 0.038, z_bot, s1, rec + 0.038, z_bot + ft, mat_frame, 1.2)
        add_box_uv(bm, pf, s0, rec - 0.038, z_top - ft, s1, rec + 0.038, z_top, mat_frame, 1.2)
        add_box_uv(bm, pf, s0, rec - 0.038, z_bot, s0 + ft, rec + 0.038, z_top, mat_frame, 1.2)
        add_box_uv(bm, pf, s1 - ft, rec - 0.038, z_bot, s1, rec + 0.038, z_top, mat_frame, 1.2)
        if w >= 0.72:
            add_box_uv(bm, pf, s_center - 0.024, rec - 0.032, z_bot, s_center + 0.024, rec + 0.032, z_top, mat_frame, 1.2)
        for frac in (0.34, 0.68):
            zt = z_bot + (z_top - z_bot) * frac
            add_box_uv(bm, pf, s0 + ft * 0.5, rec - 0.020, zt - 0.016, s1 - ft * 0.5, rec + 0.020, zt + 0.016, mat_frame, 1.2)
        add_box_uv(bm, pf, s0 + ft * 0.8, rec - 0.008, z_bot + ft * 0.8, s1 - ft * 0.8, rec + 0.008, z_top - ft * 0.8, mat_glass, 2.0)
    else:
        x_wall = outer_face - outward_sign * 0.02
        x_trim = outer_face + outward_sign * (0.032 if not slim_tower else 0.025)
        x_sill = outer_face + outward_sign * (0.095 if not slim_tower else 0.055)
        add_box_uv(bm, pf, min(x_wall, x_sill), s0 - 0.09, z_bot - 0.085, max(x_wall, x_sill), s1 + 0.09, z_bot - 0.005, mat_sand, 1.5)
        if not slim_tower:
            add_box_uv(bm, pf, min(x_wall, x_trim), s0 - 0.065, z_bot - 0.01, max(x_wall, x_trim), s0 + 0.01, z_top + 0.065, mat_sand, 1.5)
            add_box_uv(bm, pf, min(x_wall, x_trim), s1 - 0.01, z_bot - 0.01, max(x_wall, x_trim), s1 + 0.065, z_top + 0.065, mat_sand, 1.5)
            add_box_uv(bm, pf, min(x_wall, x_trim), s0 - 0.075, z_top - 0.01, max(x_wall, x_trim), s1 + 0.075, z_top + 0.075, mat_sand, 1.5)
            x_drip = outer_face + outward_sign * 0.055
            add_box_uv(bm, pf, min(x_wall, x_drip), s0 - 0.09, z_top + 0.065, max(x_wall, x_drip), s1 + 0.09, z_top + 0.105, mat_sand, 1.5)
        else:
            add_box_uv(bm, pf, min(x_wall, x_trim), s0 - 0.05, z_top, max(x_wall, x_trim), s1 + 0.05, z_top + 0.055, mat_sand, 1.5)
        add_box_uv(bm, pf, rec - 0.038, s0, z_bot, rec + 0.038, s1, z_bot + ft, mat_frame, 1.2)
        add_box_uv(bm, pf, rec - 0.038, s0, z_top - ft, rec + 0.038, s1, z_top, mat_frame, 1.2)
        add_box_uv(bm, pf, rec - 0.038, s0, z_bot, rec + 0.038, s0 + ft, z_top, mat_frame, 1.2)
        add_box_uv(bm, pf, rec - 0.038, s1 - ft, z_bot, rec + 0.038, s1, z_top, mat_frame, 1.2)
        if w >= 0.72:
            add_box_uv(bm, pf, rec - 0.032, s_center - 0.024, z_bot, rec + 0.032, s_center + 0.024, z_top, mat_frame, 1.2)
        for frac in (0.34, 0.68):
            zt = z_bot + (z_top - z_bot) * frac
            add_box_uv(bm, pf, rec - 0.020, s0 + ft * 0.5, zt - 0.016, rec + 0.020, s1 - ft * 0.5, zt + 0.016, mat_frame, 1.2)
        add_box_uv(bm, pf, rec - 0.008, s0 + ft * 0.8, z_bot + ft * 0.8, rec + 0.008, s1 - ft * 0.8, z_top - ft * 0.8, mat_glass, 2.0)


def add_triple_renaissance_window(bm, pf, outer_face, recess_coord, u_center, w, z_bot, z_top,
                                  mat_frame, mat_glass, mat_sand, outward_sign=1.0):
    """Signature ornate triple Renaissance window on F1 left of courtyard entrance (F1-041):
    carved sandstone apron panel, 2 stone mullions (3 lights), pilasters, curved hood molding & keystone cartouche."""
    u0, u1 = u_center - w * 0.5, u_center + w * 0.5
    yw = outer_face - outward_sign * 0.02
    yp = outer_face + outward_sign * 0.09
    ys = outer_face + outward_sign * 0.14
    rec = recess_coord
    # Carved stone apron panel underneath sill with decorative relief blocks
    add_box_uv(bm, pf, u0 - 0.16, min(yw, yp), z_bot - 0.62, u1 + 0.16, max(yw, yp), z_bot - 0.10, mat_sand, 1.5)
    add_box_uv(bm, pf, u0 - 0.20, min(yw, ys), z_bot - 0.68, u1 + 0.20, max(yw, ys), z_bot - 0.58, mat_sand, 1.5)
    for k in range(5):
        bu = u0 - 0.04 + k * (w + 0.08) / 4.0
        add_box_uv(bm, pf, bu - 0.09, min(yw, ys), z_bot - 0.54, bu + 0.09, max(yw, ys), z_bot - 0.16, mat_sand, 1.5)
    # Projecting molded sandstone sill
    add_box_uv(bm, pf, u0 - 0.22, min(yw, ys + outward_sign * 0.03), z_bot - 0.10, u1 + 0.22, max(yw, ys + outward_sign * 0.03), z_bot + 0.01, mat_sand, 1.5)
    # Flanking sculpted stone jamb pilasters
    add_box_uv(bm, pf, u0 - 0.16, min(yw, yp), z_bot, u0 + 0.01, max(yw, yp), z_top + 0.06, mat_sand, 1.5)
    add_box_uv(bm, pf, u1 - 0.01, min(yw, yp), z_bot, u1 + 0.16, max(yw, yp), z_top + 0.06, mat_sand, 1.5)
    # Two slender stone mullions dividing into 3 tall lights (wider center)
    m_left = u_center - w * 0.18
    m_right = u_center + w * 0.18
    for mu in (m_left, m_right):
        add_box_uv(bm, pf, mu - 0.045, min(rec, yp - outward_sign * 0.02), z_bot, mu + 0.045, max(rec, yp - outward_sign * 0.02), z_top + 0.04, mat_sand, 1.5)
    # Slightly arched molded sandstone hood + sculpted keystone cartouche
    add_arch_band_uv(bm, pf, "u", min(yw, ys), max(yw, ys), u_center, z_top - 0.28,
                     w * 0.52, 0.30, w * 0.62, 0.42, mat_sand, segs=12, a_start=0.22 * math.pi, a_end=0.78 * math.pi, uv_tile=1.5)
    add_box_uv(bm, pf, u_center - 0.16, min(yw, ys + outward_sign * 0.05), z_top - 0.02,
               u_center + 0.16, max(yw, ys + outward_sign * 0.05), z_top + 0.28, mat_sand, 1.2)
    # Recessed dark-wood frames + muntins + reflective glass across all 3 lights
    ft = 0.045
    for la, lb in [(u0 + 0.01, m_left - 0.045), (m_left + 0.045, m_right - 0.045), (m_right + 0.045, u1 - 0.01)]:
        add_box_uv(bm, pf, la, rec - 0.035, z_bot, lb, rec + 0.035, z_bot + ft, mat_frame, 1.2)
        add_box_uv(bm, pf, la, rec - 0.035, z_top - ft, lb, rec + 0.035, z_top, mat_frame, 1.2)
        add_box_uv(bm, pf, la, rec - 0.035, z_bot, la + ft, rec + 0.035, z_top, mat_frame, 1.2)
        add_box_uv(bm, pf, lb - ft, rec - 0.035, z_bot, lb, rec + 0.035, z_top, mat_frame, 1.2)
        for frac in (0.35, 0.70):
            zt = z_bot + (z_top - z_bot) * frac
            add_box_uv(bm, pf, la + ft * 0.5, rec - 0.018, zt - 0.014, lb - ft * 0.5, rec + 0.018, zt + 0.014, mat_frame, 1.2)
        add_box_uv(bm, pf, la + ft * 0.8, rec - 0.008, z_bot + ft * 0.8, lb - ft * 0.8, rec + 0.008, z_top - ft * 0.8, mat_glass, 2.0)


def add_arched_staircase_window(bm, pf, outer_face, recess_coord, u_center, w, z_bot, z_top,
                                mat_frame, mat_glass, mat_sand, outward_sign=1.0):
    """Tall arched 3-light traceried staircase window on the courtyard polygonal turret (F1-045)."""
    u0, u1 = u_center - w * 0.5, u_center + w * 0.5
    yw = outer_face - outward_sign * 0.03
    yp = outer_face + outward_sign * 0.11
    ys = outer_face + outward_sign * 0.16
    rec = recess_coord
    z_spring = z_top - 0.52
    # Projecting molded sill with 3 corbel brackets
    add_box_uv(bm, pf, u0 - 0.18, min(yw, ys), z_bot - 0.12, u1 + 0.18, max(yw, ys), z_bot + 0.02, mat_sand, 1.5)
    for cu in (u0 - 0.04, u_center, u1 + 0.04):
        add_box_uv(bm, pf, cu - 0.09, min(yw, ys - outward_sign * 0.02), z_bot - 0.34, cu + 0.09, max(yw, ys - outward_sign * 0.02), z_bot - 0.12, mat_sand, 1.5)
    # Molded jambs
    add_box_uv(bm, pf, u0 - 0.14, min(yw, yp), z_bot, u0 + 0.02, max(yw, yp), z_spring + 0.06, mat_sand, 1.5)
    add_box_uv(bm, pf, u1 - 0.02, min(yw, yp), z_bot, u1 + 0.14, max(yw, yp), z_spring + 0.06, mat_sand, 1.5)
    # Semicircular/segmental stone archivolt + keystone
    add_arch_band_uv(bm, pf, "u", min(yw, ys), max(yw, ys), u_center, z_spring,
                     w * 0.48, 0.50, w * 0.62, 0.66, mat_sand, segs=16, uv_tile=1.5)
    add_box_uv(bm, pf, u_center - 0.14, min(yw, ys + outward_sign * 0.05), z_top - 0.06,
               u_center + 0.14, max(yw, ys + outward_sign * 0.05), z_top + 0.24, mat_sand, 1.2)
    # Two vertical stone mullions + horizontal stone transom bar
    m_left = u_center - w * 0.175
    m_right = u_center + w * 0.175
    z_transom = z_bot + (z_spring - z_bot) * 0.72
    for mu in (m_left, m_right):
        add_box_uv(bm, pf, mu - 0.055, min(rec, yp - outward_sign * 0.02), z_bot, mu + 0.055, max(rec, yp - outward_sign * 0.02), z_top - 0.08, mat_sand, 1.5)
    add_box_uv(bm, pf, u0, min(rec, yp - outward_sign * 0.02), z_transom - 0.05, u1, max(rec, yp - outward_sign * 0.02), z_transom + 0.05, mat_sand, 1.5)
    # Dark-wood inner frames + leaded muntins + stained glass
    ft = 0.045
    for la, lb in [(u0 + 0.02, m_left - 0.055), (m_left + 0.055, m_right - 0.055), (m_right + 0.055, u1 - 0.02)]:
        add_box_uv(bm, pf, la, rec - 0.032, z_bot, lb, rec + 0.032, z_bot + ft, mat_frame, 1.2)
        add_box_uv(bm, pf, la, rec - 0.032, z_bot, la + ft, rec + 0.032, z_top - 0.06, mat_frame, 1.2)
        add_box_uv(bm, pf, lb - ft, rec - 0.032, z_bot, lb, rec + 0.032, z_top - 0.06, mat_frame, 1.2)
        for frac in (0.25, 0.50, 0.85):
            zt = z_bot + (z_top - z_bot) * frac
            add_box_uv(bm, pf, la + ft * 0.5, rec - 0.018, zt - 0.015, lb - ft * 0.5, rec + 0.018, zt + 0.015, mat_frame, 1.2)
        add_box_uv(bm, pf, la + ft * 0.7, rec - 0.010, z_bot + ft, lb - ft * 0.7, rec + 0.010, z_top - 0.06, mat_glass, 2.0)


def add_gable_roof(bm, pf, u0, v0, u1, v1, z_eave, z_ridge, ridge_axis, mat_roof, mat_gable, mat_gutter, overhang=0.45):
    uv_layer = bm.loops.layers.uv.verify()
    ua, ub = u0 - overhang, u1 + overhang
    va, vb = v0 - overhang, v1 + overhang
    if ridge_axis == "u":
        vm = 0.5 * (v0 + v1)
        p_sw, p_se = bm.verts.new(pf.pt(ua, va, z_eave)), bm.verts.new(pf.pt(ub, va, z_eave))
        p_nw, p_ne = bm.verts.new(pf.pt(ua, vb, z_eave)), bm.verts.new(pf.pt(ub, vb, z_eave))
        p_rw, p_re = bm.verts.new(pf.pt(ua, vm, z_ridge)), bm.verts.new(pf.pt(ub, vm, z_ridge))
        slope_l = math.hypot(vm - va, z_ridge - z_eave) / 2.0
        span_l = (ub - ua) / 2.0
        for verts in [(p_sw, p_se, p_re, p_rw), (p_ne, p_nw, p_rw, p_re)]:
            f = bm.faces.new(verts)
            f.material_index = mat_roof
            for loop, uv in zip(f.loops, [(0, 0), (span_l, 0), (span_l, slope_l), (0, slope_l)]):
                loop[uv_layer].uv = uv
        for verts in [(p_nw, p_sw, p_rw), (p_se, p_ne, p_re)]:
            f = bm.faces.new(verts)
            f.material_index = mat_gable
        # Profiled ridge tiles (gąsiory)
        add_beveled_box_uv(bm, pf, ua, vm - 0.16, z_ridge - 0.06, ub, vm + 0.16, z_ridge + 0.13, inset=0.07, mat_idx=mat_gutter, uv_tile=1.5)
        # Continuous profiled zinc eaves gutters (rynny) + brackets
        for vy, sgn in [(va, -1.0), (vb, 1.0)]:
            add_box_uv(bm, pf, ua, vy + sgn * 0.02 - 0.07, z_eave - 0.11, ub, vy + sgn * 0.02 + 0.07, z_eave + 0.01, mat_gutter, 1.5)
            add_box_uv(bm, pf, ua, vy + sgn * 0.08 - 0.015, z_eave - 0.04, ub, vy + sgn * 0.08 + 0.015, z_eave + 0.02, mat_gutter, 1.5)
    else:
        um = 0.5 * (u0 + u1)
        p_sw, p_se = bm.verts.new(pf.pt(ua, va, z_eave)), bm.verts.new(pf.pt(ub, va, z_eave))
        p_nw, p_ne = bm.verts.new(pf.pt(ua, vb, z_eave)), bm.verts.new(pf.pt(ub, vb, z_eave))
        p_rs, p_rn = bm.verts.new(pf.pt(um, va, z_ridge)), bm.verts.new(pf.pt(um, vb, z_ridge))
        slope_l = math.hypot(um - ua, z_ridge - z_eave) / 2.0
        span_l = (vb - va) / 2.0
        for verts in [(p_nw, p_sw, p_rs, p_rn), (p_se, p_ne, p_rn, p_rs)]:
            f = bm.faces.new(verts)
            f.material_index = mat_roof
            for loop, uv in zip(f.loops, [(0, 0), (span_l, 0), (span_l, slope_l), (0, slope_l)]):
                loop[uv_layer].uv = uv
        for verts in [(p_sw, p_se, p_rs), (p_ne, p_nw, p_rn)]:
            f = bm.faces.new(verts)
            f.material_index = mat_gable
        add_beveled_box_uv(bm, pf, um - 0.16, va, z_ridge - 0.06, um + 0.16, vb, z_ridge + 0.13, inset=0.07, mat_idx=mat_gutter, uv_tile=1.5)
        for ux, sgn in [(ua, -1.0), (ub, 1.0)]:
            add_box_uv(bm, pf, ux + sgn * 0.02 - 0.07, va, z_eave - 0.11, ux + sgn * 0.02 + 0.07, vb, z_eave + 0.01, mat_gutter, 1.5)
            add_box_uv(bm, pf, ux + sgn * 0.08 - 0.015, va, z_eave - 0.04, ux + sgn * 0.08 + 0.015, vb, z_eave + 0.02, mat_gutter, 1.5)


def add_downspout(bm, pf, du, dv, z_eave, mat_gutter, elbow_du=0.0, elbow_dv=0.0):
    """Vertical zinc/copper downspout with swan-neck gutter elbow, splash shoe, and wall-mount brackets."""
    add_cylinder_uv(bm, pf, du, dv, 0.055, 0.055, 0.18, z_eave - 0.35, mat_gutter, 10, cap=False)
    # Swan-neck elbow up to gutter overhang
    add_box_uv(bm, pf, min(du, du + elbow_du) - 0.05, min(dv, dv + elbow_dv) - 0.05, z_eave - 0.38,
               max(du, du + elbow_du) + 0.05, max(dv, dv + elbow_dv) + 0.05, z_eave - 0.24, mat_gutter, 1.0)
    add_cylinder_uv(bm, pf, du + elbow_du, dv + elbow_dv, 0.065, 0.075, z_eave - 0.26, z_eave - 0.05, mat_gutter, 10)
    # Bottom splash shoe
    add_cylinder_uv(bm, pf, du, dv, 0.068, 0.058, 0.04, 0.20, mat_gutter, 10)
    # Wall mounting strap rings every 1.75m
    z = 1.20
    while z < z_eave - 0.6:
        add_cylinder_uv(bm, pf, du, dv, 0.072, 0.072, z - 0.025, z + 0.025, mat_gutter, 10)
        z += 1.75


def _add_tube_segment_uv(bm, pf, p0, p1, r0, r1, mat_idx, segs=6):
    """Slender tubular segment connecting two local (u, v, z) points p0 -> p1."""
    v0 = pf.pt(*p0)
    v1 = pf.pt(*p1)
    axis = v1 - v0
    length = axis.length
    if length < 1e-4:
        return
    z_ax = axis / length
    up = Vector((0.0, 0.0, 1.0)) if abs(z_ax.z) < 0.92 else Vector((1.0, 0.0, 0.0))
    x_ax = z_ax.cross(up).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    uv_l = bm.loops.layers.uv.verify()
    ring0, ring1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        d = x_ax * ca + y_ax * sa
        ring0.append(bm.verts.new(v0 + d * r0))
        ring1.append(bm.verts.new(v1 + d * r1))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
        f.material_index = mat_idx
        f.smooth = True
        for loop, uv in zip(f.loops, [(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, 1.0), (i / segs, 1.0)]):
            loop[uv_l].uv = uv


def add_faceted_bell_cupola(bm, pf, u_c, v_c, rx, ry, z_base, height, mat_slate, mat_copper, mat_iron, segs=8, with_drum=True):
    """Graceful concave faceted bell-shaped cupola (hełm dzwonowy) in dark roof_slate with flush subtle seam ribs & slender iron spire."""
    uv_l = bm.loops.layers.uv.verify()
    phase = math.pi / segs  # flat face facing cardinal N/S/E/W
    if with_drum:
        lower_prof = [
            (0.00, 1.04), (0.05, 1.00), (0.12, 0.91), (0.20, 0.80),
            (0.29, 0.69), (0.38, 0.60), (0.46, 0.54), (0.52, 0.52),
        ]
        upper_prof = [
            (0.60, 0.50), (0.68, 0.45), (0.76, 0.37), (0.84, 0.27),
            (0.91, 0.16), (0.97, 0.07), (1.00, 0.025),
        ]
    else:
        lower_prof = [
            (0.00, 1.04), (0.07, 0.97), (0.16, 0.86), (0.27, 0.72),
            (0.40, 0.58), (0.54, 0.45), (0.68, 0.32), (0.81, 0.20),
            (0.92, 0.10), (1.00, 0.025),
        ]
        upper_prof = []

    def build_tier(prof, mat_idx):
        rings = []
        for fz, sc in prof:
            z = z_base + height * fz
            rings.append([
                bm.verts.new(pf.pt(u_c + rx * sc * math.cos(2.0 * math.pi * i / segs + phase),
                                   v_c + ry * sc * math.sin(2.0 * math.pi * i / segs + phase), z))
                for i in range(segs)
            ])
        for r in range(len(rings) - 1):
            for i in range(segs):
                j = (i + 1) % segs
                f = bm.faces.new([rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]])
                f.material_index = mat_idx
                f.smooth = False  # crisp faceted slate planes
                w_seg = (2.0 * math.pi * max(rx, ry) * prof[r][1] / segs) / 2.0
                h_seg = (height * (prof[r + 1][0] - prof[r][0])) / 2.0
                for loop, uv in zip(f.loops, [(0, r * 0.25), (w_seg, r * 0.25), (w_seg, r * 0.25 + h_seg), (0, r * 0.25 + h_seg)]):
                    loop[uv_l].uv = uv
        # Subtle flush standing-seam ribs following exact corner ridge lines (zero jagged protruding boxes!)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs + phase
            ca, sa = math.cos(a), math.sin(a)
            for r in range(len(prof) - 1):
                p0 = (u_c + (rx * prof[r][1] + 0.012) * ca, v_c + (ry * prof[r][1] + 0.012) * sa, z_base + height * prof[r][0])
                p1 = (u_c + (rx * prof[r + 1][1] + 0.012) * ca, v_c + (ry * prof[r + 1][1] + 0.012) * sa, z_base + height * prof[r + 1][0])
                _add_tube_segment_uv(bm, pf, p0, p1, 0.020, 0.018, mat_iron, segs=5)

    build_tier(lower_prof, mat_slate)
    if with_drum:
        # Refined dark-slate/iron cornice collar & recessed octagonal lantern drum (no bright turquoise mushroom cap!)
        z_d0 = z_base + height * 0.51
        z_d1 = z_base + height * 0.61
        # Molded dark-iron cornice belt
        collar_lo = [(u_c + rx * 0.55 * math.cos(2.0 * math.pi * i / segs + phase),
                      v_c + ry * 0.55 * math.sin(2.0 * math.pi * i / segs + phase)) for i in range(segs)]
        collar_dr = [(u_c + rx * 0.49 * math.cos(2.0 * math.pi * i / segs + phase),
                      v_c + ry * 0.49 * math.sin(2.0 * math.pi * i / segs + phase)) for i in range(segs)]
        add_prism_uv(bm, pf, collar_lo, z_d0, z_d0 + 0.09, mat_iron, 1.5)
        add_prism_uv(bm, pf, collar_dr, z_d0 + 0.09, z_d1, mat_slate, 2.0)
        add_prism_uv(bm, pf, collar_lo, z_d1 - 0.06, z_d1 + 0.02, mat_iron, 1.5)
        build_tier(upper_prof, mat_slate)

    # Slender dark-iron orb & graceful finial needle spire
    z_top = z_base + height
    add_cylinder_uv(bm, pf, u_c, v_c, 0.13, 0.07, z_top - 0.06, z_top + 0.14, mat_iron, 12)
    add_cylinder_uv(bm, pf, u_c, v_c, 0.07, 0.14, z_top + 0.14, z_top + 0.28, mat_iron, 12)
    add_cylinder_uv(bm, pf, u_c, v_c, 0.14, 0.05, z_top + 0.28, z_top + 0.42, mat_iron, 12)
    add_cylinder_uv(bm, pf, u_c, v_c, 0.032, 0.010, z_top + 0.42, z_top + 1.55, mat_iron, 10)
    # Delicate wrought-iron decorative scroll ring on spire
    add_box_uv(bm, pf, u_c - 0.18, v_c - 0.014, z_top + 0.96, u_c + 0.18, v_c + 0.014, z_top + 0.99, mat_iron, 0.8)
    add_box_uv(bm, pf, u_c - 0.014, v_c - 0.18, z_top + 0.96, u_c + 0.014, v_c + 0.18, z_top + 0.99, mat_iron, 0.8)


def add_baroque_volute_gable(bm, pf, u_center, v_plane, width, z_base, height, mat_plaster, mat_sand, mat_frame, mat_glass):
    """Authentic Krzyżowice Baroque volute gable (matching 122259.jpg): smooth curved volutes, oval oculus windows, pilasters & obelisk finials."""
    slices = [
        (0.00, 0.07, 1.00), (0.07, 0.14, 0.96), (0.14, 0.21, 0.88), (0.21, 0.28, 0.78),
        (0.28, 0.36, 0.68), (0.36, 0.44, 0.63), (0.44, 0.52, 0.57), (0.52, 0.60, 0.50),
        (0.60, 0.68, 0.43), (0.68, 0.76, 0.37), (0.76, 0.84, 0.31), (0.84, 0.92, 0.23), (0.92, 1.00, 0.15),
    ]
    for f0, f1, wf in slices:
        hw = width * 0.5 * wf
        za, zb = z_base + height * f0, z_base + height * f1
        add_box_uv(bm, pf, u_center - hw, v_plane - 0.22, za, u_center + hw, v_plane + 0.22, zb, mat_plaster, 3.0)
        # Crisp thin sandstone volute coping trim along curved edges
        add_box_uv(bm, pf, u_center - hw - 0.13, v_plane - 0.28, za, u_center - hw + 0.04, v_plane + 0.28, zb + 0.04, mat_sand, 1.5)
        add_box_uv(bm, pf, u_center + hw - 0.04, v_plane - 0.28, za, u_center + hw + 0.13, v_plane + 0.28, zb + 0.04, mat_sand, 1.5)
    # Vertical pilasters & horizontal stringcourse bands
    for pu in (-width * 0.17, width * 0.17):
        add_box_uv(bm, pf, u_center + pu - 0.11, v_plane - 0.27, z_base, u_center + pu + 0.11, v_plane + 0.27, z_base + height * 0.68, mat_sand, 1.5)
    for fy, wf in [(0.34, 0.74), (0.68, 0.46), (1.00, 0.19)]:
        hw = width * 0.5 * wf
        zc = z_base + height * fy
        add_box_uv(bm, pf, u_center - hw - 0.12, v_plane - 0.32, zc - 0.08, u_center + hw + 0.12, v_plane + 0.32, zc + 0.08, mat_sand, 1.5)
        if fy < 0.95:
            for side in (-1.0, 1.0):
                add_obelisk_finial(bm, pf, u_center + side * (hw - 0.02), v_plane, zc + 0.08, mat_sand, scale=0.95)
    add_urn_finial(bm, pf, u_center, v_plane, z_base + height + 0.08, mat_sand, scale=1.15)
    # Oval oculus windows (wolie oczy) with elliptical stone frames, cross muntins & glass!
    for du, dz, rx, rz in [
        (-width * 0.26, height * 0.20, 0.58, 0.38),
        (width * 0.26, height * 0.20, 0.58, 0.38),
        (0.0, height * 0.52, 0.56, 0.36),
    ]:
        ou, oz = u_center + du, z_base + dz
        add_ring_uv(bm, pf, "u", v_plane - 0.30, v_plane + 0.30, ou, oz, rx - 0.10, rz - 0.09, rx, rz, mat_sand, segs=18, uv_tile=1.5)
        add_box_uv(bm, pf, ou - rx + 0.08, v_plane - 0.25, oz - 0.025, ou + rx - 0.08, v_plane + 0.25, oz + 0.025, mat_frame, 1.2)
        add_box_uv(bm, pf, ou - 0.025, v_plane - 0.25, oz - rz + 0.07, ou + 0.025, v_plane + 0.25, oz + rz - 0.07, mat_frame, 1.2)
        for sgn in (-1.0, 1.0):
            add_disc_uv(bm, pf, "u", v_plane + sgn * 0.24, ou, oz, rx - 0.10, rz - 0.09, mat_glass, segs=18, outward_sign=sgn, fit_uv=False)


def add_baroque_dormer(bm, pf, u_c, v_c, z_base, facing_dir, mat_ochre, mat_sand, mat_roof, mat_frame, mat_glass):
    """Authentic Krzyżowice Neo-Renaissance / Baroque dormer (lukarna):
    sloped slate cheeks & pitched roof, plastered gable face, recessed dark-wood multi-pane window,
    flanking scrolled sandstone volutes (spływy wolutowe), arched semicircular pediment with oculus & ball finials."""
    w, d, h = 2.05, 2.55, 2.25
    win_w, win_h = 0.94, 1.32
    win_z0 = z_base + 0.42
    win_z1 = win_z0 + win_h

    if facing_dir in ("N", "S"):
        sgn = 1.0 if facing_dir == "N" else -1.0
        vf = v_c
        vb = v_c - sgn * d
        v0, v1 = min(vf, vb), max(vf, vb)
        # 1. Dormer cheek box clad in dark slate (sides & back) + pitched slate roof above
        add_box_uv(bm, pf, u_c - w * 0.48, v0, z_base - 0.35, u_c + w * 0.48, v1 - (0.18 if sgn > 0 else 0.0), z_base + h, mat_roof, 2.0)
        # Pitched slate gable roof over dormer cheeks
        uv_l = bm.loops.layers.uv.verify()
        z_dridge = z_base + h + 0.72
        for side in (-1.0, 1.0):
            p0 = bm.verts.new(pf.pt(u_c + side * (w * 0.54), vf - sgn * 0.08, z_base + h - 0.04))
            p1 = bm.verts.new(pf.pt(u_c + side * (w * 0.54), vb - sgn * 0.25, z_base + h - 0.04))
            p2 = bm.verts.new(pf.pt(u_c, vb - sgn * 0.25, z_dridge))
            p3 = bm.verts.new(pf.pt(u_c, vf - sgn * 0.08, z_dridge))
            verts = [p0, p1, p2, p3] if (side * sgn < 0) else [p3, p2, p1, p0]
            f = bm.faces.new(verts)
            f.material_index = mat_roof
            for loop, uv in zip(f.loops, [(0, 0), (d / 2.0, 0), (d / 2.0, 0.7), (0, 0.7)]):
                loop[uv_l].uv = uv
        # 2. Plastered front gable wall (split cleanly around the RECESSED window reveal!)
        vw0, vw1 = min(vf - sgn * 0.22, vf), max(vf - sgn * 0.22, vf)
        # Below window, above window, left & right piers
        add_box_uv(bm, pf, u_c - w * 0.50, vw0, z_base - 0.25, u_c + w * 0.50, vw1, win_z0, mat_ochre, 2.5)
        add_box_uv(bm, pf, u_c - w * 0.50, vw0, win_z1, u_c + w * 0.50, vw1, z_base + h, mat_ochre, 2.5)
        add_box_uv(bm, pf, u_c - w * 0.50, vw0, win_z0, u_c - win_w * 0.5, vw1, win_z1, mat_ochre, 2.5)
        add_box_uv(bm, pf, u_c + win_w * 0.5, vw0, win_z0, u_c + w * 0.50, vw1, win_z1, mat_ochre, 2.5)
        # Base sandstone plinth apron
        add_box_uv(bm, pf, u_c - w * 0.56, min(vf - sgn * 0.20, vf + sgn * 0.06), z_base - 0.22,
                   u_c + w * 0.56, max(vf - sgn * 0.20, vf + sgn * 0.06), z_base + 0.08, mat_sand, 1.5)
        # 3. Recessed multi-pane dark-wood glazed window inside reveal
        v_rec = vf - sgn * 0.14
        add_baroque_window_v4(bm, pf, "u", vf, v_rec, u_c, win_w, win_z0, win_z1, mat_frame, mat_glass, mat_sand, outward_sign=sgn)
        # 4. Flanking scrolled sandstone volutes (spływy wolutowe) with curved S-profile + scroll coils!
        vol_steps = [
            (0.05, 0.22, 0.34), (0.22, 0.42, 0.28), (0.42, 0.62, 0.22),
            (0.62, 0.82, 0.16), (0.82, 0.98, 0.10),
        ]
        for side in (-1.0, 1.0):
            for f0, f1, off in vol_steps:
                za, zb = z_base + h * f0, z_base + h * f1
                ua = u_c + side * (w * 0.50)
                ub = u_c + side * (w * 0.50 + off)
                add_box_uv(bm, pf, min(ua, ub), min(vf - sgn * 0.16, vf + sgn * 0.08), za,
                           max(ua, ub), max(vf - sgn * 0.16, vf + sgn * 0.08), zb, mat_sand, 1.5)
            # Bottom & top spiral scroll coils
            add_ring_uv(bm, pf, "u", min(vf - sgn * 0.12, vf + sgn * 0.10), max(vf - sgn * 0.12, vf + sgn * 0.10),
                        u_c + side * (w * 0.50 + 0.22), z_base + 0.22, 0.05, 0.05, 0.19, 0.19, mat_sand, segs=12, uv_tile=1.5)
            add_ring_uv(bm, pf, "u", min(vf - sgn * 0.10, vf + sgn * 0.08), max(vf - sgn * 0.10, vf + sgn * 0.08),
                        u_c + side * (w * 0.50 + 0.10), z_base + h - 0.16, 0.03, 0.03, 0.12, 0.12, mat_sand, segs=10, uv_tile=1.5)
        # 5. Molded horizontal cornice + semicircular arched pediment + oculus medallion + finials!
        add_box_uv(bm, pf, u_c - w * 0.64, min(vf - sgn * 0.22, vf + sgn * 0.16), z_base + h,
                   u_c + w * 0.64, max(vf - sgn * 0.22, vf + sgn * 0.16), z_base + h + 0.15, mat_sand, 1.5)
        z_ped = z_base + h + 0.15
        ped_r = w * 0.34
        # Plastered semicircular tympanum backing
        add_disc_uv(bm, pf, "u", vf - sgn * 0.04, u_c, z_ped + 0.04, ped_r, ped_r, mat_ochre, segs=16, outward_sign=sgn, fit_uv=False)
        add_box_uv(bm, pf, u_c - ped_r, min(vf - sgn * 0.22, vf - sgn * 0.04), z_ped,
                   u_c + ped_r, max(vf - sgn * 0.22, vf - sgn * 0.04), z_ped + ped_r * 0.72, mat_ochre, 2.5)
        # Arched sandstone pediment molding
        add_arch_band_uv(bm, pf, "u", min(vf - sgn * 0.20, vf + sgn * 0.14), max(vf - sgn * 0.20, vf + sgn * 0.14),
                         u_c, z_ped, ped_r - 0.04, ped_r - 0.04, ped_r + 0.14, ped_r + 0.14, mat_sand, segs=14, uv_tile=1.5)
        # Central circular sandstone oculus/medallion ring in tympanum
        add_ring_uv(bm, pf, "u", min(vf - sgn * 0.04, vf + sgn * 0.10), max(vf - sgn * 0.04, vf + sgn * 0.10),
                    u_c, z_ped + ped_r * 0.44, 0.11, 0.11, 0.22, 0.22, mat_sand, segs=14, uv_tile=1.5)
        # Flanking side obelisk/ball finials + central crowning urn finial
        for side in (-1.0, 1.0):
            add_urn_finial(bm, pf, u_c + side * (w * 0.48), vf, z_ped, mat_sand, scale=0.45)
        add_urn_finial(bm, pf, u_c, vf, z_ped + ped_r + 0.12, mat_sand, scale=0.68)
    else:
        sgn = 1.0 if facing_dir == "E" else -1.0
        uf = u_c
        ub = u_c - sgn * d
        u0, u1 = min(uf, ub), max(uf, ub)
        add_box_uv(bm, pf, u0, v_c - w * 0.48, z_base - 0.35, u1 - (0.18 if sgn > 0 else 0.0), v_c + w * 0.48, z_base + h, mat_roof, 2.0)
        uv_l = bm.loops.layers.uv.verify()
        z_dridge = z_base + h + 0.72
        for side in (-1.0, 1.0):
            p0 = bm.verts.new(pf.pt(uf - sgn * 0.08, v_c + side * (w * 0.54), z_base + h - 0.04))
            p1 = bm.verts.new(pf.pt(ub - sgn * 0.25, v_c + side * (w * 0.54), z_base + h - 0.04))
            p2 = bm.verts.new(pf.pt(ub - sgn * 0.25, v_c, z_dridge))
            p3 = bm.verts.new(pf.pt(uf - sgn * 0.08, v_c, z_dridge))
            verts = [p0, p1, p2, p3] if (side * sgn > 0) else [p3, p2, p1, p0]
            f = bm.faces.new(verts)
            f.material_index = mat_roof
            for loop, uv in zip(f.loops, [(0, 0), (d / 2.0, 0), (d / 2.0, 0.7), (0, 0.7)]):
                loop[uv_l].uv = uv
        uw0, uw1 = min(uf - sgn * 0.22, uf), max(uf - sgn * 0.22, uf)
        add_box_uv(bm, pf, uw0, v_c - w * 0.50, z_base - 0.25, uw1, v_c + w * 0.50, win_z0, mat_ochre, 2.5)
        add_box_uv(bm, pf, uw0, v_c - w * 0.50, win_z1, uw1, v_c + w * 0.50, z_base + h, mat_ochre, 2.5)
        add_box_uv(bm, pf, uw0, v_c - w * 0.50, win_z0, uw1, v_c - win_w * 0.5, win_z1, mat_ochre, 2.5)
        add_box_uv(bm, pf, uw0, v_c + win_w * 0.5, win_z0, uw1, v_c + w * 0.50, win_z1, mat_ochre, 2.5)
        add_box_uv(bm, pf, min(uf - sgn * 0.20, uf + sgn * 0.06), v_c - w * 0.56, z_base - 0.22,
                   max(uf - sgn * 0.20, uf + sgn * 0.06), v_c + w * 0.56, z_base + 0.08, mat_sand, 1.5)
        u_rec = uf - sgn * 0.14
        add_baroque_window_v4(bm, pf, "v", uf, u_rec, v_c, win_w, win_z0, win_z1, mat_frame, mat_glass, mat_sand, outward_sign=sgn)
        vol_steps = [
            (0.05, 0.22, 0.34), (0.22, 0.42, 0.28), (0.42, 0.62, 0.22),
            (0.62, 0.82, 0.16), (0.82, 0.98, 0.10),
        ]
        for side in (-1.0, 1.0):
            for f0, f1, off in vol_steps:
                za, zb = z_base + h * f0, z_base + h * f1
                va = v_c + side * (w * 0.50)
                vb = v_c + side * (w * 0.50 + off)
                add_box_uv(bm, pf, min(uf - sgn * 0.16, uf + sgn * 0.08), min(va, vb), za,
                           max(uf - sgn * 0.16, uf + sgn * 0.08), max(va, vb), zb, mat_sand, 1.5)
            add_ring_uv(bm, pf, "v", min(uf - sgn * 0.12, uf + sgn * 0.10), max(uf - sgn * 0.12, uf + sgn * 0.10),
                        v_c + side * (w * 0.50 + 0.22), z_base + 0.22, 0.05, 0.05, 0.19, 0.19, mat_sand, segs=12, uv_tile=1.5)
        add_box_uv(bm, pf, min(uf - sgn * 0.22, uf + sgn * 0.16), v_c - w * 0.64, z_base + h,
                   max(uf - sgn * 0.22, uf + sgn * 0.16), v_c + w * 0.64, z_base + h + 0.15, mat_sand, 1.5)
        z_ped = z_base + h + 0.15
        ped_r = w * 0.34
        add_disc_uv(bm, pf, "v", uf - sgn * 0.04, v_c, z_ped + 0.04, ped_r, ped_r, mat_ochre, segs=16, outward_sign=sgn, fit_uv=False)
        add_box_uv(bm, pf, min(uf - sgn * 0.22, uf - sgn * 0.04), v_c - ped_r, z_ped,
                   max(uf - sgn * 0.22, uf - sgn * 0.04), v_c + ped_r, z_ped + ped_r * 0.72, mat_ochre, 2.5)
        add_arch_band_uv(bm, pf, "v", min(uf - sgn * 0.20, uf + sgn * 0.14), max(uf - sgn * 0.20, uf + sgn * 0.14),
                         v_c, z_ped, ped_r - 0.04, ped_r - 0.04, ped_r + 0.14, ped_r + 0.14, mat_sand, segs=14, uv_tile=1.5)
        add_ring_uv(bm, pf, "v", min(uf - sgn * 0.04, uf + sgn * 0.10), max(uf - sgn * 0.04, uf + sgn * 0.10),
                    v_c, z_ped + ped_r * 0.44, 0.11, 0.11, 0.22, 0.22, mat_sand, segs=14, uv_tile=1.5)
        for side in (-1.0, 1.0):
            add_urn_finial(bm, pf, uf, v_c + side * (w * 0.48), z_ped, mat_sand, scale=0.45)
        add_urn_finial(bm, pf, uf, v_c, z_ped + ped_r + 0.12, mat_sand, scale=0.68)


def add_eyebrow_dormer(bm, pf, u_c, v_c, z_base, facing_dir, mat_roof, mat_frame, mat_glass, mat_sand):
    """Authentic Krzyżowice eyebrow dormer ('wole oko') as seen on the right courtyard wing in SM Krzyżowice pałac 2019.jpg."""
    uv_l = bm.loops.layers.uv.verify()
    half_w = 1.65
    peak_h = 0.82
    depth = 1.85
    segs = 16
    sgn = 1.0 if facing_dir in ("N", "E") else -1.0
    is_ns = facing_dir in ("N", "S")

    def roof_pt(t_span, t_depth):
        # Smooth bell/cosine arch tapering seamlessly to 0 at edges and at back of roof slope
        arch = 0.5 * (1.0 + math.cos(math.pi * t_span))  # 1 at center, 0 at +-1
        dz = peak_h * arch * (1.0 - 0.55 * t_depth)
        s_off = t_span * half_w
        d_off = -sgn * t_depth * depth
        if is_ns:
            return pf.pt(u_c + s_off, v_c + d_off, z_base + dz + t_depth * 0.92)
        else:
            return pf.pt(u_c + d_off, v_c + s_off, z_base + dz + t_depth * 0.92)

    grid = []
    for idp in range(5):
        td = idp / 4.0
        row = []
        for isp in range(segs + 1):
            ts = -1.0 + 2.0 * (isp / segs)
            row.append(bm.verts.new(roof_pt(ts, td)))
        grid.append(row)
    for idp in range(4):
        for isp in range(segs):
            f = bm.faces.new([grid[idp][isp], grid[idp][isp + 1], grid[idp + 1][isp + 1], grid[idp + 1][isp]])
            f.material_index = mat_roof
            f.smooth = True
            for loop, uv in zip(f.loops, [(isp / segs * 1.6, idp / 4.0), ((isp + 1) / segs * 1.6, idp / 4.0),
                                          ((isp + 1) / segs * 1.6, (idp + 1) / 4.0), (isp / segs * 1.6, (idp + 1) / 4.0)]):
                loop[uv_l].uv = uv

    # Recessed crescent/semicircular dark-wood window + glass at front of eyebrow
    axis = "u" if is_ns else "v"
    front_c = (v_c if is_ns else u_c) - sgn * 0.16
    s_ctr = u_c if is_ns else v_c
    win_rx, win_rz = 0.72, 0.56
    # Arch frame
    add_arch_band_uv(bm, pf, axis, front_c - 0.06, front_c + 0.06, s_ctr, z_base + 0.04,
                     win_rx - 0.07, win_rz - 0.07, win_rx, win_rz, mat_frame, segs=12, uv_tile=1.2)
    # Bottom sill & central vertical mullion
    if is_ns:
        add_box_uv(bm, pf, s_ctr - win_rx, front_c - 0.06, z_base, s_ctr + win_rx, front_c + 0.10, z_base + 0.07, mat_sand, 1.5)
        add_box_uv(bm, pf, s_ctr - 0.025, front_c - 0.04, z_base + 0.06, s_ctr + 0.025, front_c + 0.04, z_base + win_rz, mat_frame, 1.2)
    else:
        add_box_uv(bm, pf, front_c - 0.06, s_ctr - win_rx, z_base, front_c + 0.10, s_ctr + win_rx, z_base + 0.07, mat_sand, 1.5)
        add_box_uv(bm, pf, front_c - 0.04, s_ctr - 0.025, z_base + 0.06, front_c + 0.04, s_ctr + 0.025, z_base + win_rz, mat_frame, 1.2)
    # Semicircular glass pane
    gl_pts = []
    for i in range(13):
        a = math.pi * i / 12.0
        ds = (win_rx - 0.06) * math.cos(a)
        dz = (win_rz - 0.06) * math.sin(a)
        gl_pts.append(bm.verts.new(pf.pt(s_ctr + ds, front_c, z_base + 0.06 + dz) if is_ns else pf.pt(front_c, s_ctr + ds, z_base + 0.06 + dz)))
    fg = bm.faces.new(gl_pts)
    fg.material_index = mat_glass


def add_wrought_iron_lantern(bm, pf, u_wall, v_wall, z_mount, dir_u, dir_v, mat_iron, mat_glass, mat_lamp):
    """Ornate wrought-iron hanging lantern on scrolled wall bracket (faithful to 122253.jpg)."""
    # Wall mounting backplate
    add_box_uv(bm, pf, u_wall - 0.04, v_wall - 0.04, z_mount - 0.36, u_wall + 0.04, v_wall + 0.04, z_mount + 0.42, mat_iron, 1.0)
    # Projecting top arm & curved scroll braces
    lu = u_wall + dir_u * 0.62
    lv = v_wall + dir_v * 0.62
    add_box_uv(bm, pf, min(u_wall, lu) - 0.02, min(v_wall, lv) - 0.02, z_mount + 0.30,
               max(u_wall, lu) + 0.02, max(v_wall, lv) + 0.02, z_mount + 0.35, mat_iron, 1.0)
    # Diagonal scroll strut
    for k in range(5):
        t = k / 4.0
        su = u_wall + dir_u * 0.52 * t
        sv = v_wall + dir_v * 0.52 * t
        sz = (z_mount - 0.18) + 0.48 * t + 0.06 * math.sin(math.pi * t)
        add_box_uv(bm, pf, su - 0.02, sv - 0.02, sz - 0.02, su + 0.02, sv + 0.02, sz + 0.02, mat_iron, 1.0)
    # Hanging chain & lantern crown
    add_cylinder_uv(bm, pf, lu, lv, 0.015, 0.015, z_mount + 0.06, z_mount + 0.32, mat_iron, 8)
    add_cylinder_uv(bm, pf, lu, lv, 0.20, 0.05, z_mount - 0.06, z_mount + 0.10, mat_iron, 6)
    # Tapered hexagonal glass lantern cage + 6 iron corner ribs + warm bulb
    add_cylinder_uv(bm, pf, lu, lv, 0.12, 0.18, z_mount - 0.48, z_mount - 0.06, mat_glass, 6)
    for i in range(6):
        a = 2.0 * math.pi * i / 6.0
        add_box_uv(bm, pf, lu + 0.16 * math.cos(a) - 0.014, lv + 0.16 * math.sin(a) - 0.014, z_mount - 0.50,
                   lu + 0.16 * math.cos(a) + 0.014, lv + 0.16 * math.sin(a) + 0.014, z_mount - 0.04, mat_iron, 1.0)
    add_cylinder_uv(bm, pf, lu, lv, 0.05, 0.13, z_mount - 0.58, z_mount - 0.48, mat_iron, 6)
    add_cylinder_uv(bm, pf, lu, lv, 0.055, 0.055, z_mount - 0.34, z_mount - 0.18, mat_lamp, 8)


def add_corbelled_chimney(bm, pf, cu, cv, z_bot, z_top, mat_brick, mat_sand):
    """Authentic Krzyżowice red-brick chimney: recessed shaft panels, stepped corbelled crown, crenellated corner pinnacles & flue pots."""
    w, d = 0.62, 0.46
    # Main brick shaft
    add_box_uv(bm, pf, cu - w, cv - d, z_bot, cu + w, cv + d, z_top - 0.32, mat_brick, 1.6)
    # Corner brick pilasters creating subtle recessed shaft panels
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_box_uv(bm, pf, cu + sx * (w - 0.08) - 0.09, cv + sy * (d - 0.08) - 0.09, z_bot + 0.5,
                       cu + sx * (w - 0.08) + 0.09, cv + sy * (d - 0.08) + 0.09, z_top - 0.32, mat_brick, 1.6)
    # 3-tier stepped corbelled brick cornice crown
    add_box_uv(bm, pf, cu - w - 0.06, cv - d - 0.06, z_top - 0.32, cu + w + 0.06, cv + d + 0.06, z_top - 0.20, mat_brick, 1.6)
    add_box_uv(bm, pf, cu - w - 0.12, cv - d - 0.12, z_top - 0.20, cu + w + 0.12, cv + d + 0.12, z_top - 0.06, mat_brick, 1.6)
    add_box_uv(bm, pf, cu - w - 0.15, cv - d - 0.15, z_top - 0.06, cu + w + 0.15, cv + d + 0.15, z_top + 0.06, mat_sand, 1.5)
    # Crenellated brick corner pinnacles (matching 122254.jpg!)
    for dx in (-w + 0.02, 0.0, w - 0.02):
        for dy in (-d + 0.02, d - 0.02):
            add_box_uv(bm, pf, cu + dx - 0.11, cv + dy - 0.09, z_top + 0.06, cu + dx + 0.11, cv + dy + 0.09, z_top + 0.34, mat_brick, 1.6)
            add_box_uv(bm, pf, cu + dx - 0.12, cv + dy - 0.10, z_top + 0.34, cu + dx + 0.12, cv + dy + 0.10, z_top + 0.39, mat_sand, 1.5)
    # Clay chimney pots on top
    for px in (-0.28, 0.28):
        add_cylinder_uv(bm, pf, cu + px, cv, 0.11, 0.09, z_top + 0.06, z_top + 0.44, mat_brick, 10)


def build_masonry_and_openings(pf: PalaceFrame, plans: dict[int, dict]):
    """
    Extrude all V4 wall_polygons, partition_polygons, cubicle_polygons and opening sill/lintel fills
    using Curve->Mesh->Extrude + remove_doubles + recalc_normals, and split faces cleanly into
    exterior and interior lists using the 0.10 m room-containment normal test.
    """
    ext_faces = []
    int_faces = []

    levels = plans[0]["levels_z"]
    z_base = -0.60
    z_g = float(levels["z_floor_0"]["value"])      # 0.35
    z_ceil_0 = float(levels["z_ceiling_0"]["value"])  # 3.25
    z_f1 = float(levels["z_floor_1"]["value"])      # 3.50
    z_ceil_1 = float(levels["z_ceiling_1"]["value"])  # 6.90
    z_eave = float(levels["z_eave"]["value"])       # 7.12

    for floor in (0, 1):
        plan = plans[floor]
        room_polys = [(r["polygon_uv"], poly_bbox(r["polygon_uv"])) for r in plan["rooms"]]
        int_gap_polys = [
            (o["gap_polygon_uv"], poly_bbox(o["gap_polygon_uv"]))
            for o in plan["openings"]
            if o["kind"] in ("interior_door", "passage", "cubicle_door")
        ]

        def classify_wall_face(f) -> str:
            if abs(f.normal.z) < 0.5:
                c = f.calc_center_median()
                tu = c.x + 0.10 * f.normal.x
                tv = c.y + 0.10 * f.normal.y
                if point_in_any_poly(tu, tv, room_polys) or point_in_any_poly(tu, tv, int_gap_polys):
                    return "int"
            return "ext"

        # 1. Thick masonry wall_polygons (stop F0 top 1.5cm below z_f1 so F0 wall caps never z-fight through F1 room floors!)
        wz0, wz1 = (z_base, z_f1 - 0.015) if floor == 0 else (z_f1, z_eave)
        for wp in plan["wall_polygons"]:
            bm_loc = extrude_poly_2d_local(wp["exterior"], wp.get("holes", []), wz0, wz1)
            if bm_loc:
                extract_classified_faces(bm_loc, pf, classify_wall_face, ext_faces, int_faces, mat_ext=0, mat_int=0, uv_tile=3.0)
                bm_loc.free()

        # 2. Thin partition_polygons (floor to ceiling of their storey)
        pz0, pz1 = (z_g, z_ceil_0) if floor == 0 else (z_f1, z_ceil_1)
        for pp in plan["partition_polygons"]:
            bm_loc = extrude_poly_2d_local(pp["exterior"], pp.get("holes", []), pz0, pz1)
            if bm_loc:
                extract_classified_faces(bm_loc, pf, lambda f: "int", ext_faces, int_faces, mat_ext=0, mat_int=0, uv_tile=2.5)
                bm_loc.free()

        # 3. Cubicle_polygons (2.00 m high)
        cz0 = z_g if floor == 0 else z_f1
        cz1 = cz0 + 2.00
        for cp in plan["cubicle_polygons"]:
            bm_loc = extrude_poly_2d_local(cp["exterior"], cp.get("holes", []), cz0, cz1)
            if bm_loc:
                extract_classified_faces(bm_loc, pf, lambda f: "int", ext_faces, int_faces, mat_ext=0, mat_int=1, uv_tile=2.0)
                bm_loc.free()

        # 4. Opening sill & lintel masonry fills using gap_polygon_uv
        for o in plan["openings"]:
            kind = o["kind"]
            if kind == "cubicle_door":
                continue
            z_bot, z_top = o["z_bottom"], o["z_top"]
            if o["id"] == "F1-045":
                z_bot, z_top = z_f1 + 0.18, z_eave - 0.30
            elif kind == "window" and o["width_m"] < 0.6 and o["center_uv"][0] < 10.2 and o["center_uv"][1] < 6.0:
                z_bot, z_top = (z_g + 1.00, z_g + 2.20) if floor == 0 else (z_f1 + 0.95, z_f1 + 2.25)

            is_thin = o["wall_thickness_m"] <= 0.25
            if floor == 0:
                z_w_bot = z_base if (kind in ("window", "exterior_entrance") and not is_thin) else z_g
                z_w_top = z_ceil_0 if is_thin else (z_f1 - 0.015)
            else:
                z_w_bot = z_f1
                z_w_top = z_ceil_1 if is_thin else z_eave

            is_ext_op = kind in ("window", "exterior_entrance")

            def classify_op_face(f, ext_op=is_ext_op) -> str:
                if not ext_op:
                    return "int"
                if abs(f.normal.z) < 0.5:
                    c = f.calc_center_median()
                    tu = c.x + 0.10 * f.normal.x
                    tv = c.y + 0.10 * f.normal.y
                    if point_in_any_poly(tu, tv, room_polys) or point_in_any_poly(tu, tv, int_gap_polys):
                        return "int"
                return "ext"

            gap_ring = o["gap_polygon_uv"]
            if z_bot - z_w_bot > 0.02:
                bm_loc = extrude_poly_2d_local(gap_ring, [], z_w_bot, z_bot)
                if bm_loc:
                    extract_classified_faces(bm_loc, pf, classify_op_face, ext_faces, int_faces, mat_ext=0, mat_int=0, uv_tile=3.0)
                    bm_loc.free()
            if z_w_top - z_top > 0.02:
                bm_loc = extrude_poly_2d_local(gap_ring, [], z_top, z_w_top)
                if bm_loc:
                    extract_classified_faces(bm_loc, pf, classify_op_face, ext_faces, int_faces, mat_ext=0, mat_int=0, uv_tile=3.0)
                    bm_loc.free()

    print(f"  [MASONRY] Extruded & split V4 masonry: {len(ext_faces):,} exterior faces, {len(int_faces):,} interior faces")
    return ext_faces, int_faces


def build_helpers_dict() -> dict:
    """Shared geometric & polygon helpers passed to all scripts/palace_modules/*.py."""
    return {
        "add_box_uv": add_box_uv,
        "add_beveled_box_uv": add_beveled_box_uv,
        "add_quad_fit": add_quad_fit,
        "add_cylinder_uv": add_cylinder_uv,
        "add_prism_uv": add_prism_uv,
        "add_disc_uv": add_disc_uv,
        "add_ring_uv": add_ring_uv,
        "add_arch_band_uv": add_arch_band_uv,
        "add_corner_quoins": add_corner_quoins,
        "add_urn_finial": add_urn_finial,
        "add_obelisk_finial": add_obelisk_finial,
        "add_baroque_window_v4": add_baroque_window_v4,
        "add_triple_renaissance_window": add_triple_renaissance_window,
        "add_arched_staircase_window": add_arched_staircase_window,
        "add_gable_roof": add_gable_roof,
        "add_downspout": add_downspout,
        "add_faceted_bell_cupola": add_faceted_bell_cupola,
        "add_baroque_volute_gable": add_baroque_volute_gable,
        "add_baroque_dormer": add_baroque_dormer,
        "add_eyebrow_dormer": add_eyebrow_dormer,
        "add_wrought_iron_lantern": add_wrought_iron_lantern,
        "add_corbelled_chimney": add_corbelled_chimney,
        "add_chandelier": add_chandelier,
        "add_cross_vault": add_cross_vault,
        "add_tiled_stove": add_tiled_stove,
        "add_radiator": add_radiator,
        "poly_bbox": poly_bbox,
        "point_in_poly_uv": point_in_poly_uv,
        "point_in_any_poly": point_in_any_poly,
    }


def build_palace_exterior(pf: PalaceFrame, plans: dict[int, dict], ext_faces: list, mats: dict, col):
    ext_mat_specs = [
        ("plaster_cream", mats["plaster_cream"]),
        ("sandstone", mats["sandstone"]),
        ("sandstone_plinth", mats.get("sandstone_plinth", mats["sandstone"])),
        ("brick_gothic", mats["brick_gothic"]),
        ("roof_slate", mats["roof_slate"]),
        ("copper_aged", mats["copper_aged"]),
        ("zinc_gutter", mats.get("zinc_gutter", mats["copper_aged"])),
        ("window_frame_wood", mats["window_frame_wood"]),
        ("glass_window", mats["glass_window"]),
        ("stained_glass", mats["stained_glass"]),
        ("wrought_iron", mats["wrought_iron"]),
        ("oak_dark", mats["oak_dark"]),
        ("coat_of_arms", mats["coat_of_arms"]),
        ("lamp_warm", mats["lamp_warm"]),
        ("cobble_granite", mats["cobble_granite"]),
        ("tower_stone", mats["tower_stone"]),
        ("plaster_ochre_dormer", mats["plaster_ochre_dormer"]),
        ("tower_clock", mats.get("tower_clock", mats["plaster_cream"])),
        ("door_baroque_oak", mats.get("door_baroque_oak", mats["oak_dark"])),
        ("hedge_boxwood", mats.get("hedge_boxwood", mats["plaster_cream"])),
        ("brass", mats["brass"]),
    ]
    mat_idx = {k: i for i, (k, _) in enumerate(ext_mat_specs)}
    mat_list = [m for _, m in ext_mat_specs]

    bm = bmesh.new()
    write_face_records_to_bm(bm, ext_faces)
    helpers = build_helpers_dict()

    from palace_modules import ext_tower, ext_courtyard_portal, ext_garden_facades, ext_roof_dormers
    for mod_name, mod in [
        ("ext_tower", ext_tower),
        ("ext_courtyard_portal", ext_courtyard_portal),
        ("ext_garden_facades", ext_garden_facades),
        ("ext_roof_dormers", ext_roof_dormers),
    ]:
        f_before = len(bm.faces)
        mod.build_segment(bm, pf, plans, mat_idx, helpers)
        print(f"  [EXT MODULE] {mod_name:24s} -> +{len(bm.faces) - f_before:,} faces")

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Palace_Exterior_Shell")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Palace_Exterior_Shell", mesh)
    for m in mat_list:
        obj.data.materials.append(m)
    col.objects.link(obj)
    print(f"  [BLENDER] Built V4 Palace_Exterior_Shell ({len(mesh.polygons):,} faces)")
    return obj


# --- Interior Architectural Helpers ---
def add_chandelier(bm, pf, uc, vc, z_ceil, mat_brass, mat_lamp, radius=0.46, arms=6):
    """Refined historic Baroque brass chandelier: ceiling rose, slender rod, turned baluster stem,
    curved multi-segment tubular S-arms, candle saucers, slim candle sleeves & warm flame bulbs."""
    z_hub = z_ceil - 0.68
    # Ceiling canopy rose & slender suspension rod
    add_cylinder_uv(bm, pf, uc, vc, 0.11, 0.045, z_ceil - 0.055, z_ceil, mat_brass, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.012, 0.012, z_hub + 0.14, z_ceil - 0.05, mat_brass, 8)
    # Turned central baluster stem + lower finial drop
    add_cylinder_uv(bm, pf, uc, vc, 0.045, 0.022, z_hub + 0.08, z_hub + 0.18, mat_brass, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.085, 0.045, z_hub - 0.02, z_hub + 0.08, mat_brass, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.055, 0.085, z_hub - 0.10, z_hub - 0.02, mat_brass, 12)
    add_cylinder_uv(bm, pf, uc, vc, 0.012, 0.040, z_hub - 0.19, z_hub - 0.10, mat_brass, 10)
    # Slender curved S-scroll tubular brass arms + bobeche saucers + candle sleeves + flame bulbs
    arm_pts_norm = [
        (0.14, -0.02), (0.34, -0.10), (0.56, -0.13),
        (0.78, -0.09), (0.93, -0.02), (1.00, 0.03),
    ]
    for i in range(arms):
        a = 2.0 * math.pi * i / arms
        ca, sa = math.cos(a), math.sin(a)
        for k in range(len(arm_pts_norm) - 1):
            r_a, dz_a = arm_pts_norm[k]
            r_b, dz_b = arm_pts_norm[k + 1]
            p0 = (uc + radius * r_a * ca, vc + radius * r_a * sa, z_hub + dz_a)
            p1 = (uc + radius * r_b * ca, vc + radius * r_b * sa, z_hub + dz_b)
            _add_tube_segment_uv(bm, pf, p0, p1, 0.009, 0.008, mat_brass, segs=6)
        ax, ay = uc + radius * ca, vc + radius * sa
        z_cup = z_hub + 0.03
        # Crisp candle saucer (bobeche) & brass socket
        add_cylinder_uv(bm, pf, ax, ay, 0.022, 0.055, z_cup - 0.012, z_cup + 0.006, mat_brass, 10)
        add_cylinder_uv(bm, pf, ax, ay, 0.018, 0.020, z_cup + 0.006, z_cup + 0.035, mat_brass, 8)
        # Slim candle sleeve & tapered flame bulb
        add_cylinder_uv(bm, pf, ax, ay, 0.013, 0.013, z_cup + 0.035, z_cup + 0.115, mat_lamp, 8)
        add_cylinder_uv(bm, pf, ax, ay, 0.014, 0.018, z_cup + 0.115, z_cup + 0.148, mat_lamp, 8)
        add_cylinder_uv(bm, pf, ax, ay, 0.018, 0.004, z_cup + 0.148, z_cup + 0.185, mat_lamp, 8)


def add_cross_vault(bm, pf, u0, v0, u1, v1, z_spring, z_crown, mat_vault, segs=6, nx=None, ny=None):
    w, d = u1 - u0, v1 - v0
    if nx is None:
        nx = max(1, int(round(w / max(3.6, min(w, d)))))
    if ny is None:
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
                tx = (gx / segs) * 2.0 - 1.0
                row = []
                for gy in range(segs + 1):
                    ty = (gy / segs) * 2.0 - 1.0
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
                    f = bm.faces.new([grid[gx][gy], grid[gx][gy + 1], grid[gx + 1][gy + 1], grid[gx + 1][gy]])
                    f.material_index = mat_vault
                    f.smooth = True
                    for loop, uv in zip(f.loops, [(gx / segs, gy / segs), (gx / segs, (gy + 1) / segs),
                                                  ((gx + 1) / segs, (gy + 1) / segs), ((gx + 1) / segs, gy / segs)]):
                        loop[uv_l].uv = uv


def add_tiled_stove(bm, pf, uc, vc, z_fl, mat_tile, mat_brass, mat_iron):
    add_box_uv(bm, pf, uc - 0.52, vc - 0.52, z_fl, uc + 0.52, vc + 0.52, z_fl + 0.16, mat_tile, 0.8)
    add_cylinder_uv(bm, pf, uc, vc, 0.44, 0.44, z_fl + 0.16, z_fl + 1.02, mat_tile, 14)
    add_cylinder_uv(bm, pf, uc, vc, 0.48, 0.42, z_fl + 1.02, z_fl + 1.18, mat_tile, 14)
    add_cylinder_uv(bm, pf, uc, vc, 0.40, 0.40, z_fl + 1.18, z_fl + 2.45, mat_tile, 14)
    add_cylinder_uv(bm, pf, uc, vc, 0.46, 0.32, z_fl + 2.45, z_fl + 2.75, mat_tile, 14)
    add_cylinder_uv(bm, pf, uc, vc, 0.13, 0.04, z_fl + 2.75, z_fl + 2.98, mat_tile, 10)
    add_box_uv(bm, pf, uc - 0.16, vc - 0.46, z_fl + 0.34, uc + 0.16, vc - 0.40, z_fl + 0.68, mat_iron, 0.5)
    add_box_uv(bm, pf, uc - 0.18, vc - 0.47, z_fl + 0.32, uc + 0.18, vc - 0.44, z_fl + 0.36, mat_brass, 0.5)


def add_radiator(bm, pf, axis, coord, s_c, z_fl, mat_steel, length=1.15):
    n_ribs = 10
    s0 = s_c - length * 0.5
    for i in range(n_ribs):
        s = s0 + (i + 0.5) * (length / n_ribs)
        if axis == "u":
            add_box_uv(bm, pf, s - 0.032, coord - 0.07, z_fl + 0.14, s + 0.032, coord + 0.07, z_fl + 0.72, mat_steel, 0.5)
        else:
            add_box_uv(bm, pf, coord - 0.07, s - 0.032, z_fl + 0.14, coord + 0.07, s + 0.032, z_fl + 0.72, mat_steel, 0.5)


def build_palace_interiors(pf: PalaceFrame, plans: dict[int, dict], graph: dict, int_faces: list,
                           slab_f1_bm: bmesh.types.BMesh, ceil_f1_bm: bmesh.types.BMesh, mats: dict, col):
    int_mat_specs = [
        ("plaster_cream", mats["plaster_cream"]),
        ("plaster_white", mats["plaster_white"]),
        ("plaster_lime", mats["plaster_lime"]),
        ("marble_checker", mats["marble_checker"]),
        ("marble_white", mats["marble_white"]),
        ("marble_grey", mats["marble_grey"]),
        ("parquet_oak", mats["parquet_oak"]),
        ("oak_dark", mats["oak_dark"]),
        ("oak_honey", mats["oak_honey"]),
        ("delft_panel_wall", mats["delft_panel_wall"]),
        ("delft_full_wall", mats["delft_full_wall"]),
        ("tile_modern", mats["tile_modern"]),
        ("stone_tile", mats["stone_tile"]),
        ("wood_desk", mats["wood_desk"]),
        ("chalkboard_green", mats["chalkboard_green"]),
        ("screen_black", mats["screen_black"]),
        ("whiteboard", mats["whiteboard"]),
        ("brass", mats["brass"]),
        ("lamp_warm", mats["lamp_warm"]),
        ("wrought_iron", mats["wrought_iron"]),
        ("chair_blue", mats["chair_blue"]),
        ("chair_red", mats["chair_red"]),
        ("chair_green", mats["chair_green"]),
        ("steel_lab", mats["steel_lab"]),
        ("portraits_gallery", mats["portraits_gallery"]),
        ("book_red", mats["book_red"]),
        ("book_blue", mats["book_blue"]),
        ("book_green", mats["book_green"]),
        ("sandstone", mats["sandstone"]),
        ("stucco_rococo_ceiling", mats["stucco_rococo_ceiling"]),
        ("staircase_dome_turquoise", mats["staircase_dome_turquoise"]),
        ("staircase_marble_wall", mats["staircase_marble_wall"]),
        ("fireplace_historyczna", mats["fireplace_historyczna"]),
        ("fireplace_ballroom", mats["fireplace_ballroom"]),
        ("door_baroque_oak", mats["door_baroque_oak"]),
        ("plaster_terracotta", mats["plaster_terracotta"]),
        ("tile_stove_green", mats["tile_stove_green"]),
        ("logistics_charts", mats["logistics_charts"]),
        ("chair_orange", mats["chair_orange"]),
        ("brick_gothic", mats["brick_gothic"]),
        ("glass_window", mats["glass_window"]),
        ("portrait_frame", mats["portrait_frame"]),
        ("wood_ceiling_coffer", mats.get("wood_ceiling_coffer", mats["oak_dark"])),
        ("curtain_fabric", mats.get("curtain_fabric", mats["chair_red"])),
    ]
    mat_idx = {k: i for i, (k, _) in enumerate(int_mat_specs)}
    mat_list = [m for _, m in int_mat_specs]

    bm = bmesh.new()
    write_face_records_to_bm(bm, int_faces)
    doors_meta = []

    levels = plans[0]["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])       # 0.35
    z_ceil_0 = float(levels["z_ceiling_0"]["value"])  # 3.25
    z_f1 = float(levels["z_floor_1"]["value"])      # 3.50
    z_ceil_1 = float(levels["z_ceiling_1"]["value"])  # 6.90

    # 1. SOLID GROUND FLOOR SLAB (z = -0.15 .. 0.35) + SIGNATURE FLOOR FINISHES
    add_box_uv(bm, pf, 0.05, 7.35, -0.15, 10.40, 34.85, z_g, 6, 2.4)       # West Wing G
    add_box_uv(bm, pf, 40.30, 0.15, -0.15, 51.55, 35.05, z_g, 6, 2.4)      # East Wing G
    add_box_uv(bm, pf, 9.90, 0.35, -0.15, 40.40, 11.75, z_g, 6, 2.4)       # Central Corps G
    add_box_uv(bm, pf, 18.0, 11.7, -0.15, 23.3, 15.6, z_g, 4, 2.0)         # Grand Staircase turret G
    add_box_uv(bm, pf, 18.0, -1.55, -0.15, 22.0, 0.45, z_g, 6, 2.0)        # South Erker G
    add_box_uv(bm, pf, 9.75, 24.0, -0.15, 11.75, 27.6, z_g, 12, 1.8)       # West Courtyard Bay G (WIATR-W)
    add_box_uv(bm, pf, 4.65, 0.45, -0.15, 9.90, 5.20, z_g, 12, 2.0)        # Tower base G (WIEZA-0)
    add_box_uv(bm, pf, 23.5, 11.5, -0.15, 26.0, 13.1, z_g, 3, 1.8)         # Portal floor

    # Signature floor finishes (1.5 cm above structural slab)
    add_box_uv(bm, pf, 21.0, 6.1, z_g - 0.01, 27.5, 11.3, z_g + 0.015, 3, 1.8)   # HALL-0 Marble Checker
    add_box_uv(bm, pf, 23.4, 0.9, z_g - 0.01, 26.2, 5.7, z_g + 0.015, 3, 1.8)    # OGROD-0 Marble Checker
    add_box_uv(bm, pf, 11.2, 6.3, z_g - 0.01, 20.6, 11.5, z_g + 0.015, 11, 2.0)  # KOR-0W + WC tiles
    add_box_uv(bm, pf, 41.9, 5.5, z_g - 0.01, 50.6, 16.2, z_g + 0.015, 12, 2.0)  # KOMINK stone flagstones
    add_box_uv(bm, pf, 41.3, 22.5, z_g - 0.01, 46.3, 27.3, z_g + 0.015, 12, 2.0) # SCHODY-E stone
    add_box_uv(bm, pf, 5.1, 23.2, z_g - 0.01, 9.7, 28.3, z_g + 0.015, 12, 2.0)   # SCHODY-W stone

    # 2. FIRST FLOOR SLAB (z=3.25..3.50: parquet_oak top, plaster_white ceiling underside!) & CEILING SLAB (z=6.90..7.12)
    append_local_bm_to_world_bm(slab_f1_bm, bm, pf, mat_idx=6, uv_tile=2.4, bottom_mat_idx=1)
    append_local_bm_to_world_bm(ceil_f1_bm, bm, pf, mat_idx=1, uv_tile=3.0)

    # 3. SECONDARY WALKABLE STAIRCASES (20 risers of 0.1575m, z=0.35 -> 3.50)
    n_total = 20
    riser_h = (z_f1 - z_g) / n_total  # 0.1575 m
    tread_t = 0.22

    # A) SCHODY-E (u=43.40..46.25, v=22.40..24.75; F1 landing at v>=24.75 and u<=43.35)
    for i in range(9):
        zt = z_g + (i + 1) * riser_h
        zb = max(z_g, zt - tread_t)
        ua = 43.40 + i * (2.00 / 9.0)
        ub = 43.40 + (i + 1) * (2.00 / 9.0) + 0.02
        add_box_uv(bm, pf, ua, 22.40, zb, ub, 23.45, zt, 12, 1.4)
    add_box_uv(bm, pf, 45.40, 22.40, z_g + 9 * riser_h - tread_t, 46.25, 24.75, z_g + 10 * riser_h, 12, 1.4)
    for i in range(10):
        zt = z_g + (10 + i + 1) * riser_h
        zb = max(z_g, zt - tread_t)
        ub = 45.40 - i * (2.00 / 10.0) + 0.02
        ua = 45.40 - (i + 1) * (2.00 / 10.0)
        add_box_uv(bm, pf, ua, 23.65, zb, ub, 24.75, zt, 12, 1.4)
    add_box_uv(bm, pf, 43.35, 23.50, z_g, 45.40, 23.62, z_f1 + 0.90, 7, 1.2)

    # B) SCHODY-W (18 risers × 18.56 cm per rzut-pietra.pdf, z=0.35 -> 3.69)
    n_west = 18
    riser_w = (z_f1 - z_g) / n_west
    for i in range(8):
        zt = z_g + (i + 1) * riser_w
        zb = max(z_g, zt - tread_t)
        va = 25.65 + i * (1.75 / 8.0)
        vb = 25.65 + (i + 1) * (1.75 / 8.0) + 0.02
        add_box_uv(bm, pf, 5.15, va, zb, 6.30, vb, zt, 8, 1.4)
    add_box_uv(bm, pf, 5.15, 27.40, z_g + 8 * riser_w - tread_t, 7.65, 28.20, z_g + 9 * riser_w, 8, 1.4)
    for i in range(9):
        zt = z_g + (9 + i + 1) * riser_w
        zb = max(z_g, zt - tread_t)
        vb = 27.40 - i * (1.75 / 9.0) + 0.02
        va = 27.40 - (i + 1) * (1.75 / 9.0)
        add_box_uv(bm, pf, 6.50, va, zb, 7.65, vb, zt, 8, 1.4)
    add_box_uv(bm, pf, 6.32, 25.65, z_g, 6.48, 27.40, z_f1 + 0.90, 7, 1.2)

    # C) KL-S0 / KL-S1: Open-riser metal staircase (metalowe z ażurowymi podstopnicami — TikTok 48-50s!)
    for i in range(18):
        zt = z_g + (i + 1) * riser_w
        vb = 4.60 - i * (2.15 / 18.0) + 0.02
        va = 4.60 - (i + 1) * (2.15 / 18.0)
        add_box_uv(bm, pf, 33.42, va, zt - 0.045, 34.88, vb, zt, 19, 1.0)
    # Metal stringer beams along both sides of KL-S0
    add_box_uv(bm, pf, 33.38, 2.45, z_g, 33.45, 4.60, z_f1, 19, 1.0)
    add_box_uv(bm, pf, 34.85, 2.45, z_g, 34.92, 4.60, z_f1, 19, 1.0)

    # 4. REGISTER ALL 6 ACTIVE ENTRANCES + INTERIOR DOORS (F0, F1 & ATTIC F2!)
    for floor in (0, 1, 2):
        plan = plans[floor]
        for o in plan["openings"]:
            kind = o["kind"]
            axis = o["axis"]
            uc, vc = o["center_uv"]
            w = o["width_m"]
            z_bot, z_top = o["z_bottom"], o["z_top"]
            h = round(z_top - z_bot, 2)

            if kind in ("exterior_entrance", "interior_door"):
                if axis == "u":
                    hinge = pf.pt(uc - w * 0.5, vc, z_bot)
                    yaw = pf.theta
                    add_box_uv(bm, pf, uc - w * 0.5 - 0.04, vc - 0.08, z_bot, uc - w * 0.5, vc + 0.08, z_top + 0.03, 7, 1.0)
                    add_box_uv(bm, pf, uc + w * 0.5, vc - 0.08, z_bot, uc + w * 0.5 + 0.04, vc + 0.08, z_top + 0.03, 7, 1.0)
                    add_box_uv(bm, pf, uc - w * 0.5 - 0.05, vc - 0.09, z_top, uc + w * 0.5 + 0.05, vc + 0.09, z_top + 0.06, 7, 1.0)
                else:
                    hinge = pf.pt(uc, vc - w * 0.5, z_bot)
                    yaw = pf.theta + math.pi * 0.5
                    add_box_uv(bm, pf, uc - 0.08, vc - w * 0.5 - 0.04, z_bot, uc + 0.08, vc - w * 0.5, z_top + 0.03, 7, 1.0)
                    add_box_uv(bm, pf, uc - 0.08, vc + w * 0.5, z_bot, uc + 0.08, vc + w * 0.5 + 0.04, z_top + 0.03, 7, 1.0)
                    add_box_uv(bm, pf, uc - 0.09, vc - w * 0.5 - 0.05, z_top, uc + 0.09, vc + w * 0.5 + 0.05, z_top + 0.06, 7, 1.0)

                did = "door_palace_main" if o["id"] == "F0-002" else o["id"]
                lbl = o["label"].strip()
                if not lbl:
                    near = nearest_room_codes(uc, vc, plan["rooms"], 2)
                    lbl = f"Drzwi: {' / '.join(near)}"
                doors_meta.append({
                    "id": did,
                    "label": lbl,
                    "hinge_world": [round(hinge.x, 3), round(hinge.y, 3), round(hinge.z, 3)],
                    "yaw_rad": round(yaw, 4),
                    "width_m": round(w, 2),
                    "height_m": h,
                    "double": (w >= 1.45),
                    "swing": int(o.get("swing", 1)),
                })
            elif kind == "cubicle_door":
                if axis == "u":
                    add_box_uv(bm, pf, uc - w * 0.48, vc - 0.02, z_bot, uc + w * 0.48, vc + 0.02, z_top, 13, 1.0)
                else:
                    add_box_uv(bm, pf, uc - 0.02, vc - w * 0.48, z_bot, uc + 0.02, vc + w * 0.48, z_top, 13, 1.0)

    # 5. BASE CEILINGS (skipping specialist-owned ceilings: BIBL, HIST, DELFT, KOMINK, HALL-0, SCHODY-G)
    specialist_ceiling_codes = {"BIBL", "HIST", "DELFT", "KOMINK", "HALL-0", "SCHODY-G", "SCHODY-G1"}
    for r in graph["rooms"]:
        if r["building"] != "palac" or r["floor"] > 1 or "local_uv_box" not in r:
            continue
        if r["code"] in specialist_ceiling_codes:
            continue
        u0, v0, u1, v1 = r["local_uv_box"]
        zf = z_g if r["floor"] == 0 else z_f1
        zc = z_ceil_0 if r["floor"] == 0 else z_ceil_1
        ct = r["ceiling_type"]
        if ct == "cross_vault":
            if r["code"] == "SKLEP-W":
                add_cross_vault(bm, pf, u0 + 0.12, v0 + 0.12, u1 - 0.12, v1 - 0.12, zf + 2.15, zc - 0.03, 1, segs=6, nx=1, ny=2)
            else:
                add_cross_vault(bm, pf, u0 + 0.12, v0 + 0.12, u1 - 0.12, v1 - 0.12, zf + 2.15, zc - 0.03, 1, segs=6)
        elif ct == "vault_arches":
            for va in (v0 + 0.18, v1 - 0.28):
                add_box_uv(bm, pf, u0 + 0.15, va, zc - 0.36, u1 - 0.15, va + 0.14, zc - 0.02, 1, 1.5)
        elif ct == "ribbed_panels":
            for ix in range(3):
                va = v0 + 0.20 + ix * ((v1 - v0 - 0.40) / 3.0)
                vb = v0 + 0.20 + (ix + 1) * ((v1 - v0 - 0.40) / 3.0)
                add_box_uv(bm, pf, u0 + 0.18, va - 0.06, zc - 0.10, u1 - 0.18, va + 0.06, zc - 0.01, 1, 1.5)
                add_box_uv(bm, pf, u0 + 0.18, vb - 0.06, zc - 0.10, u1 - 0.18, vb + 0.06, zc - 0.01, 1, 1.5)
            add_box_uv(bm, pf, u0 + 0.18, v0 + 0.20, zc - 0.08, u0 + 0.30, v1 - 0.20, zc - 0.01, 1, 1.5)
            add_box_uv(bm, pf, u1 - 0.30, v0 + 0.20, zc - 0.08, u1 - 0.18, v1 - 0.20, zc - 0.01, 1, 1.5)
        elif ct == "stucco":
            add_quad_fit(bm, pf, (u0 + 0.22, v0 + 0.22, zc - 0.02), (u0 + 0.22, v1 - 0.22, zc - 0.02),
                         (u1 - 0.22, v1 - 0.22, zc - 0.02), (u1 - 0.22, v0 + 0.22, zc - 0.02), 29)
        elif ct == "beams":
            n_b = 5
            for i in range(n_b):
                bu = u0 + 0.45 + i * ((u1 - u0 - 0.90) / max(1, n_b - 1))
                add_box_uv(bm, pf, bu - 0.10, v0 + 0.18, zc - 0.24, bu + 0.10, v1 - 0.18, zc - 0.01, 1, 1.5)

    # 6. DELEGATE SPECIALIST INTERIOR ROOM GROUPS TO scripts/palace_modules/int_*.py
    helpers = build_helpers_dict()
    from palace_modules import int_staircase_hall, int_delft_fireplace, int_library_history, int_teachers_classrooms, int_attic_west
    for mod_name, mod in [
        ("int_staircase_hall", int_staircase_hall),
        ("int_delft_fireplace", int_delft_fireplace),
        ("int_library_history", int_library_history),
        ("int_teachers_classrooms", int_teachers_classrooms),
        ("int_attic_west", int_attic_west),
    ]:
        f_before = len(bm.faces)
        mod.build_rooms(bm, pf, plans, graph, mat_idx, helpers)
        print(f"  [INT MODULE] {mod_name:24s} -> +{len(bm.faces) - f_before:,} faces")

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Palace_Interiors_1to1")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Palace_Interiors_1to1", mesh)
    for m in mat_list:
        obj.data.materials.append(m)
    col.objects.link(obj)
    print(f"  [BLENDER] Built V4 Palace_Interiors_1to1 ({len(mesh.polygons):,} faces, {len(doors_meta)} interactive doors)")
    return obj, doors_meta


def build_first_floor_slabs(plans: dict[int, dict]):
    """Build F1 floor slab (z=3.25..3.50) with 4 stair cutouts and F1 ceiling slab (z=6.90..7.12) with SCHODY-G1 cutout."""
    levels = plans[0]["levels_z"]
    z_ceil_0 = float(levels["z_ceiling_0"]["value"])  # 3.25
    z_f1 = float(levels["z_floor_1"]["value"])        # 3.50
    z_ceil_1 = float(levels["z_ceiling_1"]["value"])  # 6.90
    z_eave = float(levels["z_eave"]["value"])         # 7.12

    # Full palace F1 interior envelope polygon (covering central corps, west wing, east wing, turret, erker, west bay, tower)
    palace_f1_outline = [
        [0.10, 7.45],
        [4.70, 7.45],
        [4.70, 0.35],
        [18.10, 0.35],
        [18.10, -1.55],
        [21.95, -1.55],
        [21.95, 0.35],
        [40.40, 0.35],
        [40.40, 0.15],
        [51.45, 0.15],
        [51.45, 35.00],
        [40.40, 35.00],
        [40.40, 12.10],
        [23.30, 12.10],
        [23.30, 14.05],
        [21.90, 15.75],
        [19.35, 15.75],
        [17.85, 14.05],
        [17.85, 12.10],
        [10.45, 12.10],
        [10.45, 24.10],
        [11.75, 24.55],
        [11.75, 27.15],
        [10.45, 27.60],
        [10.45, 34.80],
        [0.10, 34.80],
    ]

    schody_g1_poly = next(r["polygon_uv"] for r in plans[1]["rooms"] if r["code"] == "SCHODY-G1")
    schody_e1_hole = [[43.35, 22.35], [46.30, 22.35], [46.30, 24.75], [43.35, 24.75]]
    schody_w1_hole = [[5.10, 25.60], [7.70, 25.60], [7.70, 28.25], [5.10, 28.25]]
    kl_s1_hole = [[33.32, 2.45], [34.97, 2.45], [34.97, 4.68], [33.32, 4.68]]
    # Attic stairwell cutout in F1 ceiling above ZAP-W1 -> PODD-20 (rzut-pietra.pdf / rzut-poddasza.pdf)
    attic_stair_hole = [[0.78, 23.30], [4.54, 23.30], [4.54, 27.10], [0.78, 27.10]]
    # Tower interior stairwell cutout (WIEZA-0 -> WIEZA-1 -> Viewing Deck)
    tower_stair_hole = [[5.18, 0.88], [9.06, 0.88], [9.06, 4.86], [5.18, 4.86]]

    slab_f1_bm = extrude_poly_2d_local(
        palace_f1_outline,
        [schody_g1_poly, schody_e1_hole, schody_w1_hole, kl_s1_hole, tower_stair_hole],
        z_ceil_0,
        z_f1,
    )
    # Ceiling slab spans z_ceil_1 (6.57) .. z_floor_2 (6.89), leaving SCHODY-G1, West Attic & Tower open!
    z_f2 = float(levels.get("z_floor_2", {"value": z_eave})["value"])
    ceil_f1_bm = extrude_poly_2d_local(
        palace_f1_outline,
        [schody_g1_poly, attic_stair_hole, tower_stair_hole],
        z_ceil_1,
        z_f2,
    )
    return slab_f1_bm, ceil_f1_bm


def export_glb(filepath: Path):
    bpy.ops.export_scene.gltf(
        filepath=str(filepath),
        export_format="GLB",
        use_selection=False,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="WEBP",
        export_image_quality=85,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_yup=True,
    )
    print(f"  [GLB] Exported {filepath.name} ({filepath.stat().st_size / 1e6:.2f} MB)")


def export_palace_collider(pf: PalaceFrame, plans: dict[int, dict], ext_faces: list, int_faces: list,
                           slab_f1_bm: bmesh.types.BMesh, ceil_f1_bm: bmesh.types.BMesh):
    """Export clean, lightweight `palace_collider.glb` (masonry + floor slabs + smooth stair walk ramps)
    so Three.js BVH never snags on decorative moldings, radiators, chandeliers, or stair risers."""
    clear_scene()
    col = new_collection("Palace_Collider")
    bm = bmesh.new()
    write_face_records_to_bm(bm, ext_faces)
    write_face_records_to_bm(bm, int_faces)

    lv = plans[0]["levels_z"]
    z_g = float(lv["z_floor_0"]["value"])
    z_f1 = float(lv["z_floor_1"]["value"])
    z_c1 = float(lv["z_ceiling_1"]["value"])
    z_f2 = float(lv["z_floor_2"]["value"])

    # Ground floor slabs
    add_box_uv(bm, pf, 0.05, 7.35, -0.15, 10.40, 34.85, z_g, 0)
    add_box_uv(bm, pf, 40.30, 0.15, -0.15, 51.55, 35.05, z_g, 0)
    add_box_uv(bm, pf, 9.90, 0.35, -0.15, 40.40, 11.75, z_g, 0)
    add_box_uv(bm, pf, 18.0, 11.7, -0.15, 23.3, 15.6, z_g, 0)
    add_box_uv(bm, pf, 18.0, -1.55, -0.15, 22.0, 0.45, z_g, 0)
    add_box_uv(bm, pf, 9.75, 24.0, -0.15, 11.75, 27.6, z_g, 0)
    add_box_uv(bm, pf, 4.65, 0.45, -0.15, 9.90, 5.20, z_g, 0)
    add_box_uv(bm, pf, 23.5, 11.5, -0.15, 26.0, 13.1, z_g, 0)

    # F1 & ceiling slabs (with all 5 stair cutouts)
    append_local_bm_to_world_bm(slab_f1_bm, bm, pf, mat_idx=0)
    append_local_bm_to_world_bm(ceil_f1_bm, bm, pf, mat_idx=0)

    # Attic F2 slabs & partition walls (clean collider)
    add_box_uv(bm, pf, 0.82, 16.55, z_c1, 9.72, 23.25, z_f2, 0)
    add_box_uv(bm, pf, 4.52, 23.25, z_c1, 9.72, 28.60, z_f2, 0)
    add_box_uv(bm, pf, 0.82, 25.68, z_c1, 4.52, 28.60, z_f2, 0)
    add_box_uv(bm, pf, 0.82, 28.60, z_c1, 9.72, 34.45, z_f2, 0)
    # Attic knee & perimeter enclosure colliders
    add_box_uv(bm, pf, 0.72, 16.55, z_f2, 0.86, 34.45, z_f2 + 2.66, 0)
    add_box_uv(bm, pf, 9.68, 16.55, z_f2, 9.82, 34.45, z_f2 + 2.66, 0)
    add_box_uv(bm, pf, 0.86, 16.41, z_f2, 9.68, 16.55, z_f2 + 2.66, 0)
    add_box_uv(bm, pf, 0.86, 34.36, z_f2, 9.68, 34.50, z_f2 + 2.66, 0)

    def add_ramp(p00, p10, p11, p01, thick=0.08):
        """Solid watertight sloped slab ramp (always upward-facing top normal for buttery stair walking)."""
        top = [bm.verts.new(pf.pt(*p)) for p in (p00, p10, p11, p01)]
        bot = [bm.verts.new(pf.pt(p[0], p[1], p[2] - thick)) for p in (p00, p10, p11, p01)]
        for verts in (
            top,
            list(reversed(bot)),
            [bot[0], bot[1], top[1], top[0]],
            [bot[1], bot[2], top[2], top[1]],
            [bot[2], bot[3], top[3], top[2]],
            [bot[3], bot[0], top[0], top[3]],
        ):
            try:
                bm.faces.new(verts)
            except ValueError:
                pass

    # Smooth ramps for SCHODY-G (lower, 180-deg curved apse, upper)
    cu, cv, r_in, r_out = 20.54, 13.10, 0.18, 1.65
    z_m1 = z_g + (z_f1 - z_g) * 0.20
    z_m2 = z_g + (z_f1 - z_g) * 0.80
    add_ramp((cu + r_in, 12.06, z_g), (cu + r_out, 12.06, z_g), (cu + r_out, 13.10, z_m1), (cu + r_in, 13.10, z_m1))
    for i in range(12):
        a0 = math.pi * i / 12.0
        a1 = math.pi * (i + 1) / 12.0
        za = z_m1 + (z_m2 - z_m1) * (i / 12.0)
        zb = z_m1 + (z_m2 - z_m1) * ((i + 1) / 12.0)
        add_ramp(
            (cu + r_in * math.cos(a0), cv + r_in * math.sin(a0), za),
            (cu + r_out * math.cos(a0), cv + r_out * math.sin(a0), za),
            (cu + r_out * math.cos(a1), cv + r_out * math.sin(a1), zb),
            (cu + r_in * math.cos(a1), cv + r_in * math.sin(a1), zb),
        )
    add_ramp((cu - r_out, 13.10, z_m2), (cu - r_in, 13.10, z_m2), (cu - r_in, 12.14, z_f1), (cu - r_out, 12.14, z_f1))

    # Smooth ramps for SCHODY-E, SCHODY-W, KL-S0, and West Attic Stairs (ZAP-W1 -> PODD-20)
    z_mid = 0.5 * (z_g + z_f1)
    add_ramp((43.40, 22.40, z_g), (43.40, 23.45, z_g), (45.40, 23.45, z_mid), (45.40, 22.40, z_mid))
    add_box_uv(bm, pf, 45.40, 22.40, z_mid - 0.15, 46.25, 24.75, z_mid, 0)
    add_ramp((45.40, 23.65, z_mid), (45.40, 24.75, z_mid), (43.40, 24.75, z_f1), (43.40, 23.65, z_f1))

    add_ramp((5.15, 25.65, z_g), (6.30, 25.65, z_g), (6.30, 27.40, z_mid), (5.15, 27.40, z_mid))
    add_box_uv(bm, pf, 5.15, 27.40, z_mid - 0.15, 7.65, 28.20, z_mid, 0)
    add_ramp((6.50, 27.40, z_mid), (7.65, 27.40, z_mid), (7.65, 25.65, z_f1), (6.50, 25.65, z_f1))

    add_ramp((33.42, 4.60, z_g), (34.88, 4.60, z_g), (34.88, 2.45, z_f1), (33.42, 2.45, z_f1))

    # Attic turning stairs smooth ramps (ZAP-W1 z_f1 -> PODD-20 z_f2) with continuous mid-landing
    z_amid = 0.5 * (z_f1 + z_f2)
    add_ramp((0.88, 26.75, z_f1), (2.18, 26.75, z_f1), (2.18, 24.85, z_amid), (0.88, 24.85, z_amid))
    add_box_uv(bm, pf, 0.88, 23.45, z_amid - 0.15, 2.18, 24.85, z_amid, 0)
    add_ramp((2.18, 23.45, z_amid), (2.18, 24.75, z_amid), (4.54, 24.75, z_f2), (4.54, 23.45, z_f2))

    # Smooth ramps for Tower Interior Perimeter Staircase (WIEZA-0 z_g -> Viewing Deck z_deck=26.90)
    z_deck = 26.90
    u_in0, u_in1 = 5.85, 8.95
    v_in0, v_in1 = 1.48, 4.48
    w_st = 0.85
    n_flights = 28
    dz_flight = (z_deck - z_g) / n_flights
    t_corners = [
        (u_in0, v_in0, u_in0 + w_st, v_in0 + w_st),
        (u_in1 - w_st, v_in0, u_in1, v_in0 + w_st),
        (u_in1 - w_st, v_in1 - w_st, u_in1, v_in1),
        (u_in0, v_in1 - w_st, u_in0 + w_st, v_in1),
    ]
    for f_idx in range(n_flights):
        za = z_g + f_idx * dz_flight
        zb = za + dz_flight
        side = f_idx % 4
        if f_idx > 0:
            cu0, cv0, cu1, cv1 = t_corners[side]
            add_box_uv(bm, pf, cu0, cv0, za - 0.12, cu1, cv1, za, 0)
        if side == 0:
            add_ramp((u_in0 + w_st, v_in0, za), (u_in0 + w_st, v_in0 + w_st, za),
                     (u_in1 - w_st, v_in0 + w_st, zb), (u_in1 - w_st, v_in0, zb))
        elif side == 1:
            add_ramp((u_in1 - w_st, v_in0 + w_st, za), (u_in1, v_in0 + w_st, za),
                     (u_in1, v_in1 - w_st, zb), (u_in1 - w_st, v_in1 - w_st, zb))
        elif side == 2:
            add_ramp((u_in1 - w_st, v_in1 - w_st, za), (u_in1 - w_st, v_in1, za),
                     (u_in0 + w_st, v_in1, zb), (u_in0 + w_st, v_in1 - w_st, zb))
        else:
            add_ramp((u_in0, v_in1 - w_st, za), (u_in0 + w_st, v_in1 - w_st, za),
                     (u_in0 + w_st, v_in0 + w_st, zb), (u_in0, v_in0 + w_st, zb))
    # Tower shaft outer enclosure & viewing deck collider (leaving SW stairwell opening clear)
    add_box_uv(bm, pf, 4.55, 0.25, z_f2, 9.70, 0.88, 28.70, 0)
    add_box_uv(bm, pf, 4.55, 4.86, z_f2, 9.70, 5.50, 28.70, 0)
    add_box_uv(bm, pf, 4.55, 0.88, z_f2, 5.18, 4.86, 28.70, 0)
    add_box_uv(bm, pf, 9.06, 0.88, z_f2, 9.70, 4.86, 28.70, 0)
    add_box_uv(bm, pf, 6.25, 0.50, z_deck - 0.25, 9.50, 5.20, z_deck, 0)
    add_box_uv(bm, pf, 4.75, 2.40, z_deck - 0.25, 6.25, 5.20, z_deck, 0)

    # Smooth exterior approach ramps at all 6 active palace entrances
    for o in plans[0]["openings"]:
        if o["kind"] != "exterior_entrance":
            continue
        uc, vc = o["center_uv"]
        w = o["width_m"] * 0.5 + 0.30
        if o["axis"] == "u":
            sgn = -1.0 if vc < 5.0 else 1.0
            add_ramp((uc - w, vc, z_g), (uc + w, vc, z_g), (uc + w, vc + sgn * 1.45, -0.15), (uc - w, vc + sgn * 1.45, -0.15))
        else:
            sgn = -1.0 if (uc > 30.0 or 15.0 < uc < 25.0) else 1.0
            add_ramp((uc, vc - w, z_g), (uc, vc + w, z_g), (uc + sgn * 1.45, vc + w, -0.15), (uc + sgn * 1.45, vc - w, -0.15))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Palace_Collider")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Palace_Collider", mesh)
    col.objects.link(obj)
    bpy.ops.export_scene.gltf(
        filepath=str(MODELS_OUT / "palace_collider.glb"),
        export_format="GLB",
        export_texcoords=False,
        export_normals=False,
        export_materials="NONE",
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_yup=True,
    )
    print(f"  [COLLIDER] Exported palace_collider.glb ({len(mesh.polygons):,} faces, {(MODELS_OUT / 'palace_collider.glb').stat().st_size / 1e6:.2f} MB)")


def split_and_bake_interior_floors(int_obj, pf: PalaceFrame, plans: dict[int, dict]):
    """Split Palace_Interiors_1to1 into per-floor chunks (F0, F1, F2), generate UV1 lightmap UVs,
    bake Cycles Ambient Occlusion lightmaps (WebP), and export Draco+WebP per-floor GLBs."""
    lv = plans[0]["levels_z"]
    z_f1 = float(lv["z_floor_1"]["value"])
    z_f2 = float(lv["z_floor_2"]["value"])

    src_mesh = int_obj.data
    src_mats = list(src_mesh.materials)

    # Configure Cycles CPU fast AO baker with OpenImageDenoise
    int_obj.hide_render = True
    int_obj.hide_viewport = True
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 2
    scene.world = bpy.data.worlds.new("AO_Bake_World")
    if hasattr(scene.world, "light_settings"):
        scene.world.light_settings.distance = 2.4

    floor_defs = [
        ("f0", "Palace_Interiors_F0", -100.0, z_f1 - 0.08, 1024),
        ("f1", "Palace_Interiors_F1", z_f1 - 0.08, z_f2 - 0.08, 1024),
        ("f2", "Palace_Interiors_F2", z_f2 - 0.08, 100.0, 512),
    ]

    for tag, obj_name, z_lo, z_hi, tex_res in floor_defs:
        bm_src = bmesh.new()
        bm_src.from_mesh(src_mesh)
        bm_src.faces.ensure_lookup_table()
        to_del = [f for f in bm_src.faces if not (z_lo <= (f.calc_center_median().z - pf.oz) < z_hi)]
        if to_del:
            bmesh.ops.delete(bm_src, geom=to_del, context="FACES")
        # Clean loose verts
        loose = [v for v in bm_src.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm_src, geom=loose, context="VERTS")

        f_mesh = bpy.data.meshes.new(obj_name)
        bm_src.to_mesh(f_mesh)
        bm_src.free()
        for m in src_mats:
            f_mesh.materials.append(m)

        f_obj = bpy.data.objects.new(obj_name, f_mesh)
        bpy.context.scene.collection.objects.link(f_obj)

        # Create UV1 (UVMap_Lightmap) and pack non-overlapping islands
        uv1 = f_mesh.uv_layers.new(name="UVMap_Lightmap")
        f_mesh.uv_layers.active = uv1
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = f_obj
        f_obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.lightmap_pack(
            PREF_CONTEXT="ALL_FACES",
            PREF_PACK_IN_ONE=True,
            PREF_NEW_UVLAYER=False,
            PREF_BOX_DIV=12,
            PREF_MARGIN_DIV=0.15,
        )
        bpy.ops.object.mode_set(mode="OBJECT")

        # Bake Cycles AO into tex_res x tex_res image using temporary bake material
        img_name = f"lightmap_{tag}"
        img = bpy.data.images.new(img_name, width=tex_res, height=tex_res, alpha=False)
        bake_mat = bpy.data.materials.new(f"__bake_ao_{tag}")
        bake_mat.use_nodes = True
        nt = bake_mat.node_tree
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        nt.nodes.active = tex_node

        orig_mats = list(f_mesh.materials)
        orig_mat_indices = [p.material_index for p in f_mesh.polygons]
        f_mesh.materials.clear()
        f_mesh.materials.append(bake_mat)

        bpy.ops.object.bake(type="AO", pass_filter=set(), margin=4, use_clear=True)

        # Save baked AO map as WebP for Three.js aoMap (UV1)
        out_img = MODELS_OUT / f"lightmap_{tag}.webp"
        img.file_format = "WEBP"
        img.filepath_raw = str(out_img)
        img.save()
        # Restore original PBR materials AND per-polygon material indices; UV0 active, UV1 kept as TEXCOORD_1
        f_mesh.materials.clear()
        for m in orig_mats:
            f_mesh.materials.append(m)
        f_mesh.polygons.foreach_set("material_index", orig_mat_indices)
        f_mesh.update()
        if len(f_mesh.uv_layers) > 0:
            f_mesh.uv_layers[0].active_render = True

        # Export selected floor chunk GLB with both UV0 & UV1 + Draco + WebP
        bpy.ops.object.select_all(action="DESELECT")
        f_obj.select_set(True)
        bpy.context.view_layer.objects.active = f_obj
        glb_path = MODELS_OUT / f"palace_interiors_{tag}.glb"
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            use_selection=True,
            export_texcoords=True,
            export_normals=True,
            export_materials="EXPORT",
            export_image_format="WEBP",
            export_image_quality=85,
            export_draco_mesh_compression_enable=True,
            export_draco_mesh_compression_level=6,
            export_yup=True,
        )
        print(f"  [FLOOR+AO] Exported {glb_path.name} ({len(f_mesh.polygons):,} faces, {glb_path.stat().st_size / 1e6:.2f} MB) + {out_img.name} ({out_img.stat().st_size / 1e3:.0f} KB)")

        bpy.data.objects.remove(f_obj, do_unlink=True)
        bpy.data.meshes.remove(f_mesh)
        bpy.data.materials.remove(bake_mat)
        bpy.data.images.remove(img)


def main():
    spec = load_levels_spec()
    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    plans = load_palace_plans(spec)
    pf = PalaceFrame(graph["palace_transform"])

    clear_scene()
    ext_faces, int_faces = build_masonry_and_openings(pf, plans)
    slab_f1_bm, ceil_f1_bm = build_first_floor_slabs(plans)

    # Dedicated clean collision proxy with smooth stair ramps (including Tower!)
    export_palace_collider(pf, plans, ext_faces, int_faces, slab_f1_bm, ceil_f1_bm)

    # Exterior Scene
    clear_scene()
    mats = create_material_palette()
    col_ext = new_collection("Palace_Exterior")
    build_palace_exterior(pf, plans, ext_faces, mats, col_ext)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "02_palace_exterior.blend"))
    export_glb(MODELS_OUT / "palace_exterior.glb")

    # Interior Scene (save master .blend, then split per-floor + bake Cycles AO lightmaps!)
    clear_scene()
    mats = create_material_palette()
    col_int = new_collection("Palace_Interiors")
    int_obj, doors_meta = build_palace_interiors(pf, plans, graph, int_faces, slab_f1_bm, ceil_f1_bm, mats, col_int)
    slab_f1_bm.free()
    ceil_f1_bm.free()
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "03_palace_interiors.blend"))
    split_and_bake_interior_floors(int_obj, pf, plans)

    # Remove obsolete monolithic palace_interiors.glb if present
    old_int = MODELS_OUT / "palace_interiors.glb"
    if old_int.exists():
        old_int.unlink()

    (MODELS_OUT / "palace_doors.json").write_text(json.dumps(doors_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[DONE] Phase 4A V4 Palace 1:1 exterior, chunked interiors & Cycles AO lightmaps complete!")


if __name__ == "__main__":
    main()
