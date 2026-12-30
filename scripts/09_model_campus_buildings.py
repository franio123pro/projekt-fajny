"""
Faza 4B: Modelowanie 1:1 pozostałych budynków kampusu PZS Nr 1 w Krzyżowicach w Blenderze 5.3
(Etap 2 i 3: Willa W11-W15, Sala Gimnastyczna SG ze sklepieniem łukowym, Stajnia KZ ze sklepieniami krzyżowymi,
Internat z 8 lukarnami i Stołówką, Oficyny GZ/CKM, Spichlerz, Park Maszynowy, Pawilon Parkowy).

Tworzy:
  - blender/04_campus_buildings.blend
  - app/public/models/campus_buildings.glb
  - app/public/models/campus_doors.json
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

PROC_DIR = ROOT / "pomiary"
MODELS_OUT = ROOT / "app" / "public" / "models"
MODELS_OUT.mkdir(parents=True, exist_ok=True)


class LocalBoxFrame:
    """Oriented local (u, v, z) frame centered at a building's LiDAR/BDOT10k centroid & principal axis."""
    def __init__(self, b: dict, yaw_override_deg: float | None = None):
        self.cx, self.cy = b["centroid"]
        self.zg = b["z_ground"]
        ang = math.radians(yaw_override_deg if yaw_override_deg is not None else b["angle_deg"])
        self.theta = ang
        self.ca, self.sa = math.cos(ang), math.sin(ang)

    def pt(self, u: float, v: float, z: float) -> Vector:
        return Vector((
            self.cx + u * self.ca - v * self.sa,
            self.cy + u * self.sa + v * self.ca,
            self.zg + z,
        ))


def add_box(bm, fr: LocalBoxFrame, u0, v0, z0, u1, v1, z1, mat_idx=0, uv_tile=2.2):
    if abs(u1 - u0) < 1e-4 or abs(v1 - v0) < 1e-4 or abs(z1 - z0) < 1e-4:
        return
    ua, ub = min(u0, u1), max(u0, u1)
    va, vb = min(v0, v1), max(v0, v1)
    za, zb = min(z0, z1), max(z0, z1)
    cs = [
        fr.pt(ua, va, za), fr.pt(ub, va, za), fr.pt(ub, vb, za), fr.pt(ua, vb, za),
        fr.pt(ua, va, zb), fr.pt(ub, va, zb), fr.pt(ub, vb, zb), fr.pt(ua, vb, zb),
    ]
    vs = [bm.verts.new(c) for c in cs]
    uv_layer = bm.loops.layers.uv.verify()
    for idxs, (w, h) in [
        ((0, 3, 2, 1), (ub - ua, vb - va)), ((4, 5, 6, 7), (ub - ua, vb - va)),
        ((0, 1, 5, 4), (ub - ua, zb - za)), ((2, 3, 7, 6), (ub - ua, zb - za)),
        ((1, 2, 6, 5), (vb - va, zb - za)), ((3, 0, 4, 7), (vb - va, zb - za)),
    ]:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        su, sv = w / uv_tile, h / uv_tile
        for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
            loop[uv_layer].uv = uv


def add_cyl(bm, fr: LocalBoxFrame, uc, vc, z0, z1, r_bot, r_top, segs=16, mat_idx=0, uv_tile=2.0):
    uv_layer = bm.loops.layers.uv.verify()
    bot = [bm.verts.new(fr.pt(uc + r_bot * math.cos(2 * math.pi * i / segs),
                              vc + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
    top = [bm.verts.new(fr.pt(uc + r_top * math.cos(2 * math.pi * i / segs),
                              vc + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mat_idx
        u0, u1 = i / segs * 4.0, (i + 1) / segs * 4.0
        v1 = (z1 - z0) / uv_tile
        for loop, uv in zip(f.loops, [(u0, 0), (u1, 0), (u1, v1), (u0, v1)]):
            loop[uv_layer].uv = uv
    if r_top > 0.02:
        ft = bm.faces.new(top)
        ft.material_index = mat_idx
    if r_bot > 0.02:
        fb = bm.faces.new(list(reversed(bot)))
        fb.material_index = mat_idx


def add_pitched_roof(bm, fr: LocalBoxFrame, u0, v0, u1, v1, z_eave, z_ridge, mat_roof, mat_gable, overhang=0.45):
    uv_layer = bm.loops.layers.uv.verify()
    ua, ub = u0 - overhang, u1 + overhang
    va, vb = v0 - overhang, v1 + overhang
    vm = 0.5 * (v0 + v1)
    p00 = bm.verts.new(fr.pt(ua, va, z_eave))
    p10 = bm.verts.new(fr.pt(ub, va, z_eave))
    p01 = bm.verts.new(fr.pt(ua, vb, z_eave))
    p11 = bm.verts.new(fr.pt(ub, vb, z_eave))
    rw = bm.verts.new(fr.pt(ua, vm, z_ridge))
    re = bm.verts.new(fr.pt(ub, vm, z_ridge))
    sl = math.hypot(vm - va, z_ridge - z_eave) / 2.2
    sp = (ub - ua) / 2.2
    for verts in [(p00, p10, re, rw), (p11, p01, rw, re)]:
        f = bm.faces.new(verts)
        f.material_index = mat_roof
        for loop, uv in zip(f.loops, [(0, 0), (sp, 0), (sp, sl), (0, sl)]):
            loop[uv_layer].uv = uv
    for verts in [(p01, p00, rw), (p10, p11, re)]:
        f = bm.faces.new(verts)
        f.material_index = mat_gable


def add_wall_with_door(bm, fr, axis, fixed, t, s0, s1, z0, z1, door_c, door_w, door_h, mat_idx, z_door_base=0.25):
    """Build wall segment with a clean walkable doorway opening."""
    da, db = door_c - door_w * 0.5, door_c + door_w * 0.5
    if axis == "u":
        add_box(bm, fr, s0, fixed - t * 0.5, z0, da, fixed + t * 0.5, z1, mat_idx)
        add_box(bm, fr, db, fixed - t * 0.5, z0, s1, fixed + t * 0.5, z1, mat_idx)
        add_box(bm, fr, da, fixed - t * 0.5, z_door_base + door_h, db, fixed + t * 0.5, z1, mat_idx)
    else:
        add_box(bm, fr, fixed - t * 0.5, s0, z0, fixed + t * 0.5, da, z1, mat_idx)
        add_box(bm, fr, fixed - t * 0.5, db, z0, fixed + t * 0.5, s1, z1, mat_idx)
        add_box(bm, fr, fixed - t * 0.5, da, z_door_base + door_h, fixed + t * 0.5, db, z1, mat_idx)


def add_quad_fit(bm, fr: LocalBoxFrame, p00, p10, p11, p01, mat_idx=0):
    vs = [bm.verts.new(fr.pt(*p)) for p in (p00, p10, p11, p01)]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    uv_l = bm.loops.layers.uv.verify()
    for loop, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        loop[uv_l].uv = uv


def add_ogee_cap(bm, fr: LocalBoxFrame, uc, vc, r_base, z_base, height, mat_dome, mat_finial, segs=20):
    profile = [(0.0, 1.06), (0.14, 1.02), (0.30, 0.86), (0.48, 0.64), (0.68, 0.38), (0.86, 0.18), (1.0, 0.03)]
    uv_l = bm.loops.layers.uv.verify()
    rings = [[bm.verts.new(fr.pt(uc + r_base * sc * math.cos(2 * math.pi * i / segs),
                                 vc + r_base * sc * math.sin(2 * math.pi * i / segs),
                                 z_base + height * fz)) for i in range(segs)] for fz, sc in profile]
    for r in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]])
            f.material_index = mat_dome
            f.smooth = True
            for loop, uv in zip(f.loops, [(i / segs * 4, r * 0.4), ((i + 1) / segs * 4, r * 0.4),
                                          ((i + 1) / segs * 4, (r + 1) * 0.4), (i / segs * 4, (r + 1) * 0.4)]):
                loop[uv_l].uv = uv
    add_cyl(bm, fr, uc, vc, z_base + height, z_base + height + 1.25, 0.05, 0.015, 8, mat_finial, 1.0)


def add_windows_row(bm, fr, axis, coord, s_positions, z_bot, z_top, w, out_sign, mat_frame, mat_glass, mat_sand):
    for sc in s_positions:
        zm = z_bot + (z_top - z_bot) * 0.64
        if axis == "u":
            y = coord + out_sign * 0.24
            add_box(bm, fr, sc - w * 0.5 - 0.14, y - 0.10, z_bot - 0.12, sc + w * 0.5 + 0.14, y + 0.10, z_bot + 0.02, mat_sand, 1.0)
            add_box(bm, fr, sc - w * 0.5 - 0.12, y - 0.08, z_top, sc + w * 0.5 + 0.12, y + 0.08, z_top + 0.14, mat_sand, 1.0)
            add_box(bm, fr, sc - w * 0.5, y - 0.05, z_bot, sc + w * 0.5, y + 0.05, z_top, mat_frame, 1.0)
            add_box(bm, fr, sc - w * 0.44, y + out_sign * 0.02 - 0.02, z_bot + 0.07, sc + w * 0.44, y + out_sign * 0.02 + 0.02, z_top - 0.07, mat_glass, 1.5)
            # Cross mullions
            add_box(bm, fr, sc - 0.03, y + out_sign * 0.03 - 0.02, z_bot + 0.05, sc + 0.03, y + out_sign * 0.03 + 0.02, z_top - 0.05, mat_frame, 1.0)
            add_box(bm, fr, sc - w * 0.46, y + out_sign * 0.03 - 0.02, zm - 0.025, sc + w * 0.46, y + out_sign * 0.03 + 0.02, zm + 0.025, mat_frame, 1.0)
        else:
            x = coord + out_sign * 0.24
            add_box(bm, fr, x - 0.10, sc - w * 0.5 - 0.14, z_bot - 0.12, x + 0.10, sc + w * 0.5 + 0.14, z_bot + 0.02, mat_sand, 1.0)
            add_box(bm, fr, x - 0.08, sc - w * 0.5 - 0.12, z_top, x + 0.08, sc + w * 0.5 + 0.12, z_top + 0.14, mat_sand, 1.0)
            add_box(bm, fr, x - 0.05, sc - w * 0.5, z_bot, x + 0.05, sc + w * 0.5, z_top, mat_frame, 1.0)
            add_box(bm, fr, x + out_sign * 0.02 - 0.02, sc - w * 0.44, z_bot + 0.07, x + out_sign * 0.02 + 0.02, sc + w * 0.44, z_top - 0.07, mat_glass, 1.5)
            add_box(bm, fr, x + out_sign * 0.03 - 0.02, sc - 0.03, z_bot + 0.05, x + out_sign * 0.03 + 0.02, sc + 0.03, z_top - 0.05, mat_frame, 1.0)
            add_box(bm, fr, x + out_sign * 0.03 - 0.02, sc - w * 0.46, zm - 0.025, x + out_sign * 0.03 + 0.02, sc + w * 0.46, zm + 0.025, mat_frame, 1.0)


def build_all_campus_buildings(buildings: list[dict], mats: dict, col):
    mat_list = [
        mats["plaster_cream"],      # 0
        mats["plaster_villa"],      # 1
        mats["plaster_gym"],        # 2
        mats["plaster_white"],      # 3
        mats["plaster_logistics"],  # 4
        mats["sandstone"],          # 5
        mats["brick_gothic"],       # 6
        mats["roof_slate"],         # 7
        mats["roof_terracotta"],    # 8
        mats["window_frame_white"], # 9
        mats["glass_window"],       # 10
        mats["parquet_oak"],        # 11
        mats["gym_parquet"],        # 12
        mats["stolowka_tiles"],     # 13
        mats["cobble_granite"],     # 14
        mats["oak_dark"],           # 15
        mats["wood_desk"],          # 16
        mats["wrought_iron"],       # 17
        mats["lamp_warm"],          # 18
        mats["mat_gym_green"],      # 19
        mats["chair_green"],        # 20
        mats["chair_orange"],       # 21
        mats["chair_red"],          # 22
        mats["steel_lab"],          # 23
        mats["stable_blue"],        # 24
        mats["chalkboard_green"],   # 25
        mats["whiteboard"],         # 26
        mats["copper_aged"],        # 27
        mats["spichlerz_plaster"],  # 28 - Real weathered Spichlerz plaster photo!
        mats["logistics_charts"],   # 29 - Real Logistics wall charts photo!
        mats["brick_vault"],        # 30 - Real red-brick vault masonry (TikTok)!
        mats["window_frame_wood"],  # 31 - Authentic dark brown heritage window frames!
        mats["sand_arena"],         # 32 - Indoor riding arena sand floor (bldg_057)!
    ]
    b_map = {b["uid"]: b for b in buildings}
    bm = bmesh.new()
    doors = []

    def reg_door(did, label, fr: LocalBoxFrame, u, v, z, yaw_off, w=1.5, h=2.5, double=True):
        p = fr.pt(u, v, z)
        doors.append({
            "id": did, "label": label,
            "hinge_world": [round(p.x, 3), round(p.y, 3), round(p.z, 3)],
            "yaw_rad": round(fr.theta + yaw_off, 4),
            "width_m": w, "height_m": h, "double": double,
        })

    # =========================================================================
    # 1. WILLA PAŁACOWA (bldg_067, ul. Główna 2b — 1:1 from NID s. 11-12 & 2006 project!)
    #    21.44 x 12.77 m, h=6.50 m (F0 + F1), ridge 12.60 m, central corridor +
    #    CENTRAL REAR SEMICIRCULAR STAIRCASE APSE (not a corner turret!).
    # =========================================================================
    bw = b_map["bldg_067"]
    fw = LocalBoxFrame(bw)
    hl, hw = 21.44 * 0.5, 12.77 * 0.5  # Exact NID s. 11-12: 21.44 x 12.77 m
    z_f0, z_f1, z_f2 = 0.30, 3.55, 6.80
    he, hr = 6.80, 12.60               # Exact 2006 project: h=6.50 above floor + 12.60m ridge
    # Ground floor slab + First floor slab + Attic floor slab (leaving stairwell open in rear apse!)
    add_box(bm, fw, -hl, -hw, -0.5, hl, hw, z_f0, 11, 2.2)
    add_box(bm, fw, -hl + 0.35, -hw + 0.35, z_f1 - 0.25, hl - 0.35, hw - 0.35, z_f1, 11, 2.2)
    add_box(bm, fw, -hl + 0.35, -hw + 0.35, z_f2 - 0.25, hl - 0.35, hw - 0.35, z_f2, 11, 2.2)

    # Outer walls with walkable main entrance centered at u=0.0, v=-hw (front portal)
    add_wall_with_door(bm, fw, "u", -hw, 0.44, -hl, hl, -0.5, he, 0.0, 1.8, 2.55, 1, z_f0)
    reg_door("door_willa_main", "Wejście do Willi (Sale W11–W15)", fw, -0.9, -hw, z_f0, 0.0, 1.8, 2.55, True)
    # Rear wall splits around central semicircular staircase apse (u in [-2.35, +2.35])
    add_box(bm, fw, -hl, hw - 0.44, -0.5, -2.35, hw, he, 1, 2.8)
    add_box(bm, fw, 2.35, hw - 0.44, -0.5, hl, hw, he, 1, 2.8)
    add_box(bm, fw, -hl, -hw, -0.5, -hl + 0.44, hw, he, 1, 2.8)
    add_box(bm, fw, hl - 0.44, -hw, -0.5, hl, hw, he, 1, 2.8)

    # Central Rear Semicircular Staircase Apse (NID s. 11-12: centered at u=0, v=hw, r=2.45 m!)
    apse_r = 2.45
    apse_segs = 12
    for si in range(apse_segs):
        a0 = math.pi * si / apse_segs
        a1 = math.pi * (si + 1) / apse_segs
        am = 0.5 * (a0 + a1)
        pu = apse_r * math.cos(am)
        pv = hw + apse_r * math.sin(am)
        add_box(bm, fw, pu - 0.36, pv - 0.36, -0.5, pu + 0.36, pv + 0.36, he + 0.35, 1, 2.2)
    # Floor of semicircular apse + Baroque ogee cupola roof over staircase apse
    add_cyl(bm, fw, 0.0, hw, -0.5, z_f0, apse_r, apse_r, 16, 11, 2.0)
    add_ogee_cap(bm, fw, 0.0, hw, apse_r + 0.15, he + 0.35, 3.20, 7, 27, segs=20)

    # Walkable curved wooden winder stairs inside the central rear apse (F0->F1 and F1->F2!)
    for flight_idx, (zb, zt) in enumerate([(z_f0, z_f1), (z_f1, z_f2)]):
        n_st = 18
        rh = (zt - zb) / n_st
        for i in range(n_st):
            ang = math.pi * (i + 0.5) / n_st
            su = 1.45 * math.cos(ang)
            sv = hw + 1.35 * math.sin(ang)
            sz = zb + (i + 1) * rh
            add_box(bm, fw, su - 0.62, sv - 0.28, sz - 0.12, su + 0.62, sv + 0.28, sz, 15, 1.2)

    # Real Interior Partition Walls from NID s. 11-12 (Central Corridor u=-1.65..+1.65 + rooms on both sides!)
    for z_fl, z_cl in [(z_f0, z_f1 - 0.25), (z_f1, z_f2 - 0.25)]:
        # Corridor side walls with 2 interior doors on each side
        add_wall_with_door(bm, fw, "v", -1.65, 0.24, -hw + 0.44, hw - 0.44, z_fl, z_cl, -2.4, 1.1, 2.2, 3, z_fl)
        add_wall_with_door(bm, fw, "v", 1.65, 0.24, -hw + 0.44, hw - 0.44, z_fl, z_cl, -2.4, 1.1, 2.2, 3, z_fl)
        # Cross dividers on West (u < -1.65) and East (u > +1.65) wings of Willa
        add_wall_with_door(bm, fw, "u", 0.0, 0.22, -hl + 0.44, -1.65, z_fl, z_cl, -5.5, 1.1, 2.2, 3, z_fl)
        add_wall_with_door(bm, fw, "u", 0.0, 0.22, 1.65, hl - 0.44, z_fl, z_cl, 5.5, 1.1, 2.2, 3, z_fl)
        add_wall_with_door(bm, fw, "v", 6.20, 0.20, -hw + 0.44, hw - 0.44, z_fl, z_cl, -2.8, 1.0, 2.2, 3, z_fl)

    # Sandstone plinth, portal surround, stringcourse & eaves cornice
    add_box(bm, fw, -hl - 0.12, -hw - 0.12, -0.5, hl + 0.12, hw + 0.12, 0.65, 5, 2.0)
    add_box(bm, fw, -hl - 0.16, -hw - 0.16, z_f1 - 0.18, hl + 0.16, hw + 0.16, z_f1 + 0.04, 5, 2.0)
    add_box(bm, fw, -hl - 0.18, -hw - 0.18, he - 0.22, hl + 0.18, hw + 0.18, he + 0.12, 5, 2.0)
    # Front entrance steps
    add_box(bm, fw, -1.2, -hw - 0.9, -0.4, 1.2, -hw, z_f0 - 0.14, 5, 1.5)
    # Windows on all 4 faces (matching NID s. 11-12 bay rhythm!)
    win_u = [-8.2, -4.4, 4.4, 8.2]
    add_windows_row(bm, fw, "u", -hw, win_u, 1.15, 2.75, 1.25, -1.0, 31, 10, 5)
    add_windows_row(bm, fw, "u", -hw, win_u, 4.40, 6.00, 1.25, -1.0, 31, 10, 5)
    add_windows_row(bm, fw, "u", hw, win_u, 1.15, 2.75, 1.25, 1.0, 31, 10, 5)
    add_windows_row(bm, fw, "u", hw, win_u, 4.40, 6.00, 1.25, 1.0, 31, 10, 5)
    add_windows_row(bm, fw, "v", -hl, [-3.2, 3.2], 1.15, 2.75, 1.25, -1.0, 31, 10, 5)
    add_windows_row(bm, fw, "v", -hl, [-3.2, 3.2], 4.40, 6.00, 1.25, -1.0, 31, 10, 5)
    add_windows_row(bm, fw, "v", hl, [-3.2, 3.2], 1.15, 2.75, 1.25, 1.0, 31, 10, 5)
    add_windows_row(bm, fw, "v", hl, [-3.2, 3.2], 4.40, 6.00, 1.25, 1.0, 31, 10, 5)
    # Dark slate roof
    add_pitched_roof(bm, fw, -hl, -hw, hl, hw, he, hr, 7, 1, 0.55)
    # Walkable Interiors inside Willa (approximate classroom layouts per TikTok cz. 2)
    add_box(bm, fw, -8.8, -5.2, z_f0, -5.2, -4.4, z_f0 + 1.05, 15, 1.2)  # Reception desk
    add_quad_fit(bm, fw, (2.2, -hw + 0.52, 4.8), (5.8, -hw + 0.52, 4.8), (5.8, -hw + 0.52, 6.1), (2.2, -hw + 0.52, 6.1), 29)
    for dx in (-7.2, -3.6, 3.8, 8.2):
        for dy in (-4.0, 2.4):
            add_box(bm, fw, dx - 0.65, dy - 0.32, z_f0 + 0.72, dx + 0.65, dy + 0.32, z_f0 + 0.78, 16, 1.2)
            add_box(bm, fw, dx - 0.65, dy - 0.32, z_f1 + 0.72, dx + 0.65, dy + 0.32, z_f1 + 0.78, 16, 1.2)
    for lu in (-6.0, 0.0, 6.0):
        add_box(bm, fw, lu - 0.7, 0.0, z_f1 - 0.32, lu + 0.7, 0.22, z_f1 - 0.26, 18, 1.0)
        add_box(bm, fw, lu - 0.7, 0.0, z_f2 - 0.32, lu + 0.7, 0.22, z_f2 - 0.26, 18, 1.0)

    # =========================================================================
    # 2. SALA GIMNASTYCZNA (bldg_066, SG — 7 WINDOW BAYS & BARREL VAULT WITH LUNETTES!)
    #    Matches NID zespol-161508.pdf s. 7-8, 27-30 (7 osi, 280 m2, kolebka z lunetami).
    # =========================================================================
    bg = b_map["bldg_066"]
    fg = LocalBoxFrame(bg)
    gl, gw = bg["length_m"] * 0.5, bg["width_m"] * 0.5  # ~14.5 x 5.1 m
    ge, gr = bg["h_eave_m"], bg["h_ridge_m"]            # ~7.24m eave, 9.31m ridge
    # Sports parquet floor (with red/white court boundary stripes!)
    add_box(bm, fg, -gl, -gw, -0.5, gl, gw, 0.25, 12, 2.4)
    add_box(bm, fg, -gl + 1.5, -gw + 1.0, 0.255, gl - 1.5, -gw + 1.08, 0.262, 22, 1.0)
    add_box(bm, fg, -gl + 1.5, gw - 1.08, 0.255, gl - 1.5, gw - 1.0, 0.262, 22, 1.0)
    add_box(bm, fg, -0.05, -gw + 1.0, 0.255, 0.05, gw - 1.0, 0.262, 3, 1.0)
    # Outer cream/warm-yellow walls with wide entrance door facing courtyard (West side!)
    add_wall_with_door(bm, fg, "u", -gw, 0.42, -gl, gl, -0.5, ge, -4.0, 2.2, 2.7, 2, 0.25)
    reg_door("door_gym_main", "Wejście do Sali Gimnastycznej (SG)", fg, -5.1, -gw, 0.25, 0.0, 2.2, 2.7, True)
    add_box(bm, fg, -gl, gw - 0.42, -0.5, gl, gw, ge, 2, 2.8)
    add_box(bm, fg, -gl, -gw, -0.5, -gl + 0.42, gw, gr - 0.3, 2, 2.8)
    add_box(bm, fg, gl - 0.42, -gw, -0.5, gl, gw, gr - 0.3, 2, 2.8)
    # Iconic Interior Barrel-Vaulted Ceiling + 6 Transverse Arched Structural Ribs + 7 Lunettes!
    n_arch = 12
    uv_l = bm.loops.layers.uv.verify()
    z_spring = 4.6
    r_vault = gw - 0.42
    for seg in range(n_arch):
        a0 = math.pi * seg / n_arch
        a1 = math.pi * (seg + 1) / n_arch
        v0, z0 = -r_vault * math.cos(a0), z_spring + r_vault * 0.72 * math.sin(a0)
        v1, z1 = -r_vault * math.cos(a1), z_spring + r_vault * 0.72 * math.sin(a1)
        p0 = bm.verts.new(fg.pt(-gl + 0.42, v0, z0))
        p1 = bm.verts.new(fg.pt(gl - 0.42, v0, z0))
        p2 = bm.verts.new(fg.pt(gl - 0.42, v1, z1))
        p3 = bm.verts.new(fg.pt(-gl + 0.42, v1, z1))
        f = bm.faces.new([p0, p3, p2, p1])  # inward facing barrel vault shell
        f.material_index = 2
        f.smooth = True
        for loop, uv in zip(f.loops, [(0, 0), (0, 1), (8, 1), (8, 0)]):
            loop[uv_l].uv = uv
    # 7 symmetrical window bays (`7 osi` per NID zespol-161508.pdf) + 6 ribs between bays + lunette hoods
    bay_span = (2.0 * (gl - 1.2)) / 7.0
    gym_bays = [-(gl - 1.2) + (i + 0.5) * bay_span for i in range(7)]
    gym_ribs = [-(gl - 1.2) + i * bay_span for i in range(1, 7)]
    for ru in gym_ribs:
        for seg in range(n_arch):
            a = math.pi * (seg + 0.5) / n_arch
            vc = -r_vault * 0.96 * math.cos(a)
            zc = z_spring + r_vault * 0.68 * math.sin(a)
            add_box(bm, fg, ru - 0.16, vc - 0.25, zc - 0.18, ru + 0.16, vc + 0.25, zc + 0.18, 5, 1.0)
        add_box(bm, fg, ru - 0.55, -0.22, z_spring + r_vault * 0.66, ru + 0.55, 0.22, z_spring + r_vault * 0.72, 18, 1.0)
    # Recessed lunette arches above all 7 window bays on both long walls
    for bu in gym_bays:
        for sgn in (-1.0, 1.0):
            add_box(bm, fg, bu - 0.95, sgn * (r_vault - 0.12) - 0.10, z_spring + 0.45,
                    bu + 0.95, sgn * (r_vault - 0.12) + 0.10, z_spring + 0.60, 5, 1.0)
    # Dark green protective wall mats along both ends + wooden gymnastic wall bars (drabinki) + basketball hoops + volleyball net!
    add_box(bm, fg, -gl + 0.44, -gw + 0.8, 0.25, -gl + 0.54, gw - 0.8, 2.25, 19, 1.5)
    add_box(bm, fg, gl - 0.54, -gw + 0.8, 0.25, gl - 0.44, gw - 0.8, 2.25, 19, 1.5)
    for sgn in (-1.0, 1.0):
        bx = sgn * (gl - 1.1)
        add_box(bm, fg, bx - 0.06, -0.95, 2.95, bx + 0.06, 0.95, 4.05, 3, 1.0)
        add_box(bm, fg, bx - sgn * 0.48, -0.24, 3.02, bx, 0.24, 3.09, 22, 0.5)
    for wu in [-8.5, -6.5, -4.5, 4.5, 6.5, 8.5]:
        add_box(bm, fg, wu - 0.45, gw - 0.60, 0.30, wu - 0.38, gw - 0.45, 2.90, 16, 1.0)
        add_box(bm, fg, wu + 0.38, gw - 0.60, 0.30, wu + 0.45, gw - 0.45, 2.90, 16, 1.0)
        for rz in [0.55 + r * 0.24 for r in range(10)]:
            add_box(bm, fg, wu - 0.40, gw - 0.56, rz, wu + 0.40, gw - 0.50, rz + 0.04, 16, 0.5)
    add_box(bm, fg, -0.04, -gw + 1.2, 0.25, 0.04, -gw + 1.32, 2.55, 17, 1.0)
    add_box(bm, fg, -0.04, gw - 1.32, 0.25, 0.04, gw - 1.2, 2.55, 17, 1.0)
    add_box(bm, fg, -0.02, -gw + 1.3, 1.45, 0.02, gw - 1.3, 2.38, 3, 1.0)
    add_windows_row(bm, fg, "u", -gw, gym_bays, 2.4, 4.6, 1.5, -1.0, 9, 10, 5)
    add_windows_row(bm, fg, "u", gw, gym_bays, 2.4, 4.6, 1.5, 1.0, 9, 10, 5)
    add_pitched_roof(bm, fg, -gl, -gw, gl, gw, ge, gr, 7, 0, 0.45)

    # =========================================================================
    # 3. STAJNIA SZKOLNA / OBORA I (bldg_055, dz. 82/39 — KZ)
    #    Matches USTALENIA.md §6, NID s. 11-12, Echo24 & TikTok:
    #    THREE AISLES, ROUND COLUMNS (okrągłe kolumny) & TRUE CROSS VAULTS!
    # =========================================================================
    bs = b_map["bldg_055"]
    fs = LocalBoxFrame(bs)
    sl, sw = bs["length_m"] * 0.5, bs["width_m"] * 0.5  # ~25.0 x 7.7 m
    se, sr = bs["h_eave_m"], bs["h_ridge_m"]            # ~6.57m eave, 9.37m ridge
    zf_st = 0.72
    add_box(bm, fs, -sl, -sw, -0.5, sl, sw, zf_st, 14, 1.8)
    add_wall_with_door(bm, fs, "v", -sl, 0.50, -sw, sw, -0.5, se, 0.0, 3.0, 3.2, 0, zf_st)
    reg_door("door_stajnia_main", "Wrota Główne Stajni Szkolnej (KZ)", fs, -sl, -1.5, zf_st, math.pi * 0.5, 3.0, 3.2, True)
    add_box(bm, fs, -sl - 1.8, -2.0, -0.4, -sl, 2.0, zf_st - 0.25, 14, 1.5)
    add_box(bm, fs, sl - 0.50, -sw, -0.5, sl, sw, se, 0, 3.0)
    add_box(bm, fs, -sl, -sw, -0.5, sl, -sw + 0.50, se, 0, 3.0)
    add_box(bm, fs, -sl, sw - 0.50, -0.5, sl, sw, se, 0, 3.0)
    add_box(bm, fs, -sl + 0.5, -sw + 0.5, 5.20, sl - 0.5, sw - 0.5, 5.45, 30, 2.5)
    # Two rows of ROUND columns (r=0.24 m) with molded stone plinths & capitals + vaulted brick ribs across all 3 aisles!
    col_us = [-20.0, -15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0, 20.0]
    for pu in col_us:
        for pv in (-2.45, 2.45):
            # Square stone plinth base + round stone/plaster shaft + flared Doric capital
            add_box(bm, fs, pu - 0.34, pv - 0.34, zf_st, pu + 0.34, pv + 0.34, zf_st + 0.42, 5, 1.2)
            add_cyl(bm, fs, pu, pv, zf_st + 0.42, 4.35, 0.24, 0.21, 16, 0, 1.8)
            add_cyl(bm, fs, pu, pv, 4.35, 4.62, 0.21, 0.34, 16, 5, 1.2)
            add_box(bm, fs, pu - 0.38, pv - 0.38, 4.62, pu + 0.38, pv + 0.38, 4.78, 5, 1.0)
        # Transverse arched vault ribs across center aisle & both side aisles
        for va, vb in [(-sw + 0.50, -2.45), (-2.45, 2.45), (2.45, sw - 0.50)]:
            for ai in range(6):
                ang = math.pi * (ai + 0.5) / 6.0
                av = va + (vb - va) * (ai + 0.5) / 6.0
                az = 4.45 + 0.72 * math.sin(ang)
                add_box(bm, fs, pu - 0.18, av - 0.32, az - 0.12, pu + 0.18, av + 0.32, 5.20, 30, 1.5)
        add_box(bm, fs, pu - 0.35, -0.25, 4.55, pu + 0.35, 0.25, 4.65, 18, 1.0)
    # Longitudinal arcade ribs connecting consecutive round columns
    for i in range(len(col_us) - 1):
        ua, ub = col_us[i], col_us[i + 1]
        for pv in (-2.45, 2.45):
            for ai in range(6):
                ang = math.pi * (ai + 0.5) / 6.0
                au = ua + (ub - ua) * (ai + 0.5) / 6.0
                az = 4.45 + 0.68 * math.sin(ang)
                add_box(bm, fs, au - 0.38, pv - 0.16, az - 0.12, au + 0.38, pv + 0.16, 5.20, 30, 1.5)
    # Horse box wooden partitions & blue-trimmed stable doors on both sides of central aisle!
    for bu in [-22.5, -17.5, -12.5, -7.5, -2.5, 2.5, 7.5, 12.5, 17.5, 22.5]:
        for side in (-1.0, 1.0):
            add_box(bm, fs, bu - 0.08, side * 2.55, zf_st, bu + 0.08, side * (sw - 0.55), zf_st + 1.95, 15, 1.5)
            if bu < 20.0:
                add_box(bm, fs, bu + 0.2, side * 2.46 - 0.08, zf_st, bu + 4.8, side * 2.46 + 0.08, zf_st + 1.25, 15, 1.5)
                add_box(bm, fs, bu + 0.2, side * 2.46 - 0.06, zf_st + 1.25, bu + 4.8, side * 2.46 + 0.06, zf_st + 2.05, 24, 1.2)
    add_windows_row(bm, fs, "u", -sw, [-18, -12, -6, 0, 6, 12, 18], 2.2, 3.5, 1.4, -1.0, 9, 10, 5)
    add_windows_row(bm, fs, "u", sw, [-18, -12, -6, 0, 6, 12, 18], 2.2, 3.5, 1.4, 1.0, 9, 10, 5)
    add_pitched_roof(bm, fs, -sl, -sw, sl, sw, se, sr, 8, 6, 0.45)

    # =========================================================================
    # 4. INTERNAT I STOŁÓWKA (bldg_010 + bldg_104 — 65m long, 8 dormers, checkered Stołówka!)
    #    Matches internat_02/03/12.jpg & stolowka1/2/3.jpg!
    # =========================================================================
    bi = b_map["bldg_010"]
    fi = LocalBoxFrame(bi)
    il, iw = bi["length_m"] * 0.5, bi["width_m"] * 0.5  # ~32.5 x 6.5 m
    ie, ir = bi["h_eave_m"], bi["h_ridge_m"]            # ~7.3m eave, 12.03m ridge
    # Ground floor (Stołówka on South half + Dormitory corridor/rooms on North half)
    add_box(bm, fi, -il, -iw, -0.5, il, iw, 0.28, 13, 1.8)  # Checkered beige/brown Stołówka floor
    add_box(bm, fi, -il + 0.4, -iw + 0.4, 3.65, il - 0.4, iw - 0.4, 3.90, 11, 2.2)  # 1st floor
    add_box(bm, fi, -il + 0.4, -iw + 0.4, ie - 0.15, il - 0.4, iw - 0.4, ie + 0.10, 11, 2.2)  # Attic floor
    # Outer walls with walkable main entrance facing courtyard!
    add_wall_with_door(bm, fi, "u", -iw, 0.42, -il, il, -0.5, ie, 12.0, 2.0, 2.6, 0, 0.28)
    reg_door("door_internat_main", "Wejście Główne do Internatu i Stołówki", fi, 11.0, -iw, 0.28, 0.0, 2.0, 2.6, True)
    add_box(bm, fi, -il, iw - 0.42, -0.5, il, iw, ie, 0, 3.0)
    add_box(bm, fi, -il, -iw, -0.5, -il + 0.42, iw, ie, 0, 3.0)
    add_box(bm, fi, il - 0.42, -iw, -0.5, il, iw, ie, 0, 3.0)
    # 13 Window bays on BOTH long facades (exact match to internat_12.jpg!)
    win_int = [-27 + i * 4.5 for i in range(13)]
    add_windows_row(bm, fi, "u", -iw, win_int, 1.10, 2.65, 1.45, -1.0, 9, 10, 5)
    add_windows_row(bm, fi, "u", -iw, win_int, 4.55, 6.10, 1.45, -1.0, 9, 10, 5)
    add_windows_row(bm, fi, "u", iw, win_int, 1.10, 2.65, 1.45, 1.0, 9, 10, 5)
    add_windows_row(bm, fi, "u", iw, win_int, 4.55, 6.10, 1.45, 1.0, 9, 10, 5)
    add_pitched_roof(bm, fi, -il, -iw, il, iw, ie, ir, 7, 0, 0.45)
    # Iconic Row of 8 Roof Dormers on BOTH sides of Internat roof (clearly visible on Orto 2025 & internat_02.jpg!)
    for du in [-24.5 + i * 7.0 for i in range(8)]:
        for side in (-1.0, 1.0):
            dv = side * (iw - 1.1)
            add_box(bm, fi, du - 1.05, dv - 1.1, ie + 0.3, du + 1.05, dv + 1.1, ie + 2.4, 0, 2.0)
            add_box(bm, fi, du - 0.7, dv + side * 1.12 - 0.05, ie + 0.7, du + 0.7, dv + side * 1.12 + 0.05, ie + 2.0, 9, 1.0)
            add_box(bm, fi, du - 1.2, dv - 1.25, ie + 2.4, du + 1.2, dv + 1.25, ie + 2.95, 7, 1.5)
    # Stołówka Interior (matching stolowka1/2/3.jpg: gold-cream columns + tables + colorful green/orange/red chairs!)
    for cu in (4.0, 10.0, 16.0, 22.0):
        add_cyl(bm, fi, cu, 0.0, 0.28, 3.65, 0.22, 0.22, 12, 2, 1.5)
    for tu in (6.0, 10.5, 15.0, 19.5, 24.0):
        for tv in (-3.2, 2.8):
            add_box(bm, fi, tu - 0.85, tv - 0.65, 1.00, tu + 0.85, tv + 0.65, 1.07, 16, 1.0)
            add_box(bm, fi, tu - 0.1, tv - 0.1, 0.28, tu + 0.1, tv + 0.1, 1.00, 17, 1.0)
            for ci, (cx, cy) in enumerate([(-0.5, -0.9), (0.5, -0.9), (-0.5, 0.9), (0.5, 0.9)]):
                cmat = [20, 21, 22][int(abs(tu) + ci) % 3]
                add_box(bm, fi, tu + cx - 0.2, tv + cy - 0.2, 0.72, tu + cx + 0.2, tv + cy + 0.2, 0.78, cmat, 1.0)
        add_box(bm, fi, tu - 0.5, -0.25, 3.55, tu + 0.5, 0.25, 3.64, 18, 1.0)
    # Internat Dorm Rooms partition wall & sample furnished rooms on North half (u < 0)
    add_wall_with_door(bm, fi, "v", 0.0, 0.28, -iw + 0.4, iw - 0.4, 0.28, 3.65, 0.0, 1.6, 2.4, 0, 0.28)
    for du in (-24.0, -16.0, -8.0):
        add_box(bm, fi, du - 0.12, 0.8, 0.28, du + 0.12, iw - 0.4, 3.65, 3, 2.5)
        add_box(bm, fi, du + 1.0, 2.2, 0.28, du + 3.0, 3.2, 0.78, 22, 1.2)  # Dorm bed
        add_box(bm, fi, du + 4.5, 2.2, 0.28, du + 6.5, 3.2, 0.78, 22, 1.2)
        add_box(bm, fi, du + 3.2, 4.4, 1.02, du + 4.8, 5.4, 1.08, 16, 1.0)  # Room table

    # =========================================================================
    # 5. OFICYNY GZ (bldg_023) & CKM (bldg_061) + INTERNAT ANNEX (bldg_104)
    # =========================================================================
    for uid, door_id, door_lbl, furn_type in [
        ("bldg_023", "door_gz_main", "Gabinet Zabiegowy i Laboratorium Wet. (GZ)", "vet"),
        ("bldg_061", "door_ckm_main", "Pracownia CKM / Służba Pięter", "hotel"),
        ("bldg_104", "door_int_annex", "Przybudówka Internatu", "none"),
    ]:
        bo = b_map[uid]
        fo = LocalBoxFrame(bo)
        ol, ow = bo["length_m"] * 0.5, bo["width_m"] * 0.5
        oe, orid = bo["h_eave_m"], bo["h_ridge_m"]
        add_box(bm, fo, -ol, -ow, -0.5, ol, ow, 0.28, 11, 2.0)
        add_wall_with_door(bm, fo, "u", -ow, 0.40, -ol, ol, -0.5, oe, 0.0, 1.6, 2.5, 0, 0.28)
        reg_door(door_id, door_lbl, fo, -0.8, -ow, 0.28, 0.0, 1.6, 2.5, True)
        add_box(bm, fo, -ol, ow - 0.40, -0.5, ol, ow, oe, 0, 2.8)
        add_box(bm, fo, -ol, -ow, -0.5, -ol + 0.40, ow, oe, 0, 2.8)
        add_box(bm, fo, ol - 0.40, -ow, -0.5, ol, ow, oe, 0, 2.8)
        add_box(bm, fo, -ol + 0.4, -ow + 0.4, 3.65, ol - 0.4, ow - 0.4, 3.85, 3, 2.5)
        add_windows_row(bm, fo, "u", -ow, [-ol * 0.55, ol * 0.55], 1.1, 2.6, 1.3, -1.0, 9, 10, 5)
        add_windows_row(bm, fo, "u", ow, [-ol * 0.55, 0.0, ol * 0.55], 1.1, 2.6, 1.3, 1.0, 9, 10, 5)
        add_pitched_roof(bm, fo, -ol, -ow, ol, ow, oe, orid, 8 if uid == "bldg_023" else 7, 0, 0.45)
        if furn_type == "vet":
            # Stainless steel vet exam tables + lab counter (GZ!)
            for tx in (-2.5, 2.5):
                add_box(bm, fo, tx - 0.9, -1.0, 1.05, tx + 0.9, 0.2, 1.14, 23, 1.0)
                add_box(bm, fo, tx - 0.15, -0.5, 0.28, tx + 0.15, -0.2, 1.05, 23, 1.0)
            add_box(bm, fo, -4.5, ow - 1.3, 0.28, 4.5, ow - 0.45, 1.15, 3, 1.5)
            add_box(bm, fo, -1.5, -0.5, 3.55, 1.5, 0.5, 3.64, 18, 1.0)
        elif furn_type == "hotel":
            add_box(bm, fo, -3.5, -1.5, 0.28, 3.5, -0.5, 1.35, 15, 1.2)
            add_box(bm, fo, -1.5, 1.5, 0.28, 1.5, 3.6, 0.85, 22, 1.2)
            add_box(bm, fo, -1.5, -0.5, 3.55, 1.5, 0.5, 3.64, 18, 1.0)

    # =========================================================================
    # 5B. KRYTA UJEŻDŻALNIA ("TARANT", bldg_057 — WALKABLE INDOOR RIDING HALL!)
    # =========================================================================
    if "bldg_057" in b_map:
        bu = b_map["bldg_057"]
        fu = LocalBoxFrame(bu)
        ul, uw = bu["length_m"] * 0.5, bu["width_m"] * 0.5
        ue, ur = bu["h_eave_m"], bu["h_ridge_m"]
        add_box(bm, fu, -ul, -uw, -0.5, ul, uw, 0.20, 32, 3.5)  # Sand riding arena floor
        add_wall_with_door(bm, fu, "v", -ul, 0.45, -uw, uw, -0.5, ue, 0.0, 3.6, 3.4, 0, 0.20)
        reg_door("door_ujezdzalnia_main", "Wrota Krytej Ujeżdżalni (przybliżenie)", fu, -ul, -1.8, 0.20, math.pi * 0.5, 3.6, 3.4, True)
        add_box(bm, fu, ul - 0.45, -uw, -0.5, ul, uw, ue, 0, 3.0)
        add_box(bm, fu, -ul, -uw, -0.5, ul, -uw + 0.45, ue, 0, 3.0)
        add_box(bm, fu, -ul, uw - 0.45, -0.5, ul, uw, ue, 0, 3.0)
        # Wooden perimeter kick-boards (banda ujeżdżalni) + exposed timber trusses
        add_box(bm, fu, -ul + 0.5, -uw + 0.48, 0.20, ul - 0.5, -uw + 0.62, 1.55, 15, 2.0)
        add_box(bm, fu, -ul + 0.5, uw - 0.62, 0.20, ul - 0.5, uw - 0.48, 1.55, 15, 2.0)
        for tu in [-ul + 6.0 + i * 7.5 for i in range(int((2.0 * ul - 12.0) / 7.5) + 1)]:
            add_box(bm, fu, tu - 0.14, -uw + 0.45, ue - 0.35, tu + 0.14, uw - 0.45, ue - 0.05, 15, 1.8)
            add_box(bm, fu, tu - 0.5, -0.2, ue - 0.42, tu + 0.5, 0.2, ue - 0.35, 18, 1.0)
        add_pitched_roof(bm, fu, -ul, -uw, ul, uw, ue, ur, 7, 0, 0.40)

    # =========================================================================
    # 5C. PAWILON PARKOWY (bldg_071, ok. 1857 — 1:1 from dokumentacja/nid/pawilon-161526.pdf!)
    #     5.23 x 5.37 m (31 m2, 124 m3), h=3.70 m, shallow gable roof with projecting eaves,
    #     red-brick corner pilasters, Neo-Gothic pointed-arch gable window & wooden gable boarding!
    # =========================================================================
    if "bldg_071" in b_map:
        bp = b_map["bldg_071"]
        fp = LocalBoxFrame(bp)
        pl, pw = 5.23 * 0.5, 5.37 * 0.5  # Exact NID 161526 plan: 5.23 x 5.37 m
        pe, pr = 3.70, 4.95              # Wall height h=3.70 m, shallow gable ridge 4.95 m
        # Stone/earthen floor slab + wooden interior ceiling
        add_box(bm, fp, -pl, -pw, -0.45, pl, pw, 0.18, 14, 1.8)
        add_box(bm, fp, -pl + 0.36, -pw + 0.36, pe - 0.18, pl - 0.36, pw - 0.36, pe, 15, 1.8)
        # Walkable doorway on side wall (1:120 plan page 1) + 3 solid plastered masonry walls
        add_wall_with_door(bm, fp, "u", -pw, 0.42, -pl, pl, -0.45, pe, 0.0, 1.00, 2.20, 1, 0.18)
        reg_door("door_pawilon_parkowy", "Pawilon Parkowy (ok. 1857, NID 161526)", fp, -0.50, -pw, 0.18, 0.0, 1.00, 2.20, False)
        add_box(bm, fp, -pl, pw - 0.42, -0.45, pl, pw, pe, 1, 2.4)
        add_box(bm, fp, -pl, -pw, -0.45, -pl + 0.42, pw, pe, 1, 2.4)
        add_box(bm, fp, pl - 0.42, -pw, -0.45, pl, pw, pe, 1, 2.4)
        # Exposed red-brick corner pilasters & brick plinth/cornice trim (matches photo 1 of NID 161526)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                px0 = sx * pl - (0.48 if sx > 0 else 0.04)
                px1 = sx * pl + (0.04 if sx > 0 else 0.48)
                py0 = sy * pw - (0.48 if sy > 0 else 0.04)
                py1 = sy * pw + (0.04 if sy > 0 else 0.48)
                add_box(bm, fp, px0, py0, -0.35, px1, py1, pe + 0.04, 6, 1.4)
        # Iconic Neo-Gothic pointed-arch window (okno ostrołukowe) on East (+u) facade with brick surround
        wx = pl + 0.04
        add_box(bm, fp, wx - 0.10, -0.78, 0.72, wx + 0.06, -0.62, 2.15, 6, 1.2)
        add_box(bm, fp, wx - 0.10, 0.62, 0.72, wx + 0.06, 0.78, 2.15, 6, 1.2)
        add_box(bm, fp, wx - 0.10, -0.82, 0.58, wx + 0.08, 0.82, 0.74, 5, 1.2)
        # Stepped pointed-arch brick hood & recessed dark-wood Gothic mullion + glass
        for k, (hw_a, za, zb) in enumerate([(0.72, 2.15, 2.42), (0.56, 2.42, 2.68), (0.36, 2.68, 2.90), (0.16, 2.90, 3.06)]):
            add_box(bm, fp, wx - 0.08, -hw_a, za, wx + 0.06, -hw_a + 0.16, zb, 6, 1.2)
            add_box(bm, fp, wx - 0.08, hw_a - 0.16, za, wx + 0.06, hw_a, zb, 6, 1.2)
        add_box(bm, fp, wx - 0.12, -0.58, 0.76, wx - 0.04, 0.58, 2.70, 10, 1.5)
        add_box(bm, fp, wx - 0.10, -0.03, 0.76, wx - 0.02, 0.03, 2.82, 31, 1.0)
        # Shallow gable roof with wide projecting eaves (0.55 m) & vertical wooden gable boarding (mat 15)
        add_pitched_roof(bm, fp, -pl, -pw, pl, pw, pe, pr, 7, 15, 0.55)

    # =========================================================================
    # 6. REMAINING HISTORIC & FARM CAMPUS BUILDINGS (Spichlerz, Garaże, Kaplica)
    # =========================================================================
    secondary = [
        ("bldg_012", 28, 8, True),  # Spichlerz (tall 16.6m historic granary with real weathered ochre plaster & stepped gable!)
        ("bldg_064", 0, 7, False),  # Budynek gospodarczy / zaplecze
        ("bldg_137", 6, 7, False),  # Park maszynowy / garaże
        ("bldg_138", 6, 7, False),  # Park maszynowy / garaże
        ("bldg_139", 6, 7, False),  # Park maszynowy / garaże
        ("bldg_027", 6, 7, False),  # Kaplica grobowa w parku!
        ("bldg_031", 0, 7, False),
        ("bldg_006", 0, 7, False),
    ]
    for uid, w_mat, r_mat, stepped_gable in secondary:
        if uid not in b_map:
            continue
        bx = b_map[uid]
        fx = LocalBoxFrame(bx)
        xl, xw = bx["length_m"] * 0.5, bx["width_m"] * 0.5
        xe, xr = bx["h_eave_m"], bx["h_ridge_m"]
        add_box(bm, fx, -xl, -xw, -0.5, xl, xw, xe, w_mat, 3.0)
        add_pitched_roof(bm, fx, -xl, -xw, xl, xw, xe, xr, r_mat, w_mat, 0.35)
        if stepped_gable:
            # Iconic stepped gable of historic Krzyżowice Granary (Krzyżowice6.k.o.JPG!)
            for step_i, (zf, wf) in enumerate([(0.0, 1.0), (0.33, 0.72), (0.66, 0.42)]):
                za = xe + (xr - xe) * zf
                zb = xe + (xr - xe) * (zf + 0.36)
                add_box(bm, fx, -xl - 0.35, -xw * wf, za, -xl + 0.15, xw * wf, zb, w_mat, 2.5)
                add_box(bm, fx, xl - 0.15, -xw * wf, za, xl + 0.35, xw * wf, zb, w_mat, 2.5)
        # Windows on larger farm/park buildings
        if xl > 6.0 and xe > 4.0:
            n_w = max(2, int(xl / 3.5))
            pos = [-xl * 0.75 + i * (1.5 * xl / max(1, n_w - 1)) for i in range(n_w)]
            add_windows_row(bm, fx, "u", -xw, pos, 1.4, min(xe - 0.6, 2.9), 1.2, -1.0, 9, 10, 5)
            add_windows_row(bm, fx, "u", xw, pos, 1.4, min(xe - 0.6, 2.9), 1.2, 1.0, 9, 10, 5)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Campus_Buildings_1to1")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Campus_Buildings_1to1", mesh)
    for m in mat_list:
        obj.data.materials.append(m)
    col.objects.link(obj)
    print(f"  [BLENDER] Built Campus_Buildings_1to1 ({len(mesh.polygons):,} faces, {len(doors)} doors)")
    return obj, doors


def export_campus_collider(campus_obj, buildings: list[dict], doors: list[dict]):
    """Export lightweight `campus_collider.glb` (campus structural mesh + smooth curved ramps over
    Willa's winder stairs F0->F1->F2 + smooth threshold ramps at every campus building entrance)."""
    b_map = {b["uid"]: b for b in buildings}
    bm = bmesh.new()
    bm.from_mesh(campus_obj.data)

    def add_quad_ramp(fr: LocalBoxFrame, p00, p10, p11, p01, thick=0.08):
        top = [bm.verts.new(fr.pt(*p)) for p in (p00, p10, p11, p01)]
        bot = [bm.verts.new(fr.pt(p[0], p[1], p[2] - thick)) for p in (p00, p10, p11, p01)]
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

    # Smooth curved walk ramps over Willa's semicircular apse stairs (F0->F1 & F1->F2)
    bw = b_map["bldg_067"]
    fw = LocalBoxFrame(bw)
    hw = 12.77 * 0.5
    for zb, zt in [(0.30, 3.55), (3.55, 6.80)]:
        segs = 14
        r_in, r_out = 0.65, 2.20
        for i in range(segs):
            a0 = math.pi * i / segs
            a1 = math.pi * (i + 1) / segs
            za = zb + (zt - zb) * (i / segs)
            zb_s = zb + (zt - zb) * ((i + 1) / segs)
            add_quad_ramp(
                fw,
                (r_in * math.cos(a0), hw + r_in * math.sin(a0), za),
                (r_out * math.cos(a0), hw + r_out * math.sin(a0), za),
                (r_out * math.cos(a1), hw + r_out * math.sin(a1), zb_s),
                (r_in * math.cos(a1), hw + r_in * math.sin(a1), zb_s),
            )

    # Smooth entry threshold ramps at every campus building door
    for d in doors:
        hx, hy, hz = d["hinge_world"]
        yaw = d["yaw_rad"]
        w = d["width_m"]
        # Door runs along (cos(yaw), sin(yaw)) from hinge; outward normal is perpendicular
        dx, dy = math.cos(yaw), math.sin(yaw)
        nx, ny = -dy, dx
        for sgn in (-1.0, 1.0):
            p00 = Vector((hx - dx * 0.25, hy - dy * 0.25, hz))
            p10 = Vector((hx + dx * (w + 0.25), hy + dy * (w + 0.25), hz))
            p11 = Vector((p10.x + nx * sgn * 1.25, p10.y + ny * sgn * 1.25, hz - 0.45))
            p01 = Vector((p00.x + nx * sgn * 1.25, p00.y + ny * sgn * 1.25, hz - 0.45))
            vs = [bm.verts.new(p) for p in (p00, p10, p11, p01)]
            try:
                bm.faces.new(vs)
            except ValueError:
                pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    c_mesh = bpy.data.meshes.new("Campus_Collider")
    bm.to_mesh(c_mesh)
    bm.free()
    c_obj = bpy.data.objects.new("Campus_Collider", c_mesh)
    bpy.context.scene.collection.objects.link(c_obj)
    bpy.ops.object.select_all(action="DESELECT")
    c_obj.select_set(True)
    bpy.context.view_layer.objects.active = c_obj

    c_glb = MODELS_OUT / "campus_collider.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(c_glb),
        export_format="GLB",
        use_selection=True,
        export_texcoords=False,
        export_normals=False,
        export_materials="NONE",
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_yup=True,
    )
    print(f"  [COLLIDER] Exported {c_glb.name} ({len(c_mesh.polygons):,} faces, {c_glb.stat().st_size / 1e6:.2f} MB)")
    bpy.data.objects.remove(c_obj, do_unlink=True)
    bpy.data.meshes.remove(c_mesh)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    buildings = json.loads((PROC_DIR / "campus_buildings_measured.json").read_text(encoding="utf-8"))
    mats = create_material_palette()
    col = bpy.data.collections.new("Campus_Buildings")
    bpy.context.scene.collection.children.link(col)

    campus_obj, doors = build_all_campus_buildings(buildings, mats, col)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "04_campus_buildings.blend"))

    glb_path = MODELS_OUT / "campus_buildings.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="WEBP",
        export_image_quality=85,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_yup=True,
    )
    export_campus_collider(campus_obj, buildings, doors)
    (MODELS_OUT / "campus_doors.json").write_text(json.dumps(doors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [GLB] Exported {glb_path.name} ({glb_path.stat().st_size / 1e6:.2f} MB)")
    print("[DONE] Phase 4B campus buildings complete!")


if __name__ == "__main__":
    main()
