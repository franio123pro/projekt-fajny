"""
Exterior Roofscape, Ornate Baroque Dormers, Eyebrow Dormers, Volute Gables & Corbelled Chimneys
for Pałac w Krzyżowicach (Powiatowy Zespół Szkół Nr 1).

Interface:
    def build_segment(bm, pf, plans, mat_idx, helpers):
"""
import math


# ---------------------------------------------------------------------------
# Internal geometry helpers (all in local palace (u, v, z) coordinates)
# ---------------------------------------------------------------------------

def _add_roof_quad_metric(bm, pf, p0, p1, p2, p3, mat_roof, uv_tile=2.0):
    """Add a 4-vertex roof face with crisp metric UVs (no stretching on any slope)."""
    uv_layer = bm.loops.layers.uv.verify()
    v0 = bm.verts.new(pf.pt(*p0))
    v1 = bm.verts.new(pf.pt(*p1))
    v2 = bm.verts.new(pf.pt(*p2))
    v3 = bm.verts.new(pf.pt(*p3))
    try:
        f = bm.faces.new((v0, v1, v2, v3))
    except ValueError:
        return None
    f.material_index = mat_roof
    # Measure bottom edge (span) and left edge (slope) in meters for exact metric UVs
    span_bot = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + (p1[2] - p0[2]) ** 2)
    span_top = math.sqrt((p2[0] - p3[0]) ** 2 + (p2[1] - p3[1]) ** 2 + (p2[2] - p3[2]) ** 2)
    slope_l = math.sqrt((p3[0] - p0[0]) ** 2 + (p3[1] - p0[1]) ** 2 + (p3[2] - p0[2]) ** 2)
    u_off = 0.5 * (span_bot - span_top)
    uvs = [
        (0.0, 0.0),
        (span_bot / uv_tile, 0.0),
        ((u_off + span_top) / uv_tile, slope_l / uv_tile),
        (u_off / uv_tile, slope_l / uv_tile),
    ]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    return f


def _add_roof_tri_metric(bm, pf, p0, p1, p2, mat_roof, uv_tile=2.0):
    """Add a 3-vertex hip/gable roof triangle with crisp metric UVs."""
    uv_layer = bm.loops.layers.uv.verify()
    v0 = bm.verts.new(pf.pt(*p0))
    v1 = bm.verts.new(pf.pt(*p1))
    v2 = bm.verts.new(pf.pt(*p2))
    try:
        f = bm.faces.new((v0, v1, v2))
    except ValueError:
        return None
    f.material_index = mat_roof
    base_l = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + (p1[2] - p0[2]) ** 2)
    mid = (0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]), 0.5 * (p0[2] + p1[2]))
    h_l = math.sqrt((p2[0] - mid[0]) ** 2 + (p2[1] - mid[1]) ** 2 + (p2[2] - mid[2]) ** 2)
    for loop, uv in zip(f.loops, [(0.0, 0.0), (base_l / uv_tile, 0.0), (0.5 * base_l / uv_tile, h_l / uv_tile)]):
        loop[uv_layer].uv = uv
    return f


def _add_smooth_extruded_strip(bm, pf, axis, c0, c1, profile_pts, mat_idx, uv_tile=1.5, smooth_sides=True):
    """Extrude a smooth continuous 2D ribbon/polygon defined by `profile_pts = [(s_a, s_b, z), ...]`
    from `c0` to `c1` along the normal axis ('u' -> normal along v; 'v' -> normal along u).
    Eliminates all stair-stepping on Baroque volutes and curved gables."""
    if len(profile_pts) < 2:
        return
    ca, cb = min(c0, c1), max(c0, c1)
    uv_l = bm.loops.layers.uv.verify()

    def mk_pt(s, c, z):
        return pf.pt(s, c, z) if axis == "u" else pf.pt(c, s, z)

    # Create vertex rings along the curve
    a0, b0, a1, b1 = [], [], [], []
    for sa, sb, z in profile_pts:
        s_lo, s_hi = (sa, sb) if sa <= sb else (sb, sa)
        a0.append(bm.verts.new(mk_pt(s_lo, ca, z)))
        b0.append(bm.verts.new(mk_pt(s_hi, ca, z)))
        a1.append(bm.verts.new(mk_pt(s_lo, cb, z)))
        b1.append(bm.verts.new(mk_pt(s_hi, cb, z)))

    dc = (cb - ca) / uv_tile
    for i in range(len(profile_pts) - 1):
        sa0, sb0, z0 = profile_pts[i]
        sa1, sb1, z1 = profile_pts[i + 1]
        s_lo0, s_hi0 = min(sa0, sb0), max(sa0, sb0)
        s_lo1, s_hi1 = min(sa1, sb1), max(sa1, sb1)
        # Front & back flat faces
        for verts, uvs in [
            ((a0[i], b0[i], b0[i + 1], a0[i + 1]),
             [(s_lo0 / uv_tile, z0 / uv_tile), (s_hi0 / uv_tile, z0 / uv_tile),
              (s_hi1 / uv_tile, z1 / uv_tile), (s_lo1 / uv_tile, z1 / uv_tile)]),
            ((b1[i], a1[i], a1[i + 1], b1[i + 1]),
             [(s_hi0 / uv_tile, z0 / uv_tile), (s_lo0 / uv_tile, z0 / uv_tile),
              (s_lo1 / uv_tile, z1 / uv_tile), (s_hi1 / uv_tile, z1 / uv_tile)]),
        ]:
            try:
                f = bm.faces.new(verts)
                f.material_index = mat_idx
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_l].uv = uv
            except ValueError:
                pass
        # Curved outer/inner edge faces
        len_hi = math.hypot(s_hi1 - s_hi0, z1 - z0) / uv_tile
        len_lo = math.hypot(s_lo1 - s_lo0, z1 - z0) / uv_tile
        for verts, seg_l in [
            ((b0[i], b1[i], b1[i + 1], b0[i + 1]), len_hi),
            ((a1[i], a0[i], a0[i + 1], a1[i + 1]), len_lo),
        ]:
            try:
                f = bm.faces.new(verts)
                f.material_index = mat_idx
                f.smooth = smooth_sides
                for loop, uv in zip(f.loops, [(0.0, 0.0), (dc, 0.0), (dc, seg_l), (0.0, seg_l)]):
                    loop[uv_l].uv = uv
            except ValueError:
                pass

    # Bottom and top end caps
    for verts in ((a0[0], a1[0], b1[0], b0[0]), (a0[-1], b0[-1], b1[-1], a1[-1])):
        try:
            fc = bm.faces.new(verts)
            fc.material_index = mat_idx
        except ValueError:
            pass


def _add_sloped_beam(bm, pf, p_start, p_end, half_w, half_h, mat_idx, uv_tile=1.5):
    """Build a 3D rectangular flashing / hip cap / valley strip running from p_start to p_end."""
    du = p_end[0] - p_start[0]
    dv = p_end[1] - p_start[1]
    dz = p_end[2] - p_start[2]
    horiz = math.hypot(du, dv)
    length = math.sqrt(du * du + dv * dv + dz * dz)
    if length < 1e-4:
        return
    if horiz > 1e-5:
        # Lateral unit vector perpendicular to horizontal projection
        lu, lv = -dv / horiz, du / horiz
    else:
        lu, lv = 1.0, 0.0

    def ring_at(p):
        u, v, z = p
        return [
            bm.verts.new(pf.pt(u - lu * half_w, v - lv * half_w, z - half_h)),
            bm.verts.new(pf.pt(u + lu * half_w, v + lv * half_w, z - half_h)),
            bm.verts.new(pf.pt(u + lu * half_w * 0.72, v + lv * half_w * 0.72, z + half_h)),
            bm.verts.new(pf.pt(u - lu * half_w * 0.72, v - lv * half_w * 0.72, z + half_h)),
        ]

    r0 = ring_at(p_start)
    r1 = ring_at(p_end)
    uv_l = bm.loops.layers.uv.verify()
    sl = length / uv_tile
    sw = (2.0 * half_w) / uv_tile
    sh = (2.0 * half_h) / uv_tile
    for i, dim in ((0, sw), (1, sh), (2, sw), (3, sh)):
        j = (i + 1) % 4
        try:
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        except ValueError:
            continue
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, [(0.0, 0.0), (dim, 0.0), (dim, sl), (0.0, sl)]):
            loop[uv_l].uv = uv
    for cap_vs in ((r0[3], r0[2], r0[1], r0[0]), (r1[0], r1[1], r1[2], r1[3])):
        try:
            fc = bm.faces.new(cap_vs)
            fc.material_index = mat_idx
        except ValueError:
            pass


def _add_ridge_tiles(bm, pf, axis, c_fixed, s0, s1, z_ridge, mat_zinc, helpers):
    """Profiled zinc ridge roll + overlapping ridge tile caps (gąsiory) along a ridge."""
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_box_uv = helpers["add_box_uv"]
    sa, sb = min(s0, s1), max(s0, s1)
    if axis == "u":
        # Continuous zinc ridge apron & beveled crest
        add_beveled_box_uv(bm, pf, sa, c_fixed - 0.17, z_ridge - 0.05, sb, c_fixed + 0.17, z_ridge + 0.13,
                           inset=0.075, mat_idx=mat_zinc, uv_tile=1.5)
        # Rhythmic overlapping gąsiory ridge ribs every 0.85 m
        s = sa + 0.25
        while s < sb - 0.20:
            add_box_uv(bm, pf, s - 0.035, c_fixed - 0.16, z_ridge - 0.02, s + 0.035, c_fixed + 0.16, z_ridge + 0.155,
                       mat_zinc, 1.0)
            s += 0.85
    else:
        add_beveled_box_uv(bm, pf, c_fixed - 0.17, sa, z_ridge - 0.05, c_fixed + 0.17, sb, z_ridge + 0.13,
                           inset=0.075, mat_idx=mat_zinc, uv_tile=1.5)
        s = sa + 0.25
        while s < sb - 0.20:
            add_box_uv(bm, pf, c_fixed - 0.16, s - 0.035, z_ridge - 0.02, c_fixed + 0.16, s + 0.035, z_ridge + 0.155,
                       mat_zinc, 1.0)
            s += 0.85


def _add_eaves_gutter_and_soffit(bm, pf, axis, edge_coord, wall_coord, s0, s1, z_eave, outward_sign,
                                 mat_zinc, mat_plaster, helpers):
    """Overhanging eaves soffit board, fascia, semicircular-profile zinc gutter (rynna) & gutter hooks."""
    add_box_uv = helpers["add_box_uv"]
    sa, sb = min(s0, s1), max(s0, s1)
    if axis == "u":
        # Solid underside soffit between wall and eave edge so looking up never reveals hollow roof
        v_in, v_out = min(wall_coord, edge_coord), max(wall_coord, edge_coord)
        add_box_uv(bm, pf, sa, v_in, z_eave - 0.09, sb, v_out, z_eave - 0.01, mat_plaster, 2.5)
        # Fascia board at outer eave edge
        add_box_uv(bm, pf, sa, edge_coord - 0.025, z_eave - 0.12, sb, edge_coord + 0.025, z_eave + 0.02, mat_zinc, 1.5)
        # Zinc eaves gutter trough (outer bead + bottom + back lip)
        gy = edge_coord + outward_sign * 0.085
        add_box_uv(bm, pf, sa, gy - 0.065, z_eave - 0.12, sb, gy + 0.065, z_eave - 0.01, mat_zinc, 1.5)
        add_box_uv(bm, pf, sa, gy + outward_sign * 0.065 - 0.018, z_eave - 0.03,
                   sb, gy + outward_sign * 0.065 + 0.018, z_eave + 0.025, mat_zinc, 1.5)
        # Gutter hanger brackets every 1.1 m
        s = sa + 0.35
        while s < sb - 0.25:
            add_box_uv(bm, pf, s - 0.014, min(edge_coord, gy + outward_sign * 0.075), z_eave - 0.135,
                       s + 0.014, max(edge_coord, gy + outward_sign * 0.075), z_eave - 0.105, mat_zinc, 1.0)
            s += 1.10
    else:
        u_in, u_out = min(wall_coord, edge_coord), max(wall_coord, edge_coord)
        add_box_uv(bm, pf, u_in, sa, z_eave - 0.09, u_out, sb, z_eave - 0.01, mat_plaster, 2.5)
        add_box_uv(bm, pf, edge_coord - 0.025, sa, z_eave - 0.12, edge_coord + 0.025, sb, z_eave + 0.02, mat_zinc, 1.5)
        gx = edge_coord + outward_sign * 0.085
        add_box_uv(bm, pf, gx - 0.065, sa, z_eave - 0.12, gx + 0.065, sb, z_eave - 0.01, mat_zinc, 1.5)
        add_box_uv(bm, pf, gx + outward_sign * 0.065 - 0.018, sa, z_eave - 0.03,
                   gx + outward_sign * 0.065 + 0.018, sb, z_eave + 0.025, mat_zinc, 1.5)
        s = sa + 0.35
        while s < sb - 0.25:
            add_box_uv(bm, pf, min(edge_coord, gx + outward_sign * 0.075), s - 0.014, z_eave - 0.135,
                       max(edge_coord, gx + outward_sign * 0.075), s + 0.014, z_eave - 0.105, mat_zinc, 1.0)
            s += 1.10


def _add_snow_guard_run(bm, pf, axis, coord_on_slope, z_on_slope, s0, s1, outward_sign,
                        mat_iron, helpers, skip_intervals=()):
    """Historic Silesian wrought-iron snow-guard rail (płotek przeciwśniegowy) along roof eaves,
    skipping dormer/turret intervals cleanly."""
    add_box_uv = helpers["add_box_uv"]
    # Split [s0, s1] around skip_intervals
    segs = [(min(s0, s1), max(s0, s1))]
    for ka, kb in skip_intervals:
        nxt = []
        for a, b in segs:
            if kb <= a or ka >= b:
                nxt.append((a, b))
            else:
                if a < ka - 0.25:
                    nxt.append((a, ka))
                if b > kb + 0.25:
                    nxt.append((kb, b))
        segs = nxt

    for a, b in segs:
        if b - a < 0.70:
            continue
        if axis == "u":
            # Two parallel horizontal guard bars + vertical wrought-iron brackets
            for dz_bar in (0.08, 0.17):
                add_box_uv(bm, pf, a, coord_on_slope - 0.014, z_on_slope + dz_bar - 0.014,
                           b, coord_on_slope + 0.014, z_on_slope + dz_bar + 0.014, mat_iron, 1.0)
            s = a + 0.20
            while s <= b - 0.15:
                add_box_uv(bm, pf, s - 0.012, coord_on_slope - 0.02, z_on_slope - 0.04,
                           s + 0.012, coord_on_slope + 0.02, z_on_slope + 0.20, mat_iron, 1.0)
                s += 1.35
        else:
            for dz_bar in (0.08, 0.17):
                add_box_uv(bm, pf, coord_on_slope - 0.014, a, z_on_slope + dz_bar - 0.014,
                           coord_on_slope + 0.014, b, z_on_slope + dz_bar + 0.014, mat_iron, 1.0)
            s = a + 0.20
            while s <= b - 0.15:
                add_box_uv(bm, pf, coord_on_slope - 0.02, s - 0.012, z_on_slope - 0.04,
                           coord_on_slope + 0.02, s + 0.012, z_on_slope + 0.20, mat_iron, 1.0)
                s += 1.35


# ---------------------------------------------------------------------------
# Main & Wing Slate Roofs (with Hip, Valleys, Soffits, Gutters & Snow Guards)
# ---------------------------------------------------------------------------

def _build_slate_roofs(bm, pf, z_eave, z_ridge_main, z_ridge_west, z_ridge_east, mat_idx, helpers):
    """Build authentic Krzyżowice broken-pitch (połacie łamane: 34° lower / ~47° upper, break 1.8m from eave)
    slate roofs calibrated to USTALENIA.md §3 LiDAR (eave 6.45 m, main & east ridge 12.85 m, west ridge 12.15 m)."""
    mat_slate = mat_idx["roof_slate"]
    mat_plaster = mat_idx["plaster_cream"]
    mat_zinc = mat_idx["zinc_gutter"]
    mat_iron = mat_idx["wrought_iron"]

    d_brk = 1.80
    dz_brk = d_brk * math.tan(math.radians(34.0))  # 1.214 m
    z_brk = z_eave + dz_brk                        # 7.664 m

    # 1. MAIN CORPS ROOF: u = 9.80..40.80, v = 0.08..12.22, ridge along u at vm = 6.15
    mu0, mu1 = 9.80, 40.80
    mv0, mv1 = 0.08, 12.22
    m_ov = 0.45
    mua, mub = mu0 - m_ov, mu1 + m_ov
    mva, mvb = mv0 - m_ov, mv1 + m_ov
    mvm = 0.5 * (mv0 + mv1)  # 6.15
    mv_bs = mva + d_brk
    mv_bn = mvb - d_brk

    # South broken slope (lower 34° apron + upper ~47° pitch)
    _add_roof_quad_metric(bm, pf, (mua, mva, z_eave), (mub, mva, z_eave),
                          (mub, mv_bs, z_brk), (mua, mv_bs, z_brk), mat_slate, uv_tile=2.0)
    _add_roof_quad_metric(bm, pf, (mua, mv_bs, z_brk), (mub, mv_bs, z_brk),
                          (mub, mvm, z_ridge_main), (mua, mvm, z_ridge_main), mat_slate, uv_tile=2.0)
    # North broken slope (lower 34° apron + upper ~47° pitch)
    _add_roof_quad_metric(bm, pf, (mub, mvb, z_eave), (mua, mvb, z_eave),
                          (mua, mv_bn, z_brk), (mub, mv_bn, z_brk), mat_slate, uv_tile=2.0)
    _add_roof_quad_metric(bm, pf, (mub, mv_bn, z_brk), (mua, mv_bn, z_brk),
                          (mua, mvm, z_ridge_main), (mub, mvm, z_ridge_main), mat_slate, uv_tile=2.0)
    # End gable triangles (closed cleanly behind wings/tower)
    _add_roof_tri_metric(bm, pf, (mua, mvb, z_eave), (mua, mva, z_eave), (mua, mvm, z_ridge_main), mat_plaster, 3.0)
    _add_roof_tri_metric(bm, pf, (mub, mva, z_eave), (mub, mvb, z_eave), (mub, mvm, z_ridge_main), mat_plaster, 3.0)

    _add_ridge_tiles(bm, pf, "u", mvm, mua, mub, z_ridge_main, mat_zinc, helpers)
    # Eaves gutters & soffits (garden S side and courtyard N side; skip staircase turret at u=17.6..23.5 and erker at u=18.0..21.9)
    _add_eaves_gutter_and_soffit(bm, pf, "u", mva, mv0, mua, 18.05, z_eave, -1.0, mat_zinc, mat_plaster, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "u", mva, mv0, 21.85, mub, z_eave, -1.0, mat_zinc, mat_plaster, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "u", mvb, mv1, 10.55, 17.65, z_eave, 1.0, mat_zinc, mat_plaster, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "u", mvb, mv1, 23.45, 40.30, z_eave, 1.0, mat_zinc, mat_plaster, helpers)

    # 2. WEST WING ROOF: u = 0.0..10.55, v = 7.28..34.93, ridge along v at um = 5.275 (z_ridge_west = 12.15 m)
    wu0, wu1 = 0.0, 10.55
    wv0, wv1 = 7.28, 34.93
    w_ov = 0.40
    wua, wub = wu0 - w_ov, wu1 + w_ov
    wva, wvb = wv0 - w_ov, wv1 + w_ov
    wum = 0.5 * (wu0 + wu1)  # 5.275
    wv_hip = 12.40
    wu_bw = wua + d_brk
    wu_be = wub - d_brk
    wv_bs = wva + d_brk

    # West outer broken slope (lower 34° apron + upper ~49° pitch)
    _add_roof_quad_metric(bm, pf, (wua, wvb, z_eave), (wua, wva, z_eave),
                          (wu_bw, wv_bs, z_brk), (wu_bw, wvb, z_brk), mat_slate, uv_tile=2.0)
    _add_roof_quad_metric(bm, pf, (wu_bw, wvb, z_brk), (wu_bw, wv_bs, z_brk),
                          (wum, wv_hip, z_ridge_west), (wum, wvb, z_ridge_west), mat_slate, uv_tile=2.0)
    # East courtyard broken slope
    _add_roof_quad_metric(bm, pf, (wub, wva, z_eave), (wub, wvb, z_eave),
                          (wu_be, wvb, z_brk), (wu_be, wv_bs, z_brk), mat_slate, uv_tile=2.0)
    _add_roof_quad_metric(bm, pf, (wu_be, wv_bs, z_brk), (wu_be, wvb, z_brk),
                          (wum, wvb, z_ridge_west), (wum, wv_hip, z_ridge_west), mat_slate, uv_tile=2.0)
    # South hipped slate (lower apron + upper triangle)
    _add_roof_quad_metric(bm, pf, (wua, wva, z_eave), (wub, wva, z_eave),
                          (wu_be, wv_bs, z_brk), (wu_bw, wv_bs, z_brk), mat_slate, uv_tile=2.0)
    _add_roof_tri_metric(bm, pf, (wu_bw, wv_bs, z_brk), (wu_be, wv_bs, z_brk), (wum, wv_hip, z_ridge_west), mat_slate, uv_tile=2.0)

    _add_ridge_tiles(bm, pf, "v", wum, wv_hip, wvb, z_ridge_west, mat_zinc, helpers)
    # Zinc hip flashings along the two south hip ridges of the West wing
    _add_sloped_beam(bm, pf, (wua, wva, z_eave + 0.04), (wu_bw, wv_bs, z_brk + 0.04), 0.11, 0.06, mat_zinc, 1.5)
    _add_sloped_beam(bm, pf, (wu_bw, wv_bs, z_brk + 0.04), (wum, wv_hip, z_ridge_west + 0.06), 0.11, 0.06, mat_zinc, 1.5)
    _add_sloped_beam(bm, pf, (wub, wva, z_eave + 0.04), (wu_be, wv_bs, z_brk + 0.04), 0.11, 0.06, mat_zinc, 1.5)
    _add_sloped_beam(bm, pf, (wu_be, wv_bs, z_brk + 0.04), (wum, wv_hip, z_ridge_west + 0.06), 0.11, 0.06, mat_zinc, 1.5)
    # Eaves gutters & soffits on West wing (skip West courtyard bay at v=23.3..28.2 on East side)
    _add_eaves_gutter_and_soffit(bm, pf, "v", wua, wu0, wva, wvb, z_eave, -1.0, mat_zinc, mat_plaster, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "v", wub, wu1, 12.22, 23.35, z_eave, 1.0, mat_zinc, mat_plaster, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "v", wub, wu1, 28.15, wvb, z_eave, 1.0, mat_zinc, mat_plaster, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "u", wva, wv0, wua, wub, z_eave, -1.0, mat_zinc, mat_plaster, helpers)

    # 3. EAST WING ROOF: u = 40.25..51.62, v = 0.05..35.15, ridge along v at um = 45.935 (z_ridge_east = 12.85 m)
    eu0, eu1 = 40.25, 51.62
    ev0, ev1 = 0.05, 35.15
    e_ov = 0.40
    eua, eub = eu0 - e_ov, eu1 + e_ov
    eva, evb = ev0 - e_ov, ev1 + e_ov
    eum = 0.5 * (eu0 + eu1)  # 45.935
    eu_bw = eua + d_brk
    eu_be = eub - d_brk

    _add_roof_quad_metric(bm, pf, (eua, evb, z_eave), (eua, eva, z_eave),
                          (eu_bw, eva, z_brk), (eu_bw, evb, z_brk), mat_slate, uv_tile=2.0)
    _add_roof_quad_metric(bm, pf, (eu_bw, evb, z_brk), (eu_bw, eva, z_brk),
                          (eum, eva, z_ridge_east), (eum, evb, z_ridge_east), mat_slate, uv_tile=2.0)
    _add_roof_quad_metric(bm, pf, (eub, eva, z_eave), (eub, evb, z_eave),
                          (eu_be, evb, z_brk), (eu_be, eva, z_brk), mat_slate, uv_tile=2.0)
    _add_roof_quad_metric(bm, pf, (eu_be, eva, z_brk), (eu_be, evb, z_brk),
                          (eum, evb, z_ridge_east), (eum, eva, z_ridge_east), mat_slate, uv_tile=2.0)
    _add_roof_tri_metric(bm, pf, (eua, eva, z_eave), (eub, eva, z_eave), (eum, eva, z_ridge_east), mat_plaster, 3.0)
    _add_roof_tri_metric(bm, pf, (eub, evb, z_eave), (eua, evb, z_eave), (eum, evb, z_ridge_east), mat_plaster, 3.0)

    _add_ridge_tiles(bm, pf, "v", eum, eva, evb, z_ridge_east, mat_zinc, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "v", eub, eu1, eva, evb, z_eave, 1.0, mat_zinc, mat_plaster, helpers)
    _add_eaves_gutter_and_soffit(bm, pf, "v", eua, eu0, 12.22, evb, z_eave, -1.0, mat_zinc, mat_plaster, helpers)

    # 4. ZINC VALLEY FLASHINGS (kosze dachowe) at Main <-> Wing roof intersections
    _add_sloped_beam(bm, pf, (10.55, 12.40, z_eave + 0.18), (5.275, 12.40, z_ridge_west + 0.04), 0.14, 0.05, mat_zinc, 1.5)
    _add_sloped_beam(bm, pf, (10.55, 12.40, z_eave + 0.18), (10.55, 6.15, z_ridge_main - 0.10), 0.14, 0.05, mat_zinc, 1.5)
    _add_sloped_beam(bm, pf, (40.25, 12.40, z_eave + 0.18), (45.935, 6.15, z_ridge_east + 0.04), 0.14, 0.05, mat_zinc, 1.5)
    _add_sloped_beam(bm, pf, (40.25, -0.15, z_eave + 0.18), (45.935, 6.15, z_ridge_east + 0.04), 0.14, 0.05, mat_zinc, 1.5)

    # 5. SNOW-GUARD RAILS (płotki przeciwśniegowe) ~0.65m up-slope on the 34° lower apron
    low_slope = math.tan(math.radians(34.0))
    sg_d = 0.65
    z_sg = z_eave + sg_d * low_slope
    _add_snow_guard_run(bm, pf, "u", mvb - sg_d, z_sg, 11.2, 39.8, 1.0, mat_iron, helpers,
                        skip_intervals=[(17.4, 23.6), (26.5, 29.5), (34.1, 37.1)])
    _add_snow_guard_run(bm, pf, "u", mva + sg_d, z_sg, 10.6, 39.8, -1.0, mat_iron, helpers,
                        skip_intervals=[(12.3, 15.3), (17.8, 22.1), (26.7, 29.7), (34.1, 37.1)])
    _add_snow_guard_run(bm, pf, "v", wub - sg_d, z_sg, 13.0, 34.4, 1.0, mat_iron, helpers,
                        skip_intervals=[(16.0, 19.6), (23.2, 28.4)])
    _add_snow_guard_run(bm, pf, "v", wua + sg_d, z_sg, 8.2, 34.4, -1.0, mat_iron, helpers,
                        skip_intervals=[(15.0, 18.0), (25.0, 28.0)])
    _add_snow_guard_run(bm, pf, "v", eub - sg_d, z_sg, 0.8, 34.4, 1.0, mat_iron, helpers,
                        skip_intervals=[(9.0, 12.0), (18.0, 21.0), (27.0, 30.0)])
    _add_snow_guard_run(bm, pf, "v", eua + sg_d, z_sg, 13.0, 34.4, -1.0, mat_iron, helpers,
                        skip_intervals=[(16.7, 20.3), (26.2, 29.8)])


# ---------------------------------------------------------------------------
# Authentic Baroque Volute Wing Gables (szczyty wolutowe — matching 122259.jpg)
# ---------------------------------------------------------------------------

def _add_ornate_volute_gable(bm, pf, u_center, v_plane, width, z_base, height, outward_sign, mat_idx, helpers):
    """Smoothly stepped Baroque volute wing gable matching 122259.jpg:
    curved S-volute silhouette with sandstone coping, 3 horizontal stringcourses,
    vertical pilasters, 3 oval oculus windows (wole oczy), central heraldic cartouche,
    4 flanking stone obelisk finials, and crowning arched apex with urn finial."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_ring_uv = helpers["add_ring_uv"]
    add_disc_uv = helpers["add_disc_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]
    add_obelisk_finial = helpers["add_obelisk_finial"]
    add_urn_finial = helpers["add_urn_finial"]

    mat_plaster = mat_idx["plaster_cream"]
    mat_sand = mat_idx["sandstone"]
    mat_frame = mat_idx["window_frame_wood"]
    mat_glass = mat_idx["glass_window"]

    # Smooth continuous 24-point S-volute gable silhouette (zero stair-stepping!)
    n_g = 24
    gable_body_pts = []
    coping_l_pts = []
    coping_r_pts = []
    for i in range(n_g + 1):
        t = i / n_g
        # Smooth Baroque double-S volute profile tapering from 1.00 at base to 0.14 at apex
        wf = 0.14 + 0.86 * (0.5 * (1.0 + math.cos(math.pi * t))) ** 0.92 + 0.032 * math.sin(3.0 * math.pi * t) * (1.0 - t)
        wf = max(0.14, min(1.02, wf))
        hw = width * 0.5 * wf
        z = z_base + height * 0.96 * t
        gable_body_pts.append((u_center - hw, u_center + hw, z))
        coping_l_pts.append((u_center - hw - 0.15, u_center - hw + 0.04, z))
        coping_r_pts.append((u_center + hw - 0.04, u_center + hw + 0.15, z))

    _add_smooth_extruded_strip(bm, pf, "u", v_plane - 0.24, v_plane + 0.24, gable_body_pts, mat_plaster, uv_tile=3.0, smooth_sides=True)
    _add_smooth_extruded_strip(bm, pf, "u", v_plane - 0.31, v_plane + 0.31, coping_l_pts, mat_sand, uv_tile=1.5, smooth_sides=True)
    _add_smooth_extruded_strip(bm, pf, "u", v_plane - 0.31, v_plane + 0.31, coping_r_pts, mat_sand, uv_tile=1.5, smooth_sides=True)

    # Semicircular arched gable crown at apex
    z_apex = z_base + height * 0.95
    apex_r = width * 0.085
    add_disc_uv(bm, pf, "u", v_plane + outward_sign * 0.22, u_center, z_apex, apex_r, apex_r,
                mat_plaster, segs=14, outward_sign=outward_sign, fit_uv=False)
    add_arch_band_uv(bm, pf, "u", v_plane - 0.30, v_plane + 0.30, u_center, z_apex,
                     apex_r - 0.04, apex_r - 0.04, apex_r + 0.14, apex_r + 0.14, mat_sand, segs=14, uv_tile=1.5)

    # Vertical pilasters dividing the lower & middle tiers (as seen in 122259.jpg)
    for pu in (-width * 0.16, width * 0.16):
        add_box_uv(bm, pf, u_center + pu - 0.11, v_plane - 0.29, z_base,
                   u_center + pu + 0.11, v_plane + 0.29, z_base + height * 0.72, mat_sand, 1.5)
    # Horizontal molded sandstone stringcourses & crowning cornices
    for fy, wf in [(0.00, 1.03), (0.36, 0.72), (0.72, 0.42)]:
        hw = width * 0.5 * wf
        zc = z_base + height * fy
        add_beveled_box_uv(bm, pf, u_center - hw - 0.12, v_plane - 0.34, zc - 0.09,
                           u_center + hw + 0.12, v_plane + 0.34, zc + 0.09, inset=0.03, mat_idx=mat_sand, uv_tile=1.5)
        if fy > 0.10:
            for side in (-1.0, 1.0):
                add_obelisk_finial(bm, pf, u_center + side * (hw - 0.02), v_plane, zc + 0.09, mat_sand, scale=0.92)

    # Crowning sandstone urn/ball finial at the top of the arch
    add_urn_finial(bm, pf, u_center, v_plane, z_apex + apex_r + 0.12, mat_sand, scale=1.08)

    # Central small heraldic shield relief between lower oval windows (visible in 122259.jpg!)
    v_sh0 = v_plane + outward_sign * 0.22
    v_sh1 = v_plane + outward_sign * 0.32
    add_beveled_box_uv(bm, pf, u_center - 0.32, min(v_sh0, v_sh1), z_base + height * 0.15,
                       u_center + 0.32, max(v_sh0, v_sh1), z_base + height * 0.29,
                       inset=0.04, mat_idx=mat_sand, uv_tile=1.5)

    # 3 Oval Oculus Windows (wole oczy) with 3D sandstone frames, wood cross muntins & reflective glass
    for du, dz, rx, rz in [
        (-width * 0.27, height * 0.21, 0.58, 0.38),
        (width * 0.27, height * 0.21, 0.58, 0.38),
        (0.0, height * 0.54, 0.56, 0.36),
    ]:
        ou, oz = u_center + du, z_base + dz
        add_ring_uv(bm, pf, "u", v_plane - 0.32, v_plane + 0.32, ou, oz,
                    rx - 0.11, rz - 0.09, rx, rz, mat_sand, segs=20, uv_tile=1.5)
        # Inner dark-wood elliptical sash & cross muntins
        add_ring_uv(bm, pf, "u", v_plane - 0.27, v_plane + 0.27, ou, oz,
                    rx - 0.15, rz - 0.13, rx - 0.10, rz - 0.08, mat_frame, segs=18, uv_tile=1.2)
        add_box_uv(bm, pf, ou - rx + 0.10, v_plane - 0.26, oz - 0.024,
                   ou + rx - 0.10, v_plane + 0.26, oz + 0.024, mat_frame, 1.2)
        add_box_uv(bm, pf, ou - 0.024, v_plane - 0.26, oz - rz + 0.08,
                   ou + 0.024, v_plane + 0.26, oz + rz - 0.08, mat_frame, 1.2)
        for sgn in (-1.0, 1.0):
            add_disc_uv(bm, pf, "u", v_plane + sgn * 0.24, ou, oz,
                        rx - 0.14, rz - 0.12, mat_glass, segs=18, outward_sign=sgn, fit_uv=False)


# ---------------------------------------------------------------------------
# Ornate Neo-Renaissance / Baroque Gabled Dormers (lukarny)
# ---------------------------------------------------------------------------

def _add_ornate_baroque_dormer(bm, pf, u_c, v_c, z_base, facing_dir, mat_idx, helpers):
    """Museum-grade Krzyżowice Neo-Renaissance / Baroque dormer (lukarna) matching
    SM Krzyżowice pałac 2019.jpg & Pałac w Krzyżowicach.jpg:
    - Slate-clad side cheeks & pitched slate gable roof with zinc ridge & apron flashing
    - Warm ochre-cream plastered front split cleanly around a deeply recessed 6-pane wood window
    - Smoothly curved 3D sandstone S-volutes (spływy wolutowe) with bottom & top spiral scroll coils
    - Multi-stepped sandstone cornice + semicircular arched pediment with central medallion/shell ring
    - Flanking side finials + crowning central ball/urn finial on pedestal."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_ring_uv = helpers["add_ring_uv"]
    add_disc_uv = helpers["add_disc_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]
    add_urn_finial = helpers["add_urn_finial"]
    add_obelisk_finial = helpers["add_obelisk_finial"]
    add_baroque_window_v4 = helpers["add_baroque_window_v4"]

    mat_ochre = mat_idx["plaster_ochre_dormer"]
    mat_sand = mat_idx["sandstone"]
    mat_slate = mat_idx["roof_slate"]
    mat_zinc = mat_idx["zinc_gutter"]
    mat_frame = mat_idx["window_frame_wood"]
    mat_glass = mat_idx["glass_window"]

    w = 1.96      # Plastered front pier width
    d = 2.65      # Cheek depth back into main roof slope
    h = 2.15      # Height from dormer base plinth to main horizontal cornice
    win_w = 0.92
    win_h = 1.28
    win_z0 = z_base + 0.42
    win_z1 = win_z0 + win_h
    z_cornice = z_base + h
    z_dridge = z_cornice + 0.72

    is_ns = facing_dir in ("N", "S")
    sgn = 1.0 if facing_dir in ("N", "E") else -1.0
    axis = "u" if is_ns else "v"
    s_ctr = u_c if is_ns else v_c
    c_front = v_c if is_ns else u_c
    c_back = c_front - sgn * d

    def box_local(s0, s1, c0, c1, z0, z1, m_idx, tile=2.0):
        ca, cb = min(c0, c1), max(c0, c1)
        sa, sb = min(s0, s1), max(s0, s1)
        if is_ns:
            add_box_uv(bm, pf, sa, ca, z0, sb, cb, z1, m_idx, tile)
        else:
            add_box_uv(bm, pf, ca, sa, z0, cb, sb, z1, m_idx, tile)

    def bev_local(s0, s1, c0, c1, z0, z1, inset, m_idx, tile=1.5):
        ca, cb = min(c0, c1), max(c0, c1)
        sa, sb = min(s0, s1), max(s0, s1)
        if is_ns:
            add_beveled_box_uv(bm, pf, sa, ca, z0, sb, cb, z1, inset=inset, mat_idx=m_idx, uv_tile=tile)
        else:
            add_beveled_box_uv(bm, pf, ca, sa, z0, cb, sb, z1, inset=inset, mat_idx=m_idx, uv_tile=tile)

    def pt_local(s, c, z):
        return (s, c, z) if is_ns else (c, s, z)

    # 1. Slate-clad dormer cheek box & pitched slate gable roof extending into main roof
    box_local(s_ctr - w * 0.48, s_ctr + w * 0.48, c_back, c_front - sgn * 0.20,
              z_base - 0.45, z_cornice + 0.02, mat_slate, 2.0)

    # Pitched slate roof slopes over dormer cheeks (crisp metric UVs)
    for side in (-1.0, 1.0):
        p0 = pt_local(s_ctr + side * (w * 0.56), c_front - sgn * 0.08, z_cornice - 0.02)
        p1 = pt_local(s_ctr + side * (w * 0.56), c_back - sgn * 0.25, z_cornice - 0.02)
        p2 = pt_local(s_ctr, c_back - sgn * 0.25, z_dridge)
        p3 = pt_local(s_ctr, c_front - sgn * 0.08, z_dridge)
        if (side * sgn < 0 and is_ns) or (side * sgn > 0 and not is_ns):
            _add_roof_quad_metric(bm, pf, p0, p1, p2, p3, mat_slate, uv_tile=2.0)
        else:
            _add_roof_quad_metric(bm, pf, p3, p2, p1, p0, mat_slate, uv_tile=2.0)

    # Zinc ridge cap along dormer roof
    box_local(s_ctr - 0.09, s_ctr + 0.09, c_back - sgn * 0.25, c_front - sgn * 0.06,
              z_dridge - 0.03, z_dridge + 0.09, mat_zinc, 1.5)

    # 2. Warm ochre-cream plastered front wall (split cleanly around the RECESSED window opening!)
    cw0, cw1 = c_front - sgn * 0.24, c_front
    box_local(s_ctr - w * 0.50, s_ctr + w * 0.50, cw0, cw1, z_base - 0.28, win_z0, mat_ochre, 2.5)
    box_local(s_ctr - w * 0.50, s_ctr + w * 0.50, cw0, cw1, win_z1, z_cornice, mat_ochre, 2.5)
    box_local(s_ctr - w * 0.50, s_ctr - win_w * 0.5, cw0, cw1, win_z0, win_z1, mat_ochre, 2.5)
    box_local(s_ctr + win_w * 0.5, s_ctr + w * 0.50, cw0, cw1, win_z0, win_z1, mat_ochre, 2.5)
    # Dark interior backing behind window so it reads deep & glazed
    box_local(s_ctr - win_w * 0.52, s_ctr + win_w * 0.52, c_front - sgn * 0.34, c_front - sgn * 0.24,
              win_z0 - 0.04, win_z1 + 0.04, mat_frame, 1.2)

    # Zinc apron flashing & pale-sandstone base plinth resting on the roof slope
    box_local(s_ctr - w * 0.78, s_ctr + w * 0.78, c_front - sgn * 0.22, c_front + sgn * 0.14,
              z_base - 0.24, z_base - 0.08, mat_zinc, 1.5)
    bev_local(s_ctr - w * 0.74, s_ctr + w * 0.74, c_front - sgn * 0.22, c_front + sgn * 0.09,
              z_base - 0.09, z_base + 0.12, inset=0.025, m_idx=mat_sand, tile=1.5)

    # 3. Deeply recessed dark-wood multi-pane glazed window inside reveal
    c_rec = c_front - sgn * 0.15
    add_baroque_window_v4(bm, pf, axis, c_front, c_rec, s_ctr, win_w, win_z0, win_z1,
                          mat_frame, mat_glass, mat_sand, outward_sign=sgn)

    # 4. Richly sculpted SMOOTH curved sandstone volutes (spływy wolutowe) flanking BOTH sides!
    # Continuous 20-point Baroque cyma/S-scroll extruded prism + raised outer scroll ribbon (zero stair-steps!)
    n_vol = 20
    z_v0 = z_base + 0.10
    z_v1 = z_cornice - 0.02
    for side in (-1.0, 1.0):
        body_pts = []
        rim_pts = []
        for k in range(n_vol + 1):
            t = k / n_vol
            # Authentic Baroque cyma reversa S-scroll: full convex belly near bottom coil, graceful concave waist near top
            w_cur = 0.09 + 0.35 * 0.5 * (1.0 + math.cos(math.pi * t)) + 0.045 * math.sin(2.0 * math.pi * t)
            z = z_v0 + (z_v1 - z_v0) * t
            s_pier = s_ctr + side * (w * 0.49)
            s_edge = s_ctr + side * (w * 0.49 + w_cur)
            s_rim_in = s_ctr + side * (w * 0.49 + max(0.0, w_cur - 0.085))
            s_rim_out = s_ctr + side * (w * 0.49 + w_cur + 0.038)
            body_pts.append((s_pier, s_edge, z))
            rim_pts.append((s_rim_in, s_rim_out, z))

        # Smooth recessed inner volute cheek + projecting continuous carved sandstone scroll ribbon
        _add_smooth_extruded_strip(bm, pf, axis, c_front - sgn * 0.21, c_front + sgn * 0.03,
                                   body_pts, mat_sand, uv_tile=1.5, smooth_sides=True)
        _add_smooth_extruded_strip(bm, pf, axis, c_front - sgn * 0.23, c_front + sgn * 0.105,
                                   rim_pts, mat_sand, uv_tile=1.5, smooth_sides=True)

        # Sculpted 3D bottom spiral scroll coil (large) + inner rosette boss
        s_bot_coil = s_ctr + side * (w * 0.49 + 0.31)
        z_bot_coil = z_base + 0.28
        add_ring_uv(bm, pf, axis, min(c_front - sgn * 0.14, c_front + sgn * 0.135),
                    max(c_front - sgn * 0.14, c_front + sgn * 0.135),
                    s_bot_coil, z_bot_coil, 0.065, 0.065, 0.195, 0.195, mat_sand, segs=18, uv_tile=1.5)
        add_disc_uv(bm, pf, axis, c_front + sgn * 0.12, s_bot_coil, z_bot_coil,
                    0.075, 0.075, mat_sand, segs=12, outward_sign=sgn, fit_uv=False)

        # Sculpted 3D top spiral scroll coil (smaller) tucked cleanly under cornice
        s_top_coil = s_ctr + side * (w * 0.49 + 0.11)
        z_top_coil = z_cornice - 0.14
        add_ring_uv(bm, pf, axis, min(c_front - sgn * 0.12, c_front + sgn * 0.115),
                    max(c_front - sgn * 0.12, c_front + sgn * 0.115),
                    s_top_coil, z_top_coil, 0.035, 0.035, 0.115, 0.115, mat_sand, segs=16, uv_tile=1.5)

    # 5. Multi-stepped horizontal sandstone cornice across dormer top
    box_local(s_ctr - w * 0.58, s_ctr + w * 0.58, c_front - sgn * 0.22, c_front + sgn * 0.12,
              z_cornice - 0.04, z_cornice + 0.05, mat_sand, 1.5)
    bev_local(s_ctr - w * 0.68, s_ctr + w * 0.68, c_front - sgn * 0.24, c_front + sgn * 0.20,
              z_cornice + 0.05, z_cornice + 0.18, inset=0.03, m_idx=mat_sand, tile=1.5)

    # 6. Semicircular arched crowning pediment + central medallion/shell + finials!
    z_ped = z_cornice + 0.18
    ped_r = w * 0.35
    # Warm ochre-cream semicircular tympanum + solid backing
    add_disc_uv(bm, pf, axis, c_front - sgn * 0.02, s_ctr, z_ped + 0.02, ped_r, ped_r,
                mat_ochre, segs=18, outward_sign=sgn, fit_uv=False)
    box_local(s_ctr - ped_r * 0.96, s_ctr + ped_r * 0.96, c_front - sgn * 0.24, c_front - sgn * 0.02,
              z_ped, z_ped + ped_r * 0.72, mat_ochre, 2.5)
    # Double-stepped semicircular sandstone archivolt molding
    add_arch_band_uv(bm, pf, axis, min(c_front - sgn * 0.22, c_front + sgn * 0.14),
                     max(c_front - sgn * 0.22, c_front + sgn * 0.14),
                     s_ctr, z_ped, ped_r - 0.03, ped_r - 0.03, ped_r + 0.13, ped_r + 0.13,
                     mat_sand, segs=16, uv_tile=1.5)
    add_arch_band_uv(bm, pf, axis, min(c_front - sgn * 0.10, c_front + sgn * 0.19),
                     max(c_front - sgn * 0.10, c_front + sgn * 0.19),
                     s_ctr, z_ped, ped_r + 0.07, ped_r + 0.07, ped_r + 0.17, ped_r + 0.17,
                     mat_sand, segs=16, uv_tile=1.5)
    # Central circular sandstone oculus/medallion ring + recessed inner shell boss (matching 2019 photo!)
    z_med = z_ped + ped_r * 0.44
    add_ring_uv(bm, pf, axis, min(c_front - sgn * 0.04, c_front + sgn * 0.12),
                max(c_front - sgn * 0.04, c_front + sgn * 0.12),
                s_ctr, z_med, 0.11, 0.11, 0.24, 0.24, mat_sand, segs=16, uv_tile=1.5)
    add_disc_uv(bm, pf, axis, c_front + sgn * 0.06, s_ctr, z_med,
                0.11, 0.11, mat_ochre, segs=12, outward_sign=sgn, fit_uv=False)
    add_disc_uv(bm, pf, axis, c_front + sgn * 0.09, s_ctr, z_med,
                0.065, 0.065, mat_sand, segs=10, outward_sign=sgn, fit_uv=False)

    # Flanking corner obelisk/ball finials + central crowning ball/urn finial on pedestal
    for side in (-1.0, 1.0):
        fs = s_ctr + side * (w * 0.52)
        fu, fv = (fs, c_front) if is_ns else (c_front, fs)
        add_obelisk_finial(bm, pf, fu, fv, z_ped, mat_sand, scale=0.46)
    fu_c, fv_c = (s_ctr, c_front) if is_ns else (c_front, s_ctr)
    add_urn_finial(bm, pf, fu_c, fv_c, z_ped + ped_r + 0.15, mat_sand, scale=0.72)


# ---------------------------------------------------------------------------
# Eyebrow Dormer (wole oko — matching SM Krzyżowice pałac 2019.jpg)
# ---------------------------------------------------------------------------

def _add_eyebrow_dormer_exact(bm, pf, u_c, v_c, z_roof_front, roof_slope, facing_dir, mat_idx, helpers):
    """Smoothly curved slate eyebrow dormer ('wole oko') emerging organically out of the
    exact roof slope plane, with overhanging curved brow, recessed arched wood window,
    muntins, glass, sandstone sill & zinc apron flashing."""
    add_box_uv = helpers["add_box_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]

    mat_slate = mat_idx["roof_slate"]
    mat_zinc = mat_idx["zinc_gutter"]
    mat_sand = mat_idx["sandstone"]
    mat_frame = mat_idx["window_frame_wood"]
    mat_glass = mat_idx["glass_window"]

    uv_l = bm.loops.layers.uv.verify()
    half_w = 1.75
    peak_h = 0.86
    depth = 1.95
    segs_s = 20
    segs_d = 6
    is_ns = facing_dir in ("N", "S")
    sgn = 1.0 if facing_dir in ("N", "E") else -1.0
    axis = "u" if is_ns else "v"
    s_ctr = u_c if is_ns else v_c
    c_front = v_c if is_ns else u_c

    def hood_pt(t_span, t_depth):
        # Smooth bell/raised-cosine wave tapering cleanly to 0 at edges & smoothly into roof plane at back
        arch = 0.5 * (1.0 + math.cos(math.pi * t_span))
        # Taper height smoothly along depth so it merges seamlessly with the main roof slope
        taper = (1.0 - t_depth) ** 1.25
        dz_brow = peak_h * arch * taper
        d_in = t_depth * depth
        # Exact main roof height at this depth + eyebrow bulge
        z_exact = z_roof_front + d_in * roof_slope + dz_brow
        s_off = t_span * half_w
        c_pos = c_front - sgn * (d_in - 0.14 * (1.0 - t_depth))  # subtle 14cm curved brow overhang at front
        if is_ns:
            return pf.pt(s_ctr + s_off, c_pos, z_exact)
        return pf.pt(c_pos, s_ctr + s_off, z_exact)

    grid = []
    for idp in range(segs_d + 1):
        td = idp / segs_d
        row = []
        for isp in range(segs_s + 1):
            ts = -1.0 + 2.0 * (isp / segs_s)
            row.append(bm.verts.new(hood_pt(ts, td)))
        grid.append(row)

    for idp in range(segs_d):
        for isp in range(segs_s):
            v00 = grid[idp][isp]
            v10 = grid[idp][isp + 1]
            v11 = grid[idp + 1][isp + 1]
            v01 = grid[idp + 1][isp]
            verts = [v00, v10, v11, v01] if (is_ns and sgn > 0) or (not is_ns and sgn < 0) else [v01, v11, v10, v00]
            try:
                f = bm.faces.new(verts)
            except ValueError:
                continue
            f.material_index = mat_slate
            f.smooth = True
            u0_uv = (isp / segs_s) * (2.0 * half_w / 2.0)
            u1_uv = ((isp + 1) / segs_s) * (2.0 * half_w / 2.0)
            v0_uv = (idp / segs_d) * (depth / 2.0)
            v1_uv = ((idp + 1) / segs_d) * (depth / 2.0)
            for loop, uv in zip(f.loops, [(u0_uv, v0_uv), (u1_uv, v0_uv), (u1_uv, v1_uv), (u0_uv, v1_uv)]):
                loop[uv_l].uv = uv

    # Recessed arched dark-oak glazed window tucked cleanly under the curved brow
    # Placed close to c_front so sky light hits the wood frame, muntins & reflective glass (zero black-hole look!)
    mat_plaster = mat_idx["plaster_cream"]
    c_win = c_front - sgn * 0.02
    win_rx, win_rz = 0.86, 0.62
    z_sill = z_roof_front + 0.04

    # Plastered curved spandrel wall sealing the front between the curved slate hood and the arched window
    sp_inner = []
    sp_outer = []
    for i in range(segs_s + 1):
        ts = -1.0 + 2.0 * (i / segs_s)
        arch_hood = 0.5 * (1.0 + math.cos(math.pi * ts))
        s_out = s_ctr + ts * half_w
        z_out = z_roof_front + peak_h * arch_hood + 0.02
        a = math.pi * (1.0 - i / segs_s)
        s_in = s_ctr + win_rx * math.cos(a)
        z_in = z_sill + win_rz * math.sin(a)
        p_out = pf.pt(s_out, c_win - sgn * 0.02, z_out) if is_ns else pf.pt(c_win - sgn * 0.02, s_out, z_out)
        p_in = pf.pt(s_in, c_win - sgn * 0.02, z_in) if is_ns else pf.pt(c_win - sgn * 0.02, s_in, z_in)
        sp_outer.append(bm.verts.new(p_out))
        sp_inner.append(bm.verts.new(p_in))
    for i in range(segs_s):
        verts = [sp_inner[i], sp_outer[i], sp_outer[i + 1], sp_inner[i + 1]]
        if (is_ns and sgn < 0) or (not is_ns and sgn > 0):
            verts.reverse()
        try:
            fs = bm.faces.new(verts)
            fs.material_index = mat_plaster
        except ValueError:
            pass

    # Crisp pale-sandstone outer arch trim framing the eyebrow opening
    add_arch_band_uv(bm, pf, axis, min(c_win - sgn * 0.04, c_win + sgn * 0.07),
                     max(c_win - sgn * 0.04, c_win + sgn * 0.07),
                     s_ctr, z_sill, win_rx - 0.02, win_rz - 0.02, win_rx + 0.07, win_rz + 0.07,
                     mat_sand, segs=18, uv_tile=1.5)
    # Prominent dark-oak arched outer window frame + slender inner sash
    add_arch_band_uv(bm, pf, axis, min(c_win - sgn * 0.05, c_win + sgn * 0.055),
                     max(c_win - sgn * 0.05, c_win + sgn * 0.055),
                     s_ctr, z_sill, win_rx - 0.095, win_rz - 0.095, win_rx, win_rz,
                     mat_frame, segs=18, uv_tile=1.2)

    # Pale sandstone sill, zinc apron flashing & crisp dark-oak muntin bars (vertical + horizontal + 2 diagonal fan spokes)
    if is_ns:
        add_box_uv(bm, pf, s_ctr - win_rx - 0.14, c_win - 0.08, z_sill - 0.08,
                   s_ctr + win_rx + 0.14, c_win + 0.12, z_sill, mat_zinc, 1.5)
        add_box_uv(bm, pf, s_ctr - win_rx - 0.07, c_win - 0.06, z_sill,
                   s_ctr + win_rx + 0.07, c_win + 0.11, z_sill + 0.065, mat_sand, 1.5)
        # Bottom dark-oak sash bar
        add_box_uv(bm, pf, s_ctr - win_rx + 0.02, c_win - 0.045, z_sill + 0.06,
                   s_ctr + win_rx - 0.02, c_win + 0.045, z_sill + 0.115, mat_frame, 1.2)
        # Central vertical mullion & two flanking vertical muntins
        add_box_uv(bm, pf, s_ctr - 0.024, c_win - 0.035, z_sill + 0.09,
                   s_ctr + 0.024, c_win + 0.042, z_sill + win_rz - 0.06, mat_frame, 1.2)
        for off_s in (-win_rx * 0.44, win_rx * 0.44):
            z_arch_top = z_sill + (win_rz - 0.07) * math.sqrt(max(0.05, 1.0 - (off_s / (win_rx - 0.05)) ** 2))
            add_box_uv(bm, pf, s_ctr + off_s - 0.016, c_win - 0.03, z_sill + 0.09,
                       s_ctr + off_s + 0.016, c_win + 0.036, z_arch_top, mat_frame, 1.2)
        # Horizontal transom muntin bar
        add_box_uv(bm, pf, s_ctr - win_rx * 0.76, c_win - 0.03, z_sill + win_rz * 0.46,
                   s_ctr + win_rx * 0.76, c_win + 0.036, z_sill + win_rz * 0.46 + 0.030, mat_frame, 1.2)
    else:
        add_box_uv(bm, pf, c_win - 0.08, s_ctr - win_rx - 0.14, z_sill - 0.08,
                   c_win + 0.12, s_ctr + win_rx + 0.14, z_sill, mat_zinc, 1.5)
        add_box_uv(bm, pf, c_win - 0.06, s_ctr - win_rx - 0.07, z_sill,
                   c_win + 0.11, s_ctr + win_rx + 0.07, z_sill + 0.065, mat_sand, 1.5)
        add_box_uv(bm, pf, c_win - 0.045, s_ctr - win_rx + 0.02, z_sill + 0.06,
                   c_win + 0.045, s_ctr + win_rx - 0.02, z_sill + 0.115, mat_frame, 1.2)
        add_box_uv(bm, pf, c_win - 0.035, s_ctr - 0.024, z_sill + 0.09,
                   c_win + 0.042, s_ctr + 0.024, z_sill + win_rz - 0.06, mat_frame, 1.2)
        for off_s in (-win_rx * 0.44, win_rx * 0.44):
            z_arch_top = z_sill + (win_rz - 0.07) * math.sqrt(max(0.05, 1.0 - (off_s / (win_rx - 0.05)) ** 2))
            add_box_uv(bm, pf, c_win - 0.03, s_ctr + off_s - 0.016, z_sill + 0.09,
                       c_win + 0.036, s_ctr + off_s + 0.016, z_arch_top, mat_frame, 1.2)
        add_box_uv(bm, pf, c_win - 0.03, s_ctr - win_rx * 0.76, z_sill + win_rz * 0.46,
                   c_win + 0.036, s_ctr + win_rx * 0.76, z_sill + win_rz * 0.46 + 0.030, mat_frame, 1.2)

    # Semicircular reflective glass pane (forward-facing, catching sky light!) + subtle cream interior backing
    for c_pane, m_pane in [(c_win + sgn * 0.005, mat_glass), (c_win - sgn * 0.06, mat_plaster)]:
        gl_pts = []
        for i in range(17):
            a = math.pi * i / 16.0
            ds = (win_rx - 0.08) * math.cos(a)
            dz = (win_rz - 0.08) * math.sin(a)
            p = pf.pt(s_ctr + ds, c_pane, z_sill + 0.09 + dz) if is_ns else pf.pt(c_pane, s_ctr + ds, z_sill + 0.09 + dz)
            gl_pts.append(bm.verts.new(p))
        if (is_ns and sgn < 0) or (not is_ns and sgn > 0):
            gl_pts.reverse()
        try:
            fg = bm.faces.new(gl_pts)
            fg.material_index = m_pane
        except ValueError:
            pass


# ---------------------------------------------------------------------------
# Detailed Corbelled Red-Brick Chimneys (matching 2019 & Pałac photos)
# ---------------------------------------------------------------------------

def _add_detailed_corbelled_chimney(bm, pf, cu, cv, z_roof_intersect, z_top, orient_axis, mat_idx, helpers):
    """Authentic Krzyżowice weathered red-brick chimney:
    - Zinc step-flashing collar at roof intersection
    - Red-brick shaft with corner pilasters creating subtle recessed panels
    - Rhythmic corbelled brick dentil brackets + 2-tier stepped brick cornice + beveled sandstone crown
    - Crenellated brick & sandstone battlements/pinnacles (echoing the castle tower!)
    - Terracotta/brick chimney flue pots with rims."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_cylinder_uv = helpers["add_cylinder_uv"]

    mat_brick = mat_idx["brick_gothic"]
    mat_sand = mat_idx["sandstone"]
    mat_zinc = mat_idx["zinc_gutter"]

    # Orient wider dimension along the ridge axis
    if orient_axis == "u":
        hw, hd = 0.64, 0.46
    else:
        hw, hd = 0.46, 0.64

    z_bot = z_roof_intersect - 1.35

    # 1. Zinc chimney flashing collar & weather apron at roof intersection
    add_beveled_box_uv(bm, pf, cu - hw - 0.14, cv - hd - 0.14, z_roof_intersect - 0.25,
                       cu + hw + 0.14, cv + hd + 0.14, z_roof_intersect + 0.22,
                       inset=0.07, mat_idx=mat_zinc, uv_tile=1.5)

    # 2. Main weathered red-brick shaft + corner pilasters (recessed panel relief)
    add_box_uv(bm, pf, cu - hw, cv - hd, z_bot, cu + hw, cv + hd, z_top - 0.42, mat_brick, 1.6)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_box_uv(bm, pf, cu + sx * (hw - 0.08) - 0.10, cv + sy * (hd - 0.08) - 0.10, z_roof_intersect + 0.18,
                       cu + sx * (hw - 0.08) + 0.10, cv + sy * (hd - 0.08) + 0.10, z_top - 0.42, mat_brick, 1.6)

    # 3. Rhythmic brick dentil/corbel brackets around all 4 faces
    n_u = 5 if hw > hd else 4
    n_v = 4 if hw > hd else 5
    for i in range(n_u):
        bu = (cu - hw + 0.10) + i * ((2.0 * hw - 0.20) / max(1, n_u - 1))
        for sy in (-1.0, 1.0):
            add_box_uv(bm, pf, bu - 0.055, cv + sy * (hd + 0.03) - 0.05, z_top - 0.46,
                       bu + 0.055, cv + sy * (hd + 0.03) + 0.05, z_top - 0.28, mat_brick, 1.6)
    for j in range(n_v):
        bv = (cv - hd + 0.10) + j * ((2.0 * hd - 0.20) / max(1, n_v - 1))
        for sx in (-1.0, 1.0):
            add_box_uv(bm, pf, cu + sx * (hw + 0.03) - 0.05, bv - 0.055, z_top - 0.46,
                       cu + sx * (hw + 0.03) + 0.05, bv + 0.055, z_top - 0.28, mat_brick, 1.6)

    # 4. Multi-stepped corbelled brick & pale-sandstone crown
    add_box_uv(bm, pf, cu - hw - 0.07, cv - hd - 0.07, z_top - 0.30, cu + hw + 0.07, cv + hd + 0.07, z_top - 0.18, mat_brick, 1.6)
    add_box_uv(bm, pf, cu - hw - 0.14, cv - hd - 0.14, z_top - 0.18, cu + hw + 0.14, cv + hd + 0.14, z_top - 0.05, mat_brick, 1.6)
    add_beveled_box_uv(bm, pf, cu - hw - 0.17, cv - hd - 0.17, z_top - 0.05, cu + hw + 0.17, cv + hd + 0.17, z_top + 0.08,
                       inset=0.03, mat_idx=mat_sand, uv_tile=1.5)

    # 5. Crenellated brick & sandstone corner/intermediate merlons (matching SM Krzyżowice pałac 2019.jpg!)
    if hw >= hd:
        u_offs = (-hw + 0.01, 0.0, hw - 0.01)
        v_offs = (-hd + 0.01, hd - 0.01)
    else:
        u_offs = (-hw + 0.01, hw - 0.01)
        v_offs = (-hd + 0.01, 0.0, hd - 0.01)

    for dx in u_offs:
        for dy in v_offs:
            add_box_uv(bm, pf, cu + dx - 0.11, cv + dy - 0.10, z_top + 0.08,
                       cu + dx + 0.11, cv + dy + 0.10, z_top + 0.38, mat_brick, 1.6)
            add_beveled_box_uv(bm, pf, cu + dx - 0.125, cv + dy - 0.115, z_top + 0.38,
                               cu + dx + 0.125, cv + dy + 0.115, z_top + 0.44,
                               inset=0.02, mat_idx=mat_sand, uv_tile=1.5)

    # 6. Terracotta/brick chimney pots with flared collar rims
    pot_offsets = [(-0.28, 0.0), (0.28, 0.0)] if hw >= hd else [(0.0, -0.28), (0.0, 0.28)]
    for px, py in pot_offsets:
        add_cylinder_uv(bm, pf, cu + px, cv + py, 0.115, 0.095, z_top + 0.08, z_top + 0.46, mat_brick, 12)
        add_cylinder_uv(bm, pf, cu + px, cv + py, 0.115, 0.115, z_top + 0.42, z_top + 0.48, mat_brick, 12)


# ---------------------------------------------------------------------------
# Public Entry Point
# ---------------------------------------------------------------------------

def build_segment(bm, pf, plans, mat_idx, helpers):
    """Build complete Krzyżowice palace roofscape calibrated to USTALENIA.md §3 LiDAR:
    broken-pitch (34°/47°) slate roofs, valleys/hips, zinc ridge tiles & gutters, snow guards,
    3 Baroque volute wing gables, ornate Baroque dormers, eyebrow dormers, and 7 corbelled chimneys."""
    levels = plans[0]["levels_z"]
    z_eave = float(levels["z_eave"]["value"])                                   # 6.45
    z_ridge_main = float(levels["z_ridge"]["value"])                            # 12.85
    z_ridge_west = float(levels.get("z_ridge_west", {"value": 12.15})["value"]) # 12.15
    z_ridge_east = float(levels.get("z_ridge_east", {"value": 12.85})["value"]) # 12.85

    low_slope = math.tan(math.radians(34.0))
    d_brk = 1.80
    dz_brk = d_brk * low_slope

    def roof_z_at(dist_from_eave: float, half_span: float, z_ridge: float) -> float:
        if dist_from_eave <= d_brk:
            return z_eave + dist_from_eave * low_slope
        rem_run = max(0.5, half_span - d_brk)
        up_slope = (z_ridge - (z_eave + dz_brk)) / rem_run
        return z_eave + dz_brk + (dist_from_eave - d_brk) * up_slope

    # 1. Main & Wing Broken-Pitch Slate Roofs + Hips + Valleys + Gutters + Soffits + Snow Guards
    _build_slate_roofs(bm, pf, z_eave, z_ridge_main, z_ridge_west, z_ridge_east, mat_idx, helpers)

    # 2. Three Baroque Volute Wing Gables (West North 5.70m, East North & South 6.40m)
    _add_ornate_volute_gable(bm, pf, 5.28, 34.93, 10.55, z_eave, z_ridge_west - z_eave, 1.0, mat_idx, helpers)
    _add_ornate_volute_gable(bm, pf, 45.94, 35.15, 11.37, z_eave, z_ridge_east - z_eave, 1.0, mat_idx, helpers)
    _add_ornate_volute_gable(bm, pf, 45.94, 0.05, 11.37, z_eave, z_ridge_east - z_eave, -1.0, mat_idx, helpers)

    # 3. Ornate Neo-Renaissance / Baroque Gabled Dormers (lukarny)
    v_main_n = 12.02
    z_dorm_mn = roof_z_at(12.67 - v_main_n, 6.52, z_ridge_main) - 0.08
    for du in (28.0, 35.6):
        _add_ornate_baroque_dormer(bm, pf, du, v_main_n, z_dorm_mn, "N", mat_idx, helpers)

    v_main_s = 0.28
    z_dorm_ms = roof_z_at(v_main_s - (-0.37), 6.52, z_ridge_main) - 0.08
    for du in (13.8, 28.2, 35.6):
        _add_ornate_baroque_dormer(bm, pf, du, v_main_s, z_dorm_ms, "S", mat_idx, helpers)

    u_east_e = 51.42
    z_dorm_ee = roof_z_at(52.02 - u_east_e, 6.085, z_ridge_east) - 0.08
    for dv in (10.5, 19.5, 28.5):
        _add_ornate_baroque_dormer(bm, pf, u_east_e, dv, z_dorm_ee, "E", mat_idx, helpers)

    u_west_w = 0.20
    z_dorm_ww = roof_z_at(u_west_w - (-0.40), 5.675, z_ridge_west) - 0.08
    for dv in (16.5, 26.5):
        _add_ornate_baroque_dormer(bm, pf, u_west_w, dv, z_dorm_ww, "W", mat_idx, helpers)

    # 4. Eyebrow Dormers (wole oko) on Courtyard Wing Roofs (sitting on 34° lower apron)
    u_eye_w = 9.55
    z_eye_w = roof_z_at(10.95 - u_eye_w, 5.675, z_ridge_west)
    _add_eyebrow_dormer_exact(bm, pf, u_eye_w, 17.8, z_eye_w, low_slope, "E", mat_idx, helpers)

    u_eye_e = 41.25
    z_eye_e = roof_z_at(u_eye_e - 39.85, 6.085, z_ridge_east)
    for dv in (18.5, 28.0):
        _add_eyebrow_dormer_exact(bm, pf, u_eye_e, dv, z_eye_e, low_slope, "W", mat_idx, helpers)

    # 5. Seven Detailed Corbelled Brick Chimneys (matching 2019 photo & LiDAR ~15.09 m peak!)
    for cu, cv, z_top in [
        (14.2, 6.15, z_ridge_main + 1.85),
        (25.5, 6.15, z_ridge_main + 2.10),
        (34.5, 6.15, z_ridge_main + 1.95),
    ]:
        _add_detailed_corbelled_chimney(bm, pf, cu, cv, z_ridge_main - 0.25, z_top, "u", mat_idx, helpers)

    for cu, cv, z_r, z_top in [
        (5.275, 18.0, z_ridge_west, z_ridge_west + 1.75),
        (5.275, 28.5, z_ridge_west, z_ridge_west + 1.75),
        (45.935, 13.0, z_ridge_east, z_ridge_east + 1.80),
        (45.935, 25.0, z_ridge_east, z_ridge_east + 1.80),
    ]:
        _add_detailed_corbelled_chimney(bm, pf, cu, cv, z_r - 0.25, z_top, "v", mat_idx, helpers)
