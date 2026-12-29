"""
Interior Library (BIBL — "Sufit z Czteroliściem") & Historical Hall (HIST — "Sala Historyczna")
for Pałac w Krzyżowicach (1:1 metric palace-local UVZ coordinates).

Round 3 Upgrades:
- Transparent single-pane glass-top museum display vitrines in HIST with slim brass frames,
  warm internal showcase lighting, and detailed miniature historic artifacts (open illuminated
  chronicles on cradles, brass armillary/globe, ceramic/brass vessels, scrolls, sandstone relief).
- Slender 3D tubular S-curved brass chandelier arms (zero chunky axis-aligned blocks).
- Smoothly pleated multi-wave draped curtains with tie-back waist gathering.
- Lengthwise wood UV grain on all boazeria, bookcases, picture frames, tables, vitrines & podium.

Ownership: scripts/palace_modules/int_library_history.py ONLY.
Called by scripts/08_model_palace_1to1.py via:
    build_rooms(bm, pf, plans, graph, mat_idx, helpers)
"""
from __future__ import annotations

import math


def _m(mat_idx: dict, key: str, fallback: str = "plaster_white") -> int:
    if key in mat_idx:
        return mat_idx[key]
    return mat_idx.get(fallback, 0)


def _add_wood_box(
    bm,
    pf,
    u0: float,
    v0: float,
    z0: float,
    u1: float,
    v1: float,
    z1: float,
    mat_i: int,
    uv_tile: float = 1.4,
    grain: str = "auto",
):
    """Box primitive with clean lengthwise wood UV grain (never diagonal/zigzag!).
    grain: 'u', 'v', 'z', or 'auto' (aligns UV U-axis along the board's longest dimension).
    """
    ua, ub = min(u0, u1), max(u0, u1)
    va, vb = min(v0, v1), max(v0, v1)
    za, zb = min(z0, z1), max(z0, z1)
    du, dv, dz = ub - ua, vb - va, zb - za
    if du < 1e-4 or dv < 1e-4 or dz < 1e-4:
        return

    if grain == "auto":
        if dz >= du and dz >= dv:
            grain = "z"
        elif du >= dv:
            grain = "u"
        else:
            grain = "v"

    corners = [
        pf.pt(ua, va, za), pf.pt(ub, va, za), pf.pt(ub, vb, za), pf.pt(ua, vb, za),
        pf.pt(ua, va, zb), pf.pt(ub, va, zb), pf.pt(ub, vb, zb), pf.pt(ua, vb, zb),
    ]
    vs = [bm.verts.new(c) for c in corners]
    uv_l = bm.loops.layers.uv.verify()

    # Each face: (vertex indices, axis_along_edge01, len_edge01, axis_along_edge03, len_edge03)
    faces_spec = [
        ((0, 3, 2, 1), "v", dv, "u", du),  # bottom
        ((4, 5, 6, 7), "u", du, "v", dv),  # top
        ((0, 1, 5, 4), "u", du, "z", dz),  # -v face
        ((2, 3, 7, 6), "u", du, "z", dz),  # +v face
        ((1, 2, 6, 5), "v", dv, "z", dz),  # +u face
        ((3, 0, 4, 7), "v", dv, "z", dz),  # -u face
    ]
    for idxs, ax0, l0, ax1, l1 in faces_spec:
        try:
            f = bm.faces.new([vs[i] for i in idxs])
        except ValueError:
            continue
        f.material_index = mat_i
        s0, s1 = l0 / uv_tile, l1 / uv_tile
        # Align UV X (horizontal wood grain) with the requested grain axis
        if ax1 == grain and ax0 != grain:
            uvs = [(0.0, 0.0), (0.0, s0), (s1, s0), (s1, 0.0)]
        else:
            uvs = [(0.0, 0.0), (s0, 0.0), (s0, s1), (0.0, s1)]
        for loop, uv in zip(f.loops, uvs):
            loop[uv_l].uv = uv


def _add_tube_segment(
    bm,
    pf,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    r0: float,
    r1: float,
    mat_i: int,
    segs: int = 6,
):
    """True 3D oriented tubular extrusion between two (u, v, z) points (smooth slender arms, never boxes)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-4:
        return
    tx, ty, tz = dx / length, dy / length, dz / length
    # Pick a stable perpendicular basis (b1, b2)
    if abs(tz) < 0.9:
        ux, uy, uz = 0.0, 0.0, 1.0
    else:
        ux, uy, uz = 1.0, 0.0, 0.0
    b1x = ty * uz - tz * uy
    b1y = tz * ux - tx * uz
    b1z = tx * uy - ty * ux
    b1l = math.sqrt(b1x * b1x + b1y * b1y + b1z * b1z) or 1.0
    b1x, b1y, b1z = b1x / b1l, b1y / b1l, b1z / b1l
    b2x = ty * b1z - tz * b1y
    b2y = tz * b1x - tx * b1z
    b2z = tx * b1y - ty * b1x

    ring0, ring1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        nx = ca * b1x + sa * b2x
        ny = ca * b1y + sa * b2y
        nz = ca * b1z + sa * b2z
        ring0.append(bm.verts.new(pf.pt(p0[0] + r0 * nx, p0[1] + r0 * ny, p0[2] + r0 * nz)))
        ring1.append(bm.verts.new(pf.pt(p1[0] + r1 * nx, p1[1] + r1 * ny, p1[2] + r1 * nz)))

    uv_l = bm.loops.layers.uv.verify()
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
            f.material_index = mat_i
            f.smooth = True
            for loop, uv in zip(f.loops, [(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, length * 2.0), (i / segs, length * 2.0)]):
                loop[uv_l].uv = uv
        except ValueError:
            pass


def _add_molded_ceiling_rib(
    bm,
    pf,
    pts_uv: list[tuple[float, float]],
    z_ceil: float,
    half_w: float,
    drop: float,
    mat_i: int,
    closed: bool = True,
    uv_tile: float = 1.5,
):
    """Extrude a clean 2-stepped stucco ceiling rib downward from z_ceil along a 2D polyline."""
    n = len(pts_uv)
    if n < 2:
        return
    uv_l = bm.loops.layers.uv.verify()

    norms = []
    for i in range(n):
        if closed:
            p_prev = pts_uv[(i - 1) % n]
            p_curr = pts_uv[i]
            p_next = pts_uv[(i + 1) % n]
            t1x, t1y = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
            t2x, t2y = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
        else:
            p_curr = pts_uv[i]
            p_prev = pts_uv[i - 1] if i > 0 else p_curr
            p_next = pts_uv[i + 1] if i < n - 1 else p_curr
            t1x, t1y = (p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]) if i > 0 else (p_next[0] - p_curr[0], p_next[1] - p_curr[1])
            t2x, t2y = (p_next[0] - p_curr[0], p_next[1] - p_curr[1]) if i < n - 1 else (p_curr[0] - p_prev[0], p_curr[1] - p_prev[1])
        l1 = math.hypot(t1x, t1y) or 1.0
        l2 = math.hypot(t2x, t2y) or 1.0
        n1x, n1y = -t1y / l1, t1x / l1
        n2x, n2y = -t2y / l2, t2x / l2
        nx, ny = n1x + n2x, n1y + n2y
        nl = math.hypot(nx, ny)
        if nl < 1e-4:
            nx, ny = n1x, n1y
        else:
            nx, ny = nx / nl, ny / nl
            dot = max(0.45, nx * n1x + ny * n1y)
            scale = min(1.65, 1.0 / dot)
            nx *= scale
            ny *= scale
        norms.append((nx, ny))

    tiers = [
        (half_w, z_ceil - 0.004, z_ceil - drop * 0.48),
        (half_w * 0.56, z_ceil - drop * 0.48, z_ceil - drop),
    ]
    seg_count = n if closed else n - 1
    for hw, z_top, z_bot in tiers:
        v_top_l, v_top_r, v_bot_l, v_bot_r = [], [], [], []
        for i in range(n):
            u, v = pts_uv[i]
            nx, ny = norms[i]
            v_top_l.append(bm.verts.new(pf.pt(u - nx * hw, v - ny * hw, z_top)))
            v_top_r.append(bm.verts.new(pf.pt(u + nx * hw, v + ny * hw, z_top)))
            v_bot_l.append(bm.verts.new(pf.pt(u - nx * hw, v - ny * hw, z_bot)))
            v_bot_r.append(bm.verts.new(pf.pt(u + nx * hw, v + ny * hw, z_bot)))
        dz = (z_top - z_bot) / uv_tile
        dw = (2.0 * hw) / uv_tile
        for i in range(seg_count):
            j = (i + 1) % n
            dl = math.hypot(pts_uv[j][0] - pts_uv[i][0], pts_uv[j][1] - pts_uv[i][1]) / uv_tile
            for quad, (su, sv) in [
                ([v_bot_l[i], v_bot_l[j], v_top_l[j], v_top_l[i]], (dl, dz)),
                ([v_top_r[i], v_top_r[j], v_bot_r[j], v_bot_r[i]], (dl, dz)),
                ([v_bot_r[i], v_bot_r[j], v_bot_l[j], v_bot_l[i]], (dl, dw)),
            ]:
                try:
                    f = bm.faces.new(quad)
                    f.material_index = mat_i
                    for loop, uv in zip(f.loops, [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]):
                        loop[uv_l].uv = uv
                except ValueError:
                    pass
        if not closed:
            for quad in (
                [v_top_l[0], v_top_r[0], v_bot_r[0], v_bot_l[0]],
                [v_top_r[-1], v_top_l[-1], v_bot_l[-1], v_bot_r[-1]],
            ):
                try:
                    f = bm.faces.new(quad)
                    f.material_index = mat_i
                except ValueError:
                    pass


def _quatrefoil_points(uc: float, vc: float, rx: float, ry: float, segs_per_lobe: int = 12) -> list[tuple[float, float]]:
    """Generate the authentic Krzyżowice quatrefoil ('czteroliść') outline (karta_biala page_30.jpg)."""
    pts: list[tuple[float, float]] = []
    cx = 0.70 * rx
    cy = 0.70 * ry
    for i in range(segs_per_lobe):
        t = i / segs_per_lobe
        u = uc - cx + 2.0 * cx * t
        s = math.sin(math.pi * t)
        lobe = (s ** 0.75) * (0.30 * ry) * (1.0 - 0.14 * math.exp(-((t - 0.5) / 0.14) ** 2))
        pts.append((u, vc - cy - lobe))
    for i in range(segs_per_lobe):
        t = i / segs_per_lobe
        v = vc - cy + 2.0 * cy * t
        s = math.sin(math.pi * t)
        lobe = (s ** 0.75) * (0.30 * rx) * (1.0 - 0.14 * math.exp(-((t - 0.5) / 0.14) ** 2))
        pts.append((uc + cx + lobe, v))
    for i in range(segs_per_lobe):
        t = i / segs_per_lobe
        u = uc + cx - 2.0 * cx * t
        s = math.sin(math.pi * t)
        lobe = (s ** 0.75) * (0.30 * ry) * (1.0 - 0.14 * math.exp(-((t - 0.5) / 0.14) ** 2))
        pts.append((u, vc + cy + lobe))
    for i in range(segs_per_lobe):
        t = i / segs_per_lobe
        v = vc + cy - 2.0 * cy * t
        s = math.sin(math.pi * t)
        lobe = (s ** 0.75) * (0.30 * rx) * (1.0 - 0.14 * math.exp(-((t - 0.5) / 0.14) ** 2))
        pts.append((uc - cx - lobe, v))
    return pts


def _rococo_cartouche_points(uc: float, vc: float, rx: float, ry: float, segs: int = 56) -> list[tuple[float, float]]:
    """Generate the grand Neo-Rococo lobed cartouche ceiling outline for Sala Historyczna (page_30.jpg)."""
    pts: list[tuple[float, float]] = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        mod = 1.0 + 0.08 * math.cos(4.0 * a) - 0.06 * math.cos(2.0 * a)
        if sa < -0.55 and abs(ca) < 0.35:
            mod *= 0.88
        pts.append((uc + rx * mod * ca, vc + ry * mod * sa))
    return pts


def _add_ceiling_rosette(bm, pf, uc: float, vc: float, z_ceil: float, r: float, mat_stucco: int, helpers: dict):
    """Multi-ring sculpted plaster ceiling rosette with radiating petal ribs."""
    add_cyl = helpers["add_cylinder_uv"]
    add_cyl(bm, pf, uc, vc, r, r * 0.94, z_ceil - 0.032, z_ceil - 0.002, mat_stucco, segs=20)
    add_cyl(bm, pf, uc, vc, r * 0.72, r * 0.66, z_ceil - 0.056, z_ceil - 0.028, mat_stucco, segs=18)
    add_cyl(bm, pf, uc, vc, r * 0.32, r * 0.24, z_ceil - 0.078, z_ceil - 0.050, mat_stucco, segs=14)
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0
        pu = uc + r * 0.52 * math.cos(a)
        pv = vc + r * 0.52 * math.sin(a)
        add_cyl(bm, pf, pu, pv, r * 0.14, r * 0.10, z_ceil - 0.058, z_ceil - 0.025, mat_stucco, segs=8)


def _add_perimeter_cornice(
    bm, pf, u0: float, v0: float, u1: float, v1: float, z_ceil: float, mat_stucco: int, helpers: dict, skip_south_span: tuple[float, float] | None = None
):
    """Multi-stepped plaster cove cornice around a rectangular room ceiling."""
    add_box = helpers["add_box_uv"]
    steps = [
        (0.18, 0.045),
        (0.12, 0.095),
        (0.06, 0.145),
    ]
    for depth, drop in steps:
        z_bot = z_ceil - drop
        z_top = z_ceil - (drop - 0.052)
        add_box(bm, pf, u0, v1 - depth, z_bot, u1, v1, z_top, mat_stucco, 2.0)
        add_box(bm, pf, u0, v0, z_bot, u0 + depth, v1, z_top, mat_stucco, 2.0)
        add_box(bm, pf, u1 - depth, v0, z_bot, u1, v1, z_top, mat_stucco, 2.0)
        if skip_south_span is None:
            add_box(bm, pf, u0, v0, z_bot, u1, v0 + depth, z_top, mat_stucco, 2.0)
        else:
            sa, sb = skip_south_span
            if sa > u0 + 0.05:
                add_box(bm, pf, u0, v0, z_bot, sa, v0 + depth, z_top, mat_stucco, 2.0)
            if u1 > sb + 0.05:
                add_box(bm, pf, sb, v0, z_bot, u1, v0 + depth, z_top, mat_stucco, 2.0)


def _add_ornate_chandelier(
    bm, pf, uc: float, vc: float, z_ceil: float, mat_brass: int, mat_lamp: int, mat_white: int, helpers: dict, radius: float = 0.46, arms: int = 6, drop: float = 0.78
):
    """Slender historic multi-arm brass chandelier with turned stem, true 3D tubular S-curved arms, bobeches & candles."""
    add_cyl = helpers["add_cylinder_uv"]
    z_hub = z_ceil - drop

    # Brass canopy, slender suspension rod, and multi-tiered turned baluster stem
    add_cyl(bm, pf, uc, vc, 0.11, 0.045, z_ceil - 0.08, z_ceil - 0.02, mat_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.012, 0.012, z_hub + 0.22, z_ceil - 0.07, mat_brass, 10)
    # Turned decorative baluster rings
    add_cyl(bm, pf, uc, vc, 0.018, 0.042, z_hub + 0.15, z_hub + 0.22, mat_brass, 12)
    add_cyl(bm, pf, uc, vc, 0.042, 0.022, z_hub + 0.08, z_hub + 0.15, mat_brass, 12)
    add_cyl(bm, pf, uc, vc, 0.078, 0.026, z_hub - 0.05, z_hub + 0.08, mat_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.052, 0.010, z_hub - 0.17, z_hub - 0.05, mat_brass, 12)

    # Smooth 6-segment tubular curved S-arms (radius 8mm — never chunky blocks!)
    arm_profile = [
        (0.06, -0.01),
        (0.24, -0.08),
        (0.48, -0.11),
        (0.72, -0.08),
        (0.90, -0.02),
        (1.00, 0.04),
    ]
    for i in range(arms):
        a = 2.0 * math.pi * i / arms
        ca, sa = math.cos(a), math.sin(a)
        pts = [(uc + radius * fr * ca, vc + radius * fr * sa, z_hub + dz) for fr, dz in arm_profile]
        for k in range(len(pts) - 1):
            _add_tube_segment(bm, pf, pts[k], pts[k + 1], 0.0085, 0.0075, mat_brass, segs=6)
        # Delicate upper scroll brace from mid-arm back to upper baluster
        p_mid = (uc + radius * 0.44 * ca, vc + radius * 0.44 * sa, z_hub - 0.09)
        p_arc = (uc + radius * 0.26 * ca, vc + radius * 0.26 * sa, z_hub + 0.06)
        p_top = (uc + 0.025 * ca, vc + 0.025 * sa, z_hub + 0.14)
        _add_tube_segment(bm, pf, p_mid, p_arc, 0.0055, 0.0050, mat_brass, segs=5)
        _add_tube_segment(bm, pf, p_arc, p_top, 0.0050, 0.0050, mat_brass, segs=5)

        ax, ay = uc + radius * ca, vc + radius * sa
        # Slender bobeche drip saucer + slim white candle sleeve + warm flame bulb
        add_cyl(bm, pf, ax, ay, 0.020, 0.052, z_hub + 0.025, z_hub + 0.052, mat_brass, 12)
        add_cyl(bm, pf, ax, ay, 0.013, 0.013, z_hub + 0.052, z_hub + 0.155, mat_white, 10)
        add_cyl(bm, pf, ax, ay, 0.017, 0.006, z_hub + 0.155, z_hub + 0.225, mat_lamp, 10)


def _add_pleated_curtain_panel(
    bm,
    pf,
    axis: str,
    c_base: float,
    inward_sign: float,
    s_edge_outer: float,
    s_edge_inner: float,
    z_bot: float,
    z_top: float,
    z_tie: float,
    mat_curt: int,
    n_waves: int = 14,
    n_z: int = 7,
):
    """Smoothly pleated sinusoidal draped curtain panel with graceful tie-back gathering."""
    uv_l = bm.loops.layers.uv.verify()
    panel_w = abs(s_edge_inner - s_edge_outer)
    s_dir = 1.0 if s_edge_inner > s_edge_outer else -1.0
    grid = []
    for iz in range(n_z + 1):
        fz = iz / n_z
        z = z_bot + fz * (z_top - z_bot)
        # Smooth hourglass pinch toward outer edge at z_tie (tie-back waist)
        dz_tie = (z - z_tie) / max(0.45, 0.42 * (z_top - z_bot))
        pinch = 0.36 * math.exp(-(dz_tie * dz_tie))
        cur_w = panel_w * (1.0 - pinch)
        # Gentle bottom hem flare outward into room
        flare = 0.025 * (1.0 - fz)
        row = []
        for iw in range(n_waves + 1):
            fw = iw / n_waves
            s = s_edge_outer + s_dir * fw * cur_w
            # 4.5 soft sinusoidal pleat folds across the curtain width
            wave = 0.026 * math.sin(fw * math.pi * 7.0) * (1.0 - 0.35 * pinch)
            c = c_base + inward_sign * (0.032 + flare + wave)
            pt = pf.pt(s, c, z) if axis == "u" else pf.pt(c, s, z)
            row.append(bm.verts.new(pt))
        grid.append(row)

    # Ensure outward-facing normals toward the room interior
    flip = (axis == "u" and ((inward_sign > 0 and s_dir > 0) or (inward_sign < 0 and s_dir < 0))) or (
        axis == "v" and ((inward_sign < 0 and s_dir > 0) or (inward_sign > 0 and s_dir < 0))
    )
    h_uv = (z_top - z_bot) / 1.2
    w_uv = panel_w / 1.2
    for iz in range(n_z):
        for iw in range(n_waves):
            quad = [grid[iz][iw], grid[iz][iw + 1], grid[iz + 1][iw + 1], grid[iz + 1][iw]]
            uvs = [
                (iw / n_waves * w_uv, iz / n_z * h_uv),
                ((iw + 1) / n_waves * w_uv, iz / n_z * h_uv),
                ((iw + 1) / n_waves * w_uv, (iz + 1) / n_z * h_uv),
                (iw / n_waves * w_uv, (iz + 1) / n_z * h_uv),
            ]
            if flip:
                quad.reverse()
                uvs.reverse()
            try:
                f = bm.faces.new(quad)
                f.material_index = mat_curt
                f.smooth = True
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_l].uv = uv
            except ValueError:
                pass


def _add_window_curtains(
    bm, pf, axis: str, wall_coord: float, inward_sign: float, s_center: float, win_w: float, z_fl: float, z_sill: float, z_top: float,
    mat_idx: dict, helpers: dict, with_radiator: bool = True
):
    """Softly pleated burgundy velvet curtains on brass rod with finials & tie-backs + sill board + ribbed radiator."""
    add_box = helpers["add_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]
    mat_brass = _m(mat_idx, "brass")
    mat_curt = _m(mat_idx, "curtain_fabric", "chair_red")
    mat_oak = _m(mat_idx, "oak_dark")
    mat_rad = _m(mat_idx, "steel_lab")

    rod_w = win_w + 0.62
    s0, s1 = s_center - rod_w * 0.5, s_center + rod_w * 0.5
    z_rod = z_top + 0.11
    c_rod = wall_coord + inward_sign * 0.11
    curt_w = 0.34
    z_tie = z_fl + 1.04

    if axis == "u":
        _add_tube_segment(bm, pf, (s0, c_rod, z_rod), (s1, c_rod, z_rod), 0.012, 0.012, mat_brass, segs=8)
        for sx in (s0 - 0.025, s1 + 0.025):
            add_cyl(bm, pf, sx, c_rod, 0.026, 0.026, z_rod - 0.024, z_rod + 0.024, mat_brass, 10)
        for sx in (s0 + 0.10, s1 - 0.10):
            add_box(bm, pf, sx - 0.012, min(wall_coord, c_rod), z_rod - 0.016, sx + 0.012, max(wall_coord, c_rod), z_rod + 0.016, mat_brass, 0.5)
        # Left & right softly pleated draped curtain panels + brass tie-backs
        _add_pleated_curtain_panel(bm, pf, "u", wall_coord + inward_sign * 0.07, inward_sign, s0 + 0.02, s0 + 0.02 + curt_w, z_fl + 0.03, z_rod - 0.01, z_tie, mat_curt)
        _add_pleated_curtain_panel(bm, pf, "u", wall_coord + inward_sign * 0.07, inward_sign, s1 - 0.02, s1 - 0.02 - curt_w, z_fl + 0.03, z_rod - 0.01, z_tie, mat_curt)
        for ta, tb in [(s0 + 0.01, s0 + 0.24), (s1 - 0.24, s1 - 0.01)]:
            add_box(bm, pf, ta, wall_coord + inward_sign * 0.07, z_tie - 0.018, tb, wall_coord + inward_sign * 0.135, z_tie + 0.018, mat_brass, 0.5)
        # Lengthwise-grained dark-oak window sill board
        _add_wood_box(bm, pf, s_center - win_w * 0.5 - 0.06, min(wall_coord, wall_coord + inward_sign * 0.08), z_sill - 0.038,
                      s_center + win_w * 0.5 + 0.06, max(wall_coord, wall_coord + inward_sign * 0.08), z_sill, mat_oak, 1.4, grain="u")
        if with_radiator and (z_sill - z_fl) >= 0.58:
            helpers["add_radiator"](bm, pf, "u", wall_coord + inward_sign * 0.09, s_center, z_fl, mat_rad, length=min(1.15, win_w * 0.78))
    else:
        _add_tube_segment(bm, pf, (c_rod, s0, z_rod), (c_rod, s1, z_rod), 0.012, 0.012, mat_brass, segs=8)
        for sy in (s0 - 0.025, s1 + 0.025):
            add_cyl(bm, pf, c_rod, sy, 0.026, 0.026, z_rod - 0.024, z_rod + 0.024, mat_brass, 10)
        _add_pleated_curtain_panel(bm, pf, "v", wall_coord + inward_sign * 0.07, inward_sign, s0 + 0.02, s0 + 0.02 + curt_w, z_fl + 0.03, z_rod - 0.01, z_tie, mat_curt)
        _add_pleated_curtain_panel(bm, pf, "v", wall_coord + inward_sign * 0.07, inward_sign, s1 - 0.02, s1 - 0.02 - curt_w, z_fl + 0.03, z_rod - 0.01, z_tie, mat_curt)
        _add_wood_box(bm, pf, min(wall_coord, wall_coord + inward_sign * 0.08), s_center - win_w * 0.5 - 0.06, z_sill - 0.038,
                      max(wall_coord, wall_coord + inward_sign * 0.08), s_center + win_w * 0.5 + 0.06, z_sill, mat_oak, 1.4, grain="v")
        if with_radiator and (z_sill - z_fl) >= 0.58:
            helpers["add_radiator"](bm, pf, "v", wall_coord + inward_sign * 0.09, s_center, z_fl, mat_rad, length=min(0.95, win_w * 0.78))


def _add_library_bookcase(
    bm, pf, axis: str, wall_coord: float, inward_sign: float, s0: float, s1: float, z_fl: float, height: float,
    mat_idx: dict, helpers: dict, depth: float = 0.38, n_bays: int = 2, seed: int = 1
):
    """Tall dark-oak floor-to-ceiling bookcase with lengthwise wood grain, crown molding & varied rows of books."""
    mat_oak = _m(mat_idx, "oak_dark")
    book_mats = [
        _m(mat_idx, "book_red"),
        _m(mat_idx, "book_blue"),
        _m(mat_idx, "book_green"),
        _m(mat_idx, "oak_honey"),
        _m(mat_idx, "book_red"),
        _m(mat_idx, "book_blue"),
    ]
    span = s1 - s0
    if span < 0.55:
        return

    horiz_grain = "u" if axis == "u" else "v"

    def box_oriented(sa, sb, d0, d1, za, zb, mat_i, tile=1.4, grain="auto"):
        p0 = wall_coord + inward_sign * d0
        p1 = wall_coord + inward_sign * d1
        xa, xb = min(p0, p1), max(p0, p1)
        if axis == "u":
            _add_wood_box(bm, pf, sa, xa, za, sb, xb, zb, mat_i, tile, grain=grain)
        else:
            _add_wood_box(bm, pf, xa, sa, za, xb, sb, zb, mat_i, tile, grain=grain)

    # 1. Back panel, plinth base, stepped 3-tier crown molding (horizontal lengthwise grain)
    box_oriented(s0, s1, 0.0, 0.025, z_fl, z_fl + height, mat_oak, 1.6, grain="z")
    box_oriented(s0 - 0.02, s1 + 0.02, 0.0, depth + 0.03, z_fl, z_fl + 0.14, mat_oak, 1.4, grain=horiz_grain)
    box_oriented(s0 - 0.02, s1 + 0.02, 0.0, depth + 0.02, z_fl + height - 0.12, z_fl + height - 0.06, mat_oak, 1.4, grain=horiz_grain)
    box_oriented(s0 - 0.04, s1 + 0.04, 0.0, depth + 0.05, z_fl + height - 0.06, z_fl + height, mat_oak, 1.4, grain=horiz_grain)
    box_oriented(s0 - 0.06, s1 + 0.06, 0.0, depth + 0.075, z_fl + height, z_fl + height + 0.05, mat_oak, 1.4, grain=horiz_grain)

    # 2. Vertical side cheeks & bay divider pilasters (vertical grain)
    bay_w = span / n_bays
    for bi in range(n_bays + 1):
        su = s0 + bi * bay_w
        thick = 0.045 if bi in (0, n_bays) else 0.040
        box_oriented(su - thick * 0.5, su + thick * 0.5, 0.02, depth, z_fl + 0.14, z_fl + height - 0.12, mat_oak, 1.4, grain="z")
        box_oriented(su - thick * 0.65, su + thick * 0.65, depth - 0.01, depth + 0.02, z_fl + 0.14, z_fl + height - 0.12, mat_oak, 1.2, grain="z")

    # 3. 6 horizontal shelves + varied rows of books
    n_shelves = 6
    usable_h = height - 0.30
    shelf_step = usable_h / n_shelves
    for si in range(n_shelves):
        zs = z_fl + 0.14 + si * shelf_step
        box_oriented(s0 + 0.02, s1 - 0.02, 0.025, depth - 0.01, zs, zs + 0.028, mat_oak, 1.4, grain=horiz_grain)
        z_book_base = zs + 0.028
        max_bh = shelf_step - 0.065
        for bi in range(n_bays):
            ba = s0 + bi * bay_w + 0.035
            bb = s0 + (bi + 1) * bay_w - 0.035
            cur = ba
            idx = seed * 37 + si * 19 + bi * 11
            while cur < bb - 0.05:
                idx += 1
                h_hash = (idx * 2654435761) & 0xFFFF
                if (h_hash % 13) == 0 and cur > ba + 0.12:
                    cur += 0.065
                    continue
                bw = 0.038 + (h_hash % 5) * 0.011
                if cur + bw > bb:
                    bw = bb - cur
                    if bw < 0.028:
                        break
                bh = max_bh * (0.68 + ((h_hash >> 4) % 7) * 0.048)
                bd = depth - 0.065 - ((h_hash >> 8) % 4) * 0.018
                bmat = book_mats[(h_hash >> 3) % len(book_mats)]
                box_oriented(cur, cur + bw - 0.004, 0.04, bd, z_book_base, z_book_base + bh, bmat, 0.8, grain="z")
                cur += bw


def _add_bankers_lamp(bm, pf, uc: float, vc: float, z_top: float, mat_idx: dict, helpers: dict):
    """Classic brass & emerald-green glass library banker's lamp."""
    add_box = helpers["add_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]
    mat_brass = _m(mat_idx, "brass")
    mat_shade = _m(mat_idx, "chair_green", "book_green")
    mat_lamp = _m(mat_idx, "lamp_warm")

    add_cyl(bm, pf, uc, vc, 0.082, 0.066, z_top, z_top + 0.026, mat_brass, 12)
    add_cyl(bm, pf, uc, vc, 0.012, 0.010, z_top + 0.026, z_top + 0.29, mat_brass, 10)
    add_box(bm, pf, uc - 0.11, vc - 0.052, z_top + 0.265, uc + 0.11, vc + 0.052, z_top + 0.335, mat_shade, 0.6)
    add_box(bm, pf, uc - 0.082, vc - 0.030, z_top + 0.242, uc + 0.082, vc + 0.030, z_top + 0.270, mat_lamp, 0.5)


def _add_library_chair(bm, pf, uc: float, vc: float, z_fl: float, facing: str, mat_idx: dict, helpers: dict, upholstered: bool = False):
    """Classic wooden library or historic salon chair with turned legs, lengthwise wood frame & beveled seat/back cushion."""
    add_cyl = helpers["add_cylinder_uv"]
    mat_oak = _m(mat_idx, "oak_dark")
    mat_seat = _m(mat_idx, "curtain_fabric", "chair_red") if upholstered else _m(mat_idx, "oak_honey")
    hw = 0.22
    hd = 0.21
    z_seat = z_fl + 0.45

    # 4 turned tapered oak legs + crossbar stretcher
    for sx in (-hw + 0.03, hw - 0.03):
        for sy in (-hd + 0.03, hd - 0.03):
            add_cyl(bm, pf, uc + sx, vc + sy, 0.015, 0.022, z_fl, z_seat - 0.02, mat_oak, 8)
    _add_wood_box(bm, pf, uc - hw + 0.03, vc - 0.012, z_fl + 0.16, uc + hw - 0.03, vc + 0.012, z_fl + 0.185, mat_oak, 1.0, grain="u")

    # Seat apron frame & gently stepped upholstered/wooden cushion
    _add_wood_box(bm, pf, uc - hw, vc - hd, z_seat - 0.035, uc + hw, vc + hd, z_seat + 0.008, mat_oak, 1.2, grain="u")
    _add_wood_box(bm, pf, uc - hw + 0.018, vc - hd + 0.018, z_seat + 0.008, uc + hw - 0.018, vc + hd - 0.018, z_seat + 0.038, mat_seat, 1.0)
    _add_wood_box(bm, pf, uc - hw + 0.035, vc - hd + 0.035, z_seat + 0.038, uc + hw - 0.035, vc + hd - 0.035, z_seat + 0.052, mat_seat, 1.0)

    z_back = z_fl + (0.94 if upholstered else 0.88)
    if facing in ("N", "S"):
        by = vc - hd + 0.025 if facing == "N" else vc + hd - 0.025
        for sx in (-hw + 0.028, hw - 0.028):
            add_cyl(bm, pf, uc + sx, by, 0.019, 0.017, z_seat, z_back, mat_oak, 8)
        _add_wood_box(bm, pf, uc - hw + 0.02, by - 0.018, z_back - 0.065, uc + hw - 0.02, by + 0.018, z_back, mat_oak, 1.0, grain="u")
        _add_wood_box(bm, pf, uc - hw + 0.048, by - 0.018, z_seat + 0.15, uc + hw - 0.048, by + 0.018, z_back - 0.075, mat_seat, 1.0)
    else:
        bx = uc - hw + 0.025 if facing == "E" else uc + hw - 0.025
        for sy in (-hd + 0.028, hd - 0.028):
            add_cyl(bm, pf, bx, vc + sy, 0.019, 0.017, z_seat, z_back, mat_oak, 8)
        _add_wood_box(bm, pf, bx - 0.018, vc - hd + 0.02, z_back - 0.065, bx + 0.018, vc + hd - 0.02, z_back, mat_oak, 1.0, grain="v")
        _add_wood_box(bm, pf, bx - 0.018, vc - hd + 0.048, z_seat + 0.15, bx + 0.018, vc + hd - 0.048, z_back - 0.075, mat_seat, 1.0)


def _add_reading_table(
    bm, pf, u0: float, v0: float, u1: float, v1: float, z_fl: float, mat_idx: dict, helpers: dict, lamp_offset_u: float = 0.0
):
    """Wooden library reading table with lengthwise-grained oak top, apron, turned legs, 4 chairs, banker's lamp & books."""
    add_cyl = helpers["add_cylinder_uv"]
    mat_oak = _m(mat_idx, "oak_dark")
    mat_top = _m(mat_idx, "oak_honey", "wood_desk")
    z_top = z_fl + 0.76
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)

    # Lengthwise-grained tabletop with subtle stepped rim + apron + turned legs
    _add_wood_box(bm, pf, u0, v0, z_top - 0.036, u1, v1, z_top, mat_top, 1.5, grain="u")
    _add_wood_box(bm, pf, u0 + 0.015, v0 + 0.015, z_top - 0.052, u1 - 0.015, v1 - 0.015, z_top - 0.036, mat_oak, 1.4, grain="u")
    _add_wood_box(bm, pf, u0 + 0.06, v0 + 0.06, z_top - 0.12, u1 - 0.06, v1 - 0.06, z_top - 0.052, mat_oak, 1.4, grain="u")
    for lx in (u0 + 0.09, u1 - 0.09):
        for ly in (v0 + 0.09, v1 - 0.09):
            add_cyl(bm, pf, lx, ly, 0.026, 0.036, z_fl, z_top - 0.052, mat_oak, 10)
    _add_wood_box(bm, pf, u0 + 0.09, vc - 0.022, z_fl + 0.18, u1 - 0.09, vc + 0.022, z_fl + 0.225, mat_oak, 1.4, grain="u")

    _add_bankers_lamp(bm, pf, uc + lamp_offset_u, vc, z_top, mat_idx, helpers)
    _add_wood_box(bm, pf, uc - 0.42, vc - 0.16, z_top, uc - 0.22, vc + 0.08, z_top + 0.034, _m(mat_idx, "book_red"), 0.8)
    _add_wood_box(bm, pf, uc - 0.40, vc - 0.14, z_top + 0.034, uc - 0.24, vc + 0.06, z_top + 0.064, _m(mat_idx, "book_blue"), 0.8)
    _add_wood_box(bm, pf, uc + 0.26, vc - 0.12, z_top, uc + 0.52, vc + 0.10, z_top + 0.022, _m(mat_idx, "plaster_cream"), 0.8)

    span_u = u1 - u0
    for cu in (u0 + span_u * 0.28, u0 + span_u * 0.72):
        _add_library_chair(bm, pf, cu, v0 - 0.20, z_fl, "N", mat_idx, helpers, upholstered=False)
        _add_library_chair(bm, pf, cu, v1 + 0.20, z_fl, "S", mat_idx, helpers, upholstered=False)


def _add_librarian_desk(bm, pf, u0: float, v0: float, u1: float, v1: float, z_fl: float, mat_idx: dict, helpers: dict):
    """Librarian's desk with lengthwise-grained oak, drawer pedestals, brass pulls, banker's lamp & chair."""
    add_box = helpers["add_box_uv"]
    mat_oak = _m(mat_idx, "oak_dark")
    mat_top = _m(mat_idx, "oak_honey", "wood_desk")
    mat_brass = _m(mat_idx, "brass")
    z_top = z_fl + 0.76
    uc = 0.5 * (u0 + u1)

    _add_wood_box(bm, pf, u0, v0, z_top - 0.042, u1, v1, z_top, mat_top, 1.4, grain="u")
    add_box(bm, pf, uc - 0.30, v0 + 0.12, z_top, uc + 0.30, v1 - 0.12, z_top + 0.008, _m(mat_idx, "chair_green"), 0.8)
    _add_wood_box(bm, pf, u0 + 0.04, v0 + 0.05, z_fl, u0 + 0.38, v1 - 0.05, z_top - 0.042, mat_oak, 1.4, grain="z")
    _add_wood_box(bm, pf, u1 - 0.38, v0 + 0.05, z_fl, u1 - 0.04, v1 - 0.05, z_top - 0.042, mat_oak, 1.4, grain="z")
    _add_wood_box(bm, pf, u0 + 0.38, v1 - 0.10, z_fl + 0.14, u1 - 0.38, v1 - 0.05, z_top - 0.042, mat_oak, 1.4, grain="u")
    for pu in (u0 + 0.21, u1 - 0.21):
        for dz in (0.18, 0.38, 0.56):
            add_box(bm, pf, pu - 0.045, v0 + 0.03, z_fl + dz, pu + 0.045, v0 + 0.05, z_fl + dz + 0.018, mat_brass, 0.5)
    _add_bankers_lamp(bm, pf, u0 + 0.24, v1 - 0.22, z_top, mat_idx, helpers)
    _add_wood_box(bm, pf, u1 - 0.36, v1 - 0.34, z_top, u1 - 0.08, v1 - 0.12, z_top + 0.18, mat_oak, 1.0, grain="u")
    add_box(bm, pf, u1 - 0.30, v1 - 0.12, z_top + 0.07, u1 - 0.14, v1 - 0.10, z_top + 0.11, mat_brass, 0.5)
    _add_library_chair(bm, pf, uc, v0 - 0.22, z_fl, "N", mat_idx, helpers, upholstered=True)


def _add_dado_paneling(
    bm, pf, axis: str, wall_coord: float, inward_sign: float, s0: float, s1: float, z_fl: float, height: float,
    mat_idx: dict, helpers: dict
):
    """Carved dark-oak wood dado paneling (boazeria) with lengthwise wood grain on rails & vertical stiles."""
    mat_oak = _m(mat_idx, "oak_dark")
    span = s1 - s0
    if span < 0.35:
        return
    horiz_grain = "u" if axis == "u" else "v"

    def box_p(sa, sb, d0, d1, za, zb, tile=1.5, grain="auto"):
        p0 = wall_coord + inward_sign * d0
        p1 = wall_coord + inward_sign * d1
        xa, xb = min(p0, p1), max(p0, p1)
        if axis == "u":
            _add_wood_box(bm, pf, sa, xa, za, sb, xb, zb, mat_oak, tile, grain=grain)
        else:
            _add_wood_box(bm, pf, xa, sa, za, xb, sb, zb, mat_oak, tile, grain=grain)

    box_p(s0, s1, 0.0, 0.024, z_fl, z_fl + height, 1.6, grain="z")
    box_p(s0, s1, 0.0, 0.052, z_fl, z_fl + 0.15, 1.5, grain=horiz_grain)
    box_p(s0, s1, 0.0, 0.048, z_fl + height - 0.09, z_fl + height - 0.03, 1.5, grain=horiz_grain)
    box_p(s0 - 0.01, s1 + 0.01, 0.0, 0.072, z_fl + height - 0.03, z_fl + height + 0.02, 1.5, grain=horiz_grain)

    n_panels = max(1, int(round(span / 0.85)))
    pw = span / n_panels
    for i in range(n_panels):
        pa = s0 + i * pw
        pb = pa + pw
        box_p(pa, pa + 0.062, 0.024, 0.046, z_fl + 0.15, z_fl + height - 0.09, 1.4, grain="z")
        box_p(pb - 0.062, pb, 0.024, 0.046, z_fl + 0.15, z_fl + height - 0.09, 1.4, grain="z")
        if pw >= 0.40:
            box_p(pa + 0.10, pb - 0.10, 0.024, 0.036, z_fl + 0.22, z_fl + height - 0.16, 1.4, grain="z")


def _add_framed_artwork(
    bm, pf, axis: str, wall_coord: float, inward_sign: float, s0: float, s1: float, z0: float, z1: float,
    mat_art: int, mat_idx: dict, helpers: dict, with_light: bool = True
):
    """Richly framed historical artwork with lengthwise-grained dark-oak rails, gilt brass fillet & picture light."""
    add_box = helpers["add_box_uv"]
    add_quad = helpers["add_quad_fit"]
    mat_oak = _m(mat_idx, "oak_dark")
    mat_brass = _m(mat_idx, "brass")
    mat_lamp = _m(mat_idx, "lamp_warm")

    fw = 0.068
    c_back = wall_coord
    c_frame = wall_coord + inward_sign * 0.052
    c_art = wall_coord + inward_sign * 0.034
    ca, cb = min(c_back, c_frame), max(c_back, c_frame)
    sc = 0.5 * (s0 + s1)

    if axis == "u":
        _add_wood_box(bm, pf, s0 - fw, ca, z0 - fw, s1 + fw, cb, z0, mat_oak, 1.4, grain="u")
        _add_wood_box(bm, pf, s0 - fw, ca, z1, s1 + fw, cb, z1 + fw, mat_oak, 1.4, grain="u")
        _add_wood_box(bm, pf, s0 - fw, ca, z0, s0, cb, z1, mat_oak, 1.4, grain="z")
        _add_wood_box(bm, pf, s1, ca, z0, s1 + fw, cb, z1, mat_oak, 1.4, grain="z")
        add_box(bm, pf, s0, min(c_art, c_frame), z0, s1, max(c_art, c_frame), z0 + 0.015, mat_brass, 0.6)
        add_box(bm, pf, s0, min(c_art, c_frame), z1 - 0.015, s1, max(c_art, c_frame), z1, mat_brass, 0.6)
        if inward_sign < 0:
            add_quad(bm, pf, (s0, c_art, z0), (s1, c_art, z0), (s1, c_art, z1), (s0, c_art, z1), mat_art)
        else:
            add_quad(bm, pf, (s1, c_art, z0), (s0, c_art, z0), (s0, c_art, z1), (s1, c_art, z1), mat_art)
        if with_light:
            c_lt = wall_coord + inward_sign * 0.15
            add_box(bm, pf, sc - 0.22, min(c_frame, c_lt), z1 + fw + 0.02, sc + 0.22, max(c_frame, c_lt), z1 + fw + 0.050, mat_brass, 0.5)
            add_box(bm, pf, sc - 0.18, c_lt - 0.012, z1 + fw + 0.005, sc + 0.18, c_lt + 0.012, z1 + fw + 0.022, mat_lamp, 0.5)
    else:
        _add_wood_box(bm, pf, ca, s0 - fw, z0 - fw, cb, s1 + fw, z0, mat_oak, 1.4, grain="v")
        _add_wood_box(bm, pf, ca, s0 - fw, z1, cb, s1 + fw, z1 + fw, mat_oak, 1.4, grain="v")
        _add_wood_box(bm, pf, ca, s0 - fw, z0, cb, s0, z1, mat_oak, 1.4, grain="z")
        _add_wood_box(bm, pf, ca, s1, z0, cb, s1 + fw, z1, mat_oak, 1.4, grain="z")
        add_box(bm, pf, min(c_art, c_frame), s0, z0, max(c_art, c_frame), s1, z0 + 0.015, mat_brass, 0.6)
        add_box(bm, pf, min(c_art, c_frame), s0, z1 - 0.015, max(c_art, c_frame), s1, z1, mat_brass, 0.6)
        if inward_sign > 0:
            add_quad(bm, pf, (c_art, s0, z0), (c_art, s1, z0), (c_art, s1, z1), (c_art, s0, z1), mat_art)
        else:
            add_quad(bm, pf, (c_art, s1, z0), (c_art, s0, z0), (c_art, s0, z1), (c_art, s1, z1), mat_art)
        if with_light:
            c_lt = wall_coord + inward_sign * 0.15
            add_box(bm, pf, min(c_frame, c_lt), sc - 0.22, z1 + fw + 0.02, max(c_frame, c_lt), sc + 0.22, z1 + fw + 0.050, mat_brass, 0.5)
            add_box(bm, pf, c_lt - 0.012, sc - 0.18, z1 + fw + 0.005, c_lt + 0.012, sc + 0.18, z1 + fw + 0.022, mat_lamp, 0.5)


def _add_museum_vitrine(
    bm, pf, u0: float, v0: float, u1: float, v1: float, z_fl: float, mat_idx: dict, helpers: dict, variant: int = 0
):
    """Transparent glass-top museum display vitrine with lengthwise-grained oak base, slim brass corner frames,
    warm internal LED showcase strip, single-pane glass panels, and clearly visible miniature historic artifacts."""
    add_box = helpers["add_box_uv"]
    add_quad = helpers["add_quad_fit"]
    add_cyl = helpers["add_cylinder_uv"]
    mat_oak = _m(mat_idx, "oak_dark")
    mat_oak_h = _m(mat_idx, "oak_honey")
    mat_brass = _m(mat_idx, "brass")
    mat_lamp = _m(mat_idx, "lamp_warm")
    # Prefer crystal-clear vitrine glass if available, falling back to single-pane glass_window
    mat_glass = _m(mat_idx, "glass_vitrine", "glass_window")
    mat_velvet = _m(mat_idx, "plaster_cream") if (variant % 2 == 0) else _m(mat_idx, "curtain_fabric", "chair_red")

    z_deck = z_fl + 0.84
    z_hood = z_fl + 1.32
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)

    # 1. Carved lengthwise-grained dark-oak cabinet base with molded plinth & recessed frame panels
    _add_wood_box(bm, pf, u0 - 0.03, v0 - 0.03, z_fl, u1 + 0.03, v1 + 0.03, z_fl + 0.10, mat_oak, 1.4, grain="u")
    _add_wood_box(bm, pf, u0, v0, z_fl + 0.10, u1, v1, z_deck - 0.045, mat_oak, 1.5, grain="u")
    for vy in (v0 - 0.010, v1 + 0.010):
        _add_wood_box(bm, pf, u0 + 0.10, vy - 0.008, z_fl + 0.20, uc - 0.06, vy + 0.008, z_deck - 0.13, mat_oak, 1.4, grain="u")
        _add_wood_box(bm, pf, uc + 0.06, vy - 0.008, z_fl + 0.20, u1 - 0.10, vy + 0.008, z_deck - 0.13, mat_oak, 1.4, grain="u")
    # Stepped upper cabinet cap molding (clean lengthwise grain, no distorted bevels)
    _add_wood_box(bm, pf, u0 - 0.035, v0 - 0.035, z_deck - 0.045, u1 + 0.035, v1 + 0.035, z_deck, mat_oak, 1.4, grain="u")

    # 2. Velvet display deck + richly sculpted miniature historical artifacts inside
    add_box(bm, pf, u0 + 0.04, v0 + 0.04, z_deck, u1 - 0.04, v1 - 0.04, z_deck + 0.035, mat_velvet, 1.0)
    za = z_deck + 0.035

    # Artifact A (left): Open antique illuminated chronicle on a raised oak reading cradle
    _add_wood_box(bm, pf, u0 + 0.18, vc - 0.18, za, u0 + 0.58, vc + 0.18, za + 0.055, mat_oak, 1.0, grain="u")
    _add_wood_box(bm, pf, u0 + 0.20, vc - 0.16, za + 0.055, u0 + 0.56, vc + 0.16, za + 0.085, _m(mat_idx, "book_red"), 0.8)
    _add_wood_box(bm, pf, u0 + 0.22, vc - 0.14, za + 0.085, u0 + 0.37, vc + 0.14, za + 0.115, _m(mat_idx, "plaster_cream"), 0.8)
    _add_wood_box(bm, pf, u0 + 0.39, vc - 0.14, za + 0.085, u0 + 0.54, vc + 0.14, za + 0.115, _m(mat_idx, "plaster_cream"), 0.8)

    # Artifact B (center): Historic brass armillary globe OR glazed ceramic/brass vessel
    if variant % 2 == 0:
        # Turned brass pedestal + miniature globe + meridian ring
        add_cyl(bm, pf, uc, vc, 0.075, 0.025, za, za + 0.07, mat_brass, 12)
        add_cyl(bm, pf, uc, vc, 0.016, 0.016, za + 0.07, za + 0.13, mat_brass, 8)
        # Octagonal/faceted historic globe sphere (warm ivory/parchment & brass equator)
        add_cyl(bm, pf, uc, vc, 0.045, 0.110, za + 0.12, za + 0.20, _m(mat_idx, "oak_honey"), 14)
        add_cyl(bm, pf, uc, vc, 0.110, 0.110, za + 0.20, za + 0.25, _m(mat_idx, "oak_honey"), 14)
        add_cyl(bm, pf, uc, vc, 0.110, 0.045, za + 0.25, za + 0.33, _m(mat_idx, "oak_honey"), 14)
        add_cyl(bm, pf, uc, vc, 0.122, 0.122, za + 0.215, za + 0.235, mat_brass, 14)
    else:
        # Turned historic ceramic/brass chalice + sculpted sandstone architectural fragment
        add_cyl(bm, pf, uc - 0.10, vc, 0.068, 0.032, za, za + 0.08, mat_brass, 12)
        add_cyl(bm, pf, uc - 0.10, vc, 0.032, 0.095, za + 0.08, za + 0.20, _m(mat_idx, "tile_stove_green", "book_green"), 14)
        add_cyl(bm, pf, uc - 0.10, vc, 0.095, 0.055, za + 0.20, za + 0.29, _m(mat_idx, "tile_stove_green", "book_green"), 14)
        add_cyl(bm, pf, uc - 0.10, vc, 0.055, 0.072, za + 0.29, za + 0.32, mat_brass, 12)
        add_box(bm, pf, uc + 0.04, vc - 0.12, za, uc + 0.26, vc + 0.12, za + 0.18, _m(mat_idx, "sandstone"), 0.8)

    # Artifact C (right): Rolled archival parchment scrolls + bound green/blue ledger
    _add_tube_segment(bm, pf, (u1 - 0.48, vc - 0.14, za + 0.035), (u1 - 0.22, vc - 0.02, za + 0.035), 0.028, 0.028, _m(mat_idx, "plaster_cream"), segs=10)
    _add_tube_segment(bm, pf, (u1 - 0.38, vc - 0.10, za + 0.035), (u1 - 0.32, vc - 0.07, za + 0.035), 0.031, 0.031, _m(mat_idx, "book_red"), segs=10)
    _add_wood_box(bm, pf, u1 - 0.46, vc + 0.04, za, u1 - 0.18, vc + 0.22, za + 0.055, _m(mat_idx, "book_blue"), 0.8)
    _add_wood_box(bm, pf, u1 - 0.44, vc + 0.06, za + 0.055, u1 - 0.20, vc + 0.20, za + 0.095, mat_oak_h, 0.8)

    # 3. Slim brass corner frame mullions + warm internal showcase LED bar
    for bx in (u0 + 0.008, u1 - 0.008):
        for by in (v0 + 0.008, v1 - 0.008):
            add_box(bm, pf, bx - 0.009, by - 0.009, z_deck, bx + 0.009, by + 0.009, z_hood, mat_brass, 0.5)
    # Slim top brass perimeter rim
    add_box(bm, pf, u0, v0, z_hood - 0.015, u1, v0 + 0.018, z_hood + 0.004, mat_brass, 0.5)
    add_box(bm, pf, u0, v1 - 0.018, z_hood - 0.015, u1, v1, z_hood + 0.004, mat_brass, 0.5)
    add_box(bm, pf, u0, v0, z_hood - 0.015, u0 + 0.018, v1, z_hood + 0.004, mat_brass, 0.5)
    add_box(bm, pf, u1 - 0.018, v0, z_hood - 0.015, u1, v1, z_hood + 0.004, mat_brass, 0.5)
    # Subtle warm museum showcase light strip tucked along top underside
    add_box(bm, pf, u0 + 0.14, vc - 0.012, z_hood - 0.022, u1 - 0.14, vc + 0.012, z_hood - 0.012, mat_lamp, 0.5)

    # 4. Single-pane transparent glass panels (1 outward quad per side — zero double-wall dark absorption!)
    # Only use full 5 single-face quads when clear glass_vitrine is present; if falling back to darker exterior
    # glass_window, keep the glass lid on top + crystal-open sides between slim brass posts so artifacts stay 100% visible!
    if "glass_vitrine" in mat_idx:
        # South (-v), North (+v), West (-u), East (+u), Top (+z) — single thin quad each
        add_quad(bm, pf, (u0 + 0.014, v0 + 0.008, z_deck + 0.01), (u1 - 0.014, v0 + 0.008, z_deck + 0.01),
                 (u1 - 0.014, v0 + 0.008, z_hood - 0.015), (u0 + 0.014, v0 + 0.008, z_hood - 0.015), mat_glass)
        add_quad(bm, pf, (u1 - 0.014, v1 - 0.008, z_deck + 0.01), (u0 + 0.014, v1 - 0.008, z_deck + 0.01),
                 (u0 + 0.014, v1 - 0.008, z_hood - 0.015), (u1 - 0.014, v1 - 0.008, z_hood - 0.015), mat_glass)
        add_quad(bm, pf, (u0 + 0.008, v1 - 0.014, z_deck + 0.01), (u0 + 0.008, v0 + 0.014, z_deck + 0.01),
                 (u0 + 0.008, v0 + 0.014, z_hood - 0.015), (u0 + 0.008, v1 - 0.014, z_hood - 0.015), mat_glass)
        add_quad(bm, pf, (u1 - 0.008, v0 + 0.014, z_deck + 0.01), (u1 - 0.008, v1 - 0.014, z_deck + 0.01),
                 (u1 - 0.008, v1 - 0.014, z_hood - 0.015), (u1 - 0.008, v0 + 0.014, z_hood - 0.015), mat_glass)
    # Single-pane reflective glass top cover (always present)
    add_quad(bm, pf, (u0 + 0.014, v0 + 0.014, z_hood - 0.004), (u1 - 0.014, v0 + 0.014, z_hood - 0.004),
             (u1 - 0.014, v1 - 0.014, z_hood - 0.004), (u0 + 0.014, v1 - 0.014, z_hood - 0.004), mat_glass)


def _add_baroque_pseudofireplace(bm, pf, u_wall: float, v0: float, v1: float, z_fl: float, mat_idx: dict, helpers: dict):
    """Marbled Baroque pseudo-fireplace on solid east wall of Sala Historyczna (clear of door F1-073!)."""
    add_box = helpers["add_box_uv"]
    add_bev = helpers["add_beveled_box_uv"]
    add_quad = helpers["add_quad_fit"]
    add_cyl = helpers["add_cylinder_uv"]
    mat_marble = _m(mat_idx, "marble_white")
    mat_fp = _m(mat_idx, "fireplace_historyczna")
    mat_oak = _m(mat_idx, "oak_dark")
    mat_brass = _m(mat_idx, "brass")
    mat_glass = _m(mat_idx, "glass_window")
    mat_lamp = _m(mat_idx, "lamp_warm")

    add_box(bm, pf, u_wall - 0.68, v0 - 0.10, z_fl, u_wall, v1 + 0.10, z_fl + 0.08, mat_marble, 1.2)
    add_box(bm, pf, u_wall - 0.52, v0, z_fl + 0.08, u_wall, v1, z_fl + 1.52, mat_marble, 1.2)
    add_box(bm, pf, u_wall - 0.58, v0 - 0.04, z_fl + 0.08, u_wall - 0.44, v0 + 0.18, z_fl + 1.52, mat_marble, 1.0)
    add_box(bm, pf, u_wall - 0.58, v1 - 0.18, z_fl + 0.08, u_wall - 0.44, v1 + 0.04, z_fl + 1.52, mat_marble, 1.0)
    add_quad(
        bm, pf,
        (u_wall - 0.535, v0 + 0.18, z_fl + 0.10),
        (u_wall - 0.535, v1 - 0.18, z_fl + 0.10),
        (u_wall - 0.535, v1 - 0.18, z_fl + 1.48),
        (u_wall - 0.535, v0 + 0.18, z_fl + 1.48),
        mat_fp,
    )
    add_bev(bm, pf, u_wall - 0.66, v0 - 0.10, z_fl + 1.52, u_wall, v1 + 0.10, z_fl + 1.66, inset=0.025, mat_idx=mat_marble, uv_tile=1.0)
    # Lengthwise-grained overmantel mirror frame
    _add_wood_box(bm, pf, u_wall - 0.10, v0 + 0.12, z_fl + 1.72, u_wall, v1 - 0.12, z_fl + 1.80, mat_oak, 1.2, grain="v")
    _add_wood_box(bm, pf, u_wall - 0.10, v0 + 0.12, z_fl + 2.78, u_wall, v1 - 0.12, z_fl + 2.86, mat_oak, 1.2, grain="v")
    _add_wood_box(bm, pf, u_wall - 0.10, v0 + 0.12, z_fl + 1.80, u_wall, v0 + 0.20, z_fl + 2.78, mat_oak, 1.2, grain="z")
    _add_wood_box(bm, pf, u_wall - 0.10, v1 - 0.20, z_fl + 1.80, u_wall, v1 - 0.12, z_fl + 2.78, mat_oak, 1.2, grain="z")
    add_box(bm, pf, u_wall - 0.11, v0 + 0.20, z_fl + 1.80, u_wall - 0.08, v1 - 0.20, z_fl + 2.78, mat_glass, 1.2)
    for cv in (v0 + 0.24, v1 - 0.24):
        add_cyl(bm, pf, u_wall - 0.34, cv, 0.062, 0.022, z_fl + 1.66, z_fl + 1.88, mat_brass, 12)
        add_cyl(bm, pf, u_wall - 0.34, cv, 0.016, 0.008, z_fl + 1.88, z_fl + 1.98, mat_lamp, 8)


def _add_presentation_podium(bm, pf, uc: float, vc: float, z_fl: float, mat_idx: dict, helpers: dict):
    """Carved lengthwise-grained dark-oak speaker's podium/lectern facing south toward the center of Sala Historyczna."""
    add_box = helpers["add_box_uv"]
    mat_oak = _m(mat_idx, "oak_dark")
    mat_brass = _m(mat_idx, "brass")

    _add_wood_box(bm, pf, uc - 0.34, vc - 0.26, z_fl, uc + 0.34, vc + 0.26, z_fl + 0.10, mat_oak, 1.4, grain="u")
    _add_wood_box(bm, pf, uc - 0.26, vc - 0.20, z_fl + 0.10, uc + 0.26, vc + 0.20, z_fl + 1.08, mat_oak, 1.4, grain="z")
    add_box(bm, pf, uc - 0.14, vc - 0.215, z_fl + 0.78, uc + 0.14, vc - 0.20, z_fl + 0.96, mat_brass, 0.6)
    _add_wood_box(bm, pf, uc - 0.34, vc - 0.26, z_fl + 1.08, uc + 0.34, vc + 0.26, z_fl + 1.13, mat_oak, 1.4, grain="u")
    _add_wood_box(bm, pf, uc - 0.36, vc - 0.28, z_fl + 1.13, uc + 0.36, vc + 0.28, z_fl + 1.18, mat_oak, 1.4, grain="u")
    add_box(bm, pf, uc - 0.32, vc - 0.26, z_fl + 1.18, uc + 0.32, vc - 0.23, z_fl + 1.21, mat_brass, 0.5)
    _add_wood_box(bm, pf, uc - 0.20, vc - 0.18, z_fl + 1.18, uc + 0.20, vc + 0.12, z_fl + 1.22, _m(mat_idx, "book_red"), 0.8)
    _add_wood_box(bm, pf, uc - 0.18, vc - 0.16, z_fl + 1.22, uc + 0.18, vc + 0.10, z_fl + 1.235, _m(mat_idx, "plaster_cream"), 0.8)


def _build_library_bibl(bm, pf, z_g: float, z_ceil_0: float, mat_idx: dict, helpers: dict):
    """Build School Library (BIBL — 'Sufit z Czteroliściem', u=41.42..50.70, v=0.96..4.88, Floor 0)."""
    mat_white = _m(mat_idx, "plaster_white")
    mat_oak = _m(mat_idx, "oak_dark")
    mat_brass = _m(mat_idx, "brass")
    mat_lamp = _m(mat_idx, "lamp_warm")

    # 1. AUTHENTIC QUATREFOIL ('CZTEROLIŚĆ') STUCCO CEILING + PERIMETER COVE CORNICE
    _add_perimeter_cornice(bm, pf, 41.48, 1.04, 50.18, 4.82, z_ceil_0, mat_white, helpers)
    rect_frame = [(41.84, 1.40), (49.82, 1.40), (49.82, 4.46), (41.84, 4.46)]
    _add_molded_ceiling_rib(bm, pf, rect_frame, z_ceil_0, half_w=0.055, drop=0.065, mat_i=mat_white, closed=True)
    _add_molded_ceiling_rib(bm, pf, [(45.83, 1.40), (45.83, 4.46)], z_ceil_0, half_w=0.050, drop=0.060, mat_i=mat_white, closed=False)

    for q_u in (43.82, 47.84):
        outer_q = _quatrefoil_points(q_u, 2.93, rx=1.62, ry=1.28, segs_per_lobe=12)
        inner_q = _quatrefoil_points(q_u, 2.93, rx=1.44, ry=1.12, segs_per_lobe=12)
        _add_molded_ceiling_rib(bm, pf, outer_q, z_ceil_0, half_w=0.052, drop=0.072, mat_i=mat_white, closed=True)
        _add_molded_ceiling_rib(bm, pf, inner_q, z_ceil_0, half_w=0.032, drop=0.052, mat_i=mat_white, closed=True)
        _add_ceiling_rosette(bm, pf, q_u, 2.93, z_ceil_0, r=0.38, mat_stucco=mat_white, helpers=helpers)
        _add_ornate_chandelier(bm, pf, q_u, 2.93, z_ceil_0 - 0.05, mat_brass, mat_lamp, mat_white, helpers, radius=0.42, arms=6, drop=0.70)

    # 2. PERIMETER DARK-OAK BASEBOARD (lengthwise grain, skipping doors F0-011, F0-018, F0-017)
    for sa, sb in [(41.50, 43.48), (44.85, 48.45), (49.70, 50.18)]:
        _add_wood_box(bm, pf, sa, 4.80, z_g, sb, 4.86, z_g + 0.15, mat_oak, 1.5, grain="u")
    _add_wood_box(bm, pf, 41.50, 1.02, z_g, 50.62, 1.07, z_g + 0.15, mat_oak, 1.5, grain="u")
    _add_wood_box(bm, pf, 41.46, 2.60, z_g, 41.51, 4.82, z_g + 0.15, mat_oak, 1.5, grain="v")
    _add_wood_box(bm, pf, 50.18, 2.60, z_g, 50.23, 4.72, z_g + 0.15, mat_oak, 1.5, grain="v")

    # 3. TALL DARK-OAK FLOOR-TO-CEILING BOOKCASES WITH CROWN MOLDINGS & VARIED BOOKS
    bc_h = 2.62
    _add_library_bookcase(bm, pf, "u", 4.86, -1.0, 45.05, 48.25, z_g, bc_h, mat_idx, helpers, depth=0.38, n_bays=3, seed=1)
    _add_library_bookcase(bm, pf, "u", 4.86, -1.0, 41.62, 43.32, z_g, bc_h, mat_idx, helpers, depth=0.38, n_bays=2, seed=2)
    _add_library_bookcase(bm, pf, "v", 41.48, 1.0, 2.75, 4.38, z_g, bc_h, mat_idx, helpers, depth=0.36, n_bays=2, seed=3)
    _add_library_bookcase(bm, pf, "v", 50.22, -1.0, 2.72, 4.62, z_g, bc_h, mat_idx, helpers, depth=0.36, n_bays=2, seed=4)
    _add_library_bookcase(bm, pf, "u", 1.04, 1.0, 45.12, 47.16, z_g, bc_h, mat_idx, helpers, depth=0.36, n_bays=2, seed=5)

    # 4. WOODEN READING TABLES WITH CHAIRS & BANKER'S LAMPS
    _add_reading_table(bm, pf, 42.95, 2.38, 44.80, 3.24, z_g, mat_idx, helpers, lamp_offset_u=0.05)
    _add_reading_table(bm, pf, 45.55, 2.38, 47.25, 3.24, z_g, mat_idx, helpers, lamp_offset_u=-0.05)

    # 5. LIBRARIAN'S DESK (SE corner, clear of window F0-042, spawn_uv, and door F0-017)
    _add_librarian_desk(bm, pf, 49.38, 1.52, 50.48, 2.26, z_g, mat_idx, helpers)

    # 6. SOFTLY PLEATED WINDOW CURTAINS & CAST-IRON RADIATORS
    _add_window_curtains(bm, pf, "u", 1.04, 1.0, 43.92, 1.32, z_g, 0.95, 2.70, mat_idx, helpers, with_radiator=True)
    _add_window_curtains(bm, pf, "u", 1.00, 1.0, 48.43, 1.54, z_g, 0.95, 2.70, mat_idx, helpers, with_radiator=True)


def _build_historical_hall_hist(bm, pf, z_f1: float, z_ceil_1: float, mat_idx: dict, helpers: dict):
    """Build Historical Hall (HIST — 'Sala Historyczna', u=13.32..26.06, v=-1.19..5.82, Floor 1)."""
    add_quad = helpers["add_quad_fit"]
    add_cyl = helpers["add_cylinder_uv"]
    mat_white = _m(mat_idx, "plaster_white")
    mat_stucco_tex = _m(mat_idx, "stucco_rococo_ceiling")
    mat_brass = _m(mat_idx, "brass")
    mat_lamp = _m(mat_idx, "lamp_warm")

    # 1. ORNATE NEO-ROCOCO STUCCO CEILING & PERIMETER CORNICE
    _add_perimeter_cornice(bm, pf, 13.48, 1.15, 25.84, 5.56, z_ceil_1, mat_white, helpers, skip_south_span=(18.38, 21.62))
    _add_perimeter_cornice(bm, pf, 18.42, -1.12, 21.58, 1.18, z_ceil_1, mat_white, helpers)

    add_quad(bm, pf, (13.68, 1.35, z_ceil_1 - 0.015), (13.68, 5.36, z_ceil_1 - 0.015),
             (25.64, 5.36, z_ceil_1 - 0.015), (25.64, 1.35, z_ceil_1 - 0.015), mat_stucco_tex)
    add_quad(bm, pf, (18.60, -0.96, z_ceil_1 - 0.015), (18.60, 1.35, z_ceil_1 - 0.015),
             (21.40, 1.35, z_ceil_1 - 0.015), (21.40, -0.96, z_ceil_1 - 0.015), mat_stucco_tex)

    outer_cart = _rococo_cartouche_points(19.66, 3.40, rx=4.75, ry=1.62, segs=56)
    inner_cart = _rococo_cartouche_points(19.66, 3.40, rx=4.48, ry=1.40, segs=56)
    _add_molded_ceiling_rib(bm, pf, outer_cart, z_ceil_1, half_w=0.068, drop=0.088, mat_i=mat_white, closed=True)
    _add_molded_ceiling_rib(bm, pf, inner_cart, z_ceil_1, half_w=0.038, drop=0.060, mat_i=mat_white, closed=True)

    erker_lobe = _rococo_cartouche_points(20.00, 0.08, rx=1.08, ry=0.88, segs=32)
    _add_molded_ceiling_rib(bm, pf, erker_lobe, z_ceil_1, half_w=0.050, drop=0.072, mat_i=mat_white, closed=True)

    # Sculpted rosettes + 3 slender 8-arm brass chandeliers in salon + 1 slender 4-arm chandelier in erker bay
    for chu in (16.40, 19.70, 23.00):
        _add_ceiling_rosette(bm, pf, chu, 3.40, z_ceil_1, r=0.44, mat_stucco=mat_white, helpers=helpers)
        _add_ornate_chandelier(bm, pf, chu, 3.40, z_ceil_1 - 0.05, mat_brass, mat_lamp, mat_white, helpers, radius=0.48, arms=8, drop=0.84)
    _add_ceiling_rosette(bm, pf, 20.00, 0.08, z_ceil_1, r=0.30, mat_stucco=mat_white, helpers=helpers)
    _add_ornate_chandelier(bm, pf, 20.00, 0.08, z_ceil_1 - 0.05, mat_brass, mat_lamp, mat_white, helpers, radius=0.32, arms=4, drop=0.68)

    # 2. LENGTHWISE-GRAINED WOOD DADO PANELING (BOAZERIA, h=1.22m) ON ALL SOLID WALL SEGMENTS
    dado_h = 1.22
    _add_dado_paneling(bm, pf, "u", 5.56, -1.0, 13.52, 14.32, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "u", 5.56, -1.0, 15.96, 23.94, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "u", 5.56, -1.0, 25.52, 25.84, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "v", 13.48, 1.0, 3.48, 5.56, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "v", 13.48, 1.0, 1.22, 1.88, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "v", 25.86, -1.0, 3.32, 5.52, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "v", 25.86, -1.0, 1.18, 1.82, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "u", 1.15, 1.0, 13.55, 14.62, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "u", 1.12, 1.0, 16.48, 18.25, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "u", 1.12, 1.0, 21.75, 23.80, z_f1, dado_h, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "u", -1.14, 1.0, 18.85, 21.18, z_f1, 0.74, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "v", 18.42, 1.0, -0.52, 0.65, z_f1, 0.74, mat_idx, helpers)
    _add_dado_paneling(bm, pf, "v", 21.58, -1.0, -0.52, 0.65, z_f1, 0.74, mat_idx, helpers)

    # 3. MARBLED BAROQUE PSEUDO-FIREPLACE ON SOLID EAST WALL (clear of door F1-073!)
    _add_baroque_pseudofireplace(bm, pf, 25.84, 3.55, 5.20, z_f1, mat_idx, helpers)

    # 4. FRAMED HISTORICAL PORTRAIT GALLERY & ARCHIVAL MAPS (real historic art — zero MS-Paint stick-figure kings!)
    mat_gal = _m(mat_idx, "portraits_gallery")
    mat_map = _m(mat_idx, "park_map_board", "logistics_charts")
    mat_port = _m(mat_idx, "portrait_frame", "portraits_gallery")

    # North gallery wall: grand central historical portrait gallery + flanking historic oil portraits
    _add_framed_artwork(bm, pf, "u", 5.56, -1.0, 17.65, 22.25, z_f1 + 1.44, z_f1 + 2.94, mat_gal, mat_idx, helpers, with_light=True)
    _add_framed_artwork(bm, pf, "u", 5.56, -1.0, 16.22, 17.28, z_f1 + 1.56, z_f1 + 2.80, mat_port, mat_idx, helpers, with_light=True)
    _add_framed_artwork(bm, pf, "u", 5.56, -1.0, 22.62, 23.68, z_f1 + 1.56, z_f1 + 2.80, mat_port, mat_idx, helpers, with_light=True)
    # West wall: framed historic estate map/chart (north of door F1-004)
    _add_framed_artwork(bm, pf, "v", 13.48, 1.0, 3.72, 5.24, z_f1 + 1.48, z_f1 + 2.74, mat_map, mat_idx, helpers, with_light=True)
    # South wall piers: pair of framed archival maps/engravings flanking the erker opening
    _add_framed_artwork(bm, pf, "u", 1.12, 1.0, 16.72, 18.02, z_f1 + 1.52, z_f1 + 2.72, mat_map, mat_idx, helpers, with_light=False)
    _add_framed_artwork(bm, pf, "u", 1.12, 1.0, 22.02, 23.32, z_f1 + 1.52, z_f1 + 2.72, mat_gal, mat_idx, helpers, with_light=False)

    # 5. TRANSPARENT GLASS-TOP MUSEUM DISPLAY VITRINES WITH WOODEN BASES & VISIBLE ARTIFACTS
    _add_museum_vitrine(bm, pf, 16.25, 3.85, 17.95, 4.63, z_f1, mat_idx, helpers, variant=0)
    _add_museum_vitrine(bm, pf, 16.25, 1.75, 17.95, 2.53, z_f1, mat_idx, helpers, variant=1)
    _add_museum_vitrine(bm, pf, 21.85, 3.85, 23.55, 4.63, z_f1, mat_idx, helpers, variant=2)
    _add_museum_vitrine(bm, pf, 21.85, 1.75, 23.55, 2.53, z_f1, mat_idx, helpers, variant=3)

    # 6. SPEAKER'S PRESENTATION PODIUM & ERKER BAY PRESENTATION TABLE + HISTORIC CHAIRS
    _add_presentation_podium(bm, pf, 19.95, 4.82, z_f1, mat_idx, helpers)

    mat_oak = _m(mat_idx, "oak_dark")
    mat_top = _m(mat_idx, "oak_honey")
    z_t = z_f1 + 0.78
    _add_wood_box(bm, pf, 19.25, -0.42, z_t - 0.042, 20.75, 0.48, z_t, mat_top, 1.5, grain="u")
    _add_wood_box(bm, pf, 19.32, -0.35, z_t - 0.13, 20.68, 0.41, z_t - 0.042, mat_oak, 1.4, grain="u")
    for lx in (19.38, 20.62):
        for ly in (-0.30, 0.36):
            add_cyl(bm, pf, lx, ly, 0.028, 0.038, z_f1, z_t - 0.042, mat_oak, 10)
    _add_bankers_lamp(bm, pf, 20.00, 0.03, z_t, mat_idx, helpers)
    _add_wood_box(bm, pf, 19.44, -0.16, z_t, 19.78, 0.16, z_t + 0.035, _m(mat_idx, "book_green"), 0.8)

    _add_library_chair(bm, pf, 19.65, -0.66, z_f1, "N", mat_idx, helpers, upholstered=True)
    _add_library_chair(bm, pf, 20.35, -0.66, z_f1, "N", mat_idx, helpers, upholstered=True)
    _add_library_chair(bm, pf, 19.65, 0.72, z_f1, "S", mat_idx, helpers, upholstered=True)
    _add_library_chair(bm, pf, 20.35, 0.72, z_f1, "S", mat_idx, helpers, upholstered=True)
    _add_library_chair(bm, pf, 18.75, 5.18, z_f1, "S", mat_idx, helpers, upholstered=True)
    _add_library_chair(bm, pf, 21.15, 5.18, z_f1, "S", mat_idx, helpers, upholstered=True)

    # 7. SOFTLY PLEATED WINDOW CURTAINS & RADIATORS
    _add_window_curtains(bm, pf, "u", 1.14, 1.0, 15.50, 1.18, z_f1, 4.30, 6.05, mat_idx, helpers, with_radiator=True)
    _add_window_curtains(bm, pf, "u", 1.12, 1.0, 24.68, 1.14, z_f1, 4.30, 6.05, mat_idx, helpers, with_radiator=True)
    _add_window_curtains(bm, pf, "u", -1.14, 1.0, 20.00, 2.10, z_f1, 4.30, 6.05, mat_idx, helpers, with_radiator=True)


def build_rooms(bm, pf, plans, graph, mat_idx, helpers):
    """Entry point called by scripts/08_model_palace_1to1.py for BIBL (Floor 0) and HIST (Floor 1)."""
    levels = plans[0]["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])         # 0.35
    z_ceil_0 = float(levels["z_ceiling_0"]["value"])  # 3.25
    z_f1 = float(levels["z_floor_1"]["value"])        # 3.50
    z_ceil_1 = float(levels["z_ceiling_1"]["value"])  # 6.90

    _build_library_bibl(bm, pf, z_g, z_ceil_0, mat_idx, helpers)
    _build_historical_hall_hist(bm, pf, z_f1, z_ceil_1, mat_idx, helpers)
