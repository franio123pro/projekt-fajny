"""
Faza 1A: Pobieranie oficjalnych danych geodezyjnych 1:1 dla PZS Nr 1 w Krzyżowicach
- GUGiK LiDAR ALS (.laz) EVRF2007 (2019)
- GUGiK Ortofotomapa 2025 (.tif)
- GUGiK BDOT10k Powiat Wrocławski (0223_SHP.zip)
- GUGiK ULDK granice działek ewidencyjnych (82/35, 82/39)
- OpenStreetMap Overpass (pełna geometria 450m wokół kampusu)
"""
import json
import os
import sys
import time
import zipfile
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "docs" / "sources_manifest.json"
RAW_DIR = ROOT / "data" / "raw"

HEADERS = {
    "User-Agent": "SzkolaKrzyzowice1to1/1.0 (Educational Digital Twin Project)"
}


def download_file(url: str, dest: Path, timeout: int = 120) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1024:
        print(f"  [SKIP] Already exists ({dest.stat().st_size / 1e6:.1f} MB): {dest.name}")
        return dest
    print(f"  [GET]  {url} -> {dest.name}")
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, headers=HEADERS, stream=True, timeout=timeout) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        downloaded = 0
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 512):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
        print(f"  [OK]   {dest.name}: {downloaded / 1e6:.2f} MB" + (f" / {total/1e6:.2f} MB" if total else ""))
    tmp.replace(dest)
    return dest


def fetch_uldk_parcels(manifest: dict):
    out_dir = RAW_DIR / "uldk"
    out_dir.mkdir(parents=True, exist_ok=True)
    parcels = [
        manifest["location"]["parcel_main"],
        manifest["location"]["parcel_stables"],
    ]
    results = {}
    for pid in parcels:
        url = f"https://uldk.gugik.gov.pl/?request=GetParcelById&id={pid}&result=geom_wkt,geom_extent,id,parcel"
        print(f"  [ULDK] {pid}")
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
        lines = [ln.strip() for ln in r.text.strip().splitlines() if ln.strip()]
        if len(lines) >= 2 and lines[0] == "0":
            parts = lines[1].split("|")
            results[pid] = {
                "wkt_2180": parts[0],
                "extent_2180": parts[1] if len(parts) > 1 else "",
                "id": parts[2] if len(parts) > 2 else pid,
                "parcel": parts[3] if len(parts) > 3 else "",
            }
    out_file = out_dir / "parcels_2180.json"
    out_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [OK]   Saved {len(results)} ULDK parcels -> {out_file}")


def fetch_osm_overpass(manifest: dict):
    out_dir = RAW_DIR / "osm"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "krzyzowice_osm_450m.json"
    if out_file.exists() and out_file.stat().st_size > 10000:
        print(f"  [SKIP] OSM Overpass already cached: {out_file.name}")
        return
    lat = manifest["location"]["wgs84"]["lat"]
    lon = manifest["location"]["wgs84"]["lon"]
    query = f"""
    [out:json][timeout:60];
    (
      way(around:450,{lat},{lon})["building"];
      relation(around:450,{lat},{lon})["building"];
      way(around:450,{lat},{lon})["highway"];
      way(around:450,{lat},{lon})["barrier"];
      way(around:450,{lat},{lon})["leisure"];
      way(around:450,{lat},{lon})["amenity"];
      way(around:450,{lat},{lon})["landuse"];
      way(around:450,{lat},{lon})["natural"];
      node(around:450,{lat},{lon})["natural"="tree"];
      way(around:450,{lat},{lon})["historic"];
      node(around:450,{lat},{lon})["historic"];
      way(around:450,{lat},{lon})["waterway"];
    );
    out body;
    >;
    out skel qt;
    """
    print(f"  [OSM]  Querying Overpass 450m radius around ({lat}, {lon})...")
    for attempt in range(3):
        try:
            r = requests.post(
                "https://overpass-api.de/api/interpreter",
                data={"data": query},
                headers={**HEADERS, "Accept": "application/json"},
                timeout=90,
            )
            r.raise_for_status()
            data = r.json()
            out_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            print(f"  [OK]   OSM elements saved: {len(data.get('elements', []))} -> {out_file.name}")
            return
        except Exception as e:
            print(f"  [WARN] Overpass attempt {attempt+1} failed: {e}")
            time.sleep(5)
    raise RuntimeError("Overpass query failed after 3 attempts")


def extract_bdot10k(zip_path: Path):
    out_dir = RAW_DIR / "bdot10k"
    marker = out_dir / ".extracted"
    if marker.exists():
        print("  [SKIP] BDOT10k already extracted")
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    wanted_prefixes = (
        "BUBD_A",  # budynki
        "BUIN_L", "BUIN_A",  # budowle inżynierskie
        "BUUO_L", "BUUO_A",  # ogrodzenia, mury, urządzenia
        "SKDR_L", "SKJZ_L", "SKRP_L",  # drogi, jezdnie, ciągi piesze
        "PTLZ_A", "PTTR_A", "PTUT_A", "PTWP_A", "PTZB_A", "PTKM_A",  # pokrycie terenu
        "KUSK_A", "KUOS_A", "KUZA_A",  # kompleksy sportowe, oświatowe, zabytkowe
        "OIKM_P", "OIKM_A", "OIOR_L",  # obiekty inne
        "SWRS_L",  # cieki wodne
    )
    print(f"  [ZIP]  Extracting relevant BDOT10k layers from {zip_path.name}...")
    count = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.namelist():
            upper = member.upper()
            if any(p in upper for p in wanted_prefixes):
                target = out_dir / Path(member).name
                with zf.open(member) as src, open(target, "wb") as dst:
                    dst.write(src.read())
                count += 1
    marker.write_text(f"extracted={count}\n", encoding="utf-8")
    print(f"  [OK]   Extracted {count} BDOT10k layer files -> {out_dir}")


def fetch_ortofoto_wms(manifest: dict):
    """Fetch crisp 4096x4096 2025 High-Res Ortofotomapa via official GUGiK WMS for our exact 520m box."""
    from PIL import Image
    from io import BytesIO
    import rasterio
    from rasterio.transform import from_bounds
    import numpy as np

    out_dir = RAW_DIR / "ortofoto"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove any incomplete huge .part downloads
    for part in out_dir.glob("*.part"):
        part.unlink(missing_ok=True)

    out_tif = out_dir / "ortofoto_2025_wms_600m.tif"
    if out_tif.exists() and out_tif.stat().st_size > 1_000_000:
        print(f"  [SKIP] Ortofotomapa WMS already cached: {out_tif.name}")
        return out_tif

    # Center near Palace EPSG:2180 (E~351030, N~349680), fetch 600m x 600m in 2x2 tiles of 2048px => 4096x4096 (~14.6cm/px)
    bbox = manifest["location"]["epsg2180_bbox"]
    e_mid = 0.5 * (bbox[0] + bbox[2])
    n_mid = 0.5 * (bbox[1] + bbox[3])
    half = 300.0
    e_min, e_max = e_mid - half, e_mid + half
    n_min, n_max = n_mid - half, n_mid + half

    wms_url = "https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/HighResolution"
    grid = 2
    tile_px = 2048
    full_img = Image.new("RGB", (grid * tile_px, grid * tile_px))

    for row in range(grid):
        for col in range(grid):
            # Row 0 is North (top of image)
            te0 = e_min + col * (2 * half / grid)
            te1 = e_min + (col + 1) * (2 * half / grid)
            tn1 = n_max - row * (2 * half / grid)
            tn0 = n_max - (row + 1) * (2 * half / grid)
            # WMS 1.1.1 with EPSG:2180 uses X,Y = Easting, Northing order cleanly
            params = {
                "SERVICE": "WMS",
                "VERSION": "1.1.1",
                "REQUEST": "GetMap",
                "LAYERS": "Raster",
                "STYLES": "",
                "SRS": "EPSG:2180",
                "BBOX": f"{te0:.2f},{tn0:.2f},{te1:.2f},{tn1:.2f}",
                "WIDTH": str(tile_px),
                "HEIGHT": str(tile_px),
                "FORMAT": "image/jpeg",
            }
            print(f"  [WMS]  Orto HighRes tile ({row},{col}) BBOX={params['BBOX']}...")
            r = requests.get(wms_url, params=params, headers=HEADERS, timeout=90)
            r.raise_for_status()
            if "image" not in r.headers.get("content-type", ""):
                # Fallback to StandardResolution WMS
                r = requests.get(
                    "https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/StandardResolution",
                    params=params,
                    headers=HEADERS,
                    timeout=90,
                )
                r.raise_for_status()
            tile = Image.open(BytesIO(r.content)).convert("RGB")
            full_img.paste(tile, (col * tile_px, row * tile_px))

    arr = np.asarray(full_img, dtype=np.uint8)
    transform = from_bounds(e_min, n_min, e_max, n_max, full_img.width, full_img.height)
    with rasterio.open(
        out_tif,
        "w",
        driver="GTiff",
        height=full_img.height,
        width=full_img.width,
        count=3,
        dtype="uint8",
        crs="EPSG:2180",
        transform=transform,
        compress="jpeg",
    ) as dst:
        dst.write(np.transpose(arr, (2, 0, 1)))
    print(f"  [OK]   Saved georeferenced 4096x4096 Ortofotomapa GeoTIFF -> {out_tif.name} ({out_tif.stat().st_size/1e6:.1f} MB)")
    return out_tif


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    geo = manifest["geodata"]

    print("\n=== 1. GUGiK LiDAR 2019 (.laz) ===")
    for url in geo["lidar_2019_evrf2007"]:
        fname = url.rsplit("/", 1)[-1]
        download_file(url, RAW_DIR / "lidar" / fname, timeout=300)

    print("\n=== 2. GUGiK Ortofotomapa HighRes (WMS -> GeoTIFF 4096px) ===")
    fetch_ortofoto_wms(manifest)

    print("\n=== 3. GUGiK BDOT10k Powiat 0223 ===")
    bdot_url = geo["bdot10k_powiat_0223"]
    bdot_zip = download_file(bdot_url, RAW_DIR / "bdot10k_0223_SHP.zip", timeout=180)
    extract_bdot10k(bdot_zip)

    print("\n=== 4. GUGiK ULDK Parcels ===")
    fetch_uldk_parcels(manifest)

    print("\n=== 5. OpenStreetMap Overpass (450m) ===")
    fetch_osm_overpass(manifest)

    print("\n[DONE] Geodata ingestion complete.")


if __name__ == "__main__":
    main()
