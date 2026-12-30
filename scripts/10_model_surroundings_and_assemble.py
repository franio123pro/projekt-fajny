"""
Faza 4C: Otoczenie 1:1 (stan aktualny 2025/2026), 514 rzeczywistych drzew z LiDARu,
rewitalizacja dziedzińca (kostka granitowa, ławki, latarnie, tablica Park Krzyżowice),
parter bukszpanowy, staw parkowy, boisko wielofunkcyjne, plac jazdy konnej,
sąsiedni Zespół Szkół Specjalnych (ul. Ogrodowa, 2025/2026) i okoliczne budynki wsi Krzyżowice.

Tworzy:
  - blender/05_surroundings_park.blend
  - blender/99_master_assembly.blend
  - app/public/models/terrain_surroundings.glb
  - app/public/models/park_trees.glb
  - blender/renders/*.png (rendery weryfikacyjne z Blendera!)
"""
import json
import math
import sys
from pathlib import Path
import numpy as np
import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from blender_materials import create_material_palette, get_pbr_material

PROC_DIR = ROOT / "data" / "processed"
POMIARY_DIR = ROOT / "pomiary"
GRAPH_PATH = ROOT / "docs" / "rooms_graph.json"
MODELS_OUT = ROOT / "app" / "public" / "models"
RENDERS_OUT = ROOT / "blender" / "renders"
MODELS_OUT.mkdir(parents=True, exist_ok=True)
RENDERS_OUT.mkdir(parents=True, exist_ok=True)


def load_nmt_sampler():
    gz = np.load(POMIARY_DIR / "nmt_grid_z.npy")
    ny, nx = gz.shape
    half = 260.0
    step = (2.0 * half) / (nx - 1)

    def sample(x: float, y: float) -> float:
        ix = int(np.clip(round((x + half) / step), 0, nx - 1))
        iy = int(np.clip(round((y + half) / step), 0, ny - 1))
        return float(gz[iy, ix])

    return sample


def add_world_box(bm, x0, y0, z0, x1, y1, z1, mat_idx=0, uv_tile=2.0):
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    za, zb = min(z0, z1), max(z0, z1)
    cs = [
        (xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za),
        (xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb),
    ]
    vs = [bm.verts.new(c) for c in cs]
    uv_l = bm.loops.layers.uv.verify()
    for idxs, (w, h) in [
        ((0, 3, 2, 1), (xb - xa, yb - ya)), ((4, 5, 6, 7), (xb - xa, yb - ya)),
        ((0, 1, 5, 4), (xb - xa, zb - za)), ((2, 3, 7, 6), (xb - xa, zb - za)),
        ((1, 2, 6, 5), (yb - ya, zb - za)), ((3, 0, 4, 7), (yb - ya, zb - za)),
    ]:
        f = bm.faces.new([vs[i] for i in idxs])
        f.material_index = mat_idx
        su, sv = w / uv_tile, h / uv_tile
        for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
            loop[uv_l].uv = uv


def add_poly_prism(bm, ring_xy, z0, z1, mat_idx=0, uv_tile=3.0):
    if len(ring_xy) < 3:
        return
    if ring_xy[0] == ring_xy[-1]:
        ring_xy = ring_xy[:-1]
    if len(ring_xy) < 3:
        return
    # Ensure CCW orientation
    area2 = sum(ring_xy[i][0] * ring_xy[(i + 1) % len(ring_xy)][1] - ring_xy[(i + 1) % len(ring_xy)][0] * ring_xy[i][1]
                for i in range(len(ring_xy)))
    if area2 < 0:
        ring_xy = list(reversed(ring_xy))
    uv_l = bm.loops.layers.uv.verify()
    bot = [bm.verts.new((x, y, z0)) for x, y in ring_xy]
    top = [bm.verts.new((x, y, z1)) for x, y in ring_xy]
    try:
        ft = bm.faces.new(top)
        ft.material_index = mat_idx
        for loop, (x, y) in zip(ft.loops, ring_xy):
            loop[uv_l].uv = (x / uv_tile, y / uv_tile)
    except Exception:
        pass
    n = len(ring_xy)
    dz = (z1 - z0) / uv_tile
    for i in range(n):
        j = (i + 1) % n
        seg_l = math.hypot(ring_xy[j][0] - ring_xy[i][0], ring_xy[j][1] - ring_xy[i][1]) / uv_tile
        try:
            f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mat_idx
            for loop, uv in zip(f.loops, [(0, 0), (seg_l, 0), (seg_l, dz), (0, dz)]):
                loop[uv_l].uv = uv
        except Exception:
            pass


def build_surroundings(graph, buildings, vectors, sample_z, mats, col):
    # 1. Exact LiDAR NMT Terrain with 4096px 2025 Ortofotomapa
    obj_path = PROC_DIR / "terrain_nmt.obj"
    orto_path = POMIARY_DIR / "ortofoto_2025_520m.jpg"
    bpy.ops.wm.obj_import(filepath=str(obj_path), forward_axis="Y", up_axis="Z")
    mat_ter = get_pbr_material("Mat_Terrain_Orto2025", (1, 1, 1, 1), roughness=0.92)
    nt = mat_ter.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(orto_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    terrain_objs = []
    for o in list(bpy.context.selected_objects):
        o.name = "Terrain_NMT_Orto2025"
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(mat_ter)
        terrain_objs.append(o)

    # Depress raw NMT terrain cleanly inside the courtyard footprint so wall-to-wall cobblestones & sandstone walkways never clip!
    tr_nmt = graph["palace_transform"]
    ox_t, oy_t, _ = tr_nmt["origin_world"]
    vxx_t, vxy_t = tr_nmt["vx"]
    vyx_t, vyy_t = tr_nmt["vy"]
    cy_sample_zs = [
        sample_z(ox_t + u * vxx_t + v * vyx_t, oy_t + u * vxy_t + v * vyy_t)
        for u in (12.0, 20.0, 25.0, 32.0, 39.0) for v in (13.0, 20.0, 28.0, 35.0)
    ]
    z_cy_target = max(-0.10, min(0.02, max(cy_sample_zs) + 0.08))
    for to in terrain_objs:
        if to.type == "MESH":
            for v in to.data.vertices:
                dx = v.co.x - ox_t
                dy = v.co.y - oy_t
                u_loc = dx * vxx_t + dy * vxy_t
                v_loc = dx * vyx_t + dy * vyy_t
                if 9.2 <= u_loc <= 41.5 and 11.0 <= v_loc <= 39.2:
                    v.co.z = min(v.co.z, z_cy_target - 0.30)
            to.data.update()

    # 2. Detailed Campus Grounds, Revitalized Courtyard, Sports Pitch, Riding Arena, ZSS 2025/2026 & Village Houses
    mat_list = [
        mats["cobble_granite"],  # 0
        mats["pitch_red"],       # 1
        mats["plaster_white"],   # 2
        mats["wrought_iron"],    # 3
        mats["sand_arena"],      # 4
        mats["hedge_boxwood"],   # 5
        mats["water_pond"],      # 6
        mats["oak_dark"],        # 7
        mats["sandstone"],       # 8
        mats["lamp_warm"],       # 9
        mats["plaster_cream"],   # 10
        mats["roof_terracotta"], # 11
        mats["roof_slate"],      # 12
        mats["brick_gothic"],    # 13
        mats["asphalt"],         # 14
        mats["steel_lab"],       # 15
        mats["glass_window"],    # 16
        mats["chair_green"],     # 17
        mats["park_map_board"],  # 18 - REAL Park Krzyżowice botanical map board photo (Krzyżowice13.k.o.JPG!)
    ]
    bm = bmesh.new()
    tr = graph["palace_transform"]
    ox, oy, oz = tr["origin_world"]
    vx_x, vx_y = tr["vx"]
    vy_x, vy_y = tr["vy"]

    def pal_pt(u, v):
        x = ox + u * vx_x + v * vy_x
        y = oy + u * vx_y + v * vy_y
        return x, y, sample_z(x, y)

    # A) 2025/2026 REVITALIZED GRANITE COURTYARD & WALKWAYS (SP-PZP.272.21.61.2025.PL.II!)
    # Wall-to-wall horseshoe courtyard cobblestone plaza (u=10.35..40.35, v=11.95..38.0) raised cleanly above undulating NMT
    # Sample max terrain Z across courtyard so zero raw grey NMT pokes through, capped below z_g - 0.30 (0.05m) so steps stay clear!
    cy_zs = [pal_pt(u, v)[2] for u in (12.0, 20.0, 25.0, 32.0, 39.0) for v in (13.0, 20.0, 28.0, 35.0)]
    z_cy_top = min(0.02, max(cy_zs) + 0.09)
    c_poly = [pal_pt(10.35, 11.95)[:2], pal_pt(40.35, 11.95)[:2], pal_pt(40.35, 38.0)[:2], pal_pt(10.35, 38.0)[:2]]
    add_poly_prism(bm, c_poly, z_cy_top - 0.45, z_cy_top, 0, 2.2)

    # Pale sandstone flagstone border walkways along West, South & East courtyard walls (matching SM Krzyżowice pałac 2019.jpg!)
    flag_runs = [
        (10.42, 11.72, 12.10, 23.40),   # West wing courtyard walkway (south of west bay)
        (10.42, 11.72, 28.05, 35.10),   # West wing courtyard walkway (north of west bay)
        (11.72, 17.65, 12.10, 13.35),   # South courtyard walkway (west of stair bay)
        (26.30, 39.05, 12.05, 13.35),   # South courtyard walkway (east of main entrance)
        (39.05, 40.32, 12.10, 35.20),   # East wing courtyard walkway
    ]
    for fu0, fu1, fv0, fv1 in flag_runs:
        f_poly = [pal_pt(fu0, fv0)[:2], pal_pt(fu1, fv0)[:2], pal_pt(fu1, fv1)[:2], pal_pt(fu0, fv1)[:2]]
        add_poly_prism(bm, f_poly, z_cy_top - 0.12, z_cy_top + 0.022, 8, 1.8)

    # Granite driveway from Courtyard East to Main Gate (ul. Główna) & North towards Willa/Internat
    for p_start, p_end, half_w in [
        ((24.0, 25.0), (58.0, 22.0), 3.2),    # Main entrance drive from ul. Główna
        ((-5.0, 28.0), (-22.0, 62.0), 2.8),   # Walkway to Willa & Internat
        ((22.0, 26.0), (50.0, 56.0), 2.2),    # Walkway to Sala Gimnastyczna
        ((-15.0, 22.0), (-72.0, 18.0), 1.8),  # Walkway to Sports Pitch
    ]:
        dx, dy = p_end[0] - p_start[0], p_end[1] - p_start[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L * half_w, dx / L * half_w
        poly = [
            (p_start[0] - nx, p_start[1] - ny), (p_end[0] - nx, p_end[1] - ny),
            (p_end[0] + nx, p_end[1] + ny), (p_start[0] + nx, p_start[1] + ny),
        ]
        zm = max(sample_z(p_start[0], p_start[1]), sample_z(p_end[0], p_end[1]),
                 sample_z(0.5 * (p_start[0] + p_end[0]), 0.5 * (p_start[1] + p_end[1])))
        add_poly_prism(bm, poly, zm - 0.35, zm + 0.07, 0, 2.2)

    # Open granite cobblestone courtyard matching SM Krzyżowice pałac 2019.jpg & TikTok 0-14s:
    # Concentric pale-sandstone granite paving rings in the open courtyard (no cluttering benches inside!)
    c_u, c_v = 25.0, 22.8
    for r_ring, rw in [(4.2, 0.24), (8.4, 0.26)]:
        n_seg = 36
        for si in range(n_seg):
            a0 = 2.0 * math.pi * si / n_seg
            a1 = 2.0 * math.pi * (si + 1) / n_seg
            p00 = pal_pt(c_u + (r_ring - rw) * math.cos(a0), c_v + (r_ring - rw) * math.sin(a0))[:2]
            p10 = pal_pt(c_u + (r_ring + rw) * math.cos(a0), c_v + (r_ring + rw) * math.sin(a0))[:2]
            p11 = pal_pt(c_u + (r_ring + rw) * math.cos(a1), c_v + (r_ring + rw) * math.sin(a1))[:2]
            p01 = pal_pt(c_u + (r_ring - rw) * math.cos(a1), c_v + (r_ring - rw) * math.sin(a1))[:2]
            add_poly_prism(bm, [p00, p10, p11, p01], z_cy_top - 0.04, z_cy_top + 0.014, 8, 1.5)

    # Blue bus stop shelter ('przystanek') & school signage along ul. Główna (TikTok cz. 1, 0-14 s!)
    bs_x, bs_y = 58.2, 13.5
    bs_z = sample_z(bs_x, bs_y)
    add_world_box(bm, bs_x - 0.9, bs_y - 1.8, bs_z - 0.1, bs_x + 0.9, bs_y + 1.8, bs_z + 0.12, 0, 1.5)  # platform
    add_world_box(bm, bs_x + 0.65, bs_y - 1.65, bs_z + 0.12, bs_x + 0.78, bs_y + 1.65, bs_z + 2.45, 16, 1.5)  # back glass
    add_world_box(bm, bs_x - 0.75, bs_y - 1.72, bs_z + 2.42, bs_x + 0.85, bs_y + 1.72, bs_z + 2.56, 3, 1.0)   # roof
    for py_b in (-1.65, 1.65):
        add_world_box(bm, bs_x - 0.68, bs_y + py_b - 0.05, bs_z + 0.12, bs_x - 0.58, bs_y + py_b + 0.05, bs_z + 2.45, 3, 1.0)
        add_world_box(bm, bs_x + 0.66, bs_y + py_b - 0.05, bs_z + 0.12, bs_x + 0.76, bs_y + py_b + 0.05, bs_z + 2.45, 3, 1.0)
    add_world_box(bm, bs_x + 0.25, bs_y - 1.25, bs_z + 0.45, bs_x + 0.60, bs_y + 1.25, bs_z + 0.52, 7, 1.0)  # shelter bench
    # Slender heritage park lantern posts along outer driveway & campus walkways
    for lx, ly in [(36.0, 22.0), (48.0, 20.0), (-12.0, 40.0), (-18.0, 66.0)]:
        lz = sample_z(lx, ly)
        add_world_box(bm, lx - 0.14, ly - 0.14, lz, lx + 0.14, ly + 0.14, lz + 0.45, 3, 1.0)
        add_world_box(bm, lx - 0.055, ly - 0.055, lz + 0.45, lx + 0.055, ly + 0.055, lz + 3.25, 3, 1.0)
        add_world_box(bm, lx - 0.16, ly - 0.16, lz + 3.25, lx + 0.16, ly + 0.16, lz + 3.62, 9, 1.0)
        add_world_box(bm, lx - 0.22, ly - 0.22, lz + 3.62, lx + 0.22, ly + 0.22, lz + 3.74, 3, 1.0)

    # Physical Park Information Board with REAL Park Krzyżowice botanical map photo (Krzyżowice13.k.o.JPG!) + pitched timber roof!
    ibx, iby, ibz = pal_pt(34.0, 35.0)
    add_world_box(bm, ibx - 0.95, iby - 0.10, ibz, ibx - 0.82, iby + 0.10, ibz + 2.38, 7, 1.0)
    add_world_box(bm, ibx + 0.82, iby - 0.10, ibz, ibx + 0.95, iby + 0.10, ibz + 2.38, 7, 1.0)
    add_world_box(bm, ibx - 0.88, iby - 0.05, ibz + 0.82, ibx + 0.88, iby + 0.05, ibz + 2.12, 7, 1.0)
    add_world_box(bm, ibx - 1.12, iby - 0.34, ibz + 2.32, ibx + 1.12, iby + 0.34, ibz + 2.48, 12, 1.0)
    # Fit Park Krzyżowice map photo 0..1 on BOTH sides of board!
    uv_l = bm.loops.layers.uv.verify()
    for ny_off, flip in [(-0.065, False), (0.065, True)]:
        pts_q = [(ibx - 0.82, iby + ny_off, ibz + 0.88), (ibx + 0.82, iby + ny_off, ibz + 0.88),
                 (ibx + 0.82, iby + ny_off, ibz + 2.06), (ibx - 0.82, iby + ny_off, ibz + 2.06)]
        if flip:
            pts_q = [pts_q[1], pts_q[0], pts_q[3], pts_q[2]]
        f_b = bm.faces.new([bm.verts.new(p) for p in pts_q])
        f_b.material_index = 18
        for loop, uv in zip(f_b.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            loop[uv_l].uv = uv
    # Courtyard planters are now authored in detailed 3D by scripts/palace_modules/ext_courtyard_portal.py!

    # B) SOUTH PARK CLIPPED BOXWOOD PARTERRE GARDEN (12_park_szkolny_09.jpg & Orto 2025!) + PARK POND
    for hu0, hv0, hu1, hv1 in [
        (18.0, -14.0, 25.0, -6.0), (28.5, -14.0, 35.5, -6.0),
        (18.0, -23.0, 25.0, -16.0), (28.5, -23.0, 35.5, -16.0),
    ]:
        # Low perimeter clipped boxwood hedges (0.75m tall) around 4 geometric parterre quadrants
        for seg in [((hu0, hv0), (hu1, hv0)), ((hu1, hv0), (hu1, hv1)), ((hu1, hv1), (hu0, hv1)), ((hu0, hv1), (hu0, hv0))]:
            p0 = pal_pt(*seg[0])
            p1 = pal_pt(*seg[1])
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = max(0.1, math.hypot(dx, dy))
            nx, ny = -dy / L * 0.35, dx / L * 0.35
            zm = 0.5 * (p0[2] + p1[2])
            add_poly_prism(bm, [(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)],
                           zm - 0.1, zm + 0.75, 5, 1.2)
    # Historic Park Pond (South-West park depression, yt_qotwLqKQLmM frame_14!)
    zp = sample_z(-35.0, -32.0)
    add_world_box(bm, -46.0, -40.0, zp - 0.10, -26.0, -26.0, zp + 0.04, 6, 4.0)

    # C) MULTI-PURPOSE SPORTS PITCH (OSM way/934657643, 27.1 x 44.4m — 6_boisko_silownia_03.jpg!)
    for p in vectors.get("pitches", []):
        pts = p["pts"]
        if len(pts) < 4:
            continue
        cx = sum(pt[0] for pt in pts[:-1]) / (len(pts) - 1)
        cy = sum(pt[1] for pt in pts[:-1]) / (len(pts) - 1)
        zp = sample_z(cx, cy)
        add_poly_prism(bm, pts, zp - 0.25, zp + 0.08, 1, 4.0)
        # Tall black mesh ball-stop fence posts around pitch perimeter (4.5m tall!)
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            seg_l = math.hypot(x1 - x0, y1 - y0)
            n_posts = max(2, int(seg_l / 4.5))
            for k in range(n_posts + 1):
                t = k / n_posts
                px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                add_world_box(bm, px - 0.06, py - 0.06, zp, px + 0.06, py + 0.06, zp + 4.2, 3, 1.0)
            # Top & mid horizontal fence rails
            dx, dy = x1 - x0, y1 - y0
            nx, ny = -dy / max(0.1, seg_l) * 0.04, dx / max(0.1, seg_l) * 0.04
            for hz in (2.2, 4.1):
                add_poly_prism(bm, [(x0-nx, y0-ny), (x1-nx, y1-ny), (x1+nx, y1+ny), (x0+nx, y0+ny)],
                               zp + hz, zp + hz + 0.07, 3, 1.0)
        # White court lines & 2 football goals + outdoor gym equipment beside pitch!
        add_world_box(bm, cx - 8.5, cy - 0.06, zp + 0.085, cx + 8.5, cy + 0.06, zp + 0.095, 2, 1.0)
        for gy_off in (-16.5, 16.5):
            add_world_box(bm, cx - 2.0, cy + gy_off - 0.06, zp + 0.08, cx - 1.9, cy + gy_off + 0.06, zp + 2.25, 2, 1.0)
            add_world_box(bm, cx + 1.9, cy + gy_off - 0.06, zp + 0.08, cx + 2.0, cy + gy_off + 0.06, zp + 2.25, 2, 1.0)
            add_world_box(bm, cx - 2.0, cy + gy_off - 0.06, zp + 2.15, cx + 2.0, cy + gy_off + 0.06, zp + 2.27, 2, 1.0)

    # D) WHITE-SAND HORSE RIDING ARENA (Plac do nauki jazdy konnej — yt_qotwLqKQLmM frame_05/06!)
    # Located North-East near stables/spichlerz (approx x=40..85, y=95..125)
    z_ra = sample_z(62.0, 108.0)
    add_world_box(bm, 46.0, 96.0, z_ra - 0.2, 82.0, 120.0, z_ra + 0.08, 4, 4.0)
    # White timber riding arena rail fence
    for rx in [46.0 + i * 3.0 for i in range(13)]:
        for ry in (96.0, 120.0):
            add_world_box(bm, rx - 0.07, ry - 0.07, z_ra, rx + 0.07, ry + 0.07, z_ra + 1.25, 2, 1.0)
    add_world_box(bm, 46.0, 95.95, z_ra + 1.05, 82.0, 96.05, z_ra + 1.15, 2, 1.0)
    add_world_box(bm, 46.0, 119.95, z_ra + 1.05, 82.0, 120.05, z_ra + 1.15, 2, 1.0)
    add_world_box(bm, 45.95, 96.0, z_ra + 1.05, 46.05, 120.0, z_ra + 1.15, 2, 1.0)
    add_world_box(bm, 81.95, 96.0, z_ra + 1.05, 82.05, 120.0, z_ra + 1.15, 2, 1.0)

    # E) HISTORIC MAIN GATE & BRICK PIERS ON UL. GŁÓWNA (East side of campus at x~54, y~22)
    zg_gate = sample_z(55.0, 22.0)
    for gy in (18.5, 25.5):
        add_world_box(bm, 54.0, gy - 0.45, zg_gate - 0.2, 54.9, gy + 0.45, zg_gate + 2.8, 13, 1.5)
        add_world_box(bm, 53.9, gy - 0.55, zg_gate + 2.8, 55.0, gy + 0.55, zg_gate + 3.05, 8, 1.0)
    # Open wrought-iron gate leaves welcoming visitors into campus + perimeter iron fence along ul. Główna!
    add_world_box(bm, 51.4, 18.6, zg_gate + 0.2, 54.0, 18.72, zg_gate + 2.1, 3, 1.0)
    add_world_box(bm, 51.4, 25.28, zg_gate + 0.2, 54.0, 25.4, zg_gate + 2.1, 3, 1.0)
    for fy_start, fy_end in [(-20.0, 18.0), (26.0, 40.0)]:
        add_world_box(bm, 54.35, fy_start, zg_gate - 0.2, 54.65, fy_end, zg_gate + 0.45, 8, 2.0)  # Stone plinth
        add_world_box(bm, 54.46, fy_start, zg_gate + 1.90, 54.54, fy_end, zg_gate + 1.98, 3, 1.0)  # Top rail
        add_world_box(bm, 54.46, fy_start, zg_gate + 0.65, 54.54, fy_end, zg_gate + 0.72, 3, 1.0)  # Bottom rail
        for py_f in range(int(fy_start), int(fy_end), 4):
            zf_p = sample_z(54.5, float(py_f))
            add_world_box(bm, 54.32, py_f - 0.18, zf_p - 0.2, 54.68, py_f + 0.18, zf_p + 2.15, 13, 1.0)
    # Equestrian show-jumping hurdles inside the white-sand riding arena!
    for jx, jy in [(55.0, 105.0), (66.0, 112.0), (72.0, 103.0)]:
        add_world_box(bm, jx - 1.6, jy - 0.08, z_ra, jx - 1.48, jy + 0.08, z_ra + 1.35, 2, 1.0)
        add_world_box(bm, jx + 1.48, jy - 0.08, z_ra, jx + 1.6, jy + 0.08, z_ra + 1.35, 2, 1.0)
        add_world_box(bm, jx - 1.5, jy - 0.05, z_ra + 0.82, jx + 1.5, jy + 0.05, z_ra + 0.92, 13, 1.0)
        add_world_box(bm, jx - 1.5, jy - 0.05, z_ra + 0.45, jx + 1.5, jy + 0.05, z_ra + 0.55, 2, 1.0)

    # F) 2025/2026 NEIGHBORING ZESPÓŁ SZKÓŁ SPECJALNYCH (ZSS, ul. Ogrodowa — OSM way/1441524433!)
    zss_pts = vectors.get("zss_construction", [])
    if len(zss_pts) >= 4:
        zx = sum(p[0] for p in zss_pts[:-1]) / (len(zss_pts) - 1)
        zy = sum(p[1] for p in zss_pts[:-1]) / (len(zss_pts) - 1)
        zz = sample_z(zx, zy)
        # Modern low-emission 2-story school wings + full-size sports hall + green roof + solar panels!
        add_world_box(bm, zx - 26.0, zy - 14.0, zz - 0.4, zx + 18.0, zy + 2.0, zz + 7.8, 2, 3.0)
        add_world_box(bm, zx - 26.0, zy + 2.0, zz - 0.4, zx - 6.0, zy + 22.0, zz + 7.8, 2, 3.0)
        # Modern full-size sports hall wing
        add_world_box(bm, zx + 2.0, zy + 2.0, zz - 0.4, zx + 24.0, zy + 20.0, zz + 9.4, 15, 3.0)
        # Curtain glass facade ribbons & green eco-roof + rooftop PV panels (per powiatwroclawski.pl 2025/2026 spec!)
        add_world_box(bm, zx - 24.0, zy - 14.1, zz + 1.2, zx + 16.0, zy - 13.9, zz + 6.6, 16, 2.5)
        add_world_box(bm, zx - 25.5, zy - 13.5, zz + 7.8, zx + 17.5, zy + 1.5, zz + 8.05, 5, 4.0)
        for pv_x in [zx - 20.0 + i * 6.0 for i in range(6)]:
            add_world_box(bm, pv_x, zy - 10.0, zz + 8.05, pv_x + 4.2, zy - 6.0, zz + 8.45, 3, 1.5)

    # G) SURROUNDING KRZYŻOWICE VILLAGE HOUSES (115+ measured LiDAR/BDOT10k buildings outside campus!)
    campus_handled = {
        "bldg_065", "bldg_067", "bldg_010", "bldg_104", "bldg_066", "bldg_023", "bldg_061",
        "bldg_055", "bldg_012", "bldg_057", "bldg_064", "bldg_137", "bldg_138", "bldg_139",
        "bldg_071", "bldg_027", "bldg_031", "bldg_006",
    }
    neigh_count = 0
    for b in buildings:
        if b["uid"] in campus_handled:
            continue
        ring = b["footprint"]
        if len(ring) < 4:
            continue
        z0 = b["z_ground"] - 0.5
        z_eave = b["z_ground"] + b["h_eave_m"]
        z_ridge = b["z_ground"] + b["h_ridge_m"]
        wall_m = 10 if (neigh_count % 3 != 0) else 2
        roof_m = 11 if (neigh_count % 2 == 0) else 12
        add_poly_prism(bm, ring, z0, z_eave, wall_m, 3.0)
        # Pitched pyramid/hipped roof cap up to LiDAR measured ridge height!
        r_clean = ring[:-1] if ring[0] == ring[-1] else ring
        cx, cy = b["centroid"]
        apex = bm.verts.new((cx, cy, z_ridge))
        top_v = [bm.verts.new((x, y, z_eave)) for x, y in r_clean]
        n = len(top_v)
        for i in range(n):
            try:
                f = bm.faces.new([top_v[i], top_v[(i + 1) % n], apex])
                f.material_index = roof_m
            except Exception:
                pass
        neigh_count += 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Surroundings_Campus_2026")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Surroundings_Campus_2026", mesh)
    for m in mat_list:
        obj.data.materials.append(m)
    col.objects.link(obj)
    print(f"  [BLENDER] Built Surroundings_Campus_2026 ({len(mesh.polygons):,} faces, {neigh_count} village houses)")


def build_lidar_park_trees(graph, mats, col):
    """Build layered natural-silhouette LiDAR-detected historic park & village trees in <1s."""
    trees = json.loads((POMIARY_DIR / "park_trees_lidar.json").read_text(encoding="utf-8"))
    tr = graph["palace_transform"]
    ox, oy, _ = tr["origin_world"]
    vx_x, vx_y = tr["vx"]
    vy_x, vy_y = tr["vy"]

    mat_list = [mats["bark_dark"], mats["foliage_park"], mats["foliage_conifer"], mats["hedge_boxwood"]]
    rng = np.random.default_rng(2026)

    def make_template(kind: str):
        tb = bmesh.new()
        if kind == "trunk":
            bmesh.ops.create_cone(tb, cap_ends=False, cap_tris=False, segments=8, radius1=1.0, radius2=0.45, depth=1.0)
        elif kind == "conifer":
            bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=False, segments=10, radius1=1.0, radius2=0.05, depth=1.0)
        else:
            bmesh.ops.create_icosphere(tb, subdivisions=2, radius=1.0)
        tb.verts.ensure_lookup_table()
        verts = np.array([[v.co.x, v.co.y, v.co.z] for v in tb.verts], dtype=np.float32)
        faces = [[v.index for v in f.verts] for f in tb.faces]
        tb.free()
        return verts, faces

    t_trunk = make_template("trunk")
    t_conif = make_template("conifer")
    t_lobe = make_template("lobe")

    all_verts = []
    all_faces = []
    all_mats = []
    v_offset = 0
    kept = 0
    tree_instances = []

    def append_part(tmpl, sx, sy, sz, tx, ty, tz, mat_idx, jitter=0.0):
        nonlocal v_offset
        tv, tf = tmpl
        pts = tv.copy()
        if jitter > 0.0:
            pts *= rng.uniform(1.0 - jitter, 1.0 + jitter, size=pts.shape).astype(np.float32)
        pts[:, 0] = pts[:, 0] * sx + tx
        pts[:, 1] = pts[:, 1] * sy + ty
        pts[:, 2] = pts[:, 2] * sz + tz
        all_verts.append(pts)
        for f in tf:
            all_faces.append([idx + v_offset for idx in f])
            all_mats.append(mat_idx)
        v_offset += len(pts)

    for idx, t in enumerate(trees):
        x, y, zg, h, r = t["x"], t["y"], t["z_ground"], t["height_m"], t["crown_r_m"]
        u = (x - ox) * vx_x + (y - oy) * vx_y
        v = (x - ox) * vy_x + (y - oy) * vy_y
        if 8.0 <= u <= 42.0 and 10.0 <= v <= 42.0:
            continue
        if 15.0 <= x <= 56.0 and 17.0 <= y <= 28.0:
            continue
        kept += 1
        is_conifer = (idx % 5 == 0)
        rot_inst = float(rng.uniform(0.0, 2.0 * math.pi))
        kind_id = 2 if is_conifer else (0 if (idx % 3 != 0) else 1)
        tree_instances.append({
            "x": round(x, 2), "y": round(y, 2), "z": round(zg, 2),
            "h": round(h, 2), "r": round(r, 2), "t": kind_id, "rot": round(rot_inst, 3),
        })
        trunk_h = h * (0.30 if is_conifer else 0.42)
        trunk_r = min(0.42, max(0.14, r * 0.072))
        append_part(t_trunk, trunk_r, trunk_r, trunk_h, x, y, zg + trunk_h * 0.5 - 0.25, 0)

        if is_conifer:
            # 5-tier spruce/pine silhouette
            for zf, rf, df in [(0.22, 0.95, 0.30), (0.38, 0.80, 0.28), (0.54, 0.64, 0.26), (0.69, 0.46, 0.24), (0.83, 0.28, 0.20)]:
                append_part(t_conif, r * rf, r * rf, h * df, x, y, zg + h * zf + h * df * 0.5, 2)
        else:
            # Multi-layered 9-lobe natural deciduous canopy (varied park greens + organic crown asymmetry)
            canopy_mat = 1 if (idx % 3 != 0) else 3
            rot = rot_inst
            cr, sr = math.cos(rot), math.sin(rot)
            lobes = [
                (0.00,  0.00, 0.82, 0.62, 0.52),
                (0.38,  0.18, 0.72, 0.52, 0.42),
                (-0.36, 0.22, 0.70, 0.50, 0.40),
                (0.14, -0.38, 0.68, 0.48, 0.38),
                (-0.28,-0.30, 0.65, 0.46, 0.36),
                (0.48, -0.18, 0.58, 0.42, 0.34),
                (-0.46,-0.08, 0.56, 0.40, 0.32),
                (0.04,  0.44, 0.60, 0.44, 0.34),
                (0.00,  0.00, 0.55, 0.58, 0.36),
            ]
            for ox_l, oy_l, zf, rf, szf in lobes:
                rx_l = ox_l * cr - oy_l * sr
                ry_l = ox_l * sr + oy_l * cr
                append_part(t_lobe, r * rf, r * rf, r * szf, x + rx_l * r, y + ry_l * r, zg + h * zf, canopy_mat, jitter=0.14)

    # Export GPU-instanced tree manifest for Three.js alpha-card InstancedMesh renderer!
    (MODELS_OUT / "park_tree_instances.json").write_text(
        json.dumps(tree_instances, separators=(",", ":")), encoding="utf-8"
    )
    print(f"  [TREES] Exported park_tree_instances.json ({len(tree_instances)} LiDAR tree instances)")

    verts_np = np.vstack(all_verts)
    mesh = bpy.data.meshes.new("Park_Trees_LiDAR_Organic")
    mesh.from_pydata(verts_np.tolist(), [], all_faces)
    mesh.polygons.foreach_set("material_index", all_mats)
    mesh.polygons.foreach_set("use_smooth", [True] * len(all_faces))
    mesh.update()

    obj = bpy.data.objects.new("Park_Trees_LiDAR_Organic", mesh)
    for m in mat_list:
        obj.data.materials.append(m)
    col.objects.link(obj)
    print(f"  [BLENDER] Built {kept} smooth organic LiDAR park trees ({len(mesh.polygons):,} faces)")
    return obj


def export_glb(filepath: Path):
    bpy.ops.export_scene.gltf(
        filepath=str(filepath),
        export_format="GLB",
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="WEBP",
        export_image_quality=84,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_yup=True,
    )
    print(f"  [GLB] Exported {filepath.name} ({filepath.stat().st_size / 1e6:.2f} MB)")


def assemble_master_and_render():
    """Assemble 99_master_assembly.blend by appending all 4 modular scenes and render verification views."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    for blend_name in [
        "02_palace_exterior.blend",
        "03_palace_interiors.blend",
        "04_campus_buildings.blend",
        "05_surroundings_park.blend",
    ]:
        bp = ROOT / "blender" / blend_name
        if not bp.exists():
            continue
        with bpy.data.libraries.load(str(bp), link=False) as (data_from, data_to):
            data_to.collections = list(data_from.collections)
        for c in data_to.collections:
            if c is not None:
                scene.collection.children.link(c)

    # Add Physical Sun + Sky World for verification renders
    world = bpy.data.worlds.new("Krzyzowice_Sky")
    scene.world = world
    if not world.use_nodes:
        world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.58, 0.74, 0.94, 1.0)
        bg.inputs["Strength"].default_value = 0.9

    sun_data = bpy.data.lights.new("Sun_Main", type="SUN")
    sun_data.energy = 4.0
    sun_obj = bpy.data.objects.new("Sun_Main", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(15), math.radians(-38))
    scene.collection.objects.link(sun_obj)

    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "99_master_assembly.blend"))
    print(f"  [MASTER] Saved blender/99_master_assembly.blend ({len(bpy.data.objects)} objects)")

    # Configure fast clean Workbench/Cycles-CPU preview render of the assembled campus!
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Verify_Cam")
    cam_data.lens = 28.0
    cam_data.clip_end = 1000.0
    cam_obj = bpy.data.objects.new("Verify_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        ("blender_01_courtyard.png", (6.0, 28.0, 4.2), (-2.0, -3.0, 8.5)),
        ("blender_02_aerial_campus.png", (72.0, 92.0, 62.0), (0.0, 16.0, 4.0)),
        ("blender_03_garden_tower.png", (-6.0, -30.0, 5.5), (-4.0, -6.0, 11.0)),
    ]
    for fname, loc, target in views:
        cam_obj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(RENDERS_OUT / fname)
        try:
            bpy.ops.render.render(write_still=True)
            print(f"  [RENDER] {fname}")
        except Exception as e:
            print(f"  [WARN] Render {fname} skipped in headless mode: {e}")


def main():
    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    buildings = json.loads((POMIARY_DIR / "campus_buildings_measured.json").read_text(encoding="utf-8"))
    vectors = json.loads((POMIARY_DIR / "site_vectors_local.json").read_text(encoding="utf-8"))
    sample_z = load_nmt_sampler()

    # 1. Build Terrain & Surroundings (export separate GLB for clean loading)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0
    mats = create_material_palette()
    col_sur = bpy.data.collections.new("Surroundings_Terrain_2026")
    bpy.context.scene.collection.children.link(col_sur)
    build_surroundings(graph, buildings, vectors, sample_z, mats, col_sur)
    export_glb(MODELS_OUT / "terrain_surroundings.glb")

    # 2. Add 514 LiDAR Park Trees -> save full 05_surroundings_park.blend AND export park_trees.glb standalone!
    col_trees = bpy.data.collections.new("Park_Trees_514")
    bpy.context.scene.collection.children.link(col_trees)
    tree_obj = build_lidar_park_trees(graph, mats, col_trees)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "05_surroundings_park.blend"))

    # Export trees alone as park_trees.glb
    for o in bpy.data.objects:
        o.select_set(o == tree_obj)
    bpy.ops.export_scene.gltf(
        filepath=str(MODELS_OUT / "park_trees.glb"),
        export_format="GLB",
        use_selection=True,
        export_texcoords=False,
        export_normals=True,
        export_materials="EXPORT",
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_yup=True,
    )
    print(f"  [GLB] Exported park_trees.glb ({(MODELS_OUT / 'park_trees.glb').stat().st_size / 1e6:.2f} MB)")

    # 3. Assemble 99_master_assembly.blend & generate Blender verification renders
    assemble_master_and_render()
    print("[DONE] Phase 4C surroundings, trees & master assembly complete!")


if __name__ == "__main__":
    main()
