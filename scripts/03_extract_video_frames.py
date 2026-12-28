"""
Faza 1C: Pobieranie kluczowych filmów YouTube (@szkoakrzyzowice367) i TikTok (@pzs1.krzyzowice)
oraz automatyczna ekstrakcja ostrych klatek kluczowych (scene detection + Laplacian sharpness filter)
i generowanie arkuszy kontaktowych do analizy wnętrz i bryły 1:1.
"""
import json
import subprocess
import sys
from pathlib import Path
import cv2
import imageio_ffmpeg
from PIL import Image, ImageDraw
import yt_dlp

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "docs" / "sources_manifest.json"
VID_DIR = ROOT / "data" / "raw" / "videos"
FRAMES_DIR = ROOT / "data" / "references" / "video_frames"
SHEETS_DIR = ROOT / "data" / "references" / "contact_sheets"


def download_video(url: str, out_base: Path) -> Path | None:
    out_base.parent.mkdir(parents=True, exist_ok=True)
    for ext in (".mp4", ".webm", ".mkv"):
        cand = out_base.with_suffix(ext)
        if cand.exists() and cand.stat().st_size > 50_000:
            print(f"  [SKIP] Cached video: {cand.name}")
            return cand

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    ydl_opts = {
        "format": "bestvideo[height<=720]/best[height<=720]/worst",
        "outtmpl": str(out_base) + ".%(ext)s",
        "quiet": True,
        "no_warnings": True,
        "ffmpeg_location": ffmpeg_exe,
        "retries": 3,
        "socket_timeout": 25,
        "extractor_args": {"youtube": {"player_client": ["android_vr", "ios", "tv", "web"]}},
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            fname = Path(ydl.prepare_filename(info))
            if fname.exists():
                print(f"  [OK]   Downloaded {fname.name} ({fname.stat().st_size/1e6:.1f} MB)")
                return fname
    except Exception as e:
        print(f"  [WARN] yt-dlp failed for {url}: {e}")
    return None


def extract_keyframes(video_path: Path, out_dir: Path, max_frames: int = 24, sample_interval_sec: float = 2.0):
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(out_dir.glob("frame_*.jpg"))
    if len(existing) >= 6:
        return existing

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        print(f"  [WARN] Cannot open {video_path}")
        return []
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = total_frames / fps if fps > 0 else 0
    step = max(1, int(fps * sample_interval_sec))

    candidates = []
    prev_hist = None
    frame_idx = 0
    while True:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, frame = cap.read()
        if not ok or frame is None:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        hist = cv2.calcHist([gray], [0], None, [32], [0, 256])
        cv2.normalize(hist, hist)
        diff = 1.0 if prev_hist is None else float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
        # Keep frames that are sharp and visually distinct
        if sharpness > 40.0 and diff > 0.16:
            candidates.append((sharpness * (0.5 + diff), frame_idx, frame_idx / fps, frame.copy()))
            prev_hist = hist
        frame_idx += step
        if total_frames > 0 and frame_idx >= total_frames:
            break
    cap.release()

    # Keep top max_frames by score, then sort chronologically
    candidates.sort(key=lambda x: x[0], reverse=True)
    selected = sorted(candidates[:max_frames], key=lambda x: x[1])
    saved = []
    for i, (_, fidx, sec, img) in enumerate(selected, 1):
        out_p = out_dir / f"frame_{i:02d}_{int(sec):03d}s.jpg"
        cv2.imwrite(str(out_p), img, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
        saved.append(out_p)
    print(f"  [FRAMES] {video_path.stem}: {len(saved)} sharp distinct frames (dur={duration:.0f}s)")
    return saved


def build_contact_sheet(frames: list[Path], out_path: Path, title: str, cols: int = 4):
    if not frames:
        return
    tw, th = 384, 216
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, 36 + rows * (th + 22)), (18, 20, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 10), title[:110], fill=(255, 220, 120))
    for i, p in enumerate(frames):
        r, c = divmod(i, cols)
        x0, y0 = c * tw, 36 + r * (th + 22)
        try:
            with Image.open(p) as im:
                im = im.convert("RGB")
                im.thumbnail((tw - 6, th - 6))
                sheet.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
        except Exception:
            pass
        draw.text((x0 + 6, y0 + th + 2), p.stem, fill=(210, 210, 210))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=85)


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    max_priority = int(sys.argv[1]) if len(sys.argv) > 1 else 2

    print(f"=== YouTube videos (priority <= {max_priority}) ===")
    for v in manifest["youtube_videos"]:
        if v.get("priority", 3) > max_priority:
            continue
        vid = v["id"]
        url = f"https://www.youtube.com/watch?v={vid}"
        vp = download_video(url, VID_DIR / "youtube" / f"yt_{vid}")
        if vp:
            frames = extract_keyframes(vp, FRAMES_DIR / f"yt_{vid}", max_frames=16, sample_interval_sec=2.5)
            build_contact_sheet(frames, SHEETS_DIR / f"yt_{vid}_sheet.jpg", f"YT {vid} | {v['title']}")

    print("\n=== TikTok videos ===")
    for tv in manifest["tiktok_videos"]:
        tid = tv["id"]
        vp = download_video(tv["url"], VID_DIR / "tiktok" / f"tt_{tid}")
        if vp:
            frames = extract_keyframes(vp, FRAMES_DIR / f"tt_{tid}", max_frames=8, sample_interval_sec=1.5)
            build_contact_sheet(frames, SHEETS_DIR / f"tt_{tid}_sheet.jpg", f"TikTok {tv['account']} {tid} | {','.join(tv['tags'])}")

    print("\n[DONE] Video keyframe extraction complete.")


if __name__ == "__main__":
    main()
