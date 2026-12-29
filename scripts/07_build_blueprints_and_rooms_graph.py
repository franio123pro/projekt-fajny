"""
Faza 3B (v4 — Oparte na skorygowanych planach 1:1 palace_{ground,first}_corrected.json!):
Każdy pokój Pałacu, jego wielokąt polygon_uv, powierzchnia area_m2, punkt spawnu spawn_uv,
typ sufitu oraz graf połączeń connected_to pochodzą bezpośrednio z poprawionych planów 1:1.

Generuje:
  - docs/rooms_graph.json
  - data/processed/blueprint_ground_walls_overlay.png
  - data/processed/blueprint_first_walls_overlay.png
"""
import json
import math
from pathlib import Path
from collections import deque
from PIL import Image, ImageDraw
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parent.parent
PROC_DIR = ROOT / "data" / "processed"
PLANS_DIR = PROC_DIR / "plans"
TEX_DIR = PROC_DIR / "textures"
DOCS_DIR = ROOT / "docs"

# Preserve existing room IDs from v2/v3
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
}

# (name, floor_material, wall_style, furniture_preset, verification)
PALACE_ROOM_META = {
    (0, "HALL-0"): ("Sień Główna (Wielki Hall Parteru)", "marble_checker", "oak_paneling", "grand_vestibule", "photo_video_verified"),
    (0, "SCHODY-G"): ("Reprezentacyjna Marmurowa Klatka Schodowa", "marble_white", "marble_plaster", "grand_staircase", "photo_video_verified"),
    (0, "DELFT"): ("Pokój Holenderski (Jadalnia z Kaflami z Delft)", "parquet_oak", "delft_panel_wall", "delft_dining_room", "photo_video_verified"),
    (0, "SAL-E0"): ("Salon Narożny ze Sztukaterią (Skrzydło Śr.)", "parquet_oak", "plaster_cream", "classroom_standard", "blueprint_1_200"),
    (0, "KOR-0W"): ("Przejście Zachodnie (Parter)", "tile_modern", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (0, "WC-0A"): ("Sanitariaty Parteru — Przedsionek Wsch.", "tile_modern", "tile_white", "restroom", "blueprint_1_200"),
    (0, "WC-0B"): ("Sanitariaty Parteru — Łazienka Zach.", "tile_modern", "tile_white", "restroom", "blueprint_1_200"),
    (0, "WC-0C"): ("Sanitariaty Parteru — Kabiny Wsch.", "tile_modern", "tile_white", "restroom", "blueprint_1_200"),
    (0, "PORTAL"): ("Przedsionek Portalu Głównego (E2)", "marble_checker", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (0, "OGROD-0"): ("Sień Ogrodowa z Kaflami z Delft", "marble_checker", "delft_full_wall", "vestibule_delft", "photo_video_verified"),
    (0, "GAB-DYR"): ("Gabinet Dyrektora z Wykuszem (Boazeria i Sztukateria)", "parquet_oak", "honey_oak_paneling", "director_study", "photo_video_verified"),
    (0, "GAB-W0"): ("Gabinet Zachodni (Sufit Belkowy — Przejście do Wieży)", "parquet_oak", "oak_paneling", "office_secretariat", "photo_video_verified"),
    (0, "WIEZA-0"): ("Przyziemie Wieży Neogotyckiej (Sklepienie Krzyżowe)", "stone_tile", "plaster_cream", "tower_stairs", "photo_video_verified"),
    (0, "5"): ("Sala 5 (Matematyka / Chemia — Sztukateria Sufitu)", "parquet_oak", "plaster_cream", "classroom_standard", "timetable_mapped"),
    (0, "KL-S0"): ("Klatka Boczna Południowa (Parter)", "stone_tile", "plaster_cream", "side_staircase", "blueprint_1_200"),
    (0, "SEKR"): ("Sekretariat Szkoły (Medalion Sufitowy)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "BIBL"): ("Biblioteka Szkolna (Sufit z Czteroliściem)", "parquet_oak", "plaster_cream", "library", "photo_video_verified"),
    (0, "KOMINK"): ("Wielka Sala Kominkowa z Filarem (Skrzydło Wsch.)", "stone_tile", "ballroom_pilaster", "grand_fireplace_hall", "photo_video_verified"),
    (0, "12"): ("Sala 12 (Biologia / Geografia / BHP)", "parquet_oak", "plaster_cream", "classroom_science", "timetable_mapped"),
    (0, "13"): ("Sala 13 (Pracownia Zootechniczna i Hodowli)", "parquet_oak", "plaster_cream", "classroom_vet", "timetable_mapped"),
    (0, "13A"): ("Sala 13A (Zaplecze Pracowni Zootechnicznej)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "P-E1"): ("Pomieszczenie Wschodnie P-E1", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "P-E2"): ("Pomieszczenie Wschodnie P-E2", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "SCHODY-E"): ("Klatka Schodowa Skrzydła Wschodniego", "stone_tile", "plaster_cream", "side_staircase", "blueprint_1_200"),
    (0, "14"): ("Sala 14 (Sufit Kasetonowy — Matematyka)", "parquet_oak", "plaster_cream", "classroom_standard", "photo_video_verified"),
    (0, "SKLEP-E"): ("Komnata ze Sklepieniem Krzyżowym (Narożnik NE)", "parquet_oak", "plaster_cream", "office_secretariat", "photo_video_verified"),
    (0, "7"): ("Sala 7 (Sklepienia Krzyżowe — Matematyka / Angielski)", "parquet_oak", "plaster_cream", "classroom_standard", "photo_video_verified"),
    (0, "KOR-W0"): ("Korytarz Wejściowy E6 (Skrzydło Zachodnie)", "stone_tile", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (0, "SKLEP-W"): ("Komnata Sklepiona Dwupolowo (Skrzydło Zachodnie)", "parquet_oak", "plaster_cream", "classroom_vet", "photo_video_verified"),
    (0, "MAG-W0"): ("Magazyn Skrzydła Zachodniego (MAG-W0)", "stone_tile", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "P-W1"): ("Pomieszczenie Skrzydła Zachodniego (P-W1)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "SKLEP-W2"): ("Komnata ze Sklepieniem Krzyżowym (SKLEP-W2)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "P-W2"): ("Pomieszczenie z Łękami Sklepiennymi (P-W2)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "P-W3"): ("Pomieszczenie z Łękami Sklepiennymi (P-W3)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (0, "SCHODY-W"): ("Klatka Schodowa Skrzydła Zachodniego", "stone_tile", "plaster_cream", "side_staircase", "blueprint_1_200"),
    (0, "WIATR-W"): ("Wiatrołap Wykusza Zachodniego (E8)", "stone_tile", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (0, "8"): ("Sala 8 (Diagnostyka wet. / Historia / Polski)", "parquet_oak", "plaster_cream", "classroom_vet", "timetable_mapped"),

    (1, "HALL-1"): ("Wielki Hall Piętra (Galeria Reprezentacyjna)", "parquet_oak", "plaster_cream", "grand_hall_f1", "photo_video_verified"),
    (1, "SCHODY-G1"): ("Górny Podest Klatki Schodowej (SCHODY-G1)", "marble_white", "marble_plaster", "grand_staircase", "photo_video_verified"),
    (1, "HIST"): ("Sala Historyczna (Salon Neorokokowy z Wykuszem)", "parquet_oak", "sala_historyczna", "sala_historyczna", "photo_video_verified"),
    (1, "16"): ("Sala 16 (Historia / Edukacja Obywatelska)", "parquet_oak", "plaster_cream", "classroom_standard", "timetable_mapped"),
    (1, "15"): ("Sala 15 (Biologia / Higiena Zwierząt)", "parquet_oak", "plaster_cream", "classroom_science", "timetable_mapped"),
    (1, "KL-S1"): ("Klatka Boczna Południowa (I Piętro)", "parquet_oak", "plaster_cream", "side_staircase", "blueprint_1_200"),
    (1, "17"): ("Sala 17 (Pracownia Chemiczna z Dygestorium)", "tile_modern", "plaster_cream", "classroom_chemistry", "photo_video_verified"),
    (1, "18"): ("Sala 18 (Język Polski / Hodowla Koni)", "parquet_oak", "plaster_cream", "classroom_standard", "photo_video_verified"),
    (1, "24"): ("Sala 24 (Salon Sztukateryjny / Anatomia i Fizjologia)", "parquet_oak", "plaster_cream", "classroom_vet", "photo_video_verified"),
    (1, "23"): ("Sala 23 (Geografia / Ekonomika w Rolnictwie)", "parquet_oak", "plaster_cream", "classroom_standard", "timetable_mapped"),
    (1, "INF"): ("Pracownia Informatyczna (24 Laptopy i Drukarka 3D)", "parquet_oak", "plaster_cream", "classroom_computer", "photo_video_verified"),
    (1, "INF-Z"): ("Zaplecze Pracowni Informatycznej (INF-Z)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (1, "KOMIN-1"): ("Przejście / Kominek I Piętra (KOMIN-1)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "25"): ("Sala 25 (Język Angielski Zawodowy / Hotelarstwo)", "parquet_oak", "plaster_cream", "classroom_language", "timetable_mapped"),
    (1, "P-E3"): ("Pomieszczenie Wschodnie I Piętra (P-E3)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "P-E4"): ("Pomieszczenie Wschodnie I Piętra (P-E4)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (1, "SCHODY-E1"): ("Korytarz i Klatka Schodowa I Piętra (Skrzydło Wsch.)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "PN"): ("Pokój Nauczycielski (Sztukateria i Zabytkowe Piece)", "parquet_oak", "plaster_cream", "staff_room_stoves", "photo_video_verified"),
    (1, "PN-Z"): ("Zaplecze Pokoju Nauczycielskiego (PN-Z)", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
    (1, "WIEZA-1"): ("Wieża Neogotycka — I Piętro (WIEZA-1)", "stone_tile", "plaster_cream", "tower_stairs", "blueprint_1_200"),
    (1, "LACZ-1A"): ("Łącznik Wieży (LACZ-1A)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "LACZ-1B"): ("Łącznik Wieży (LACZ-1B)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "KOR-1A"): ("Korytarz Zachodni I Piętra (KOR-1A)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "KOR-1B"): ("Korytarz Zachodni I Piętra (KOR-1B)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "KOR-1C"): ("Korytarz Zachodni I Piętra (KOR-1C)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "20"): ("Sala 20 (Pracownia Architektury Krajobrazu)", "parquet_oak", "plaster_cream", "classroom_computer", "photo_video_verified"),
    (1, "21"): ("Sala 21 (Pracownia Diagnostyki Wet. / EDB)", "parquet_oak", "plaster_lime", "classroom_vet", "photo_video_verified"),
    (1, "21-P"): ("Przedsionek Sali 21 (21-P)", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "22"): ("Sala 22 (Pracownia Językowa ze Słuchawkami)", "parquet_oak", "plaster_cream", "classroom_language", "photo_video_verified"),
    (1, "SCHODY-W1"): ("Podest I Piętra — Skrzydło Zachodnie", "parquet_oak", "plaster_cream", "corridor_school", "blueprint_1_200"),
    (1, "ZAP-W1"): ("Zaplecze Sanitarne Skrzydła Zach. (ZAP-W1)", "tile_modern", "tile_white", "restroom", "blueprint_1_200"),
    (1, "22a"): ("Sala 22a (Pracownia Języków Zawodowych)", "parquet_oak", "plaster_cream", "classroom_language", "timetable_mapped"),
}


def palace_room_id(floor: int, code: str) -> str:
    if (floor, code) in EXISTING_PALACE_IDS:
        return EXISTING_PALACE_IDS[(floor, code)]
    prefix = "palac_g_" if floor == 0 else "palac_f1_"
    slug = code.lower().replace("-", "_").replace(" ", "_")
    return f"{prefix}{slug}"


def compute_palace_transform(buildings: list[dict]) -> dict:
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

    prof = json.loads((PROC_DIR / "palace_lidar_profile.json").read_text(encoding="utf-8"))
    tx_w, ty_w = prof["tower_detected"]["x"], prof["tower_detected"]["y"]
    tower_u = (tx_w - ox) * vx_x + (ty_w - oy) * vy_y
    tower_v = (tx_w - ox) * vy_x + (ty_w - oy) * vy_y

    return {
        "origin_world": [round(ox, 3), round(oy, 3), round(z0, 3)],
        "theta_deg": round(theta_deg, 3),
        "theta_rad": round(theta_rad, 6),
        "vx": [round(vx_x, 6), round(vx_y, 6)],
        "vy": [round(vy_x, 6), round(vy_y, 6)],
        "span_u_m": round(u_max - u_min, 2),
        "span_v_m": round(v_max, 2),
        "eave_h_m": round(palace["h_eave_m"], 2),
        "ridge_h_m": round(palace["h_ridge_m"], 2),
        "tower_world": [tx_w, ty_w],
        "tower_uv": [round(tower_u, 2), round(tower_v, 2)],
        "tower_height_m": round(prof["tower_detected"]["z_top_95"], 2),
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


def build_rooms_graph(tr: dict, buildings: list[dict], timetable: dict) -> dict:
    b_by_uid = {b["uid"]: b for b in buildings}
    plan_g = json.loads((PLANS_DIR / "palace_ground_corrected.json").read_text(encoding="utf-8"))
    plan_f1 = json.loads((PLANS_DIR / "palace_first_corrected.json").read_text(encoding="utf-8"))

    levels = plan_g["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])
    z_ceil_0 = float(levels["z_ceiling_0"]["value"])
    z_f1 = float(levels["z_floor_1"]["value"])
    z_ceil_1 = float(levels["z_ceiling_1"]["value"])

    rooms = []
    palace_id_by_code = {}

    for floor, plan in [(0, plan_g), (1, plan_f1)]:
        z_fl = z_g if floor == 0 else z_f1
        h_ceil = round((z_ceil_0 - z_g) if floor == 0 else (z_ceil_1 - z_f1), 2)
        for pr in plan["rooms"]:
            code = pr["code"]
            rid = palace_room_id(floor, code)
            palace_id_by_code[(floor, code)] = rid
            meta = PALACE_ROOM_META.get(
                (floor, code),
                (f"Pomieszczenie {code}", "parquet_oak", "plaster_cream", "office_secretariat", "blueprint_1_200"),
            )
            name, fl_mat, wall_st, furn, verif = meta
            poly_uv = pr["polygon_uv"]
            us = [pt[0] for pt in poly_uv]
            vs = [pt[1] for pt in poly_uv]
            u0, u1 = min(us), max(us)
            v0, v1 = min(vs), max(vs)
            su, sv = pr["spawn_uv"]
            subjects = timetable.get(code, {}).get("subjects", [])
            rooms.append({
                "id": rid,
                "code": code,
                "name": name,
                "building": "palac",
                "floor": floor,
                "polygon_uv": poly_uv,
                "area_m2": pr["area_m2"],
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
                "verification": verif,
            })

    by_id = {r["id"]: r for r in rooms}

    def link(id_a: str, id_b: str):
        if id_a == id_b:
            return
        if id_a in by_id and id_b not in by_id[id_a]["connected_to"]:
            by_id[id_a]["connected_to"].append(id_b)

    # Build palace room-to-room adjacency directly from openings[]
    for floor, plan in [(0, plan_g), (1, plan_f1)]:
        polys = {pr["code"]: Polygon(pr["polygon_uv"]).buffer(0) for pr in plan["rooms"]}
        for o in plan["openings"]:
            kind = o["kind"]
            if kind not in ("exterior_entrance", "interior_door", "passage"):
                continue
            gp = Polygon(o["gap_polygon_uv"]).buffer(0)
            near = [c for c, q in polys.items() if q.distance(gp) < 0.12]
            if kind == "interior_door" and len(near) < 2:
                # Relax threshold slightly for slight wall-gap tolerance (e.g. F1-006, F1-081)
                near = [c for c, q in polys.items() if q.distance(gp) < 0.35]
            near_ids = [palace_id_by_code[(floor, c)] for c in near]
            for i in range(len(near_ids)):
                for j in range(i + 1, len(near_ids)):
                    link(near_ids[i], near_ids[j])
                    link(near_ids[j], near_ids[i])

    # Vertical staircase & tower connections
    for (f_a, c_a), (f_b, c_b) in [
        ((0, "SCHODY-G"), (1, "SCHODY-G1")),
        ((0, "SCHODY-E"), (1, "SCHODY-E1")),
        ((0, "SCHODY-W"), (1, "SCHODY-W1")),
        ((0, "KL-S0"), (1, "KL-S1")),
        ((0, "WIEZA-0"), (1, "WIEZA-1")),
    ]:
        ia, ib = palace_id_by_code[(f_a, c_a)], palace_id_by_code[(f_b, c_b)]
        link(ia, ib)
        link(ib, ia)

    # Tower Belvedere Top Platform (+28.2m)
    rooms.append({
        "id": "palac_tower_top",
        "code": "WIEZA-TOP",
        "name": "Taras Widokowy Wieży Neogotyckiej (+28 m)",
        "building": "palac",
        "floor": 4,
        "local_uv_box": [4.8, 1.4, 9.4, 4.4],
        "size_m": [4.6, 3.0, 3.0],
        "world_spawn": [tr["tower_world"][0], tr["tower_world"][1], round(tr["origin_world"][2] + 28.2, 2)],
        "ceiling_type": "open_sky",
        "floor_material": "stone_tile",
        "wall_style": "brick_gothic",
        "furniture_preset": "tower_belvedere",
        "subjects": [],
        "connected_to": [palace_id_by_code[(1, "WIEZA-1")]],
        "verification": "lidar_verified",
    })

    # === CAMPUS BUILDINGS (UNCHANGED PER PLAN V4 SECTION 7) ===
    def add_campus_room(rid, code, name, bldg_key, uid, floor, dx, dy, dz, sx, sy, sz,
                        ceil_t, fl_mat, wall_st, furn, conn, verif="photo_video_verified", tt_code=None):
        b = b_by_uid[uid]
        cx, cy = b["centroid"]
        zg = b["z_ground"]
        subjects = timetable.get(tt_code, {}).get("subjects", []) if tt_code else []
        rooms.append({
            "id": rid,
            "code": code,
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
            "verification": verif,
        })

    add_campus_room("willa_hall", "W-HALL", "Willa Pałacowa — Hol Wejściowy", "willa", "bldg_067", 0,
                    0, 0, 0.35, 6.0, 5.0, 3.4, "flat_plaster", "parquet_oak", "plaster_cream", "corridor_school",
                    ["ext_courtyard", "willa_w11", "willa_w12", "willa_w13", "willa_w14", "willa_w15"])
    add_campus_room("willa_w11", "W11", "Sala W11 (Pracownia Hotelarska i Recepcja)", "willa", "bldg_067", 0,
                    -4.0, -5.0, 0.35, 7.0, 6.5, 3.4, "flat_plaster", "tile_modern", "hotel_checker", "classroom_hotel",
                    ["willa_hall"], "photo_video_verified", "W11")
    add_campus_room("willa_w12", "W12", "Sala W12 (Języki Obce / Biznes)", "willa", "bldg_067", 0,
                    4.0, -5.0, 0.35, 6.5, 6.5, 3.4, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["willa_hall"], "timetable_mapped", "W12")
    add_campus_room("willa_w13", "W13", "Sala W13 (Język Niemiecki / Polski)", "willa", "bldg_067", 1,
                    -4.0, 4.5, 4.05, 6.5, 6.5, 3.3, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["willa_hall"], "timetable_mapped", "W13")
    add_campus_room("willa_w14", "W14", "Sala W14 (Pracownia Logistyki i Magazynowania)", "willa", "bldg_067", 1,
                    3.5, 4.5, 4.05, 7.5, 6.5, 3.3, "flat_plaster", "parquet_oak", "logistics_green", "classroom_logistics",
                    ["willa_hall"], "photo_video_verified", "W14")
    add_campus_room("willa_w15", "W15", "Sala W15 (Pracownia Dokumentacji Transportu)", "willa", "bldg_067", 1,
                    0.0, -5.0, 4.05, 7.0, 6.0, 3.3, "flat_plaster", "parquet_oak", "logistics_green", "classroom_logistics",
                    ["willa_hall"], "timetable_mapped", "W15")

    add_campus_room("sg_main", "SG", "Sala Gimnastyczna (Sklepienie Łukowe)", "sala_gimnastyczna", "bldg_066", 0,
                    0, 0, 0.25, 27.5, 9.4, 7.6, "barrel_vault", "gym_parquet", "gym_cream", "gymnasium",
                    ["ext_main_gate", "ext_courtyard"], "photo_video_verified", "SG")
    add_campus_room("gz_wet", "GZ", "Gabinet Zabiegowy, Laboratorium i Prosektorium Wet.", "oficyna_gz", "bldg_023", 0,
                    0, 0, 0.3, 13.5, 11.0, 3.5, "flat_plaster", "tile_modern", "tile_white", "vet_clinic",
                    ["ext_main_gate", "sg_main"], "photo_video_verified", "GZ")
    add_campus_room("ckm_hotel", "CKM", "CKM — Pracownia Służby Pięter i Hotelarstwa", "oficyna_ckm", "bldg_061", 0,
                    0, 0, 0.3, 17.5, 11.0, 3.5, "flat_plaster", "parquet_oak", "hotel_checker", "classroom_hotel",
                    ["ext_main_gate", "gz_wet"], "timetable_mapped", "CKM")
    add_campus_room("kz_stajnia", "KZ", "Stajnia Szkolna (Sklepienia Krzyżowe na Filarach)", "stajnia", "bldg_055", 0,
                    -12.0, 2.5, 0.78, 47.0, 14.0, 5.2, "cross_vault", "cobble_granite", "plaster_whitewash", "horse_stables",
                    ["ext_main_gate", "ext_riding_arena"], "photo_video_verified", "KZ")
    add_campus_room("internat_stolowka", "INT-STOL", "Stołówka Szkolna w Internacie", "internat", "bldg_010", 0,
                    0, -14.0, 0.3, 11.5, 20.0, 3.4, "flat_plaster", "stolowka_tiles", "plaster_cream", "cafeteria",
                    ["ext_courtyard", "internat_pokoje", "internat_swietlica"], "photo_video_verified")
    add_campus_room("internat_pokoje", "INT-POK", "Internat — Korytarz i Pokoje Wychowanków", "internat", "bldg_010", 0,
                    0, 10.0, 0.3, 11.5, 36.0, 3.2, "flat_plaster", "tile_modern", "plaster_cream", "dormitory",
                    ["internat_stolowka", "internat_swietlica"], "photo_video_verified")
    add_campus_room("internat_swietlica", "INT-SW", "Świetlica Poddasza Internatu (Więźba)", "internat", "bldg_010", 2,
                    0, 0, 6.8, 11.0, 26.0, 3.5, "attic_truss", "parquet_oak", "plaster_cream", "lounge_attic",
                    ["internat_stolowka", "internat_pokoje"], "photo_video_verified")

    # Outdoor landmarks connected to all 8 palace entrances!
    courtyard_palace_links = [
        palace_id_by_code[(0, "PORTAL")],     # E2
        palace_id_by_code[(0, "SCHODY-G")],   # E3
        palace_id_by_code[(0, "WC-0A")],      # E4
        palace_id_by_code[(0, "WC-0B")],      # E5
        palace_id_by_code[(0, "KOR-W0")],     # E6
        palace_id_by_code[(0, "SCHODY-E")],   # E7
        palace_id_by_code[(0, "WIATR-W")],    # E8
    ]
    outdoor = [
        ("ext_main_gate", "BRAMA", "Brama Główna PZS Nr 1 (ul. Główna 2)", [48.0, 22.0, 0.0],
         ["ext_courtyard", "sg_main", "gz_wet", "ckm_hotel", "kz_stajnia", "ext_riding_arena"]),
        ("ext_courtyard", "DZIEDZ", "Dziedziniec Pałacowy (Kostka Granitowa 2025/2026)", uv_to_world(tr, 28.0, 33.0, 0.0),
         ["ext_main_gate", *courtyard_palace_links, "willa_hall", "internat_stolowka", "sg_main", "ext_boisko"]),
        ("ext_park_parterre", "PARK", "Zabytkowy Park Pałacowy i Parter Bukszpanowy", uv_to_world(tr, 25.0, -16.0, 0.0),
         [palace_id_by_code[(0, "OGROD-0")], "ext_boisko", "ext_zss"]),  # E1
        ("ext_boisko", "BOISKO", "Boisko Wielofunkcyjne i Siłownia Plenerowa", [-82.0, 15.0, 0.2],
         ["ext_courtyard", "ext_park_parterre", "ext_zss"]),
        ("ext_riding_arena", "UJEZDZ", "Plac do Nauki Jazdy Konnej i Ujeżdżalnia", [70.0, 105.0, -0.1],
         ["ext_main_gate", "kz_stajnia"]),
        ("ext_zss", "ZSS-2026", "Nowy Zespół Szkół Specjalnych (ul. Ogrodowa, stan 2025/2026)", [-125.0, -35.0, 0.6],
         ["ext_boisko", "ext_park_parterre"]),
    ]
    for oid, code, name, pos, conn in outdoor:
        rooms.append({
            "id": oid, "code": code, "name": name, "building": "exterior", "floor": 0,
            "size_m": [20.0, 20.0, 20.0], "world_spawn": pos, "ceiling_type": "open_sky",
            "floor_material": "cobble_granite", "wall_style": "exterior", "furniture_preset": "outdoor",
            "subjects": [], "connected_to": conn, "verification": "lidar_verified",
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
    missing_tt = sorted(set(timetable.keys()) - {r["code"] for r in rooms})
    if missing_tt:
        raise RuntimeError(f"Missing timetable codes: {missing_tt}")

    graph = {
        "project": "PZS Nr 1 w Krzyżowicach — 1:1 Rooms & Navigation Graph (V4 Corrected Plans)",
        "palace_transform": tr,
        "stats": {
            "total_nodes": len(rooms),
            "timetable_rooms_covered": len(timetable),
            "palace_rooms": sum(1 for r in rooms if r["building"] == "palac"),
            "campus_interior_rooms": sum(1 for r in rooms if r["building"] not in ("palac", "exterior")),
            "outdoor_landmarks": sum(1 for r in rooms if r["building"] == "exterior"),
            "bfs_reachable_from_gate": len(visited),
        },
        "rooms": rooms,
    }
    (DOCS_DIR / "rooms_graph.json").write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [OK] Built V4 corrected rooms_graph.json: {graph['stats']}")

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
            lbl = f"{r['code']}"
            draw.rectangle([cx - len(lbl) * 4 - 4, cy - 9, cx + len(lbl) * 4 + 4, cy + 9], fill=(20, 20, 26))
            draw.text((cx - len(lbl) * 3 - 2, cy - 6), lbl, fill=(255, 225, 90))
        im.save(out_img, quality=90)
        print(f"  [OVERLAY] Saved 1:200 V4 verification overlay -> {out_img.name}")


def main():
    buildings = json.loads((PROC_DIR / "campus_buildings_measured.json").read_text(encoding="utf-8"))
    timetable = json.loads((PROC_DIR / "timetable_rooms.json").read_text(encoding="utf-8"))
    tr = compute_palace_transform(buildings)
    build_rooms_graph(tr, buildings, timetable)


if __name__ == "__main__":
    main()
