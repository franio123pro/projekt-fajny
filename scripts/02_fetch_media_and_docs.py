"""
Faza 1B: Pobieranie dokumentacji, zdjęć referencyjnych i skanów Białej Karty:
- Plan lekcji (DobryPlanNowy.html) -> data/processed/timetable_rooms.json
- Zdjęcia ze strony szkoły (baza-dydaktyczna-szkoly, internat)
- Wikimedia Commons Category:Palace in Krzyżowice (wszystkie pliki w pełnej rozdzielczości)
- zabytek.pl: Biała Karta (PL.1.9.ZIPOZ.NID_N_02_EN.161512, 48 stron, domena publiczna)
- Generowanie arkuszy podglądowych (contact sheets) do szybkiej weryfikacji wizualnej
"""
import html
import json
import re
import time
from pathlib import Path
from urllib.parse import unquote
import requests
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "docs" / "sources_manifest.json"
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
REF_DIR = ROOT / "data" / "references"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}
WIKI_HEADERS = {
    "User-Agent": "SzkolaKrzyzowice1to1/1.0 (https://github.com/local; educational architectural reconstruction)"
}


def download_binary(url: str, dest: Path, headers=None, timeout: int = 45) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1024:
        return True
    try:
        r = requests.get(url, headers=headers or HEADERS, timeout=timeout)
        r.raise_for_status()
        dest.write_bytes(r.content)
        return True
    except Exception as e:
        print(f"  [WARN] Failed {url}: {e}")
        return False


def make_contact_sheet(images: list[Path], out_path: Path, cols: int = 4, thumb_w: int = 420, thumb_h: int = 315):
    valid = []
    for p in images:
        try:
            with Image.open(p) as im:
                im.verify()
            valid.append(p)
        except Exception:
            pass
    if not valid:
        return
    rows = (len(valid) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + 26)), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(valid):
        r, c = divmod(idx, cols)
        x0 = c * thumb_w
        y0 = r * (thumb_h + 26)
        try:
            with Image.open(p) as im:
                im = im.convert("RGB")
                im.thumbnail((thumb_w - 8, thumb_h - 8))
                ox = x0 + (thumb_w - im.width) // 2
                oy = y0 + (thumb_h - im.height) // 2
                sheet.paste(im, (ox, oy))
        except Exception:
            pass
        label = p.name[:42]
        draw.text((x0 + 6, y0 + thumb_h + 4), label, fill=(230, 230, 230))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=85)
    print(f"  [SHEET] {out_path.relative_to(ROOT)} ({len(valid)} images)")


def parse_timetable(manifest: dict):
    url = manifest["school_website"]["plan_lekcji_html"]
    out_html = RAW_DIR / "school_site" / "DobryPlanNowy.html"
    out_html.parent.mkdir(parents=True, exist_ok=True)
    print(f"\n=== 1. Plan lekcji ({url}) ===")
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    content = r.content.decode("utf-8", errors="replace")
    out_html.write_text(content, encoding="utf-8")

    pattern = re.compile(
        r'<td class="l t"[^>]*>([^<]+)</td>\s*<td class="t"[^>]*>([^<]*)</td>\s*<td class="t"[^>]*>([^<]+)</td>'
    )
    rooms: dict[str, dict] = {}
    for subj, teacher, room in pattern.findall(content):
        subj = html.unescape(subj).strip()
        teacher = html.unescape(teacher).strip()
        room = html.unescape(room).strip()
        if not room or room == "\xa0":
            continue
        entry = rooms.setdefault(room, {"subjects": set(), "teachers": set(), "lesson_count": 0})
        entry["subjects"].add(subj)
        if teacher:
            entry["teachers"].add(teacher)
        entry["lesson_count"] += 1

    serializable = {
        k: {
            "subjects": sorted(v["subjects"]),
            "teachers": sorted(v["teachers"]),
            "lesson_count": v["lesson_count"],
        }
        for k, v in sorted(rooms.items())
    }
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    out_json = PROC_DIR / "timetable_rooms.json"
    out_json.write_text(json.dumps(serializable, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [OK]   Parsed {len(serializable)} unique rooms -> {out_json.name}")


def fetch_school_galleries(manifest: dict):
    print("\n=== 2. Galerie strony szkoły ===")
    pages = {
        "baza": manifest["school_website"]["baza_dydaktyczna"],
        "internat": manifest["school_website"]["internat"],
    }
    for key, url in pages.items():
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
        text = r.content.decode("utf-8", errors="replace")
        urls = sorted(set(re.findall(r'https?://[^"\s>]+wp-content/uploads/[^"\s>]+\.(?:jpg|jpeg|png|webp)', text, re.I)))
        # Filter out thumbnails, icons, logos, cache duplicates
        filtered = [
            u for u in urls
            if "/cache/" not in u
            and not re.search(r"-\d+x\d+\.", u)
            and not any(tok in u.lower() for tok in ("icon_", "baner_top", "logo_", "powiat.png", "certyfikat", "brazowa-szkola"))
        ]
        saved = []
        out_dir = REF_DIR / "school_site" / key
        for u in filtered:
            fname = unquote(u.rsplit("/", 1)[-1])
            dest = out_dir / fname
            if download_binary(u, dest):
                saved.append(dest)
        print(f"  [OK]   {key}: {len(saved)}/{len(filtered)} images")
        make_contact_sheet(saved, REF_DIR / "contact_sheets" / f"school_{key}_sheet.jpg")


def fetch_wikimedia_commons(manifest: dict):
    print("\n=== 3. Wikimedia Commons (Category:Palace in Krzyżowice) ===")
    api = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "categorymembers",
        "gcmtitle": "Category:Palace_in_Krzyżowice",
        "gcmtype": "file",
        "gcmlimit": 50,
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": 1920,
        "format": "json",
    }
    r = requests.get(api, params=params, headers=WIKI_HEADERS, timeout=30)
    r.raise_for_status()
    pages = r.json().get("query", {}).get("pages", {})
    out_dir = REF_DIR / "wikimedia"
    saved = []
    meta = []
    for _, page in sorted(pages.items(), key=lambda kv: kv[1].get("title", "")):
        title = page.get("title", "")
        ii = (page.get("imageinfo") or [{}])[0]
        dl_url = ii.get("thumburl") or ii.get("url")
        if not dl_url:
            continue
        safe_name = re.sub(r'[<>:"/\\|?*]', "_", title.replace("File:", ""))
        dest = out_dir / safe_name
        if download_binary(dl_url, dest, headers=WIKI_HEADERS):
            saved.append(dest)
            meta.append({"title": title, "file": safe_name, "orig_url": ii.get("url"), "w": ii.get("width"), "h": ii.get("height")})
        time.sleep(0.3)
    (out_dir / "manifest.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [OK]   Wikimedia Commons: {len(saved)} files")
    make_contact_sheet(saved, REF_DIR / "contact_sheets" / "wikimedia_palace_sheet.jpg")


def fetch_zabytek_karta_biala(manifest: dict):
    print("\n=== 4. zabytek.pl Biała Karta (48 stron, domena publiczna) ===")
    kb_id = manifest["heritage_docs"]["karta_biala_id"]
    out_dir = REF_DIR / "karta_biala"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Probe zabytek.pl SSR page 1 or API endpoints to discover image URLs for all 48 scans
    page1_url = f"https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/{kb_id}/1"
    image_urls = []
    try:
        r = requests.get(page1_url, headers=HEADERS, timeout=45)
        r.raise_for_status()
        html_txt = r.text
        # Look for embedded JSON / Next.js / Nuxt / media URLs
        found = re.findall(r'https?://[^"\'\\\s]+(?:zabytek|nid)[^"\'\\\s]+\.(?:jpg|jpeg|png|webp|pdf)', html_txt, re.I)
        print(f"  [INFO] Page 1 HTML len={len(html_txt)}, media hints={len(found)}")
        # Also try zabytek.pl public REST backend patterns used by their SPA
        api_candidates = [
            f"https://zabytek.pl/api/documents/{kb_id}",
            f"https://zabytek.pl/api/v1/documents/{kb_id}",
            f"https://zabytek.pl/pl/api/documents/{kb_id}",
            f"https://zabytek.pl/api/relics/krzyzowice-palac",
        ]
        # Extract Nuxt/script state if present
        next_match = re.search(r'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>', html_txt, re.S)
        if next_match:
            (out_dir / "next_data.json").write_text(next_match.group(1), encoding="utf-8")
            print("  [OK]   Captured __NEXT_DATA__ from zabytek.pl")
        # Extract any image/file UUIDs or media paths
        media_paths = sorted(set(re.findall(r'/media/[^"\'\\\s<>]+|/files/[^"\'\\\s<>]+|https://[^"\'\\\s<>]+\.(?:jpg|jpeg|png)', html_txt, re.I)))
        (out_dir / "page1_hints.json").write_text(json.dumps({"found": found[:50], "media_paths": media_paths[:100]}, indent=2), encoding="utf-8")
        for cand in api_candidates:
            try:
                ar = requests.get(cand, headers={**HEADERS, "Accept": "application/json"}, timeout=20)
                if ar.status_code == 200 and ar.text.strip().startswith("{"):
                    print(f"  [HIT]  {cand}")
                    (out_dir / "api_response.json").write_text(ar.text, encoding="utf-8")
                    break
            except Exception:
                pass
    except Exception as e:
        print(f"  [WARN] zabytek.pl HTTP probe error: {e}")


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    parse_timetable(manifest)
    fetch_school_galleries(manifest)
    fetch_wikimedia_commons(manifest)
    fetch_zabytek_karta_biala(manifest)
    print("\n[DONE] Media and docs pass complete.")


if __name__ == "__main__":
    main()
