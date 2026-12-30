"""
Faza 6A: Automatyczne testy weryfikacyjne projektu 1:1 PZS Nr 1 w Krzyżowicach (pytest).
Sprawdza dokładność geodezyjną, spójność grafu pomieszczeń (BFS), kompletność sal z planu lekcji,
integralność plików Blender .blend, nagłówki binarnych plików .glb oraz build produkcyjny Web 3D.
"""
import json
import math
import sys
from collections import deque
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from geo_utils import wgs84_to_2180, epsg2180_to_wgs84


def test_puwg1992_projection_roundtrip_submillimeter():
    lon0, lat0 = 16.8765862, 50.9948904
    e, n = wgs84_to_2180(lon0, lat0)
    # Must fall cleanly inside ULDK parcel 82/35 bounding box
    assert 350920.0 <= e <= 351150.0, f"Easting out of parcel range: {e}"
    assert 349500.0 <= n <= 349860.0, f"Northing out of parcel range: {n}"
    lon1, lat1 = epsg2180_to_wgs84(e, n)
    err_m = math.hypot((lon1 - lon0) * 70000, (lat1 - lat0) * 111320)
    assert err_m < 0.001, f"Roundtrip projection error too large: {err_m:.6f} m"


def test_lidar_palace_dimensions_match_biala_karta_1to200():
    origin = json.loads((ROOT / "pomiary/geodetic_origin.json").read_text(encoding="utf-8"))
    assert 140.0 <= origin["Z0_evrf2007"] <= 150.0

    buildings = json.loads((ROOT / "pomiary/campus_buildings_measured.json").read_text(encoding="utf-8"))
    palace = next(b for b in buildings if b["is_palace"])
    # Biała Karta page_20.jpg states 51.77m x 35m (+~1.8m Erker bay)
    assert abs(palace["length_m"] - 51.77) < 0.6, f"Palace length mismatch: {palace['length_m']}"
    assert 35.0 <= palace["width_m"] <= 37.5, f"Palace width mismatch: {palace['width_m']}"

    spec = json.loads((ROOT / "data/spec/levels.json").read_text(encoding="utf-8"))
    lv = spec["levels"]
    assert abs(lv["z_floor_1"] - 3.69) < 0.01
    assert abs(lv["z_floor_2"] - 6.89) < 0.01
    assert abs(lv["z_eave"] - 6.45) < 0.05
    assert abs(lv["z_ridge_main"] - 12.85) < 0.05
    assert abs(lv["z_ridge_west"] - 12.15) < 0.05

    prof = json.loads((ROOT / "pomiary/palace_lidar_profile.json").read_text(encoding="utf-8"))
    tower_h = prof["tower_detected"]["z_top_95"]
    assert 28.0 <= tower_h <= 31.5, f"Neo-Gothic tower height unexpected: {tower_h}"


def test_nmt_terrain_and_lidar_trees_valid():
    gz = np.load(ROOT / "data/processed/nmt_grid_z.npy")
    assert gz.shape == (261, 261)
    assert not np.isnan(gz).any()
    assert -5.0 < float(gz.min()) < float(gz.max()) < 6.0

    trees = json.loads((ROOT / "data/processed/park_trees_lidar.json").read_text(encoding="utf-8"))
    assert len(trees) >= 450


def test_rooms_graph_covers_all_26_timetable_rooms_and_100pct_bfs_reachable():
    timetable = json.loads((ROOT / "dokumentacja/plan-lekcji/timetable_rooms.json").read_text(encoding="utf-8"))
    graph = json.loads((ROOT / "docs/rooms_graph.json").read_text(encoding="utf-8"))
    rooms = graph["rooms"]
    by_id = {r["id"]: r for r in rooms}

    assert len(timetable) == 26
    mapped_codes = {r["code"] for r in rooms} | {r.get("display_code", r["code"]) for r in rooms}
    missing = set(timetable.keys()) - mapped_codes
    assert not missing, f"Unmapped timetable rooms: {missing}"

    # Verify all 6 adapted west-wing attic rooms (PODD-14..20) exist
    attic_codes = {r["code"] for r in rooms if r["building"] == "palac" and r["floor"] == 2}
    assert attic_codes == {"PODD-14", "PODD-15", "PODD-16", "PODD-17", "PODD-18", "PODD-20"}

    # Verify canonical sale.csv room swap: polygon 22a -> display_code 21 (IT), polygon 21 -> 22a (English)
    assert by_id["palac_f1_s22a"]["display_code"] == "21"
    assert by_id["palac_f1_s21"]["display_code"] == "22a"

    # BFS reachability from Main Gate
    visited = set()
    q = deque(["ext_main_gate"])
    while q:
        cur = q.popleft()
        if cur in visited:
            continue
        visited.add(cur)
        for nb in by_id[cur]["connected_to"]:
            assert nb in by_id, f"Broken edge {cur} -> {nb}"
            if nb not in visited:
                q.append(nb)
    assert len(visited) == len(rooms), f"Unreachable rooms: {set(by_id) - visited}"

    # Verify every Palace room lies cleanly inside the 51.6 x 35.2m envelope
    for r in rooms:
        if r["building"] == "palac" and "local_uv_box" in r:
            u0, v0, u1, v1 = r["local_uv_box"]
            assert 0.0 <= u0 < u1 <= 52.0, f"Room {r['id']} u out of bounds: {u0}..{u1}"
            assert -2.0 <= v0 < v1 <= 35.5, f"Room {r['id']} v out of bounds: {v0}..{v1}"


def test_karta_biala_and_delft_textures_present():
    pages = list((ROOT / "dokumentacja/nid/palac-161512").glob("strona-*.jpg"))
    assert len(pages) == 48, f"Expected 48 Biała Karta pages in dokumentacja/nid/palac-161512, found {len(pages)}"
    tex_dir = ROOT / "data/processed/textures"
    for req in [
        "delft_panel_wall.jpg",
        "delft_full_wall.jpg",
        "blueprint_palace_ground.jpg",
        "blueprint_palace_first.jpg",
        "marble_checker_color.jpg",
        "parquet_oak_color.jpg",
        "brick_gothic_color.jpg",
    ]:
        p = tex_dir / req
        assert p.exists() and p.stat().st_size > 10_000, f"Missing texture: {req}"


def test_blender_files_glbs_doors_and_vite_dist():
    for bf in [
        "00_geodetic_base.blend",
        "01_blueprints_calibr.blend",
        "02_palace_exterior.blend",
        "03_palace_interiors.blend",
        "04_campus_buildings.blend",
        "05_surroundings_park.blend",
        "99_master_assembly.blend",
    ]:
        p = ROOT / "blender" / bf
        assert p.exists() and p.stat().st_size > 50_000, f"Missing/corrupt blend: {bf}"

    models_dir = ROOT / "app/public/models"
    for glb in [
        "palace_exterior.glb",
        "palace_interiors_f0.glb",
        "palace_interiors_f1.glb",
        "palace_interiors_f2.glb",
        "campus_buildings.glb",
        "terrain_surroundings.glb",
        "park_trees.glb",
    ]:
        p = models_dir / glb
        assert p.exists() and p.stat().st_size > 100_000, f"Missing/tiny GLB: {glb}"
        magic = p.read_bytes()[:4]
        assert magic == b"glTF", f"Invalid GLB magic header in {glb}: {magic!r}"

    # Verify Cycles-baked AO lightmaps (UV1) & GPU-instanced park tree manifest
    for lm in ["lightmap_f0.webp", "lightmap_f1.webp", "lightmap_f2.webp"]:
        p = models_dir / lm
        assert p.exists() and p.stat().st_size > 20_000, f"Missing/tiny Cycles AO lightmap: {lm}"
    tree_inst = json.loads((models_dir / "park_tree_instances.json").read_text(encoding="utf-8"))
    assert len(tree_inst) >= 450, f"Too few instanced park trees: {len(tree_inst)}"

    p_doors = json.loads((models_dir / "palace_doors.json").read_text(encoding="utf-8"))
    c_doors = json.loads((models_dir / "campus_doors.json").read_text(encoding="utf-8"))
    assert len(p_doors) + len(c_doors) >= 35
    for d in p_doors + c_doors:
        assert d["width_m"] >= 0.5 and d["height_m"] >= 2.0
        assert all(math.isfinite(c) for c in d["hinge_world"])

    assert (ROOT / "app/dist/index.html").exists(), "Vite production bundle missing!"


def test_palace_collider_and_draco_glbs_compact():
    models_dir = ROOT / "app/public/models"
    for col_name in ("palace_collider.glb", "campus_collider.glb"):
        collider = models_dir / col_name
        assert collider.exists() and collider.stat().st_size > 10_000, f"Missing {col_name}"
        assert collider.read_bytes()[:4] == b"glTF"

    wasm = ROOT / "app/public/draco/draco_decoder.wasm"
    assert wasm.exists() and wasm.stat().st_size > 100_000, "Missing offline Draco WASM decoder"

    # Draco + WebP compression must significantly shrink total GLB bundle vs old 54.2 MB baseline
    total_mb = sum(p.stat().st_size for p in models_dir.glob("*.glb")) / 1e6
    assert total_mb < 35.0, f"GLB bundle still too large after Draco+WebP: {total_mb:.2f} MB"


def test_lidar_to_mesh_roof_rmse_report():
    rep_path = ROOT / "docs/lidar_rmse_report.json"
    assert rep_path.exists(), "Missing docs/lidar_rmse_report.json (run scripts/verify_lidar_rmse.py)"
    rep = json.loads(rep_path.read_text(encoding="utf-8"))
    assert rep["n_roof_points_matched"] >= 2000
    assert abs(rep["mean_signed_bias_m"]) < 0.30, f"Roof vertical bias too high: {rep}"
    assert rep["median_abs_err_m"] < 0.50, f"Roof median abs error too high: {rep}"


def test_sale_csv_parity_with_rooms_graph():
    import csv

    graph = json.loads((ROOT / "docs/rooms_graph.json").read_text(encoding="utf-8"))
    floor_map = {"parter": 0, "I piętro": 1, "II piętro (poddasze zach.)": 2}
    by_key = {(r["floor"], r["code"]): r for r in graph["rooms"] if r["building"] == "palac"}

    with (ROOT / "sale.csv").open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 75
    for row in rows:
        fl = floor_map[row["kondygnacja"].strip()]
        code = row["id_w_planie"].strip()
        assert (fl, code) in by_key, f"Missing sale.csv room in rooms_graph.json: {(fl, code)}"
        assert by_key[(fl, code)]["confidence"] == row["pewnosc"].strip()
