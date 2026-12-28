"""
Faza 3B (v2 — Dokładna digitalizacja rzutów 1:200 z Białej Karty str. 20, 23 i 25!):
Każdy pokój, ściana działowa, sala kominkowa z filarem, sklepienie krzyżowe, klatka schodowa
i drzwi Pałacu są bezpośrednio dopasowane do zeskanowanych planów architektonicznych 1:200.

Ponadto skrypt generuje obrazy kontrolne:
  - data/processed/blueprint_ground_walls_overlay.png (nasze ściany narysowane NA skanie page_23.jpg)
  - data/processed/blueprint_first_walls_overlay.png  (nasze ściany narysowane NA skanie page_25.jpg)
dzięki czemu można wizualnie potwierdzić zgodność 1:1 z oryginalnym rzutem!
"""
import json
import math
from pathlib import Path
from collections import deque
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PROC_DIR = ROOT / "data" / "processed"
TEX_DIR = PROC_DIR / "textures"
DOCS_DIR = ROOT / "docs"


def compute_palace_transform(buildings: list[dict]) -> dict:
    palace = next(b for b in buildings if b["is_palace"])
    fp = palace["footprint"]
    p_se = fp[0]   # [23.136, -18.016]
    p_ne = fp[-2]  # [29.276, 16.544]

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
    z_g = 0.35
    z_f1 = 4.15
    rooms = []

    def add_palace_room(rid, code, name, floor, u0, v0, u1, v1, ceiling_type, floor_mat, wall_style, furniture,
                        connected_to, verification="blueprint_1_200", timetable_code=None, spawn_uv=None):
        z_fl = z_g if floor == 0 else z_f1
        h_ceil = 3.58 if floor == 0 else 3.60
        uc, vc = spawn_uv if spawn_uv else (0.5 * (u0 + u1), 0.5 * (v0 + v1))
        subjects = timetable.get(timetable_code, {}).get("subjects", []) if timetable_code else []
        rooms.append({
            "id": rid,
            "code": code,
            "name": name,
            "building": "palac",
            "floor": floor,
            "local_uv_box": [round(u0, 2), round(v0, 2), round(u1, 2), round(v1, 2)],
            "size_m": [round(u1 - u0, 2), round(v1 - v0, 2), h_ceil],
            "world_spawn": uv_to_world(tr, uc, vc, z_fl),
            "ceiling_type": ceiling_type,
            "floor_material": floor_mat,
            "wall_style": wall_style,
            "furniture_preset": furniture,
            "subjects": subjects,
            "connected_to": connected_to,
            "verification": verification,
        })

    # =========================================================================
    # PALACE GROUND FLOOR (PARTER, floor=0) — EXACTLY MATCHING BIAŁA KARTA page_20 & page_23!!
    # Note: u=0 is outer West wall, u=51.55 is outer East wall; v=0.3 is outer South garden wall, v=35.0 is North wing tips!
    # =========================================================================

    # --- CENTRAL SOUTH CORPS (u=10.3..40.4, v=0.4..12.1), two tracts split at v=6.2 ---
    # Front/North Courtyard Tract (v=6.2..12.1):
    # 1. Sień Główna / Wielki Hall (u=22.4..28.2, v=6.2..12.1) — beamed oak ceiling, dark oak wainscoting, checkered marble!
    add_palace_room("palac_g_sien", "HALL-0", "Sień Główna (Wielki Hall Parteru)", 0,
                    22.4, 6.2, 28.2, 12.1, "beamed_oak", "marble_checker", "oak_paneling", "grand_vestibule",
                    ["ext_courtyard", "palac_g_klatka_glowna", "palac_g_przesionek_ogrod", "palac_g_delft", "palac_g_korytarz_w"],
                    "photo_video_verified", spawn_uv=(26.8, 9.2))
    # 2. Reprezentacyjna Marmurowa Klatka Schodowa (semi-oval turret: u=18.2..23.2, v=11.6..15.7) — turquoise-gold dome!
    add_palace_room("palac_g_klatka_glowna", "SCHODY-G", "Reprezentacyjna Marmurowa Klatka Schodowa", 0,
                    18.2, 11.6, 23.2, 15.7, "turquoise_dome", "marble_white", "marble_plaster", "grand_staircase",
                    ["palac_g_sien", "palac_f1_hall"], "photo_video_verified", spawn_uv=(21.8, 12.6))
    # 3. Pokój w Stylu Holenderskim / Jadalnia z Kaflami z Delft (page_23: directly East of Grand Hall, u=28.2..33.6, v=6.2..12.1!)
    add_palace_room("palac_g_delft", "DELFT", "Pokój Holenderski (Jadalnia z Kaflami z Delft)", 0,
                    28.2, 6.2, 33.6, 12.1, "rococo_stucco", "parquet_oak", "delft_panel_wall", "delft_dining_room",
                    ["palac_g_sien", "palac_g_salon_wsch", "palac_g_s05"], "photo_video_verified", spawn_uv=(29.4, 7.6))
    # 4. Salon Narożny ze Sztukaterią (page_23: ornate floral stucco ceiling, u=33.6..40.4, v=6.2..12.1!)
    add_palace_room("palac_g_salon_wsch", "SAL-E0", "Salon Narożny ze Sztukaterią (Skrzydło Śr.)", 0,
                    33.6, 6.2, 40.4, 12.1, "rococo_stucco", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["palac_g_delft", "palac_g_sala_kominkowa", "palac_g_sekretariat"], "blueprint_1_200")
    # 5. West Courtyard Vestibule & Sanitariaty (u=10.3..22.4, v=6.2..12.1 — 2 rooms on page_23!)
    add_palace_room("palac_g_korytarz_w", "KOR-0W", "Przejście Zachodnie (Parter)", 0,
                    15.8, 6.2, 22.4, 11.6, "flat_plaster", "tile_modern", "plaster_cream", "corridor_school",
                    ["palac_g_sien", "palac_g_wc_parter", "palac_g_gabinet_wykusz", "palac_g_gabinet_belkowy"], "blueprint_1_200")
    add_palace_room("palac_g_wc_parter", "WC-0", "Sanitariaty Parteru (po przebudowie 2023)", 0,
                    10.3, 6.2, 15.8, 12.1, "flat_plaster", "tile_modern", "tile_white", "restroom",
                    ["palac_g_korytarz_w", "palac_g_s07"], "blueprint_1_200")

    # Rear/South Garden Tract (v=0.4..6.2 — reading East to West directly off page_23.jpg!):
    # 6. Sień Ogrodowa z Kaflami z Delft (u=23.0..26.8, v=0.4..6.2 — full Delft tile passage to South Garden Portal!)
    add_palace_room("palac_g_przesionek_ogrod", "OGROD-0", "Sień Ogrodowa z Kaflami z Delft", 0,
                    23.0, 0.4, 26.8, 6.2, "flat_stucco", "marble_checker", "delft_full_wall", "vestibule_delft",
                    ["palac_g_sien", "ext_park_parterre", "palac_g_gabinet_wykusz", "palac_g_s05"], "photo_video_verified")
    # 7. Gabinet Dyrektora / Kancelaria z Wykuszem (page_23 & page_43 photo 64-67: u=16.5..23.0, v=0.4..6.2 + Erker!)
    add_palace_room("palac_g_gabinet_wykusz", "GAB-DYR", "Gabinet Dyrektora z Wykuszem (Boazeria i Sztukateria)", 0,
                    16.5, 0.4, 23.0, 6.2, "rococo_stucco", "parquet_oak", "honey_oak_paneling", "director_study",
                    ["palac_g_przesionek_ogrod", "palac_g_korytarz_w", "palac_g_gabinet_belkowy"], "photo_video_verified", spawn_uv=(18.4, 2.4))
    # 8. Gabinet Zachodni z Belkowym Sufitem (page_23 & page_43 photo 68-69: u=10.3..16.5, v=0.4..6.2 -> leads into Tower!)
    add_palace_room("palac_g_gabinet_belkowy", "GAB-W0", "Gabinet Zachodni (Sufit Belkowy — Przejście do Wieży)", 0,
                    10.3, 0.4, 16.5, 6.2, "beamed_white", "parquet_oak", "oak_paneling", "office_secretariat",
                    ["palac_g_gabinet_wykusz", "palac_g_korytarz_w", "palac_g_wieza_baza"], "photo_video_verified")
    # 9. Przyziemie Wieży Neogotyckiej ze Sklepieniem Krzyżowym (page_44 photo 70: u=6.1..10.0, v=0.5..5.2!)
    add_palace_room("palac_g_wieza_baza", "WIEZA-0", "Przyziemie Wieży Neogotyckiej (Sklepienie Krzyżowe)", 0,
                    6.1, 0.5, 10.0, 5.2, "cross_vault", "stone_tile", "plaster_cream", "tower_stairs",
                    ["palac_g_gabinet_belkowy", "palac_tower_top"], "photo_video_verified")
    # 10. Sala 5 — Komnata ze Sztukaterią (page_23 & page_44 photo 71: u=26.8..34.4, v=0.4..6.2!)
    add_palace_room("palac_g_s05", "5", "Sala 5 (Matematyka / Chemia — Sztukateria Sufitu)", 0,
                    26.8, 0.4, 34.4, 6.2, "rococo_stucco", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["palac_g_przesionek_ogrod", "palac_g_delft", "palac_g_sekretariat"], "timetable_mapped", "5")
    # 11. Sekretariat Szkoły (page_23: circular stucco medallion + service stair at u=34.4..40.4, v=0.4..6.2!)
    add_palace_room("palac_g_sekretariat", "SEKR", "Sekretariat Szkoły (Medaljon Sufitowy)", 0,
                    34.4, 0.4, 40.4, 6.2, "rococo_stucco", "parquet_oak", "plaster_cream", "office_secretariat",
                    ["palac_g_s05", "palac_g_salon_wsch", "palac_g_biblioteka"], "blueprint_1_200")

    # --- EAST BAROQUE WING GROUND FLOOR (u=40.4..51.4, v=0.3..34.9) — EXACTLY MATCHING page_23 & page_46-47!! ---
    # 12. Biblioteka Szkolna (page_23 top-left & page_44 photo 72: full width, quatrefoil stucco ceiling! u=40.4..51.4, v=0.3..6.4)
    add_palace_room("palac_g_biblioteka", "BIBL", "Biblioteka Szkolna (Sufit z Czteroliściem)", 0,
                    40.4, 0.3, 51.4, 6.4, "rococo_stucco", "parquet_oak", "plaster_cream", "library",
                    ["palac_g_sekretariat", "palac_g_sala_kominkowa"], "photo_video_verified")
    # 13. WIELKA SALA KOMINKOWA / BALOWA Z FILAREM (page_23 & page_47 photo 88-89! FULL WIDTH u=40.4..51.4, v=6.4..16.6!)
    add_palace_room("palac_g_sala_kominkowa", "KOMINK", "Wielka Sala Kominkowa z Filarem (Skrzydło Wsch.)", 0,
                    40.4, 6.4, 51.4, 16.6, "flat_plaster", "stone_tile", "ballroom_pilaster", "grand_fireplace_hall",
                    ["palac_g_salon_wsch", "palac_g_biblioteka", "palac_g_s12", "palac_g_s13"], "photo_video_verified", spawn_uv=(45.5, 12.2))
    # 14 & 15. Two mid-wing classrooms side by side (page_23: v=16.6..22.2, split at u=45.9!)
    add_palace_room("palac_g_s12", "12", "Sala 12 (Biologia / Geografia / BHP)", 0,
                    40.4, 16.6, 45.9, 22.2, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_science",
                    ["palac_g_sala_kominkowa", "palac_g_schody_e"], "timetable_mapped", "12")
    add_palace_room("palac_g_s13", "13", "Sala 13 (Pracownia Zootechniczna i Hodowli)", 0,
                    45.9, 16.6, 51.4, 22.2, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_vet",
                    ["palac_g_sala_kominkowa", "palac_g_schody_e"], "timetable_mapped", "13")
    # 16. East Wing Staircase Hall (page_23: v=22.2..27.6, courtyard entrance door!)
    add_palace_room("palac_g_schody_e", "SCHODY-E", "Klatka Schodowa Skrzydła Wschodniego", 0,
                    40.4, 22.2, 51.4, 27.6, "flat_plaster", "stone_tile", "plaster_cream", "side_staircase",
                    ["palac_g_s12", "palac_g_s13", "palac_g_s14", "palac_g_sklepiona_e", "palac_f1_schody_e", "ext_courtyard"],
                    "blueprint_1_200", spawn_uv=(43.2, 25.0))
    # 17 & 18. Two Vaulted North-End Rooms of East Wing (page_23 & page_46 photo 86-87: v=27.6..34.9, split at u=45.6!)
    add_palace_room("palac_g_s14", "14", "Sala 14 (Sklepiona Trójprzęsłowo — Matematyka)", 0,
                    40.4, 27.6, 45.6, 34.9, "cross_vault", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["palac_g_schody_e", "palac_g_sklepiona_e"], "photo_video_verified", "14")
    add_palace_room("palac_g_sklepiona_e", "SKLEP-E", "Komnata ze Sklepieniem Krzyżowym (Narożnik NE)", 0,
                    45.6, 27.6, 51.4, 34.9, "cross_vault", "parquet_oak", "plaster_cream", "office_secretariat",
                    ["palac_g_schody_e", "palac_g_s14"], "photo_video_verified")

    # --- WEST BAROQUE WING GROUND FLOOR (u=0.2..10.3, v=7.8..34.8) — EXACTLY MATCHING page_23 & page_47 photo 92-93!! ---
    # 19. Cross-Vaulted South Bay of West Wing (u=0.2..10.3, v=7.8..15.6 -> Sala 7!)
    add_palace_room("palac_g_s07", "7", "Sala 7 (Sklepienia Krzyżowe — Matematyka / Angielski)", 0,
                    0.2, 7.8, 10.3, 15.6, "cross_vault", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["palac_g_wc_parter", "palac_g_sien_w"], "photo_video_verified", "7")
    # 20. Transverse Vaulted Vestibule (page_23: v=15.6..18.8)
    add_palace_room("palac_g_sien_w", "KOR-W0", "Sień Przelotowa Skrzydła Zachodniego", 0,
                    0.2, 15.6, 10.3, 18.8, "cross_vault", "stone_tile", "plaster_cream", "corridor_school",
                    ["palac_g_s07", "palac_g_sklepiona_w", "palac_g_schody_w"], "blueprint_1_200")
    # 21. Cross-Vaulted Room West Wing Mid (v=18.8..24.0)
    add_palace_room("palac_g_sklepiona_w", "SKLEP-W", "Komnata Sklepiona (Skrzydło Zachodnie)", 0,
                    0.2, 18.8, 10.3, 24.0, "cross_vault", "parquet_oak", "plaster_cream", "classroom_vet",
                    ["palac_g_sien_w", "palac_g_schody_w"], "photo_video_verified")
    # 22. West Wing Staircase Hall with Courtyard Bay Window (page_23: v=24.0..29.6!)
    add_palace_room("palac_g_schody_w", "SCHODY-W", "Klatka Schodowa Skrzydła Zachodniego (z Wykuszem)", 0,
                    0.2, 24.0, 10.3, 29.6, "flat_plaster", "stone_tile", "plaster_cream", "side_staircase",
                    ["palac_g_sien_w", "palac_g_sklepiona_w", "palac_g_s08", "palac_f1_schody_w", "ext_courtyard"],
                    "blueprint_1_200", spawn_uv=(7.6, 26.8))
    # 23. North End Full-Width Classroom (Sala 8, v=29.6..34.8!)
    add_palace_room("palac_g_s08", "8", "Sala 8 (Diagnostyka wet. / Historia / Polski)", 0,
                    0.2, 29.6, 10.3, 34.8, "cross_vault", "parquet_oak", "plaster_cream", "classroom_vet",
                    ["palac_g_schody_w"], "timetable_mapped", "8")

    # =========================================================================
    # PALACE FIRST FLOOR (I PIĘTRO, floor=1) — EXACTLY MATCHING BIAŁA KARTA page_25.jpg!!
    # =========================================================================
    # 24. WIELKI HALL PIĘTRA (open courtyard gallery on page_25: u=10.3..28.6, v=6.2..12.1!)
    add_palace_room("palac_f1_hall", "HALL-1", "Wielki Hall Piętra (Galeria Reprezentacyjna)", 1,
                    10.3, 6.2, 28.6, 12.1, "flat_stucco", "parquet_oak", "plaster_cream", "grand_hall_f1",
                    ["palac_g_klatka_glowna", "palac_f1_historyczna", "palac_f1_s15", "palac_f1_s16", "palac_f1_s18", "palac_f1_s20"],
                    "photo_video_verified", spawn_uv=(24.5, 9.2))
    # 25. SALA HISTORYCZNA — Grand Neo-Rococo Salon with Erker Bay, Coffered Ceiling, Pseudo-Fireplace & Portraits!
    #     (page_25: u=14.4..26.8, v=0.3..6.2 + South Erker u=17.8..22.1, v=-1.6..0.4!)
    add_palace_room("palac_f1_historyczna", "HIST", "Sala Historyczna (Salon Neorokokowy z Wykuszem)", 1,
                    14.4, 0.3, 26.8, 6.2, "coffered_stucco", "parquet_oak", "sala_historyczna", "sala_historyczna",
                    ["palac_f1_hall", "palac_f1_s15", "palac_f1_s16"], "photo_video_verified", spawn_uv=(20.2, 2.2))
    # 26. Sala 16 (West of Sala Historyczna, oval rococo ceiling on page_25: u=10.3..14.4, v=0.3..6.2!)
    add_palace_room("palac_f1_s16", "16", "Sala 16 (Historia / Edukacja Obywatelska)", 1,
                    10.3, 0.3, 14.4, 6.2, "rococo_stucco", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["palac_f1_hall", "palac_f1_historyczna", "palac_f1_s20"], "timetable_mapped", "16")
    # 27. Sala 15 (East of Sala Historyczna on page_25: u=26.8..33.4, v=0.3..6.2!)
    add_palace_room("palac_f1_s15", "15", "Sala 15 (Biologia / Higiena Zwierząt)", 1,
                    26.8, 0.3, 33.4, 6.2, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_science",
                    ["palac_f1_hall", "palac_f1_historyczna", "palac_f1_s17", "palac_f1_s18"], "timetable_mapped", "15")
    # 28. Sala 17 — Pracownia Chemiczna z Dygestorium (page_25: u=33.4..40.4, v=0.3..6.2!)
    add_palace_room("palac_f1_s17", "17", "Sala 17 (Pracownia Chemiczna z Dygestorium)", 1,
                    33.4, 0.3, 40.4, 6.2, "flat_plaster", "tile_modern", "plaster_cream", "classroom_chemistry",
                    ["palac_f1_s15", "palac_f1_s24", "palac_f1_s23"], "photo_video_verified", "17")
    # 29. Sala 18 — Anteroom East of Wielki Hall (page_25: u=28.6..33.4, v=6.2..12.1!)
    add_palace_room("palac_f1_s18", "18", "Sala 18 (Język Polski / Hodowla Koni)", 1,
                    28.6, 6.2, 33.4, 12.1, "flat_stucco", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["palac_f1_hall", "palac_f1_s15", "palac_f1_s24"], "photo_video_verified", "18")
    # 30. Sala 24 — Ornate Corner Rococo Stucco Salon (page_25 & page_46 photo 83: u=33.4..40.4, v=6.2..12.1!)
    add_palace_room("palac_f1_s24", "24", "Sala 24 (Salon Sztukateryjny / Anatomia i Fizjologia)", 1,
                    33.4, 6.2, 40.4, 12.1, "rococo_stucco", "parquet_oak", "plaster_cream", "classroom_vet",
                    ["palac_f1_s18", "palac_f1_s17", "palac_f1_inf", "palac_f1_s23"], "photo_video_verified", "24")

    # --- EAST WING FIRST FLOOR (u=40.4..51.4, v=0.3..34.9) — EXACTLY MATCHING page_25.jpg LEFT WING! ---
    add_palace_room("palac_f1_s23", "23", "Sala 23 (Geografia / Ekonomika w Rolnictwie)", 1,
                    40.4, 0.3, 51.4, 6.4, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_standard",
                    ["palac_f1_s17", "palac_f1_s24", "palac_f1_inf"], "timetable_mapped", "23")
    add_palace_room("palac_f1_inf", "INF", "Pracownia Informatyczna (24 Laptopy i Drukarka 3D)", 1,
                    40.4, 6.4, 51.4, 13.5, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_computer",
                    ["palac_f1_s23", "palac_f1_s24", "palac_f1_s25", "palac_f1_schody_e"], "photo_video_verified")
    add_palace_room("palac_f1_s25", "25", "Sala 25 (Język Angielski Zawodowy / Hotelarstwo)", 1,
                    45.2, 13.5, 51.4, 22.0, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_language",
                    ["palac_f1_inf", "palac_f1_schody_e"], "timetable_mapped", "25")
    add_palace_room("palac_f1_schody_e", "SCHODY-E1", "Korytarz i Klatka Schodowa I Piętra (Skrzydło Wsch.)", 1,
                    40.4, 13.5, 45.2, 27.4, "flat_plaster", "parquet_oak", "plaster_cream", "corridor_school",
                    ["palac_g_schody_e", "palac_f1_inf", "palac_f1_s25", "palac_f1_nauczycielski"], "blueprint_1_200", spawn_uv=(42.8, 25.0))
    # Pokój Nauczycielski with Scalloped 8-Lobe Stucco Ceiling & Historic Tiled Stoves (page_25 bottom-left & page_47 photo 90-91!)
    add_palace_room("palac_f1_nauczycielski", "PN", "Pokój Nauczycielski (Sztukateria i Zabytkowe Piece)", 1,
                    40.4, 27.4, 51.4, 34.9, "rococo_stucco", "parquet_oak", "plaster_cream", "staff_room_stoves",
                    ["palac_f1_schody_e"], "photo_video_verified")

    # --- WEST WING FIRST FLOOR (u=0.2..10.3, v=7.8..34.9) — EXACTLY MATCHING page_25.jpg RIGHT WING! ---
    add_palace_room("palac_f1_s20", "20", "Sala 20 (Pracownia Architektury Krajobrazu)", 1,
                    0.2, 7.8, 10.3, 13.6, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_computer",
                    ["palac_f1_hall", "palac_f1_s16", "palac_f1_s21"], "photo_video_verified", "20")
    add_palace_room("palac_f1_s21", "21", "Sala 21 (Pracownia Diagnostyki Wet. / EDB)", 1,
                    0.2, 13.6, 10.3, 18.8, "flat_plaster", "parquet_oak", "plaster_lime", "classroom_vet",
                    ["palac_f1_s20", "palac_f1_s22"], "photo_video_verified", "21")
    add_palace_room("palac_f1_s22", "22", "Sala 22 (Pracownia Językowa ze Słuchawkami)", 1,
                    0.2, 18.8, 10.3, 24.4, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_language",
                    ["palac_f1_s21", "palac_f1_schody_w"], "photo_video_verified", "22")
    add_palace_room("palac_f1_schody_w", "SCHODY-W1", "Podest I Piętra — Skrzydło Zachodnie", 1,
                    0.2, 24.4, 10.3, 29.8, "flat_plaster", "parquet_oak", "plaster_cream", "corridor_school",
                    ["palac_g_schody_w", "palac_f1_s22", "palac_f1_s22a"], "blueprint_1_200", spawn_uv=(7.6, 26.8))
    add_palace_room("palac_f1_s22a", "22a", "Sala 22a (Pracownia Języków Zawodowych)", 1,
                    0.2, 29.8, 10.3, 34.9, "flat_plaster", "parquet_oak", "plaster_cream", "classroom_language",
                    ["palac_f1_schody_w"], "timetable_mapped", "22a")

    # Tower Belvedere Top Platform (+28.2m)
    rooms.append({
        "id": "palac_tower_top",
        "code": "WIEZA-TOP",
        "name": "Taras Widokowy Wieży Neogotyckiej (+28 m)",
        "building": "palac",
        "floor": 4,
        "local_uv_box": [6.1, 0.5, 10.0, 5.2],
        "size_m": [3.9, 4.7, 3.0],
        "world_spawn": [tr["tower_world"][0], tr["tower_world"][1], round(tr["origin_world"][2] + 28.2, 2)],
        "ceiling_type": "open_sky",
        "floor_material": "stone_tile",
        "wall_style": "brick_gothic",
        "furniture_preset": "tower_belvedere",
        "subjects": [],
        "connected_to": ["palac_g_wieza_baza"],
        "verification": "lidar_verified",
    })

    # === CAMPUS BUILDINGS (MILESTONES 2 & 3) ===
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

    # Outdoor landmarks
    outdoor = [
        ("ext_main_gate", "BRAMA", "Brama Główna PZS Nr 1 (ul. Główna 2)", [48.0, 22.0, 0.0],
         ["ext_courtyard", "sg_main", "gz_wet", "ckm_hotel", "kz_stajnia", "ext_riding_arena"]),
        ("ext_courtyard", "DZIEDZ", "Dziedziniec Pałacowy (Kostka Granitowa 2025/2026)", uv_to_world(tr, 28.0, 33.0, 0.0),
         ["ext_main_gate", "palac_g_sien", "palac_g_schody_w", "palac_g_schody_e", "willa_hall", "internat_stolowka", "sg_main", "ext_boisko"]),
        ("ext_park_parterre", "PARK", "Zabytkowy Park Pałacowy i Parter Bukszpanowy", uv_to_world(tr, 25.0, -16.0, 0.0),
         ["palac_g_przesionek_ogrod", "ext_boisko", "ext_zss"]),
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
        "project": "PZS Nr 1 w Krzyżowicach — 1:1 Rooms & Navigation Graph (Blueprint-Digitized v2)",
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
    print(f"  [OK] Built exact 1:200-matched rooms_graph.json: {graph['stats']}")

    # Generate visual overlay PNGs drawing EVERY modeled Palace room wall directly over page_23 & page_25!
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
        # On page_23 & page_25: u=51.55 (East) is LEFT (fx0), u=0 (West) is RIGHT (fx1); v=0 (South) is TOP (fy0), v=35 (North) is BOTTOM (fy1)
        def uv_px(u, v):
            px = int((fx0 + (51.55 - u) / 51.55 * (fx1 - fx0)) * W)
            py = int((fy0 + (v / 35.0) * (fy1 - fy0)) * H)
            return px, py

        for r in rooms:
            if r["building"] != "palac" or r["floor"] != fl or "local_uv_box" not in r:
                continue
            u0, v0, u1, v1 = r["local_uv_box"]
            p0 = uv_px(u1, v0)
            p1 = uv_px(u0, v1)
            draw.rectangle([p0[0], p0[1], p1[0], p1[1]], outline=(235, 35, 35), width=4)
            cx, cy = (p0[0] + p1[0]) // 2, (p0[1] + p1[1]) // 2
            lbl = f"{r['code']}"
            draw.rectangle([cx - len(lbl) * 4 - 4, cy - 9, cx + len(lbl) * 4 + 4, cy + 9], fill=(20, 20, 26))
            draw.text((cx - len(lbl) * 3 - 2, cy - 6), lbl, fill=(255, 225, 90))
        im.save(out_img, quality=90)
        print(f"  [OVERLAY] Saved 1:200 verification overlay -> {out_img.name}")


def main():
    buildings = json.loads((PROC_DIR / "campus_buildings_measured.json").read_text(encoding="utf-8"))
    timetable = json.loads((PROC_DIR / "timetable_rooms.json").read_text(encoding="utf-8"))
    tr = compute_palace_transform(buildings)
    build_rooms_graph(tr, buildings, timetable)


if __name__ == "__main__":
    main()
