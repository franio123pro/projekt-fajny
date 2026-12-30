"""
Exterior Tower Specialist Module for Pałac w Krzyżowicach (`ext_tower.py`).

Builds the iconic 29.86 m two-tone Neo-Gothic Belvedere Tower above `z_eave` (7.12 m):
  - Plinth transition & rough fieldstone lower shaft (`tower_stone`, clean metric UVs)
    with true 3D recessed window/doorway alcoves (zero z-fighting).
  - Crisp alternating pale-sandstone corner quoins (`sandstone`) at realistic proportion.
  - Recessed arched/slit tower windows with sandstone surrounds, beveled sills,
    dark-wood frames, muntins, and reflective glass.
  - Authentic round courtyard tower clock (`+v` face): molded sandstone surround,
    wrought-iron bezel, `tower_clock` dial (`fit_uv=True`), and 3D wrought-iron hands + boss.
  - Detailed corbelled red-brick machicolation gallery (`machikuły`): 7 stepped brick
    corbels + 6 recessed arches per face + overhanging brick/sandstone cornice.
  - Overhanging red-brick upper storey (`brick_gothic`) with 5 recessed vertical
    blind-arcade pilaster panels per face, brick arches, and narrow recessed slits.
  - Crisp crenellated battlements (`blanki`) with beveled pale-sandstone coping stones,
    belvedere roof deck, zinc flashing, roof hatch, lightning conductor, and spire/flagpole.
  - Garden-side (`-v`) cantilevered balcony at `z=14.75 m` with carved sandstone corbel
    brackets, molded stone slab, ornate wrought-iron railing, and recessed balcony doorway.
"""
import math


def _add_extruded_3d_bar(bm, pf, p0, p1, half_w, v_back, v_front, mat_idx):
    """Add a 3D angled bar/hand on a +v wall plane between (u0, z0) and (u1, z1)."""
    u0, z0 = p0
    u1, z1 = p1
    du = u1 - u0
    dz = z1 - z0
    length = math.hypot(du, dz)
    if length < 1e-5:
        return
    nu = -dz / length * half_w
    nz = du / length * half_w

    # 4 corners at back (v_back) and 4 at front (v_front)
    pts_b = [
        (u0 - nu, v_back, z0 - nz),
        (u1 - nu, v_back, z1 - nz),
        (u1 + nu, v_back, z1 + nz),
        (u0 + nu, v_back, z0 + nz),
    ]
    pts_f = [
        (u0 - nu, v_front, z0 - nz),
        (u1 - nu, v_front, z1 - nz),
        (u1 + nu, v_front, z1 + nz),
        (u0 + nu, v_front, z0 + nz),
    ]
    vb = [bm.verts.new(pf.pt(*p)) for p in pts_b]
    vf = [bm.verts.new(pf.pt(*p)) for p in pts_f]

    uv_layer = bm.loops.layers.uv.verify()
    quads = [
        [vf[0], vf[1], vf[2], vf[3]],  # front
        [vb[3], vb[2], vb[1], vb[0]],  # back
        [vb[0], vb[1], vf[1], vf[0]],  # side 1
        [vb[2], vb[3], vf[3], vf[2]],  # side 2
        [vb[1], vb[2], vf[2], vf[1]],  # tip
        [vb[3], vb[0], vf[0], vf[3]],  # base
    ]
    for q in quads:
        try:
            f = bm.faces.new(q)
        except ValueError:
            continue
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            loop[uv_layer].uv = uv


def _add_shaft_wall_with_niches(bm, pf, axis, outer_coord, outward_sign, s_min, s_max, z_min, z_max,
                                wall_thick, niche_depth, niches, mat_stone, add_box_uv, uv_tile=2.4):
    """Build a tower shaft wall with a solid inner backing and an outer cladding skin
    cleanly subdivided around rectangular niche openings `(s0, s1, z0, z1)` so windows
    and doorways sit in true 3D masonry reveals without z-fighting."""
    inner_coord = outer_coord - outward_sign * wall_thick
    mid_coord = outer_coord - outward_sign * niche_depth

    def put_box(c0, c1, sa, sb, za, zb):
        if abs(c1 - c0) < 1e-4 or abs(sb - sa) < 1e-4 or abs(zb - za) < 1e-4:
            return
        if axis == "u":
            add_box_uv(bm, pf, sa, min(c0, c1), za, sb, max(c0, c1), zb, mat_stone, uv_tile)
        else:
            add_box_uv(bm, pf, min(c0, c1), sa, za, max(c0, c1), sb, zb, mat_stone, uv_tile)

    # 1. Continuous inner structural wall backing (watertight, behind all recesses)
    put_box(inner_coord, mid_coord, s_min, s_max, z_min, z_max)

    # 2. Outer stone skin subdivided cleanly into horizontal bands around niches
    if not niches:
        put_box(mid_coord, outer_coord, s_min, s_max, z_min, z_max)
        return

    z_cuts = sorted({z_min, z_max} | {z for (_, _, z0, z1) in niches for z in (z0, z1) if z_min < z < z_max})
    for zi in range(len(z_cuts) - 1):
        za, zb = z_cuts[zi], z_cuts[zi + 1]
        if zb - za < 1e-4:
            continue
        zm = 0.5 * (za + zb)
        # Find all niches active in this horizontal band
        blocked = sorted(
            [(max(s_min, s0), min(s_max, s1)) for (s0, s1, nz0, nz1) in niches if nz0 <= zm <= nz1 and s1 > s_min and s0 < s_max]
        )
        cur = s_min
        for bs0, bs1 in blocked:
            if bs0 > cur + 1e-4:
                put_box(mid_coord, outer_coord, cur, bs0, za, zb)
            cur = max(cur, bs1)
        if cur < s_max - 1e-4:
            put_box(mid_coord, outer_coord, cur, s_max, za, zb)


def _add_tower_lancet_window(bm, pf, axis, outer_face, outward_sign, s_c, w, z_bot, z_top,
                             mat_sand, mat_frame, mat_glass, helpers):
    """Recessed Neo-Gothic / historic tower slit/arched window with pale sandstone sill,
    molded jambs, arched sandstone header, dark-wood frame, muntin cross, and reflective glass."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]

    s0, s1 = s_c - w * 0.5, s_c + w * 0.5
    arch_r = w * 0.5
    z_spring = z_top - arch_r
    rec = outer_face - outward_sign * 0.17
    ft = 0.042

    def box_oriented(sa, sb, c_in, c_out, za, zb, mat, uv=1.5):
        if axis == "u":
            add_box_uv(bm, pf, sa, min(c_in, c_out), za, sb, max(c_in, c_out), zb, mat, uv)
        else:
            add_box_uv(bm, pf, min(c_in, c_out), sa, za, max(c_in, c_out), sb, zb, mat, uv)

    def bev_oriented(sa, sb, c_in, c_out, za, zb, inset, mat, uv=1.5):
        if axis == "u":
            add_beveled_box_uv(bm, pf, sa, min(c_in, c_out), za, sb, max(c_in, c_out), zb, inset=inset, mat_idx=mat, uv_tile=uv)
        else:
            add_beveled_box_uv(bm, pf, min(c_in, c_out), sa, za, max(c_in, c_out), sb, zb, inset=inset, mat_idx=mat, uv_tile=uv)

    c_back = outer_face - outward_sign * 0.25
    c_trim = outer_face + outward_sign * 0.035
    c_sill = outer_face + outward_sign * 0.075

    # Beveled pale-sandstone sill
    bev_oriented(s0 - 0.08, s1 + 0.08, c_back, c_sill, z_bot - 0.09, z_bot + 0.01, 0.02, mat_sand, 1.5)
    # Crisp pale-sandstone jamb reveals
    box_oriented(s0 - 0.07, s0 + 0.015, c_back, c_trim, z_bot, z_spring + 0.02, mat_sand, 1.5)
    box_oriented(s1 - 0.015, s1 + 0.07, c_back, c_trim, z_bot, z_spring + 0.02, mat_sand, 1.5)
    # Sandstone arch head molding (fills spandrel and frames arched top)
    add_arch_band_uv(
        bm, pf, axis, min(c_back, c_trim), max(c_back, c_trim),
        s_c, z_spring, arch_r - 0.01, arch_r - 0.01, arch_r + 0.085, arch_r + 0.085,
        mat_sand, segs=12, uv_tile=1.5,
    )
    # Small sandstone spandrel blocks closing top corners of rectangular niche above arch
    box_oriented(s0 - 0.07, s0 + 0.09, c_back, outer_face + outward_sign * 0.015, z_spring + arch_r * 0.55, z_top + 0.06, mat_sand, 1.5)
    box_oriented(s1 - 0.09, s1 + 0.07, c_back, outer_face + outward_sign * 0.015, z_spring + arch_r * 0.55, z_top + 0.06, mat_sand, 1.5)
    box_oriented(s0 - 0.07, s1 + 0.07, c_back, c_trim, z_top - 0.01, z_top + 0.075, mat_sand, 1.5)

    # Recessed dark-wood window frame, muntins, and reflective glass
    box_oriented(s0 + 0.01, s1 - 0.01, rec - 0.03, rec + 0.03, z_bot + 0.01, z_bot + ft, mat_frame, 1.2)
    box_oriented(s0 + 0.01, s0 + ft, rec - 0.03, rec + 0.03, z_bot + 0.01, z_top - 0.02, mat_frame, 1.2)
    box_oriented(s1 - ft, s1 - 0.01, rec - 0.03, rec + 0.03, z_bot + 0.01, z_top - 0.02, mat_frame, 1.2)
    box_oriented(s0 + 0.01, s1 - 0.01, rec - 0.03, rec + 0.03, z_spring - 0.02, z_spring + 0.02, mat_frame, 1.2)
    # Mid horizontal muntin
    z_mid = z_bot + (z_spring - z_bot) * 0.52
    box_oriented(s0 + ft, s1 - ft, rec - 0.018, rec + 0.018, z_mid - 0.014, z_mid + 0.014, mat_frame, 1.2)
    # Central vertical mullion if wide enough
    if w >= 0.44:
        box_oriented(s_c - 0.016, s_c + 0.016, rec - 0.02, rec + 0.02, z_bot + ft, z_top - 0.03, mat_frame, 1.2)
    # Glass pane
    box_oriented(s0 + ft * 0.8, s1 - ft * 0.8, rec - 0.008, rec + 0.008, z_bot + ft * 0.8, z_top - 0.03, mat_glass, 2.0)


def _add_tower_clock(bm, pf, v_face, u_c, z_c, mat_sand, mat_iron, mat_clock, mat_brass, helpers):
    """Authentic round courtyard tower clock on `+v` face: molded sandstone surround,
    dark wrought-iron bezel, radial-fan `tower_clock` dial (tightly fitted UVs to crop
    dark texture margin and maximize Roman numeral legibility), 12 crisp 3D wrought-iron
    hour chapter bars, and 3D hands + center boss."""
    add_ring_uv = helpers["add_ring_uv"]
    add_disc_uv = helpers["add_disc_uv"]

    r_dial = 0.56
    # 1. Molded pale-sandstone outer surround ring (stepped profile)
    add_ring_uv(bm, pf, "u", v_face - 0.03, v_face + 0.075, u_c, z_c,
                r_dial + 0.02, r_dial + 0.02, r_dial + 0.13, r_dial + 0.13,
                mat_sand, segs=32, uv_tile=1.5)
    add_ring_uv(bm, pf, "u", v_face + 0.06, v_face + 0.105, u_c, z_c,
                r_dial + 0.02, r_dial + 0.02, r_dial + 0.09, r_dial + 0.09,
                mat_sand, segs=32, uv_tile=1.5)

    # 2. Dark wrought-iron inner bezel ring
    add_ring_uv(bm, pf, "u", v_face + 0.06, v_face + 0.140, u_c, z_c,
                r_dial - 0.015, r_dial - 0.015, r_dial + 0.035, r_dial + 0.035,
                mat_iron, segs=32, uv_tile=1.0)

    # 3. Crisp circular clock dial face (`tower_clock`) built as a 32-triangle radial fan
    #    with UV radius 0.445 so the ivory dial & Roman numerals I..XII fill 100% of the bezel.
    segs = 32
    r_uv = 0.445
    uv_layer = bm.loops.layers.uv.verify()
    v_ctr = bm.verts.new(pf.pt(u_c, v_face + 0.095, z_c))
    ring_verts = []
    ring_uvs = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_verts.append(bm.verts.new(pf.pt(u_c + r_dial * ca, v_face + 0.095, z_c + r_dial * sa)))
        # Looking from +v toward -v, +u is to the LEFT -> flip U so Roman numerals read left-to-right
        ring_uvs.append((0.5 - r_uv * ca, 0.5 + r_uv * sa))
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new([v_ctr, ring_verts[j], ring_verts[i]])
        except ValueError:
            continue
        f.material_index = mat_clock
        for loop, uv in zip(f.loops, [(0.5, 0.5), ring_uvs[j], ring_uvs[i]]):
            loop[uv_layer].uv = uv

    # 4. Crisp 3D wrought-iron outer chapter ring + 12 radial hour tick bars (high-contrast at any distance)
    add_ring_uv(bm, pf, "u", v_face + 0.095, v_face + 0.108, u_c, z_c,
                r_dial - 0.032, r_dial - 0.032, r_dial - 0.012, r_dial - 0.012,
                mat_iron, segs=32, uv_tile=1.0)
    for h_idx in range(12):
        a = 2.0 * math.pi * h_idx / 12.0
        ca, sa = math.cos(a), math.sin(a)
        is_cardinal = (h_idx % 3 == 0)
        r_in_tick = r_dial * (0.77 if is_cardinal else 0.82)
        r_out_tick = r_dial - 0.020
        hw_tick = 0.017 if is_cardinal else 0.011
        p0 = (u_c + r_in_tick * ca, z_c + r_in_tick * sa)
        p1 = (u_c + r_out_tick * ca, z_c + r_out_tick * sa)
        _add_extruded_3d_bar(bm, pf, p0, p1, hw_tick, v_face + 0.096, v_face + 0.108, mat_iron)

    # 5. 3D dark-iron clock hands (set to 10:10 — classic museum presentation)
    # Looking from +v toward -v, +u is to the LEFT and -u is to the RIGHT.
    # Hour hand (~10:08 -> 34 deg above left horizontal)
    a_hr = math.radians(34.0)
    hr_tip = (u_c + 0.32 * math.cos(a_hr), z_c + 0.32 * math.sin(a_hr))
    hr_tail = (u_c - 0.065 * math.cos(a_hr), z_c - 0.065 * math.sin(a_hr))
    _add_extruded_3d_bar(bm, pf, hr_tail, hr_tip, 0.024, v_face + 0.114, v_face + 0.134, mat_iron)

    # Minute hand (~2 o'clock / 10 min -> 30 deg above right horizontal)
    a_min = math.radians(30.0)
    min_tip = (u_c - 0.45 * math.cos(a_min), z_c + 0.45 * math.sin(a_min))
    min_tail = (u_c + 0.085 * math.cos(a_min), z_c - 0.085 * math.sin(a_min))
    _add_extruded_3d_bar(bm, pf, min_tail, min_tip, 0.016, v_face + 0.128, v_face + 0.148, mat_iron)

    # 6. Raised center boss cap (wrought iron + brass button)
    add_ring_uv(bm, pf, "u", v_face + 0.096, v_face + 0.158, u_c, z_c,
                0.004, 0.004, 0.052, 0.052, mat_iron, segs=16, uv_tile=0.5)
    add_disc_uv(bm, pf, "u", v_face + 0.160, u_c, z_c,
                0.038, 0.038, mat_brass, segs=16, outward_sign=1.0, fit_uv=True)


def _add_machicolations(bm, pf, tu0, tu1, tv0, tv1, z_base, mat_brick, mat_sand, helpers):
    """Detailed corbelled red-brick machicolation gallery (`machikuły`, z_base .. z_base + 1.32):
    7 stepped 3-tier brick corbel brackets per face, 6 recessed arched machicolation bays
    between corbels, and overhanging brick + sandstone cornice band."""
    add_box_uv = helpers["add_box_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]

    # Inner brick drum behind the recessed machicolation bays
    add_box_uv(bm, pf, tu0, tv0, z_base - 0.05, tu1, tv1, z_base + 1.05, mat_brick, 1.6)

    # 3-tier stepped corbel profile: (dz0, dz1, proj_outward, half_width)
    corbel_tiers = [
        (0.00, 0.24, 0.10, 0.10),
        (0.24, 0.48, 0.20, 0.115),
        (0.48, 0.76, 0.31, 0.13),
        (0.76, 1.02, 0.36, 0.14),
    ]

    # Corner corbels (4 corners, projecting outward in both u and v)
    for sx, cu in [(-1.0, tu0), (1.0, tu1)]:
        for sy, cv in [(-1.0, tv0), (1.0, tv1)]:
            for dz0, dz1, proj, hw in corbel_tiers:
                ua = cu - hw if sx > 0 else cu - proj
                ub = cu + proj if sx > 0 else cu + hw
                va = cv - hw if sy > 0 else cv - proj
                vb = cv + proj if sy > 0 else cv + hw
                add_box_uv(bm, pf, ua, va, z_base + dz0, ub, vb, z_base + dz1, mat_brick, 1.6)

    # Intermediate corbels & arched machicolation bays (6 bays -> 5 intermediate corbels per face)
    n_bays = 6
    du_bay = (tu1 - tu0) / n_bays
    dv_bay = (tv1 - tv0) / n_bays

    # North (+v) and South (-v) faces
    for sy, v_wall in [(-1.0, tv0), (1.0, tv1)]:
        for k in range(1, n_bays):
            cu = tu0 + k * du_bay
            for dz0, dz1, proj, hw in corbel_tiers:
                va = v_wall - 0.04 if sy > 0 else v_wall - proj
                vb = v_wall + proj if sy > 0 else v_wall + 0.04
                add_box_uv(bm, pf, cu - hw, va, z_base + dz0, cu + hw, vb, z_base + dz1, mat_brick, 1.6)

        # 6 recessed brick arches spanning between corbels
        for k in range(n_bays):
            bay_c = tu0 + (k + 0.5) * du_bay
            r_in = du_bay * 0.33
            r_out = du_bay * 0.50
            c0 = v_wall + sy * 0.14
            c1 = v_wall + sy * 0.36
            add_arch_band_uv(
                bm, pf, "u", min(c0, c1), max(c0, c1),
                bay_c, z_base + 0.68, r_in, 0.24, r_out, 0.38,
                mat_brick, segs=10, uv_tile=1.6,
            )

    # East (+u) and West (-u) faces
    for sx, u_wall in [(-1.0, tu0), (1.0, tu1)]:
        for k in range(1, n_bays):
            cv = tv0 + k * dv_bay
            for dz0, dz1, proj, hw in corbel_tiers:
                ua = u_wall - 0.04 if sx > 0 else u_wall - proj
                ub = u_wall + proj if sx > 0 else u_wall + 0.04
                add_box_uv(bm, pf, ua, cv - hw, z_base + dz0, ub, cv + hw, z_base + dz1, mat_brick, 1.6)

        for k in range(n_bays):
            bay_c = tv0 + (k + 0.5) * dv_bay
            r_in = dv_bay * 0.33
            r_out = dv_bay * 0.50
            c0 = u_wall + sx * 0.14
            c1 = u_wall + sx * 0.36
            add_arch_band_uv(
                bm, pf, "v", min(c0, c1), max(c0, c1),
                bay_c, z_base + 0.68, r_in, 0.24, r_out, 0.38,
                mat_brick, segs=10, uv_tile=1.6,
            )

    # Overhanging brick gallery cornice + crisp pale-sandstone drip band
    add_box_uv(bm, pf, tu0 - 0.36, tv0 - 0.36, z_base + 1.00, tu1 + 0.36, tv1 + 0.36, z_base + 1.24, mat_brick, 1.6)
    add_box_uv(bm, pf, tu0 - 0.39, tv0 - 0.39, z_base + 1.24, tu1 + 0.39, tv1 + 0.39, z_base + 1.32, mat_sand, 1.5)


def _add_brick_upper_storey(bm, pf, tu0, tu1, tv0, tv1, z_bot, z_top, mat_brick, mat_sand, mat_iron, helpers):
    """Overhanging red-brick upper storey (`brick_gothic`) with 5 recessed vertical
    blind-arcade pilaster panels per face, segmental brick arches, narrow slits,
    stepped stringcourse, and upper parapet cornice."""
    add_box_uv = helpers["add_box_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]

    ov = 0.34
    bu0, bu1 = tu0 - ov, tu1 + ov
    bv0, bv1 = tv0 - ov, tv1 + ov
    recess = 0.13
    z_arcade_top = z_bot + 3.15   # ~26.62 m
    z_band_top = z_arcade_top + 0.18  # ~26.80 m
    z_parapet_cornice = z_top - 0.16  # ~28.42 m

    # 1. Recessed inner brick wall core for the blind-arcade zone (hollow box, 0.45 m thick)
    c_u0, c_u1 = bu0 + recess, bu1 - recess
    c_v0, c_v1 = bv0 + recess, bv1 - recess
    wt = 0.42
    add_box_uv(bm, pf, c_u0, c_v0, z_bot, c_u1, c_v0 + wt, z_arcade_top, mat_brick, 1.6)
    add_box_uv(bm, pf, c_u0, c_v1 - wt, z_bot, c_u1, c_v1, z_arcade_top, mat_brick, 1.6)
    add_box_uv(bm, pf, c_u0, c_v0 + wt, z_bot, c_u0 + wt, c_v1 - wt, z_arcade_top, mat_brick, 1.6)
    add_box_uv(bm, pf, c_u1 - wt, c_v0 + wt, z_bot, c_u1, c_v1 - wt, z_arcade_top, mat_brick, 1.6)

    # 2. Corner brick pilasters (4 corners, full arcade height)
    pw_corner = 0.46
    for cu_a, cu_b in [(bu0, bu0 + pw_corner), (bu1 - pw_corner, bu1)]:
        for cv_a, cv_b in [(bv0, bv0 + pw_corner), (bv1 - pw_corner, bv1)]:
            add_box_uv(bm, pf, cu_a, cv_a, z_bot, cu_b, cv_b, z_arcade_top, mat_brick, 1.6)

    # 3. 4 intermediate pilasters + 5 blind-arcade recessed panels per face
    n_panels = 5
    span_u = (bu1 - pw_corner) - (bu0 + pw_corner)
    span_v = (bv1 - pw_corner) - (bv0 + pw_corner)
    step_u = span_u / n_panels
    step_v = span_v / n_panels
    pil_hw = 0.13

    # North (+v) and South (-v) faces
    for sy, v_out, v_in in [(-1.0, bv0, c_v0), (1.0, bv1, c_v1)]:
        va, vb = min(v_in, v_out), max(v_in, v_out)
        for k in range(1, n_panels):
            pu = (bu0 + pw_corner) + k * step_u
            add_box_uv(bm, pf, pu - pil_hw, va, z_bot, pu + pil_hw, vb, z_arcade_top, mat_brick, 1.6)
        # Blind-arch heads & subtle narrow arrow slits in recessed panels
        for k in range(n_panels):
            pc = (bu0 + pw_corner) + (k + 0.5) * step_u
            panel_hw = step_u * 0.5 - pil_hw
            add_arch_band_uv(
                bm, pf, "u", va, vb, pc, z_arcade_top - 0.42,
                panel_hw * 0.72, 0.24, panel_hw + 0.04, 0.42,
                mat_brick, segs=10, uv_tile=1.6,
            )
            if k in (1, 3):
                # Narrow dark recessed ventilation slit inside panel
                slit_v = v_in + sy * 0.012
                add_box_uv(bm, pf, pc - 0.065, min(v_in, slit_v), z_bot + 1.05,
                           pc + 0.065, max(v_in, slit_v), z_bot + 2.05, mat_iron, 1.0)

    # East (+u) and West (-u) faces
    for sx, u_out, u_in in [(-1.0, bu0, c_u0), (1.0, bu1, c_u1)]:
        ua, ub = min(u_in, u_out), max(u_in, u_out)
        for k in range(1, n_panels):
            pv = (bv0 + pw_corner) + k * step_v
            add_box_uv(bm, pf, ua, pv - pil_hw, z_bot, ub, pv + pil_hw, z_arcade_top, mat_brick, 1.6)
        for k in range(n_panels):
            pc = (bv0 + pw_corner) + (k + 0.5) * step_v
            panel_hw = step_v * 0.5 - pil_hw
            add_arch_band_uv(
                bm, pf, "v", ua, ub, pc, z_arcade_top - 0.42,
                panel_hw * 0.72, 0.24, panel_hw + 0.04, 0.42,
                mat_brick, segs=10, uv_tile=1.6,
            )
            if k in (1, 3):
                slit_u = u_in + sx * 0.012
                add_box_uv(bm, pf, min(u_in, slit_u), pc - 0.065, z_bot + 1.05,
                           max(u_in, slit_u), pc + 0.065, z_bot + 2.05, mat_iron, 1.0)

    # 4. Horizontal stepped brick stringcourse band
    add_box_uv(bm, pf, bu0 - 0.04, bv0 - 0.04, z_arcade_top, bu1 + 0.04, bv1 + 0.04, z_band_top, mat_brick, 1.6)

    # 5. Upper smooth red-brick frieze wall (hollow perimeter, z_band_top .. z_parapet_cornice)
    uw = 0.52
    add_box_uv(bm, pf, bu0, bv0, z_band_top, bu1, bv0 + uw, z_parapet_cornice, mat_brick, 1.6)
    add_box_uv(bm, pf, bu0, bv1 - uw, z_band_top, bu1, bv1, z_parapet_cornice, mat_brick, 1.6)
    add_box_uv(bm, pf, bu0, bv0 + uw, z_band_top, bu0 + uw, bv1 - uw, z_parapet_cornice, mat_brick, 1.6)
    add_box_uv(bm, pf, bu1 - uw, bv0 + uw, z_band_top, bu1, bv1 - uw, z_parapet_cornice, mat_brick, 1.6)

    # 6. Projecting brick + pale-sandstone parapet cornice molding under battlements
    add_box_uv(bm, pf, bu0 - 0.05, bv0 - 0.05, z_parapet_cornice, bu1 + 0.05, bv0 + uw, z_top - 0.06, mat_brick, 1.6)
    add_box_uv(bm, pf, bu0 - 0.05, bv1 - uw, z_parapet_cornice, bu1 + 0.05, bv1 + 0.05, z_top - 0.06, mat_brick, 1.6)
    add_box_uv(bm, pf, bu0 - 0.05, bv0 + uw, z_parapet_cornice, bu0 + uw, bv1 - uw, z_top - 0.06, mat_brick, 1.6)
    add_box_uv(bm, pf, bu1 - uw, bv0 + uw, z_parapet_cornice, bu1 + 0.05, bv1 - uw, z_top - 0.06, mat_brick, 1.6)

    add_box_uv(bm, pf, bu0 - 0.07, bv0 - 0.07, z_top - 0.06, bu1 + 0.07, bv0 + uw + 0.02, z_top, mat_sand, 1.5)
    add_box_uv(bm, pf, bu0 - 0.07, bv1 - uw - 0.02, z_top - 0.06, bu1 + 0.07, bv1 + 0.07, z_top, mat_sand, 1.5)
    add_box_uv(bm, pf, bu0 - 0.07, bv0 + uw + 0.02, z_top - 0.06, bu0 + uw + 0.02, bv1 - uw - 0.02, z_top, mat_sand, 1.5)
    add_box_uv(bm, pf, bu1 - uw - 0.02, bv0 + uw + 0.02, z_top - 0.06, bu1 + 0.07, bv1 - uw - 0.02, z_top, mat_sand, 1.5)


def _add_battlements_and_deck(bm, pf, tu0, tu1, tv0, tv1, z_parapet, z_top,
                              mat_brick, mat_sand, mat_deck, mat_zinc, mat_copper, mat_iron, helpers):
    """Crisp crenellated battlements (`blanki`) with beveled pale-sandstone coping stones,
    belvedere roof deck, zinc flashing, roof hatch, lightning rod/flagpole, and corner conductor."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_cylinder_uv = helpers["add_cylinder_uv"]

    ov = 0.34
    bu0, bu1 = tu0 - ov, tu1 + ov
    bv0, bv1 = tv0 - ov, tv1 + ov
    mt = 0.54          # merlon wall thickness
    z_m_top = z_top - 0.14  # brick merlon top (29.72 m), stone coping up to z_top (29.86 m)

    # 1. Corner L-shaped merlons (4 corners — clean non-overlapping geometry)
    c_len = 0.72
    for cu0, cu1 in [(bu0, bu0 + c_len), (bu1 - c_len, bu1)]:
        for cv0, cv1 in [(bv0, bv0 + c_len), (bv1 - c_len, bv1)]:
            add_box_uv(bm, pf, cu0, cv0, z_parapet, cu1, cv1, z_m_top, mat_brick, 1.6)
            add_beveled_box_uv(bm, pf, cu0 - 0.045, cv0 - 0.045, z_m_top,
                               cu1 + 0.045, cv1 + 0.045, z_top, inset=0.035, mat_idx=mat_sand, uv_tile=1.5)

    # 2. 3 intermediate merlons + 4 embrasure sill coping stones on each face
    n_mid = 3
    m_w = 0.62

    # North & South faces
    u_inner_start = bu0 + c_len
    u_inner_span = (bu1 - c_len) - u_inner_start
    gap_u = (u_inner_span - n_mid * m_w) / (n_mid + 1)
    for v_a, v_b in [(bv0, bv0 + mt), (bv1 - mt, bv1)]:
        for i in range(n_mid):
            ma = u_inner_start + gap_u + i * (m_w + gap_u)
            mb = ma + m_w
            add_box_uv(bm, pf, ma, v_a, z_parapet, mb, v_b, z_m_top, mat_brick, 1.6)
            add_beveled_box_uv(bm, pf, ma - 0.04, v_a - 0.04, z_m_top,
                               mb + 0.04, v_b + 0.04, z_top, inset=0.03, mat_idx=mat_sand, uv_tile=1.5)
        # Beveled embrasure sill coping stones
        for i in range(n_mid + 1):
            ga = u_inner_start + i * (m_w + gap_u)
            gb = ga + gap_u
            add_beveled_box_uv(bm, pf, ga - 0.01, v_a - 0.03, z_parapet,
                               gb + 0.01, v_b + 0.03, z_parapet + 0.075, inset=0.02, mat_idx=mat_sand, uv_tile=1.5)

    # East & West faces
    v_inner_start = bv0 + c_len
    v_inner_span = (bv1 - c_len) - v_inner_start
    gap_v = (v_inner_span - n_mid * m_w) / (n_mid + 1)
    for u_a, u_b in [(bu0, bu0 + mt), (bu1 - mt, bu1)]:
        for i in range(n_mid):
            ma = v_inner_start + gap_v + i * (m_w + gap_v)
            mb = ma + m_w
            add_box_uv(bm, pf, u_a, ma, z_parapet, u_b, mb, z_m_top, mat_brick, 1.6)
            add_beveled_box_uv(bm, pf, u_a - 0.04, ma - 0.04, z_m_top,
                               u_b + 0.04, mb + 0.04, z_top, inset=0.03, mat_idx=mat_sand, uv_tile=1.5)
        for i in range(n_mid + 1):
            ga = v_inner_start + i * (m_w + gap_v)
            gb = ga + gap_v
            add_beveled_box_uv(bm, pf, u_a - 0.03, ga - 0.01, z_parapet,
                               u_b + 0.03, gb + 0.01, z_parapet + 0.075, inset=0.02, mat_idx=mat_sand, uv_tile=1.5)

    # 3. Belvedere roof deck (with walkable stair-hatch opening in SW corner!) + perimeter zinc flashing
    z_deck = z_parapet - 0.55
    du0, du1 = bu0 + mt - 0.05, bu1 - mt + 0.05
    dv0, dv1 = bv0 + mt - 0.05, bv1 - mt + 0.05
    # Leave SW stairwell exit opening: u in [5.18, 6.20], v in [0.88, 2.35] so player walks straight onto deck
    hu_cut = 6.25
    hv_cut = 2.40
    add_box_uv(bm, pf, hu_cut, dv0, z_deck - 0.25, du1, dv1, z_deck, mat_deck, 1.8)
    add_box_uv(bm, pf, du0, hv_cut, z_deck - 0.25, hu_cut, dv1, z_deck, mat_deck, 1.8)
    # Protective wrought-iron guardrail around the open stairwell exit on the viewing deck
    add_box_uv(bm, pf, hu_cut - 0.04, dv0 + 0.05, z_deck, hu_cut + 0.04, hv_cut + 0.04, z_deck + 0.98, mat_iron, 1.0)
    add_box_uv(bm, pf, du0 + 0.05, hv_cut - 0.04, z_deck, hu_cut + 0.04, hv_cut + 0.04, z_deck + 0.98, mat_iron, 1.0)
    # Zinc flashing curb along parapet interior base
    add_box_uv(bm, pf, bu0 + mt - 0.02, bv0 + mt - 0.02, z_deck, bu1 - mt + 0.02, bv0 + mt + 0.08, z_deck + 0.14, mat_zinc, 1.2)
    add_box_uv(bm, pf, bu0 + mt - 0.02, bv1 - mt - 0.08, z_deck, bu1 - mt + 0.02, bv1 - mt + 0.02, z_deck + 0.14, mat_zinc, 1.2)
    add_box_uv(bm, pf, bu0 + mt - 0.02, bv0 + mt + 0.08, z_deck, bu0 + mt + 0.08, bv1 - mt - 0.08, z_deck + 0.14, mat_zinc, 1.2)
    add_box_uv(bm, pf, bu1 - mt - 0.08, bv0 + mt + 0.08, z_deck, bu1 - mt + 0.02, bv1 - mt - 0.08, z_deck + 0.14, mat_zinc, 1.2)

    um = 0.5 * (tu0 + tu1)
    vm = 0.5 * (tv0 + tv1)

    # 4. Central flagpole / lightning rod mast capped at LiDAR peak (29.62 m per USTALENIA.md §3)
    add_beveled_box_uv(bm, pf, um - 0.26, vm - 0.26, z_deck, um + 0.26, vm + 0.26, z_deck + 0.32,
                       inset=0.06, mat_idx=mat_sand, uv_tile=1.5)
    add_cylinder_uv(bm, pf, um, vm, 0.048, 0.020, z_deck + 0.30, z_top + 0.65, mat_iron, 12)
    add_cylinder_uv(bm, pf, um, vm, 0.085, 0.085, z_top + 0.55, z_top + 0.70, mat_copper, 12)
    add_cylinder_uv(bm, pf, um, vm, 0.020, 0.008, z_top + 0.70, z_top + 0.92, mat_iron, 10)
    # Crossed weathervane arms
    add_box_uv(bm, pf, um - 0.28, vm - 0.015, z_top + 0.42, um + 0.28, vm + 0.015, z_top + 0.46, mat_iron, 0.8)
    add_box_uv(bm, pf, um - 0.015, vm - 0.28, z_top + 0.42, um + 0.015, vm + 0.28, z_top + 0.46, mat_iron, 0.8)

    # Subtle vertical zinc rainwater/lightning conductor along the East-North brick corner (visible in Krzyżowice11.k.o.JPG)
    add_cylinder_uv(bm, pf, bu1 + 0.045, bv1 - 0.82, 0.032, 0.032, 22.80, z_parapet - 0.05, mat_zinc, 8, cap=False)


def _add_garden_balcony(bm, pf, u_c, v_wall, z_slab_top, mat_sand, mat_plinth, mat_iron,
                        mat_door, mat_frame, mat_glass, mat_brass, helpers):
    """Garden-side (`-v`) cantilevered balcony at `z=14.75 m`:
    4 carved stepped sandstone corbel brackets, molded stone slab, ornate wrought-iron
    railing with corner finials & scroll frieze, plus recessed balcony doorway."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_cylinder_uv = helpers["add_cylinder_uv"]
    add_ring_uv = helpers["add_ring_uv"]

    bw = 2.64         # balcony total width along u
    bd = 1.12         # projection outward along -v
    u0, u1 = u_c - bw * 0.5, u_c + bw * 0.5
    v_front = v_wall - bd
    z_slab_bot = z_slab_top - 0.24

    # 1. Four carved stepped sandstone corbel brackets supporting the cantilevered slab
    corbel_steps = [
        (0.00, 0.22, 0.24),
        (0.22, 0.44, 0.48),
        (0.44, 0.66, 0.74),
        (0.66, 0.88, 1.02),
    ]
    z_corb_base = z_slab_bot - 0.88
    for cu in (u0 + 0.16, u_c - 0.42, u_c + 0.42, u1 - 0.16):
        for dz0, dz1, proj in corbel_steps:
            add_box_uv(bm, pf, cu - 0.11, v_wall - proj, z_corb_base + dz0,
                       cu + 0.11, v_wall + 0.04, z_corb_base + dz1, mat_sand, 1.5)
    # Molded sandstone wall ledger beam tying corbels together
    add_box_uv(bm, pf, u0 + 0.04, v_wall - 0.20, z_slab_bot - 0.22,
               u1 - 0.04, v_wall + 0.04, z_slab_bot, mat_sand, 1.5)

    # 2. Molded cantilevered stone balcony slab
    add_box_uv(bm, pf, u0 + 0.04, v_front + 0.04, z_slab_bot, u1 - 0.04, v_wall + 0.05, z_slab_top - 0.08, mat_plinth, 1.8)
    add_beveled_box_uv(bm, pf, u0, v_front, z_slab_top - 0.08, u1, v_wall + 0.05, z_slab_top,
                       inset=0.025, mat_idx=mat_sand, uv_tile=1.5)

    # 3. Ornate wrought-iron railing (z_slab_top .. z_slab_top + 1.02)
    z_r0 = z_slab_top + 0.06
    z_r_frieze = z_slab_top + 0.84
    z_r_top = z_slab_top + 1.02
    vf_rail = v_front + 0.07
    ul_rail = u0 + 0.07
    ur_rail = u1 - 0.07

    # Corner newel posts + wall anchor posts with finial balls
    for pu, pv in [(ul_rail, vf_rail), (ur_rail, vf_rail), (ul_rail, v_wall - 0.05), (ur_rail, v_wall - 0.05)]:
        add_box_uv(bm, pf, pu - 0.032, pv - 0.032, z_slab_top, pu + 0.032, pv + 0.032, z_r_top + 0.04, mat_iron, 1.0)
        add_cylinder_uv(bm, pf, pu, pv, 0.042, 0.042, z_r_top + 0.04, z_r_top + 0.11, mat_brass, 10)

    # Horizontal bottom, frieze, and top rails (front + left/right returns)
    for za, zb, ht in [(z_r0, z_r0 + 0.035, 0.022), (z_r_frieze, z_r_frieze + 0.030, 0.020), (z_r_top - 0.035, z_r_top, 0.032)]:
        # Front rail
        add_box_uv(bm, pf, ul_rail, vf_rail - ht, za, ur_rail, vf_rail + ht, zb, mat_iron, 1.0)
        # Side return rails
        add_box_uv(bm, pf, ul_rail - ht, vf_rail, za, ul_rail + ht, v_wall + 0.02, zb, mat_iron, 1.0)
        add_box_uv(bm, pf, ur_rail - ht, vf_rail, za, ur_rail + ht, v_wall + 0.02, zb, mat_iron, 1.0)

    # Front vertical wrought-iron balusters + decorative top scroll rings
    n_front = 14
    step_f = (ur_rail - ul_rail) / n_front
    for i in range(1, n_front):
        bu = ul_rail + i * step_f
        add_box_uv(bm, pf, bu - 0.013, vf_rail - 0.013, z_r0, bu + 0.013, vf_rail + 0.013, z_r_top, mat_iron, 1.0)
    for i in range(n_front):
        rc = ul_rail + (i + 0.5) * step_f
        add_ring_uv(bm, pf, "u", vf_rail - 0.014, vf_rail + 0.014, rc, 0.5 * (z_r_frieze + z_r_top),
                    0.042, 0.042, 0.064, 0.064, mat_iron, segs=12, uv_tile=0.5)

    # Central ornamental wrought-iron medallion ring on front panel
    add_ring_uv(bm, pf, "u", vf_rail - 0.018, vf_rail + 0.018, u_c, 0.5 * (z_r0 + z_r_frieze),
                0.18, 0.18, 0.22, 0.22, mat_iron, segs=18, uv_tile=0.8)
    add_ring_uv(bm, pf, "u", vf_rail - 0.016, vf_rail + 0.016, u_c, 0.5 * (z_r0 + z_r_frieze),
                0.05, 0.05, 0.08, 0.08, mat_brass, segs=12, uv_tile=0.5)

    # Side return vertical balusters
    n_side = 6
    step_s = (v_wall - 0.05 - vf_rail) / n_side
    for su in (ul_rail, ur_rail):
        for i in range(1, n_side):
            bv = vf_rail + i * step_s
            add_box_uv(bm, pf, su - 0.013, bv - 0.013, z_r0, su + 0.013, bv + 0.013, z_r_top, mat_iron, 1.0)

    # 4. Recessed Balcony Doorway (`u_c - 0.52 .. u_c + 0.52`, `z = z_slab_top .. z_slab_top + 2.22`)
    dw = 1.04
    dh = 2.22
    du0, du1 = u_c - dw * 0.5, u_c + dw * 0.5
    dz0, dz1 = z_slab_top, z_slab_top + dh
    v_back = v_wall + 0.25
    v_trim = v_wall - 0.06
    v_hood = v_wall - 0.14
    v_door = v_wall + 0.18

    # Carved sandstone doorway jambs, threshold & projecting hood cornice
    add_box_uv(bm, pf, du0 - 0.12, v_trim, dz0, du0 + 0.02, v_back, dz1 + 0.10, mat_sand, 1.5)
    add_box_uv(bm, pf, du1 - 0.02, v_trim, dz0, du1 + 0.12, v_back, dz1 + 0.10, mat_sand, 1.5)
    add_box_uv(bm, pf, du0 - 0.14, v_trim, dz1 - 0.02, du1 + 0.14, v_back, dz1 + 0.14, mat_sand, 1.5)
    add_beveled_box_uv(bm, pf, du0 - 0.20, v_hood, dz1 + 0.12, du1 + 0.20, v_back, dz1 + 0.24,
                       inset=0.03, mat_idx=mat_sand, uv_tile=1.5)
    # Recessed dark-wood door frame + paneled oak door + upper glazed transom + brass handle
    ft = 0.055
    add_box_uv(bm, pf, du0 + 0.01, v_door - 0.04, dz0, du0 + ft, v_door + 0.04, dz1 - 0.02, mat_frame, 1.2)
    add_box_uv(bm, pf, du1 - ft, v_door - 0.04, dz0, du1 - 0.01, v_door + 0.04, dz1 - 0.02, mat_frame, 1.2)
    add_box_uv(bm, pf, du0 + 0.01, v_door - 0.04, dz1 - ft - 0.02, du1 - 0.01, v_door + 0.04, dz1 - 0.02, mat_frame, 1.2)
    z_transom = dz1 - 0.52
    add_box_uv(bm, pf, du0 + ft, v_door - 0.035, z_transom - 0.03, du1 - ft, v_door + 0.035, z_transom + 0.03, mat_frame, 1.2)
    # Lower paneled oak door leaf
    add_box_uv(bm, pf, du0 + ft, v_door - 0.025, dz0 + 0.02, du1 - ft, v_door + 0.025, z_transom - 0.03, mat_door, 1.5, fit_uv=True)
    # Upper glazed transom window
    add_box_uv(bm, pf, u_c - 0.02, v_door - 0.02, z_transom + 0.03, u_c + 0.02, v_door + 0.02, dz1 - ft - 0.02, mat_frame, 1.2)
    add_box_uv(bm, pf, du0 + ft, v_door - 0.01, z_transom + 0.03, du1 - ft, v_door + 0.01, dz1 - ft - 0.02, mat_glass, 2.0)
    # Brass door handle
    add_box_uv(bm, pf, du1 - ft - 0.14, v_door - 0.075, dz0 + 0.98, du1 - ft - 0.04, v_door - 0.02, dz0 + 1.04, mat_brass, 0.5)


def build_segment(bm, pf, plans, mat_idx, helpers):
    """Build the museum-grade 29.86 m Neo-Gothic Belvedere Tower for Pałac w Krzyżowicach."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_corner_quoins = helpers["add_corner_quoins"]

    m_stone = mat_idx["tower_stone"]
    m_sand = mat_idx["sandstone"]
    m_plinth = mat_idx["sandstone_plinth"]
    m_brick = mat_idx["brick_gothic"]
    m_frame = mat_idx["window_frame_wood"]
    m_glass = mat_idx["glass_window"]
    m_iron = mat_idx["wrought_iron"]
    m_clock = mat_idx["tower_clock"]
    m_copper = mat_idx["copper_aged"]
    m_zinc = mat_idx["zinc_gutter"]
    m_deck = mat_idx["cobble_granite"]
    m_door = mat_idx["door_baroque_oak"]
    m_brass = mat_idx["brass"]

    levels = plans[0]["levels_z"]
    z_eave = float(levels["z_eave"]["value"])  # 6.45 m (USTALENIA.md §3)

    # Tower footprint aligned to F1 tower masonry bounds
    tu0, tu1 = 4.55, 9.70
    tv0, tv1 = 0.25, 5.50
    um_t = 0.5 * (tu0 + tu1)  # 7.125
    vm_t = 0.5 * (tv0 + tv1)  # 2.875

    # Calibrated to USTALENIA.md §3 courtyard-relative LiDAR (platform 27.73, battlements 28.70, peak 29.62)
    z_shaft_top = 21.15
    z_mach_top = z_shaft_top + 1.32   # 22.47
    z_crown_top = 27.45
    z_battlement_top = 28.70

    # 1. Subtle sandstone transition water-table / plinth band at z_eave where tower shaft rises
    add_beveled_box_uv(bm, pf, tu0 - 0.06, tv0 - 0.06, z_eave, tu1 + 0.06, tv1 + 0.06, z_eave + 0.28,
                       inset=0.04, mat_idx=m_plinth, uv_tile=2.0)

    # 2. Rough fieldstone lower shaft (z_eave + 0.26 .. z_shaft_top) with true 3D recessed niches!
    wall_t = 0.62
    niche_d = 0.26
    z_wall_bot = z_eave + 0.26

    # Define window & doorway niches on all 4 faces (matched to real reference photos & clear of roofs)
    # North (+v, Courtyard face): paired lancets below clock + single lancet above clock
    north_windows = [
        (um_t - 0.90, 0.44, 15.95, 17.35),
        (um_t + 0.90, 0.44, 15.95, 17.35),
        (um_t,        0.42, 19.65, 20.80),
    ]
    north_niches = [(sc - w * 0.5, sc + w * 0.5, zb, zt) for (sc, w, zb, zt) in north_windows]

    # South (-v, Garden face): lower slit + cantilevered balcony doorway + upper arched slit
    south_windows = [
        (um_t, 0.46, 10.10, 11.55),
        (um_t, 0.48, 18.60, 20.15),
    ]
    z_balc_slab = 14.15
    south_niches = [(sc - w * 0.5, sc + w * 0.5, zb, zt) for (sc, w, zb, zt) in south_windows]
    south_niches.append((um_t - 0.52, um_t + 0.52, z_balc_slab, z_balc_slab + 2.22))

    # East (+u, facing main roof): above main roof ridge (z > 13.0)
    east_windows = [
        (vm_t, 0.42, 16.00, 17.30),
        (vm_t, 0.42, 19.40, 20.65),
    ]
    east_niches = [(sc - w * 0.5, sc + w * 0.5, zb, zt) for (sc, w, zb, zt) in east_windows]

    # West (-u, Park/Driveway side): staggered stairwell slit windows
    west_windows = [
        (vm_t, 0.44, 10.90, 12.30),
        (vm_t, 0.44, 15.30, 16.70),
        (vm_t, 0.44, 19.30, 20.60),
    ]
    west_niches = [(sc - w * 0.5, sc + w * 0.5, zb, zt) for (sc, w, zb, zt) in west_windows]

    # Build the 4 stone shaft walls (North/South span full u; East/West fit cleanly between them)
    _add_shaft_wall_with_niches(
        bm, pf, "u", tv1, 1.0, tu0, tu1, z_wall_bot, z_shaft_top,
        wall_t, niche_d, north_niches, m_stone, add_box_uv, uv_tile=2.4,
    )
    _add_shaft_wall_with_niches(
        bm, pf, "u", tv0, -1.0, tu0, tu1, z_wall_bot, z_shaft_top,
        wall_t, niche_d, south_niches, m_stone, add_box_uv, uv_tile=2.4,
    )
    _add_shaft_wall_with_niches(
        bm, pf, "v", tu1, 1.0, tv0 + wall_t, tv1 - wall_t, z_wall_bot, z_shaft_top,
        wall_t, niche_d, east_niches, m_stone, add_box_uv, uv_tile=2.4,
    )
    _add_shaft_wall_with_niches(
        bm, pf, "v", tu0, -1.0, tv0 + wall_t, tv1 - wall_t, z_wall_bot, z_shaft_top,
        wall_t, niche_d, west_niches, m_stone, add_box_uv, uv_tile=2.4,
    )

    # 3. Refined alternating pale-sandstone corner quoins on all 4 corners (0.020 m outward relief,
    #    wrapping inward along both wall faces rather than jutting past the corner edge)
    q_proj = 0.020
    q_step = 0.40
    q_z_bot = z_wall_bot + 0.05
    q_z_top = z_shaft_top - 0.12
    for cu, sx in [(tu0, -1.0), (tu1, 1.0)]:
        for cv, sy in [(tv0, -1.0), (tv1, 1.0)]:
            z = q_z_bot
            idx = 0
            while z < q_z_top - 0.10:
                zh = min(q_step - 0.032, q_z_top - z)
                len_u = 0.48 if idx % 2 == 0 else 0.26
                len_v = 0.26 if idx % 2 == 0 else 0.48
                ua = cu - len_u if sx > 0 else cu - q_proj
                ub = cu + q_proj if sx > 0 else cu + len_u
                va = cv - len_v if sy > 0 else cv - q_proj
                vb = cv + q_proj if sy > 0 else cv + len_v
                add_box_uv(bm, pf, ua, va, z, ub, vb, z + zh, m_sand, 1.5)
                z += q_step
                idx += 1

    # 4. Recessed arched/slit tower windows on all 4 faces
    for sc, w, zb, zt in north_windows:
        _add_tower_lancet_window(bm, pf, "u", tv1, 1.0, sc, w, zb, zt, m_sand, m_frame, m_glass, helpers)
    for sc, w, zb, zt in south_windows:
        _add_tower_lancet_window(bm, pf, "u", tv0, -1.0, sc, w, zb, zt, m_sand, m_frame, m_glass, helpers)
    for sc, w, zb, zt in east_windows:
        _add_tower_lancet_window(bm, pf, "v", tu1, 1.0, sc, w, zb, zt, m_sand, m_frame, m_glass, helpers)
    for sc, w, zb, zt in west_windows:
        _add_tower_lancet_window(bm, pf, "v", tu0, -1.0, sc, w, zb, zt, m_sand, m_frame, m_glass, helpers)

    # 5. Authentic round courtyard tower clock (+v face, centered at um_t, z=18.55 m)
    _add_tower_clock(bm, pf, tv1, um_t, 18.55, m_sand, m_iron, m_clock, m_brass, helpers)

    # 6. Garden-side cantilevered viewing balcony (-v face at z=14.84 m) + recessed balcony doorway
    _add_garden_balcony(
        bm, pf, um_t, tv0, z_balc_slab, m_sand, m_plinth, m_iron,
        m_door, m_frame, m_glass, m_brass, helpers,
    )

    # 7. Corbelled red-brick machicolation gallery (`machikuły`, z=22.22..23.54)
    _add_machicolations(bm, pf, tu0, tu1, tv0, tv1, z_shaft_top, m_brick, m_sand, helpers)

    # 8. Overhanging red-brick upper storey (`brick_gothic`, z=23.54..28.58)
    _add_brick_upper_storey(bm, pf, tu0, tu1, tv0, tv1, z_mach_top, z_crown_top, m_brick, m_sand, m_iron, helpers)

    # 9. Crenellated battlements (`blanki`, z=28.58..29.86) + belvedere roof deck + flagpole/lightning rod
    _add_battlements_and_deck(
        bm, pf, tu0, tu1, tv0, tv1, z_crown_top, z_battlement_top,
        m_brick, m_sand, m_deck, m_zinc, m_copper, m_iron, helpers,
    )

    # 10. WALKABLE INTERIOR TOWER PERIMETER STAIRCASE (WIEZA-0 z=0.35 -> WIEZA-1 -> Viewing Deck z=26.90)
    #     Fits strictly inside F0 thick masonry clear interior (u=5.85..8.95, v=1.48..4.48).
    z_start = float(levels["z_floor_0"]["value"])  # 0.35
    z_deck = z_crown_top - 0.55                    # 26.90
    u_in0, u_in1 = 5.85, 8.95
    v_in0, v_in1 = 1.48, 4.48
    w_st = 0.85                                    # flight & corner landing width
    n_flights = 28                                             # 7 full turns, ~0.948 m rise per 2.15 m run
    dz_flight = (z_deck - z_start) / n_flights
    n_steps = 5

    # 4 corner landing boxes (indexed 0..3 CCW: SW, SE, NE, NW)
    corners = [
        (u_in0, v_in0, u_in0 + w_st, v_in0 + w_st),  # 0: SW
        (u_in1 - w_st, v_in0, u_in1, v_in0 + w_st),  # 1: SE
        (u_in1 - w_st, v_in1 - w_st, u_in1, v_in1),  # 2: NE
        (u_in0, v_in1 - w_st, u_in0 + w_st, v_in1),  # 3: NW
    ]
    for f_idx in range(n_flights):
        z0 = z_start + f_idx * dz_flight
        z1 = z0 + dz_flight
        side = f_idx % 4
        # Corner landing at start of flight (skip f_idx=0 where ground floor already sits)
        if f_idx > 0:
            cu0, cv0, cu1, cv1 = corners[side]
            add_box_uv(bm, pf, cu0, cv0, z0 - 0.10, cu1, cv1, z0, m_door, 1.4)

        # Stepped wooden treads along the active wall
        for si in range(n_steps):
            t0 = si / n_steps
            t1 = (si + 1) / n_steps
            zs = z0 + (z1 - z0) * t1
            if side == 0:  # South wall: SW -> SE (+u)
                ua = (u_in0 + w_st) + t0 * ((u_in1 - w_st) - (u_in0 + w_st))
                ub = (u_in0 + w_st) + t1 * ((u_in1 - w_st) - (u_in0 + w_st)) + 0.02
                add_box_uv(bm, pf, ua, v_in0, zs - 0.07, ub, v_in0 + w_st, zs, m_door, 1.2)
            elif side == 1:  # East wall: SE -> NE (+v)
                va = (v_in0 + w_st) + t0 * ((v_in1 - w_st) - (v_in0 + w_st))
                vb = (v_in0 + w_st) + t1 * ((v_in1 - w_st) - (v_in0 + w_st)) + 0.02
                add_box_uv(bm, pf, u_in1 - w_st, va, zs - 0.07, u_in1, vb, zs, m_door, 1.2)
            elif side == 2:  # North wall: NE -> NW (-u)
                ub = (u_in1 - w_st) - t0 * ((u_in1 - w_st) - (u_in0 + w_st)) + 0.02
                ua = (u_in1 - w_st) - t1 * ((u_in1 - w_st) - (u_in0 + w_st))
                add_box_uv(bm, pf, ua, v_in1 - w_st, zs - 0.07, ub, v_in1, zs, m_door, 1.2)
            else:  # West wall: NW -> SW (-v)
                vb = (v_in1 - w_st) - t0 * ((v_in1 - w_st) - (v_in0 + w_st)) + 0.02
                va = (v_in1 - w_st) - t1 * ((v_in1 - w_st) - (v_in0 + w_st))
                add_box_uv(bm, pf, u_in0, va, zs - 0.07, u_in0 + w_st, vb, zs, m_door, 1.2)

    # 4 continuous vertical wrought-iron newel posts framing the central open stairwell shaft
    for nu in (u_in0 + w_st, u_in1 - w_st):
        for nv in (v_in0 + w_st, v_in1 - w_st):
            add_box_uv(bm, pf, nu - 0.04, nv - 0.04, z_start, nu + 0.04, nv + 0.04, z_deck + 0.95, m_iron, 1.0)
