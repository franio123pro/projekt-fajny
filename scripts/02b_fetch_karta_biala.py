"""
Faza 1D: Pobieranie wszystkich 48 skanów domeny publicznej oraz tekstu OCR
Białej Karty Pałacu w Krzyżowicach z portalu zabytek.pl
(Identyfikator: PL.1.9.ZIPOZ.NID_N_02_EN.161512, Nr karty: 3563).
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import requests
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "references" / "karta_biala"
PAGES_DIR = OUT_DIR / "pages"
SHEETS_DIR = ROOT / "data" / "references" / "contact_sheets"
PAGES_DIR.mkdir(parents=True, exist_ok=True)
SHEETS_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Referer": "https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/1",
}
DOC_ID = "PL.1.9.ZIPOZ.NID_N_02_EN.161512"
TOTAL_PAGES = 48


def fetch_ocr():
    ocr_path = OUT_DIR / "karta_biala_ocr.json"
    if ocr_path.exists() and ocr_path.stat().st_size > 500:
        print(f"  [SKIP] OCR cached ({ocr_path.stat().st_size} bytes)")
        return
    url = f"https://zabytek.pl/pl/api/docs_ocr?inspire_id={DOC_ID}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=45)
        r.raise_for_status()
        ocr_path.write_text(r.text, encoding="utf-8")
        print(f"  [OK]   Downloaded OCR ({len(r.text)} chars) -> {ocr_path.name}")
    except Exception as e:
        print(f"  [WARN] OCR download failed: {e}")


def fetch_page(page_num: int) -> tuple[int, bool]:
    dest = PAGES_DIR / f"page_{page_num:02d}.jpg"
    if dest.exists() and dest.stat().st_size > 5000:
        return page_num, True
    url = f"https://zabytek.pl/pl/api/download?type=doc_jpg&doc={DOC_ID}&page={page_num}"
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            if r.status_code == 200 and len(r.content) > 5000 and r.content[:2] == b"\xff\xd8":
                dest.write_bytes(r.content)
                return page_num, True
        except Exception:
            pass
        time.sleep(1.5 * (attempt + 1))
    return page_num, False


def make_sheet(pages: list[Path], out_path: Path, title: str):
    if not pages:
        return
    cols = 4
    tw, th = 360, 480
    rows = (len(pages) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, 36 + rows * (th + 24)), (22, 22, 26))
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 10), title, fill=(255, 225, 130))
    for i, p in enumerate(pages):
        r, c = divmod(i, cols)
        x0, y0 = c * tw, 36 + r * (th + 24)
        try:
            with Image.open(p) as im:
                im = im.convert("RGB")
                im.thumbnail((tw - 8, th - 8))
                sheet.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
        except Exception:
            pass
        draw.text((x0 + 8, y0 + th + 2), p.name, fill=(230, 230, 230))
    sheet.save(out_path, quality=85)
    print(f"  [SHEET] {out_path.name} ({len(pages)} pages)")


def main():
    print("=== Downloading Biała Karta OCR + 48 public-domain scans ===")
    fetch_ocr()
    ok_count = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(fetch_page, p) for p in range(1, TOTAL_PAGES + 1)]
        for f in as_completed(futs):
            pnum, ok = f.result()
            if ok:
                ok_count += 1
            else:
                print(f"  [WARN] Page {pnum:02d} failed")
    print(f"  [OK]   Downloaded {ok_count}/{TOTAL_PAGES} scans -> {PAGES_DIR}")

    all_pages = sorted(PAGES_DIR.glob("page_*.jpg"))
    for start in (0, 16, 32):
        chunk = all_pages[start:start + 16]
        if chunk:
            make_sheet(chunk, SHEETS_DIR / f"karta_biala_p{start+1:02d}_{start+len(chunk):02d}.jpg",
                       f"Biala Karta Palac Krzyzowice (pages {start+1}-{start+len(chunk)})")
    print("[DONE] Karta Biała download complete.")


if __name__ == "__main__":
    main()
