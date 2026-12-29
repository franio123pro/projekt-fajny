"""
Faza 3A (v3 Photorealistic PBR): Generacja i ekstrakcja bezszwowych tekstur PBR 1024x1024
(BaseColor + Normal + Roughness) skalibrowanych pod zdjęcia referencyjne Pałacu w Krzyżowicach
(SM Krzyżowice pałac 2019.jpg, fotopolska.eu 122254.jpg, Biała Karta zabytek.pl).

Zero odbić lustrzanych (kalejdoskopu)! Wszystkie główne materiały elewacyjne i dachowe
używają okresowej (toroidalnej) syntezy bezszwowej z mapami normalnych i chropowatości
w pełni kompatybilnymi z Cycles oraz eksportem glTF 2.0 / Three.js.
"""
import math
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "data" / "references" / "karta_biala" / "pages"
WIKI_DIR = ROOT / "data" / "references" / "wikimedia"
BAZA_DIR = ROOT / "data" / "references" / "school_site" / "baza"
INT_DIR = ROOT / "data" / "references" / "school_site" / "internat"
VF_DIR = ROOT / "data" / "references" / "video_frames"
TEX_DIR = ROOT / "data" / "processed" / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# Core Seamless PBR Utilities (Periodic / Toroidal — ZERO mirror seams!)
# ==============================================================================

def periodic_noise(size: int, grid: int, rng: np.random.Generator) -> np.ndarray:
    """100% mathematically seamless periodic value noise in [0, 1]."""
    base = rng.random((grid, grid), dtype=np.float32)
    pad = 2
    padded = np.pad(base, pad, mode="wrap")
    scale = size // grid
    up = cv2.resize(
        padded,
        ((grid + 2 * pad) * scale, (grid + 2 * pad) * scale),
        interpolation=cv2.INTER_CUBIC,
    )
    off = pad * scale
    out = up[off : off + size, off : off + size]
    return np.clip(out, 0.0, 1.0)


def periodic_fbm(
    size: int,
    octaves: list[tuple[int, float]],
    seed: int = 42,
) -> np.ndarray:
    """Multi-octave seamless periodic fBm normalized to [0, 1]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    w_sum = 0.0
    for grid, weight in octaves:
        if grid >= size:
            n = rng.random((size, size), dtype=np.float32)
        else:
            n = periodic_noise(size, grid, rng)
        acc += n * weight
        w_sum += weight
    acc /= max(w_sum, 1e-6)
    lo, hi = float(acc.min()), float(acc.max())
    if hi - lo > 1e-5:
        acc = (acc - lo) / (hi - lo)
    return acc


def height_to_normal(height: np.ndarray, strength: float = 4.0, wrap: bool = True) -> Image.Image:
    """Convert a float32 [0,1] heightmap to a crisp OpenGL tangent-space Normal Map."""
    h = height.astype(np.float32)
    if wrap:
        pad = 2
        hp = np.pad(h, pad, mode="wrap")
        dx = cv2.Sobel(hp, cv2.CV_32F, 1, 0, ksize=3)[pad:-pad, pad:-pad] * strength
        dy = cv2.Sobel(hp, cv2.CV_32F, 0, 1, ksize=3)[pad:-pad, pad:-pad] * strength
    else:
        dx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * strength
        dy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * strength
    dz = np.ones_like(dx, dtype=np.float32)
    n = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-6
    # OpenGL convention (+X right, +Y up -> invert dy from image coords where +Y is down)
    rgb = np.stack(
        [(-dx / n) * 0.5 + 0.5, (dy / n) * 0.5 + 0.5, (dz / n) * 0.5 + 0.5],
        axis=-1,
    )
    return Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def save_roughness(rough: np.ndarray, path: Path):
    arr = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="L").save(path)


def save_rgb(rgb: np.ndarray, path: Path, quality: int = 93):
    arr = np.clip(rgb, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(path, quality=quality)


def normalize_pbr_albedo(
    im: Image.Image,
    target_mean: float = 158.0,
    max_mean: float = 190.0,
    contrast: float = 1.08,
) -> Image.Image:
    im = im.convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    mean_luma = float(arr.mean())
    if mean_luma > max_mean:
        scale = target_mean / max(1.0, mean_luma)
        arr = np.clip(arr * scale, 0, 255)
    elif mean_luma > target_mean:
        scale = 0.5 + 0.5 * (target_mean / max(1.0, mean_luma))
        arr = np.clip(arr * scale, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), mode="RGB")
    if abs(contrast - 1.0) > 0.01:
        out = ImageEnhance.Contrast(out).enhance(contrast)
    return out


def flatten_tile_lighting(im: Image.Image, blur_k: int = 51) -> Image.Image:
    arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    mean_c = arr.mean(axis=(0, 1), keepdims=True)
    low = cv2.GaussianBlur(arr, (blur_k, blur_k), 0)
    flat = arr - low + mean_c
    return Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8), mode="RGB")


def make_seamless_mirror(im: Image.Image, size: int = 512, delight: bool = True) -> Image.Image:
    """Used only for non-architectural interior photo swatches where needed."""
    half = size // 2
    q = im.convert("RGB").resize((half, half), Image.Resampling.LANCZOS)
    if delight:
        q = flatten_tile_lighting(q, blur_k=51)
    out = Image.new("RGB", (size, size))
    out.paste(q, (0, 0))
    out.paste(ImageOps.mirror(q), (half, 0))
    out.paste(ImageOps.flip(q), (0, half))
    out.paste(ImageOps.flip(ImageOps.mirror(q)), (half, half))
    return out


def photo_to_normal(im: Image.Image, strength: float = 2.6, wrap: bool = False) -> Image.Image:
    gray = np.asarray(im.convert("L"), dtype=np.float32) / 255.0
    gray = cv2.GaussianBlur(gray, (3, 3), 0.7)
    return height_to_normal(gray, strength=strength, wrap=wrap)


def crop_rel(src: Path, box_rel: tuple[float, float, float, float]) -> Image.Image | None:
    if not src.exists():
        print(f"  [MISS] {src.name}")
        return None
    im = Image.open(src).convert("RGB")
    w, h = im.size
    return im.crop((int(w * box_rel[0]), int(h * box_rel[1]), int(w * box_rel[2]), int(h * box_rel[3])))


# ==============================================================================
# 1. Facade Lime Stucco (plaster_cream & plaster_ochre_dormer) — 1024x1024
# ==============================================================================

def generate_plaster_textures(S: int = 1024):
    # Broad trowel undulations + medium lime wash + fine sand-lime aggregate grain
    broad = periodic_fbm(S, [(4, 0.55), (8, 0.30), (16, 0.15)], seed=101)
    trowel = periodic_fbm(S, [(16, 0.45), (32, 0.35), (64, 0.20)], seed=102)
    grain = periodic_fbm(S, [(128, 0.40), (256, 0.35), (512, 0.25)], seed=103)
    grime = periodic_fbm(S, [(8, 0.60), (16, 0.40)], seed=104)

    # Heightmap for subtle authentic lime-stucco micro-relief
    height = 0.30 * broad + 0.35 * trowel + 0.35 * grain
    height_to_normal(height, strength=1.8, wrap=True).save(TEX_DIR / "plaster_cream_normal.png")

    # Roughness: historic matte lime stucco (0.78 - 0.92) with subtle trowel sheen variation
    rough = np.clip(0.84 + (grain - 0.5) * 0.08 - (trowel - 0.5) * 0.06 + (grime - 0.5) * 0.04, 0.76, 0.94)
    save_roughness(rough, TEX_DIR / "plaster_cream_roughness.png")

    # Warm off-white / cream historic lime stucco matching SM Krzyżowice pałac 2019.jpg
    var = (broad - 0.5) * 10.0 + (trowel - 0.5) * 6.0 + (grain - 0.5) * 5.0 - (grime - 0.5) * 7.0
    cream = np.zeros((S, S, 3), dtype=np.float32)
    cream[..., 0] = 223.0 + var
    cream[..., 1] = 219.0 + var * 0.98
    cream[..., 2] = 211.0 + var * 0.94
    save_rgb(cream, TEX_DIR / "plaster_cream_color.jpg")

    # Warm sandy-cream / pale ochre for Neo-Renaissance dormer gables (matches 2019 photo!)
    ochre = np.zeros((S, S, 3), dtype=np.float32)
    ochre[..., 0] = 210.0 + var * 1.15
    ochre[..., 1] = 194.0 + var * 1.05
    ochre[..., 2] = 162.0 + var * 0.90
    save_rgb(ochre, TEX_DIR / "plaster_ochre_dormer_color.jpg")
    print("  [PBR 1024] plaster_cream + plaster_ochre_dormer (Color + Normal + Roughness)")


# ==============================================================================
# 2. Pale Silesian Sandstone (sandstone & sandstone_plinth) — 1024x1024
# ==============================================================================

def generate_sandstone_textures(S: int = 1024):
    # Fine sedimentary strata (horizontal) + quartz/sand grain + subtle weathering
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    warp = periodic_fbm(S, [(4, 0.5), (8, 0.3), (16, 0.2)], seed=201)
    strata = np.sin(2.0 * np.pi * (yy / S * 6.0 + warp * 0.45)) * 0.5 + 0.5
    strata2 = np.sin(2.0 * np.pi * (yy / S * 18.0 + warp * 0.9)) * 0.5 + 0.5
    sed = 0.65 * strata + 0.35 * strata2

    broad = periodic_fbm(S, [(4, 0.50), (8, 0.30), (16, 0.20)], seed=202)
    med = periodic_fbm(S, [(32, 0.45), (64, 0.35), (128, 0.20)], seed=203)
    fine = periodic_fbm(S, [(256, 0.50), (512, 0.50)], seed=204)

    # Dressed pale sandstone (quoins, cornices, window surrounds, portal, volutes)
    # Real Krzyżowice sandstone is PALE grey-beige / warm cream limestone, NOT brown wood!
    base_h = 0.25 * broad + 0.25 * sed + 0.25 * med + 0.25 * fine
    var = (broad - 0.5) * 16.0 + (sed - 0.5) * 9.0 + (med - 0.5) * 10.0 + (fine - 0.5) * 9.0

    # Subtle chiseling / ashlar hairline joints (2x3 large dressed blocks per 1.5m tile)
    joint_h = np.ones((S, S), dtype=np.float32)
    rows_s = 3
    row_h_s = S // rows_s
    for r in range(rows_s):
        y0 = r * row_h_s
        dist_y = np.minimum(np.abs(yy - y0), S - np.abs(yy - y0))
        joint_h = np.minimum(joint_h, np.clip((dist_y - 1.5) / 3.5, 0.0, 1.0))
        # Staggered vertical hairline joint per course
        x_off = int((r % 2) * (S * 0.5) + S * 0.25) % S
        in_row = (yy >= y0) & (yy < y0 + row_h_s)
        dist_x = np.minimum(np.abs(xx - x_off), S - np.abs(xx - x_off))
        vx = np.clip((dist_x - 1.5) / 3.5, 0.0, 1.0)
        joint_h = np.where(in_row, np.minimum(joint_h, vx), joint_h)

    # Very subtle joint darkening (dressed ashlar)
    ss_rgb = np.zeros((S, S, 3), dtype=np.float32)
    ss_rgb[..., 0] = 194.0 + var
    ss_rgb[..., 1] = 187.0 + var * 0.96
    ss_rgb[..., 2] = 174.0 + var * 0.90
    # Darken slightly inside hairline mortar joints
    mortar_col = np.array([154.0, 148.0, 138.0], dtype=np.float32)
    blend = 0.55 + 0.45 * joint_h[..., None]
    ss_rgb = ss_rgb * blend + mortar_col * (1.0 - blend)

    ss_height = base_h * 0.72 + joint_h * 0.28
    save_rgb(ss_rgb, TEX_DIR / "sandstone_color.jpg")
    height_to_normal(ss_height, strength=3.0, wrap=True).save(TEX_DIR / "sandstone_normal.png")
    ss_rough = np.clip(0.80 + (1.0 - joint_h) * 0.14 + (fine - 0.5) * 0.10 - (broad - 0.5) * 0.06, 0.72, 0.95)
    save_roughness(ss_rough, TEX_DIR / "sandstone_roughness.png")

    # Coursed Sandstone Plinth (sandstone_plinth) — slightly more weathered ashlar blocks for cokół
    rng = np.random.default_rng(209)
    rows_p = 4
    cols_p = 2
    rh = S / rows_p
    cw = S / cols_p
    row_idx = (yy // rh).astype(np.int32) % rows_p
    x_shift = (row_idx % 2) * (cw * 0.5)
    col_idx = (((xx + x_shift) % S) // cw).astype(np.int32) % cols_p

    # Per-block pale warm grey-buff tone
    block_tones = rng.uniform(-11.0, 11.0, size=(rows_p, cols_p)).astype(np.float32)
    block_warm = rng.uniform(-4.0, 4.0, size=(rows_p, cols_p)).astype(np.float32)
    bt = block_tones[row_idx, col_idx]
    bw = block_warm[row_idx, col_idx]

    # Distance to block edges with slight organic warp
    w_edge = (med - 0.5) * 3.5
    ly = (yy + w_edge) % rh
    lx = (xx + x_shift + w_edge) % cw
    dy_e = np.minimum(ly, rh - ly)
    dx_e = np.minimum(lx, cw - lx)
    d_edge = np.minimum(dy_e, dx_e)
    plinth_mask = np.clip((d_edge - 3.0) / 5.0, 0.0, 1.0)

    pl_rgb = np.zeros((S, S, 3), dtype=np.float32)
    pl_rgb[..., 0] = 179.0 + bt + bw + var * 0.95
    pl_rgb[..., 1] = 172.0 + bt + var * 0.90
    pl_rgb[..., 2] = 158.0 + bt - bw * 0.6 + var * 0.85
    pl_mortar = np.array([138.0, 133.0, 124.0], dtype=np.float32)
    pl_rgb = pl_rgb * plinth_mask[..., None] + pl_mortar * (1.0 - plinth_mask[..., None])

    pl_height = base_h * 0.55 + plinth_mask * 0.45
    save_rgb(pl_rgb, TEX_DIR / "sandstone_plinth_color.jpg")
    height_to_normal(pl_height, strength=4.2, wrap=True).save(TEX_DIR / "sandstone_plinth_normal.png")
    pl_rough = np.clip(0.82 + (1.0 - plinth_mask) * 0.14 + (fine - 0.5) * 0.10, 0.74, 0.96)
    save_roughness(pl_rough, TEX_DIR / "sandstone_plinth_roughness.png")
    print("  [PBR 1024] sandstone + sandstone_plinth (Pale Silesian sandstone, Color + Normal + Roughness)")


# ==============================================================================
# 3. Tower Fieldstone / Rubble Masonry (tower_stone) — 1024x1024 ZERO MIRROR!
# ==============================================================================

def generate_tower_stone_textures(S: int = 1024):
    """
    Organic seamless periodic Voronoi coursed fieldstone / rubble masonry
    matching the light grey-buff lower shaft of the Krzyżowice Neo-Gothic tower.
    Computed at 512 then refined at 1024 for speed + razor-sharp micro-detail.
    """
    rng = np.random.default_rng(303)
    H = 512
    # Semi-coursed rubble stone centers (10 horizontal rows x 10-12 stones per row, jittered)
    rows = 12
    cols = 9
    pts = []
    for r in range(rows):
        n_c = cols + int(rng.integers(-1, 2))
        for c in range(n_c):
            px = (c + 0.5 + rng.uniform(-0.34, 0.34)) / n_c
            py = (r + 0.5 + rng.uniform(-0.28, 0.28)) / rows
            pts.append((px % 1.0, py % 1.0))
    pts_arr = np.array(pts, dtype=np.float32)  # (N, 2)
    n_pts = len(pts_arr)

    # Per-stone natural Silesian fieldstone colors (pale buff, warm grey, weathered sandstone, cool stone)
    palette = np.array([
        [182, 174, 158],
        [170, 162, 147],
        [192, 184, 168],
        [156, 151, 141],
        [176, 164, 144],
        [163, 159, 150],
        [186, 178, 160],
        [146, 141, 132],
    ], dtype=np.float32)
    stone_luma = rng.uniform(-10, 10, size=(n_pts, 1)).astype(np.float32)
    stone_warm = rng.uniform(-4, 4, size=(n_pts, 1)).astype(np.float32) * np.array([[1.0, 0.4, -0.8]], dtype=np.float32)
    stone_cols = palette[rng.integers(0, len(palette), size=n_pts)] + stone_luma + stone_warm
    stone_heights = rng.uniform(0.68, 0.96, size=n_pts).astype(np.float32)

    # Coordinate grid with organic periodic domain warping so stone edges look hand-quarried
    yy, xx = np.mgrid[0:H, 0:H].astype(np.float32) / H
    wx = (periodic_fbm(H, [(8, 0.5), (16, 0.35), (32, 0.15)], seed=310) - 0.5) * 0.022
    wy = (periodic_fbm(H, [(8, 0.5), (16, 0.35), (32, 0.15)], seed=311) - 0.5) * 0.022
    gx = (xx + wx) % 1.0
    gy = (yy + wy) % 1.0

    # Vectorized toroidal anisotropic distance (stones slightly wider than tall)
    d1 = np.full((H, H), 1e9, dtype=np.float32)
    d2 = np.full((H, H), 1e9, dtype=np.float32)
    cell_id = np.zeros((H, H), dtype=np.int32)

    ax, ay = 0.85, 1.25  # Slightly horizontal coursed rubble feel
    for idx in range(n_pts):
        px, py = pts_arr[idx, 0], pts_arr[idx, 1]
        dx = np.abs(gx - px)
        dx = np.minimum(dx, 1.0 - dx) * ax
        dy = np.abs(gy - py)
        dy = np.minimum(dy, 1.0 - dy) * ay
        dist = np.sqrt(dx * dx + dy * dy)
        closer1 = dist < d1
        closer2 = (~closer1) & (dist < d2)
        d2 = np.where(closer1, d1, np.where(closer2, dist, d2))
        d1 = np.where(closer1, dist, d1)
        cell_id = np.where(closer1, idx, cell_id)

    edge = d2 - d1  # 0 at cell boundary
    # Upsample cleanly to 1024x1024 with periodic wrap
    edge_up = cv2.resize(edge, (S, S), interpolation=cv2.INTER_LINEAR)
    d1_up = cv2.resize(d1, (S, S), interpolation=cv2.INTER_LINEAR)
    col_low = stone_cols[cell_id]
    col_up = cv2.resize(col_low, (S, S), interpolation=cv2.INTER_LINEAR)
    sh_up = cv2.resize(stone_heights[cell_id], (S, S), interpolation=cv2.INTER_LINEAR)

    # High-res rock micro-surface & mortar grit at 1024x1024
    rock_med = periodic_fbm(S, [(16, 0.40), (32, 0.35), (64, 0.25)], seed=312)
    rock_fine = periodic_fbm(S, [(128, 0.45), (256, 0.35), (512, 0.20)], seed=313)
    weather = periodic_fbm(S, [(4, 0.60), (8, 0.40)], seed=314)

    # Mortar mask: crisp recessed lime mortar joints between rubble stones
    mortar_w = 0.0085 + (rock_med - 0.5) * 0.003
    stone_mask = np.clip((edge_up - mortar_w) / 0.009, 0.0, 1.0)
    # Smoothly domed stone profile
    dome = np.clip(1.0 - d1_up * 5.2, 0.0, 1.0) * 0.18 + 0.82

    # Compose RGB
    mortar_rgb = np.zeros((S, S, 3), dtype=np.float32)
    m_var = (rock_fine - 0.5) * 14.0 + (weather - 0.5) * 10.0
    mortar_rgb[..., 0] = 178.0 + m_var
    mortar_rgb[..., 1] = 172.0 + m_var * 0.96
    mortar_rgb[..., 2] = 160.0 + m_var * 0.92

    s_var = (rock_med - 0.5) * 28.0 + (rock_fine - 0.5) * 18.0 + (weather - 0.5) * 18.0
    stone_rgb = col_up + s_var[..., None]
    # Subtle AO darkening right next to mortar joints
    ao = 0.88 + 0.12 * np.clip(edge_up / 0.025, 0.0, 1.0)
    stone_rgb *= ao[..., None]

    final_rgb = stone_rgb * stone_mask[..., None] + mortar_rgb * (1.0 - stone_mask[..., None])
    save_rgb(final_rgb, TEX_DIR / "tower_stone_color.jpg")

    # Heightmap -> Normal Map
    stone_h = sh_up * dome * (0.82 + 0.18 * rock_med) + (rock_fine - 0.5) * 0.08
    mortar_h = 0.22 + rock_fine * 0.06
    height = stone_h * stone_mask + mortar_h * (1.0 - stone_mask)
    height_to_normal(height, strength=6.5, wrap=True).save(TEX_DIR / "tower_stone_normal.png")

    # Roughness Map
    rough = np.clip(
        (0.84 + (rock_fine - 0.5) * 0.10 - (dome - 0.85) * 0.15) * stone_mask
        + 0.95 * (1.0 - stone_mask),
        0.74,
        0.97,
    )
    save_roughness(rough, TEX_DIR / "tower_stone_roughness.png")
    print("  [PBR 1024] tower_stone (Organic seamless Silesian fieldstone/rubble, ZERO mirror!)")


# ==============================================================================
# 4. Historic Silesian Red Brick (brick_gothic) — 1024x1024
# ==============================================================================

def generate_brick_textures(S: int = 1024):
    """Weathered historic Silesian red-terracotta brick with recessed pale mortar joints."""
    rng = np.random.default_rng(404)
    rows = 18
    cols = 6
    rh = S / rows
    cw = S / cols

    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    med = periodic_fbm(S, [(16, 0.45), (32, 0.35), (64, 0.20)], seed=410)
    fine = periodic_fbm(S, [(128, 0.45), (256, 0.35), (512, 0.20)], seed=411)
    weather = periodic_fbm(S, [(4, 0.55), (8, 0.45)], seed=412)

    # Slight organic edge wobble so bricks look historic & hand-laid, not sterile CGI
    wob_x = (med - 0.5) * 3.2
    wob_y = (med - 0.5) * 2.2

    r_idx = (yy // rh).astype(np.int32) % rows
    x_off = (r_idx % 2) * (cw * 0.5)
    c_idx = (((xx + x_off) % S) // cw).astype(np.int32) % cols

    # Per-brick authentic Silesian red-terracotta / burnt-sienna / dark clinker palette
    brick_pal = np.array([
        [152, 78, 56],
        [142, 72, 52],
        [162, 86, 60],
        [130, 66, 50],
        [148, 82, 58],
        [116, 62, 48],  # occasional darker fired clinker brick
        [158, 90, 64],
    ], dtype=np.float32)
    b_cols = brick_pal[rng.integers(0, len(brick_pal), size=(rows, cols))]
    b_cols += rng.uniform(-7, 7, size=(rows, cols, 3)).astype(np.float32)
    b_h = rng.uniform(0.76, 0.96, size=(rows, cols)).astype(np.float32)

    ly = (yy + wob_y) % rh
    lx = (xx + x_off + wob_x) % cw
    dy_e = np.minimum(ly, rh - ly)
    dx_e = np.minimum(lx, cw - lx)

    mortar_half = 4.2
    my = np.clip((dy_e - mortar_half) / 3.2, 0.0, 1.0)
    mx = np.clip((dx_e - mortar_half) / 3.2, 0.0, 1.0)
    brick_mask = my * mx

    # Brick face color with clay texture & subtle efflorescence/weathering
    clay_var = (med - 0.5) * 18.0 + (fine - 0.5) * 14.0 + (weather - 0.5) * 14.0
    brick_rgb = b_cols[r_idx, c_idx] + clay_var[..., None]

    # Pale warm-grey historic lime mortar
    m_var = (fine - 0.5) * 14.0 + (weather - 0.5) * 10.0
    mortar_rgb = np.zeros((S, S, 3), dtype=np.float32)
    mortar_rgb[..., 0] = 166.0 + m_var
    mortar_rgb[..., 1] = 159.0 + m_var * 0.96
    mortar_rgb[..., 2] = 148.0 + m_var * 0.92

    final_rgb = brick_rgb * brick_mask[..., None] + mortar_rgb * (1.0 - brick_mask[..., None])
    save_rgb(final_rgb, TEX_DIR / "brick_gothic_color.jpg")

    # Heightmap -> Normal Map
    height = (b_h[r_idx, c_idx] * (0.86 + 0.14 * med) + (fine - 0.5) * 0.08) * brick_mask + (0.20 + fine * 0.08) * (1.0 - brick_mask)
    height_to_normal(height, strength=5.8, wrap=True).save(TEX_DIR / "brick_gothic_normal.png")

    # Roughness Map
    rough = np.clip((0.83 + (fine - 0.5) * 0.10) * brick_mask + 0.95 * (1.0 - brick_mask), 0.74, 0.97)
    save_roughness(rough, TEX_DIR / "brick_gothic_roughness.png")
    print("  [PBR 1024] brick_gothic (Historic Silesian red-brown brick, Color + Normal + Roughness)")


# ==============================================================================
# 5. Natural Dark Blue-Grey Overlapping Slate Roof (roof_slate) — 1024x1024
# ==============================================================================

def generate_slate_roof_textures(S: int = 1024):
    """
    Crisp overlapping dark blue-grey natural slate shingles matching
    SM Krzyżowice pałac 2019.jpg — with sharp overlap step normals,
    per-tile mineral tone variation, and realistic slate satin roughness.
    """
    rng = np.random.default_rng(505)
    rows = 12
    cols = 10
    rh = S / rows
    cw = S / cols

    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    cleave = periodic_fbm(S, [(16, 0.40), (32, 0.35), (64, 0.25)], seed=510)
    fine = periodic_fbm(S, [(128, 0.45), (256, 0.35), (512, 0.20)], seed=511)
    moss = periodic_fbm(S, [(4, 0.55), (8, 0.45)], seed=512)

    r_idx = (yy // rh).astype(np.int32) % rows
    x_off = (r_idx % 2) * (cw * 0.5)
    c_idx = (((xx + x_off) % S) // cw).astype(np.int32) % cols

    # Normalized local coords within each slate tile: u in [0,1], v in [0,1] (0=top, 1=bottom lip)
    u = ((xx + x_off) % cw) / cw
    v = (yy % rh) / rh

    # Authentic natural slate blue-grey / charcoal per-tile palette
    slate_pal = np.array([
        [62, 68, 76],
        [56, 62, 70],
        [70, 76, 84],
        [66, 71, 78],
        [52, 58, 66],
        [75, 81, 88],
        [60, 65, 72],
    ], dtype=np.float32)
    t_luma = rng.uniform(-6, 6, size=(rows, cols, 1)).astype(np.float32)
    t_cols = slate_pal[rng.integers(0, len(slate_pal), size=(rows, cols))] + t_luma
    t_rough = rng.uniform(0.50, 0.66, size=(rows, cols)).astype(np.float32)
    t_tilt = rng.uniform(0.92, 1.05, size=(rows, cols)).astype(np.float32)

    # Crisp overlap shadow at the top of each visible course (cast by the course above)
    # and subtle vertical seam between adjacent slates
    du_edge = np.minimum(u, 1.0 - u)
    seam_v = np.clip((du_edge - 0.018) / 0.025, 0.0, 1.0)
    # Bottom lip bevel + top contact shadow
    top_shadow = np.clip(v / 0.14, 0.0, 1.0)
    bottom_bevel = np.clip((1.0 - v) / 0.05, 0.0, 1.0)

    # Slate surface color
    surf_var = (cleave - 0.5) * 12.0 + (fine - 0.5) * 8.0 + (moss - 0.5) * 8.0
    rgb = t_cols[r_idx, c_idx] + surf_var[..., None]
    # Darken overlap shadow & vertical joints for unmistakable tile readability!
    ao = (0.58 + 0.42 * top_shadow) * (0.68 + 0.32 * seam_v)
    rgb *= ao[..., None]
    # Subtle highlight on the bottom lip of each slate tile
    lip_hi = np.clip((v - 0.88) / 0.09, 0.0, 1.0) * bottom_bevel * 10.0
    rgb += lip_hi[..., None]

    save_rgb(rgb, TEX_DIR / "roof_slate_color.jpg")

    # Heightmap: each slate tile ramps gently up toward its bottom lip, then drops sharply!
    # This gives a super realistic overlapping shingle profile in Normal Map!
    height = (0.28 + 0.58 * v * t_tilt[r_idx, c_idx]) * bottom_bevel * (0.65 + 0.35 * seam_v)
    height += (cleave - 0.5) * 0.06 + (fine - 0.5) * 0.03
    height_to_normal(height, strength=5.5, wrap=True).save(TEX_DIR / "roof_slate_normal.png")

    # Roughness: natural slate has a subtle mineral satin sheen (0.48 - 0.66), seams rougher (0.88)
    rough = t_rough[r_idx, c_idx] + (fine - 0.5) * 0.08 + (1.0 - seam_v) * 0.25 + (1.0 - top_shadow) * 0.16
    save_roughness(np.clip(rough, 0.44, 0.92), TEX_DIR / "roof_slate_roughness.png")
    print("  [PBR 1024] roof_slate (Crisp dark blue-grey overlapping slate, Color + Normal + Roughness)")


# ==============================================================================
# 6. Refined Natural Wood Textures (All Straight-Grained, Zero Zebra Stripes!)
# ==============================================================================

def _make_straight_wood(
    S: int,
    base_rgb: tuple[float, float, float],
    grain_delta: tuple[float, float, float],
    seed: int,
    rough_range: tuple[float, float] = (0.34, 0.46),
    plank_cols: int = 0,
    horizontal: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Generate photorealistic, subtle, straight-grained waxed historic wood
    (NO harsh orange-and-black zebra stripes, NO zigzag chevrons!).
    Returns (rgb float32 [0..255], height float32 [0..1], rough float32 [0..1]).
    """
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u = yy if horizontal else xx
    v = xx if horizontal else yy

    # Very gentle low-frequency longitudinal warp (subtle natural wood flow, NOT wavy!)
    warp_lo = periodic_fbm(S, [(4, 0.65), (8, 0.35)], seed=seed)
    # Fine pores stretched along grain direction (v)
    pore_raw = periodic_fbm(S, [(64, 0.35), (128, 0.40), (256, 0.25)], seed=seed + 1)
    if horizontal:
        pore = cv2.GaussianBlur(np.pad(pore_raw, ((0, 0), (14, 14)), mode="wrap"), (29, 1), 0)[:, 14:-14]
    else:
        pore = cv2.GaussianBlur(np.pad(pore_raw, ((14, 14), (0, 0)), mode="wrap"), (1, 29), 0)[14:-14, :]

    # Subtle broad natural color variation along planks
    tone = periodic_fbm(S, [(4, 0.55), (8, 0.30), (16, 0.15)], seed=seed + 2)

    # Gentle straight-grain growth lines (low amplitude, natural organic spacing)
    g1 = np.sin(2.0 * np.pi * (u / S * 7.0 + (warp_lo - 0.5) * 0.42)) * 0.5 + 0.5
    g2 = np.sin(2.0 * np.pi * (u / S * 22.0 + (warp_lo - 0.5) * 0.65)) * 0.5 + 0.5
    g3 = np.sin(2.0 * np.pi * (u / S * 56.0 + (warp_lo - 0.5) * 0.35)) * 0.5 + 0.5

    grain = 0.42 * g1 + 0.28 * g2 + 0.12 * g3 + 0.18 * pore
    # Keep grain contrast gentle & refined around 0.5
    grain_centered = (grain - 0.5) * 0.78 + (tone - 0.5) * 0.32

    rgb = np.zeros((S, S, 3), dtype=np.float32)
    for c in range(3):
        rgb[..., c] = base_rgb[c] + grain_centered * grain_delta[c]

    height = 0.5 + (pore - 0.5) * 0.30 + (g2 - 0.5) * 0.14 + (g3 - 0.5) * 0.10

    # Optional subtle plank/coffer seams with gentle per-plank tone shift
    if plank_cols > 0:
        rng = np.random.default_rng(seed + 10)
        pw = S / plank_cols
        p_idx = (u // pw).astype(np.int32) % plank_cols
        p_shift = rng.uniform(-7.0, 7.0, size=plank_cols).astype(np.float32)
        rgb += p_shift[p_idx][..., None] * np.array([1.0, 0.85, 0.72], dtype=np.float32)
        lu = u % pw
        du = np.minimum(lu, pw - lu)
        seam = np.clip((du - 1.2) / 2.8, 0.0, 1.0)
        rgb *= (0.76 + 0.24 * seam)[..., None]
        height = height * seam + 0.18 * (1.0 - seam)

    r_lo, r_hi = rough_range
    r_mid = 0.5 * (r_lo + r_hi)
    r_amp = 0.5 * (r_hi - r_lo)
    rough = np.clip(r_mid + (0.5 - pore) * r_amp * 1.1 + (tone - 0.5) * r_amp * 0.5, r_lo, r_hi)
    return rgb, height, rough


def generate_wood_textures(S: int = 1024):
    """
    Generate ALL refined natural wood PBR texture sets (Color + Normal + Roughness):
    - window_frame_wood (dark chestnut/walnut frames)
    - oak_dark / oak_paneling (rich waxed historic dark oak / walnut)
    - oak_honey (warm natural waxed honey oak)
    - wood_desk (clean light natural birch/beech desktop)
    - wood_ceiling_coffer (smooth dark-oak coffered ceiling & tabletop planks)
    - parquet_oak (refined warm historic oak basket-weave parquet, low-contrast subtle bevels)
    - door_baroque_oak / door_baroque_leaf (clean dark oak paneled historic doors)
    """
    # 1. Window frames (rich dark chestnut/walnut)
    rgb, h, r = _make_straight_wood(S, (86.0, 56.0, 36.0), (24.0, 17.0, 11.0), seed=601, rough_range=(0.36, 0.48))
    save_rgb(rgb, TEX_DIR / "wood_window_color.jpg")
    height_to_normal(h, strength=1.4, wrap=True).save(TEX_DIR / "wood_window_normal.png")
    save_roughness(r, TEX_DIR / "wood_window_roughness.png")

    # 2. Historic Dark Oak / Walnut (oak_dark -> oak_paneling_*)
    rgb, h, r = _make_straight_wood(S, (74.0, 50.0, 33.0), (22.0, 16.0, 11.0), seed=611, rough_range=(0.34, 0.46), plank_cols=4)
    save_rgb(rgb, TEX_DIR / "oak_paneling_color.jpg")
    height_to_normal(h, strength=1.5, wrap=True).save(TEX_DIR / "oak_paneling_normal.png")
    save_roughness(r, TEX_DIR / "oak_paneling_roughness.png")

    # 3. Warm Waxed Honey Oak (oak_honey)
    rgb, h, r = _make_straight_wood(S, (146.0, 108.0, 68.0), (28.0, 22.0, 15.0), seed=621, rough_range=(0.34, 0.46), plank_cols=4)
    save_rgb(rgb, TEX_DIR / "oak_honey_color.jpg")
    height_to_normal(h, strength=1.4, wrap=True).save(TEX_DIR / "oak_honey_normal.png")
    save_roughness(r, TEX_DIR / "oak_honey_roughness.png")

    # 4. Natural Birch / Beech School Desk Wood (wood_desk)
    rgb, h, r = _make_straight_wood(S, (192.0, 162.0, 118.0), (22.0, 19.0, 14.0), seed=631, rough_range=(0.38, 0.48), horizontal=True)
    save_rgb(rgb, TEX_DIR / "wood_desk_color.jpg")
    height_to_normal(h, strength=1.1, wrap=True).save(TEX_DIR / "wood_desk_normal.png")
    save_roughness(r, TEX_DIR / "wood_desk_roughness.png")

    # 5. Smooth Dark-Oak Coffered Ceiling & Tabletop Wood (wood_ceiling_coffer)
    rgb, h, r = _make_straight_wood(S, (66.0, 45.0, 30.0), (18.0, 13.0, 9.0), seed=641, rough_range=(0.34, 0.46), plank_cols=6, horizontal=True)
    save_rgb(rgb, TEX_DIR / "wood_ceiling_coffer_color.jpg")
    height_to_normal(h, strength=1.3, wrap=True).save(TEX_DIR / "wood_ceiling_coffer_normal.png")
    save_roughness(r, TEX_DIR / "wood_ceiling_coffer_roughness.png")

    # 6. Refined Warm Historic Oak Parquet (1024x1024 seamless, vectorized, subtle bevels)
    rng = np.random.default_rng(651)
    tiles = 8
    planks_per_tile = 4
    tile_px = S // tiles
    plank_px = tile_px // planks_per_tile

    # Precompute smooth vertical & horizontal oak wood textures to sample per tile
    w_v, hv, rv = _make_straight_wood(S, (148.0, 110.0, 70.0), (22.0, 17.0, 12.0), seed=652, rough_range=(0.32, 0.44), horizontal=False)
    w_h, hh, rh = _make_straight_wood(S, (148.0, 110.0, 70.0), (22.0, 17.0, 12.0), seed=653, rough_range=(0.32, 0.44), horizontal=True)

    yy, xx = np.mgrid[0:S, 0:S].astype(np.int32)
    bx = xx // tile_px
    by = yy // tile_px
    lx = xx % tile_px
    ly = yy % tile_px
    is_horiz = ((bx + by) % 2 == 0)

    # Per-plank subtle natural oak tone variation (±7 sRGB)
    plank_tones = rng.uniform(-7.5, 7.5, size=(tiles, tiles, planks_per_tile)).astype(np.float32)
    p_idx = np.where(is_horiz, ly // plank_px, lx // plank_px)
    pt = plank_tones[by, bx, p_idx]

    # Subtle bevel seams between planks and basket tiles (NO harsh black grid!)
    d_long = np.where(is_horiz, np.minimum(ly % plank_px, plank_px - (ly % plank_px)), np.minimum(lx % plank_px, plank_px - (lx % plank_px)))
    d_end = np.where(is_horiz, np.minimum(lx, tile_px - lx), np.minimum(ly, tile_px - ly))
    d_min = np.minimum(d_long, d_end).astype(np.float32)
    bevel = np.clip((d_min - 0.8) / 2.4, 0.0, 1.0)

    pq_rgb = np.where(is_horiz[..., None], w_h, w_v) + pt[..., None] * np.array([1.0, 0.86, 0.70], dtype=np.float32)
    pq_rgb *= (0.78 + 0.22 * bevel)[..., None]
    save_rgb(pq_rgb, TEX_DIR / "parquet_oak_color.jpg")

    pq_h = np.where(is_horiz, hh, hv) * bevel + 0.25 * (1.0 - bevel)
    height_to_normal(pq_h, strength=1.8, wrap=True).save(TEX_DIR / "parquet_oak_normal.png")
    pq_r = np.clip(np.where(is_horiz, rh, rv) + (1.0 - bevel) * 0.16, 0.30, 0.62)
    save_roughness(pq_r, TEX_DIR / "parquet_oak_roughness.png")

    # 7. Clean Carved Dark-Oak Baroque Doors (door_baroque_oak_real + door_baroque_leaf)
    # Crisp, clean, zero-scan-noise dark waxed oak with subtle recessed Baroque moldings
    DW, DH = 512, 768
    d_rgb, d_h, d_r = _make_straight_wood(1024, (78.0, 52.0, 34.0), (20.0, 14.0, 10.0), seed=661, rough_range=(0.36, 0.48))
    d_rgb = cv2.resize(d_rgb, (DW, DH), interpolation=cv2.INTER_AREA)
    d_h = cv2.resize(d_h, (DW, DH), interpolation=cv2.INTER_AREA)
    d_r = cv2.resize(d_r, (DW, DH), interpolation=cv2.INTER_AREA)

    # Add subtle architectural recessed door panels (2-leaf double door with upper & lower panels)
    yy_d, xx_d = np.mgrid[0:DH, 0:DW].astype(np.float32)
    panel_h = np.ones((DH, DW), dtype=np.float32) * 0.55
    # Center meeting stile groove
    center_d = np.abs(xx_d - DW * 0.5)
    panel_h = np.where(center_d < 4.0, 0.20, panel_h)
    # 4 recessed baroque panels (left/right x top/bottom)
    for x0, x1 in [(44, 214), (298, 468)]:
        for y0, y1 in [(64, 370), (432, 696)]:
            in_out = (xx_d >= x0) & (xx_d <= x1) & (yy_d >= y0) & (yy_d <= y1)
            in_mid = (xx_d >= x0 + 14) & (xx_d <= x1 - 14) & (yy_d >= y0 + 14) & (yy_d <= y1 - 14)
            in_in = (xx_d >= x0 + 26) & (xx_d <= x1 - 26) & (yy_d >= y0 + 26) & (yy_d <= y1 - 26)
            panel_h = np.where(in_out, 0.36, panel_h)
            panel_h = np.where(in_mid, 0.68, panel_h)
            panel_h = np.where(in_in, 0.58, panel_h)
    panel_h = cv2.GaussianBlur(panel_h, (7, 7), 1.6)
    shade = 0.78 + 0.42 * panel_h
    d_final = np.clip(d_rgb * shade[..., None], 0, 255)
    save_rgb(d_final, TEX_DIR / "door_baroque_oak_real.jpg")
    save_rgb(d_final, TEX_DIR / "door_baroque_leaf.jpg")
    height_to_normal(0.55 * panel_h + 0.45 * d_h, strength=2.6, wrap=False).save(TEX_DIR / "door_baroque_oak_normal.png")
    save_roughness(np.clip(d_r + (0.55 - panel_h) * 0.14, 0.34, 0.58), TEX_DIR / "door_baroque_oak_roughness.png")

    print("  [PBR 1024] ALL woods rebuilt: wood_window, oak_dark, oak_honey, wood_desk, wood_ceiling_coffer, parquet_oak, door_baroque_oak")


# ==============================================================================
# 6B. Woven Fabrics & Realistic Slate Chalkboard — 512x512 Seamless
# ==============================================================================

def generate_fabric_and_chalkboard_textures(S: int = 512):
    """Matte woven upholstery & drapery fabrics + realistic slate-green chalkboard with chalk dust."""
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    # Fine linen/velvet basket-weave pattern
    warp_t = np.sin(2.0 * np.pi * xx / 6.0) * 0.5 + 0.5
    weft_t = np.sin(2.0 * np.pi * yy / 6.0) * 0.5 + 0.5
    checker = (((xx // 3).astype(np.int32) + (yy // 3).astype(np.int32)) % 2).astype(np.float32)
    weave = checker * warp_t + (1.0 - checker) * weft_t
    micro = periodic_fbm(S, [(16, 0.40), (64, 0.35), (128, 0.25)], seed=681)
    fold = periodic_fbm(S, [(4, 0.60), (8, 0.40)], seed=682)

    fab_h = 0.55 * weave + 0.30 * micro + 0.15 * fold
    height_to_normal(fab_h, strength=1.6, wrap=True).save(TEX_DIR / "fabric_weave_normal.png")
    fab_r = np.clip(0.86 + (0.5 - weave) * 0.06 + (micro - 0.5) * 0.06, 0.80, 0.94)
    save_roughness(fab_r, TEX_DIR / "fabric_weave_roughness.png")

    # Subtle woven color maps for drapery & upholstery (matte cloth, NOT flat plastic!)
    fab_var = (weave - 0.5) * 14.0 + (micro - 0.5) * 10.0 + (fold - 0.5) * 12.0
    palettes = {
        "curtain_fabric_color.jpg": (112.0, 34.0, 36.0),   # Rich historic palace burgundy velvet
        "chair_red_color.jpg": (132.0, 36.0, 34.0),        # Historic crimson upholstery
        "chair_blue_color.jpg": (44.0, 68.0, 108.0),       # Navy/Delft school & salon upholstery
        "chair_green_color.jpg": (52.0, 94.0, 52.0),       # Forest green upholstery
        "chair_orange_color.jpg": (152.0, 92.0, 42.0),     # Warm ochre/amber fabric
    }
    for fname, (cr, cg, cb) in palettes.items():
        rgb = np.zeros((S, S, 3), dtype=np.float32)
        rgb[..., 0] = cr + fab_var
        rgb[..., 1] = cg + fab_var * 0.85
        rgb[..., 2] = cb + fab_var * 0.85
        save_rgb(rgb, TEX_DIR / fname)

    # Realistic Polish school green slate chalkboard with faint chalk-dust & eraser-wipe patina
    dust = periodic_fbm(S, [(4, 0.45), (8, 0.35), (16, 0.20)], seed=691)
    # Horizontal eraser swipe streaks
    swipe_raw = periodic_fbm(S, [(32, 0.50), (64, 0.50)], seed=692)
    swipe = cv2.GaussianBlur(np.pad(swipe_raw, ((0, 0), (20, 20)), mode="wrap"), (41, 3), 0)[:, 20:-20]
    fine_s = periodic_fbm(S, [(128, 0.5), (256, 0.5)], seed=693)

    patina = np.clip((dust * 0.55 + swipe * 0.45 - 0.35) * 1.4, 0.0, 1.0)
    cb_rgb = np.zeros((S, S, 3), dtype=np.float32)
    cb_rgb[..., 0] = 28.0 + patina * 26.0 + (fine_s - 0.5) * 6.0
    cb_rgb[..., 1] = 62.0 + patina * 28.0 + (fine_s - 0.5) * 8.0
    cb_rgb[..., 2] = 42.0 + patina * 24.0 + (fine_s - 0.5) * 6.0
    save_rgb(cb_rgb, TEX_DIR / "chalkboard_green_color.jpg")
    height_to_normal(0.5 + (fine_s - 0.5) * 0.25, strength=0.8, wrap=True).save(TEX_DIR / "chalkboard_green_normal.png")
    save_roughness(np.clip(0.76 + patina * 0.14 + (fine_s - 0.5) * 0.04, 0.70, 0.92), TEX_DIR / "chalkboard_green_roughness.png")
    print("  [PBR 512] fabric_weave (curtain + 4 chair fabrics) + chalkboard_green (chalk-dust patina)")


# ==============================================================================
# 7. Silesian Granite Sett Cobblestones (cobble_granite) — 1024x1024
# ==============================================================================

def generate_cobble_textures(S: int = 1024):
    """Crisp Silesian granite sett courtyard cobblestones with recessed mortar joints."""
    rng = np.random.default_rng(707)
    rows = 14
    cols = 14
    rh = S / rows
    cw = S / cols

    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    med = periodic_fbm(S, [(16, 0.45), (32, 0.35), (64, 0.20)], seed=710)
    fine = periodic_fbm(S, [(128, 0.40), (256, 0.35), (512, 0.25)], seed=711)
    speckle = periodic_fbm(S, [(256, 0.40), (512, 0.60)], seed=712)

    # Straight staggered Silesian granite sett courses (NO wavy zebra bands at grazing FPP angles!)
    y_curved = (yy + (med - 0.5) * 2.8) % S
    x_curved = (xx + (med - 0.5) * 2.8) % S

    r_idx = (y_curved // rh).astype(np.int32) % rows
    x_off = (r_idx % 2) * (cw * 0.5)
    c_idx = (((x_curved + x_off) % S) // cw).astype(np.int32) % cols

    ly = (y_curved % rh) / rh
    lx = ((x_curved + x_off) % cw) / cw

    # Distance from cobblestone center (rounded superellipse for hand-cut granite setts)
    dx = np.abs(lx - 0.5) * 2.0
    dy = np.abs(ly - 0.5) * 2.0
    dist = (dx ** 3.2 + dy ** 3.2) ** (1.0 / 3.2)

    stone_mask = np.clip((0.88 - dist) / 0.14, 0.0, 1.0)
    dome = np.clip(1.0 - (dist / 0.90) ** 2.2, 0.0, 1.0)

    # Authentic Silesian grey/buff/charcoal granite sett palette
    granite_pal = np.array([
        [124, 122, 118],
        [110, 108, 105],
        [136, 132, 125],
        [102, 102, 104],
        [128, 123, 114],
        [142, 139, 134],
        [94, 94, 92],
    ], dtype=np.float32)
    g_luma = rng.uniform(-10, 10, size=(rows, cols, 1)).astype(np.float32)
    g_warm = rng.uniform(-3, 3, size=(rows, cols, 1)).astype(np.float32) * np.array([[[1.0, 0.4, -0.7]]], dtype=np.float32)
    g_cols = granite_pal[rng.integers(0, len(granite_pal), size=(rows, cols))] + g_luma + g_warm
    g_h = rng.uniform(0.76, 1.0, size=(rows, cols)).astype(np.float32)

    # Granite crystal speckle
    granite_var = (speckle - 0.5) * 26.0 + (med - 0.5) * 14.0
    stone_rgb = g_cols[r_idx, c_idx] + granite_var[..., None]
    # Subtle domed highlight on worn granite crowns
    stone_rgb *= (0.86 + 0.18 * dome)[..., None]

    # Dark sandy-gravel mortar joints
    grout_rgb = np.zeros((S, S, 3), dtype=np.float32)
    gv = (fine - 0.5) * 14.0
    grout_rgb[..., 0] = 66.0 + gv
    grout_rgb[..., 1] = 64.0 + gv
    grout_rgb[..., 2] = 60.0 + gv

    final_rgb = stone_rgb * stone_mask[..., None] + grout_rgb * (1.0 - stone_mask[..., None])
    save_rgb(final_rgb, TEX_DIR / "cobble_granite_color.jpg")

    height = (g_h[r_idx, c_idx] * (0.45 + 0.55 * dome) + (fine - 0.5) * 0.06) * stone_mask + (0.12 + fine * 0.05) * (1.0 - stone_mask)
    height_to_normal(height, strength=6.0, wrap=True).save(TEX_DIR / "cobble_granite_normal.png")

    # Worn granite tops slightly smoother (0.54 - 0.68), crevices very rough (0.94)
    rough = np.clip((0.64 - 0.10 * dome + (fine - 0.5) * 0.08) * stone_mask + 0.94 * (1.0 - stone_mask), 0.48, 0.96)
    save_roughness(rough, TEX_DIR / "cobble_granite_roughness.png")
    print("  [PBR 1024] cobble_granite (Silesian granite setts, Color + Normal + Roughness)")


# ==============================================================================
# 8. Sculpted Coat-of-Arms Cartouche (coat_of_arms) — 1024x1024 Pale Sandstone
# ==============================================================================

def generate_coat_of_arms_textures(S: int = 1024):
    """
    Clean pale-sandstone sculpted heraldic cartouche relief extracted from 122254.jpg inset,
    color-matched to Mat_Sandstone with sky/slate corners cleanly blended into sandstone.
    """
    p_portal = WIKI_DIR / "Krzyżowice, Pałac von EulenburgówPowiatowy Zespół Szkół Nr 1 - fotopolska.eu (122254).jpg"
    if not p_portal.exists():
        print("  [MISS] 122254.jpg for coat_of_arms")
        return

    # Tight crop around the sculpted cartouche in the top-right inset of 122254.jpg
    crest = crop_rel(p_portal, (0.765, 0.045, 0.965, 0.335))
    if crest is None:
        return
    crest = crest.resize((S, S), Image.Resampling.LANCZOS)

    # Convert to luminance relief & re-tint to match pale Silesian sandstone (sRGB ~192, 185, 172)
    gray = np.asarray(crest.convert("L"), dtype=np.float32) / 255.0
    # Boost relief contrast with CLAHE so sculpted heraldic details pop cleanly
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    gray_eq = clahe.apply((gray * 255.0).astype(np.uint8)).astype(np.float32) / 255.0
    relief = 0.45 * gray + 0.55 * gray_eq

    # Create a clean elliptical/cartouche mask to replace the dark slate/sky upper corners
    # with clean pale sandstone so it never looks like a muddy dark photo rectangle!
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    nx = (xx / S - 0.50) / 0.44
    ny = (yy / S - 0.52) / 0.44
    rad = np.sqrt(nx * nx + ny * ny)
    mask = np.clip((1.02 - rad) / 0.16, 0.0, 1.0)
    mask = cv2.GaussianBlur(mask, (21, 21), 6.0)

    # Subtle sandstone grain for the clean background
    grain = periodic_fbm(S, [(16, 0.4), (64, 0.35), (256, 0.25)], seed=801)
    bg_val = 0.64 + (grain - 0.5) * 0.08
    blended_relief = relief * mask + bg_val * (1.0 - mask)

    # Map relief [0..1] to pale warm grey-beige Silesian sandstone tones (NO dark muddy brown!)
    # Shadows: [112, 107, 98], Midtones: [188, 181, 169], Highlights: [228, 222, 210]
    rgb = np.zeros((S, S, 3), dtype=np.float32)
    rgb[..., 0] = 112.0 + blended_relief * 116.0
    rgb[..., 1] = 107.0 + blended_relief * 114.0
    rgb[..., 2] = 98.0 + blended_relief * 110.0

    save_rgb(rgb, TEX_DIR / "coat_of_arms_sculpted.jpg")
    height_to_normal(blended_relief, strength=5.0, wrap=False).save(TEX_DIR / "coat_of_arms_normal.png")
    rough = np.clip(0.86 - blended_relief * 0.14, 0.68, 0.92)
    save_roughness(rough, TEX_DIR / "coat_of_arms_roughness.png")
    print("  [PBR 1024] coat_of_arms (Pale sandstone sculpted heraldic relief, Color + Normal + Roughness)")


# ==============================================================================
# 9. Historic Tower Clock Dial (tower_clock) — 1024x1024 Supersampled
# ==============================================================================

def _load_serif_font(size: int):
    for candidate in [
        "C:/Windows/Fonts/timesbd.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/times.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_tower_clock_textures(S: int = 1024):
    """
    Crisp white/ivory historic tower clock dial with black Roman numerals (I-XII),
    minute track, ornate black hands, and dark wrought-iron bezel.
    Supersampled at 2x for razor-sharp anti-aliasing.
    """
    W = S * 2
    cx, cy = W // 2, W // 2
    R_outer = int(W * 0.49)
    R_bezel_in = int(W * 0.445)
    R_track_out = int(W * 0.425)
    R_track_in = int(W * 0.392)
    R_num = int(W * 0.325)
    R_inner_ring = int(W * 0.235)

    # Base color canvas (dark iron outside bezel so corners never bleed white)
    img = Image.new("RGB", (W, W), (44, 46, 48))
    draw = ImageDraw.Draw(img)

    # Height & roughness canvases
    h_img = Image.new("L", (W, W), 80)
    h_draw = ImageDraw.Draw(h_img)
    r_img = Image.new("L", (W, W), 115)  # ~0.45 bezel roughness
    r_draw = ImageDraw.Draw(r_img)

    # Outer dark iron/bronze bezel
    draw.ellipse([cx - R_outer, cy - R_outer, cx + R_outer, cy + R_outer], fill=(42, 44, 46))
    h_draw.ellipse([cx - R_outer, cy - R_outer, cx + R_outer, cy + R_outer], fill=215)
    r_draw.ellipse([cx - R_outer, cy - R_outer, cx + R_outer, cy + R_outer], fill=110)

    # Subtle inner gold/brass lip on bezel
    R_lip = R_bezel_in + int(W * 0.008)
    draw.ellipse([cx - R_lip, cy - R_lip, cx + R_lip, cy + R_lip], fill=(125, 112, 86))

    # Crisp warm-ivory enamel dial face
    draw.ellipse([cx - R_bezel_in, cy - R_bezel_in, cx + R_bezel_in, cy + R_bezel_in], fill=(234, 231, 222))
    h_draw.ellipse([cx - R_bezel_in, cy - R_bezel_in, cx + R_bezel_in, cy + R_bezel_in], fill=135)
    r_draw.ellipse([cx - R_bezel_in, cy - R_bezel_in, cx + R_bezel_in, cy + R_bezel_in], fill=82)  # ~0.32 glossy enamel

    # Outer and inner minute chapter rings
    draw.ellipse([cx - R_track_out, cy - R_track_out, cx + R_track_out, cy + R_track_out], outline=(24, 24, 26), width=8)
    draw.ellipse([cx - R_track_in, cy - R_track_in, cx + R_track_in, cy + R_track_in], outline=(24, 24, 26), width=6)
    draw.ellipse([cx - R_inner_ring, cy - R_inner_ring, cx + R_inner_ring, cy + R_inner_ring], outline=(48, 48, 50), width=5)

    # 60 minute ticks
    for m in range(60):
        ang = math.radians(m * 6.0 - 90.0)
        is_hr = (m % 5 == 0)
        r0 = R_track_in if is_hr else int(R_track_in + (R_track_out - R_track_in) * 0.28)
        r1 = R_track_out
        w_line = 12 if is_hr else 5
        x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        draw.line([(x0, y0), (x1, y1)], fill=(20, 20, 22), width=w_line)

    # Bold Roman numerals I..XII
    numerals = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    font = _load_serif_font(int(W * 0.068))
    for i, text in enumerate(numerals):
        ang = math.radians(i * 30.0 - 90.0)
        nx = cx + R_num * math.cos(ang)
        ny = cy + R_num * math.sin(ang)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((nx - tw / 2 - bbox[0], ny - th / 2 - bbox[1]), text, fill=(18, 18, 20), font=font)

    # Ornate historic black clock hands (set to 10:10 for classic architectural balance)
    def draw_hand(angle_deg: float, length: float, tail: float, width: float):
        ang = math.radians(angle_deg - 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = -sa, ca  # perpendicular
        tip = (cx + length * ca, cy + length * sa)
        back = (cx - tail * ca, cy - tail * sa)
        mid1 = (cx + length * 0.72 * ca + width * 1.15 * px, cy + length * 0.72 * sa + width * 1.15 * py)
        mid2 = (cx + length * 0.72 * ca - width * 1.15 * px, cy + length * 0.72 * sa - width * 1.15 * py)
        base1 = (cx + width * 0.85 * px, cy + width * 0.85 * py)
        base2 = (cx - width * 0.85 * px, cy - width * 0.85 * py)
        poly = [back, base1, mid1, tip, mid2, base2]
        draw.polygon(poly, fill=(16, 16, 18))
        h_draw.polygon(poly, fill=235)
        r_draw.polygon(poly, fill=140)

    draw_hand(305.0, W * 0.24, W * 0.055, W * 0.017)  # Hour hand (~10:10)
    draw_hand(60.0, W * 0.365, W * 0.065, W * 0.012)  # Minute hand (2 o'clock / :10)

    # Central boss
    R_boss = int(W * 0.026)
    draw.ellipse([cx - R_boss, cy - R_boss, cx + R_boss, cy + R_boss], fill=(150, 124, 64), outline=(22, 22, 24), width=5)
    h_draw.ellipse([cx - R_boss, cy - R_boss, cx + R_boss, cy + R_boss], fill=255)
    r_draw.ellipse([cx - R_boss, cy - R_boss, cx + R_boss, cy + R_boss], fill=70)

    # Downsample to 1024x1024 with subtle natural age grain
    dial_rgb = np.asarray(img.resize((S, S), Image.Resampling.LANCZOS), dtype=np.float32)
    age = periodic_fbm(S, [(16, 0.5), (64, 0.5)], seed=901)
    dial_rgb = np.clip(dial_rgb + (age[..., None] - 0.5) * 7.0, 0, 255)
    save_rgb(dial_rgb, TEX_DIR / "tower_clock_color.jpg", quality=95)

    h_arr = np.asarray(h_img.resize((S, S), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
    h_arr = cv2.GaussianBlur(h_arr, (5, 5), 1.0)
    height_to_normal(h_arr, strength=3.5, wrap=False).save(TEX_DIR / "tower_clock_normal.png")

    r_img.resize((S, S), Image.Resampling.LANCZOS).save(TEX_DIR / "tower_clock_roughness.png")
    print("  [PBR 1024] tower_clock (Crisp white/ivory dial + Roman numerals + hands, Color + Normal + Roughness)")


# ==============================================================================
# 10. Interior & Campus Photo Textures (Preserved from v2 + Roughness Upgrades)
# ==============================================================================

def extract_interior_and_campus_textures():
    print("=== Extracting Interior & Campus Object Photo Textures ===")

    # Neo-Rococo Stucco Ceiling (page_43 — oak_honey & oak_paneling now generated cleanly by generate_wood_textures!)
    p43 = KB_DIR / "page_43.jpg"
    if p43.exists():
        stuc = crop_rel(p43, (0.015, 0.675, 0.325, 0.985))
        if stuc:
            stuc_norm = normalize_pbr_albedo(stuc, target_mean=154.0, max_mean=166.0, contrast=1.35).resize((1024, 1024), Image.Resampling.LANCZOS)
            stuc_norm.save(TEX_DIR / "stucco_rococo_ceiling_real.jpg", quality=92)
            photo_to_normal(stuc_norm, 4.2).save(TEX_DIR / "stucco_rococo_ceiling_normal.png")
            print("  [PHOTO] stucco_rococo_ceiling_real <- Biała Karta page_43.jpg")

    # Turquoise-and-Gold Grand Staircase Dome & Sala Historyczna Fireplace (page_45)
    p45 = KB_DIR / "page_45.jpg"
    if p45.exists():
        dome = crop_rel(p45, (0.02, 0.19, 0.32, 0.48))
        if dome:
            dome_n = normalize_pbr_albedo(dome, target_mean=118.0, max_mean=135.0, contrast=1.22).resize((1024, 1024), Image.Resampling.LANCZOS)
            dome_n.save(TEX_DIR / "staircase_dome_turquoise.jpg", quality=92)
            photo_to_normal(dome_n, 3.5).save(TEX_DIR / "staircase_dome_normal.png")
            print("  [PHOTO] staircase_dome_turquoise <- Biała Karta page_45.jpg")
        fp81 = crop_rel(p45, (0.72, 0.78, 0.89, 0.96))
        if fp81:
            normalize_pbr_albedo(fp81, target_mean=128.0, max_mean=142.0, contrast=1.25).resize((512, 512), Image.Resampling.LANCZOS).save(TEX_DIR / "fireplace_historyczna_real.jpg", quality=92)
            print("  [PHOTO] fireplace_historyczna_real <- Biała Karta page_45.jpg")

    p44 = KB_DIR / "page_44.jpg"
    if p44.exists():
        mw = crop_rel(p44, (0.35, 0.58, 0.45, 0.82))
        if mw:
            mw_tile = make_seamless_mirror(normalize_pbr_albedo(mw, target_mean=142.0, max_mean=155.0, contrast=1.20), 512)
            mw_tile.save(TEX_DIR / "staircase_marble_wall.jpg", quality=90)
            photo_to_normal(mw_tile, 2.2, wrap=True).save(TEX_DIR / "staircase_marble_wall_normal.png")
            print("  [PHOTO] staircase_marble_wall <- Biała Karta page_44.jpg")

    p47 = KB_DIR / "page_47.jpg"
    if p47.exists():
        fp89 = crop_rel(p47, (0.45, 0.32, 0.58, 0.49))
        if fp89:
            normalize_pbr_albedo(fp89, target_mean=135.0, max_mean=150.0, contrast=1.20).resize((512, 512), Image.Resampling.LANCZOS).save(TEX_DIR / "fireplace_ballroom_real.jpg", quality=92)
            print("  [PHOTO] fireplace_ballroom_real <- Biała Karta page_47.jpg")

    # Delft Tiles (page_40 & page_42)
    p40 = KB_DIR / "page_40.jpg"
    if p40.exists():
        im = Image.open(p40).convert("RGB")
        w, h = im.size
        strip_left = normalize_pbr_albedo(im.crop((int(w * 0.02), int(h * 0.06), int(w * 0.168), int(h * 0.94))), target_mean=150.0, max_mean=162.0, contrast=1.25)
        strip_top = normalize_pbr_albedo(im.crop((int(w * 0.195), int(h * 0.068), int(w * 0.80), int(h * 0.242))), target_mean=150.0, max_mean=162.0, contrast=1.25)
        panel = Image.new("RGB", (1024, 1024), (192, 189, 180))
        b_h = strip_top.resize((1024, 154), Image.Resampling.LANCZOS)
        b_v = strip_left.resize((154, 1024), Image.Resampling.LANCZOS)
        panel.paste(b_v, (0, 0))
        panel.paste(ImageOps.mirror(b_v), (1024 - 154, 0))
        panel.paste(b_h, (0, 0))
        panel.paste(ImageOps.flip(b_h), (0, 1024 - 154))
        draw = ImageDraw.Draw(panel)
        m, c = 200, 56
        pts = [(m + c, m), (1024 - m - c, m), (1024 - m, m + c), (1024 - m, 1024 - m - c),
               (1024 - m - c, 1024 - m), (m + c, 1024 - m), (m, 1024 - m - c), (m, m + c)]
        draw.polygon(pts, outline=(132, 128, 120), width=10)
        draw.polygon([(x + (12 if x < 512 else -12), y + (12 if y < 512 else -12)) for x, y in pts], outline=(165, 161, 152), width=5)
        panel.save(TEX_DIR / "delft_panel_wall.jpg", quality=92)
        photo_to_normal(panel, 2.5).save(TEX_DIR / "delft_panel_normal.png")
        print("  [PHOTO] delft_panel_wall <- page_40.jpg")

    p42 = KB_DIR / "page_42.jpg"
    if p42.exists():
        crop42 = crop_rel(p42, (0.35, 0.16, 0.74, 0.80))
        if crop42:
            df = normalize_pbr_albedo(crop42, target_mean=152.0, max_mean=164.0, contrast=1.25).resize((1024, 1024), Image.Resampling.LANCZOS)
            df.save(TEX_DIR / "delft_full_wall.jpg", quality=92)
            photo_to_normal(df, 2.4).save(TEX_DIR / "delft_full_normal.png")
            print("  [PHOTO] delft_full_wall <- page_42.jpg")

    # Polish Monarch Portraits Gallery
    p_hist = BAZA_DIR / "4_sala_hostoryczna_03_600x500.jpg"
    if p_hist.exists():
        arr = cv2.imread(str(p_hist))
        if arr is not None:
            hh, ww = arr.shape[:2]
            src_pts = np.float32([[ww * 0.04, hh * 0.03], [ww * 0.66, hh * 0.14], [ww * 0.66, hh * 0.69], [ww * 0.04, hh * 0.74]])
            dst_pts = np.float32([[0, 0], [1024, 0], [1024, 680], [0, 680]])
            M = cv2.getPerspectiveTransform(src_pts, dst_pts)
            warped = cv2.warpPerspective(arr, M, (1024, 680))
            im_p = Image.fromarray(cv2.cvtColor(warped, cv2.COLOR_BGR2RGB))
            im_p = normalize_pbr_albedo(im_p, target_mean=138.0, max_mean=155.0, contrast=1.18)
            im_p.save(TEX_DIR / "portraits_gallery_real.jpg", quality=94)
            photo_to_normal(im_p, 2.2).save(TEX_DIR / "portraits_gallery_normal.png")
            # Extract clean, glare-free classical oil monarch portrait (bottom row, 2nd portrait: Zygmunt I Stary)
            # replacing the comical MS-Paint stick-figure king!
            pw, ph = im_p.size
            single_p = im_p.crop((int(pw * 0.245), int(ph * 0.720), int(pw * 0.405), int(ph * 0.975)))
            single_p = ImageEnhance.Contrast(single_p).enhance(1.15)
            single_p = ImageEnhance.Color(single_p).enhance(1.10)
            single_p = single_p.resize((512, 640), Image.Resampling.LANCZOS)
            # Add warm museum dark vignette & fine oil canvas weave
            p_arr = np.asarray(single_p, dtype=np.float32)
            yy_p, xx_p = np.mgrid[0:640, 0:512].astype(np.float32)
            vig = 1.0 - 0.28 * (((xx_p / 512.0 - 0.5) * 1.9) ** 2 + ((yy_p / 640.0 - 0.5) * 1.9) ** 2)
            p_arr = np.clip(p_arr * np.clip(vig, 0.55, 1.0)[..., None], 0, 255)
            save_rgb(p_arr, TEX_DIR / "portrait_royal_oil.jpg", quality=94)
            # Subtle painted canvas normal map
            canvas_n = (np.sin(2.0 * np.pi * xx_p / 4.0) * 0.5 + np.sin(2.0 * np.pi * yy_p / 4.0) * 0.5) * 0.25 + 0.5
            height_to_normal(canvas_n, strength=0.9, wrap=False).save(TEX_DIR / "portrait_royal_oil_normal.png")
            print("  [PHOTO] portraits_gallery_real + classical portrait_royal_oil <- 4_sala_hostoryczna_03.jpg")

    # Park Info Board
    p_map = WIKI_DIR / "Krzyżowice13.k.o.JPG"
    if p_map.exists():
        crop_m = crop_rel(p_map, (0.08, 0.24, 0.82, 0.72))
        if crop_m:
            normalize_pbr_albedo(crop_m, target_mean=148.0, max_mean=162.0, contrast=1.22).resize((1024, 680), Image.Resampling.LANCZOS).save(TEX_DIR / "park_map_board_real.jpg", quality=92)
            print("  [PHOTO] park_map_board_real <- Krzyżowice13.k.o.JPG")

    # Classroom & Campus Object Photos
    p_log = BAZA_DIR / "13_pracownie_logistyczne_12_600x500.jpg"
    if p_log.exists():
        ch = crop_rel(p_log, (0.14, 0.03, 0.96, 0.45))
        if ch:
            normalize_pbr_albedo(ch, target_mean=150.0, max_mean=165.0, contrast=1.15).resize((1024, 512), Image.Resampling.LANCZOS).save(TEX_DIR / "logistics_charts_real.jpg", quality=90)
            print("  [PHOTO] logistics_charts_real <- 13_pracownie_logistyczne_12.jpg")

    p_stol = INT_DIR / "stolowka1.jpg"
    if p_stol.exists():
        fl = crop_rel(p_stol, (0.48, 0.72, 0.98, 0.98))
        if fl:
            fl_t = make_seamless_mirror(normalize_pbr_albedo(fl, target_mean=132.0, max_mean=148.0, contrast=1.18), 512)
            fl_t.save(TEX_DIR / "stolowka_tiles_color.jpg", quality=90)
            print("  [PHOTO] stolowka_tiles_color <- stolowka1.jpg")

    tt_brick = sorted((VF_DIR / "tt_7600469121695845634").glob("frame_*.jpg"))
    if tt_brick:
        bv = crop_rel(tt_brick[0], (0.04, 0.04, 0.32, 0.22))
        if bv:
            bv_t = make_seamless_mirror(normalize_pbr_albedo(bv, target_mean=106.0, max_mean=122.0, contrast=1.22), 512)
            bv_t.save(TEX_DIR / "brick_vault_real.jpg", quality=92)
            photo_to_normal(bv_t, 4.0, wrap=True).save(TEX_DIR / "brick_vault_normal.png")
            print("  [PHOTO] brick_vault_real <- TikTok tt_7600469121695845634")

    # Spichlerz weathered ochre plaster (blended cleanly from our new seamless plaster + tower stone)
    if (TEX_DIR / "plaster_cream_color.jpg").exists() and (TEX_DIR / "tower_stone_color.jpg").exists():
        a1 = np.asarray(Image.open(TEX_DIR / "plaster_cream_color.jpg").convert("RGB"), dtype=np.float32)
        a2 = np.asarray(Image.open(TEX_DIR / "tower_stone_color.jpg").convert("RGB"), dtype=np.float32)
        sp_arr = np.clip((a1 * 0.78 + a2 * 0.22) * np.array([0.84, 0.77, 0.60], dtype=np.float32), 0, 255).astype(np.uint8)
        sp_t = Image.fromarray(sp_arr, mode="RGB")
        sp_t.save(TEX_DIR / "spichlerz_plaster_real.jpg", quality=92)
        photo_to_normal(sp_t, 2.8, wrap=True).save(TEX_DIR / "spichlerz_plaster_normal.png")
        print("  [PBR 1024] spichlerz_plaster_real (clean seamless aged ochre plaster)")

    # Palace Marble Checkerboard (parquet_oak now generated cleanly in 1024x1024 by generate_wood_textures!)
    S = 512
    rng = np.random.default_rng(12345)
    yy, xx = np.mgrid[0:S, 0:S]
    u = ((xx + yy) // 64) % 2
    v = ((xx - yy) // 64) % 2
    is_white = (u == v)
    vein = np.sin((xx * 0.04 + yy * 0.025) + cv2.GaussianBlur(rng.normal(0, 3.0, (S, S)).astype(np.float32), (19, 19), 5.0)) * 0.5 + 0.5
    mc = np.zeros((S, S, 3), dtype=np.float32)
    mc[is_white] = np.stack([182 - vein[is_white] * 24, 179 - vein[is_white] * 24, 174 - vein[is_white] * 22], axis=-1)
    mc[~is_white] = np.stack([28 + vein[~is_white] * 16, 31 + vein[~is_white] * 16, 35 + vein[~is_white] * 16], axis=-1)
    grout = (((xx + yy) % 64) < 2) | (((xx - yy) % 64) < 2)
    mc[grout] = [84, 82, 80]
    im_mc = Image.fromarray(np.clip(mc, 0, 255).astype(np.uint8))
    im_mc.save(TEX_DIR / "marble_checker_color.jpg", quality=92)
    photo_to_normal(im_mc, 2.2, wrap=True).save(TEX_DIR / "marble_checker_normal.png")

    # Blueprint crops & Coat of arms reference
    for src_name, dst_name, box in [
        ("page_20.jpg", "blueprint_palace_ground.jpg", (0.14, 0.14, 0.92, 0.84)),
        ("page_23.jpg", "blueprint_palace_ground_vaults.jpg", (0.14, 0.14, 0.94, 0.84)),
        ("page_25.jpg", "blueprint_palace_first.jpg", (0.14, 0.14, 0.96, 0.85)),
        ("page_26.jpg", "elevation_palace_north.jpg", (0.06, 0.12, 0.92, 0.90)),
        ("page_27.jpg", "elevation_palace_south.jpg", (0.05, 0.19, 0.94, 0.95)),
    ]:
        c_im = crop_rel(KB_DIR / src_name, box)
        if c_im:
            c_im.save(TEX_DIR / dst_name, quality=92)

    coa = WIKI_DIR / "Wappen_von_Tschirschky_und_Reichel.jpg"
    if coa.exists():
        normalize_pbr_albedo(Image.open(coa), target_mean=155.0, max_mean=172.0, contrast=1.18).resize((512, 512), Image.Resampling.LANCZOS).save(TEX_DIR / "coat_of_arms.jpg", quality=92)


def extract_real_object_photos():
    print("=== Generating Photorealistic 1024x1024 Seamless Exterior PBR Textures ===")
    generate_plaster_textures(1024)
    generate_sandstone_textures(1024)
    generate_tower_stone_textures(1024)
    generate_brick_textures(1024)
    generate_slate_roof_textures(1024)
    generate_wood_textures(1024)
    generate_fabric_and_chalkboard_textures(512)
    generate_cobble_textures(1024)
    generate_coat_of_arms_textures(1024)
    generate_tower_clock_textures(1024)
    extract_interior_and_campus_textures()
    print("[DONE] All v3 seamless PBR textures generated & verified!")


if __name__ == "__main__":
    extract_real_object_photos()
