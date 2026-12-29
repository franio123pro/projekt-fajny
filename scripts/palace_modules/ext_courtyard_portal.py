"""
Exterior Segment: Courtyard Entrance Portal, Polygonal Staircase Bay,
West-Wing Baroque Sandstone Bay, Corner Courtyard Portal & Courtyard Foreground Details
for Pałac w Krzyżowicach.

OWNERSHIP: `scripts/palace_modules/ext_courtyard_portal.py` ONLY.
Interface: `def build_segment(bm, pf, plans, mat_idx, helpers):`
"""
import math


def _get_mat(mat_idx: dict, key: str, fallback: str = "sandstone") -> int:
    if key in mat_idx:
        return mat_idx[key]
    return mat_idx.get(fallback, 0)


def _add_poly_band(bm, pf, poly_pts, z0, z1, off_in, off_out, mat_i, uv_tile=1.5):
    """Wrap a clean mitered 3D molded band along an open 2D polyline in (u, v) space.
    poly_pts must be ordered so the outward normal of segment p[i]->p[i+1] is (+dy, -dx)
    (i.e. counter-clockwise around the bay interior / left-to-right when viewed from outside)."""
    n = len(poly_pts)
    if n < 2:
        return
    # Compute unit outward normals for each segment
    seg_n = []
    for i in range(n - 1):
        du = poly_pts[i + 1][0] - poly_pts[i][0]
        dv = poly_pts[i + 1][1] - poly_pts[i][1]
        length = math.hypot(du, dv)
        if length < 1e-6:
            seg_n.append((0.0, 1.0))
        else:
            # Outward normal to the left/right depending on winding:
            # For STAIR_BAY_OUTER going West -> North -> East: (17.74,14.09)->(19.37,15.91):
            # du=+1.63, dv=+1.82 => outward is (-dv, +du) = (-1.82, +1.63) -> normalized!
            seg_n.append((-dv / length, du / length))

    # Mitered vertex normals
    v_n = []
    for i in range(n):
        if i == 0:
            v_n.append(seg_n[0])
        elif i == n - 1:
            v_n.append(seg_n[-1])
        else:
            nx = seg_n[i - 1][0] + seg_n[i][0]
            ny = seg_n[i - 1][1] + seg_n[i][1]
            nl = math.hypot(nx, ny)
            if nl < 1e-5:
                v_n.append(seg_n[i])
            else:
                # Miter scale clamped to avoid spikes
                dot = seg_n[i - 1][0] * (nx / nl) + seg_n[i - 1][1] * (ny / nl)
                scale = min(1.5, 1.0 / max(0.45, dot))
                v_n.append((nx / nl * scale, ny / nl * scale))

    uv_l = bm.loops.layers.uv.verify()
    in_b, out_b, in_t, out_t = [], [], [], []
    for (u, v), (nx, ny) in zip(poly_pts, v_n):
        in_b.append(bm.verts.new(pf.pt(u + nx * off_in, v + ny * off_in, z0)))
        out_b.append(bm.verts.new(pf.pt(u + nx * off_out, v + ny * off_out, z0)))
        in_t.append(bm.verts.new(pf.pt(u + nx * off_in, v + ny * off_in, z1)))
        out_t.append(bm.verts.new(pf.pt(u + nx * off_out, v + ny * off_out, z1)))

    dz = (z1 - z0) / uv_tile
    dw = abs(off_out - off_in) / uv_tile
    for i in range(n - 1):
        seg_l = math.hypot(poly_pts[i + 1][0] - poly_pts[i][0], poly_pts[i + 1][1] - poly_pts[i][1]) / uv_tile
        # Outer face, inner face, top face, bottom face
        for quad, (su, sv) in [
            ([out_b[i], out_b[i + 1], out_t[i + 1], out_t[i]], (seg_l, dz)),
            ([in_b[i + 1], in_b[i], in_t[i], in_t[i + 1]], (seg_l, dz)),
            ([out_t[i], out_t[i + 1], in_t[i + 1], in_t[i]], (seg_l, dw)),
            ([in_b[i], in_b[i + 1], out_b[i + 1], out_b[i]], (seg_l, dw)),
        ]:
            try:
                f = bm.faces.new(quad)
                f.material_index = mat_i
                for loop, uv in zip(f.loops, [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]):
                    loop[uv_l].uv = uv
            except ValueError:
                pass
    # End caps
    for quad in ([in_b[0], out_b[0], out_t[0], in_t[0]], [out_b[-1], in_b[-1], in_t[-1], out_t[-1]]):
        try:
            f = bm.faces.new(quad)
            f.material_index = mat_i
        except ValueError:
            pass


def _add_poly_beveled_cap(bm, pf, poly_pts, z0, z1, off_in, off_out_bot, off_out_top, mat_i, uv_tile=1.5):
    """Wrap a sloped/beveled water-table cap along an open 2D polyline."""
    n = len(poly_pts)
    if n < 2:
        return
    seg_n = []
    for i in range(n - 1):
        du = poly_pts[i + 1][0] - poly_pts[i][0]
        dv = poly_pts[i + 1][1] - poly_pts[i][1]
        length = math.hypot(du, dv)
        seg_n.append((-dv / length, du / length) if length > 1e-6 else (0.0, 1.0))

    v_n = []
    for i in range(n):
        if i == 0:
            v_n.append(seg_n[0])
        elif i == n - 1:
            v_n.append(seg_n[-1])
        else:
            nx = seg_n[i - 1][0] + seg_n[i][0]
            ny = seg_n[i - 1][1] + seg_n[i][1]
            nl = math.hypot(nx, ny)
            dot = seg_n[i - 1][0] * (nx / nl) + seg_n[i - 1][1] * (ny / nl) if nl > 1e-5 else 1.0
            scale = min(1.5, 1.0 / max(0.45, dot))
            v_n.append((nx / nl * scale, ny / nl * scale) if nl > 1e-5 else seg_n[i])

    uv_l = bm.loops.layers.uv.verify()
    in_b, out_b, in_t, out_t = [], [], [], []
    for (u, v), (nx, ny) in zip(poly_pts, v_n):
        in_b.append(bm.verts.new(pf.pt(u + nx * off_in, v + ny * off_in, z0)))
        out_b.append(bm.verts.new(pf.pt(u + nx * off_out_bot, v + ny * off_out_bot, z0)))
        in_t.append(bm.verts.new(pf.pt(u + nx * off_in, v + ny * off_in, z1)))
        out_t.append(bm.verts.new(pf.pt(u + nx * off_out_top, v + ny * off_out_top, z1)))

    dz = math.hypot(z1 - z0, off_out_bot - off_out_top) / uv_tile
    for i in range(n - 1):
        seg_l = math.hypot(poly_pts[i + 1][0] - poly_pts[i][0], poly_pts[i + 1][1] - poly_pts[i][1]) / uv_tile
        for quad in (
            [out_b[i], out_b[i + 1], out_t[i + 1], out_t[i]],
            [out_t[i], out_t[i + 1], in_t[i + 1], in_t[i]],
            [in_b[i], in_b[i + 1], out_b[i + 1], out_b[i]],
        ):
            try:
                f = bm.faces.new(quad)
                f.material_index = mat_i
                for loop, uv in zip(f.loops, [(0.0, 0.0), (seg_l, 0.0), (seg_l, dz), (0.0, dz)]):
                    loop[uv_l].uv = uv
            except ValueError:
                pass


def _add_fluted_column(bm, pf, uc, vc, z_plinth_bot, z_cap_top, mat_sand, mat_plinth, helpers):
    """Authentic Neo-Baroque fluted engaged column matching 122253.jpg:
    square plinth, Attic torus/scotia base, smooth lower drum, 12-flute shaft, rosette necking,
    molded echinus/abacus capital & volute impost block."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_cylinder_uv = helpers["add_cylinder_uv"]

    # 1. Square sandstone/granite plinth pedestal
    add_box_uv(bm, pf, uc - 0.24, vc - 0.24, z_plinth_bot, uc + 0.24, vc + 0.24, 0.36, mat_plinth, 1.5)
    add_beveled_box_uv(bm, pf, uc - 0.22, vc - 0.22, 0.36, uc + 0.22, vc + 0.22, 0.44, inset=0.025, mat_idx=mat_sand, uv_tile=1.5)
    # 2. Attic molded circular base (lower torus, scotia, upper torus)
    add_cylinder_uv(bm, pf, uc, vc, 0.205, 0.195, 0.44, 0.50, mat_sand, 16)
    add_cylinder_uv(bm, pf, uc, vc, 0.175, 0.185, 0.50, 0.56, mat_sand, 16)
    add_cylinder_uv(bm, pf, uc, vc, 0.190, 0.168, 0.56, 0.62, mat_sand, 16)
    # 3. Smooth lower cylindrical drum (z=0.62..1.14) + astragal ring
    add_cylinder_uv(bm, pf, uc, vc, 0.168, 0.165, 0.62, 1.12, mat_sand, 16)
    add_cylinder_uv(bm, pf, uc, vc, 0.182, 0.182, 1.12, 1.17, mat_sand, 16)
    # 4. Fluted shaft (z=1.17..2.70): core cylinder + 12 crisp raised vertical ribs/arrises
    z_sh0, z_sh1 = 1.17, 2.70
    add_cylinder_uv(bm, pf, uc, vc, 0.156, 0.144, z_sh0, z_sh1, mat_sand, 16)
    n_flutes = 12
    for fi in range(n_flutes):
        a = 2.0 * math.pi * fi / n_flutes
        ru0 = uc + 0.157 * math.cos(a)
        rv0 = vc + 0.157 * math.sin(a)
        add_cylinder_uv(bm, pf, ru0, rv0, 0.018, 0.015, z_sh0 + 0.02, z_sh1 - 0.02, mat_sand, 6)
    # 5. Necking astragal + rosette band (z=2.70..2.86)
    add_cylinder_uv(bm, pf, uc, vc, 0.168, 0.168, 2.70, 2.74, mat_sand, 16)
    add_cylinder_uv(bm, pf, uc, vc, 0.155, 0.160, 2.74, 2.86, mat_sand, 16)
    # Carved circular rosette boss on front face
    add_cylinder_uv(bm, pf, uc, vc + 0.162, 0.036, 0.036, 2.77, 2.83, mat_sand, 10)
    # 6. Molded echinus + square abacus capital + volute impost block (z=2.86..z_cap_top)
    add_cylinder_uv(bm, pf, uc, vc, 0.162, 0.215, 2.86, 2.96, mat_sand, 16)
    add_box_uv(bm, pf, uc - 0.23, vc - 0.23, 2.96, uc + 0.23, vc + 0.23, 3.04, mat_sand, 1.5)
    add_box_uv(bm, pf, uc - 0.19, vc - 0.20, 3.04, uc + 0.19, vc + 0.20, z_cap_top, mat_sand, 1.5)
    # Subtle relief scroll console on front of impost block
    add_box_uv(bm, pf, uc - 0.11, vc + 0.18, 3.07, uc + 0.11, vc + 0.24, z_cap_top - 0.03, mat_sand, 1.2)


def _add_turned_baluster(bm, pf, uc, vc, z0, z1, mat_sand, helpers):
    """Classical vase-shaped turned Baroque stone baluster."""
    add_box_uv = helpers["add_box_uv"]
    add_cylinder_uv = helpers["add_cylinder_uv"]
    h = z1 - z0
    # Square foot & cap blocks
    add_box_uv(bm, pf, uc - 0.068, vc - 0.068, z0, uc + 0.068, vc + 0.068, z0 + h * 0.10, mat_sand, 1.2)
    add_box_uv(bm, pf, uc - 0.068, vc - 0.068, z1 - h * 0.10, uc + 0.068, vc + 0.068, z1, mat_sand, 1.2)
    # Vase profile segments
    prof = [
        (0.10, 0.056), (0.20, 0.038), (0.36, 0.072),
        (0.54, 0.068), (0.72, 0.040), (0.82, 0.052), (0.90, 0.056),
    ]
    for i in range(len(prof) - 1):
        za = z0 + h * prof[i][0]
        zb = z0 + h * prof[i + 1][0]
        add_cylinder_uv(bm, pf, uc, vc, prof[i][1], prof[i + 1][1], za, zb, mat_sand, 10, cap=False)


def _add_solid_volute_boss(bm, pf, axis, c0, c1, s_c, z_c, radius, mat_i, segs=14):
    """Solid carved Baroque spiral volute scroll disc with raised center button (NO hollow hole!)."""
    uv_l = bm.loops.layers.uv.verify()
    ca0, ca1 = min(c0, c1), max(c0, c1)

    def mk_pt(c, s, z):
        return pf.pt(s, c, z) if axis == "u" else pf.pt(c, s, z)

    # Outer carved disc cylinder along wall normal
    r_back = [bm.verts.new(mk_pt(ca0, s_c + radius * math.cos(2.0 * math.pi * i / segs),
                                 z_c + radius * math.sin(2.0 * math.pi * i / segs))) for i in range(segs)]
    r_front = [bm.verts.new(mk_pt(ca1, s_c + radius * 0.94 * math.cos(2.0 * math.pi * i / segs),
                                  z_c + radius * 0.94 * math.sin(2.0 * math.pi * i / segs))) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new([r_back[i], r_back[j], r_front[j], r_front[i]])
            f.material_index = mat_i
            f.smooth = True
            for loop, uv in zip(f.loops, [(0.0, 0.0), (0.2, 0.0), (0.2, 0.2), (0.0, 0.2)]):
                loop[uv_l].uv = uv
        except ValueError:
            pass
    # Solid front & back caps
    try:
        ff = bm.faces.new(r_front)
        ff.material_index = mat_i
        fb = bm.faces.new(list(reversed(r_back)))
        fb.material_index = mat_i
    except ValueError:
        pass
    # Raised central spiral boss button proud of disc
    c_out = ca1 if c1 >= c0 else ca0
    sgn = 1.0 if c1 >= c0 else -1.0
    c_btn = c_out + sgn * 0.032
    rb = radius * 0.44
    b0 = [bm.verts.new(mk_pt(c_out, s_c + rb * math.cos(2.0 * math.pi * i / segs),
                             z_c + rb * math.sin(2.0 * math.pi * i / segs))) for i in range(segs)]
    b1 = [bm.verts.new(mk_pt(c_btn, s_c + rb * 0.72 * math.cos(2.0 * math.pi * i / segs),
                             z_c + rb * 0.72 * math.sin(2.0 * math.pi * i / segs))) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new([b0[i], b0[j], b1[j], b1[i]])
            f.material_index = mat_i
            f.smooth = True
        except ValueError:
            pass
    try:
        fc = bm.faces.new(b1 if sgn > 0 else list(reversed(b1)))
        fc.material_index = mat_i
    except ValueError:
        pass


def _add_baroque_shell_crest(bm, pf, u_c, v_front, z_c, mat_sand, helpers, scale=1.0):
    """Smooth sculpted Baroque scallop shell (muszla) with radial 3D fluted ribs +
    smooth swept curved laurel garland swags (zero stair-stepped blocks!)."""
    add_cylinder_uv = helpers["add_cylinder_uv"]
    s = scale
    uv_l = bm.loops.layers.uv.verify()

    # 1. Sculpted 3D fluted scallop shell fan (9 smooth radial flutes from lower hinge to arched rim)
    z_hinge = z_c - 0.16 * s
    n_flutes = 9
    a_span = 1.65  # ~95 deg fan
    for k in range(n_flutes):
        a0 = -0.5 * a_span + a_span * (k / n_flutes)
        a1 = -0.5 * a_span + a_span * ((k + 1) / n_flutes)
        am = 0.5 * (a0 + a1)
        r_out = 0.30 * s * (0.94 + 0.08 * math.cos(am))
        r_in = 0.055 * s
        # Each flute has a proud central ridge at `am` and recessed valleys at `a0`, `a1`
        p_in0 = bm.verts.new(pf.pt(u_c + r_in * math.sin(a0), v_front + 0.01 * s, z_hinge + r_in * math.cos(a0)))
        p_in1 = bm.verts.new(pf.pt(u_c + r_in * math.sin(a1), v_front + 0.01 * s, z_hinge + r_in * math.cos(a1)))
        p_out0 = bm.verts.new(pf.pt(u_c + r_out * math.sin(a0), v_front + 0.015 * s, z_hinge + r_out * math.cos(a0)))
        p_outm = bm.verts.new(pf.pt(u_c + (r_out + 0.025 * s) * math.sin(am), v_front + 0.068 * s, z_hinge + (r_out + 0.025 * s) * math.cos(am)))
        p_out1 = bm.verts.new(pf.pt(u_c + r_out * math.sin(a1), v_front + 0.015 * s, z_hinge + r_out * math.cos(a1)))
        p_inm = bm.verts.new(pf.pt(u_c + r_in * math.sin(am), v_front + 0.045 * s, z_hinge + r_in * math.cos(am)))
        for quad in ([p_in0, p_out0, p_outm, p_inm], [p_inm, p_outm, p_out1, p_in1]):
            try:
                f = bm.faces.new(quad)
                f.material_index = mat_sand
                f.smooth = True
                for loop, uv in zip(f.loops, [(0.0, 0.0), (0.25, 0.0), (0.25, 0.25), (0.0, 0.25)]):
                    loop[uv_l].uv = uv
            except ValueError:
                pass
    # Smooth carved shell hinge boss at base
    add_cylinder_uv(bm, pf, u_c, v_front + 0.025 * s, 0.068 * s, 0.042 * s, z_hinge - 0.02 * s, z_hinge + 0.07 * s, mat_sand, 12)

    # 2. Smooth swept curved laurel garland swags flanking the shell (continuous 8-segment ribbons)
    n_sw = 8
    for side in (-1.0, 1.0):
        pts = []
        for j in range(n_sw + 1):
            t = j / n_sw
            su = u_c + side * (0.22 + 0.44 * t) * s
            # Gentle catenary swoop curving smoothly down and outward
            sz = z_c + (0.06 - 0.24 * t - 0.05 * math.sin(math.pi * t)) * s
            rad = (0.048 * (1.0 - 0.35 * t) + 0.018 * math.sin(math.pi * t)) * s
            pts.append((su, sz, rad))
        for j in range(n_sw):
            u0, z0, r0 = pts[j]
            u1, z1, r1 = pts[j + 1]
            v_b = v_front - 0.01 * s
            v_f = v_front + 0.048 * s
            vs_b0 = bm.verts.new(pf.pt(u0, v_b, z0 - r0))
            vs_b1 = bm.verts.new(pf.pt(u1, v_b, z1 - r1))
            vs_f0 = bm.verts.new(pf.pt(u0, v_f, z0 - r0 * 0.6))
            vs_f1 = bm.verts.new(pf.pt(u1, v_f, z1 - r1 * 0.6))
            vs_ft0 = bm.verts.new(pf.pt(u0, v_f, z0 + r0 * 0.6))
            vs_ft1 = bm.verts.new(pf.pt(u1, v_f, z1 + r1 * 0.6))
            vs_bt0 = bm.verts.new(pf.pt(u0, v_b, z0 + r0))
            vs_bt1 = bm.verts.new(pf.pt(u1, v_b, z1 + r1))
            for q in ([vs_f0, vs_f1, vs_ft1, vs_ft0], [vs_ft0, vs_ft1, vs_bt1, vs_bt0], [vs_b0, vs_b1, vs_f1, vs_f0]):
                if side > 0:
                    q = list(reversed(q))
                try:
                    fq = bm.faces.new(q)
                    fq.material_index = mat_sand
                    fq.smooth = True
                except ValueError:
                    pass


def _build_main_entrance_portal(bm, pf, mat_idx, helpers, z_g, z_f1):
    """Neo-Baroque Main Entrance Portal (F0-002 at u=24.66, v=13.03, w=1.60, z=0.35..2.80).
    Strictly keeps doorway u=23.80..25.52, v=12.60..14.60, z=0.35..2.80 100% CLEAR."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]
    add_ring_uv = helpers["add_ring_uv"]
    add_urn_finial = helpers["add_urn_finial"]

    m_sand = _get_mat(mat_idx, "sandstone")
    m_plinth = _get_mat(mat_idx, "sandstone_plinth", "sandstone")
    m_plaster = _get_mat(mat_idx, "plaster_cream")
    m_granite = _get_mat(mat_idx, "cobble_granite", "sandstone_plinth")

    uc = 24.66
    v_wall = 13.24
    v_porch = 13.86

    # 1. Decorative granite/sandstone cheek curbs flanking the entrance steps (outside u=23.64..25.68)
    for ua, ub in [(23.14, 23.62), (25.70, 26.18)]:
        add_box_uv(bm, pf, ua, v_wall, -0.45, ub, v_wall + 1.38, 0.24, m_plinth, 1.5)
        add_beveled_box_uv(bm, pf, ua - 0.02, v_wall, 0.24, ub + 0.02, v_wall + 1.40, 0.34, inset=0.02, mat_idx=m_sand, uv_tile=1.5)

    # 2. Rusticated/pilaster backing piers flanking doorway (clear of u=23.80..25.52!)
    for ua, ub in [(23.16, 23.78), (25.54, 26.16)]:
        add_box_uv(bm, pf, ua, 13.02, -0.20, ub, 13.56, 3.22, m_sand, 1.5)
        # Molded doorway inner jamb reveal paneling
        inner_u = ub if ua < uc else ua
        s_in = 1.0 if ua < uc else -1.0
        add_box_uv(bm, pf, min(inner_u, inner_u + s_in * 0.04), 13.20, 0.35,
                   max(inner_u, inner_u + s_in * 0.04), 13.56, 2.25, m_sand, 1.2)
        # Impost capital molding at arch springing (z=2.12..2.26)
        add_box_uv(bm, pf, ua - 0.04, 13.18, 2.12, ub + 0.04, 13.62, 2.26, m_sand, 1.2)

    # 3. Flanking Fluted Baroque Engaged Columns (u=23.48 and u=25.84, v=13.70)
    for col_u in (23.48, 25.84):
        _add_fluted_column(bm, pf, col_u, 13.70, -0.20, 3.22, m_sand, m_plinth, helpers)

    # 4. Recessed Portal Porch Soffit & Spandrel Wall above Arch (z=2.82..3.22)
    # Molded semicircular sandstone archivolt (clear of z=2.80 at crown!)
    z_spring = 2.14
    add_arch_band_uv(bm, pf, "u", 13.22, 13.68, uc, z_spring, 0.84, 0.72, 0.98, 0.86, m_sand, segs=16, uv_tile=1.5)
    add_arch_band_uv(bm, pf, "u", 13.58, 13.74, uc, z_spring, 0.96, 0.84, 1.06, 0.94, m_sand, segs=16, uv_tile=1.5)
    # Spandrel infill blocks between arch and entablature (u=23.62..25.70, z=2.92..3.22)
    add_box_uv(bm, pf, 23.58, 13.20, 2.92, 25.74, 13.62, 3.22, m_sand, 1.5)
    # Recessed porch ceiling slab (clean soffit above doorway, z=2.92..3.22)
    add_box_uv(bm, pf, 23.60, 13.10, 2.94, 25.72, 13.56, 3.04, m_plaster, 2.0)

    # 5. Sculpted Scrolled Keystone Console (zwornik) + flanking acanthus brackets
    add_box_uv(bm, pf, uc - 0.16, 13.56, 2.78, uc + 0.16, 13.86, 3.24, m_sand, 1.2)
    add_beveled_box_uv(bm, pf, uc - 0.19, 13.62, 3.12, uc + 0.19, 13.92, 3.28, inset=0.025, mat_idx=m_sand, uv_tile=1.2)
    # Flanking carved acanthus volutes beside keystone
    for side in (-1.0, 1.0):
        add_box_uv(bm, pf, uc + side * 0.16, 13.60, 2.96, uc + side * 0.36, 13.78, 3.18, m_sand, 1.2)

    # 6. Continuous Entablature with Dentil Frieze & Projecting Molded Cornice (z=3.22..3.56)
    # Wraps across front (u=23.12..26.22, v=13.94) and left porch return (u=26.16, v=12.10..13.94)
    add_box_uv(bm, pf, 23.14, 13.15, 3.22, 26.20, 13.94, 3.32, m_sand, 1.5)  # Architrave
    add_box_uv(bm, pf, 23.14, 13.15, 3.32, 26.20, 13.92, 3.43, m_sand, 1.5)  # Frieze backing
    # 3D Dentil blocks along front frieze
    u_d = 23.22
    while u_d <= 26.12:
        add_box_uv(bm, pf, u_d - 0.035, 13.90, 3.33, u_d + 0.035, 14.00, 3.42, m_sand, 1.0)
        u_d += 0.135
    # Left porch return architrave, frieze & dentils (v=12.12..13.92)
    add_box_uv(bm, pf, 25.92, 12.10, 3.22, 26.20, 13.94, 3.43, m_sand, 1.5)
    v_d = 12.22
    while v_d <= 13.85:
        add_box_uv(bm, pf, 26.18, v_d - 0.035, 3.33, 26.28, v_d + 0.035, 3.42, m_sand, 1.0)
        v_d += 0.135
    # Overhanging stepped cornice + balcony floor deck (z=3.43..3.58)
    add_box_uv(bm, pf, 23.06, 12.08, 3.43, 26.32, 14.08, 3.52, m_sand, 1.5)
    add_beveled_box_uv(bm, pf, 23.02, 12.06, 3.52, 26.36, 14.14, 3.60, inset=0.03, mat_idx=m_sand, uv_tile=1.5)
    # Balcony floor slab inside parapet
    add_box_uv(bm, pf, 23.16, 12.08, 3.44, 26.20, 13.96, 3.58, m_granite, 1.8)

    # 7. Smooth Sculpted S-Curved Baroque Ogee Pediment (naczółek falisty) + Central Scallop Shell (z=3.60..4.52)
    z_ped0 = 3.60
    ped_half_w = 1.08
    ped_h = 0.78
    n_seg = 16
    uv_l = bm.loops.layers.uv.verify()
    for side in (-1.0, 1.0):
        pts_u = []
        pts_z = []
        for i in range(n_seg + 1):
            t = i / n_seg
            h_t = 0.5 * (1.0 - math.cos(math.pi * t))
            pts_u.append(uc + side * (ped_half_w * (1.0 - t) + 0.14 * t))
            pts_z.append(z_ped0 + ped_h * h_t)
        # Smooth continuous sloped ogee molding strip & recessed tympanum fill
        for i in range(n_seg):
            u0, u1 = pts_u[i], pts_u[i + 1]
            z0, z1 = pts_z[i], pts_z[i + 1]
            # Tympanum backing quad (v=13.62..13.80)
            for v_tymp in (13.80, 13.62):
                vs_t = [
                    bm.verts.new(pf.pt(u0, v_tymp, z_ped0)),
                    bm.verts.new(pf.pt(u1, v_tymp, z_ped0)),
                    bm.verts.new(pf.pt(u1, v_tymp, z1 + 0.04)),
                    bm.verts.new(pf.pt(u0, v_tymp, z0 + 0.04)),
                ]
                if (side > 0 and v_tymp > 13.70) or (side < 0 and v_tymp < 13.70):
                    vs_t.reverse()
                try:
                    ft = bm.faces.new(vs_t)
                    ft.material_index = m_sand
                except ValueError:
                    pass
            # Smooth 3D swept cornice molding profile (front, top, bottom, back)
            thick = 0.14
            v_b, v_f = 13.72, 14.04
            b0 = bm.verts.new(pf.pt(u0, v_b, z0))
            b1 = bm.verts.new(pf.pt(u1, v_b, z1))
            f0 = bm.verts.new(pf.pt(u0, v_f, z0))
            f1 = bm.verts.new(pf.pt(u1, v_f, z1))
            bt0 = bm.verts.new(pf.pt(u0, v_b, z0 + thick))
            bt1 = bm.verts.new(pf.pt(u1, v_b, z1 + thick))
            ft0 = bm.verts.new(pf.pt(u0, v_f, z0 + thick))
            ft1 = bm.verts.new(pf.pt(u1, v_f, z1 + thick))
            seg_quads = [
                [f0, f1, ft1, ft0],
                [b1, b0, bt0, bt1],
                [ft0, ft1, bt1, bt0],
                [b0, b1, f1, f0],
            ]
            for q in seg_quads:
                if side > 0:
                    q = list(reversed(q))
                try:
                    fq = bm.faces.new(q)
                    fq.material_index = m_sand
                    for loop, uv in zip(fq.loops, [(0.0, 0.0), (0.2, 0.0), (0.2, 0.2), (0.0, 0.2)]):
                        loop[uv_l].uv = uv
                except ValueError:
                    pass

    # Twin solid sculpted Baroque spiral volute scrolls at pediment apex (NO hollow holes!)
    for side in (-1.0, 1.0):
        _add_solid_volute_boss(bm, pf, "u", 13.76, 14.04, uc + side * 0.19, z_ped0 + ped_h - 0.06, 0.135, m_sand, segs=14)
    # Smooth arched central crowning shell crest tying both S-curves together
    add_arch_band_uv(bm, pf, "u", 13.74, 14.02, uc, z_ped0 + ped_h - 0.04,
                     0.04, 0.04, 0.22, 0.22, m_sand, segs=12, uv_tile=1.2)
    # Smooth fluted scallop shell + curved laurel swags inside tympanum
    _add_baroque_shell_crest(bm, pf, uc, 13.82, z_ped0 + 0.36, m_sand, helpers, scale=1.05)

    # 8. Balcony Stone Balustrade, Corner Pedestals & Urn Finials (z=3.60..5.05)
    # Corner square pedestals above the two columns + rear-left corner pedestal
    ped_locs = [(23.46, 13.78), (25.86, 13.78), (26.02, 12.24)]
    for pu, pv in ped_locs:
        add_box_uv(bm, pf, pu - 0.21, pv - 0.21, 3.60, pu + 0.21, pv + 0.21, 3.72, m_sand, 1.2)
        add_box_uv(bm, pf, pu - 0.17, pv - 0.17, 3.72, pu + 0.17, pv + 0.17, 4.32, m_sand, 1.2)
        add_beveled_box_uv(bm, pf, pu - 0.22, pv - 0.22, 4.32, pu + 0.22, pv + 0.22, 4.44, inset=0.03, mat_idx=m_sand, uv_tile=1.2)
        add_urn_finial(bm, pf, pu, pv, 4.44, m_sand, scale=0.82)

    # Decorative carved parapet spandrel wall linking pedestals behind the curved pediment
    add_box_uv(bm, pf, 23.62, 13.66, 3.60, 25.70, 13.80, 4.24, m_sand, 1.5)
    add_box_uv(bm, pf, 23.62, 13.62, 4.24, 25.70, 13.86, 4.36, m_sand, 1.5)

    # Left-side balcony stone balustrade (u=26.02, v=12.44..13.56) with turned Baroque balusters!
    add_box_uv(bm, pf, 25.88, 12.42, 3.60, 26.16, 13.58, 3.72, m_sand, 1.5)  # Bottom plinth rail
    add_box_uv(bm, pf, 25.86, 12.42, 4.28, 26.18, 13.58, 4.40, m_sand, 1.5)  # Molded top handrail
    for bi in range(4):
        bv = 12.58 + bi * 0.28
        _add_turned_baluster(bm, pf, 26.02, bv, 3.72, 4.28, m_sand, helpers)


def _build_staircase_bay(bm, pf, plans, mat_idx, helpers, z_f1, z_eave):
    """Polygonal Courtyard Staircase Bay (ryzalit klatki schodowej, u=17.7..23.5, v=12.1..16.0):
    plinth, subtle pale-sandstone corner quoins, stringcourse & eaves cornice, tall arched 3-light
    staircase window (F1-045), upper drum, sculpted Baroque heraldic cartouche gable with coat_of_arms,
    wrought-iron hanging lantern on scrolled bracket, and two-tier faceted bell-shaped cupola."""
    add_box_uv = helpers["add_box_uv"]
    add_prism_uv = helpers["add_prism_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]
    add_ring_uv = helpers["add_ring_uv"]
    add_quad_fit = helpers["add_quad_fit"]
    add_urn_finial = helpers["add_urn_finial"]
    add_arched_staircase_window = helpers["add_arched_staircase_window"]
    add_wrought_iron_lantern = helpers["add_wrought_iron_lantern"]
    add_faceted_bell_cupola = helpers["add_faceted_bell_cupola"]

    m_plaster = _get_mat(mat_idx, "plaster_cream")
    m_sand = _get_mat(mat_idx, "sandstone")
    m_plinth = _get_mat(mat_idx, "sandstone_plinth", "sandstone")
    m_slate = _get_mat(mat_idx, "roof_slate")
    m_copper = _get_mat(mat_idx, "copper_aged")
    m_zinc = _get_mat(mat_idx, "zinc_gutter", "copper_aged")
    m_iron = _get_mat(mat_idx, "wrought_iron")
    m_frame = _get_mat(mat_idx, "window_frame_wood")
    m_glass = _get_mat(mat_idx, "glass_window")
    m_stained = _get_mat(mat_idx, "stained_glass", "glass_window")
    m_lamp = _get_mat(mat_idx, "lamp_warm")
    m_arms = _get_mat(mat_idx, "coat_of_arms")

    # Exact outer perimeter polyline of the polygonal staircase bay (ordered West -> Front -> East)
    # Note: West straight face (17.66, 12.15)->(17.74, 14.09) has door F0-003 at v=12.71..13.93,
    # so plinth starts at (17.74, 14.09) to keep F0-003 100% unobstructed!
    bay_poly_no_west = [
        (17.74, 14.09),
        (19.37, 15.91),
        (21.89, 15.93),
        (23.50, 14.04),
        (23.33, 12.13),
    ]
    bay_poly_full = [
        (17.66, 12.15),
        (17.74, 14.09),
        (19.37, 15.91),
        (21.89, 15.93),
        (23.50, 14.04),
        (23.33, 12.13),
    ]

    # 1. Coursed pale-sandstone polygonal plinth (cokół) + beveled water-table cap
    _add_poly_band(bm, pf, bay_poly_no_west, -0.50, 0.88, -0.04, 0.065, m_plinth, uv_tile=2.0)
    _add_poly_beveled_cap(bm, pf, bay_poly_no_west, 0.88, 0.99, -0.04, 0.085, 0.025, m_sand, uv_tile=1.5)
    # Small recessed cellar vent on front plinth face (matching SM Krzyżowice pałac 2019.jpg)
    add_box_uv(bm, pf, 20.38, 15.94, 0.14, 20.82, 16.02, 0.62, m_sand, 1.2)
    add_box_uv(bm, pf, 20.44, 15.96, 0.20, 20.76, 16.03, 0.56, m_iron, 1.0)

    # 2. Refined subtle pale-sandstone corner quoins on the 4 polygonal corners (~0.018 m flush-ish relief!)
    # Wrap cleanly along the two adjacent wall faces of each corner instead of bulky axis-aligned boxes
    quoin_specs = [
        ((17.66, 12.15), (17.74, 14.09), (19.35, 15.64)),  # west-chamfer corner
        ((17.74, 14.09), (19.35, 15.64), (21.88, 15.62)),  # front-west corner
        ((19.35, 15.64), (21.88, 15.62), (23.48, 14.04)),  # front-east corner
        ((21.88, 15.62), (23.48, 14.04), (23.33, 12.13)),  # east-chamfer corner
    ]
    for p_prev, p_cor, p_next in quoin_specs:
        # Unit vectors along incoming & outgoing wall faces from p_cor
        d1u, d1v = p_prev[0] - p_cor[0], p_prev[1] - p_cor[1]
        l1 = max(1e-5, math.hypot(d1u, d1v))
        d1u, d1v = d1u / l1, d1v / l1
        d2u, d2v = p_next[0] - p_cor[0], p_next[1] - p_cor[1]
        l2 = max(1e-5, math.hypot(d2u, d2v))
        d2u, d2v = d2u / l2, d2v / l2
        z = 1.02
        idx = 0
        while z < z_eave - 0.30:
            if abs(z - (z_f1 - 0.10)) < 0.16:
                z += 0.38
                idx += 1
                continue
            zh = min(0.32, z_eave - 0.26 - z)
            leg1 = 0.36 if idx % 2 == 0 else 0.19
            leg2 = 0.19 if idx % 2 == 0 else 0.36
            q_poly = [
                (p_cor[0] + d1u * leg1, p_cor[1] + d1v * leg1),
                p_cor,
                (p_cor[0] + d2u * leg2, p_cor[1] + d2v * leg2),
            ]
            _add_poly_band(bm, pf, q_poly, z, z + zh, -0.025, 0.018, m_sand, uv_tile=1.5)
            z += 0.39
            idx += 1

    # 3. Continuous Stringcourse Molding (z_f1) & Eaves Cornice (z_eave) wrapping all 5 polygonal faces
    _add_poly_band(bm, pf, bay_poly_full, z_f1 - 0.18, z_f1 - 0.02, -0.02, 0.09, m_sand, uv_tile=1.5)
    _add_poly_beveled_cap(bm, pf, bay_poly_full, z_f1 - 0.02, z_f1 + 0.06, -0.02, 0.12, 0.04, m_sand, uv_tile=1.5)

    # 4. Tall Arched 3-Light Traceried Staircase Window (F1-045: u=20.59, v=15.93, w=1.84, z=3.70..6.50)
    # Check exact opening from plans[1] if present
    win_u, win_v, win_w, win_z0, win_z1 = 20.59, 15.93, 1.84, 3.70, 6.50
    for o in plans[1]["openings"]:
        if o["id"] == "F1-045":
            win_u = o["center_uv"][0]
            win_v = o["box_uv"][3]
            win_w = o["width_m"]
            break
    add_arched_staircase_window(
        bm, pf, win_v, win_v - 0.20, win_u, win_w, win_z0, win_z1,
        m_frame, m_stained, m_sand, outward_sign=1.0,
    )

    # 5. Upper Polygonal Turret Drum above z_eave (z=7.12..8.27) + Molded Eaves Cornice
    # Build clean polygonal shell flush with the exact floor-1 chamfer endpoints (19.35, 15.64) & (21.88, 15.62)!
    z_drum_top = z_eave + 1.15  # 8.27
    add_box_uv(bm, pf, 19.37, 15.22, z_eave, 21.89, 15.92, z_drum_top, m_plaster, 2.5)
    add_box_uv(bm, pf, 17.66, 12.15, z_eave, 18.42, 14.09, z_drum_top, m_plaster, 2.5)
    add_box_uv(bm, pf, 22.72, 12.13, z_eave, 23.48, 14.04, z_drum_top, m_plaster, 2.5)
    add_prism_uv(bm, pf, [(17.74, 14.09), (19.35, 15.64), (19.72, 15.28), (18.30, 13.88)], z_eave, z_drum_top, m_plaster, 2.5)
    add_prism_uv(bm, pf, [(21.88, 15.62), (23.48, 14.04), (22.84, 13.86), (21.48, 15.28)], z_eave, z_drum_top, m_plaster, 2.5)

    # Split eaves cornice & zinc flashing cleanly into West-side and East-side polylines
    # so they terminate at the cartouche gable piers and NEVER clip across the coat_of_arms relief!
    eaves_west = [(17.66, 12.15), (17.74, 14.09), (19.35, 15.64)]
    eaves_east = [(21.88, 15.62), (23.48, 14.04), (23.33, 12.13)]
    for eaves_side in (eaves_west, eaves_east):
        _add_poly_band(bm, pf, eaves_side, z_drum_top - 0.24, z_drum_top - 0.08, -0.02, 0.14, m_sand, uv_tile=1.5)
        _add_poly_band(bm, pf, eaves_side, z_drum_top - 0.08, z_drum_top + 0.08, -0.02, 0.24, m_sand, uv_tile=1.5)
        _add_poly_band(bm, pf, eaves_side, z_drum_top + 0.08, z_drum_top + 0.15, -0.02, 0.26, m_zinc, uv_tile=1.5)

    # 6. Sculpted Baroque Heraldic Cartouche Gable rising above the eaves (directly over F1-045!)
    # Matches 122254.jpg & Pałac w Krzyżowicach.jpg inset
    cu = win_u
    vf = win_v + 0.02
    z_g0 = z_eave - 0.18
    z_g1 = z_drum_top + 1.55  # rises proudly in front of the lower bell cupola!
    # Molded stone pediment piers & arched backing wall
    add_box_uv(bm, pf, cu - 1.18, vf - 0.36, z_g0, cu + 1.18, vf + 0.12, z_drum_top + 0.42, m_sand, 1.5)
    add_box_uv(bm, pf, cu - 0.96, vf - 0.34, z_drum_top + 0.42, cu + 0.96, vf + 0.10, z_g1 - 0.30, m_sand, 1.5)
    # Semicircular arched Baroque crest molding framing the cartouche
    z_arch_c = z_drum_top + 0.48
    add_arch_band_uv(bm, pf, "u", vf - 0.22, vf + 0.30, cu, z_arch_c, 0.88, 0.92, 1.12, 1.18, m_sand, segs=18, uv_tile=1.5)
    # Flanking solid carved volute scrolls & corner urn finials at the base of the cartouche gable
    for side in (-1.0, 1.0):
        _add_solid_volute_boss(bm, pf, "u", vf - 0.04, vf + 0.26, cu + side * 1.12, z_drum_top + 0.18, 0.18, m_sand, segs=14)
        add_urn_finial(bm, pf, cu + side * 1.24, vf + 0.04, z_drum_top + 0.08, m_sand, scale=0.62)
    # Crowning sandstone urn/shell finial at top of cartouche arch
    add_urn_finial(bm, pf, cu, vf + 0.06, z_arch_c + 1.16, m_sand, scale=0.82)
    # Laurel/garland swag relief beneath the oval shield
    add_arch_band_uv(bm, pf, "u", vf + 0.10, vf + 0.26, cu, z_arch_c + 0.05,
                     0.66, 0.62, 0.82, 0.78, m_sand, segs=12, a_start=1.15 * math.pi, a_end=1.85 * math.pi, uv_tile=1.2)
    # Molded oval bezel + sculpted `coat_of_arms` relief quad (fit_uv=True, proud of cornice & flashing!)
    add_ring_uv(bm, pf, "u", vf + 0.10, vf + 0.28, cu, z_arch_c + 0.12, 0.62, 0.76, 0.74, 0.88, m_sand, segs=18, uv_tile=1.2)
    add_quad_fit(
        bm, pf,
        (cu + 0.68, vf + 0.24, z_arch_c - 0.66),
        (cu - 0.68, vf + 0.24, z_arch_c - 0.66),
        (cu - 0.68, vf + 0.24, z_arch_c + 0.90),
        (cu + 0.68, vf + 0.24, z_arch_c + 0.90),
        m_arms,
    )

    # 7. Wrought-Iron Hanging Lantern on Scrolled Bracket (east chamfered face, matching 122253.jpg!)
    # Midpoint of east chamfered wall (21.89, 15.93) -> (23.50, 14.04) is (22.70, 14.99), normal (+0.76, +0.65)
    add_wrought_iron_lantern(bm, pf, 22.74, 14.96, 2.75, 0.76, 0.65, m_iron, m_glass, m_lamp)

    # 8. Two-Tier Faceted Octagonal Bell-Shaped Cupola (hełm dzwonowy) with Copper Ribs & Finial Spire
    add_faceted_bell_cupola(
        bm, pf, 20.60, 13.85, 2.86, 2.30, z_drum_top + 0.10, 4.95,
        m_slate, m_copper, m_iron, segs=8, with_drum=True,
    )


def _build_west_courtyard_baroque_bay(bm, pf, mat_idx, helpers, z_g, z_f1, z_eave):
    """Right-Wing (West Wing) Baroque Sandstone Portal/Bay (visible on far right of SM Krzyżowice pałac 2019.jpg):
    u=10.35..11.90, v=23.40..28.05.
    Door F0-008 at v=24.70..26.68 (w=1.70, z=0.35..2.80) kept 100% CLEAR!
    Window F1-069 at v=24.71..26.63 (w=1.44, z=4.30..6.05) kept clear for @seg-garden-facades."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]
    add_ring_uv = helpers["add_ring_uv"]
    add_urn_finial = helpers["add_urn_finial"]
    add_faceted_bell_cupola = helpers["add_faceted_bell_cupola"]

    m_sand = _get_mat(mat_idx, "sandstone")
    m_plinth = _get_mat(mat_idx, "sandstone_plinth", "sandstone")
    m_plaster = _get_mat(mat_idx, "plaster_cream")
    m_slate = _get_mat(mat_idx, "roof_slate")
    m_copper = _get_mat(mat_idx, "copper_aged")
    m_zinc = _get_mat(mat_idx, "zinc_gutter", "copper_aged")
    m_iron = _get_mat(mat_idx, "wrought_iron")

    u_front = 11.92
    v_c = 25.74
    # Door F0-008 clear bounds: v=24.85..26.63, z=0.35..2.80

    # 1. Ground-floor pale sandstone coursed ashlar cladding on front & side returns (clear of F0-008!)
    # Left (south) & right (north) ground-floor ashlar piers
    add_box_uv(bm, pf, 11.76, 24.22, -0.45, u_front + 0.05, 24.82, z_f1 - 0.14, m_plinth, 1.8)
    add_box_uv(bm, pf, 11.76, 26.66, -0.45, u_front + 0.05, 27.26, z_f1 - 0.14, m_plinth, 1.8)
    # Ashlar lintel & frieze above doorway F0-008 (z=2.82..z_f1-0.14)
    add_box_uv(bm, pf, 11.76, 24.80, 2.82, u_front + 0.05, 26.68, z_f1 - 0.14, m_plinth, 1.8)
    # Chamfered side return ashlar panels (v=23.40..24.35 and v=27.16..28.05)
    add_box_uv(bm, pf, 10.42, 23.38, -0.45, 11.86, 24.36, z_f1 - 0.14, m_plinth, 1.8)
    add_box_uv(bm, pf, 10.42, 27.14, -0.45, 11.86, 28.08, z_f1 - 0.14, m_plinth, 1.8)

    # 2. Refined Flanking Carved Sandstone Pilasters + Molded Doorway Surround, Transom Ironwork & Entablature
    m_glass = _get_mat(mat_idx, "glass_window")
    m_frame = _get_mat(mat_idx, "window_frame_wood")
    for vp in (24.66, 26.82):
        # Molded Attic plinth base
        add_box_uv(bm, pf, u_front - 0.02, vp - 0.19, 0.05, u_front + 0.15, vp + 0.19, 0.46, m_sand, 1.5)
        add_beveled_box_uv(bm, pf, u_front - 0.02, vp - 0.17, 0.46, u_front + 0.13, vp + 0.17, 0.56, inset=0.02, mat_idx=m_sand, uv_tile=1.5)
        # Paneled pilaster shaft with recessed vertical flute ribs
        add_box_uv(bm, pf, u_front - 0.02, vp - 0.14, 0.56, u_front + 0.10, vp + 0.14, 2.78, m_sand, 1.5)
        for dv_rib in (-0.11, -0.04, 0.04, 0.11):
            add_box_uv(bm, pf, u_front + 0.08, vp + dv_rib - 0.014, 0.64, u_front + 0.125, vp + dv_rib + 0.014, 2.72, m_sand, 1.0)
        # Molded capital + abacus
        add_beveled_box_uv(bm, pf, u_front - 0.02, vp - 0.18, 2.78, u_front + 0.16, vp + 0.18, 2.94, inset=0.02, mat_idx=m_sand, uv_tile=1.2)
        add_box_uv(bm, pf, u_front - 0.02, vp - 0.20, 2.94, u_front + 0.18, vp + 0.20, 3.04, m_sand, 1.2)

    # Ornate glazed wrought-iron transom/overdoor grille above F0-008 clear walk height (z=2.56..2.82, v=24.84..26.64)
    # Keeps doorway walk-through z=0.35..2.55 100% unobstructed!
    add_box_uv(bm, pf, u_front - 0.16, 24.82, 2.54, u_front - 0.04, 26.66, 2.60, m_frame, 1.2)
    add_box_uv(bm, pf, u_front - 0.12, 24.84, 2.60, u_front - 0.09, 26.64, 2.80, m_glass, 1.5)
    # Wrought-iron transom mullions & decorative diamond/scroll bars
    for ti in range(7):
        tv = 24.92 + ti * (1.64 / 6.0)
        add_box_uv(bm, pf, u_front - 0.13, tv - 0.012, 2.58, u_front - 0.07, tv + 0.012, 2.81, m_iron, 1.0)
    add_box_uv(bm, pf, u_front - 0.13, 24.84, 2.69, u_front - 0.07, 26.64, 2.715, m_iron, 1.0)
    # Dark-wood/iron molded inner door jamb frame on left & right reveals (outside v=24.86..26.62)
    for vj in (24.83, 26.65):
        add_box_uv(bm, pf, u_front - 0.18, vj - 0.035, 0.35, u_front - 0.02, vj + 0.035, 2.82, m_frame, 1.2)

    # Molded door architrave lintel, carved keystone & Baroque entablature frieze over F0-008
    add_box_uv(bm, pf, u_front - 0.02, 24.48, 2.84, u_front + 0.15, 27.00, 3.04, m_sand, 1.5)
    add_box_uv(bm, pf, u_front + 0.04, v_c - 0.14, 2.78, u_front + 0.19, v_c + 0.14, 3.08, m_sand, 1.2)
    # Sculpted frieze cartouche & flanking garland bosses
    add_box_uv(bm, pf, u_front + 0.02, v_c - 0.58, 3.06, u_front + 0.12, v_c + 0.58, 3.34, m_sand, 1.2)
    _add_solid_volute_boss(bm, pf, "v", u_front + 0.04, u_front + 0.15, v_c, 3.20, 0.14, m_sand, segs=12)
    # Bold projecting stringcourse cornice across the entire bay (z=3.36..3.58)
    add_box_uv(bm, pf, 10.40, 23.34, 3.36, u_front + 0.22, 28.12, 3.48, m_sand, 1.5)
    add_beveled_box_uv(bm, pf, 10.40, 23.30, 3.48, u_front + 0.26, 28.16, 3.58, inset=0.03, mat_idx=m_sand, uv_tile=1.5)

    # 3. First-Floor Bay Articulation: Refined Subtle Quoins (~0.018 m) & Carved Heraldic Crest over F1-069
    for vp in (24.48, 27.00):
        add_box_uv(bm, pf, u_front - 0.04, vp - 0.20, 3.58, u_front + 0.015, vp + 0.20, z_eave - 0.16, m_sand, 1.5)
        z = 3.70
        idx = 0
        while z < z_eave - 0.30:
            dv = 0.38 if idx % 2 == 0 else 0.24
            add_box_uv(bm, pf, u_front - 0.04, vp - dv * 0.5, z, u_front + 0.022, vp + dv * 0.5, z + 0.30, m_sand, 1.5)
            z += 0.38
            idx += 1

    # Carved sandstone apron below F1-069 (below z=4.20)
    add_box_uv(bm, pf, u_front - 0.02, v_c - 0.86, 3.68, u_front + 0.08, v_c + 0.86, 4.18, m_sand, 1.5)
    # Semicircular molded sandstone arch + sculpted solid heraldic medallion over F1-069 (above z=6.12!)
    add_arch_band_uv(bm, pf, "v", u_front - 0.04, u_front + 0.14, v_c, 6.06,
                     0.74, 0.52, 0.90, 0.70, m_sand, segs=14, uv_tile=1.5)
    _add_solid_volute_boss(bm, pf, "v", u_front + 0.02, u_front + 0.16, v_c, 6.46, 0.24, m_sand, segs=14)
    # Flanking solid scroll bosses beside the window arch
    for side in (-1.0, 1.0):
        _add_solid_volute_boss(bm, pf, "v", u_front - 0.02, u_front + 0.12, v_c + side * 0.86, 6.20, 0.13, m_sand, segs=12)

    # 4. Eaves Cornice + Baroque Scrolled Gablet rising above z_eave (z=7.12..8.75)
    add_box_uv(bm, pf, 10.40, 23.32, z_eave - 0.22, u_front + 0.22, 28.14, z_eave + 0.08, m_sand, 1.5)
    # Plastered gablet backing + arched sandstone pediment + solid volute shoulders + finials
    add_box_uv(bm, pf, u_front - 0.34, v_c - 1.15, z_eave + 0.08, u_front + 0.06, v_c + 1.15, z_eave + 1.05, m_plaster, 2.5)
    add_arch_band_uv(bm, pf, "v", u_front - 0.18, u_front + 0.18, v_c, z_eave + 0.45,
                     0.78, 0.72, 0.98, 0.92, m_sand, segs=14, uv_tile=1.5)
    for side in (-1.0, 1.0):
        _add_solid_volute_boss(bm, pf, "v", u_front - 0.06, u_front + 0.16, v_c + side * 1.14, z_eave + 0.32, 0.17, m_sand, segs=14)
        add_urn_finial(bm, pf, u_front + 0.04, v_c + side * 1.38, z_eave + 0.08, m_sand, scale=0.58)
    add_urn_finial(bm, pf, u_front + 0.04, v_c, z_eave + 1.38, m_sand, scale=0.72)

    # 5. Faceted Slate Bay Roof / Half-Bell Cupola behind the gablet tying into West Wing roof
    add_faceted_bell_cupola(
        bm, pf, 10.65, v_c, 1.35, 2.35, z_eave + 0.06, 2.85,
        m_slate, m_zinc, m_iron, segs=8, with_drum=False,
    )


def _build_corner_west_portal(bm, pf, mat_idx, helpers):
    """Arched Baroque Courtyard Corner Portal (F0-006 at u=10.17, v=14.48, w=1.27, z=0.35..2.80).
    Visible in courtyard corner of SM Krzyżowice pałac 2019.jpg & 122254.jpg.
    Door opening v=13.84..15.12, z=0.35..2.80 kept 100% CLEAR!"""
    add_box_uv = helpers["add_box_uv"]
    add_arch_band_uv = helpers["add_arch_band_uv"]

    m_sand = _get_mat(mat_idx, "sandstone")
    m_plinth = _get_mat(mat_idx, "sandstone_plinth", "sandstone")

    u_face = 10.40
    vc = 14.48
    # Flanking sandstone pilasters
    for vp in (13.72, 15.24):
        add_box_uv(bm, pf, u_face - 0.04, vp - 0.14, 0.0, u_face + 0.11, vp + 0.14, 0.65, m_plinth, 1.5)
        add_box_uv(bm, pf, u_face - 0.04, vp - 0.11, 0.65, u_face + 0.09, vp + 0.11, 2.32, m_sand, 1.5)
        add_box_uv(bm, pf, u_face - 0.04, vp - 0.15, 2.32, u_face + 0.13, vp + 0.15, 2.46, m_sand, 1.2)
    # Semicircular molded archivolt clearing z=2.80 at crown
    add_arch_band_uv(bm, pf, "v", u_face - 0.04, u_face + 0.12, vc, 2.24,
                     0.66, 0.58, 0.80, 0.72, m_sand, segs=14, uv_tile=1.5)
    # Carved keystone & Baroque scrolled crest below stringcourse (z=2.82..3.30)
    add_box_uv(bm, pf, u_face - 0.02, vc - 0.14, 2.78, u_face + 0.16, vc + 0.14, 3.16, m_sand, 1.2)
    add_box_uv(bm, pf, u_face - 0.02, vc - 0.42, 3.02, u_face + 0.11, vc + 0.42, 3.24, m_sand, 1.2)


def _add_foliage_puff(bm, pf, uc, vc, zc, rx, ry, rz, mat_i, seed=0):
    """Irregular faceted organic foliage cluster (low-poly jittered ellipsoid — crisp botanical look!)."""
    uv_l = bm.loops.layers.uv.verify()
    rings_n = 3
    segs = 7
    rings = []
    # Bottom pole
    p_bot = bm.verts.new(pf.pt(uc, vc, zc - rz * 0.85))
    for ir in range(1, rings_n + 1):
        phi = math.pi * ir / (rings_n + 1) - math.pi * 0.5
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for i in range(segs):
            th = 2.0 * math.pi * (i + 0.5 * (ir % 2)) / segs + seed * 0.73
            # Deterministic organic leaf-cluster jitter
            jit = 0.84 + 0.28 * (0.5 + 0.5 * math.sin(seed * 3.1 + ir * 2.7 + i * 4.3))
            u = uc + rx * cp * math.cos(th) * jit
            v = vc + ry * cp * math.sin(th) * jit
            z = zc + rz * sp * (0.88 + 0.22 * math.cos(seed * 1.9 + i * 3.1))
            ring.append(bm.verts.new(pf.pt(u, v, z)))
        rings.append(ring)
    p_top = bm.verts.new(pf.pt(uc, vc, zc + rz * (0.92 + 0.16 * math.sin(seed * 2.3))))

    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new([p_bot, rings[0][j], rings[0][i]])
            f.material_index = mat_i
            f.smooth = False
        except ValueError:
            pass
    for ir in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            try:
                f = bm.faces.new([rings[ir][i], rings[ir][j], rings[ir + 1][j], rings[ir + 1][i]])
                f.material_index = mat_i
                f.smooth = False
                for loop, uv in zip(f.loops, [(0.0, 0.0), (0.3, 0.0), (0.3, 0.3), (0.0, 0.3)]):
                    loop[uv_l].uv = uv
            except ValueError:
                pass
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new([rings[-1][i], rings[-1][j], p_top])
            f.material_index = mat_i
            f.smooth = False
        except ValueError:
            pass


def _add_planter_tub(bm, pf, uc, vc, z0, mat_wood, mat_iron, mat_shrub, helpers, radius=0.38, height=0.48, shrub_h=0.82):
    """Wooden stave planter tub with iron hoops and multi-clustered organic irregular boxwood/conifer shrub."""
    add_cylinder_uv = helpers["add_cylinder_uv"]
    # Tapered wooden stave tub + thickened top rim
    add_cylinder_uv(bm, pf, uc, vc, radius * 0.84, radius, z0, z0 + height, mat_wood, 12)
    add_cylinder_uv(bm, pf, uc, vc, radius * 1.03, radius * 1.04, z0 + height - 0.04, z0 + height + 0.01, mat_wood, 12)
    # Two dark-iron barrel hoops
    for frac in (0.26, 0.76):
        zh = z0 + height * frac
        rh = radius * (0.84 + 0.16 * frac) + 0.014
        add_cylinder_uv(bm, pf, uc, vc, rh, rh, zh - 0.018, zh + 0.018, mat_iron, 12, cap=False)
    # Multi-clustered irregular organic foliage shrub (15 overlapping faceted leaf clusters!)
    z_base = z0 + height - 0.02
    seed_base = int(round((uc * 17.0 + vc * 31.0)))
    # Lower bushy skirt (6 clusters around perimeter)
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0 + (seed_base % 5) * 0.25
        dist = radius * (0.58 + 0.16 * math.sin(k * 2.1 + seed_base))
        pu = uc + dist * math.cos(a)
        pv = vc + dist * math.sin(a)
        pz = z_base + shrub_h * (0.24 + 0.08 * math.cos(k * 3.3 + seed_base))
        pr = radius * (0.56 + 0.12 * math.sin(k * 1.7 + seed_base))
        _add_foliage_puff(bm, pf, pu, pv, pz, pr, pr * 0.95, shrub_h * 0.28, mat_shrub, seed=seed_base + k)
    # Mid-level foliage crown (5 clusters)
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0 + 0.42 + (seed_base % 3) * 0.3
        dist = radius * (0.36 + 0.14 * math.cos(k * 2.7 + seed_base))
        pu = uc + dist * math.cos(a)
        pv = vc + dist * math.sin(a)
        pz = z_base + shrub_h * (0.54 + 0.10 * math.sin(k * 2.3 + seed_base))
        pr = radius * (0.50 + 0.12 * math.cos(k * 1.9 + seed_base))
        _add_foliage_puff(bm, pf, pu, pv, pz, pr, pr * 0.92, shrub_h * 0.26, mat_shrub, seed=seed_base + 10 + k)
    # Upper irregular shoots (4 clusters)
    for k in range(4):
        a = 2.0 * math.pi * k / 4.0 + 0.18
        dist = radius * (0.14 if k > 0 else 0.0)
        pu = uc + dist * math.cos(a)
        pv = vc + dist * math.sin(a)
        pz = z_base + shrub_h * (0.82 + (0.12 if k == 0 else -0.02 * k))
        pr = radius * (0.38 if k == 0 else 0.32)
        _add_foliage_puff(bm, pf, pu, pv, pz, pr, pr, shrub_h * 0.24, mat_shrub, seed=seed_base + 20 + k)


def _add_courtyard_lamp_post(bm, pf, uc, vc, z0, mat_sand, mat_iron, mat_glass, mat_lamp, helpers):
    """Period wrought-iron courtyard pedestal lamp with stone plinth, fluted post & hexagonal lantern."""
    add_box_uv = helpers["add_box_uv"]
    add_cylinder_uv = helpers["add_cylinder_uv"]
    # Granite/sandstone octagonal base + cast-iron pedestal
    add_box_uv(bm, pf, uc - 0.22, vc - 0.22, z0, uc + 0.22, vc + 0.22, z0 + 0.26, mat_sand, 1.2)
    add_cylinder_uv(bm, pf, uc, vc, 0.14, 0.08, z0 + 0.26, z0 + 0.72, mat_iron, 8)
    # Tapered iron lamp post
    add_cylinder_uv(bm, pf, uc, vc, 0.062, 0.042, z0 + 0.72, z0 + 2.75, mat_iron, 10)
    add_cylinder_uv(bm, pf, uc, vc, 0.085, 0.055, z0 + 2.70, z0 + 2.86, mat_iron, 10)
    # Hexagonal lantern housing with warm glowing bulb & finial spire
    add_cylinder_uv(bm, pf, uc, vc, 0.11, 0.18, z0 + 2.86, z0 + 3.26, mat_glass, 6)
    for i in range(6):
        a = 2.0 * math.pi * i / 6.0
        add_box_uv(
            bm, pf,
            uc + 0.16 * math.cos(a) - 0.012, vc + 0.16 * math.sin(a) - 0.012, z0 + 2.85,
            uc + 0.16 * math.cos(a) + 0.012, vc + 0.16 * math.sin(a) + 0.012, z0 + 3.28,
            mat_iron, 1.0,
        )
    add_cylinder_uv(bm, pf, uc, vc, 0.052, 0.052, z0 + 2.98, z0 + 3.16, mat_lamp, 8)
    add_cylinder_uv(bm, pf, uc, vc, 0.22, 0.04, z0 + 3.26, z0 + 3.44, mat_iron, 6)
    add_cylinder_uv(bm, pf, uc, vc, 0.025, 0.008, z0 + 3.44, z0 + 3.60, mat_iron, 8)


def _build_courtyard_foreground(bm, pf, mat_idx, helpers):
    """Courtyard foreground details: wooden planter tubs with shrubs, period courtyard lamps,
    and granite perimeter curbing/walkway slabs (clear of all doors & driveway)."""
    add_box_uv = helpers["add_box_uv"]

    m_wood = _get_mat(mat_idx, "oak_dark", "window_frame_wood")
    m_iron = _get_mat(mat_idx, "wrought_iron")
    m_shrub = _get_mat(mat_idx, "hedge_boxwood", "plaster_cream")
    m_sand = _get_mat(mat_idx, "sandstone")
    m_plinth = _get_mat(mat_idx, "sandstone_plinth", "sandstone")
    m_glass = _get_mat(mat_idx, "glass_window")
    m_lamp = _get_mat(mat_idx, "lamp_warm")

    z_ground = -0.35

    # 1. Granite/sandstone perimeter walkway curbing along courtyard main facade & wings
    # Along main facade east of portal (u=26.35..39.80, v=12.22..13.25)
    add_box_uv(bm, pf, 26.35, 12.22, z_ground - 0.10, 39.80, 13.20, z_ground + 0.05, m_plinth, 2.0)
    add_box_uv(bm, pf, 26.35, 13.18, z_ground - 0.10, 39.80, 13.34, z_ground + 0.09, m_sand, 1.5)
    # Along East Wing courtyard face (u=39.15..40.28, v=13.20..34.80, skipping E7 door at v=24.6..27.1)
    add_box_uv(bm, pf, 39.15, 13.20, z_ground - 0.10, 40.25, 24.45, z_ground + 0.05, m_plinth, 2.0)
    add_box_uv(bm, pf, 39.02, 13.20, z_ground - 0.10, 39.18, 24.45, z_ground + 0.09, m_sand, 1.5)
    add_box_uv(bm, pf, 39.15, 27.25, z_ground - 0.10, 40.25, 34.80, z_ground + 0.05, m_plinth, 2.0)
    add_box_uv(bm, pf, 39.02, 27.25, z_ground - 0.10, 39.18, 34.80, z_ground + 0.09, m_sand, 1.5)

    # 2. Wooden Planter Tubs with Boxwood/Conifer Shrubs (matching SM Krzyżowice pałac 2019.jpg!)
    planters = [
        # Cluster near East courtyard corner (left foreground in 2019 photo)
        (37.20, 13.05, 0.44, 0.50, 1.15),
        (36.25, 12.95, 0.36, 0.42, 0.62),
        (35.42, 12.98, 0.34, 0.42, 0.88),
        # Flanking main entrance portal (clear of E2 steps!)
        (26.62, 13.02, 0.38, 0.44, 0.68),
        (22.90, 15.10, 0.32, 0.38, 0.56),
        # Flanking West Wing Baroque Bay (clear of E8 steps!)
        (11.35, 23.10, 0.38, 0.46, 0.85),
        (11.35, 28.45, 0.38, 0.46, 0.85),
    ]
    for pu, pv, r, h, sh in planters:
        _add_planter_tub(bm, pf, pu, pv, z_ground + 0.04, m_wood, m_iron, m_shrub, helpers, radius=r, height=h, shrub_h=sh)

    # 3. Period Courtyard Lamps (flanking courtyard corners & west bay, well clear of walkways)
    lamp_locs = [
        (38.65, 13.65),
        (12.25, 22.65),
        (12.25, 28.95),
        (38.65, 33.80),
    ]
    for lu, lv in lamp_locs:
        _add_courtyard_lamp_post(bm, pf, lu, lv, z_ground, m_sand, m_iron, m_glass, m_lamp, helpers)


def build_segment(bm, pf, plans, mat_idx, helpers):
    """Build Courtyard Entrance Portal, Polygonal Staircase Bay, Right-Wing (West) Baroque Bay,
    Corner Courtyard Portal, and Courtyard Foreground Details."""
    levels = plans[0]["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])    # 0.35
    z_f1 = float(levels["z_floor_1"]["value"])   # 3.50
    z_eave = float(levels["z_eave"]["value"])    # 7.12

    _build_main_entrance_portal(bm, pf, mat_idx, helpers, z_g, z_f1)
    _build_staircase_bay(bm, pf, plans, mat_idx, helpers, z_f1, z_eave)
    _build_west_courtyard_baroque_bay(bm, pf, mat_idx, helpers, z_g, z_f1, z_eave)
    _build_corner_west_portal(bm, pf, mat_idx, helpers)
    _build_courtyard_foreground(bm, pf, mat_idx, helpers)
