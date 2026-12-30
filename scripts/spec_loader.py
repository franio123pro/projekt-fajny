"""
Shared Golden-Source Loader for PZS Nr 1 w Krzyżowicach (V5):
- Reads single vertical-level truth from `data/spec/levels.json` (USTALENIA.md §3).
- Reads palace floor plans directly from Golden Source `plany/palace_*_corrected.json`
  and applies verified Golden Source overrides:
    1. Recalculated vertical elevations (z_floor_1=3.69, z_ceiling_1=6.57, z_eave=6.45,
       z_floor_2=6.89, z_ridge_main=12.85, z_ridge_east=12.85, z_ridge_west=12.15).
    2. E4 (F0-004) & E5 (F0-005) converted from exterior doors to modern windows.
    3. Obsolete 1983 ZAP-W1 WC cubicles removed on F1 per 2006 project (`rzut-pietra.pdf`).
    4. Main staircase axis unified to (20.54, 13.10) across F0 and F1.
- Reads canonical room registry & confidence levels from `sale.csv`.
- Supplies the metric 1:1 West-Wing Attic (floor=2, `PODD-14..20`) plan from `rzut-poddasza.pdf`.
"""
from __future__ import annotations

import copy
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "data" / "spec" / "levels.json"
PLANY_DIR = ROOT / "plany"
POMIARY_DIR = ROOT / "pomiary"
SALE_CSV = ROOT / "sale.csv"


def load_levels_spec() -> dict:
    return json.loads(SPEC_PATH.read_text(encoding="utf-8"))


def load_sale_csv() -> dict[tuple[int, str], dict]:
    """Return canonical room registry from `sale.csv` keyed by `(floor_int, id_w_planie)`."""
    floor_map = {
        "parter": 0,
        "I piętro": 1,
        "II piętro (poddasze zach.)": 2,
    }
    out: dict[tuple[int, str], dict] = {}
    with SALE_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            fl = floor_map.get(row["kondygnacja"].strip(), 0)
            code = row["id_w_planie"].strip()
            out[(fl, code)] = {
                "code": code,
                "floor": fl,
                "area_m2": float(row["powierzchnia_m2"]) if row["powierzchnia_m2"].strip() else None,
                "ceiling": row["sufit"].strip(),
                "ustalenie": row["ustalenie"].strip(),
                "pewnosc": row["pewnosc"].strip(),
                "podstawa": row["podstawa"].strip(),
            }
    return out


def build_attic_west_plan(spec: dict) -> dict:
    """
    Metric 1:1 plan for adapted West (Right) Wing Attic (floor=2, `PODD-14..20`),
    digitized from `dokumentacja/poddasze-2018/rzut-poddasza.pdf` & `st2018.pdf`:
    - Floor z = 6.89 m, ceiling z = 9.55 m, knee walls = 0.80 m (u = 0.90 and u = 9.65).
    - PODD-14 (55.32 m2): South attic classroom (v = 16.60..23.15)
    - PODD-15 (17.70 m2): Central attic corridor along east/courtyard side (u = 4.65..9.65, v = 23.25..28.55)
    - PODD-20: Stairwell arriving from F1 ZAP-W1/SCHODY-W1 (u = 0.90..4.55, v = 23.25..25.65)
    - PODD-17 (10.02 m2) & PODD-16 (5.62 m2): Utility rooms (u = 0.90..4.55, v = 25.75..28.55)
    - PODD-18 (33.82 m2): North attic classroom with 2 oval gable windows (v = 28.65..34.35)
    """
    lv = spec["levels"]
    z2 = float(lv["z_floor_2"])
    zc2 = float(lv["z_ceiling_2"])
    dh = float(spec["openings"]["f2_door_height"])

    rooms = [
        {
            "code": "PODD-14",
            "area_m2": 55.32,
            "ceiling": "skosy",
            "spawn_uv": [5.28, 19.90],
            "polygon_uv": [[0.90, 16.60], [9.65, 16.60], [9.65, 23.15], [0.90, 23.15]],
        },
        {
            "code": "PODD-15",
            "area_m2": 17.70,
            "ceiling": "skosy",
            "spawn_uv": [6.90, 25.90],
            "polygon_uv": [[4.65, 23.25], [9.65, 23.25], [9.65, 28.55], [4.65, 28.55]],
        },
        {
            "code": "PODD-20",
            "area_m2": 8.76,
            "ceiling": "skosy",
            "spawn_uv": [3.55, 24.45],
            "polygon_uv": [[0.90, 23.25], [4.55, 23.25], [4.55, 25.65], [0.90, 25.65]],
        },
        {
            "code": "PODD-17",
            "area_m2": 10.02,
            "ceiling": "skosy",
            "spawn_uv": [2.75, 26.55],
            "polygon_uv": [[0.90, 25.75], [4.55, 25.75], [4.55, 27.35], [0.90, 27.35]],
        },
        {
            "code": "PODD-16",
            "area_m2": 5.62,
            "ceiling": "skosy",
            "spawn_uv": [2.75, 27.95],
            "polygon_uv": [[0.90, 27.45], [4.55, 27.45], [4.55, 28.55], [0.90, 28.55]],
        },
        {
            "code": "PODD-18",
            "area_m2": 33.82,
            "ceiling": "skosy",
            "spawn_uv": [5.28, 31.40],
            "polygon_uv": [[0.90, 28.65], [9.65, 28.65], [9.65, 34.35], [0.90, 34.35]],
        },
    ]

    # Doors connecting PODD-15 corridor to stairs (PODD-20), classrooms (PODD-14, PODD-18), and utility rooms (16, 17)
    openings = [
        {
            "id": "F2-D20",
            "kind": "interior_door",
            "axis": "v",
            "center_uv": [4.60, 24.45],
            "width_m": 0.90,
            "wall_thickness_m": 0.14,
            "z_bottom": z2,
            "z_top": round(z2 + dh, 2),
            "label": "Wejście na poddasze (Klatka PODD-20)",
            "swing": 1,
            "gap_polygon_uv": [[4.53, 24.00], [4.67, 24.00], [4.67, 24.90], [4.53, 24.90]],
        },
        {
            "id": "F2-D14",
            "kind": "interior_door",
            "axis": "u",
            "center_uv": [6.50, 23.20],
            "width_m": 0.90,
            "wall_thickness_m": 0.14,
            "z_bottom": z2,
            "z_top": round(z2 + dh, 2),
            "label": "Sala poddasza (poz. 14)",
            "swing": 1,
            "gap_polygon_uv": [[6.05, 23.13], [6.95, 23.13], [6.95, 23.27], [6.05, 23.27]],
        },
        {
            "id": "F2-D18",
            "kind": "interior_door",
            "axis": "u",
            "center_uv": [6.50, 28.60],
            "width_m": 0.90,
            "wall_thickness_m": 0.14,
            "z_bottom": z2,
            "z_top": round(z2 + dh, 2),
            "label": "Sala poddasza z owalnymi oknami (poz. 18)",
            "swing": -1,
            "gap_polygon_uv": [[6.05, 28.53], [6.95, 28.53], [6.95, 28.67], [6.05, 28.67]],
        },
        {
            "id": "F2-D17",
            "kind": "interior_door",
            "axis": "v",
            "center_uv": [4.60, 26.55],
            "width_m": 0.90,
            "wall_thickness_m": 0.14,
            "z_bottom": z2,
            "z_top": round(z2 + dh, 2),
            "label": "Pomieszczenie gospodarcze (poz. 17)",
            "swing": 1,
            "gap_polygon_uv": [[4.53, 26.10], [4.67, 26.10], [4.67, 27.00], [4.53, 27.00]],
        },
        {
            "id": "F2-D16",
            "kind": "interior_door",
            "axis": "v",
            "center_uv": [4.60, 28.00],
            "width_m": 0.90,
            "wall_thickness_m": 0.14,
            "z_bottom": z2,
            "z_top": round(z2 + dh, 2),
            "label": "Pomieszczenie gospodarcze (poz. 16)",
            "swing": 1,
            "gap_polygon_uv": [[4.53, 27.55], [4.67, 27.55], [4.67, 28.45], [4.53, 28.45]],
        },
    ]

    return {
        "building": "palac",
        "floor": 2,
        "source_scan": "dokumentacja/poddasze-2018/rzut-poddasza.pdf",
        "levels_z": {
            "z_floor_2": {"value": z2, "status": "probable", "source": "USTALENIA.md §3 (19x16.84 cm)"},
            "z_ceiling_2": {"value": zc2, "status": "probable", "source": "st2018.pdf collar-beam soffit"},
        },
        "rooms": rooms,
        "openings": openings,
    }


def load_palace_plans(spec: dict | None = None) -> dict[int, dict]:
    """Load Golden Source `plany/palace_{ground,first}_corrected.json` + Attic F2, normalized to `levels.json`."""
    if spec is None:
        spec = load_levels_spec()
    lv = spec["levels"]
    op_cfg = spec["openings"]
    convert_ids = set(op_cfg.get("entrances_converted_to_windows", ["F0-004", "F0-005"]))

    plans: dict[int, dict] = {}
    for floor, fname in [(0, "palace_ground_corrected.json"), (1, "palace_first_corrected.json")]:
        raw = json.loads((PLANY_DIR / fname).read_text(encoding="utf-8"))
        plan = copy.deepcopy(raw)

        # 1. Update levels_z to USTALENIA.md §3
        plan["levels_z"] = {
            "z_eave": {"value": lv["z_eave"], "status": "confirmed", "source": "USTALENIA.md §3 LiDAR"},
            "z_ridge": {"value": lv["z_ridge_main"], "status": "confirmed", "source": "USTALENIA.md §3 LiDAR"},
            "z_ridge_west": {"value": lv["z_ridge_west"], "status": "confirmed", "source": "USTALENIA.md §3 LiDAR"},
            "z_ridge_east": {"value": lv["z_ridge_east"], "status": "confirmed", "source": "USTALENIA.md §3 LiDAR"},
            "z_floor_0": {"value": lv["z_floor_0"], "status": "assumed", "source": "USTALENIA.md §3"},
            "z_ceiling_0": {"value": lv["z_ceiling_0"], "status": "probable", "source": "z_floor_1 - 0.25m slab"},
            "z_floor_1": {"value": lv["z_floor_1"], "status": "probable", "source": "USTALENIA.md §3 (rzut-pietra.pdf +3.34)"},
            "z_ceiling_1": {"value": lv["z_ceiling_1"], "status": "probable", "source": "USTALENIA.md §3 (h=2.88m)"},
            "z_floor_2": {"value": lv["z_floor_2"], "status": "probable", "source": "USTALENIA.md §3 (19x16.84cm)"},
        }

        # 2. Unify main staircase axis to USTALENIA.md §4 (20.54, 13.10)
        if "main_staircase" in plan:
            plan["main_staircase"]["newel_uv"] = list(spec["main_staircase"]["axis_uv"])
            plan["main_staircase"]["r_inner_m"] = spec["main_staircase"]["r_inner_m"]
            plan["main_staircase"]["r_outer_m"] = spec["main_staircase"]["r_outer_m"]

        # 3. Remove obsolete 1983 ZAP-W1 WC cubicles on F1 per 2006 rzut-pietra.pdf
        if floor == 1:
            plan["cubicle_polygons"] = []
            plan["openings"] = [o for o in plan["openings"] if o["kind"] != "cubicle_door"]

        # 4. Recalculate opening vertical bounds + convert E4/E5 to modern windows
        z_fl = float(lv["z_floor_0"] if floor == 0 else lv["z_floor_1"])
        z_win0 = float(op_cfg["f0_window_z_bottom"] if floor == 0 else op_cfg["f1_window_z_bottom"])
        z_win1 = float(op_cfg["f0_window_z_top"] if floor == 0 else op_cfg["f1_window_z_top"])
        door_h = float(op_cfg["f0_door_height"] if floor == 0 else op_cfg["f1_door_height"])

        for o in plan["openings"]:
            oid = o["id"]
            if oid in convert_ids:
                o["kind"] = "window"
                o["z_bottom"] = z_win0
                o["z_top"] = z_win1
                o["label"] = f"{o.get('label', oid)} (zamurowane na okno — stan współczesny)"
            elif o["kind"] == "window":
                o["z_bottom"] = z_win0
                o["z_top"] = z_win1
            elif o["kind"] == "exterior_entrance":
                o["z_bottom"] = z_fl
                o["z_top"] = round(z_fl + 2.45, 2)
            elif o["kind"] in ("interior_door", "passage"):
                o["z_bottom"] = z_fl
                o["z_top"] = round(z_fl + door_h, 2)
            elif o["kind"] == "cubicle_door":
                o["z_bottom"] = z_fl
                o["z_top"] = round(z_fl + 2.00, 2)

        plans[floor] = plan

    plans[2] = build_attic_west_plan(spec)
    return plans
