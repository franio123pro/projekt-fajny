"""
Faza 3B (V5 — Golden Source):
Buduje `docs/rooms_graph.json` bezpośrednio z kanonicznych źródeł:
  - `data/spec/levels.json` (USTALENIA.md §3)
  - `plany/palace_{ground,first}_corrected.json` + poddasze zachodnie (`PODD-14..20`)
  - `sale.csv` (kanoniczne nazwy, pewność: potwierdzone/prawdopodobne/nieustalone/sprzeczne, źródła)
  - `pomiary/campus_buildings_measured.json`, `pomiary/palace_lidar_profile.json`
  - `dokumentacja/plan-lekcji/timetable_rooms.json`

Nie wymaga `shapely` (czysty Python) i zapisuje gotowy graf do `docs/rooms_graph.json`
oraz kopię do `app/public/data/rooms_graph.json`.
"""
import json
import math
import sys
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from spec_loader import load_levels_spec, load_palace_plans, load_sale_csv

POMIARY_DIR = ROOT / "pomiary"
PROC_DIR = ROOT / "data" / "processed"
TEX_DIR = PROC_DIR / "textures"
DOCS_DIR = ROOT / "docs"
APP_DATA_DIR = ROOT / "app" / "public" / "data"
TIMETABLE_PATH = ROOT / "dokumentacja" / "plan-lekcji" / "timetable_rooms.json"

EXISTING_PALACE_IDS = {
    (0, "HALL-0"): "palac_g_sien",
    (0, "SCHODY-G"): "palac_g_klatka_glowna",
    (0, "DELFT"): "palac_g_delft",
    (0, "SAL-E0"): "palac_g_salon_wsch",
    (0, "KOR-0W"): "palac_g_korytarz_w",
    (0, "OGROD-0"): "palac_g_przesionek_ogrod",
    (0, "GAB-DYR"): "palac_g_gabinet_wykusz",
    (0, "GAB-W0"): "palac_g_gabinet_belkowy",
    (0, "WIEZA-0"): "palac_g_wieza_baza",
    (0, "5"): "palac_g_s05",
    (0, "SEKR"): "palac_g_sekretariat",
    (0, "BIBL"): "palac_g_biblioteka",
    (0, "KOMINK"): "palac_g_sala_kominkowa",
    (0, "12"): "palac_g_s12",
    (0, "13"): "palac_g_s13",
    (0, "SCHODY-E"): "palac_g_schody_e",
    (0, "14"): "palac_g_s14",
    (0, "SKLEP-E"): "palac_g_sklepiona_e",
    (0, "7"): "palac_g_s07",
    (0, "KOR-W0"): "palac_g_sien_w",
    (0, "SKLEP-W"): "palac_g_sklepiona_w",
    (0, "SCHODY-W"): "palac_g_schody_w",
    (0, "8"): "palac_g_s08",
    (1, "HALL-1"): "palac_f1_hall",
    (1, "HIST"): "palac_f1_historyczna",
    (1, "16"): "palac_f1_s16",
    (1, "15"): "palac_f1_s15",
    (1, "17"): "palac_f1_s17",
    (1, "18"): "palac_f1_s18",
    (1, "24"): "palac_f1_s24",
    (1, "23"): "palac_f1_s23",
    (1, "INF"): "palac_f1_inf",
    (1, "25"): "palac_f1_s25",
    (1, "SCHODY-E1"): "palac_f1_schody_e",
    (1, "PN"): "palac_f1_nauczycielski",
    (1, "20"): "palac_f1_s20",
    (1, "21"): "palac_f1_s21",
    (1, "22"): "palac_f1_s22",
    (1, "SCHODY-W1"): "palac_f1_schody_w",
    (1, "22a"): "palac_f1_s22a",
    (2, "PODD-14"): "palac_f2_podd_14",
    (2, "PODD-15"): "palac_f2_podd_15",
    (2, "PODD-16"): "palac_f2_podd_16",
    (2, "PODD-17"): "palac_f2_podd_17",
    (2, "PODD-18"): "palac_f2_podd_18",
    (2, "PODD-20"): "palac_f2_podd_20",
}

# Verified architectural & interior styling presets (neutral for unverified rooms!)
# (display_code_override, floor_material, wall_style, furniture_preset, timetable_code_override)
PALACE_STYLE_OVERRIDES = {
    (0, "HALL-0"): (None, "marble_checker", "oak_paneling", "grand_vestibule", None),
    (0, "SCHODY-G"): (None, "marble_white", "marble_plaster", "grand_staircase", None),
    (0, "DELFT"): (None, "parquet_oak", "delft_panel_wall", "delft_dining_room", None),
    (0, "OGROD-0"): (None, "marble_checker", "delft_full_wall", "vestibule_delft", None),
    (0, "PORTAL"): (None, "marble_checker", "plaster_cream", "corridor_school", None),
    (0, "GAB-DYR"): (None, "parquet_oak", "honey_oak_paneling", "office_secretariat", None),
    (0, "GAB-W0"): (None, "parquet_oak", "oak_paneling", "director_study", None),
    (0, "WIEZA-0"): (None, "stone_tile", "plaster_cream", "tower_stairs", None),
    (0, "BIBL"): (None, "parquet_oak", "plaster_cream", "library", None),
    (0, "KOMINK"): (None, "stone_tile", "ballroom_pilaster", "grand_fireplace_hall", None),
    (0, "KL-S0"): (None, "stone_tile", "plaster_cream", "side_staircase", None),
    (0, "SCHODY-E"): (None, "stone_tile", "plaster_cream", "side_staircase", None),
    (0, "SCHODY-W"): (None, "stone_tile", "plaster_cream", "side_staircase", None),
    (0, "WIATR-W"): (None, "stone_tile", "plaster_cream", "corridor_school", None),
    (0, "KOR-W0"): (None, "stone_tile", "plaster_cream", "corridor_school", None),
    (0, "SKLEP-E"): ("PED-1", "parquet_oak", "plaster_cream", "office_secretariat", None),
    (0, "WC-0A"): (None, "tile_modern", "tile_white", "restroom", None),
    (0, "WC-0B"): (None, "tile_modern", "tile_white", "restroom", None),
    (0, "WC-0C"): (None, "tile_modern", "tile_white", "restroom", None),

    (1, "HALL-1"): (None, "parquet_oak", "plaster_cream", "grand_hall_f1", None),
    (1, "SCHODY-G1"): (None, "marble_white", "marble_plaster", "grand_staircase", None),
    (1, "HIST"): (None, "parquet_oak", "sala_historyczna", "sala_historyczna", None),
    (1, "15"): (None, "parquet_oak", "plaster_cream", "classroom_science", "15"),
    (1, "17"): (None, "tile_modern", "plaster_cream", "classroom_chemistry", "17"),
    (1, "16"): (None, "parquet_oak", "plaster_cream", "classroom_standard", "16"),
    (1, "KL-S1"): (None, "parquet_oak", "plaster_cream", "side_staircase", None),
    (1, "WIEZA-1"): (None, "stone_tile", "plaster_cream", "tower_stairs", None),
    (1, "SCHODY-E1"): (None, "parquet_oak", "plaster_cream", "corridor_school", None),
    (1, "SCHODY-W1"): (None, "parquet_oak", "plaster_cream", "corridor_school", None),
    (1, "ZAP-W1"): (None, "parquet_oak", "plaster_cream", "corridor_school", None),
    (1, "21-P"): (None, "parquet_oak", "plaster_cream", "corridor_school", None),
    # Golden Source sale.csv / rzut-pietra.pdf confirmed room swaps:
    # Polygon `22a` = Sala 21 (IT), Polygon `22` = Sala 22 (English), Polygon `21` = Sala 22A (English)!
    (1, "22a"): ("21", "parquet_oak", "plaster_cream", "classroom_computer", "21"),
    (1, "22"): ("22", "parquet_oak", "plaster_cream", "classroom_language", "22"),
    (1, "21"): ("22a", "parquet_oak", "plaster_cream", "classroom_language", "22a"),
    # PN has confirmed twin historic stoves (NID il. 91) even though current room function is unconfirmed
    (1, "PN"): (None, "parquet_oak", "plaster_cream", "staff_room_stoves", None),

    # Adapted West-Wing Attic (II piętro — ZP/3/2018)
    (2, "PODD-14"): (None, "parquet_oak", "plaster_cream", "classroom_computer", None),
    (2, "PODD-18"): (None, "parquet_oak", "plaster_cream", "classroom_language", None),
    (2, "PODD-15"): (None, "tile_modern", "plaster_cream", "corridor_school", None),
    (2, "PODD-20"): (None, "parquet_oak", "plaster_cream", "side_staircase", None),
    (2, "PODD-16"): (None, "tile_modern", "plaster_cream", "neutral_unverified", None),
    (2, "PODD-17"): (None, "tile_modern", "plaster_cream", "neutral_unverified", None),
}


def palace_room_id(floor: int, code: str) -> str:
    if (floor, code) in EXISTING_PALACE_IDS:
        return EXISTING_PALACE_IDS[(floor, code)]
    prefix = {0: "palac_g_", 1: "palac_f1_", 2: "palac_f2_"}.get(floor, f"palac_f{floor}_")
    slug = code.lower().replace("-", "_").replace(" ", "_")
    return f"{prefix}{slug}"


# --- Pure-Python 2D polygon distance helpers (no shapely required) ---
def _point_in_ring(px: float, py: float, ring: list[list[float]]) -> bool:
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) if abs(yj - yi) > 1e-12 else 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _pt_seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _poly_dist(ring_a: list[list[float]], ring_b: list[list[float]]) -> float:
    # Fast bbox reject check
    ax0 = min(p[0] for p in ring_a)
    ax1 = max(p[0] for p in ring_a)
    ay0 = min(p[1] for p in ring_a)
    ay1 = max(p[1] for p in ring_a)
    bx0 = min(p[0] for p in ring_b)
    bx1 = max(p[0] for p in ring_b)
    by0 = min(p[1] for p in ring_b)
    by1 = max(p[1] for p in ring_b)
    dx_bb = max(0.0, max(ax0 - bx1, bx0 - ax1))
    dy_bb = max(0.0, max(ay0 - by1, by0 - ay1))
    if math.hypot(dx_bb, dy_bb) > 1.0:
        return math.hypot(dx_bb, dy_bb)

    # Check containment
    if any(_point_in_ring(p[0], p[1], ring_b) for p in ring_a) or any(_point_in_ring(p[0], p[1], ring_a) for p in ring_b):
        return 0.0

    best = float("inf")
    na, nb = len(ring_a), len(ring_b)
    for p in ring_a:
        for j in range(nb):
            q0, q1 = ring_b[j], ring_b[(j + 1) % nb]
            d = _pt_seg_dist(p[0], p[1], q0[0], q0[1], q1[0], q1[1])
            if d < best:
                best = d
    for p in ring_b:
        for i in range(na):
            q0, q1 = ring_a[i], ring_a[(i + 1) % na]
            d = _pt_seg_dist(p[0], p[1], q0[0], q0[1], q1[0], q1[1])
            if d < best:
                best = d
    return best


def compute_palace_transform(buildings: list[dict], spec: dict) -> dict:
    palace = next(b for b in buildings if b["is_palace"])
    fp = palace["footprint"]
    p_se = fp[0]
    p_ne = fp[-2]

    vnx = p_ne[0] - p_se[0]
    vny = p_ne[1] - p_se[1]
    east_wing_len = math.hypot(vnx, vny)
    vy_x, vy_y = vnx / east_wing_len, vny / east_wing_len
    vx_x, vx_y = vy_y, -vy_x
    theta_rad = math.atan2(vx_y, vx_x)
    theta_deg = math.degrees(theta_rad)

    us = [(p[0] - p_se[0]) * vx_x + (p[1] - p_se[1]) * vx_y for p in fp]
    vs = [(p[0] - p_se[0]) * vy_x + (p[1] - p_se[1]) * vy_y for p in fp]
    u_min, u_max = min(us), max(us)
    v_max = max(vs)

    ox = p_se[0] + u_min * vx_x
    oy = p_se[1] + u_min * vx_y
    z0 = palace["z_ground"]

    prof = json.loads((POMIARY_DIR / "palace_lidar_profile.json").read_text(encoding="utf-8"))
    tx_w, ty_w = prof["tower_detected"]["x"], prof["tower_detected"]["y"]
    tower_u = (tx_w - ox) * vx_x + (ty_w - oy) * vy_y
    tower_v = (tx_w - ox) * vy_x + (ty_w - oy) * vy_y

    lv = spec["levels"]
    return {
        "origin_world": [round(ox, 3), round(oy, 3), round(z0, 3)],
        "theta_deg": round(theta_deg, 3),
        "theta_rad": round(theta_rad, 6),
        "vx": [round(vx_x, 6), round(vx_y, 6)],
        "vy": [round(vy_x, 6), round(vy_y, 6)],
        "span_u_m": round(u_max - u_min, 2),
        "span_v_m": round(v_max, 2),
        "eave_h_m": round(float(lv["z_eave"]), 2),
        "ridge_h_m": round(float(lv["z_ridge_main"]), 2),
        "tower_world": [tx_w, ty_w],
        "tower_uv": [round(tower_u, 2), round(tower_v, 2)],
        "tower_height_m": round(float(spec["tower"]["z_peak"]), 2),
    }


def uv_to_world(tr: dict, u: float, v: float, z_rel: float) -> list[float]:
    ox, oy, oz = tr["origin_world"]
    vx_x, vx_y = tr["vx"]
    vy_x, vy_y = tr["vy"]
    return [
        round(ox + u * vx_x + v * vy_x, 3),
        round(oy + u * vx_y + v * vy_y, 3),
        round(oz + z_rel, 3),
    ]


def build_rooms_graph(tr: dict, buildings: list[dict], timetable: dict, spec: dict) -> dict:
    b_by_uid = {b["uid"]: b for b in buildings}
    plans = load_palace_plans(spec)
    sale_map = load_sale_csv()

    lv = spec["levels"]
    z_by_floor = {
        0: (float(lv["z_floor_0"]), float(lv["z_ceiling_0"])),
        1: (float(lv["z_floor_1"]), float(lv["z_ceiling_1"])),
        2: (float(lv["z_floor_2"]), float(lv["z_ceiling_2"])),
    }

    rooms = []
    palace_id_by_code: dict[tuple[int, str], str] = {}

    for floor in (0, 1, 2):
        plan = plans[floor]
        z_fl, z_cl = z_by_floor[floor]
        h_ceil = round(z_cl - z_fl, 2)
        for pr in plan["rooms"]:
            code = pr["code"]
            rid = palace_room_id(floor, code)
            palace_id_by_code[(floor, code)] = rid

            srec = sale_map.get((floor, code), {})
            confidence = srec.get("pewnosc", "nieustalone")
            source = srec.get("podstawa", "plany/")
            ustalenie = srec.get("ustalenie", f"Pomieszczenie {code}")

            style = PALACE_STYLE_OVERRIDES.get((floor, code))
            if style is not None:
                disp_code_ovr, fl_mat, wall_st, furn, tt_ovr = style
            else:
                disp_code_ovr = None
                fl_mat = "parquet_oak"
                wall_st = "plaster_cream"
                furn = "neutral_unverified"
                tt_ovr = None

            display_code = disp_code_ovr or code
            tt_key = tt_ovr if tt_ovr is not None else code
            subjects = timetable.get(tt_key, {}).get("subjects", [])

            poly_uv = pr["polygon_uv"]
            us = [pt[0] for pt in poly_uv]
            vs = [pt[1] for pt in poly_uv]
            u0, u1 = min(us), max(us)
            v0, v1 = min(vs), max(vs)
            su, sv = pr["spawn_uv"]

            rooms.append({
                "id": rid,
                "code": code,
                "display_code": display_code,
                "name": ustalenie,
                "building": "palac",
                "floor": floor,
                "polygon_uv": poly_uv,
                "area_m2": pr.get("area_m2"),
                "spawn_uv": [round(su, 3), round(sv, 3)],
                "local_uv_box": [round(u0, 2), round(v0, 2), round(u1, 2), round(v1, 2)],
                "size_m": [round(u1 - u0, 2), round(v1 - v0, 2), h_ceil],
                "world_spawn": uv_to_world(tr, su, sv, z_fl),
                "ceiling_type": pr.get("ceiling", "flat"),
                "floor_material": fl_mat,
                "wall_style": wall_st,
                "furniture_preset": furn,
                "subjects": subjects,
                "connected_to": [],
                "confidence": confidence,
                "source": source,
                "verification": confidence,
            })

    by_id = {r["id"]: r for r in rooms}

    def link(id_a: str, id_b: str):
        if id_a == id_b:
            return
        if id_a in by_id and id_b not in by_id[id_a]["connected_to"]:
            by_id[id_a]["connected_to"].append(id_b)

    # Palace room-to-room adjacency directly from openings[]
    for floor in (0, 1, 2):
        plan = plans[floor]
        rings = {pr["code"]: pr["polygon_uv"] for pr in plan["rooms"]}
        for o in plan["openings"]:
            kind = o["kind"]
            if kind not in ("exterior_entrance", "interior_door", "passage"):
                continue
            gp = o["gap_polygon_uv"]
            near = [c for c, ring in rings.items() if _poly_dist(ring, gp) < 0.14]
            if kind == "interior_door" and len(near) < 2:
                near = [c for c, ring in rings.items() if _poly_dist(ring, gp) < 0.40]
            near_ids = [palace_id_by_code[(floor, c)] for c in near]
            for i in range(len(near_ids)):
                for j in range(i + 1, len(near_ids)):
                    link(near_ids[i], near_ids[j])
                    link(near_ids[j], near_ids[i])

    # Open F1 west-wing stair hall between SCHODY-W1 and ZAP-W1 (1983 cubicles removed per rzut-pietra.pdf)
    link(palace_id_by_code[(1, "SCHODY-W1")], palace_id_by_code[(1, "ZAP-W1")])
    link(palace_id_by_code[(1, "ZAP-W1")], palace_id_by_code[(1, "SCHODY-W1")])

    # Modern interior access to ground-floor WC zone after E4/E5 were bricked up into windows (2023 BZP)
    link(palace_id_by_code[(0, "KOR-0W")], palace_id_by_code[(0, "WC-0A")])
    link(palace_id_by_code[(0, "WC-0A")], palace_id_by_code[(0, "KOR-0W")])
    link(palace_id_by_code[(0, "WC-0A")], palace_id_by_code[(0, "WC-0B")])
    link(palace_id_by_code[(0, "WC-0B")], palace_id_by_code[(0, "WC-0A")])

    # Vertical staircase & tower connections (including F1 -> F2 west attic!)
    for (f_a, c_a), (f_b, c_b) in [
        ((0, "SCHODY-G"), (1, "SCHODY-G1")),
        ((0, "SCHODY-E"), (1, "SCHODY-E1")),
        ((0, "SCHODY-W"), (1, "SCHODY-W1")),
        ((0, "KL-S0"), (1, "KL-S1")),
        ((0, "WIEZA-0"), (1, "WIEZA-1")),
        ((1, "ZAP-W1"), (2, "PODD-20")),
        ((1, "SCHODY-W1"), (2, "PODD-20")),
    ]:
        ia, ib = palace_id_by_code[(f_a, c_a)], palace_id_by_code[(f_b, c_b)]
        link(ia, ib)
        link(ib, ia)

    # Tower Belvedere Top Platform (27.73 m per USTALENIA.md §3)
    rooms.append({
        "id": "palac_tower_top",
        "code": "WIEZA-TOP",
        "display_code": "WIEZA-TOP",
        "name": "Taras Widokowy Wieży Neogotyckiej (+27,7 m)",
        "building": "palac",
        "floor": 4,
        "local_uv_box": [4.8, 1.4, 9.4, 4.4],
        "size_m": [4.6, 3.0, 3.0],
        "world_spawn": [tr["tower_world"][0], tr["tower_world"][1], round(tr["origin_world"][2] + float(spec["tower"]["z_platform"]), 2)],
        "ceiling_type": "open_sky",
        "floor_material": "stone_tile",
        "wall_style": "brick_gothic",
        "furniture_preset": "tower_belvedere",
        "subjects": [],
        "connected_to": [palace_id_by_code[(1, "WIEZA-1")]],
        "confidence": "potwierdzone",
        "source": "USTALENIA.md §3 (LiDAR)",
        "verification": "potwierdzone",
    })

    # === CAMPUS BUILDINGS (tagged honestly per USTALENIA.md §6) ===
    def add_campus_room(rid, code, name, bldg_key, uid, floor, dx, dy, dz, sx, sy, sz,
                        ceil_t, fl_mat, wall_st, furn, conn, confidence="prawdopodobne",
                        source="USTALENIA.md §6", tt_code=None):
        b = b_by_uid[uid]
        cx, cy = b["centroid"]
        zg = b["z_ground"]
        subjects = timetable.get(tt_code, {}).get("subjects", []) if tt_code else []
        rooms.append({
            "id": rid,
            "code": code,
            "display_code": code,
            "name": name,
            "building": bldg_key,
            "bldg_uid": uid,
            "floor": floor,
            "size_m": [sx, sy, sz],
            "world_spawn": [round(cx + dx, 2), round(cy + dy, 2), round(zg + dz, 2)],
            "ceiling_type": ceil_t,
            "floor_material": fl_mat,
            "wall_style": wall_st,
            "furniture_preset": furn,
            "subjects": subjects,
            "connected_to": conn,
            "confidence": confidence,
            "source": source,
            "verification": confidence,
        })

    add_campus_room("willa_hall", "W-HALL", "Willa Pałacowa — Hol Wejściowy (przybliżenie)", "willa", "bldg_067", 0,
                    0, 0, 0.35, 6.0, 5.0, 3.4, "flat_plaster", "parquet_oak", "plaster_cream", "corridor_school",
                    ["ext_courtyard", "willa_w11", "willa_w12", "willa_w13", "willa_w14", "willa_w15"],
                    "prawdopodobne", "dokumentacja/rzuty/willa-parter-strona-11.jpg; TikTok cz. 2")
    add_campus_room("willa_w11", "W11", "Sala W11 (Pracownia Hotelarska — przybliżenie)", "willa", "bldg_067", 0,
                    -4.0, -5.0, 0.35, 7.0, 6.5, 3.4, "flat_plaster", "tile_modern", "hotel_checker", "classroom_hotel",
                    ["willa_hall"], "nieustalone", "plan lekcji; układ sal w willi wymaga weryfikacji", "W11")
    add_campus_room("willa_w12", "W12", "Sala W12 (Języki Obce / Biznes — przybliżenie)", "willa", "bldg_067", 0,
                    4.0, -5.0, 0.35, 6.5, 6.5, 3.4, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["willa_hall"], "nieustalone", "plan lekcji", "W12")
    add_campus_room("willa_w13", "W13", "Sala W13 (Język Niemiecki / Polski — przybliżenie)", "willa", "bldg_067", 1,
                    -4.0, 4.5, 4.05, 6.5, 6.5, 3.3, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["willa_hall"], "nieustalone", "plan lekcji; TikTok cz. 2", "W13")
    add_campus_room("willa_w14", "W14", "Sala W14 (Pracownia Logistyki — przybliżenie)", "willa", "bldg_067", 1,
                    3.5, 4.5, 4.05, 7.5, 6.5, 3.3, "flat_plaster", "parquet_oak", "logistics_green", "classroom_logistics",
                    ["willa_hall"], "nieustalone", "plan lekcji; zdjecia/baza/", "W14")
    add_campus_room("willa_w15", "W15", "Sala W15 (Dokumentacja Transportu — przybliżenie)", "willa", "bldg_067", 1,
                    0.0, -5.0, 4.05, 7.0, 6.0, 3.3, "flat_plaster", "parquet_oak", "logistics_green", "classroom_logistics",
                    ["willa_hall"], "nieustalone", "plan lekcji", "W15")

    add_campus_room("sg_main", "SG", "Sala Gimnastyczna (dawna ujeżdżalnia — przybliżenie wnętrza)", "sala_gimnastyczna", "bldg_066", 0,
                    0, 0, 0.25, 27.5, 9.4, 7.6, "barrel_vault", "gym_parquet", "gym_cream", "gymnasium",
                    ["ext_main_gate", "ext_courtyard"], "prawdopodobne", "karta zespołu s. 7-8; brak rzutu", "SG")
    add_campus_room("gz_wet", "GZ", "Gabinet Zabiegowy / Laboratorium Wet. (przybliżenie)", "oficyna_gz", "bldg_023", 0,
                    0, 0, 0.3, 13.5, 11.0, 3.5, "flat_plaster", "tile_modern", "tile_white", "vet_clinic",
                    ["ext_main_gate", "sg_main"], "nieustalone", "PFU powiatu; brak rzutu", "GZ")
    add_campus_room("ckm_hotel", "CKM", "CKM — Centrum Kształcenia Młodzieży (przybliżenie)", "oficyna_ckm", "bldg_061", 0,
                    0, 0, 0.3, 17.5, 11.0, 3.5, "flat_plaster", "parquet_oak", "hotel_checker", "classroom_hotel",
                    ["ext_main_gate", "gz_wet"], "nieustalone", "TikTok cz. 2 (48 s); brak rzutu", "CKM")
    add_campus_room("kz_stajnia", "KZ", "Stajnia Szkolna (dz. 82/39 — przybliżenie wnętrza)", "stajnia", "bldg_055", 0,
                    -12.0, 2.5, 0.78, 47.0, 14.0, 5.2, "cross_vault", "cobble_granite", "plaster_whitewash", "horse_stables",
                    ["ext_main_gate", "ext_riding_arena"], "prawdopodobne", "karta zespołu s. 11-12; Echo24; brak rzutu", "KZ")
    add_campus_room("internat_stolowka", "INT-STOL", "Stołówka Szkolna w Internacie (przybliżenie)", "internat", "bldg_010", 0,
                    0, -14.0, 0.3, 11.5, 20.0, 3.4, "flat_plaster", "stolowka_tiles", "plaster_cream", "cafeteria",
                    ["ext_courtyard", "internat_pokoje", "internat_swietlica"], "nieustalone", "zdjecia/internat/; brak rzutu")
    add_campus_room("internat_pokoje", "INT-POK", "Internat — Pokoje Wychowanków (przybliżenie)", "internat", "bldg_010", 0,
                    0, 10.0, 0.3, 11.5, 36.0, 3.2, "flat_plaster", "tile_modern", "plaster_cream", "dormitory",
                    ["internat_stolowka", "internat_swietlica"], "nieustalone", "zdjecia/internat/; brak rzutu")
    add_campus_room("internat_swietlica", "INT-SW", "Świetlica Poddasza Internatu (przybliżenie)", "internat", "bldg_010", 2,
                    0, 0, 6.8, 11.0, 26.0, 3.5, "attic_truss", "parquet_oak", "plaster_cream", "lounge_attic",
                    ["internat_stolowka", "internat_pokoje"], "nieustalone", "zdjecia/internat/; brak rzutu")

    # Outdoor landmarks connected to the 6 REAL active palace entrances (E4 & E5 are windows today!)
    courtyard_palace_links = [
        palace_id_by_code[(0, "PORTAL")],     # E2
        palace_id_by_code[(0, "SCHODY-G")],   # E3
        palace_id_by_code[(0, "KOR-W0")],     # E6
        palace_id_by_code[(0, "SCHODY-E")],   # E7
        palace_id_by_code[(0, "WIATR-W")],    # E8
    ]
    outdoor = [
        ("ext_main_gate", "BRAMA", "Brama Główna PZS Nr 1 (ul. Główna 2)", [48.0, 22.0, 0.0],
         ["ext_courtyard", "sg_main", "gz_wet", "ckm_hotel", "kz_stajnia", "ext_riding_arena"]),
        ("ext_courtyard", "DZIEDZ", "Dziedziniec Pałacowy (Kostka Granitowa)", uv_to_world(tr, 28.0, 33.0, 0.0),
         ["ext_main_gate", *courtyard_palace_links, "willa_hall", "internat_stolowka", "sg_main", "ext_boisko"]),
        ("ext_park_parterre", "PARK", "Zabytkowy Park Pałacowy i Parter Bukszpanowy", uv_to_world(tr, 25.0, -16.0, 0.0),
         [palace_id_by_code[(0, "OGROD-0")], "ext_boisko", "ext_zss"]),  # E1
        ("ext_boisko", "BOISKO", "Boisko Wielofunkcyjne i Siłownia Plenerowa", [-82.0, 15.0, 0.2],
         ["ext_courtyard", "ext_park_parterre", "ext_zss"]),
        ("ext_riding_arena", "UJEZDZ", "Plac do Nauki Jazdy Konnej i Ujeżdżalnia", [70.0, 105.0, -0.1],
         ["ext_main_gate", "kz_stajnia"]),
        ("ext_zss", "ZSS-2026", "Nowy Zespół Szkół Specjalnych (ul. Ogrodowa, 2025/2026)", [-125.0, -35.0, 0.6],
         ["ext_boisko", "ext_park_parterre"]),
    ]
    for oid, code, name, pos, conn in outdoor:
        rooms.append({
            "id": oid, "code": code, "display_code": code, "name": name, "building": "exterior", "floor": 0,
            "size_m": [20.0, 20.0, 20.0], "world_spawn": pos, "ceiling_type": "open_sky",
            "floor_material": "cobble_granite", "wall_style": "exterior", "furniture_preset": "outdoor",
            "subjects": [], "connected_to": conn, "confidence": "potwierdzone",
            "source": "pomiary/ (LiDAR + Ortofotomapa 2025)", "verification": "potwierdzone",
        })

    # Symmetric adjacency + BFS + 26 timetable rooms check
    by_id = {r["id"]: r for r in rooms}
    for r in rooms:
        for nb in list(r["connected_to"]):
            if nb in by_id and r["id"] not in by_id[nb]["connected_to"]:
                by_id[nb]["connected_to"].append(r["id"])

    visited = set()
    q = deque(["ext_main_gate"])
    while q:
        cur = q.popleft()
        if cur in visited:
            continue
        visited.add(cur)
        for nb in by_id[cur]["connected_to"]:
            if nb not in visited:
                q.append(nb)

    if len(visited) != len(rooms):
        raise RuntimeError(f"Unreachable rooms: {set(by_id) - visited}")
    mapped_codes = {r["code"] for r in rooms} | {r["display_code"] for r in rooms}
    missing_tt = sorted(set(timetable.keys()) - mapped_codes)
    if missing_tt:
        raise RuntimeError(f"Missing timetable codes: {missing_tt}")

    graph = {
        "project": "PZS Nr 1 w Krzyżowicach — 1:1 Rooms & Navigation Graph (V5 Golden Source)",
        "palace_transform": tr,
        "stats": {
            "total_nodes": len(rooms),
            "timetable_rooms_covered": len(timetable),
            "palace_rooms": sum(1 for r in rooms if r["building"] == "palac"),
            "palace_attic_rooms": sum(1 for r in rooms if r["building"] == "palac" and r["floor"] == 2),
            "campus_interior_rooms": sum(1 for r in rooms if r["building"] not in ("palac", "exterior")),
            "outdoor_landmarks": sum(1 for r in rooms if r["building"] == "exterior"),
            "bfs_reachable_from_gate": len(visited),
        },
        "rooms": rooms,
    }
    text = json.dumps(graph, indent=2, ensure_ascii=False)
    (DOCS_DIR / "rooms_graph.json").write_text(text, encoding="utf-8")
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    (APP_DATA_DIR / "rooms_graph.json").write_text(text, encoding="utf-8")
    print(f"  [OK] Built V5 Golden-Source rooms_graph.json: {graph['stats']}")

    render_blueprint_overlays(rooms)
    return graph


def render_blueprint_overlays(rooms: list[dict]):
    specs = [
        (0, TEX_DIR / "blueprint_palace_ground_vaults.jpg", PROC_DIR / "blueprint_ground_walls_overlay.png", (0.078, 0.112, 0.978, 0.955)),
        (1, TEX_DIR / "blueprint_palace_first.jpg", PROC_DIR / "blueprint_first_walls_overlay.png", (0.032, 0.118, 0.985, 0.955)),
    ]
    for fl, src_img, out_img, (fx0, fy0, fx1, fy1) in specs:
        if not src_img.exists():
            continue
        im = Image.open(src_img).convert("RGB").resize((1600, 1280), Image.Resampling.LANCZOS)
        draw = ImageDraw.Draw(im)
        W, H = im.size

        def uv_px(u, v):
            px = int((fx0 + (51.55 - u) / 51.55 * (fx1 - fx0)) * W)
            py = int((fy0 + (v / 35.0) * (fy1 - fy0)) * H)
            return px, py

        for r in rooms:
            if r["building"] != "palac" or r["floor"] != fl or "polygon_uv" not in r:
                continue
            pts = [uv_px(u, v) for u, v in r["polygon_uv"]]
            if len(pts) >= 3:
                draw.polygon(pts, outline=(235, 35, 35), width=3)
            su, sv = r["spawn_uv"]
            cx, cy = uv_px(su, sv)
            lbl = f"{r['display_code']}"
            draw.rectangle([cx - len(lbl) * 4 - 4, cy - 9, cx + len(lbl) * 4 + 4, cy + 9], fill=(20, 20, 26))
            draw.text((cx - len(lbl) * 3 - 2, cy - 6), lbl, fill=(255, 225, 90))
        im.save(out_img, quality=90)
        print(f"  [OVERLAY] Saved 1:200 V5 verification overlay -> {out_img.name}")


def main():
    spec = load_levels_spec()
    buildings = json.loads((POMIARY_DIR / "campus_buildings_measured.json").read_text(encoding="utf-8"))
    timetable = json.loads(TIMETABLE_PATH.read_text(encoding="utf-8"))
    tr = compute_palace_transform(buildings, spec)
    build_rooms_graph(tr, buildings, timetable, spec)


if __name__ == "__main__":
    main()
