"""
Interior Representative Halls Specialist Module (Round 3 Polish):
  1. Delft Tile Room (DELFT — Pokój Holenderski / Sala z kafelkami z Delft)
  2. Fireplace Hall (KOMINK — Wielka Sala Kominkowa z Filarem)

Interface:
    def build_rooms(bm, pf, plans, graph, mat_idx, helpers):
"""
import math


def _m(mat_idx: dict, key: str, fallback: str = "plaster_cream") -> int:
    return mat_idx.get(key, mat_idx.get(fallback, 0))


def _add_curved_tube(bm, pf, pts_uvz: list[tuple[float, float, float]], radius: float, mat_idx: int, segs: int = 8):
    """Extrude a smooth slender tubular mesh along a 3D polyline in palace local (u, v, z)."""
    if bm is None or len(pts_uvz) < 2:
        return
    uv_l = bm.loops.layers.uv.verify()
    rings = []
    n_pts = len(pts_uvz)
    for idx, (u, v, z) in enumerate(pts_uvz):
        if idx == 0:
            du = pts_uvz[1][0] - u
            dv = pts_uvz[1][1] - v
            dz = pts_uvz[1][2] - z
        elif idx == n_pts - 1:
            du = u - pts_uvz[idx - 1][0]
            dv = v - pts_uvz[idx - 1][1]
            dz = z - pts_uvz[idx - 1][2]
        else:
            du = pts_uvz[idx + 1][0] - pts_uvz[idx - 1][0]
            dv = pts_uvz[idx + 1][1] - pts_uvz[idx - 1][1]
            dz = pts_uvz[idx + 1][2] - pts_uvz[idx - 1][2]
        tlen = math.sqrt(du * du + dv * dv + dz * dz) or 1.0
        tx, ty, tz = du / tlen, dv / tlen, dz / tlen
        # Build stable orthonormal frame (n1, n2) perpendicular to tangent
        ref = (0.0, 0.0, 1.0) if abs(tz) < 0.9 else (1.0, 0.0, 0.0)
        nx = ty * ref[2] - tz * ref[1]
        ny = tz * ref[0] - tx * ref[2]
        nz = tx * ref[1] - ty * ref[0]
        nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nlen, ny / nlen, nz / nlen
        bx = ty * nz - tz * ny
        by = tz * nx - tx * nz
        bz = tx * ny - ty * nx
        ring = []
        for si in range(segs):
            a = 2.0 * math.pi * si / segs
            ca, sa = math.cos(a), math.sin(a)
            ru = u + radius * (ca * nx + sa * bx)
            rv = v + radius * (ca * ny + sa * by)
            rz = z + radius * (ca * nz + sa * bz)
            ring.append(bm.verts.new(pf.pt(ru, rv, rz)))
        rings.append(ring)

    for r in range(len(rings) - 1):
        v0_t = r / max(1, len(rings) - 1)
        v1_t = (r + 1) / max(1, len(rings) - 1)
        for si in range(segs):
            sj = (si + 1) % segs
            try:
                f = bm.faces.new([rings[r][si], rings[r][sj], rings[r + 1][sj], rings[r + 1][si]])
            except ValueError:
                continue
            f.material_index = mat_idx
            f.smooth = True
            for loop, uv in zip(f.loops, [(si / segs, v0_t), (sj / segs, v0_t), (sj / segs, v1_t), (si / segs, v1_t)]):
                loop[uv_l].uv = uv


def _add_extruded_vz_profile(
    bm, pf, u0: float, u1: float, profile_vz: list[tuple[float, float]], mat_idx: int, uv_tile: float = 1.4,
):
    """Extrude a smooth 2D polygon in the (v, z) plane along u0..u1 (ideal for curved stone volutes & pediments)."""
    if bm is None or len(profile_vz) < 3:
        return
    uv_l = bm.loops.layers.uv.verify()
    ua, ub = min(u0, u1), max(u0, u1)
    v_a = [bm.verts.new(pf.pt(ua, vv, zz)) for vv, zz in profile_vz]
    v_b = [bm.verts.new(pf.pt(ub, vv, zz)) for vv, zz in profile_vz]
    try:
        fa = bm.faces.new(list(reversed(v_a)))
        fa.material_index = mat_idx
        for loop, (vv, zz) in zip(fa.loops, reversed(profile_vz)):
            loop[uv_l].uv = (vv / uv_tile, zz / uv_tile)
    except ValueError:
        pass
    try:
        fb = bm.faces.new(v_b)
        fb.material_index = mat_idx
        for loop, (vv, zz) in zip(fb.loops, profile_vz):
            loop[uv_l].uv = (vv / uv_tile, zz / uv_tile)
    except ValueError:
        pass
    du = (ub - ua) / uv_tile
    n = len(profile_vz)
    for i in range(n):
        j = (i + 1) % n
        seg_l = math.hypot(profile_vz[j][0] - profile_vz[i][0], profile_vz[j][1] - profile_vz[i][1]) / uv_tile
        try:
            fs = bm.faces.new([v_a[i], v_a[j], v_b[j], v_b[i]])
        except ValueError:
            continue
        fs.material_index = mat_idx
        fs.smooth = True
        for loop, uv in zip(fs.loops, [(0.0, 0.0), (seg_l, 0.0), (seg_l, du), (0.0, du)]):
            loop[uv_l].uv = uv


def _add_ornate_chandelier(
    bm, pf, helpers, uc: float, vc: float, z_ceil: float,
    m_brass: int, m_lamp: int, m_white: int,
    radius: float = 0.48, arms: int = 8, drop: float = 0.66, with_rosette: bool = True,
):
    """Slender Baroque brass chandelier with sculpted ceiling rosette, turned central baluster stem,
    smooth curved tubular S-scroll brass arms, delicate bobeche saucers, slim white candles & glowing bulbs."""
    add_cyl = helpers["add_cylinder_uv"]

    if with_rosette:
        add_cyl(bm, pf, uc, vc, 0.42, 0.38, z_ceil - 0.032, z_ceil - 0.008, m_white, 20)
        add_cyl(bm, pf, uc, vc, 0.28, 0.24, z_ceil - 0.050, z_ceil - 0.030, m_white, 18)
        add_cyl(bm, pf, uc, vc, 0.14, 0.10, z_ceil - 0.068, z_ceil - 0.048, m_white, 14)
        for i in range(12):
            a = 2.0 * math.pi * i / 12.0
            pu = uc + 0.32 * math.cos(a)
            pv = vc + 0.32 * math.sin(a)
            add_cyl(bm, pf, pu, pv, 0.038, 0.024, z_ceil - 0.046, z_ceil - 0.024, m_white, 8)

    z_hub = z_ceil - drop
    # Delicate brass ceiling canopy, slender suspension rod, and turned baluster central stem
    add_cyl(bm, pf, uc, vc, 0.085, 0.045, z_ceil - 0.10, z_ceil - 0.05, m_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.011, 0.011, z_hub + 0.16, z_ceil - 0.09, m_brass, 10)
    add_cyl(bm, pf, uc, vc, 0.025, 0.048, z_hub + 0.08, z_hub + 0.16, m_brass, 12)
    add_cyl(bm, pf, uc, vc, 0.048, 0.082, z_hub + 0.01, z_hub + 0.08, m_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.082, 0.072, z_hub - 0.05, z_hub + 0.01, m_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.072, 0.024, z_hub - 0.12, z_hub - 0.05, m_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.028, 0.008, z_hub - 0.19, z_hub - 0.12, m_brass, 10)

    # Slender curved tubular S-scroll brass arms
    arm_profile = [
        (0.065, -0.010),
        (0.18, -0.055),
        (0.38, -0.105),
        (0.62, -0.112),
        (0.82, -0.082),
        (0.95, -0.032),
        (1.00, 0.010),
    ]
    for i in range(arms):
        a = 2.0 * math.pi * i / arms
        ca, sa = math.cos(a), math.sin(a)
        pts = [(uc + (r_f * radius) * ca, vc + (r_f * radius) * sa, z_hub + dz) for r_f, dz in arm_profile]
        _add_curved_tube(bm, pf, pts, radius=0.0095, mat_idx=m_brass, segs=8)
        # Upper delicate decorative scroll brace
        brace_pts = [
            (uc + 0.042 * ca, vc + 0.042 * sa, z_hub + 0.10),
            (uc + (0.28 * radius) * ca, vc + (0.28 * radius) * sa, z_hub + 0.04),
            (uc + (0.50 * radius) * ca, vc + (0.50 * radius) * sa, z_hub - 0.095),
        ]
        _add_curved_tube(bm, pf, brace_pts, radius=0.006, mat_idx=m_brass, segs=6)

        ax, ay = uc + radius * ca, vc + radius * sa
        # Delicate brass bobeche saucer + slim cream candle sleeve + warm flame-tip bulb
        add_cyl(bm, pf, ax, ay, 0.020, 0.054, z_hub - 0.005, z_hub + 0.022, m_brass, 12)
        add_cyl(bm, pf, ax, ay, 0.013, 0.013, z_hub + 0.022, z_hub + 0.125, m_white, 10)
        add_cyl(bm, pf, ax, ay, 0.017, 0.006, z_hub + 0.125, z_hub + 0.190, m_lamp, 10)


def _add_turned_leg(bm, pf, helpers, u: float, v: float, z0: float, z1: float, r: float, mat_wood: int):
    """Lathe-turned historic furniture leg with bun foot, ring collars, tapered shaft & top block."""
    add_box = helpers["add_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]
    h = z1 - z0
    if h <= 0.05:
        return
    add_cyl(bm, pf, u, v, r * 0.70, r * 1.06, z0, z0 + h * 0.07, mat_wood, 12)
    add_cyl(bm, pf, u, v, r * 1.06, r * 0.60, z0 + h * 0.07, z0 + h * 0.14, mat_wood, 12)
    add_cyl(bm, pf, u, v, r * 0.62, r * 1.02, z0 + h * 0.14, z0 + h * 0.34, mat_wood, 12)
    add_cyl(bm, pf, u, v, r * 1.02, r * 0.70, z0 + h * 0.34, z0 + h * 0.48, mat_wood, 12)
    add_cyl(bm, pf, u, v, r * 0.70, r * 0.92, z0 + h * 0.48, z0 + h * 0.76, mat_wood, 12)
    add_cyl(bm, pf, u, v, r * 1.08, r * 1.08, z0 + h * 0.76, z0 + h * 0.82, mat_wood, 12)
    add_box(bm, pf, u - r * 1.02, v - r * 1.02, z0 + h * 0.82, u + r * 1.02, v + r * 1.02, z1, mat_wood, 1.8)


def _add_soft_drapery_wing(
    bm, pf, axis: str, wall_c: float, into_room_sign: float,
    s_inner: float, s_outer: float, z_bot: float, z_top: float,
    m_fabric: int, m_brass: int,
):
    """Smooth continuous multi-wave sinusoidal pleated curtain wing gathered gently at a brass tieback."""
    if bm is None:
        return
    uv_l = bm.loops.layers.uv.verify()
    rod_c = wall_c + into_room_sign * 0.115
    n_cols = 14
    n_rows = 8
    thickness = 0.016
    waves = 3.5

    def eval_pt(tc: float, tr: float, back_off: float = 0.0):
        # tr: 0=bottom, 1=top; tc: 0=inner edge (toward window), 1=outer edge
        # Pinch gently toward outer edge around tieback height tr=0.42
        pinch = math.exp(-((tr - 0.42) / 0.22) ** 2)
        s_in_cur = s_inner + (s_outer - s_inner) * (0.38 * pinch)
        s_val = s_in_cur + (s_outer - s_in_cur) * tc
        # Soft sinusoidal drapery folds, slightly deeper near bottom hem & gentler at tieback
        amp = (0.036 - 0.014 * pinch) * (0.85 + 0.30 * (1.0 - tr))
        depth_wave = amp * math.sin(tc * waves * 2.0 * math.pi)
        c_val = rod_c + into_room_sign * (depth_wave + back_off)
        z_val = z_bot + (z_top - z_bot) * tr
        return pf.pt(s_val, c_val, z_val) if axis == "u" else pf.pt(c_val, s_val, z_val)

    front_grid = []
    back_grid = []
    for ir in range(n_rows + 1):
        tr = ir / n_rows
        frow, brow = [], []
        for ic in range(n_cols + 1):
            tc = ic / n_cols
            frow.append(bm.verts.new(eval_pt(tc, tr, thickness * 0.5)))
            brow.append(bm.verts.new(eval_pt(tc, tr, -thickness * 0.5)))
        front_grid.append(frow)
        back_grid.append(brow)

    for ir in range(n_rows):
        v0_uv, v1_uv = ir / n_rows * 2.0, (ir + 1) / n_rows * 2.0
        for ic in range(n_cols):
            u0_uv, u1_uv = ic / n_cols * 1.2, (ic + 1) / n_cols * 1.2
            # Front & back smooth draped surfaces
            for quad in (
                [front_grid[ir][ic], front_grid[ir][ic + 1], front_grid[ir + 1][ic + 1], front_grid[ir + 1][ic]],
                [back_grid[ir][ic + 1], back_grid[ir][ic], back_grid[ir + 1][ic], back_grid[ir + 1][ic + 1]],
            ):
                try:
                    f = bm.faces.new(quad)
                except ValueError:
                    continue
                f.material_index = m_fabric
                f.smooth = True
                for loop, uv in zip(f.loops, [(u0_uv, v0_uv), (u1_uv, v0_uv), (u1_uv, v1_uv), (u0_uv, v1_uv)]):
                    loop[uv_l].uv = uv

    # Close side hems & bottom hem cleanly
    for ir in range(n_rows):
        for ic_edge in (0, n_cols):
            try:
                f = bm.faces.new([
                    front_grid[ir][ic_edge], back_grid[ir][ic_edge],
                    back_grid[ir + 1][ic_edge], front_grid[ir + 1][ic_edge],
                ])
                f.material_index = m_fabric
                f.smooth = True
            except ValueError:
                pass

    # Curved brass tieback cord wrapping the pinched waist at tr=0.42
    z_tie = z_bot + 0.42 * (z_top - z_bot)
    s_in_tie = s_inner + (s_outer - s_inner) * 0.38
    tie_pts = []
    for k in range(7):
        tk = k / 6.0
        st = s_in_tie + (s_outer - s_in_tie) * tk
        ct = rod_c + into_room_sign * (0.044 * math.sin(tk * math.pi))
        tie_pts.append((st, ct, z_tie) if axis == "u" else (ct, st, z_tie))
    _add_curved_tube(bm, pf, tie_pts, radius=0.010, mat_idx=m_brass, segs=6)


def _add_window_drapery(
    bm, pf, helpers, axis: str, wall_coord: float, into_room_sign: float,
    s_center: float, win_w: float, z_bot: float, z_top: float,
    m_fabric: int, m_brass: int,
):
    """Cylindrical brass curtain rod with turned finials, brass curtain rings & soft pleated draperies."""
    add_cyl = helpers["add_cylinder_uv"]
    rod_c = wall_coord + into_room_sign * 0.115
    s_half = win_w * 0.5 + 0.28
    z_rod = z_top + 0.10

    # Smooth cylindrical brass rod via _add_curved_tube
    if axis == "u":
        _add_curved_tube(bm, pf, [(s_center - s_half, rod_c, z_rod), (s_center + s_half, rod_c, z_rod)], 0.013, m_brass, 10)
    else:
        _add_curved_tube(bm, pf, [(rod_c, s_center - s_half, z_rod), (rod_c, s_center + s_half, z_rod)], 0.013, m_brass, 10)

    for side in (-1.0, 1.0):
        sf = s_center + side * s_half
        s_br = s_center + side * (s_half - 0.12)
        if axis == "u":
            add_cyl(bm, pf, sf + side * 0.032, rod_c, 0.030, 0.016, z_rod - 0.026, z_rod + 0.026, m_brass, 10)
            _add_curved_tube(bm, pf, [(s_br, wall_coord, z_rod), (s_br, rod_c, z_rod)], 0.009, m_brass, 6)
        else:
            add_cyl(bm, pf, rod_c, sf + side * 0.032, 0.030, 0.016, z_rod - 0.026, z_rod + 0.026, m_brass, 10)
            _add_curved_tube(bm, pf, [(wall_coord, s_br, z_rod), (rod_c, s_br, z_rod)], 0.009, m_brass, 6)

        s_in = s_center + side * (win_w * 0.5 - 0.06)
        s_out = s_center + side * (win_w * 0.5 + 0.26)
        _add_soft_drapery_wing(bm, pf, axis, wall_coord, into_room_sign, s_in, s_out, z_bot + 0.04, z_rod - 0.02, m_fabric, m_brass)


def _add_door_casing(
    bm, pf, helpers, axis: str, wall_coord: float, into_room_sign: float,
    s_center: float, width: float, z0: float, z_top: float, m_wood: int,
):
    """Molded oak door architrave & entablature hood strictly outside the clear door opening."""
    add_box = helpers["add_box_uv"]
    hw = width * 0.5 + 0.02
    c0 = min(wall_coord, wall_coord + into_room_sign * 0.055)
    c1 = max(wall_coord, wall_coord + into_room_sign * 0.055)
    c_hood0 = min(wall_coord, wall_coord + into_room_sign * 0.095)
    c_hood1 = max(wall_coord, wall_coord + into_room_sign * 0.095)

    if axis == "u":
        add_box(bm, pf, s_center - hw - 0.11, c0, z0, s_center - hw, c1, z_top + 0.10, m_wood, 2.2)
        add_box(bm, pf, s_center + hw, c0, z0, s_center + hw + 0.11, c1, z_top + 0.10, m_wood, 2.2)
        add_box(bm, pf, s_center - hw - 0.12, c0, z_top, s_center + hw + 0.12, c1, z_top + 0.14, m_wood, 2.2)
        add_box(bm, pf, s_center - hw - 0.17, c_hood0, z_top + 0.14, s_center + hw + 0.17, c_hood1, z_top + 0.21, m_wood, 2.2)
    else:
        add_box(bm, pf, c0, s_center - hw - 0.11, z0, c1, s_center - hw, z_top + 0.10, m_wood, 2.2)
        add_box(bm, pf, c0, s_center + hw, z0, c1, s_center + hw + 0.11, z_top + 0.10, m_wood, 2.2)
        add_box(bm, pf, c0, s_center - hw - 0.12, z_top, c1, s_center + hw + 0.12, z_top + 0.14, m_wood, 2.2)
        add_box(bm, pf, c_hood0, s_center - hw - 0.17, z_top + 0.14, c_hood1, s_center + hw + 0.17, z_top + 0.21, m_wood, 2.2)


def _add_framed_painting(
    bm, pf, helpers, axis: str, wall_coord: float, into_room_sign: float,
    s_center: float, z_center: float, width: float, height: float,
    m_frame: int, m_brass: int, m_art: int,
):
    """Stepped dark-oak & gilt-brass framed oil painting with subtle brass picture light."""
    add_box = helpers["add_box_uv"]
    add_quad = helpers["add_quad_fit"]
    hw, hh = width * 0.5, height * 0.5
    c_back = wall_coord
    c_mid = wall_coord + into_room_sign * 0.045
    c_front = wall_coord + into_room_sign * 0.065
    c_art = wall_coord + into_room_sign * 0.052
    c0, c1 = min(c_back, c_mid), max(c_back, c_mid)
    cf0, cf1 = min(c_mid, c_front), max(c_mid, c_front)

    if axis == "u":
        add_box(bm, pf, s_center - hw - 0.08, c0, z_center - hh - 0.08, s_center + hw + 0.08, c1, z_center + hh + 0.08, m_frame, 2.0)
        add_box(bm, pf, s_center - hw - 0.04, cf0, z_center - hh - 0.04, s_center + hw + 0.04, cf1, z_center - hh, m_brass, 1.0)
        add_box(bm, pf, s_center - hw - 0.04, cf0, z_center + hh, s_center + hw + 0.04, cf1, z_center + hh + 0.04, m_brass, 1.0)
        add_box(bm, pf, s_center - hw - 0.04, cf0, z_center - hh, s_center - hw, cf1, z_center + hh, m_brass, 1.0)
        add_box(bm, pf, s_center + hw, cf0, z_center - hh, s_center + hw + 0.04, cf1, z_center + hh, m_brass, 1.0)
        if into_room_sign > 0:
            add_quad(bm, pf, (s_center - hw, c_art, z_center - hh), (s_center + hw, c_art, z_center - hh),
                     (s_center + hw, c_art, z_center + hh), (s_center - hw, c_art, z_center + hh), m_art)
        else:
            add_quad(bm, pf, (s_center + hw, c_art, z_center - hh), (s_center - hw, c_art, z_center - hh),
                     (s_center - hw, c_art, z_center + hh), (s_center + hw, c_art, z_center + hh), m_art)
        add_box(bm, pf, s_center - 0.16, min(c_back, wall_coord + into_room_sign * 0.14), z_center + hh + 0.11,
                s_center + 0.16, max(c_back, wall_coord + into_room_sign * 0.14), z_center + hh + 0.135, m_brass, 0.8)
    else:
        add_box(bm, pf, c0, s_center - hw - 0.08, z_center - hh - 0.08, c1, s_center + hw + 0.08, z_center + hh + 0.08, m_frame, 2.0)
        add_box(bm, pf, cf0, s_center - hw - 0.04, z_center - hh - 0.04, cf1, s_center + hw + 0.04, z_center - hh, m_brass, 1.0)
        add_box(bm, pf, cf0, s_center - hw - 0.04, z_center + hh, cf1, s_center + hw + 0.04, z_center + hh + 0.04, m_brass, 1.0)
        add_box(bm, pf, cf0, s_center - hw - 0.04, z_center - hh, cf1, s_center - hw, z_center + hh, m_brass, 1.0)
        add_box(bm, pf, cf0, s_center + hw, z_center - hh, cf1, s_center + hw + 0.04, z_center + hh, m_brass, 1.0)
        if into_room_sign > 0:
            add_quad(bm, pf, (c_art, s_center + hw, z_center - hh), (c_art, s_center - hw, z_center - hh),
                     (c_art, s_center - hw, z_center + hh), (c_art, s_center + hw, z_center + hh), m_art)
        else:
            add_quad(bm, pf, (c_art, s_center - hw, z_center - hh), (c_art, s_center + hw, z_center - hh),
                     (c_art, s_center + hw, z_center + hh), (c_art, s_center - hw, z_center + hh), m_art)
        add_box(bm, pf, min(c_back, wall_coord + into_room_sign * 0.14), s_center - 0.16, z_center + hh + 0.11,
                max(c_back, wall_coord + into_room_sign * 0.14), s_center + 0.16, z_center + hh + 0.135, m_brass, 0.8)


def _add_salon_chair(
    bm, pf, helpers, uc: float, vc: float, z0: float, facing: str,
    m_wood: int, m_fabric: int, armchair: bool = False,
):
    """Historic Baroque/Renaissance upholstered dining chair or lounge armchair with softly
    beveled seat cushion and contoured padded backrest. facing: 'N' (+v), 'S' (-v), 'E' (+u), 'W' (-u)."""
    add_box = helpers["add_box_uv"]
    add_bev = helpers["add_beveled_box_uv"]
    sw = 0.56 if armchair else 0.44
    sd = 0.54 if armchair else 0.43
    seat_z = z0 + 0.45
    back_z = z0 + (1.02 if armchair else 0.94)
    hw, hd = sw * 0.5, sd * 0.5

    def to_uv(rx, fy):
        if facing == "N":
            return uc + rx, vc + fy
        if facing == "S":
            return uc - rx, vc - fy
        if facing == "E":
            return uc + fy, vc - rx
        return uc - fy, vc + rx

    def box_local(rx0, fy0, za, rx1, fy1, zb, mat, tile=2.0):
        u0, v0 = to_uv(rx0, fy0)
        u1, v1 = to_uv(rx1, fy1)
        add_box(bm, pf, min(u0, u1), min(v0, v1), za, max(u0, u1), max(v0, v1), zb, mat, tile)

    def bev_local(rx0, fy0, za, rx1, fy1, zb, inset, mat, tile=1.4):
        u0, v0 = to_uv(rx0, fy0)
        u1, v1 = to_uv(rx1, fy1)
        add_bev(bm, pf, min(u0, u1), min(v0, v1), za, max(u0, u1), max(v0, v1), zb, inset=inset, mat_idx=mat, uv_tile=tile)

    # 4 turned oak legs + side/cross stretcher bars
    for sx in (-hw + 0.035, hw - 0.035):
        for sy in (-hd + 0.035, hd - 0.035):
            lu, lv = to_uv(sx, sy)
            _add_turned_leg(bm, pf, helpers, lu, lv, z0, seat_z - 0.03, 0.021 if armchair else 0.017, m_wood)
    box_local(-hw + 0.04, -hd + 0.04, z0 + 0.14, -hw + 0.062, hd - 0.04, z0 + 0.168, m_wood, 1.8)
    box_local(hw - 0.062, -hd + 0.04, z0 + 0.14, hw - 0.04, hd - 0.04, z0 + 0.168, m_wood, 1.8)
    box_local(-hw + 0.04, -0.018, z0 + 0.14, hw - 0.04, 0.018, z0 + 0.168, m_wood, 1.8)

    # Molded oak seat frame + softly beveled plump upholstered seat cushion
    box_local(-hw, -hd, seat_z - 0.052, hw, hd, seat_z, m_wood, 2.0)
    box_local(-hw + 0.025, -hd + 0.025, seat_z, hw - 0.025, hd - 0.025, seat_z + 0.032, m_fabric, 1.2)
    bev_local(-hw + 0.025, -hd + 0.025, seat_z + 0.032, hw - 0.025, hd - 0.025, seat_z + 0.064, 0.026, m_fabric, 1.2)

    # Carved backrest stiles, arched top crest rail & softly beveled padded backrest cushion
    box_local(-hw + 0.012, -hd, seat_z, -hw + 0.060, -hd + 0.050, back_z, m_wood, 2.0)
    box_local(hw - 0.060, -hd, seat_z, hw - 0.012, -hd + 0.050, back_z, m_wood, 2.0)
    bev_local(-hw + 0.04, -hd + 0.005, back_z - 0.072, hw - 0.04, -hd + 0.052, back_z + 0.012, 0.014, m_wood, 2.0)
    # Padded upholstered backrest (rear & front beveled pillowed pad)
    box_local(-hw + 0.058, -hd + 0.008, seat_z + 0.10, hw - 0.058, -hd + 0.058, back_z - 0.078, m_fabric, 1.2)
    box_local(-hw + 0.080, -hd + 0.054, seat_z + 0.125, hw - 0.080, -hd + 0.078, back_z - 0.102, m_fabric, 1.2)

    if armchair:
        for side in (-1.0, 1.0):
            ax = side * (hw - 0.035)
            bev_local(ax - 0.028, -hd + 0.04, seat_z + 0.20, ax + 0.028, hd - 0.02, seat_z + 0.248, 0.010, m_wood, 2.0)
            su, sv = to_uv(ax, hd - 0.05)
            _add_turned_leg(bm, pf, helpers, su, sv, seat_z, seat_z + 0.20, 0.019, m_wood)


# =============================================================================
# ROOM 1: DELFT TILE ROOM (DELFT — Pokój Holenderski)
# Bounds: u = 28.02 .. 32.79, v = 6.32 .. 10.87, z = 0.35 .. 3.25
# =============================================================================
def _build_delft_room(bm, pf, z_g: float, z_ceil: float, mat_idx: dict, helpers: dict):
    add_box = helpers["add_box_uv"]
    add_bev = helpers["add_beveled_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]
    add_quad = helpers["add_quad_fit"]
    add_rad = helpers["add_radiator"]

    m_white = _m(mat_idx, "plaster_white")
    m_oak_d = _m(mat_idx, "oak_dark")
    m_oak_h = _m(mat_idx, "oak_honey")
    m_wood_tbl = _m(mat_idx, "wood_ceiling_coffer", "oak_dark")
    m_delft_panel = _m(mat_idx, "delft_panel_wall")
    m_delft_full = _m(mat_idx, "delft_full_wall")
    m_marble = _m(mat_idx, "marble_white")
    m_brass = _m(mat_idx, "brass")
    m_lamp = _m(mat_idx, "lamp_warm")
    m_iron = _m(mat_idx, "wrought_iron")
    m_blue = _m(mat_idx, "chair_blue")
    m_glass = _m(mat_idx, "glass_window")
    m_steel = _m(mat_idx, "steel_lab")
    m_stucco = _m(mat_idx, "stucco_rococo_ceiling")
    m_brick = _m(mat_idx, "brick_gothic")

    u0, u1 = 28.05, 32.74
    v0, v1 = 6.35, 10.84
    z_base_h = z_g + 0.14
    z_dado_h = z_g + 1.24
    z_rail_h = z_g + 1.32
    z_corn_bot = z_ceil - 0.22

    # 1. PARQUET BORDER TRIM (dark-oak perimeter frame + honey-oak inner fillet)
    bw = 0.28
    add_box(bm, pf, u0 + 0.04, v0 + 0.04, z_g + 0.002, u1 - 0.04, v0 + 0.04 + bw, z_g + 0.011, m_oak_d, 2.2)
    add_box(bm, pf, u0 + 0.04, v1 - 0.04 - bw, z_g + 0.002, u1 - 0.04, v1 - 0.04, z_g + 0.011, m_oak_d, 2.2)
    add_box(bm, pf, u0 + 0.04, v0 + 0.04 + bw, z_g + 0.002, u0 + 0.04 + bw, v1 - 0.04 - bw, z_g + 0.011, m_oak_d, 2.2)
    add_box(bm, pf, u1 - 0.04 - bw, v0 + 0.04 + bw, z_g + 0.002, u1 - 0.04, v1 - 0.04 - bw, z_g + 0.011, m_oak_d, 2.2)
    fw = 0.055
    add_box(bm, pf, u0 + 0.04 + bw, v0 + 0.04 + bw, z_g + 0.002, u1 - 0.04 - bw, v0 + 0.04 + bw + fw, z_g + 0.012, m_oak_h, 2.0)
    add_box(bm, pf, u0 + 0.04 + bw, v1 - 0.04 - bw - fw, z_g + 0.002, u1 - 0.04 - bw, v1 - 0.04 - bw, z_g + 0.012, m_oak_h, 2.0)
    add_box(bm, pf, u0 + 0.04 + bw, v0 + 0.04 + bw + fw, z_g + 0.002, u0 + 0.04 + bw + fw, v1 - 0.04 - bw - fw, z_g + 0.012, m_oak_h, 2.0)
    add_box(bm, pf, u1 - 0.04 - bw - fw, v0 + 0.04 + bw + fw, z_g + 0.002, u1 - 0.04 - bw, v1 - 0.04 - bw - fw, z_g + 0.012, m_oak_h, 2.0)

    # 2. DELFT BLUE-AND-WHITE TILED WALL WAINSCOTING + MOLDED OAK BASEBOARD & DADO RAIL
    def add_delft_wall_seg(axis: str, wall_c: float, sign: float, sa: float, sb: float, full_height: bool = True):
        if sb - sa < 0.12:
            return
        c_w0, c_w1 = min(wall_c, wall_c + sign * 0.030), max(wall_c, wall_c + sign * 0.030)
        c_b0, c_b1 = min(wall_c, wall_c + sign * 0.055), max(wall_c, wall_c + sign * 0.055)
        c_r0, c_r1 = min(wall_c, wall_c + sign * 0.068), max(wall_c, wall_c + sign * 0.068)
        if axis == "u":
            add_box(bm, pf, sa, c_b0, z_g, sb, c_b1, z_base_h, m_oak_d, 2.2)
            add_box(bm, pf, sa, c_w0, z_base_h, sb, c_w1, z_dado_h, m_delft_full, 1.05)
            add_box(bm, pf, sa, c_r0, z_dado_h, sb, c_r1, z_rail_h, m_oak_d, 2.2)
            if full_height:
                add_box(bm, pf, sa, c_w0, z_rail_h, sb, c_w1, z_corn_bot, m_delft_panel, 1.85)
        else:
            add_box(bm, pf, c_b0, sa, z_g, c_b1, sb, z_base_h, m_oak_d, 2.2)
            add_box(bm, pf, c_w0, sa, z_base_h, c_w1, sb, z_dado_h, m_delft_full, 1.05)
            add_box(bm, pf, c_r0, sa, z_dado_h, c_r1, sb, z_rail_h, m_oak_d, 2.2)
            if full_height:
                add_box(bm, pf, c_w0, sa, z_rail_h, c_w1, sb, z_corn_bot, m_delft_panel, 1.85)

    add_delft_wall_seg("u", v0 + 0.02, 1.0, u0 + 0.03, u1 - 0.03, full_height=True)
    add_delft_wall_seg("v", u0 + 0.02, 1.0, v0 + 0.03, 7.26, full_height=True)
    add_delft_wall_seg("v", u0 + 0.02, 1.0, 8.98, v1 - 0.03, full_height=True)
    add_delft_wall_seg("v", u1 - 0.02, -1.0, v0 + 0.03, 7.20, full_height=True)
    add_delft_wall_seg("v", u1 - 0.02, -1.0, 8.90, v1 - 0.03, full_height=True)
    add_delft_wall_seg("u", v1 - 0.02, -1.0, u0 + 0.03, 29.58, full_height=True)
    add_delft_wall_seg("u", v1 - 0.02, -1.0, 31.45, u1 - 0.03, full_height=True)
    add_box(bm, pf, 29.58, v1 - 0.07, z_g, 31.45, v1 - 0.01, z_base_h, m_oak_d, 2.2)
    add_box(bm, pf, 29.58, v1 - 0.05, z_base_h, 31.45, v1 - 0.01, 0.91, m_delft_full, 1.05)
    add_box(bm, pf, 29.52, v1 - 0.14, 0.90, 31.51, v1 + 0.02, 0.96, m_oak_d, 2.2)

    _add_door_casing(bm, pf, helpers, "v", u0 + 0.02, 1.0, 8.12, 1.40, z_g, 2.45, m_oak_d)
    _add_door_casing(bm, pf, helpers, "v", u1 - 0.02, -1.0, 8.06, 1.40, z_g, 2.45, m_oak_d)

    add_rad(bm, pf, "u", v1 - 0.14, 30.52, z_g, m_steel, length=1.18)
    _add_window_drapery(bm, pf, helpers, "u", v1 - 0.03, -1.0, 30.52, 1.56, z_g + 0.04, 2.72, m_blue, m_brass)

    # 3. FULL PLASTER CEILING SOFFIT (hides F1 parquet slab underside!) + 3-TIER CORNICE + ROSETTE & SLENDER CHANDELIER
    add_box(bm, pf, u0 + 0.01, v0 + 0.01, z_ceil - 0.014, u1 - 0.01, v1 - 0.01, z_ceil - 0.002, m_white, 2.5)
    for tier_z0, tier_z1, proj in [
        (z_ceil - 0.22, z_ceil - 0.15, 0.07),
        (z_ceil - 0.15, z_ceil - 0.08, 0.14),
        (z_ceil - 0.08, z_ceil - 0.014, 0.22),
    ]:
        add_box(bm, pf, u0 + 0.02, v0 + 0.02, tier_z0, u1 - 0.02, v0 + 0.02 + proj, tier_z1, m_white, 1.8)
        add_box(bm, pf, u0 + 0.02, v1 - 0.02 - proj, tier_z0, u1 - 0.02, v1 - 0.02, tier_z1, m_white, 1.8)
        add_box(bm, pf, u0 + 0.02, v0 + 0.02 + proj, tier_z0, u0 + 0.02 + proj, v1 - 0.02 - proj, tier_z1, m_white, 1.8)
        add_box(bm, pf, u1 - 0.02 - proj, v0 + 0.02 + proj, tier_z0, u1 - 0.02, v1 - 0.02 - proj, tier_z1, m_white, 1.8)
    add_box(bm, pf, u0 + 0.55, v0 + 0.55, z_ceil - 0.052, u1 - 0.55, v0 + 0.63, z_ceil - 0.014, m_white, 1.8)
    add_box(bm, pf, u0 + 0.55, v1 - 0.63, z_ceil - 0.052, u1 - 0.55, v1 - 0.55, z_ceil - 0.014, m_white, 1.8)
    add_box(bm, pf, u0 + 0.55, v0 + 0.63, z_ceil - 0.052, u0 + 0.63, v1 - 0.63, z_ceil - 0.014, m_white, 1.8)
    add_box(bm, pf, u1 - 0.63, v0 + 0.63, z_ceil - 0.052, u1 - 0.55, v1 - 0.63, z_ceil - 0.014, m_white, 1.8)
    add_quad(
        bm, pf,
        (u0 + 0.65, v0 + 0.65, z_ceil - 0.022), (u0 + 0.65, v1 - 0.65, z_ceil - 0.022),
        (u1 - 0.65, v1 - 0.65, z_ceil - 0.022), (u1 - 0.65, v0 + 0.65, z_ceil - 0.022),
        m_stucco,
    )
    _add_ornate_chandelier(bm, pf, helpers, 30.40, 8.60, z_ceil, m_brass, m_lamp, m_white,
                           radius=0.46, arms=8, drop=0.66, with_rosette=True)

    # 4. HISTORIC DELFT-TILED CORNER HEARTH & GILT BAROQUE MIRROR (SE corner)
    hu0, hu1 = 31.48, 32.66
    hv0, hv1 = 6.42, 7.18
    add_bev(bm, pf, hu0 - 0.12, hv0, z_g, hu1 + 0.04, hv1 + 0.14, z_g + 0.07, inset=0.02, mat_idx=m_marble, uv_tile=1.4)
    add_box(bm, pf, hu0, hv0, z_g + 0.07, hu0 + 0.30, hv1, z_g + 1.40, m_delft_full, 0.95)
    add_box(bm, pf, hu1 - 0.30, hv0, z_g + 0.07, hu1, hv1, z_g + 1.40, m_delft_full, 0.95)
    add_box(bm, pf, hu0 + 0.30, hv0, z_g + 0.07, hu1 - 0.30, hv0 + 0.22, z_g + 1.40, m_brick, 1.2)
    add_box(bm, pf, hu0 + 0.30, hv0 + 0.22, z_g + 0.96, hu1 - 0.30, hv1, z_g + 1.40, m_delft_full, 0.95)
    add_box(bm, pf, hu0 + 0.34, hv0 + 0.28, z_g + 0.09, hu1 - 0.34, hv1 - 0.08, z_g + 0.22, m_iron, 0.8)
    add_box(bm, pf, hu0 + 0.28, hv1 - 0.02, z_g + 0.07, hu1 - 0.28, hv1 + 0.04, z_g + 0.16, m_brass, 0.8)
    add_box(bm, pf, hu0 - 0.06, hv0, z_g + 1.40, hu1 + 0.04, hv1 + 0.06, z_g + 1.47, m_marble, 1.2)
    add_bev(bm, pf, hu0 - 0.10, hv0, z_g + 1.47, hu1 + 0.05, hv1 + 0.12, z_g + 1.54, inset=0.02, mat_idx=m_marble, uv_tile=1.2)
    mu_c = 0.5 * (hu0 + hu1)
    add_box(bm, pf, mu_c - 0.48, hv0 + 0.01, z_g + 1.60, mu_c + 0.48, hv0 + 0.07, z_g + 2.68, m_brass, 1.0)
    add_box(bm, pf, mu_c - 0.40, hv0 + 0.05, z_g + 1.68, mu_c + 0.40, hv0 + 0.09, z_g + 2.60, m_steel, 1.0)
    add_cyl(bm, pf, mu_c, hv0 + 0.05, 0.15, 0.07, z_g + 2.66, z_g + 2.78, m_brass, 12)

    # 5. CARVED OAK BUFFET / DISPLAY CABINET (South wall West-center)
    bu0, bu1 = 28.60, 30.60
    bv0, bv1 = 6.42, 6.96
    add_box(bm, pf, bu0 - 0.03, bv0, z_g, bu1 + 0.03, bv1 + 0.02, z_g + 0.10, m_oak_d, 2.2)
    add_box(bm, pf, bu0, bv0, z_g + 0.10, bu1, bv1, z_g + 0.86, m_oak_d, 2.2)
    for di in range(3):
        da = bu0 + 0.08 + di * 0.62
        db = da + 0.56
        add_box(bm, pf, da, bv1, z_g + 0.16, db, bv1 + 0.022, z_g + 0.80, m_oak_h, 2.0)
        add_box(bm, pf, da + 0.06, bv1 + 0.018, z_g + 0.22, db - 0.06, bv1 + 0.030, z_g + 0.74, m_oak_d, 2.0)
        add_cyl(bm, pf, 0.5 * (da + db), bv1 + 0.042, 0.016, 0.016, z_g + 0.64, z_g + 0.67, m_brass, 8)
    add_bev(bm, pf, bu0 - 0.05, bv0, z_g + 0.86, bu1 + 0.05, bv1 + 0.06, z_g + 0.93, inset=0.015, mat_idx=m_wood_tbl, uv_tile=2.2)
    hv_top = z_g + 2.18
    add_box(bm, pf, bu0 + 0.04, bv0, z_g + 0.93, bu1 - 0.04, bv0 + 0.05, hv_top, m_oak_d, 2.2)
    add_box(bm, pf, bu0 + 0.04, bv0 + 0.05, z_g + 0.93, bu0 + 0.10, bv0 + 0.36, hv_top, m_oak_d, 2.2)
    add_box(bm, pf, bu1 - 0.10, bv0 + 0.05, z_g + 0.93, bu1 - 0.04, bv0 + 0.36, hv_top, m_oak_d, 2.2)
    for sz in (z_g + 1.32, z_g + 1.72):
        add_box(bm, pf, bu0 + 0.10, bv0 + 0.05, sz, bu1 - 0.10, bv0 + 0.34, sz + 0.032, m_oak_h, 2.0)
        for vu in (bu0 + 0.38, bu0 + 0.78, bu0 + 1.22, bu0 + 1.62):
            add_cyl(bm, pf, vu, bv0 + 0.20, 0.045, 0.070, sz + 0.032, sz + 0.14, m_delft_full, 10)
            add_cyl(bm, pf, vu, bv0 + 0.20, 0.070, 0.032, sz + 0.14, sz + 0.24, m_delft_full, 10)
    for mu in (bu0 + 0.08, bu0 + 0.70, bu0 + 1.30, bu1 - 0.08):
        add_box(bm, pf, mu - 0.024, bv0 + 0.34, z_g + 0.93, mu + 0.024, bv0 + 0.38, hv_top, m_oak_d, 2.2)
    add_box(bm, pf, bu0 + 0.10, bv0 + 0.355, z_g + 0.96, bu1 - 0.10, bv0 + 0.368, hv_top - 0.04, m_glass, 1.5)
    add_box(bm, pf, bu0 - 0.02, bv0, hv_top, bu1 + 0.02, bv0 + 0.42, hv_top + 0.07, m_oak_d, 2.2)
    add_bev(bm, pf, bu0 - 0.07, bv0, hv_top + 0.07, bu1 + 0.07, bv0 + 0.47, hv_top + 0.14, inset=0.02, mat_idx=m_oak_d, uv_tile=2.2)

    # 6. CONTEMPORARY "BŁĘKITNA LAGUNA" LOUNGE SETUP (TikTok cz. 1, 18-20s):
    #    Two light-wood square tables + 6 contemporary navy-blue upholstered armchairs around them
    m_light_top = _m(mat_idx, "wood_desk", "oak_honey")

    def _add_lounge_armchair(cu: float, cv: float, facing: str):
        """Contemporary navy-blue upholstered lounge armchair (Błękitna Laguna)."""
        rot_map = {"N": (1.0, 0.0, 0.0, 1.0), "S": (-1.0, 0.0, 0.0, -1.0),
                   "E": (0.0, 1.0, -1.0, 0.0), "W": (0.0, -1.0, 1.0, 0.0)}
        c00, c01, c10, c11 = rot_map[facing]

        def lbox(lx0, ly0, lz0, lx1, ly1, lz1, mat_i):
            pts = [
                (cu + lx0 * c00 + ly0 * c01, cv + lx0 * c10 + ly0 * c11),
                (cu + lx1 * c00 + ly0 * c01, cv + lx1 * c10 + ly0 * c11),
                (cu + lx1 * c00 + ly1 * c01, cv + lx1 * c10 + ly1 * c11),
                (cu + lx0 * c00 + ly1 * c01, cv + lx0 * c10 + ly1 * c11),
            ]
            u_a, u_b = min(p[0] for p in pts), max(p[0] for p in pts)
            v_a, v_b = min(p[1] for p in pts), max(p[1] for p in pts)
            add_box(bm, pf, u_a, v_a, lz0, u_b, v_b, lz1, mat_i, 1.4)

        # 4 slim dark legs
        for sx in (-0.23, 0.23):
            for sy in (-0.23, 0.23):
                lbox(sx - 0.018, sy - 0.018, z_g, sx + 0.018, sy + 0.018, z_g + 0.36, m_iron)
        # Plush navy-blue seat cushion, curved back & padded side armrests
        lbox(-0.28, -0.27, z_g + 0.36, 0.28, 0.27, z_g + 0.47, m_blue)
        lbox(-0.29, -0.28, z_g + 0.46, 0.29, -0.18, z_g + 0.84, m_blue)
        lbox(-0.30, -0.26, z_g + 0.46, -0.22, 0.22, z_g + 0.65, m_blue)
        lbox(0.22, -0.26, z_g + 0.46, 0.30, 0.22, z_g + 0.65, m_blue)

    tz_top = z_g + 0.74
    for tc_u in (29.55, 31.15):
        tc_v = 9.55
        # Light laminated/birch square café table + slender dark pedestal base
        add_bev(bm, pf, tc_u - 0.46, tc_v - 0.46, tz_top - 0.032, tc_u + 0.46, tc_v + 0.46, tz_top,
                inset=0.012, mat_idx=m_light_top, uv_tile=1.4)
        add_cyl(bm, pf, tc_u, tc_v, 0.038, 0.038, z_g + 0.03, tz_top - 0.03, m_iron, 10)
        add_cyl(bm, pf, tc_u, tc_v, 0.26, 0.22, z_g, z_g + 0.035, m_iron, 14)
        # Small Delft blue ceramic vase centerpiece
        add_cyl(bm, pf, tc_u, tc_v, 0.045, 0.068, tz_top + 0.002, tz_top + 0.14, m_delft_full, 12)
        add_cyl(bm, pf, tc_u, tc_v, 0.068, 0.036, tz_top + 0.14, tz_top + 0.21, m_delft_full, 12)

        _add_lounge_armchair(tc_u, tc_v - 0.72, "N")
        _add_lounge_armchair(tc_u, tc_v + 0.72, "S")
    _add_lounge_armchair(28.75, 9.55, "E")
    _add_lounge_armchair(31.95, 9.55, "W")


# =============================================================================
# ROOM 2: FIREPLACE HALL (KOMINK — Wielka Sala Kominkowa z Filarem)
# Bounds: u = 41.95 .. 50.63, v = 5.52 .. 16.23, z = 0.35 .. 3.25
# =============================================================================
def _build_fireplace_hall(bm, pf, z_g: float, z_ceil: float, mat_idx: dict, helpers: dict):
    add_box = helpers["add_box_uv"]
    add_bev = helpers["add_beveled_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]
    add_ring = helpers["add_ring_uv"]
    add_disc = helpers["add_disc_uv"]
    add_arch = helpers["add_arch_band_uv"]
    add_rad = helpers["add_radiator"]

    m_white = _m(mat_idx, "plaster_white")
    m_sand = _m(mat_idx, "sandstone")
    m_marble = _m(mat_idx, "marble_white")
    m_oak_d = _m(mat_idx, "oak_dark")
    m_oak_h = _m(mat_idx, "oak_honey")
    m_coffer = _m(mat_idx, "wood_ceiling_coffer", "oak_dark")
    m_brick = _m(mat_idx, "brick_gothic")
    m_iron = _m(mat_idx, "wrought_iron")
    m_brass = _m(mat_idx, "brass")
    m_lamp = _m(mat_idx, "lamp_warm")
    m_red = _m(mat_idx, "chair_red")
    m_terra = _m(mat_idx, "plaster_terracotta")
    m_steel = _m(mat_idx, "steel_lab")
    m_port = _m(mat_idx, "portrait_frame", "portraits_gallery")
    m_gal = _m(mat_idx, "portraits_gallery", "portrait_frame")

    u0, u1 = 41.98, 50.60
    v0, v1 = 5.55, 16.20
    z_base_h = z_g + 0.16
    z_dado_h = z_g + 1.44
    z_rail_h = z_g + 1.53

    # 1. DARK OAK WALL PANELING (BOAZERIA) WITH 3D RECESSED FRAME MOLDINGS (clean lengthwise grain!)
    def add_boazeria_seg(axis: str, wall_c: float, sign: float, sa: float, sb: float, with_pilasters: bool = True):
        length = sb - sa
        if length < 0.20:
            return
        c_bk0, c_bk1 = min(wall_c, wall_c + sign * 0.030), max(wall_c, wall_c + sign * 0.030)
        c_fr0, c_fr1 = min(wall_c, wall_c + sign * 0.056), max(wall_c, wall_c + sign * 0.056)
        c_bs0, c_bs1 = min(wall_c, wall_c + sign * 0.068), max(wall_c, wall_c + sign * 0.068)
        c_rl0, c_rl1 = min(wall_c, wall_c + sign * 0.085), max(wall_c, wall_c + sign * 0.085)

        n_panels = max(1, int(round(length / 0.95)))
        step = length / n_panels

        if axis == "u":
            add_box(bm, pf, sa, c_bs0, z_g, sb, c_bs1, z_base_h, m_oak_d, 2.2)
            add_box(bm, pf, sa, c_bk0, z_base_h, sb, c_bk1, z_dado_h, m_oak_d, 2.2)
            add_box(bm, pf, sa, c_rl0, z_dado_h, sb, c_rl1, z_rail_h, m_oak_d, 2.2)
            add_box(bm, pf, sa, c_fr0, z_base_h, sb, c_fr1, z_base_h + 0.11, m_oak_d, 2.2)
            add_box(bm, pf, sa, c_fr0, z_dado_h - 0.11, sb, c_fr1, z_dado_h, m_oak_d, 2.2)
            for i in range(n_panels + 1):
                ps = sa + i * step
                add_box(bm, pf, ps - 0.055, c_fr0, z_base_h, ps + 0.055, c_fr1, z_dado_h, m_oak_d, 2.2)
                if i < n_panels:
                    pa, pb = ps + 0.12, ps + step - 0.12
                    if pb > pa + 0.08:
                        add_box(bm, pf, pa, c_bk0, z_base_h + 0.18, pb, c_fr1 - (0.012 if sign > 0 else 0.0), z_dado_h - 0.18, m_oak_h, 2.0)
            if with_pilasters and length >= 1.8:
                for p_s in (sa + 0.14, sb - 0.14):
                    add_box(bm, pf, p_s - 0.09, c_fr0, z_rail_h, p_s + 0.09, c_fr1, z_ceil - 0.24, m_oak_d, 2.2)
        else:
            add_box(bm, pf, c_bs0, sa, z_g, c_bs1, sb, z_base_h, m_oak_d, 2.2)
            add_box(bm, pf, c_bk0, sa, z_base_h, c_bk1, sb, z_dado_h, m_oak_d, 2.2)
            add_box(bm, pf, c_rl0, sa, z_dado_h, c_rl1, sb, z_rail_h, m_oak_d, 2.2)
            add_box(bm, pf, c_fr0, sa, z_base_h, c_fr1, sb, z_base_h + 0.11, m_oak_d, 2.2)
            add_box(bm, pf, c_fr0, sa, z_dado_h - 0.11, c_fr1, sb, z_dado_h, m_oak_d, 2.2)
            for i in range(n_panels + 1):
                ps = sa + i * step
                add_box(bm, pf, c_fr0, ps - 0.055, z_base_h, c_fr1, ps + 0.055, z_dado_h, m_oak_d, 2.2)
                if i < n_panels:
                    pa, pb = ps + 0.12, ps + step - 0.12
                    if pb > pa + 0.08:
                        add_box(bm, pf, c_bk0, pa, z_base_h + 0.18, c_fr1 - (0.012 if sign > 0 else 0.0), pb, z_dado_h - 0.18, m_oak_h, 2.0)
            if with_pilasters and length >= 1.8:
                for p_s in (sa + 0.14, sb - 0.14):
                    add_box(bm, pf, c_fr0, p_s - 0.09, z_rail_h, c_fr1, p_s + 0.09, z_ceil - 0.24, m_oak_d, 2.2)

    add_boazeria_seg("v", 42.61, 1.0, v0 + 0.25, 6.80, with_pilasters=False)
    add_boazeria_seg("v", 42.61, 1.0, 8.84, 9.62, with_pilasters=False)
    add_boazeria_seg("v", 42.61, 1.0, 12.72, 14.95, with_pilasters=True)

    add_boazeria_seg("u", v0 + 0.02, 1.0, u0 + 0.05, 43.46, with_pilasters=False)
    add_boazeria_seg("u", v0 + 0.02, 1.0, 44.84, 48.44, with_pilasters=True)
    add_boazeria_seg("u", v0 + 0.02, 1.0, 49.74, u1 - 0.05, with_pilasters=False)

    add_boazeria_seg("u", v1 - 0.02, -1.0, u0 + 0.05, 42.94, with_pilasters=False)
    add_boazeria_seg("u", v1 - 0.02, -1.0, 44.90, 48.14, with_pilasters=True)
    add_boazeria_seg("u", v1 - 0.02, -1.0, 50.16, u1 - 0.05, with_pilasters=False)

    add_boazeria_seg("v", u1 - 0.02, -1.0, v0 + 0.05, 6.08, with_pilasters=False)
    add_boazeria_seg("v", u1 - 0.02, -1.0, 8.26, 9.53, with_pilasters=False)
    add_boazeria_seg("v", u1 - 0.02, -1.0, 11.74, 13.04, with_pilasters=False)
    add_boazeria_seg("v", u1 - 0.02, -1.0, 15.14, v1 - 0.05, with_pilasters=False)

    for w_ctr, w_w in [(7.10, 1.60), (10.65, 1.54), (14.09, 1.67)]:
        add_box(bm, pf, u1 - 0.07, w_ctr - w_w * 0.52, z_g, u1 - 0.01, w_ctr + w_w * 0.52, 0.91, m_oak_d, 2.2)
        add_box(bm, pf, u1 - 0.14, w_ctr - w_w * 0.56, 0.90, u1 + 0.02, w_ctr + w_w * 0.56, 0.96, m_oak_d, 2.2)
        add_rad(bm, pf, "v", u1 - 0.15, w_ctr, z_g, m_steel, length=1.24)
        _add_window_drapery(bm, pf, helpers, "v", u1 - 0.03, -1.0, w_ctr, w_w, z_g + 0.04, 2.72, m_red, m_brass)

    _add_door_casing(bm, pf, helpers, "v", u0 + 0.02, 1.0, 7.81, 1.84, z_g, 2.45, m_oak_d)
    _add_door_casing(bm, pf, helpers, "u", v0 + 0.02, 1.0, 44.16, 1.16, z_g, 2.45, m_oak_d)
    _add_door_casing(bm, pf, helpers, "u", v0 + 0.02, 1.0, 49.09, 1.10, z_g, 2.45, m_oak_d)
    _add_door_casing(bm, pf, helpers, "u", v1 - 0.02, -1.0, 43.92, 1.76, z_g, 2.45, m_oak_d)
    _add_door_casing(bm, pf, helpers, "u", v1 - 0.02, -1.0, 49.16, 1.84, z_g, 2.45, m_oak_d)

    # 2. MONUMENTAL SCULPTED SANDSTONE RENAISSANCE/BAROQUE FIREPLACE
    v_fc = 11.30
    u_wall = u0 + 0.02
    u_fb_back = u_wall + 0.04
    u_jamb_front = u_wall + 0.72
    z_hearth = z_g + 0.08
    z_fb_top = z_g + 1.32
    z_mantel_bot = z_g + 1.54
    z_mantel_top = z_g + 1.68

    # A) Raised stone hearth slab with beveled curb edge
    add_box(bm, pf, u_wall, v_fc - 1.52, z_g, u_wall + 1.32, v_fc + 1.52, z_hearth - 0.02, m_sand, 1.5)
    add_bev(bm, pf, u_wall, v_fc - 1.55, z_hearth - 0.02, u_wall + 1.36, v_fc + 1.55, z_hearth, inset=0.025, mat_idx=m_sand, uv_tile=1.5)

    # B) Recessed brick firebox + cast-iron fireback + wrought-iron andirons & stacked oak logs
    fb_hw = 0.68
    add_box(bm, pf, u_wall, v_fc - fb_hw - 0.08, z_hearth, u_fb_back + 0.14, v_fc + fb_hw + 0.08, z_fb_top + 0.10, m_brick, 1.4)
    add_box(bm, pf, u_fb_back + 0.14, v_fc - fb_hw - 0.12, z_hearth, u_jamb_front - 0.06, v_fc - fb_hw, z_fb_top + 0.08, m_brick, 1.4)
    add_box(bm, pf, u_fb_back + 0.14, v_fc + fb_hw, z_hearth, u_jamb_front - 0.06, v_fc + fb_hw + 0.12, z_fb_top + 0.08, m_brick, 1.4)
    add_box(bm, pf, u_fb_back + 0.14, v_fc - 0.44, z_hearth + 0.02, u_fb_back + 0.18, v_fc + 0.44, z_hearth + 0.78, m_iron, 1.0)
    for side in (-1.0, 1.0):
        av = v_fc + side * 0.36
        add_box(bm, pf, u_fb_back + 0.22, av - 0.024, z_hearth + 0.08, u_jamb_front - 0.06, av + 0.024, z_hearth + 0.12, m_iron, 0.6)
        add_box(bm, pf, u_jamb_front - 0.12, av - 0.09, z_hearth, u_jamb_front - 0.04, av + 0.09, z_hearth + 0.10, m_iron, 0.6)
        add_cyl(bm, pf, u_jamb_front - 0.08, av, 0.026, 0.020, z_hearth + 0.10, z_hearth + 0.46, m_iron, 10)
        add_cyl(bm, pf, u_jamb_front - 0.08, av, 0.042, 0.042, z_hearth + 0.46, z_hearth + 0.53, m_brass, 12)
    for gu in (u_fb_back + 0.28, u_fb_back + 0.40, u_fb_back + 0.52):
        add_box(bm, pf, gu - 0.015, v_fc - 0.42, z_hearth + 0.11, gu + 0.015, v_fc + 0.42, z_hearth + 0.14, m_iron, 0.6)
    add_box(bm, pf, u_fb_back + 0.26, v_fc - 0.34, z_hearth + 0.01, u_fb_back + 0.52, v_fc + 0.34, z_hearth + 0.06, m_terra, 0.8)
    add_box(bm, pf, u_fb_back + 0.30, v_fc - 0.24, z_hearth + 0.04, u_fb_back + 0.48, v_fc + 0.24, z_hearth + 0.08, m_lamp, 0.6)
    for lu, lz, lr in [
        (u_fb_back + 0.32, z_hearth + 0.20, 0.065),
        (u_fb_back + 0.46, z_hearth + 0.20, 0.062),
        (u_fb_back + 0.39, z_hearth + 0.30, 0.058),
    ]:
        add_box(bm, pf, lu - lr, v_fc - 0.38, lz - lr * 0.85, lu + lr, v_fc + 0.38, lz + lr * 0.85, m_oak_d, 1.4)
        add_box(bm, pf, lu - lr * 0.8, v_fc - 0.39, lz - lr * 0.7, lu + lr * 0.8, v_fc - 0.375, lz + lr * 0.7, m_oak_h, 1.0)
        add_box(bm, pf, lu - lr * 0.8, v_fc + 0.375, lz - lr * 0.7, lu + lr * 0.8, v_fc + 0.39, lz + lr * 0.7, m_oak_h, 1.0)

    # C) Monumental Fluted Sandstone Jambs & Scrolled Corbel Consoles
    for side in (-1.0, 1.0):
        jv_in = v_fc + side * fb_hw
        jv_out = v_fc + side * 1.28
        ja, jb = min(jv_in, jv_out), max(jv_in, jv_out)
        jc = 0.5 * (ja + jb)
        add_box(bm, pf, u_wall, ja, z_hearth, u_jamb_front, jb, z_mantel_bot, m_sand, 1.5)
        add_box(bm, pf, u_wall, ja - 0.04, z_hearth, u_jamb_front + 0.07, jb + 0.04, z_hearth + 0.24, m_sand, 1.5)
        add_bev(bm, pf, u_wall, ja - 0.05, z_hearth + 0.24, u_jamb_front + 0.08, jb + 0.05, z_hearth + 0.31, inset=0.025, mat_idx=m_sand, uv_tile=1.5)
        for fi in range(4):
            fv = ja + 0.10 + fi * ((jb - ja - 0.20) / 3.0)
            add_box(bm, pf, u_jamb_front, fv - 0.024, z_hearth + 0.32, u_jamb_front + 0.040, fv + 0.024, z_mantel_bot - 0.22, m_sand, 1.4)
        add_box(bm, pf, u_jamb_front, jc - 0.16, z_mantel_bot - 0.30, u_jamb_front + 0.09, jc + 0.16, z_mantel_bot - 0.16, m_sand, 1.4)
        add_box(bm, pf, u_jamb_front, jc - 0.19, z_mantel_bot - 0.16, u_jamb_front + 0.16, jc + 0.19, z_mantel_bot, m_sand, 1.4)

    # D) Carved Sandstone Lintels, Dentil Frieze, Keystone & Projecting Mantel Shelf
    add_box(bm, pf, u_wall, v_fc - fb_hw - 0.04, z_fb_top, u_jamb_front + 0.02, v_fc + fb_hw + 0.04, z_mantel_bot, m_sand, 1.5)
    add_arch(bm, pf, "v", u_jamb_front - 0.04, u_jamb_front + 0.06, v_fc, z_fb_top - 0.18,
             fb_hw - 0.04, 0.22, fb_hw + 0.08, 0.34, m_sand, segs=12, a_start=0.15 * math.pi, a_end=0.85 * math.pi, uv_tile=1.4)
    add_box(bm, pf, u_jamb_front, v_fc - 0.12, z_fb_top - 0.04, u_jamb_front + 0.10, v_fc + 0.12, z_mantel_bot + 0.02, m_sand, 1.2)
    dv = v_fc - 1.22
    while dv <= v_fc + 1.22:
        add_box(bm, pf, u_jamb_front + 0.02, dv - 0.035, z_mantel_bot - 0.09, u_jamb_front + 0.09, dv + 0.035, z_mantel_bot, m_sand, 1.2)
        dv += 0.14
    add_box(bm, pf, u_wall, v_fc - 1.34, z_mantel_bot, u_jamb_front + 0.16, v_fc + 1.34, z_mantel_bot + 0.06, m_sand, 1.5)
    add_bev(bm, pf, u_wall, v_fc - 1.40, z_mantel_bot + 0.06, u_jamb_front + 0.24, v_fc + 1.40, z_mantel_top, inset=0.025, mat_idx=m_sand, uv_tile=1.5)

    # Brass mantel candlesticks + antique mantel clock
    for cv in (v_fc - 0.96, v_fc + 0.96):
        add_cyl(bm, pf, u_jamb_front + 0.06, cv, 0.060, 0.024, z_mantel_top, z_mantel_top + 0.08, m_brass, 12)
        add_cyl(bm, pf, u_jamb_front + 0.06, cv, 0.018, 0.020, z_mantel_top + 0.08, z_mantel_top + 0.24, m_brass, 10)
        add_cyl(bm, pf, u_jamb_front + 0.06, cv, 0.042, 0.028, z_mantel_top + 0.24, z_mantel_top + 0.27, m_brass, 10)
        add_cyl(bm, pf, u_jamb_front + 0.06, cv, 0.014, 0.014, z_mantel_top + 0.27, z_mantel_top + 0.36, m_white, 10)
    add_box(bm, pf, u_jamb_front - 0.02, v_fc - 0.17, z_mantel_top, u_jamb_front + 0.12, v_fc + 0.17, z_mantel_top + 0.24, m_oak_d, 1.6)
    add_ring(bm, pf, "v", u_jamb_front + 0.11, u_jamb_front + 0.145, v_fc, z_mantel_top + 0.13, 0.060, 0.060, 0.078, 0.078, m_brass, segs=16, uv_tile=0.8)
    add_disc(bm, pf, "v", u_jamb_front + 0.132, v_fc, z_mantel_top + 0.13, 0.060, 0.060, m_white, segs=16, outward_sign=1.0, fit_uv=False)

    # E) COHESIVE SCULPTED RENAISSANCE SANDSTONE OVERMANTEL (NO donuts/discs — proper architectural tabernacle!)
    z_ov_bot = z_mantel_top
    z_ov_top = z_ceil - 0.32
    u_ov_face = u_wall + 0.68
    # Recessed sandstone overmantel plinth & core backing
    add_box(bm, pf, u_wall, v_fc - 1.12, z_ov_bot, u_ov_face + 0.02, v_fc + 1.12, z_ov_bot + 0.08, m_sand, 1.5)
    add_box(bm, pf, u_wall, v_fc - 1.02, z_ov_bot + 0.08, u_ov_face, v_fc + 1.02, z_ov_top, m_sand, 1.5)
    # Flanking fluted sandstone pilasters with Attic bases, capitals & smooth curved S-scroll side volutes!
    for side in (-1.0, 1.0):
        pv = v_fc + side * 0.88
        add_box(bm, pf, u_ov_face - 0.04, pv - 0.15, z_ov_bot + 0.08, u_ov_face + 0.11, pv + 0.15, z_ov_bot + 0.18, m_sand, 1.4)
        add_box(bm, pf, u_ov_face - 0.04, pv - 0.12, z_ov_bot + 0.18, u_ov_face + 0.08, pv + 0.12, z_ov_top - 0.12, m_sand, 1.4)
        add_box(bm, pf, u_ov_face - 0.04, pv - 0.16, z_ov_top - 0.12, u_ov_face + 0.12, pv + 0.16, z_ov_top, m_sand, 1.4)
        # Smooth continuous curved S-scroll sandstone side cheek volute (10-point extruded profile!)
        v_base = v_fc + side * 1.00
        vol_pts = [
            (v_base, z_ov_bot + 0.08),
            (v_base + side * 0.28, z_ov_bot + 0.08),
            (v_base + side * 0.26, z_ov_bot + 0.20),
            (v_base + side * 0.21, z_ov_bot + 0.34),
            (v_base + side * 0.15, z_ov_bot + 0.50),
            (v_base + side * 0.11, z_ov_bot + 0.66),
            (v_base + side * 0.08, z_ov_top - 0.08),
            (v_base, z_ov_top - 0.04),
        ]
        if side < 0:
            vol_pts.reverse()
        _add_extruded_vz_profile(bm, pf, u_ov_face - 0.10, u_ov_face + 0.04, vol_pts, m_sand, uv_tile=1.4)

    # Recessed Renaissance inner overmantel frame (stepped sandstone surround + gilt fillet + antique mirror panel)
    add_box(bm, pf, u_ov_face - 0.02, v_fc - 0.68, z_ov_bot + 0.16, u_ov_face + 0.06, v_fc + 0.68, z_ov_top - 0.14, m_oak_d, 2.0)
    # Gilt-brass inner beaded molding frame
    ov_in_w, ov_in_zb, ov_in_zt = 0.58, z_ov_bot + 0.24, z_ov_top - 0.22
    add_box(bm, pf, u_ov_face + 0.04, v_fc - ov_in_w - 0.035, ov_in_zb - 0.035, u_ov_face + 0.085, v_fc + ov_in_w + 0.035, ov_in_zb, m_brass, 1.0)
    add_box(bm, pf, u_ov_face + 0.04, v_fc - ov_in_w - 0.035, ov_in_zt, u_ov_face + 0.085, v_fc + ov_in_w + 0.035, ov_in_zt + 0.035, m_brass, 1.0)
    add_box(bm, pf, u_ov_face + 0.04, v_fc - ov_in_w - 0.035, ov_in_zb, u_ov_face + 0.085, v_fc - ov_in_w, ov_in_zt, m_brass, 1.0)
    add_box(bm, pf, u_ov_face + 0.04, v_fc + ov_in_w, ov_in_zb, u_ov_face + 0.085, v_fc + ov_in_w + 0.035, ov_in_zt, m_brass, 1.0)
    # Recessed bevel-framed antique mirror / classical heraldic relief field
    add_box(bm, pf, u_ov_face + 0.04, v_fc - ov_in_w, ov_in_zb, u_ov_face + 0.065, v_fc + ov_in_w, ov_in_zt, m_steel, 1.2)
    # Overmantel crowning molded cornice + clean Renaissance triangular pediment + central stone finial
    add_box(bm, pf, u_wall, v_fc - 1.16, z_ov_top, u_ov_face + 0.14, v_fc + 1.16, z_ov_top + 0.08, m_sand, 1.5)
    add_bev(bm, pf, u_wall, v_fc - 1.20, z_ov_top + 0.08, u_ov_face + 0.18, v_fc + 1.20, z_ov_top + 0.14, inset=0.02, mat_idx=m_sand, uv_tile=1.5)
    ped_pts = [
        (v_fc - 0.96, z_ov_top + 0.14),
        (v_fc + 0.96, z_ov_top + 0.14),
        (v_fc, z_ceil - 0.03),
    ]
    _add_extruded_vz_profile(bm, pf, u_ov_face - 0.12, u_ov_face + 0.12, ped_pts, m_sand, uv_tile=1.5)

    # 3. DRESSED CENTRAL STRUCTURAL PILLAR (u=46.30..46.64, v=10.73..11.17)
    pu0, pu1 = 46.28, 46.66
    pv0, pv1 = 10.71, 11.19
    add_box(bm, pf, pu0 - 0.05, pv0 - 0.05, z_g, pu1 + 0.05, pv1 + 0.05, z_g + 0.24, m_oak_d, 2.2)
    add_bev(bm, pf, pu0 - 0.06, pv0 - 0.06, z_g + 0.24, pu1 + 0.06, pv1 + 0.06, z_g + 0.32, inset=0.025, mat_idx=m_oak_d, uv_tile=2.2)
    add_box(bm, pf, pu0 - 0.02, pv0 - 0.02, z_g + 0.32, pu1 + 0.02, pv1 + 0.02, z_dado_h, m_oak_d, 2.2)
    add_box(bm, pf, pu0 - 0.05, pv0 - 0.05, z_dado_h, pu1 + 0.05, pv1 + 0.05, z_rail_h, m_oak_d, 2.2)
    add_box(bm, pf, pu0 - 0.04, pv0 - 0.04, z_ceil - 0.36, pu1 + 0.04, pv1 + 0.04, z_ceil - 0.26, m_white, 1.5)
    add_box(bm, pf, pu0 - 0.09, pv0 - 0.09, z_ceil - 0.26, pu1 + 0.09, pv1 + 0.09, z_ceil - 0.16, m_white, 1.5)

    # 4. FULL DARK-OAK COFFERED CEILING SOFFIT (NO FLOOR PARQUET!) + LENGTHWISE BEAMS & SLENDER CHANDELIERS
    # Solid dark-oak ceiling soffit slab covering entire ceiling underside (hides F1 parquet_oak slab completely!)
    add_box(bm, pf, u0 + 0.01, v0 + 0.01, z_ceil - 0.016, u1 - 0.01, v1 - 0.01, z_ceil - 0.002, m_coffer, 2.6)

    # Perimeter oak & plaster crown cornice
    for tz0, tz1, proj, mat_c in [
        (z_ceil - 0.24, z_ceil - 0.15, 0.08, m_coffer),
        (z_ceil - 0.15, z_ceil - 0.07, 0.16, m_white),
        (z_ceil - 0.07, z_ceil - 0.016, 0.24, m_coffer),
    ]:
        add_box(bm, pf, u0 + 0.02, v0 + 0.02, tz0, u1 - 0.02, v0 + 0.02 + proj, tz1, mat_c, 2.4)
        add_box(bm, pf, u0 + 0.02, v1 - 0.02 - proj, tz0, u1 - 0.02, v1 - 0.02, tz1, mat_c, 2.4)
        add_box(bm, pf, u0 + 0.02, v0 + 0.02 + proj, tz0, u0 + 0.02 + proj, v1 - 0.02 - proj, tz1, mat_c, 2.4)
        add_box(bm, pf, u1 - 0.02 - proj, v0 + 0.02 + proj, tz0, u1 - 0.02, v1 - 0.02 - proj, tz1, mat_c, 2.4)

    # Main central longitudinal oak girder passing through pillar (u = 46.47)
    add_box(bm, pf, 46.31, v0 + 0.05, z_ceil - 0.24, 46.63, v1 - 0.05, z_ceil - 0.016, m_coffer, 2.4)
    add_box(bm, pf, 46.26, v0 + 0.05, z_ceil - 0.08, 46.68, v1 - 0.05, z_ceil - 0.016, m_oak_d, 2.4)

    # Primary transverse oak ceiling beams
    for bv in (8.30, 10.95, 13.60):
        add_box(bm, pf, u0 + 0.05, bv - 0.14, z_ceil - 0.22, u1 - 0.05, bv + 0.14, z_ceil - 0.016, m_coffer, 2.4)
        add_box(bm, pf, u0 + 0.05, bv - 0.18, z_ceil - 0.07, u1 - 0.05, bv + 0.18, z_ceil - 0.016, m_oak_d, 2.4)

    # Secondary longitudinal coffer ribs splitting West & East bays into recessed coffers
    for bu in (44.20, 48.55):
        add_box(bm, pf, bu - 0.075, v0 + 0.08, z_ceil - 0.12, bu + 0.075, v1 - 0.08, z_ceil - 0.016, m_coffer, 2.4)

    # 6 Slender 8-arm Baroque Brass Chandeliers
    for chu, chv in [(44.20, 6.95), (48.55, 6.95), (44.20, 14.90), (48.55, 14.90)]:
        _add_ornate_chandelier(bm, pf, helpers, chu, chv, z_ceil, m_brass, m_lamp, m_white,
                               radius=0.45, arms=8, drop=0.64, with_rosette=False)
    for chu, chv in [(44.20, 11.30), (48.55, 11.30)]:
        _add_ornate_chandelier(bm, pf, helpers, chu, chv, z_ceil, m_brass, m_lamp, m_white,
                               radius=0.48, arms=8, drop=0.64, with_rosette=True)

    # 5. FIRESIDE SALON SEATING GROUP
    add_box(bm, pf, 43.45, 9.55, z_g + 0.015, 45.45, 13.05, z_g + 0.023, m_red, 1.8)
    add_box(bm, pf, 43.55, 9.65, z_g + 0.016, 45.35, 9.75, z_g + 0.025, m_brass, 1.0)
    add_box(bm, pf, 43.55, 12.85, z_g + 0.016, 45.35, 12.95, z_g + 0.025, m_brass, 1.0)
    add_box(bm, pf, 43.55, 9.75, z_g + 0.016, 43.65, 12.85, z_g + 0.025, m_brass, 1.0)
    add_box(bm, pf, 45.25, 9.75, z_g + 0.016, 45.35, 12.85, z_g + 0.025, m_brass, 1.0)

    _add_salon_chair(bm, pf, helpers, 44.55, 10.12, z_g + 0.023, "W", m_oak_d, m_red, armchair=True)
    _add_salon_chair(bm, pf, helpers, 44.55, 12.48, z_g + 0.023, "W", m_oak_d, m_red, armchair=True)

    st_u, st_v = 44.62, 11.30
    st_z = z_g + 0.68
    add_box(bm, pf, st_u - 0.24, st_v - 0.04, z_g + 0.023, st_u + 0.24, st_v + 0.04, z_g + 0.08, m_oak_d, 1.8)
    add_box(bm, pf, st_u - 0.04, st_v - 0.24, z_g + 0.023, st_u + 0.04, st_v + 0.24, z_g + 0.08, m_oak_d, 1.8)
    _add_turned_leg(bm, pf, helpers, st_u, st_v, z_g + 0.08, st_z - 0.04, 0.072, m_oak_d)
    add_cyl(bm, pf, st_u, st_v, 0.38, 0.39, st_z - 0.04, st_z, m_coffer, 18)
    add_cyl(bm, pf, st_u, st_v, 0.33, 0.33, st_z, st_z + 0.005, m_oak_h, 18)
    add_cyl(bm, pf, st_u, st_v, 0.052, 0.020, st_z + 0.005, st_z + 0.14, m_brass, 12)
    add_cyl(bm, pf, st_u, st_v, 0.040, 0.052, st_z + 0.14, st_z + 0.22, m_brass, 12)

    # Carved oak console table cleanly in front of West wall face (u=42.61) & North of fireplace (v=13.30..14.80)
    add_bev(bm, pf, 42.70, 13.30, z_g + 0.76, 43.24, 14.80, z_g + 0.82, inset=0.015, mat_idx=m_coffer, uv_tile=2.2)
    add_box(bm, pf, 42.74, 13.35, z_g + 0.66, 43.20, 14.75, z_g + 0.76, m_oak_d, 2.2)
    for cu in (42.78, 43.16):
        for cv in (13.40, 14.70):
            _add_turned_leg(bm, pf, helpers, cu, cv, z_g, z_g + 0.66, 0.032, m_oak_d)
    for uv in (13.60, 14.50):
        add_cyl(bm, pf, 42.98, uv, 0.068, 0.098, z_g + 0.82, z_g + 0.98, m_marble, 12)
        add_cyl(bm, pf, 42.98, uv, 0.098, 0.048, z_g + 0.98, z_g + 1.08, m_marble, 12)

    # 6. FRAMED HISTORIC PAINTINGS WITH GILT FILLETS & PICTURE LIGHTS
    _add_framed_painting(bm, pf, helpers, "v", 42.63, 1.0, 14.05, z_g + 2.08, 1.28, 0.88, m_oak_d, m_brass, m_gal)
    _add_framed_painting(bm, pf, helpers, "v", 42.63, 1.0, 9.24, z_g + 2.08, 0.62, 0.84, m_oak_d, m_brass, m_port)
    _add_framed_painting(bm, pf, helpers, "u", v0 + 0.03, 1.0, 46.64, z_g + 2.10, 1.64, 0.94, m_oak_d, m_brass, m_gal)
    _add_framed_painting(bm, pf, helpers, "u", v1 - 0.03, -1.0, 46.52, z_g + 2.10, 1.64, 0.94, m_oak_d, m_brass, m_port)


def build_rooms(bm, pf, plans, graph, mat_idx, helpers):
    """Build upgraded representative interiors for Delft Tile Room (DELFT) and Fireplace Hall (KOMINK)."""
    levels = plans[0]["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])       # 0.35
    z_ceil_0 = float(levels["z_ceiling_0"]["value"])  # 3.25

    _build_delft_room(bm, pf, z_g, z_ceil_0, mat_idx, helpers)
    _build_fireplace_hall(bm, pf, z_g, z_ceil_0, mat_idx, helpers)
