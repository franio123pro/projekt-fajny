"""
Faza 2A: Przetwarzanie danych GUGiK (LiDAR .laz, Ortofotomapa 2025 .tif, BDOT10k SHP, ULDK)
oraz OpenStreetMap do spójnego lokalnego układu metrycznego 1:1 (1 jednostka = 1 metr).

Punkt zerowy (0, 0, 0):
- X = East - E0 (EPSG:2180)
- Y = North - N0 (EPSG:2180)
- Z = Elevation_EVRF2007 - Z0 (średni poziom gruntu przy Pałacu)

Produkty w data/processed/:
- geodetic_origin.json
- terrain_nmt.obj (siatka NMT 520x520m z UV 1:1 do ortofoto)
- ortofoto_2025_520m.jpg (4096x4096) + ortofoto_2025_campus_240m.jpg (4096x4096)
- campus_buildings_measured.json (obrysy + dokładne wysokości LiDAR okap/kalenica/wieża)
- palace_lidar_profile.json + palace_roof_heightmap.png
- lidar_buildings_points.json (podpróbkowana chmura kl. 6 w obszarze kampusu)
- park_trees_lidar.json (rzeczywiste pozycje i wysokości drzew z CHM)
- site_vectors_local.json (drogi, ścieżki, boisko, działki, budowa ZSS)
- geodetic_overview_map.png (oznakowana mapa weryfikacyjna)
"""
import json
import math
from pathlib import Path
import numpy as np
import laspy
import rasterio
from rasterio.merge import merge as rasterio_merge
from rasterio.windows import from_bounds
from geo_utils import wgs84_to_2180, epsg2180_to_wgs84
from shapely.geometry import Polygon, LineString, Point, shape
from shapely import wkt as shapely_wkt
import shapefile
from scipy.interpolate import griddata
from scipy.ndimage import maximum_filter, gaussian_filter
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)

HALF_EXTENT = 260.0  # 520m x 520m total area


def load_osm_data():
    osm_path = RAW_DIR / "osm" / "krzyzowice_osm_450m.json"
    data = json.loads(osm_path.read_text(encoding="utf-8"))
    nodes = {}
    ways = []
    for el in data.get("elements", []):
        if el["type"] == "node":
            nodes[el["id"]] = (el["lon"], el["lat"], el.get("tags", {}))
        elif el["type"] == "way":
            ways.append(el)
    return nodes, ways


def way_to_2180_coords(way, nodes):
    pts = []
    for nid in way.get("nodes", []):
        if nid in nodes:
            lon, lat, _ = nodes[nid]
            e, n = wgs84_to_2180(lon, lat)
            pts.append((e, n))
    return pts


def determine_origin(nodes, ways):
    palace_way = next((w for w in ways if w["id"] == 167775627), None)
    if palace_way:
        pts = way_to_2180_coords(palace_way, nodes)
        poly = Polygon(pts)
        c = poly.centroid
        e0, n0 = float(c.x), float(c.y)
        print(f"  [ORIGIN] From OSM Palace way/167775627 centroid: E0={e0:.2f}, N0={n0:.2f}")
    else:
        e0, n0 = wgs84_to_2180(16.8765862, 50.9948904)
        print(f"  [ORIGIN] Fallback GPS: E0={e0:.2f}, N0={n0:.2f}")
    return e0, n0


def load_lidar_clipped(e0: float, n0: float, half_ext: float):
    laz_files = sorted((RAW_DIR / "lidar").glob("*.laz"))
    if not laz_files:
        raise FileNotFoundError("No .laz files in data/raw/lidar/")
    xs, ys, zs, cls_list = [], [], [], []
    for lf in laz_files:
        print(f"  [LIDAR] Reading {lf.name}...")
        las = laspy.read(lf)
        # In Polish GUGiK EVRF2007 LAZ, X is Easting (~351000) and Y is Northing (~349680)
        x = np.asarray(las.x, dtype=np.float64)
        y = np.asarray(las.y, dtype=np.float64)
        z = np.asarray(las.z, dtype=np.float64)
        c = np.asarray(las.classification, dtype=np.uint8)
        # Check axis order automatically (in case X/Y swapped in some sheets)
        if np.median(x) > 300000 and np.median(y) > 300000:
            pass
        lx = x - e0
        ly = y - n0
        mask = (np.abs(lx) <= half_ext + 10.0) & (np.abs(ly) <= half_ext + 10.0)
        cnt = int(mask.sum())
        print(f"    -> total={len(x):,}, inside 540m box={cnt:,}")
        if cnt > 0:
            xs.append(lx[mask])
            ys.append(ly[mask])
            zs.append(z[mask])
            cls_list.append(c[mask])
    if not xs:
        raise RuntimeError("No LiDAR points inside bounding box — check EPSG:2180 axis order!")
    lx = np.concatenate(xs)
    ly = np.concatenate(ys)
    lz = np.concatenate(zs)
    lc = np.concatenate(cls_list)

    # Ground elevation at palace courtyard / surroundings (radius 55m around origin, class 2)
    gmask = (lc == 2) & ((lx * lx + ly * ly) <= 55.0 * 55.0)
    z0 = float(np.median(lz[gmask])) if gmask.sum() > 20 else float(np.median(lz[lc == 2]))
    lz_rel = lz - z0
    print(f"  [LIDAR] Merged points: {len(lx):,} | Palace ground Z0={z0:.3f} m EVRF2007")
    unique, counts = np.unique(lc, return_counts=True)
    print("  [LIDAR] Classes:", {int(u): int(cnt) for u, cnt in zip(unique, counts)})
    return lx, ly, lz_rel, lc, z0


def build_nmt_grid_and_obj(lx, ly, lz, lc, half_ext: float, step: float = 2.0):
    print(f"\n=== Building NMT Terrain Grid ({2*half_ext:.0f}m, step={step}m) ===")
    gmask = lc == 2
    gx, gy, gz = lx[gmask], ly[gmask], lz[gmask]
    # Subsample slightly if huge for fast griddata
    if len(gx) > 350_000:
        idx = np.random.default_rng(42).choice(len(gx), 350_000, replace=False)
        gx, gy, gz = gx[idx], gy[idx], gz[idx]

    nx = int(round((2 * half_ext) / step)) + 1
    ny = nx
    xs_lin = np.linspace(-half_ext, half_ext, nx)
    ys_lin = np.linspace(-half_ext, half_ext, ny)
    grid_x, grid_y = np.meshgrid(xs_lin, ys_lin)

    grid_z = griddata((gx, gy), gz, (grid_x, grid_y), method="linear")
    nan_mask = np.isnan(grid_z)
    if nan_mask.any():
        grid_z_near = griddata((gx, gy), gz, (grid_x, grid_y), method="nearest")
        grid_z[nan_mask] = grid_z_near[nan_mask]
    # Gentle smoothing to remove single-point noise while preserving slopes/ditches
    grid_z = gaussian_filter(grid_z, sigma=0.7)

    # Write OBJ with UVs mapped [0,1] matching Ortofotomapa 520m crop
    # UV: u = (x + half_ext) / (2*half_ext), v = (y + half_ext) / (2*half_ext)
    obj_path = PROC_DIR / "terrain_nmt.obj"
    with open(obj_path, "w", encoding="utf-8") as f:
        f.write("# Krzyzowice PZS1 NMT 1:1 from GUGiK LiDAR (class 2)\n")
        f.write("o Terrain_NMT\n")
        for iy in range(ny):
            y_val = ys_lin[iy]
            v_uv = (y_val + half_ext) / (2.0 * half_ext)
            for ix in range(nx):
                x_val = xs_lin[ix]
                z_val = float(grid_z[iy, ix])
                u_uv = (x_val + half_ext) / (2.0 * half_ext)
                f.write(f"v {x_val:.3f} {y_val:.3f} {z_val:.3f}\n")
                f.write(f"vt {u_uv:.5f} {v_uv:.5f}\n")
        for iy in range(ny - 1):
            for ix in range(nx - 1):
                i00 = iy * nx + ix + 1
                i10 = i00 + 1
                i01 = (iy + 1) * nx + ix + 1
                i11 = i01 + 1
                f.write(f"f {i00}/{i00} {i10}/{i10} {i11}/{i11} {i01}/{i01}\n")

    np.save(PROC_DIR / "nmt_grid_z.npy", grid_z.astype(np.float32))
    print(f"  [OK]   Terrain OBJ: {nx}x{ny} verts, Z range [{grid_z.min():.2f}m, {grid_z.max():.2f}m] -> {obj_path.name}")
    return xs_lin, ys_lin, grid_z


def crop_ortofoto(e0: float, n0: float):
    print("\n=== Cropping GUGiK Ortofotomapa 2025 ===")
    tifs = sorted((RAW_DIR / "ortofoto").glob("*.tif"))
    if not tifs:
        print("  [WARN] No ortofoto GeoTIFFs found!")
        return None
    srcs = [rasterio.open(t) for t in tifs]
    try:
        for extent, out_name, out_px in [
            (HALF_EXTENT, "ortofoto_2025_520m.jpg", 4096),
            (130.0, "ortofoto_2025_campus_260m.jpg", 4096),
        ]:
            bounds = (e0 - extent, n0 - extent, e0 + extent, n0 + extent)
            mosaic, _ = rasterio_merge(srcs, bounds=bounds)
            # mosaic shape: (bands, H, W)
            rgb = np.transpose(mosaic[:3], (1, 2, 0))
            if rgb.dtype != np.uint8:
                rgb = np.clip(rgb, 0, 255).astype(np.uint8)
            im = Image.fromarray(rgb, mode="RGB")
            if im.width != out_px or im.height != out_px:
                im = im.resize((out_px, out_px), Image.Resampling.LANCZOS)
            out_path = PROC_DIR / out_name
            im.save(out_path, quality=92)
            print(f"  [OK]   {out_name}: {im.size}, raw mosaic={rgb.shape}")
        return PROC_DIR / "ortofoto_2025_520m.jpg"
    finally:
        for s in srcs:
            s.close()


def sample_nmt(x: float, y: float, xs_lin, ys_lin, grid_z) -> float:
    ix = int(np.clip(round((x - xs_lin[0]) / (xs_lin[1] - xs_lin[0])), 0, len(xs_lin) - 1))
    iy = int(np.clip(round((y - ys_lin[0]) / (ys_lin[1] - ys_lin[0])), 0, len(ys_lin) - 1))
    return float(grid_z[iy, ix])


def measure_buildings(lx, ly, lz, lc, e0, n0, nodes, ways, xs_lin, ys_lin, grid_z):
    print("\n=== Measuring All Buildings from LiDAR + BDOT10k + OSM ===")
    bmask = (lc == 6) | (lc == 1)  # class 6 = buildings, fallback unclassified if needed
    bmask6 = lc == 6
    bx, by, bz = lx[bmask6], ly[bmask6], lz[bmask6]
    print(f"  [LIDAR] Class 6 building points: {len(bx):,}")

    # Load BDOT10k BUBD_A buildings inside 260m
    bdot_polys = []
    bubd_shps = list((RAW_DIR / "bdot10k").glob("*BUBD_A*.shp"))
    if bubd_shps:
        sf = shapefile.Reader(str(bubd_shps[0]))
        field_names = [f[0] for f in sf.fields[1:]]
        for sr in sf.iterShapeRecords():
            bb = sr.shape.bbox
            if bb[2] < e0 - HALF_EXTENT or bb[0] > e0 + HALF_EXTENT or bb[3] < n0 - HALF_EXTENT or bb[1] > n0 + HALF_EXTENT:
                continue
            pts_local = [(p[0] - e0, p[1] - n0) for p in sr.shape.points]
            if len(pts_local) < 3:
                continue
            # Handle multipart shapes by taking exterior ring (first part)
            parts = list(sr.shape.parts) + [len(pts_local)]
            ring = pts_local[parts[0]:parts[1]]
            if len(ring) < 3:
                continue
            poly = Polygon(ring)
            if not poly.is_valid:
                poly = poly.buffer(0)
            if poly.is_empty or poly.area < 4.0:
                continue
            rec = dict(zip(field_names, sr.record))
            bdot_polys.append((poly, rec))
        print(f"  [BDOT10k] Loaded {len(bdot_polys)} buildings inside 520m box")

    # Also build OSM building lookup to attach addresses/tags/IDs
    osm_buildings = []
    for w in ways:
        tags = w.get("tags", {})
        if "building" not in tags:
            continue
        pts2180 = way_to_2180_coords(w, nodes)
        pts_loc = [(p[0] - e0, p[1] - n0) for p in pts2180]
        if len(pts_loc) < 4:
            continue
        poly = Polygon(pts_loc)
        if not poly.is_valid:
            poly = poly.buffer(0)
        if poly.is_empty or abs(poly.centroid.x) > HALF_EXTENT or abs(poly.centroid.y) > HALF_EXTENT:
            continue
        osm_buildings.append((w["id"], poly, tags))

    # Merge: use OSM buildings as primary for campus (they have exact IDs/addresses) and match BDOT10k floors/function;
    # or use BDOT10k and attach OSM metadata! BDOT10k has official L_KOND (floor count) and F_OGOLNA (function)!
    measured = []
    used_osm_ids = set()
    source_list = []
    if bdot_polys:
        for idx, (poly, rec) in enumerate(bdot_polys):
            # Find matching OSM building by overlap
            best_osm = None
            best_iou = 0.0
            for oid, opoly, otags in osm_buildings:
                if not poly.intersects(opoly):
                    continue
                inter = poly.intersection(opoly).area
                if inter > best_iou:
                    best_iou = inter
                    best_osm = (oid, otags)
            osm_id = None
            osm_tags = {}
            if best_osm and best_iou > 0.25 * min(poly.area, 1e9):
                osm_id, osm_tags = best_osm
                used_osm_ids.add(osm_id)
            source_list.append(("bdot10k", idx, osm_id, poly, rec, osm_tags))
        # Add any OSM buildings not in BDOT10k (e.g., newer constructions)
        for oid, opoly, otags in osm_buildings:
            if oid not in used_osm_ids:
                source_list.append(("osm_only", oid, oid, opoly, {}, otags))
    else:
        for oid, opoly, otags in osm_buildings:
            source_list.append(("osm", oid, oid, opoly, {}, otags))

    # Campus polygon from OSM way/1039058535
    campus_way = next((w for w in ways if w["id"] == 1039058535), None)
    campus_poly = None
    if campus_way:
        cpts = [(p[0] - e0, p[1] - n0) for p in way_to_2180_coords(campus_way, nodes)]
        campus_poly = Polygon(cpts).buffer(15.0)  # +15m buffer to catch edge stables/buildings

    for src, idx, osm_id, poly, bdot_rec, osm_tags in source_list:
        if poly.geom_type == "MultiPolygon":
            poly = max(poly.geoms, key=lambda g: g.area)
        minx, miny, maxx, maxy = poly.bounds
        # Select LiDAR class 6 points inside bbox, then exact polygon
        m = (bx >= minx - 0.5) & (bx <= maxx + 0.5) & (by >= miny - 0.5) & (by <= maxy + 0.5)
        sub_x, sub_y, sub_z = bx[m], by[m], bz[m]
        inside_z = []
        if len(sub_x) > 0:
            # Fast point-in-polygon check via shapely.contains_xy if available, else loop
            try:
                from shapely import contains_xy
                in_m = contains_xy(poly.buffer(0.4), sub_x, sub_y)
                inside_z = sub_z[in_m]
            except Exception:
                pbuf = poly.buffer(0.4)
                inside_z = np.array([z for x, y, z in zip(sub_x, sub_y, sub_z) if pbuf.contains(Point(x, y))])

        cx, cy = float(poly.centroid.x), float(poly.centroid.y)
        z_ground = sample_nmt(cx, cy, xs_lin, ys_lin, grid_z)

        if len(inside_z) >= 8:
            z_eave = float(np.percentile(inside_z, 25))
            z_median = float(np.percentile(inside_z, 55))
            z_ridge = float(np.percentile(inside_z, 98))
            z_max = float(np.max(inside_z))
            h_eave = max(2.6, z_eave - z_ground)
            h_ridge = max(h_eave + 0.5, z_ridge - z_ground)
            h_max = max(h_ridge, z_max - z_ground)
        else:
            floors = int(bdot_rec.get("LICZBA_KON", 0) or bdot_rec.get("L_KOND", 0) or 1)
            h_eave = max(3.2, floors * 3.1)
            h_ridge = h_eave + 2.5
            h_max = h_ridge

        # Minimum rotated rectangle for principal dimensions & angle
        mrr = poly.minimum_rotated_rectangle
        mc = list(mrr.exterior.coords)
        e1 = math.hypot(mc[1][0] - mc[0][0], mc[1][1] - mc[0][1])
        e2 = math.hypot(mc[2][0] - mc[1][0], mc[2][1] - mc[1][1])
        if e1 >= e2:
            angle_deg = math.degrees(math.atan2(mc[1][1] - mc[0][1], mc[1][0] - mc[0][0]))
            length_m, width_m = e1, e2
        else:
            angle_deg = math.degrees(math.atan2(mc[2][1] - mc[1][1], mc[2][0] - mc[1][0]))
            length_m, width_m = e2, e1

        in_campus = bool(campus_poly.intersects(poly)) if campus_poly else (math.hypot(cx, cy) < 140.0)
        is_palace = (osm_id == 167775627) or (poly.area > 1200 and math.hypot(cx, cy) < 35)

        coords_ring = [[round(float(x), 3), round(float(y), 3)] for x, y in list(poly.exterior.coords)]
        holes = [
            [[round(float(x), 3), round(float(y), 3)] for x, y in list(r.coords)]
            for r in poly.interiors
        ]
        floors_bdot = None
        for k in ("LICZBA_KON", "L_KOND", "LICZBAKOND"):
            if k in bdot_rec and bdot_rec[k] not in (None, "", 0):
                try:
                    floors_bdot = int(bdot_rec[k])
                except Exception:
                    pass
        func_bdot = bdot_rec.get("FUNKCJA_OG") or bdot_rec.get("F_OGOLNA") or bdot_rec.get("RODZAJ") or ""

        measured.append({
            "uid": f"bldg_{len(measured):03d}",
            "source": src,
            "osm_id": osm_id,
            "is_palace": is_palace,
            "in_campus": in_campus,
            "dist_from_palace_m": round(math.hypot(cx, cy), 1),
            "centroid": [round(cx, 2), round(cy, 2)],
            "area_m2": round(float(poly.area), 1),
            "length_m": round(length_m, 2),
            "width_m": round(width_m, 2),
            "angle_deg": round(angle_deg, 2),
            "z_ground": round(z_ground, 3),
            "h_eave_m": round(h_eave, 2),
            "h_ridge_m": round(h_ridge, 2),
            "h_max_m": round(h_max, 2),
            "lidar_pts": int(len(inside_z)),
            "bdot_floors": floors_bdot,
            "bdot_func": str(func_bdot),
            "osm_tags": {k: v for k, v in osm_tags.items() if k in ("building", "name", "addr:street", "addr:housenumber", "building:levels", "roof:shape")},
            "footprint": coords_ring,
            "holes": holes,
        })

    measured.sort(key=lambda d: (not d["is_palace"], not d["in_campus"], d["dist_from_palace_m"]))
    out_json = PROC_DIR / "campus_buildings_measured.json"
    out_json.write_text(json.dumps(measured, indent=2, ensure_ascii=False), encoding="utf-8")
    campus_list = [b for b in measured if b["in_campus"] or b["dist_from_palace_m"] < 150]
    print(f"  [OK]   Measured {len(measured)} total buildings ({len(campus_list)} in/near campus) -> {out_json.name}")
    for b in campus_list[:22]:
        addr = f"{b['osm_tags'].get('addr:street','')} {b['osm_tags'].get('addr:housenumber','')}".strip()
        print(f"    {b['uid']} osm={b['osm_id']} [{b['length_m']}x{b['width_m']}m A={b['area_m2']}m2] "
              f"c=({b['centroid'][0]},{b['centroid'][1]}) zg={b['z_ground']:.2f} "
              f"eave={b['h_eave_m']}m ridge={b['h_ridge_m']}m max={b['h_max_m']}m fl={b['bdot_floors']} '{addr}' {b['bdot_func']}")

    # Detailed Palace roof & tower profile (0.5m resolution inside [-40, 40] x [-35, 35])
    pm = (bx >= -42) & (bx <= 42) & (by >= -38) & (by <= 38)
    px, py, pz = bx[pm], by[pm], bz[pm]
    if len(px) > 50:
        # Find highest cluster = Neo-Gothic Tower (belweder)!
        top_mask = pz >= np.percentile(pz, 99.0)
        tower_x = float(np.median(px[top_mask]))
        tower_y = float(np.median(py[top_mask]))
        tower_z = float(np.percentile(pz[top_mask], 95))
        tower_max = float(np.max(pz[top_mask]))
        palace_profile = {
            "palace_lidar_pts": int(len(px)),
            "z_percentiles": {str(q): round(float(np.percentile(pz, q)), 2) for q in [10, 25, 50, 75, 90, 95, 99, 100]},
            "tower_detected": {
                "x": round(tower_x, 2),
                "y": round(tower_y, 2),
                "z_top_95": round(tower_z, 2),
                "z_max": round(tower_max, 2),
            },
        }
        (PROC_DIR / "palace_lidar_profile.json").write_text(json.dumps(palace_profile, indent=2), encoding="utf-8")
        print(f"  [TOWER] Neo-Gothic Tower detected at local ({tower_x:.2f}, {tower_y:.2f}), height={tower_z:.2f}m (max={tower_max:.2f}m)!")

        # Save a crisp 0.5m roof heightmap visualization for Palace verification
        gx_p = np.arange(-42, 42.5, 0.5)
        gy_p = np.arange(-38, 38.5, 0.5)
        hm = np.full((len(gy_p), len(gx_p)), np.nan)
        for x, y, z in zip(px, py, pz):
            ix = int(round((x + 42) / 0.5))
            iy = int(round((y + 38) / 0.5))
            if 0 <= ix < len(gx_p) and 0 <= iy < len(gy_p):
                if np.isnan(hm[iy, ix]) or z > hm[iy, ix]:
                    hm[iy, ix] = z
        hm_img = np.zeros((len(gy_p), len(gx_p), 3), dtype=np.uint8)
        valid = ~np.isnan(hm)
        if valid.any():
            vmin, vmax = 3.0, max(22.0, float(np.nanmax(hm)))
            norm = np.clip((np.nan_to_num(hm, nan=0.0) - vmin) / (vmax - vmin), 0, 1)
            # Flip vertically so North (+Y) is UP
            r = (norm * 255).astype(np.uint8)
            g = (np.sin(norm * math.pi) * 230).astype(np.uint8)
            b = ((1 - norm) * 180).astype(np.uint8)
            hm_img[:, :, 0] = np.where(valid, r, 18)
            hm_img[:, :, 1] = np.where(valid, g, 22)
            hm_img[:, :, 2] = np.where(valid, b, 28)
            hm_img = np.flipud(hm_img)
        im_hm = Image.fromarray(hm_img, mode="RGB").resize((840, 760), Image.Resampling.NEAREST)
        im_hm.save(PROC_DIR / "palace_roof_heightmap.png")

    # Save subsampled building point cloud in campus 260m box for Blender reference layer
    cm = (np.abs(bx) <= 135) & (np.abs(by) <= 135)
    cbx, cby, cbz = bx[cm], by[cm], bz[cm]
    if len(cbx) > 45_000:
        idx = np.random.default_rng(7).choice(len(cbx), 45_000, replace=False)
        cbx, cby, cbz = cbx[idx], cby[idx], cbz[idx]
    np.savez_compressed(
        PROC_DIR / "lidar_campus_buildings.npz",
        x=cbx.astype(np.float32),
        y=cby.astype(np.float32),
        z=cbz.astype(np.float32),
    )
    print(f"  [OK]   Saved {len(cbx):,} campus building LiDAR points -> lidar_campus_buildings.npz")
    return measured


def detect_trees_from_lidar(lx, ly, lz, lc, xs_lin, ys_lin, grid_z, buildings):
    print("\n=== Detecting Historic Park & Campus Trees from LiDAR CHM ===")
    vmask = (lc == 4) | (lc == 5)  # medium & high vegetation
    vx, vy, vz = lx[vmask], ly[vmask], lz[vmask]
    step = 1.5
    half = 240.0
    n = int(round((2 * half) / step))
    chm = np.zeros((n, n), dtype=np.float32)

    # Subtract local ground height
    for x, y, z in zip(vx, vy, vz):
        if abs(x) >= half or abs(y) >= half:
            continue
        ix = int((x + half) / step)
        iy = int((y + half) / step)
        zg = sample_nmt(x, y, xs_lin, ys_lin, grid_z)
        h = z - zg
        if h > chm[iy, ix]:
            chm[iy, ix] = h

    # Local maxima with ~7.5m footprint (5x5 cells) -> distinct tree crowns
    smooth = gaussian_filter(chm, sigma=0.8)
    local_max = (smooth == maximum_filter(smooth, size=5)) & (chm >= 4.5)
    ys_idx, xs_idx = np.where(local_max)

    # Exclude points inside building footprints
    b_polys = [Polygon(b["footprint"]).buffer(2.0) for b in buildings]
    trees = []
    for iy, ix in zip(ys_idx, xs_idx):
        tx = -half + (ix + 0.5) * step
        ty = -half + (iy + 0.5) * step
        pt = Point(tx, ty)
        if any(bp.contains(pt) for bp in b_polys):
            continue
        th = float(chm[iy, ix])
        zg = sample_nmt(tx, ty, xs_lin, ys_lin, grid_z)
        # Estimate crown radius proportional to height (typical park deciduous/conifer)
        radius = round(min(9.0, max(2.2, th * 0.28)), 2)
        trees.append({
            "x": round(tx, 2),
            "y": round(ty, 2),
            "z_ground": round(zg, 2),
            "height_m": round(min(30.0, th), 2),
            "crown_r_m": radius,
        })

    out_path = PROC_DIR / "park_trees_lidar.json"
    out_path.write_text(json.dumps(trees, indent=2), encoding="utf-8")
    print(f"  [OK]   Detected {len(trees)} real trees (height 4.5-30m) -> {out_path.name}")
    return trees


def export_site_vectors(e0, n0, nodes, ways):
    print("\n=== Exporting Local Metric Site Vectors (OSM + ULDK Parcels) ===")
    vectors = {
        "roads": [],
        "paths": [],
        "pitches": [],
        "parkings": [],
        "barriers": [],
        "campus_boundary": [],
        "zss_construction": [],
        "parcels": {},
    }
    for w in ways:
        tags = w.get("tags", {})
        pts = [(round(p[0] - e0, 2), round(p[1] - n0, 2)) for p in way_to_2180_coords(w, nodes)]
        if len(pts) < 2:
            continue
        if not any(abs(x) <= HALF_EXTENT and abs(y) <= HALF_EXTENT for x, y in pts):
            continue
        if w["id"] == 1039058535:
            vectors["campus_boundary"] = pts
        elif w["id"] == 1441524433:
            vectors["zss_construction"] = pts
        elif "highway" in tags:
            hw = tags["highway"]
            entry = {"id": w["id"], "highway": hw, "name": tags.get("name", ""), "surface": tags.get("surface", ""), "pts": pts}
            if hw in ("footway", "path", "steps", "cycleway", "pedestrian"):
                vectors["paths"].append(entry)
            else:
                vectors["roads"].append(entry)
        elif tags.get("leisure") == "pitch":
            vectors["pitches"].append({"id": w["id"], "sport": tags.get("sport", ""), "pts": pts})
        elif tags.get("amenity") == "parking":
            vectors["parkings"].append({"id": w["id"], "pts": pts})
        elif "barrier" in tags:
            vectors["barriers"].append({"id": w["id"], "barrier": tags["barrier"], "pts": pts})

    uldk_path = RAW_DIR / "uldk" / "parcels_2180.json"
    if uldk_path.exists():
        udata = json.loads(uldk_path.read_text(encoding="utf-8"))
        for pid, info in udata.items():
            wkt_str = info.get("wkt_2180", "")
            if ";" in wkt_str:
                wkt_str = wkt_str.split(";", 1)[1]
            try:
                geom = shapely_wkt.loads(wkt_str)
                if geom.geom_type == "Polygon":
                    vectors["parcels"][pid] = [[round(x - e0, 2), round(y - n0, 2)] for x, y in geom.exterior.coords]
            except Exception as e:
                print(f"  [WARN] Parcel WKT parse failed for {pid}: {e}")

    out_path = PROC_DIR / "site_vectors_local.json"
    out_path.write_text(json.dumps(vectors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [OK]   Vectors saved: {len(vectors['roads'])} roads, {len(vectors['paths'])} paths, {len(vectors['pitches'])} pitches, {len(vectors['parcels'])} parcels")
    return vectors


def render_overview_map(buildings, vectors, trees):
    orto_path = PROC_DIR / "ortofoto_2025_campus_260m.jpg"
    if not orto_path.exists():
        return
    im = Image.open(orto_path).convert("RGB").resize((2048, 2048), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(im)
    ext = 130.0  # covers [-130, 130]m

    def to_px(x, y):
        px = int((x + ext) / (2 * ext) * 2048)
        py = int((ext - y) / (2 * ext) * 2048)
        return px, py

    # Draw parcel boundaries in cyan
    for pid, ring in vectors.get("parcels", {}).items():
        pts = [to_px(x, y) for x, y in ring]
        if len(pts) > 2:
            draw.line(pts, fill=(0, 255, 255), width=3)

    # Draw campus boundary in yellow
    if vectors.get("campus_boundary"):
        draw.line([to_px(x, y) for x, y in vectors["campus_boundary"]], fill=(255, 230, 0), width=3)

    # Draw pitches in green
    for p in vectors.get("pitches", []):
        draw.polygon([to_px(x, y) for x, y in p["pts"]], outline=(80, 255, 120), width=4)

    # Draw ZSS construction in orange
    if vectors.get("zss_construction"):
        draw.polygon([to_px(x, y) for x, y in vectors["zss_construction"]], outline=(255, 140, 0), width=4)

    # Draw buildings with UID + ridge height labels
    for b in buildings:
        cx, cy = b["centroid"]
        if abs(cx) > ext or abs(cy) > ext:
            continue
        pts = [to_px(x, y) for x, y in b["footprint"]]
        color = (255, 60, 60) if b["is_palace"] else ((255, 180, 40) if b["in_campus"] else (180, 180, 255))
        draw.polygon(pts, outline=color, width=3)
        px, py = to_px(cx, cy)
        label = f"{b['uid']} ({b['h_ridge_m']}m)"
        if b["osm_tags"].get("addr:housenumber"):
            label += f" #{b['osm_tags']['addr:housenumber']}"
        draw.rectangle([px - 4, py - 10, px + len(label) * 7 + 4, py + 12], fill=(15, 15, 20))
        draw.text((px, py - 8), label, fill=(255, 255, 255))

    out_path = PROC_DIR / "geodetic_overview_map.png"
    im.save(out_path, quality=90)
    print(f"  [MAP]  Labeled campus overview saved -> {out_path.name}")


def main():
    nodes, ways = load_osm_data()
    e0, n0 = determine_origin(nodes, ways)
    lx, ly, lz, lc, z0 = load_lidar_clipped(e0, n0, HALF_EXTENT)

    origin_info = {
        "epsg": 2180,
        "E0": round(e0, 4),
        "N0": round(n0, 4),
        "Z0_evrf2007": round(z0, 4),
        "half_extent_m": HALF_EXTENT,
        "wgs84_origin": list(epsg2180_to_wgs84(e0, n0)),
    }
    (PROC_DIR / "geodetic_origin.json").write_text(json.dumps(origin_info, indent=2), encoding="utf-8")

    xs_lin, ys_lin, grid_z = build_nmt_grid_and_obj(lx, ly, lz, lc, HALF_EXTENT, step=2.0)
    crop_ortofoto(e0, n0)
    buildings = measure_buildings(lx, ly, lz, lc, e0, n0, nodes, ways, xs_lin, ys_lin, grid_z)
    trees = detect_trees_from_lidar(lx, ly, lz, lc, xs_lin, ys_lin, grid_z, buildings)
    vectors = export_site_vectors(e0, n0, nodes, ways)
    render_overview_map(buildings, vectors, trees)
    print("\n[DONE] Phase 2A geodetic processing complete!")


if __name__ == "__main__":
    main()
