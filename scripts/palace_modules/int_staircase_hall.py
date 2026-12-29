"""
Interior Specialist Module: Grand Staircase, Turquoise Dome, Main Entrance Hall & Garden Vestibule
Pałac w Krzyżowicach (Powiatowy Zespół Szkół Nr 1 w Krzyżowicach)

Owns:
- SCHODY-G / SCHODY-G1: Grand curved marble staircase, bullnose treads, under-stair soffits,
  turned balusters, carved newel posts with urn finials, continuous molded oak handrail,
  turret marble wainscoting & window pilasters, ribbed/coffered turquoise-and-gold dome with
  stucco cornice/oculus/rosettes, and grand 2-tier brass chandelier.
- HALL-0: Main Entrance Hall (Sień Główna) — stone floor border trim, full-height dark-oak
  paneled wainscoting & dado rails, pilasters & overdoor entablatures framing all openings,
  coffered honey/dark-oak beamed ceiling, historic framed portraits, and multi-tier chandelier.
- Portal Vestibule (between F0-002 & F0-009): oak wainscoting, threshold trim, coffered soffit,
  and hanging vestibule brass lantern.
- OGROD-0: Garden Entrance Vestibule (Sień Ogrodowa z Kaflami z Delft) — Delft blue-and-white
  tiled wall panels with oak baseboard & dado rail, stone floor border, stucco cornice/medallion,
  and brass chandelier.

All doorways, passages, windows, and FPP walkable paths remain 100% unobstructed.
"""
import math


# ---------------------------------------------------------------------------
# Local Geometric & Architectural Helpers
# ---------------------------------------------------------------------------

def _add_sloped_beam(bm, pf, p0, p1, half_w, half_h, mat_idx, uv_tile=1.2):
    """Add an oriented 3D rectangular bar/rail connecting local (u, v, z) points p0 -> p1."""
    u0, v0, z0 = p0
    u1, v1, z1 = p1
    du, dv, dz = u1 - u0, v1 - v0, z1 - z0
    horiz = math.hypot(du, dv)
    length = math.sqrt(du * du + dv * dv + dz * dz)
    if length < 1e-4:
        return
    # Horizontal perpendicular in (u, v) plane
    if horiz > 1e-4:
        nx, ny = -dv / horiz, du / horiz
    else:
        nx, ny = 1.0, 0.0

    # 8 corners in local (u, v, z)
    c = [
        (u0 - nx * half_w, v0 - ny * half_w, z0 - half_h),
        (u0 + nx * half_w, v0 + ny * half_w, z0 - half_h),
        (u0 + nx * half_w, v0 + ny * half_w, z0 + half_h),
        (u0 - nx * half_w, v0 - ny * half_w, z0 + half_h),
        (u1 - nx * half_w, v1 - ny * half_w, z1 - half_h),
        (u1 + nx * half_w, v1 + ny * half_w, z1 - half_h),
        (u1 + nx * half_w, v1 + ny * half_w, z1 + half_h),
        (u1 - nx * half_w, v1 - ny * half_w, z1 + half_h),
    ]
    vs = [bm.verts.new(pf.pt(u, v, z)) for (u, v, z) in c]
    uv_l = bm.loops.layers.uv.verify()
    sl = length / uv_tile
    sw = (2.0 * half_w) / uv_tile
    sh = (2.0 * half_h) / uv_tile
    faces = [
        ((0, 1, 5, 4), [(0.0, 0.0), (0.0, sw), (sl, sw), (sl, 0.0)]),  # bottom (lengthwise U)
        ((3, 7, 6, 2), [(0.0, 0.0), (sl, 0.0), (sl, sw), (0.0, sw)]),  # top (lengthwise U)
        ((1, 2, 6, 5), [(0.0, 0.0), (0.0, sh), (sl, sh), (sl, 0.0)]),  # side +n (lengthwise U)
        ((3, 0, 4, 7), [(0.0, sh), (0.0, 0.0), (sl, 0.0), (sl, sh)]),  # side -n (lengthwise U)
        ((0, 3, 2, 1), [(0.0, 0.0), (0.0, sh), (sw, sh), (sw, 0.0)]),  # cap start
        ((4, 5, 6, 7), [(0.0, 0.0), (sw, 0.0), (sw, sh), (0.0, sh)]),  # cap end
    ]
    for idxs, uvs in faces:
        try:
            f = bm.faces.new([vs[i] for i in idxs])
        except ValueError:
            continue
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, uvs):
            loop[uv_l].uv = uv


def _add_ellipsoid(bm, pf, uc, vc, zc, rx, ry, rz, mat_idx, u_segs=14, v_segs=10,
                   pitch=0.0, roll=0.0, yaw=0.0):
    """Smooth sculpted 3D ellipsoid in local (u, v, z) space with optional pitch/roll/yaw."""
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    cy, sy = math.cos(yaw), math.sin(yaw)

    def xform(x, y, z):
        # Pitch around local X (u)
        y1 = y * cp - z * sp
        z1 = y * sp + z * cp
        # Roll around local Y (v)
        x2 = x * cr + z1 * sr
        z2 = -x * sr + z1 * cr
        # Yaw around local Z
        x3 = x2 * cy - y1 * sy
        y3 = x2 * sy + y1 * cy
        return pf.pt(uc + x3, vc + y3, zc + z2)

    uv_l = bm.loops.layers.uv.verify()
    rings = []
    for iv in range(1, v_segs):
        phi = -0.5 * math.pi + math.pi * (iv / v_segs)
        cphi, sphi = math.cos(phi), math.sin(phi)
        ring = []
        for iu in range(u_segs):
            th = 2.0 * math.pi * iu / u_segs
            ring.append(bm.verts.new(xform(rx * cphi * math.cos(th), ry * cphi * math.sin(th), rz * sphi)))
        rings.append(ring)
    v_bot = bm.verts.new(xform(0.0, 0.0, -rz))
    v_top = bm.verts.new(xform(0.0, 0.0, rz))

    for iu in range(u_segs):
        jn = (iu + 1) % u_segs
        try:
            fb = bm.faces.new([v_bot, rings[0][jn], rings[0][iu]])
            fb.material_index = mat_idx
            fb.smooth = True
        except ValueError:
            pass
        try:
            ft = bm.faces.new([v_top, rings[-1][iu], rings[-1][jn]])
            ft.material_index = mat_idx
            ft.smooth = True
        except ValueError:
            pass

    for r in range(len(rings) - 1):
        for iu in range(u_segs):
            jn = (iu + 1) % u_segs
            try:
                f = bm.faces.new([rings[r][iu], rings[r][jn], rings[r + 1][jn], rings[r + 1][iu]])
            except ValueError:
                continue
            f.material_index = mat_idx
            f.smooth = True
            for loop, uv in zip(f.loops, [
                (iu / u_segs, r / v_segs), (jn / u_segs, r / v_segs),
                (jn / u_segs, (r + 1) / v_segs), (iu / u_segs, (r + 1) / v_segs),
            ]):
                loop[uv_l].uv = uv


def _add_swept_tube(bm, pf, pts_radii, mat_idx, segs=10, cap_start=True, cap_end=True):
    """Smooth variable-radius organic tube along [(u, v, z, r), ...] in local palace space."""
    if len(pts_radii) < 2:
        return
    uv_l = bm.loops.layers.uv.verify()
    rings = []
    n = len(pts_radii)
    for i, (u, v, z, r) in enumerate(pts_radii):
        if i == 0:
            tu, tv, tz = pts_radii[1][0] - u, pts_radii[1][1] - v, pts_radii[1][2] - z
        elif i == n - 1:
            tu, tv, tz = u - pts_radii[i - 1][0], v - pts_radii[i - 1][1], z - pts_radii[i - 1][2]
        else:
            tu = pts_radii[i + 1][0] - pts_radii[i - 1][0]
            tv = pts_radii[i + 1][1] - pts_radii[i - 1][1]
            tz = pts_radii[i + 1][2] - pts_radii[i - 1][2]
        tl = math.sqrt(tu * tu + tv * tv + tz * tz)
        if tl < 1e-6:
            tu, tv, tz = 0.0, 0.0, 1.0
        else:
            tu, tv, tz = tu / tl, tv / tl, tz / tl

        # Stable orthonormal frame (ref vector not parallel to tangent)
        if abs(tz) < 0.9:
            rx0, ry0, rz0 = 0.0, 0.0, 1.0
        else:
            rx0, ry0, rz0 = 1.0, 0.0, 0.0
        # b1 = normalize(t x ref)
        b1x = tv * rz0 - tz * ry0
        b1y = tz * rx0 - tu * rz0
        b1z = tu * ry0 - tv * rx0
        b1l = math.sqrt(b1x * b1x + b1y * b1y + b1z * b1z)
        b1x, b1y, b1z = b1x / b1l, b1y / b1l, b1z / b1l
        # b2 = t x b1
        b2x = tv * b1z - tz * b1y
        b2y = tz * b1x - tu * b1z
        b2z = tu * b1y - tv * b1x

        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            pu = u + r * (ca * b1x + sa * b2x)
            pv = v + r * (ca * b1y + sa * b2y)
            pz = z + r * (ca * b1z + sa * b2z)
            ring.append(bm.verts.new(pf.pt(pu, pv, pz)))
        rings.append(ring)

    for i in range(n - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            try:
                f = bm.faces.new([rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]])
            except ValueError:
                continue
            f.material_index = mat_idx
            f.smooth = True
            for loop, uv in zip(f.loops, [
                (s / segs, i / max(1, n - 1)), (sn / segs, i / max(1, n - 1)),
                (sn / segs, (i + 1) / max(1, n - 1)), (s / segs, (i + 1) / max(1, n - 1)),
            ]):
                loop[uv_l].uv = uv

    if cap_start:
        try:
            f0 = bm.faces.new(list(reversed(rings[0])))
            f0.material_index = mat_idx
            f0.smooth = True
        except ValueError:
            pass
    if cap_end:
        try:
            f1 = bm.faces.new(rings[-1])
            f1.material_index = mat_idx
            f1.smooth = True
        except ValueError:
            pass


def _add_staircase_lion_pedestal(bm, pf, uc, vc, z_g, mat_white, mat_grey, mat_brass, helpers, yaw_deg=14.0):
    """
    Iconic sculpted white-marble Krzyżowice Palace Heraldic Lion ('lew na schodach', Biała Karta photos 77-79)
    perched on a curved Baroque volute-scroll pedestal at the foot of SCHODY-G.
    Local sculpture frame: +y_loc points forward (toward HALL-0 / -v rotated by yaw_deg), +x_loc is lion's left.
    """
    add_box = helpers["add_box_uv"]
    add_bev = helpers["add_beveled_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]

    # --- 1. Curved Baroque Marble Parapet / Scroll Pedestal (z_g .. z_g + 1.04) ---
    z_ped = z_g + 1.04
    # Stepped base plinth
    add_box(bm, pf, uc - 0.165, vc - 0.22, z_g, uc + 0.165, vc + 0.24, z_g + 0.14, mat_grey, 1.0)
    add_bev(bm, pf, uc - 0.155, vc - 0.20, z_g + 0.14, uc + 0.155, vc + 0.22, z_g + 0.22, inset=0.022, mat_idx=mat_white, uv_tile=1.0)
    # Sculpted pedestal body
    add_box(bm, pf, uc - 0.130, vc - 0.17, z_g + 0.22, uc + 0.130, vc + 0.20, z_ped - 0.12, mat_white, 1.0)
    # Recessed marble side panels
    add_box(bm, pf, uc - 0.138, vc - 0.11, z_g + 0.30, uc + 0.138, vc + 0.14, z_ped - 0.20, mat_grey, 0.8)
    # Carved Baroque acanthus volute scroll bracket on the front (-v) face (photo 77 & 79)
    for k, (dy, dz, rad) in enumerate([
        (-0.19, 0.34, 0.068), (-0.21, 0.50, 0.082), (-0.22, 0.68, 0.095), (-0.19, 0.84, 0.078),
    ]):
        _add_ellipsoid(bm, pf, uc, vc + dy, z_g + dz, 0.105, rad * 0.72, rad, mat_white, u_segs=10, v_segs=8)
    # Spiral volute coils on front cheeks of pedestal
    for sx in (-1.0, 1.0):
        add_cyl(bm, pf, uc + sx * 0.10, vc - 0.20, 0.048, 0.048, z_g + 0.72, z_g + 0.84, mat_white, segs=10)
    # Molded overhanging cornice cap & cushion slab
    add_box(bm, pf, uc - 0.152, vc - 0.21, z_ped - 0.12, uc + 0.152, vc + 0.23, z_ped - 0.06, mat_grey, 1.0)
    add_box(bm, pf, uc - 0.170, vc - 0.24, z_ped - 0.06, uc + 0.170, vc + 0.26, z_ped, mat_white, 1.0)

    # --- 2. Sculpted White-Marble Heraldic Lion Perched on Pedestal (z = z_ped .. z_ped + 0.56) ---
    # Local transform: forward (+fy) = -v rotated by yaw_deg toward +u (greeting visitors in HALL-0!)
    yaw = math.radians(yaw_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)

    def lp(lx, ly, lz):
        """Convert lion-local (right/left x, forward y, up z) to palace (u, v, z)."""
        # Forward (ly > 0) points along (+sin(yaw), -cos(yaw)) in (u, v)
        # Right   (lx > 0) points along (+cos(yaw), +sin(yaw)) in (u, v)
        u = uc + lx * cy + ly * sy
        v = vc + lx * sy - ly * cy
        return (u, v, z_ped + lz)

    def ltube(pts_local_r, mat=mat_white, segs=10, cap_s=True, cap_e=True):
        pts_pal = [(*lp(x, y, z), r) for (x, y, z, r) in pts_local_r]
        _add_swept_tube(bm, pf, pts_pal, mat, segs=segs, cap_start=cap_s, cap_end=cap_e)

    def lellip(lx, ly, lz, rx, ry, rz, mat=mat_white, u_segs=12, v_segs=9, pitch=0.0, roll=0.0, lyaw=0.0):
        u, v, z = lp(lx, ly, lz)
        # Map lion-local orientation to palace yaw (forward is -v, so +pi offset + yaw)
        _add_ellipsoid(bm, pf, u, v, z, rx, ry, rz, mat, u_segs=u_segs, v_segs=v_segs,
                       pitch=pitch, roll=roll, yaw=math.pi + yaw + lyaw)

    # Lion base cushion plinth
    add_box(bm, pf, uc - 0.145, vc - 0.21, z_ped, uc + 0.145, vc + 0.23, z_ped + 0.032, mat_white, 0.8)

    # A) Spine, Muscular Waist & Proud Arched Chest (swept organic torso)
    ltube([
        (0.0, -0.22, 0.13, 0.072),
        (0.0, -0.15, 0.16, 0.095),
        (0.0, -0.05, 0.18, 0.088),
        (0.0,  0.05, 0.24, 0.116),
        (0.0,  0.12, 0.30, 0.124),
        (0.0,  0.15, 0.36, 0.092),
    ], mat=mat_white, segs=12)
    # Broad muscular ribcage & chest mass
    lellip(0.0, 0.07, 0.25, 0.115, 0.125, 0.115, pitch=0.35)

    # B) Crouched Feline Hindquarters / Haunches & Tucked Hind Paws
    for sx in (-1.0, 1.0):
        # Sculpted thigh / haunch
        lellip(sx * 0.078, -0.15, 0.165, 0.068, 0.105, 0.088, pitch=-0.38, roll=sx * 0.15)
        # Lower hind leg sweeping back to hock then forward to resting paw
        ltube([
            (sx * 0.082, -0.15, 0.15, 0.048),
            (sx * 0.090, -0.21, 0.08, 0.036),
            (sx * 0.082, -0.13, 0.055, 0.034),
            (sx * 0.076, -0.07, 0.052, 0.038),
        ], mat=mat_white, segs=10)
        # Hind paw pads/toes
        lellip(sx * 0.076, -0.06, 0.052, 0.036, 0.044, 0.026)

    # C) Curved Lion Tail Sweeping Up Over the Right Haunch + Sculpted Tuft (photo 77)
    ltube([
        (0.0,  -0.23, 0.14, 0.024),
        (0.04, -0.26, 0.18, 0.022),
        (0.09, -0.23, 0.23, 0.020),
        (0.11, -0.16, 0.25, 0.019),
        (0.10, -0.10, 0.24, 0.021),
    ], mat=mat_white, segs=8)
    # Teardrop tail tuft resting on flank
    lellip(0.095, -0.08, 0.235, 0.030, 0.048, 0.028, pitch=0.25)

    # D) Rich Layered Baroque Mane ('grzywa') Framing Neck, Shoulders & Head
    lellip(0.0, 0.12, 0.355, 0.125, 0.115, 0.120, pitch=0.22)
    n_locks = 14
    for i in range(n_locks):
        ang = 2.0 * math.pi * i / n_locks
        # Radial locks fanning around the lion's head & cascading onto shoulders
        lx_m = 0.098 * math.cos(ang)
        lz_m = 0.375 + 0.095 * math.sin(ang)
        ly_m = 0.135 - 0.04 * (0.5 - 0.5 * math.sin(ang))
        ltube([
            (lx_m * 0.72, ly_m + 0.03, lz_m + 0.02, 0.034),
            (lx_m * 1.05, ly_m - 0.03, lz_m - 0.02, 0.030),
            (lx_m * 1.12, ly_m - 0.09, lz_m - 0.06, 0.016),
        ], mat=mat_white, segs=8)

    # E) Sculpted Expressive Roaring Lion Head (photo 78)
    # Cranium
    lellip(0.0, 0.175, 0.415, 0.076, 0.088, 0.078, pitch=0.12)
    # Prominent brow ridge & cheekbones
    lellip(0.0, 0.225, 0.435, 0.062, 0.036, 0.026)
    for sx in (-1.0, 1.0):
        lellip(sx * 0.048, 0.215, 0.405, 0.032, 0.036, 0.030)
        # Rounded feline ears peeking through mane
        lellip(sx * 0.068, 0.155, 0.478, 0.026, 0.022, 0.030, roll=sx * 0.35)
    # Broad feline upper muzzle / snout & nose bridge
    lellip(0.0, 0.245, 0.405, 0.048, 0.056, 0.036, pitch=-0.12)
    lellip(0.0, 0.285, 0.408, 0.026, 0.022, 0.020)
    # Open roaring lower jaw + shaded inner mouth recess
    lellip(0.0, 0.232, 0.376, 0.030, 0.038, 0.026, mat=mat_grey)
    lellip(0.0, 0.240, 0.350, 0.038, 0.050, 0.022, pitch=-0.38)

    # F) Muscular Forelegs & Paws Clasping the Curved Baroque Heraldic Cornucopia / Shield Scroll
    for sx in (-1.0, 1.0):
        # Shoulder mass
        lellip(sx * 0.095, 0.09, 0.26, 0.055, 0.065, 0.070)
        # Foreleg curving down and forward to clasp the scroll
        ltube([
            (sx * 0.095, 0.09, 0.25, 0.044),
            (sx * 0.102, 0.14, 0.16, 0.038),
            (sx * 0.088, 0.20, 0.12, 0.034),
            (sx * 0.062, 0.23, 0.13, 0.036),
        ], mat=mat_white, segs=10)
        # Sculpted front lion paw with toes gripping the cartouche/scroll
        lellip(sx * 0.058, 0.235, 0.135, 0.034, 0.038, 0.030)

    # G) Curved Baroque Heraldic Cornucopia / Scroll Shield Clasped by the Lion (photos 77 & 78)
    ltube([
        (0.0, 0.22, 0.05, 0.026),
        (0.0, 0.26, 0.14, 0.042),
        (0.0, 0.27, 0.26, 0.054),
        (0.0, 0.26, 0.38, 0.064),
        (0.0, 0.24, 0.48, 0.074),
    ], mat=mat_white, segs=12)
    # Flared fluted top rim & subtle gilt collar accent on scroll
    u_r, v_r, z_r = lp(0.0, 0.238, 0.485)
    add_cyl(bm, pf, u_r, v_r, 0.078, 0.086, z_r - 0.02, z_r + 0.025, mat_grey, segs=12)
    u_b, v_b, z_b = lp(0.0, 0.265, 0.24)
    add_cyl(bm, pf, u_b, v_b, 0.056, 0.056, z_b - 0.015, z_b + 0.015, mat_brass, segs=12)


def _add_turned_baluster(bm, pf, uc, vc, z_bot, z_top, mat_stone, mat_accent, helpers):
    """Classical lathe-turned stone/marble baluster with square plinth, vase belly, neck, and abacus."""
    add_box = helpers["add_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]
    h = z_top - z_bot
    if h < 0.25:
        return
    # Square base plinth
    add_box(bm, pf, uc - 0.052, vc - 0.052, z_bot, uc + 0.052, vc + 0.052, z_bot + h * 0.11, mat_accent, 0.8)
    # Turned profile (vase-shaped Baroque/Neo-Renaissance baluster)
    prof = [
        (0.11, 0.18, 0.044, 0.028),
        (0.18, 0.36, 0.028, 0.054),
        (0.36, 0.52, 0.054, 0.046),
        (0.52, 0.72, 0.046, 0.024),
        (0.72, 0.82, 0.024, 0.038),
        (0.82, 0.90, 0.038, 0.030),
    ]
    for f0, f1, r0, r1 in prof:
        add_cyl(bm, pf, uc, vc, r0, r1, z_bot + h * f0, z_bot + h * f1, mat_stone, segs=10, cap=False)
    # Top square abacus cap
    add_box(bm, pf, uc - 0.050, vc - 0.050, z_bot + h * 0.90, uc + 0.050, vc + 0.050, z_top, mat_accent, 0.8)


def _add_carved_newel(bm, pf, uc, vc, z_bot, z_cap, mat_white, mat_grey, mat_brass, helpers, finial_scale=0.52):
    """Carved square marble newel post with molded plinth, recessed side panels, cornice cap, and urn finial."""
    add_box = helpers["add_box_uv"]
    add_bev = helpers["add_beveled_box_uv"]
    add_urn = helpers["add_urn_finial"]

    # Stepped base plinth
    add_box(bm, pf, uc - 0.155, vc - 0.155, z_bot, uc + 0.155, vc + 0.155, z_bot + 0.12, mat_grey, 1.0)
    add_bev(bm, pf, uc - 0.145, vc - 0.145, z_bot + 0.12, uc + 0.145, vc + 0.145, z_bot + 0.20, inset=0.025, mat_idx=mat_white, uv_tile=1.0)
    # Main square shaft
    add_box(bm, pf, uc - 0.115, vc - 0.115, z_bot + 0.20, uc + 0.115, vc + 0.115, z_cap - 0.12, mat_white, 1.0)
    # Subtle carved side relief panels on all 4 faces
    zp0, zp1 = z_bot + 0.28, z_cap - 0.20
    if zp1 > zp0 + 0.10:
        add_box(bm, pf, uc - 0.124, vc - 0.072, zp0, uc + 0.124, vc + 0.072, zp1, mat_grey, 0.8)
        add_box(bm, pf, uc - 0.072, vc - 0.124, zp0, uc + 0.072, vc + 0.124, zp1, mat_grey, 0.8)
    # Molded necking & overhanging cornice cap
    add_box(bm, pf, uc - 0.135, vc - 0.135, z_cap - 0.12, uc + 0.135, vc + 0.135, z_cap - 0.06, mat_grey, 1.0)
    add_box(bm, pf, uc - 0.160, vc - 0.160, z_cap - 0.06, uc + 0.160, vc + 0.160, z_cap, mat_white, 1.0)
    # Sculpted urn/ball finial on top
    add_urn(bm, pf, uc, vc, z_cap, mat_white, scale=finial_scale)
    # Subtle brass collar ring at urn neck
    helpers["add_cylinder_uv"](bm, pf, uc, vc, 0.042 * finial_scale / 0.5, 0.042 * finial_scale / 0.5,
                               z_cap + 0.10 * finial_scale, z_cap + 0.14 * finial_scale, mat_brass, segs=10)


def _add_grand_chandelier(bm, pf, uc, vc, z_ceil, drop_len, mat_brass, mat_lamp, mat_white, helpers,
                          tiers=2, r_low=0.72, arms_low=10, r_high=0.44, arms_high=6):
    """Detailed multi-tier historic brass chandelier with S-scroll curved arms, bobèches, candle sleeves, and glowing bulbs."""
    add_cyl = helpers["add_cylinder_uv"]
    z_low = z_ceil - drop_len
    z_high = z_low + (0.46 if tiers >= 2 else 0.0)

    # Ceiling canopy rosette & stem
    add_cyl(bm, pf, uc, vc, 0.22, 0.16, z_ceil - 0.06, z_ceil, mat_brass, 16)
    add_cyl(bm, pf, uc, vc, 0.14, 0.05, z_ceil - 0.15, z_ceil - 0.06, mat_brass, 14)
    # Hanging chain / central rod with decorative turned bosses
    add_cyl(bm, pf, uc, vc, 0.022, 0.022, z_low - 0.06, z_ceil - 0.14, mat_brass, 10)
    n_boss = max(2, int((z_ceil - z_high) / 0.55))
    for k in range(1, n_boss):
        zb = z_high + (z_ceil - 0.20 - z_high) * (k / n_boss)
        add_cyl(bm, pf, uc, vc, 0.028, 0.052, zb - 0.04, zb, mat_brass, 10)
        add_cyl(bm, pf, uc, vc, 0.052, 0.028, zb, zb + 0.04, mat_brass, 10)

    # Central turned brass baluster body
    add_cyl(bm, pf, uc, vc, 0.06, 0.15, z_low - 0.10, z_low + 0.04, mat_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.15, 0.07, z_low + 0.04, z_low + 0.18, mat_brass, 14)
    add_cyl(bm, pf, uc, vc, 0.07, 0.11, z_low + 0.18, z_low + 0.34, mat_brass, 14)
    if tiers >= 2:
        add_cyl(bm, pf, uc, vc, 0.11, 0.05, z_low + 0.34, z_high + 0.12, mat_brass, 14)
        add_cyl(bm, pf, uc, vc, 0.09, 0.03, z_high + 0.12, z_high + 0.26, mat_brass, 12)
    # Bottom pendant finial drop
    add_cyl(bm, pf, uc, vc, 0.09, 0.02, z_low - 0.22, z_low - 0.10, mat_brass, 12)
    add_cyl(bm, pf, uc, vc, 0.02, 0.055, z_low - 0.29, z_low - 0.22, mat_brass, 10)
    add_cyl(bm, pf, uc, vc, 0.055, 0.01, z_low - 0.35, z_low - 0.29, mat_brass, 10)

    def build_tier(z_hub, radius, n_arms, phase_offset=0.0):
        # Hub collar ring
        add_cyl(bm, pf, uc, vc, radius * 0.18, radius * 0.18, z_hub - 0.025, z_hub + 0.035, mat_brass, 14)
        for i in range(n_arms):
            a = 2.0 * math.pi * i / n_arms + phase_offset
            ca, sa = math.cos(a), math.sin(a)
            # Slender 6-segment S-scroll curved tubular brass arm
            pts = [
                (uc + 0.07 * ca, vc + 0.07 * sa, z_hub + 0.01),
                (uc + radius * 0.24 * ca, vc + radius * 0.24 * sa, z_hub - 0.07),
                (uc + radius * 0.45 * ca, vc + radius * 0.45 * sa, z_hub - 0.13),
                (uc + radius * 0.68 * ca, vc + radius * 0.68 * sa, z_hub - 0.11),
                (uc + radius * 0.88 * ca, vc + radius * 0.88 * sa, z_hub - 0.04),
                (uc + radius * ca, vc + radius * sa, z_hub + 0.04),
            ]
            for s in range(len(pts) - 1):
                _add_sloped_beam(bm, pf, pts[s], pts[s + 1], 0.0085, 0.010, mat_brass, uv_tile=0.5)
            # Delicate upper scroll brace
            _add_sloped_beam(
                bm, pf,
                (uc + 0.06 * ca, vc + 0.06 * sa, z_hub + 0.11),
                (uc + radius * 0.50 * ca, vc + radius * 0.50 * sa, z_hub - 0.10),
                0.0055, 0.0065, mat_brass, uv_tile=0.5,
            )
            # Slender bobèche drip saucer
            ax, ay = uc + radius * ca, vc + radius * sa
            add_cyl(bm, pf, ax, ay, 0.018, 0.056, z_hub + 0.03, z_hub + 0.062, mat_brass, 12)
            # Slim ivory candle sleeve
            add_cyl(bm, pf, ax, ay, 0.013, 0.013, z_hub + 0.062, z_hub + 0.175, mat_white, 10)
            # Teardrop glowing flame bulb
            add_cyl(bm, pf, ax, ay, 0.012, 0.022, z_hub + 0.175, z_hub + 0.22, mat_lamp, 10)
            add_cyl(bm, pf, ax, ay, 0.022, 0.005, z_hub + 0.22, z_hub + 0.275, mat_lamp, 10)

    build_tier(z_low, r_low, arms_low, phase_offset=0.0)
    if tiers >= 2:
        build_tier(z_high, r_high, arms_high, phase_offset=math.pi / arms_high)


def _add_pilaster(bm, pf, axis, wall_coord, inward_sign, s_c, z_bot, z_top, mat_main, mat_trim, helpers,
                  width=0.22, depth=0.065):
    """Classical interior pilaster with molded pedestal, paneled shaft, and stepped capital."""
    add_box = helpers["add_box_uv"]

    def box_wall(s0, s1, d0, d1, za, zb, mat):
        c0 = wall_coord + inward_sign * d0
        c1 = wall_coord + inward_sign * d1
        if axis == "u":
            add_box(bm, pf, s0, min(c0, c1), za, s1, max(c0, c1), zb, mat, 1.4)
        else:
            add_box(bm, pf, min(c0, c1), s0, za, max(c0, c1), s1, zb, mat, 1.4)

    hw = width * 0.5
    # Pedestal base
    box_wall(s_c - hw - 0.025, s_c + hw + 0.025, 0.0, depth + 0.025, z_bot, z_bot + 0.16, mat_main)
    box_wall(s_c - hw - 0.012, s_c + hw + 0.012, 0.0, depth + 0.012, z_bot + 0.16, z_bot + 0.24, mat_trim)
    # Main shaft
    box_wall(s_c - hw, s_c + hw, 0.0, depth, z_bot + 0.24, z_top - 0.20, mat_main)
    # Recessed decorative shaft flute/panel strip
    box_wall(s_c - hw * 0.45, s_c + hw * 0.45, depth, depth + 0.014, z_bot + 0.34, z_top - 0.30, mat_trim)
    # Stepped capital
    box_wall(s_c - hw - 0.015, s_c + hw + 0.015, 0.0, depth + 0.015, z_top - 0.20, z_top - 0.11, mat_trim)
    box_wall(s_c - hw - 0.032, s_c + hw + 0.032, 0.0, depth + 0.032, z_top - 0.11, z_top, mat_main)


def _add_oak_wainscot_segment(bm, pf, axis, wall_coord, inward_sign, s0, s1, z_fl, z_top,
                              mat_dark, mat_honey, helpers, full_height=True):
    """Authentic Krzyżowice Palace dark-oak wainscoting (boazeria) with baseboard, dado rail, and raised panels."""
    span = s1 - s0
    if span < 0.25:
        return
    add_box = helpers["add_box_uv"]

    def box_wall(sa, sb, d0, d1, za, zb, mat, tile=1.5):
        c0 = wall_coord + inward_sign * d0
        c1 = wall_coord + inward_sign * d1
        if axis == "u":
            add_box(bm, pf, sa, min(c0, c1), za, sb, max(c0, c1), zb, mat, tile)
        else:
            add_box(bm, pf, min(c0, c1), sa, za, max(c0, c1), sb, zb, mat, tile)

    z_dado = z_fl + 1.06
    # Baseboard plinth
    box_wall(s0, s1, 0.0, 0.065, z_fl, z_fl + 0.15, mat_dark, 1.4)
    # Backing panel
    box_wall(s0, s1, 0.0, 0.032, z_fl + 0.15, z_top, mat_dark, 1.6)
    # Projecting molded dado rail
    box_wall(s0, s1, 0.0, 0.075, z_dado - 0.04, z_dado + 0.04, mat_dark, 1.2)
    # Top cornice rail
    if full_height:
        box_wall(s0, s1, 0.0, 0.088, z_top - 0.11, z_top, mat_dark, 1.2)
        box_wall(s0, s1, 0.0, 0.060, z_top - 0.17, z_top - 0.11, mat_honey, 1.2)

    # Vertical stiles & recessed honey-oak raised panels
    n_panels = max(1, int(round(span / 0.82)))
    pw = span / n_panels
    for i in range(n_panels):
        pa = s0 + i * pw
        pb = pa + pw
        # Dividing stile
        if i > 0:
            box_wall(pa - 0.045, pa + 0.045, 0.030, 0.055, z_fl + 0.15, z_top - 0.12, mat_dark, 1.2)
        # Lower dado inset panel
        if pw > 0.34:
            box_wall(pa + 0.10, pb - 0.10, 0.032, 0.050, z_fl + 0.24, z_dado - 0.12, mat_honey, 1.4)
        # Upper tall raised panel
        if full_height and pw > 0.34 and z_top - z_dado > 0.55:
            box_wall(pa + 0.10, pb - 0.10, 0.032, 0.048, z_dado + 0.13, z_top - 0.26, mat_honey, 1.6)
            box_wall(pa + 0.15, pb - 0.15, 0.048, 0.060, z_dado + 0.18, z_top - 0.31, mat_dark, 1.4)


def _add_door_entablature(bm, pf, axis, wall_coord, inward_sign, s_open0, s_open1, z_fl, z_lintel,
                          mat_dark, mat_honey, helpers, arched=False):
    """Frame an interior door or passage with flanking pilasters and a molded overdoor entablature (100% clear!)."""
    add_box = helpers["add_box_uv"]
    pil_w = 0.20
    # Flanking pilasters placed cleanly OUTSIDE [s_open0, s_open1]
    _add_pilaster(bm, pf, axis, wall_coord, inward_sign, s_open0 - pil_w * 0.5 - 0.02, z_fl, z_lintel + 0.04,
                  mat_dark, mat_honey, helpers, width=pil_w, depth=0.065)
    _add_pilaster(bm, pf, axis, wall_coord, inward_sign, s_open1 + pil_w * 0.5 + 0.02, z_fl, z_lintel + 0.04,
                  mat_dark, mat_honey, helpers, width=pil_w, depth=0.065)

    # Molded overdoor frieze & projecting cornice cap above z_lintel
    sa = s_open0 - pil_w - 0.05
    sb = s_open1 + pil_w + 0.05
    c0 = wall_coord
    c1 = wall_coord + inward_sign * 0.085
    c2 = wall_coord + inward_sign * 0.115
    if axis == "u":
        add_box(bm, pf, sa, min(c0, c1), z_lintel + 0.02, sb, max(c0, c1), z_lintel + 0.20, mat_dark, 1.2)
        add_box(bm, pf, sa - 0.04, min(c0, c2), z_lintel + 0.20, sb + 0.04, max(c0, c2), z_lintel + 0.28, mat_dark, 1.2)
    else:
        add_box(bm, pf, min(c0, c1), sa, z_lintel + 0.02, max(c0, c1), sb, z_lintel + 0.20, mat_dark, 1.2)
        add_box(bm, pf, min(c0, c2), sa - 0.04, z_lintel + 0.20, max(c0, c2), sb + 0.04, z_lintel + 0.28, mat_dark, 1.2)

    if arched:
        # Decorative arched molding above the passage opening (stays above z_lintel - 0.05)
        span = s_open1 - s_open0
        s_mid = 0.5 * (s_open0 + s_open1)
        ca, cb = min(wall_coord, wall_coord + inward_sign * 0.09), max(wall_coord, wall_coord + inward_sign * 0.09)
        helpers["add_arch_band_uv"](
            bm, pf, axis, ca, cb, s_mid, z_lintel - 0.18,
            span * 0.46, 0.22, span * 0.52, 0.32, mat_honey, segs=12,
            a_start=0.14 * math.pi, a_end=0.86 * math.pi, uv_tile=1.2,
        )


def _add_framed_portrait(bm, pf, axis, wall_coord, inward_sign, s_c, z_bot, width, height,
                         mat_frame, mat_brass, mat_art, helpers):
    """Historic palace portrait with molded dark-oak outer frame, gilt brass inner slip, and oil-painting quad."""
    add_box = helpers["add_box_uv"]
    add_quad = helpers["add_quad_fit"]
    hw = width * 0.5
    s0, s1 = s_c - hw, s_c + hw
    z0, z1 = z_bot, z_bot + height
    c_back = wall_coord + inward_sign * 0.058
    c_front = wall_coord + inward_sign * 0.105
    c_art = wall_coord + inward_sign * 0.088
    fw = 0.065
    bw = 0.022

    if axis == "u":
        va, vb = min(c_back, c_front), max(c_back, c_front)
        # Outer dark-oak frame rails
        add_box(bm, pf, s0, va, z0, s1, vb, z0 + fw, mat_frame, 0.8)
        add_box(bm, pf, s0, va, z1 - fw, s1, vb, z1, mat_frame, 0.8)
        add_box(bm, pf, s0, va, z0 + fw, s0 + fw, vb, z1 - fw, mat_frame, 0.8)
        add_box(bm, pf, s1 - fw, va, z0 + fw, s1, vb, z1 - fw, mat_frame, 0.8)
        # Inner gilt brass fillet
        ga, gb = min(c_back, c_art + inward_sign * 0.01), max(c_back, c_art + inward_sign * 0.01)
        add_box(bm, pf, s0 + fw, ga, z0 + fw, s1 - fw, gb, z0 + fw + bw, mat_brass, 0.5)
        add_box(bm, pf, s0 + fw, ga, z1 - fw - bw, s1 - fw, gb, z1 - fw, mat_brass, 0.5)
        add_box(bm, pf, s0 + fw, ga, z0 + fw + bw, s0 + fw + bw, gb, z1 - fw - bw, mat_brass, 0.5)
        add_box(bm, pf, s1 - fw - bw, ga, z0 + fw + bw, s1 - fw, gb, z1 - fw - bw, mat_brass, 0.5)
        # Painting canvas quad facing inward_sign
        ins = fw + bw
        if inward_sign > 0:
            add_quad(bm, pf, (s0 + ins, c_art, z0 + ins), (s1 - ins, c_art, z0 + ins),
                     (s1 - ins, c_art, z1 - ins), (s0 + ins, c_art, z1 - ins), mat_art)
        else:
            add_quad(bm, pf, (s1 - ins, c_art, z0 + ins), (s0 + ins, c_art, z0 + ins),
                     (s0 + ins, c_art, z1 - ins), (s1 - ins, c_art, z1 - ins), mat_art)
    else:
        ua, ub = min(c_back, c_front), max(c_back, c_front)
        add_box(bm, pf, ua, s0, z0, ub, s1, z0 + fw, mat_frame, 0.8)
        add_box(bm, pf, ua, s0, z1 - fw, ub, s1, z1, mat_frame, 0.8)
        add_box(bm, pf, ua, s0, z0 + fw, ub, s0 + fw, z1 - fw, mat_frame, 0.8)
        add_box(bm, pf, ua, s1 - fw, z0 + fw, ub, s1, z1 - fw, mat_frame, 0.8)
        ga, gb = min(c_back, c_art + inward_sign * 0.01), max(c_back, c_art + inward_sign * 0.01)
        add_box(bm, pf, ga, s0 + fw, z0 + fw, gb, s1 - fw, z0 + fw + bw, mat_brass, 0.5)
        add_box(bm, pf, ga, s0 + fw, z1 - fw - bw, gb, s1 - fw, z1 - fw, mat_brass, 0.5)
        add_box(bm, pf, ga, s0 + fw, z0 + fw + bw, gb, s0 + fw + bw, z1 - fw - bw, mat_brass, 0.5)
        add_box(bm, pf, ga, s1 - fw - bw, z0 + fw + bw, gb, s1 - fw, z1 - fw - bw, mat_brass, 0.5)
        ins = fw + bw
        if inward_sign > 0:
            add_quad(bm, pf, (c_art, s1 - ins, z0 + ins), (c_art, s0 + ins, z0 + ins),
                     (c_art, s0 + ins, z1 - ins), (c_art, s1 - ins, z1 - ins), mat_art)
        else:
            add_quad(bm, pf, (c_art, s0 + ins, z0 + ins), (c_art, s1 - ins, z0 + ins),
                     (c_art, s1 - ins, z1 - ins), (c_art, s0 + ins, z1 - ins), mat_art)


# ---------------------------------------------------------------------------
# 1. Grand Marble Staircase & Ribbed Turquoise Dome (SCHODY-G / SCHODY-G1)
# ---------------------------------------------------------------------------

def _build_grand_staircase_and_dome(bm, pf, z_g, z_f1, z_ceil_1, mat_idx, helpers):
    add_box = helpers["add_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]
    add_prism = helpers["add_prism_uv"]
    add_bev = helpers["add_beveled_box_uv"]

    m_white = mat_idx["marble_white"]
    m_grey = mat_idx["marble_grey"]
    m_wall_m = mat_idx["staircase_marble_wall"]
    m_sand = mat_idx["sandstone"]
    m_oak_d = mat_idx["oak_dark"]
    m_oak_h = mat_idx["oak_honey"]
    m_plaster_w = mat_idx["plaster_white"]
    m_dome = mat_idx["staircase_dome_turquoise"]
    m_brass = mat_idx["brass"]
    m_lamp = mat_idx["lamp_warm"]

    cu, cv = 20.54, 13.10
    r_in, r_out = 0.18, 1.65
    n_total = 20
    riser_h = (z_f1 - z_g) / n_total  # 0.1575 m (walkable!)
    tread_slab = 0.046
    nosing = 0.032
    soffit_thick = 0.18

    # ---- A. Central Sculpted Marble Newel Column ----
    add_cyl(bm, pf, cu, cv, 0.21, 0.19, z_g, z_g + 0.16, m_grey, 16)
    add_cyl(bm, pf, cu, cv, 0.16, 0.15, z_g + 0.16, z_f1 + 0.86, m_white, 16)
    # Molded mid-level collar ring
    add_cyl(bm, pf, cu, cv, 0.19, 0.19, z_g + 1.54, z_g + 1.62, m_grey, 16)
    # Top capital + urn finial
    add_cyl(bm, pf, cu, cv, 0.15, 0.21, z_f1 + 0.86, z_f1 + 0.96, m_grey, 16)
    add_cyl(bm, pf, cu, cv, 0.22, 0.22, z_f1 + 0.96, z_f1 + 1.02, m_white, 16)
    helpers["add_urn_finial"](bm, pf, cu, cv, z_f1 + 1.02, m_white, scale=0.56)

    # ---- B. Lower Flight (East side, 4 straight steps, v: 12.06 -> 13.10) ----
    step_dv_lo = 1.04 / 4.0
    rail_pts = []
    for i in range(4):
        zt = z_g + (i + 1) * riser_h
        va = 12.06 + i * step_dv_lo
        vb = 12.06 + (i + 1) * step_dv_lo + 0.02
        # Structural riser & soffit body
        zb = max(z_g, zt - riser_h - soffit_thick)
        add_box(bm, pf, cu + r_in, va, zb, cu + r_out, vb, zt - tread_slab, m_grey, 1.4)
        # Crisp bullnose marble tread overhanging leading edge (va - nosing)
        extra_u = 0.08 if i == 0 else 0.0  # slightly flared welcome bottom step
        add_box(bm, pf, cu + r_in - extra_u, va - nosing, zt - tread_slab,
                cu + r_out, vb, zt, m_white, 1.4)
        # Under-nosing cove shadow strip
        add_box(bm, pf, cu + r_in - extra_u, va - nosing * 0.55, zt - tread_slab - 0.018,
                cu + r_out, va + 0.01, zt - tread_slab, m_grey, 1.0)
        # Inner stringer curb & turned baluster
        bu = cu + r_in + 0.075
        bv = va + step_dv_lo * 0.45
        add_box(bm, pf, cu + r_in - 0.02, va - 0.01, zt - 0.02, cu + r_in + 0.14, vb, zt + 0.055, m_grey, 1.0)
        _add_turned_baluster(bm, pf, bu, bv, zt + 0.055, zt + 0.88, m_white, m_grey, helpers)
        rail_pts.append((bu, bv, zt + 0.90))

    # Iconic Krzyżowice Palace Marble Lion ('lew na schodach') on curved Baroque volute pedestal
    # Placed cleanly at the inner balustrade foot (u=20.795, v=11.98) — stair walk path u=20.92..22.19 is 100% clear!
    _add_staircase_lion_pedestal(bm, pf, cu + r_in + 0.075, 11.98, z_g, m_white, m_grey, m_brass, helpers, yaw_deg=14.0)
    rail_pts.insert(0, (cu + r_in + 0.075, 12.16, z_g + 1.02))

    # ---- C. Curved 180-deg Apse Flight (12 radial wedge steps, angle 0 -> pi) ----
    for i in range(12):
        zt = z_g + (4 + i + 1) * riser_h
        zb = max(z_g, zt - riser_h - soffit_thick)
        a0 = math.pi * i / 12.0
        a1 = math.pi * (i + 1) / 12.0
        am = 0.5 * (a0 + a1)
        # Slightly wider bullnose leading angle (overhanging toward a0)
        a_nose = a0 - 0.032

        # Structural riser & soffit wedge
        wedge_body = [
            (cu + r_in * math.cos(a0), cv + r_in * math.sin(a0)),
            (cu + r_out * math.cos(a0), cv + r_out * math.sin(a0)),
            (cu + r_out * math.cos(am), cv + r_out * math.sin(am)),
            (cu + r_out * math.cos(a1), cv + r_out * math.sin(a1)),
            (cu + r_in * math.cos(a1), cv + r_in * math.sin(a1)),
        ]
        add_prism(bm, pf, wedge_body, zb, zt - tread_slab, m_grey, 1.4)

        # Bullnose white-marble tread slab
        wedge_tread = [
            (cu + r_in * math.cos(a_nose), cv + r_in * math.sin(a_nose)),
            (cu + r_out * math.cos(a_nose), cv + r_out * math.sin(a_nose)),
            (cu + r_out * math.cos(am), cv + r_out * math.sin(am)),
            (cu + r_out * math.cos(a1), cv + r_out * math.sin(a1)),
            (cu + r_in * math.cos(a1), cv + r_in * math.sin(a1)),
        ]
        add_prism(bm, pf, wedge_tread, zt - tread_slab, zt, m_white, 1.4)

        # Turned baluster along inner curve (every step)
        r_bal = r_in + 0.095
        bu = cu + r_bal * math.cos(am)
        bv = cv + r_bal * math.sin(am)
        _add_turned_baluster(bm, pf, bu, bv, zt, zt + 0.88, m_white, m_grey, helpers)
        rail_pts.append((bu, bv, zt + 0.90))

    # ---- D. Upper Flight (West side, 4 straight steps, v: 13.10 -> 12.14, flush at z_f1=3.50) ----
    step_dv_hi = 0.96 / 4.0
    for i in range(4):
        zt = z_g + (16 + i + 1) * riser_h
        vb = 13.10 - i * step_dv_hi + 0.02
        va = 13.10 - (i + 1) * step_dv_hi
        # Keep under-stair soffit cleanly above F0-025 door (z=2.45)
        zb = max(z_g + 2.52, zt - riser_h - soffit_thick)
        add_box(bm, pf, cu - r_out, va, zb, cu - r_in, vb, zt - tread_slab, m_grey, 1.4)
        # Bullnose marble tread overhanging leading edge (vb + nosing)
        add_box(bm, pf, cu - r_out, va, zt - tread_slab, cu - r_in, vb + nosing, zt, m_white, 1.4)
        add_box(bm, pf, cu - r_out, vb - 0.01, zt - tread_slab - 0.018,
                cu - r_in, vb + nosing * 0.55, zt - tread_slab, m_grey, 1.0)
        bu = cu - r_in - 0.075
        bv = vb - step_dv_hi * 0.45
        add_box(bm, pf, cu - r_in - 0.14, va, zt - 0.02, cu - r_in + 0.02, vb + 0.01, zt + 0.055, m_grey, 1.0)
        _add_turned_baluster(bm, pf, bu, bv, zt + 0.055, zt + 0.88, m_white, m_grey, helpers)
        rail_pts.append((bu, bv, zt + 0.90))

    # Upper F1 landing carved newel post (keeps F1-001 at u=18.55..20.01 clear!)
    _add_carved_newel(bm, pf, cu - r_in - 0.075, 12.10, z_f1, z_f1 + 0.98, m_white, m_grey, m_brass, helpers, finial_scale=0.52)
    rail_pts.append((cu - r_in - 0.075, 12.10, z_f1 + 0.96))

    # ---- E. Continuous Molded Oak Handrail Following Entire Curved Flight ----
    for i in range(len(rail_pts) - 1):
        p0, p1 = rail_pts[i], rail_pts[i + 1]
        # Lower molded rail body (dark oak)
        _add_sloped_beam(bm, pf, p0, p1, 0.048, 0.030, m_oak_d, uv_tile=1.2)
        # Upper rounded grip cap (honey oak)
        _add_sloped_beam(
            bm, pf,
            (p0[0], p0[1], p0[2] + 0.032),
            (p1[0], p1[1], p1[2] + 0.032),
            0.038, 0.018, m_oak_h, uv_tile=1.2,
        )

    # ---- F. Stairwell Turret Marble Wainscoting & F1-045 Window Pilasters ----
    # Classical marble pilasters framing the tall stained-glass staircase window F1-045 (u=19.39..21.74, v≈14.95)
    for pu in (19.16, 21.96):
        _add_pilaster(bm, pf, "u", 14.95, -1.0, pu, z_f1, z_ceil_1 - 0.16,
                      m_white, m_grey, helpers, width=0.26, depth=0.09)
    # Molded interior sandstone/marble archivolt above F1-045 (z=6.05..6.65)
    helpers["add_arch_band_uv"](
        bm, pf, "u", 14.84, 15.02, 20.56, 5.95,
        0.92, 0.50, 1.12, 0.68, m_white, segs=16, uv_tile=1.5,
    )
    # Marble dado rail & wainscoting panels along east & west turret walls (above F1)
    for u_w, sgn in [(18.62, 1.0), (22.48, -1.0)]:
        ca, cb = min(u_w, u_w + sgn * 0.045), max(u_w, u_w + sgn * 0.045)
        add_box(bm, pf, ca, 12.25, z_f1, cb, 14.15, z_f1 + 1.25, m_wall_m, 1.8)
        da, db = min(u_w, u_w + sgn * 0.075), max(u_w, u_w + sgn * 0.075)
        add_box(bm, pf, da, 12.25, z_f1 + 1.22, db, 14.15, z_f1 + 1.30, m_grey, 1.2)
        add_box(bm, pf, da, 12.25, z_f1, db, 14.15, z_f1 + 0.14, m_grey, 1.2)

    # ---- G. Ribbed / Coffered Turquoise-and-Gold Staircase Dome & Stucco Drum ----
    dc_u, dc_v = 20.55, 13.36
    rx_d, ry_d = 1.92, 1.48
    z_drum = z_ceil_1 - 0.12   # 6.78
    z_spring = z_ceil_1 + 0.12 # 7.02
    dome_h = 1.52              # crown at z = 8.54

    # 1. Molded perimeter stucco cornice & drum ring following the 6-sided chamfered stair bay
    # (strictly inside exterior chamfer walls (17.74,14.09)->(19.35,15.64) and (23.50,14.04)->(21.88,15.62))
    cornice_pts = [
        (18.58, 11.98),  # SW
        (22.52, 11.98),  # SE
        (22.52, 13.68),  # E chamfer start
        (21.52, 14.68),  # NE chamfer end
        (19.58, 14.68),  # NW chamfer end
        (18.58, 13.68),  # W chamfer start
    ]
    n_c = len(cornice_pts)
    for i in range(n_c):
        ua, va = cornice_pts[i]
        ub, vb = cornice_pts[(i + 1) % n_c]
        _add_sloped_beam(bm, pf, (ua, va, z_drum + 0.06), (ub, vb, z_drum + 0.06), 0.09, 0.06, m_plaster_w, uv_tile=1.5)
        _add_sloped_beam(bm, pf, (ua, va, z_drum + 0.18), (ub, vb, z_drum + 0.18), 0.075, 0.06, m_sand, uv_tile=1.5)
    # Continuous gilt brass bead molding at dome springing
    n_seg = 24
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        p0 = (dc_u + rx_d * math.cos(a0), dc_v + ry_d * math.sin(a0), z_spring)
        p1 = (dc_u + rx_d * math.cos(a1), dc_v + ry_d * math.sin(a1), z_spring)
        _add_sloped_beam(bm, pf, p0, p1, 0.065, 0.055, m_plaster_w, uv_tile=1.2)
        _add_sloped_beam(
            bm, pf,
            (dc_u + (rx_d - 0.05) * math.cos(a0), dc_v + (ry_d - 0.05) * math.sin(a0), z_spring - 0.03),
            (dc_u + (rx_d - 0.05) * math.cos(a1), dc_v + (ry_d - 0.05) * math.sin(a1), z_spring - 0.03),
            0.025, 0.025, m_brass, uv_tile=0.8,
        )

    # 2. Smooth 3D elliptical dome shell (turquoise-and-gold)
    n_elev = 10
    uv_l = bm.loops.layers.uv.verify()
    rings = []
    for ie in range(n_elev + 1):
        # Elevation angle from 0 (springing) to pi/2 * 0.96 (oculus edge)
        phi = (math.pi * 0.5) * (ie / n_elev)
        cp, sp = math.cos(phi), math.sin(phi)
        z = z_spring + dome_h * sp
        ring = []
        for ia in range(n_seg):
            th = 2.0 * math.pi * ia / n_seg
            u = dc_u + rx_d * cp * math.cos(th)
            v = dc_v + ry_d * cp * math.sin(th)
            ring.append(bm.verts.new(pf.pt(u, v, z)))
        rings.append((ring, cp))

    for ie in range(n_elev):
        r0, cp0 = rings[ie]
        r1, cp1 = rings[ie + 1]
        for ia in range(n_seg):
            ib = (ia + 1) % n_seg
            th0 = 2.0 * math.pi * ia / n_seg
            th1 = 2.0 * math.pi * ib / n_seg
            # Winding facing DOWNWARD into stairwell!
            try:
                f = bm.faces.new([r0[ia], r1[ia], r1[ib], r0[ib]])
            except ValueError:
                continue
            f.material_index = m_dome
            f.smooth = True
            uvs = [
                (0.5 + 0.48 * cp0 * math.cos(th0), 0.5 + 0.48 * cp0 * math.sin(th0)),
                (0.5 + 0.48 * cp1 * math.cos(th0), 0.5 + 0.48 * cp1 * math.sin(th0)),
                (0.5 + 0.48 * cp1 * math.cos(th1), 0.5 + 0.48 * cp1 * math.sin(th1)),
                (0.5 + 0.48 * cp0 * math.cos(th1), 0.5 + 0.48 * cp0 * math.sin(th1)),
            ]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_l].uv = uv

    # 3. 12 Sculpted 3D Radial Ribs (stucco + gilt brass spine) sweeping from cornice to oculus
    n_ribs = 12
    phi_oc = math.pi * 0.36  # oculus collar at ~cos(phi_oc)=0.42
    for ir in range(n_ribs):
        th = 2.0 * math.pi * ir / n_ribs
        ct, st = math.cos(th), math.sin(th)
        for s in range(6):
            p_a = phi_oc * (s / 6.0)
            p_b = phi_oc * ((s + 1) / 6.0)
            pa = (dc_u + (rx_d - 0.04) * math.cos(p_a) * ct,
                  dc_v + (ry_d - 0.04) * math.cos(p_a) * st,
                  z_spring + dome_h * math.sin(p_a) - 0.03)
            pb = (dc_u + (rx_d - 0.04) * math.cos(p_b) * ct,
                  dc_v + (ry_d - 0.04) * math.cos(p_b) * st,
                  z_spring + dome_h * math.sin(p_b) - 0.03)
            _add_sloped_beam(bm, pf, pa, pb, 0.045, 0.035, m_plaster_w, uv_tile=1.0)
            # Gilt brass rib highlight slightly proud of stucco rib
            pa_g = (pa[0], pa[1], pa[2] - 0.025)
            pb_g = (pb[0], pb[1], pb[2] - 0.025)
            _add_sloped_beam(bm, pf, pa_g, pb_g, 0.018, 0.016, m_brass, uv_tile=0.8)

    # 4. Sculpted Oculus / Skylight Ring & Central Plaster Medallion/Rosette
    oc_cp = math.cos(phi_oc)
    z_oc = z_spring + dome_h * math.sin(phi_oc) - 0.04
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        p0 = (dc_u + rx_d * oc_cp * math.cos(a0), dc_v + ry_d * oc_cp * math.sin(a0), z_oc)
        p1 = (dc_u + rx_d * oc_cp * math.cos(a1), dc_v + ry_d * oc_cp * math.sin(a1), z_oc)
        _add_sloped_beam(bm, pf, p0, p1, 0.068, 0.048, m_plaster_w, uv_tile=1.0)
        _add_sloped_beam(
            bm, pf,
            (p0[0], p0[1], p0[2] - 0.035),
            (p1[0], p1[1], p1[2] - 0.035),
            0.024, 0.020, m_brass, uv_tile=0.8,
        )
    # Central plaster ceiling medallion rosette at dome apex
    z_apex = z_spring + dome_h - 0.02
    add_cyl(bm, pf, dc_u, dc_v, 0.46, 0.42, z_apex - 0.05, z_apex + 0.02, m_plaster_w, 18)
    add_cyl(bm, pf, dc_u, dc_v, 0.32, 0.28, z_apex - 0.09, z_apex - 0.04, m_brass, 16)
    add_cyl(bm, pf, dc_u, dc_v, 0.20, 0.16, z_apex - 0.12, z_apex - 0.08, m_plaster_w, 14)

    # 4 corner stucco rosettes in the pendentive spandrels (strictly inside chamfered bay envelope)
    for ru, rv in [(18.92, 12.24), (22.18, 12.24), (19.35, 14.32), (21.75, 14.32)]:
        add_cyl(bm, pf, ru, rv, 0.18, 0.14, z_drum + 0.02, z_drum + 0.08, m_plaster_w, 12)
        add_cyl(bm, pf, ru, rv, 0.08, 0.05, z_drum - 0.01, z_drum + 0.03, m_brass, 10)

    # ---- H. Grand 2-Tier Brass Chandelier Hanging from Dome Apex ----
    # z_apex ≈ 8.52; drop_len = 2.55 -> lower tier at z ≈ 5.97 (2.47 m above F1 floor = 100% clear!)
    _add_grand_chandelier(
        bm, pf, dc_u, dc_v, z_apex - 0.10, drop_len=2.45,
        mat_brass=m_brass, mat_lamp=m_lamp, mat_white=m_plaster_w, helpers=helpers,
        tiers=2, r_low=0.74, arms_low=10, r_high=0.45, arms_high=6,
    )


# ---------------------------------------------------------------------------
# 2. Main Entrance Hall (HALL-0) & Entrance Portal Vestibule
# ---------------------------------------------------------------------------

def _build_main_hall_and_vestibule(bm, pf, z_g, z_ceil_0, mat_idx, helpers):
    add_box = helpers["add_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]

    m_oak_d = mat_idx["oak_dark"]
    m_oak_h = mat_idx["oak_honey"]
    m_marble_g = mat_idx["marble_grey"]
    m_marble_w = mat_idx["marble_white"]
    m_brass = mat_idx["brass"]
    m_lamp = mat_idx["lamp_warm"]
    m_plaster_w = mat_idx["plaster_white"]
    m_art_gal = mat_idx["portraits_gallery"]
    m_art_oil = mat_idx["portrait_frame"]

    # HALL-0 bounds: u=20.85..27.49, v=6.03..11.29 (z_g=0.35 .. z_ceil_0=3.25)
    u0, u1 = 20.92, 27.42
    v0, v1 = 6.08, 11.24
    z_wain_top = z_g + 2.48  # 2.83 m (authentic tall Krzyżowice boazeria!)

    # ---- A. Stone Floor Border Trim (6 mm proud of marble_checker at z_g+0.015) ----
    zf0, zf1 = z_g + 0.015, z_g + 0.021
    bw = 0.24
    add_box(bm, pf, u0, v0, zf0, u1, v0 + bw, zf1, m_marble_g, 1.5)
    add_box(bm, pf, u0, v1 - bw, zf0, u1, v1, zf1, m_marble_g, 1.5)
    add_box(bm, pf, u0, v0 + bw, zf0, u0 + bw, v1 - bw, zf1, m_marble_g, 1.5)
    add_box(bm, pf, u1 - bw, v0 + bw, zf0, u1, v1 - bw, zf1, m_marble_g, 1.5)
    # Subtle inner white marble pinstripe border
    add_box(bm, pf, u0 + bw + 0.08, v0 + bw + 0.08, zf0, u1 - bw - 0.08, v0 + bw + 0.14, zf1, m_marble_w, 1.5)
    add_box(bm, pf, u0 + bw + 0.08, v1 - bw - 0.14, zf0, u1 - bw - 0.08, v1 - bw - 0.08, zf1, m_marble_w, 1.5)
    add_box(bm, pf, u0 + bw + 0.08, v0 + bw + 0.14, zf0, u0 + bw + 0.14, v1 - bw - 0.14, zf1, m_marble_w, 1.5)
    add_box(bm, pf, u1 - bw - 0.14, v0 + bw + 0.14, zf0, u1 - bw - 0.08, v1 - bw - 0.14, zf1, m_marble_w, 1.5)

    # ---- B. Full-Height Dark Oak Wainscoting (split cleanly around ALL openings!) ----
    # South wall (v0=6.08, facing +v): F0-019 door is at u=23.73..25.75
    _add_oak_wainscot_segment(bm, pf, "u", v0, 1.0, 21.02, 23.68, z_g, z_wain_top, m_oak_d, m_oak_h, helpers)
    _add_oak_wainscot_segment(bm, pf, "u", v0, 1.0, 25.80, 27.32, z_g, z_wain_top, m_oak_d, m_oak_h, helpers)
    _add_door_entablature(bm, pf, "u", v0, 1.0, 23.73, 25.75, z_g, 2.45, m_oak_d, m_oak_h, helpers, arched=False)

    # West wall (u0=20.92, facing +u): F0-024 door is at v=8.29..9.26
    _add_oak_wainscot_segment(bm, pf, "v", u0, 1.0, 6.18, 8.24, z_g, z_wain_top, m_oak_d, m_oak_h, helpers)
    _add_oak_wainscot_segment(bm, pf, "v", u0, 1.0, 9.32, 11.12, z_g, z_wain_top, m_oak_d, m_oak_h, helpers)
    _add_door_entablature(bm, pf, "v", u0, 1.0, 8.29, 9.26, z_g, 2.45, m_oak_d, m_oak_h, helpers, arched=False)

    # East wall (u1=27.42, facing -u): F0-023 door is at v=7.39..8.86
    _add_oak_wainscot_segment(bm, pf, "v", u1, -1.0, 6.18, 7.34, z_g, z_wain_top, m_oak_d, m_oak_h, helpers)
    _add_oak_wainscot_segment(bm, pf, "v", u1, -1.0, 8.92, 11.12, z_g, z_wain_top, m_oak_d, m_oak_h, helpers)
    _add_door_entablature(bm, pf, "v", u1, -1.0, 7.39, 8.86, z_g, 2.45, m_oak_d, m_oak_h, helpers, arched=False)

    # North wall (v1=11.24, facing -v):
    # F0-010 passage to Grand Staircase (u=20.80..22.94, z=0.35..2.85)
    # F0-009 passage to Main Portal (u=23.39..26.06, z=0.35..2.85)
    # F0-058 window (u=26.59..27.56, z=0.95..2.70)
    # Central pier pilaster between F0-010 and F0-009 (u=22.98..23.35)
    _add_pilaster(bm, pf, "u", v1, -1.0, 23.16, z_g, z_ceil_0 - 0.24, m_oak_d, m_oak_h, helpers, width=0.28, depth=0.08)
    # Flanking pilaster east of F0-009 (u=26.10..26.52)
    _add_pilaster(bm, pf, "u", v1, -1.0, 26.28, z_g, z_ceil_0 - 0.24, m_oak_d, m_oak_h, helpers, width=0.24, depth=0.075)
    # Arched oak portal header over F0-010 (Grand Staircase opening) & F0-009 (Main Entrance)
    add_box(bm, pf, 20.92, v1 - 0.10, 2.84, 23.02, v1, 3.00, m_oak_d, 1.2)
    add_box(bm, pf, 23.32, v1 - 0.10, 2.84, 26.16, v1, 3.00, m_oak_d, 1.2)
    helpers["add_arch_band_uv"](
        bm, pf, "u", v1 - 0.09, v1, 21.87, 2.66,
        0.92, 0.20, 1.04, 0.30, m_oak_h, segs=12, a_start=0.14 * math.pi, a_end=0.86 * math.pi, uv_tile=1.2,
    )
    # Low wainscoting below window F0-058 (z=0.35..0.93, u=26.52..27.38)
    _add_oak_wainscot_segment(bm, pf, "u", v1, -1.0, 26.52, 27.38, z_g, 0.93, m_oak_d, m_oak_h, helpers, full_height=False)

    # Corner pilasters in all 4 corners of HALL-0
    for pu, pv, ax, sgn in [
        (u0 + 0.12, v0, "u", 1.0),
        (u1 - 0.12, v0, "u", 1.0),
        (u0 + 0.12, v1, "u", -1.0),
        (u1 - 0.12, v1, "u", -1.0),
    ]:
        _add_pilaster(bm, pf, ax, pv, sgn, pu, z_g, z_ceil_0 - 0.24, m_oak_d, m_oak_h, helpers, width=0.22, depth=0.075)

    # ---- C. Historic Framed School/Palace Portraits in HALL-0 ----
    # South-west wall (u=21.55..23.15)
    _add_framed_portrait(bm, pf, "u", v0, 1.0, 22.35, z_g + 1.22, 1.18, 1.08, m_oak_d, m_brass, m_art_gal, helpers)
    # South-east wall (u=26.05..27.05)
    _add_framed_portrait(bm, pf, "u", v0, 1.0, 26.58, z_g + 1.24, 0.86, 1.04, m_oak_d, m_brass, m_art_oil, helpers)
    # East wall north section (v=9.35..10.75)
    _add_framed_portrait(bm, pf, "v", u1, -1.0, 10.02, z_g + 1.22, 1.12, 1.06, m_oak_d, m_brass, m_art_gal, helpers)
    # West wall south section (v=6.55..7.90)
    _add_framed_portrait(bm, pf, "v", u0, 1.0, 7.22, z_g + 1.24, 0.94, 1.04, m_oak_d, m_brass, m_art_oil, helpers)

    # ---- D. Coffered / Beamed Rich Oak Ceiling (HALL-0, z=2.98..3.25) ----
    # Smooth dark/coffered oak ceiling soffit (uses wood_ceiling_coffer when available)
    m_coffer = mat_idx.get("wood_ceiling_coffer", m_oak_h)
    add_box(bm, pf, u0, v0, z_ceil_0 - 0.05, u1, v1, z_ceil_0 - 0.005, m_coffer, 2.0)
    # Perimeter molded oak cornice beam
    add_box(bm, pf, u0, v0, z_ceil_0 - 0.24, u1, v0 + 0.16, z_ceil_0 - 0.04, m_oak_d, 1.4)
    add_box(bm, pf, u0, v1 - 0.16, z_ceil_0 - 0.24, u1, v1, z_ceil_0 - 0.04, m_oak_d, 1.4)
    add_box(bm, pf, u0, v0 + 0.16, z_ceil_0 - 0.24, u0 + 0.16, v1 - 0.16, z_ceil_0 - 0.04, m_oak_d, 1.4)
    add_box(bm, pf, u1 - 0.16, v0 + 0.16, z_ceil_0 - 0.24, u1, v1 - 0.16, z_ceil_0 - 0.04, m_oak_d, 1.4)
    # 5 deep molded transverse dark-oak ceiling beams (running N-S along v)
    n_beams = 5
    for i in range(n_beams):
        bu = u0 + 0.65 + i * ((u1 - u0 - 1.30) / (n_beams - 1))
        add_box(bm, pf, bu - 0.11, v0 + 0.14, z_ceil_0 - 0.26, bu + 0.11, v1 - 0.14, z_ceil_0 - 0.04, m_oak_d, 1.4)
        # Molded lower soffit trim on each beam
        add_box(bm, pf, bu - 0.13, v0 + 0.14, z_ceil_0 - 0.28, bu + 0.13, v1 - 0.14, z_ceil_0 - 0.24, m_oak_h, 1.4)
    # 2 longitudinal coffer cross-beams (running E-W along u)
    for bv in (7.75, 9.55):
        add_box(bm, pf, u0 + 0.14, bv - 0.08, z_ceil_0 - 0.20, u1 - 0.14, bv + 0.08, z_ceil_0 - 0.04, m_oak_d, 1.4)

    # ---- E. HALL-0 Grand Brass Chandelier (centered at 24.45, 8.65, clearance z >= 2.52!) ----
    add_cyl(bm, pf, 24.45, 8.65, 0.30, 0.26, z_ceil_0 - 0.08, z_ceil_0 - 0.04, m_oak_d, 14)
    _add_grand_chandelier(
        bm, pf, 24.45, 8.65, z_ceil_0 - 0.06, drop_len=0.56,
        mat_brass=m_brass, mat_lamp=m_lamp, mat_white=m_plaster_w, helpers=helpers,
        tiers=1, r_low=0.54, arms_low=8,
    )

    # ---- F. Main Entrance Portal Vestibule (u=23.58..25.88, v=11.42..12.92) ----
    # West wall wainscoting (solid between F0-009 and F0-002)
    _add_oak_wainscot_segment(bm, pf, "v", 23.58, 1.0, 11.55, 12.82, z_g, z_wain_top, m_oak_d, m_oak_h, helpers)
    # East wall low wainscoting below window F0-060 (v=11.84..12.75, z=0.95..2.70)
    _add_oak_wainscot_segment(bm, pf, "v", 25.88, -1.0, 11.55, 12.82, z_g, 0.92, m_oak_d, m_oak_h, helpers, full_height=False)
    # Stone floor threshold trim
    add_box(bm, pf, 23.58, 12.80, zf0, 25.88, 12.98, zf1, m_marble_g, 1.2)
    add_box(bm, pf, 23.58, 11.35, zf0, 25.88, 11.50, zf1, m_marble_g, 1.2)
    # Coffered oak vestibule ceiling & hanging brass lantern (z >= 2.68, 100% clear!)
    add_box(bm, pf, 23.55, 11.40, z_ceil_0 - 0.05, 25.92, 12.96, z_ceil_0 - 0.005, m_oak_h, 1.5)
    add_box(bm, pf, 23.55, 11.40, z_ceil_0 - 0.18, 25.92, 11.52, z_ceil_0 - 0.04, m_oak_d, 1.2)
    add_box(bm, pf, 23.55, 12.84, z_ceil_0 - 0.18, 25.92, 12.96, z_ceil_0 - 0.04, m_oak_d, 1.2)
    # Hanging vestibule brass lantern
    lu, lv = 24.72, 12.18
    add_cyl(bm, pf, lu, lv, 0.12, 0.08, z_ceil_0 - 0.10, z_ceil_0 - 0.04, m_brass, 10)
    add_cyl(bm, pf, lu, lv, 0.016, 0.016, z_ceil_0 - 0.28, z_ceil_0 - 0.09, m_brass, 8)
    add_cyl(bm, pf, lu, lv, 0.16, 0.04, z_ceil_0 - 0.34, z_ceil_0 - 0.24, m_brass, 6)
    add_cyl(bm, pf, lu, lv, 0.09, 0.14, z_ceil_0 - 0.56, z_ceil_0 - 0.34, m_lamp, 6)
    add_cyl(bm, pf, lu, lv, 0.03, 0.09, z_ceil_0 - 0.62, z_ceil_0 - 0.56, m_brass, 6)


# ---------------------------------------------------------------------------
# 3. Garden Entrance Vestibule with Delft Tiles (OGROD-0)
# ---------------------------------------------------------------------------

def _build_garden_vestibule_delft(bm, pf, z_g, z_ceil_0, mat_idx, helpers):
    add_box = helpers["add_box_uv"]
    add_cyl = helpers["add_cylinder_uv"]

    m_delft = mat_idx["delft_full_wall"]
    m_oak_d = mat_idx["oak_dark"]
    m_oak_h = mat_idx["oak_honey"]
    m_marble_g = mat_idx["marble_grey"]
    m_plaster_w = mat_idx["plaster_white"]
    m_brass = mat_idx["brass"]
    m_lamp = mat_idx["lamp_warm"]

    # OGROD-0 bounds: u=23.38..26.24, v=1.01..5.66 (z_g=0.35 .. z_ceil_0=3.25)
    # Doors: F0-001 (S: u=23.80..25.68), F0-019 (N: u=23.73..25.75),
    #        F0-013 (E: v=1.54..2.85),   F0-014 (W: v=1.43..2.48)
    u0, u1 = 23.46, 26.18
    v0, v1 = 1.08, 5.58

    # Stone floor border trim (6 mm proud of marble_checker at z_g+0.015)
    zf0, zf1 = z_g + 0.015, z_g + 0.021
    add_box(bm, pf, u0, v0, zf0, u0 + 0.20, v1, zf1, m_marble_g, 1.5)
    add_box(bm, pf, u1 - 0.20, v0, zf0, u1, v1, zf1, m_marble_g, 1.5)
    add_box(bm, pf, u0 + 0.20, v0, zf0, u1 - 0.20, v0 + 0.20, zf1, m_marble_g, 1.5)
    add_box(bm, pf, u0 + 0.20, v1 - 0.20, zf0, u1 - 0.20, v1, zf1, m_marble_g, 1.5)

    # Full-height Delft blue-and-white tiled wall panels on solid wall sections (clear of F0-013 & F0-014!)
    for (u_w, sgn, va, vb) in [
        (u0, 1.0, 2.54, 5.50),   # West wall north of F0-014
        (u1, -1.0, 2.90, 5.50),  # East wall north of F0-013
        (u0, 1.0, 1.12, 1.38),   # West wall south pier
        (u1, -1.0, 1.12, 1.48),  # East wall south pier
    ]:
        ca, cb = min(u_w, u_w + sgn * 0.032), max(u_w, u_w + sgn * 0.032)
        da, db = min(u_w, u_w + sgn * 0.062), max(u_w, u_w + sgn * 0.062)
        # Delft tiled wall face
        add_box(bm, pf, ca, va, z_g + 0.14, cb, vb, z_ceil_0 - 0.14, m_delft, 1.8)
        # Dark-oak baseboard & molded dado rail
        add_box(bm, pf, da, va, z_g, db, vb, z_g + 0.14, m_oak_d, 1.2)
        add_box(bm, pf, da, va, z_g + 1.08, db, vb, z_g + 1.14, m_oak_h, 1.2)

    # Molded plaster ceiling cornice around OGROD-0
    for (xa, ya, xb, yb) in [
        (u0, v0, u1, v0 + 0.14),
        (u0, v1 - 0.14, u1, v1),
        (u0, v0 + 0.14, u0 + 0.14, v1 - 0.14),
        (u1 - 0.14, v0 + 0.14, u1, v1 - 0.14),
    ]:
        add_box(bm, pf, xa, ya, z_ceil_0 - 0.14, xb, yb, z_ceil_0 - 0.01, m_plaster_w, 1.5)

    # Central stucco ceiling rosette & 6-arm brass chandelier (z_min >= 2.58, clear!)
    oc_u, oc_v = 24.82, 3.65
    add_cyl(bm, pf, oc_u, oc_v, 0.34, 0.28, z_ceil_0 - 0.05, z_ceil_0 - 0.01, m_plaster_w, 16)
    add_cyl(bm, pf, oc_u, oc_v, 0.18, 0.14, z_ceil_0 - 0.07, z_ceil_0 - 0.04, m_brass, 12)
    _add_grand_chandelier(
        bm, pf, oc_u, oc_v, z_ceil_0 - 0.05, drop_len=0.54,
        mat_brass=m_brass, mat_lamp=m_lamp, mat_white=m_plaster_w, helpers=helpers,
        tiers=1, r_low=0.42, arms_low=6,
    )


# ---------------------------------------------------------------------------
# Public Entry Point (called by scripts/08_model_palace_1to1.py)
# ---------------------------------------------------------------------------

def build_rooms(bm, pf, plans, graph, mat_idx, helpers):
    """Build Entrance Vestibule, Main Hall (HALL-0), Garden Vestibule (OGROD-0), and Grand Staircase + Dome."""
    levels = plans[0]["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])         # 0.35
    z_ceil_0 = float(levels["z_ceiling_0"]["value"])  # 3.25
    z_f1 = float(levels["z_floor_1"]["value"])        # 3.50
    z_ceil_1 = float(levels["z_ceiling_1"]["value"])  # 6.90

    _build_grand_staircase_and_dome(bm, pf, z_g, z_f1, z_ceil_1, mat_idx, helpers)
    _build_main_hall_and_vestibule(bm, pf, z_g, z_ceil_0, mat_idx, helpers)
    _build_garden_vestibule_delft(bm, pf, z_g, z_ceil_0, mat_idx, helpers)
