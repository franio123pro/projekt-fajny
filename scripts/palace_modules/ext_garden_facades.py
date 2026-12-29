"""
Exterior Specialist Module: Garden Facade, Erker Bay, Terrace & Continuous Facade Articulation.
Ownership: scripts/palace_modules/ext_garden_facades.py ONLY.

Builds:
  1. All exterior windows EXCEPT F1-045 (including ornate triple Renaissance window F1-041).
  2. All 8 exterior entrance granite/sandstone step flights (F0-001..F0-008), with upgraded
     monumental garden entrance stairs, cheek walls & wrought-iron handrails at F0-001.
  3. Garden Erker Bay (wykusz ogrodowy): coursed plinth, corner quoins, stringcourse wrap,
     authentic half-timbered (szachulec / Fachwerk) upper storey with diagonal timber braces,
     and faceted octagonal bell spire (hełm) with copper ribs & wrought-iron finial.
  4. South Garden Portal (F0-001) & East Wing Stone Balustrade Terrace (u=51.65..55.25).
  5. Continuous Facade Articulation across all exterior elevations (avoiding tower,
     courtyard stair bay, main portal, and west courtyard bay):
     - Pale sandstone coursed plinth (sandstone_plinth) with beveled water-table cap
     - Continuous stringcourse cornice + crisp sawtooth/dentil frieze (gzyms kordonowy)
     - Multi-stepped molded eaves cornice (gzyms koronujący)
     - Subtle pale-sandstone outer corner quoins
     - Vertical zinc downspouts (rury spustowe) with swan-neck elbows, straps & splash shoes
"""
import math


def _add_diag_beam(bm, pf, p0, p1, thickness_out, thickness_perp, mat_idx, axis="u", uv_tile=1.2):
    """Build a crisp 3D diagonal timber beam between p0=(u0,v0,z0) and p1=(u1,v1,z1) on a vertical facade plane."""
    u0, v0, z0 = p0
    u1, v1, z1 = p1
    if axis == "u":
        # Lies in (u, z) plane at constant v_mid; normal along v
        du, dz = u1 - u0, z1 - z0
        length = math.hypot(du, dz)
        if length < 1e-4:
            return
        nu, nz = -dz / length * (thickness_perp * 0.5), du / length * (thickness_perp * 0.5)
        vm = 0.5 * (v0 + v1)
        va, vb = vm - thickness_out * 0.5, vm + thickness_out * 0.5
        c_pts = [
            pf.pt(u0 - nu, va, z0 - nz), pf.pt(u1 - nu, va, z1 - nz),
            pf.pt(u1 + nu, va, z1 + nz), pf.pt(u0 + nu, va, z0 + nz),
            pf.pt(u0 - nu, vb, z0 - nz), pf.pt(u1 - nu, vb, z1 - nz),
            pf.pt(u1 + nu, vb, z1 + nz), pf.pt(u0 + nu, vb, z0 + nz),
        ]
    else:
        # Lies in (v, z) plane at constant u_mid; normal along u
        dv, dz = v1 - v0, z1 - z0
        length = math.hypot(dv, dz)
        if length < 1e-4:
            return
        nv, nz = -dz / length * (thickness_perp * 0.5), dv / length * (thickness_perp * 0.5)
        um = 0.5 * (u0 + u1)
        ua, ub = um - thickness_out * 0.5, um + thickness_out * 0.5
        c_pts = [
            pf.pt(ua, v0 - nv, z0 - nz), pf.pt(ua, v1 - nv, z1 - nz),
            pf.pt(ua, v1 + nv, z1 + nz), pf.pt(ua, v0 + nv, z0 + nz),
            pf.pt(ub, v0 - nv, z0 - nz), pf.pt(ub, v1 - nv, z1 - nz),
            pf.pt(ub, v1 + nv, z1 + nz), pf.pt(ub, v0 + nv, z0 + nz),
        ]

    vs = [bm.verts.new(c) for c in c_pts]
    uv_layer = bm.loops.layers.uv.verify()
    sl = length / uv_tile
    st = thickness_perp / uv_tile
    so = thickness_out / uv_tile
    faces_spec = [
        ((0, 3, 2, 1), (sl, st)),
        ((4, 5, 6, 7), (sl, st)),
        ((0, 1, 5, 4), (sl, so)),
        ((2, 3, 7, 6), (sl, so)),
        ((1, 2, 6, 5), (st, so)),
        ((3, 0, 4, 7), (st, so)),
    ]
    for idxs, (su, sv) in faces_spec:
        try:
            f = bm.faces.new([vs[i] for i in idxs])
        except ValueError:
            continue
        f.material_index = mat_idx
        for loop, uv in zip(f.loops, [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]):
            loop[uv_layer].uv = uv


def _subtract_ranges(s0: float, s1: float, skips: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Split [s0, s1] by removing any intervals in skips (used to keep plinth clear of doorways)."""
    spans = [(s0, s1)]
    for ka, kb in skips:
        next_spans = []
        for a, b in spans:
            if kb <= a or ka >= b:
                next_spans.append((a, b))
            else:
                if ka > a + 0.02:
                    next_spans.append((a, ka))
                if kb < b - 0.02:
                    next_spans.append((kb, b))
        spans = next_spans
    return spans


def _add_plinth_segment(bm, pf, axis, outer_face, s0, s1, out_sign, m_plinth, m_sand, helpers, skips=()):
    """Coursed pale-sandstone plinth (sandstone_plinth) + beveled water-table cap (sandstone)."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    spans = _subtract_ranges(s0, s1, list(skips))

    z_bot = -0.70
    z_top = 0.62
    z_cap = 0.72
    embed = 0.18
    proj_body = 0.070
    proj_cap = 0.105

    for a, b in spans:
        if b - a < 0.08:
            continue
        if axis == "u":
            y_in = outer_face - out_sign * embed
            y_body = outer_face + out_sign * proj_body
            y_cap = outer_face + out_sign * proj_cap
            add_box_uv(bm, pf, a, min(y_in, y_body), z_bot, b, max(y_in, y_body), z_top, m_plinth, 2.0)
            add_beveled_box_uv(bm, pf, a, min(y_in, y_cap), z_top, b, max(y_in, y_cap), z_cap,
                               inset=0.032, mat_idx=m_sand, uv_tile=1.5)
        else:
            x_in = outer_face - out_sign * embed
            x_body = outer_face + out_sign * proj_body
            x_cap = outer_face + out_sign * proj_cap
            add_box_uv(bm, pf, min(x_in, x_body), a, z_bot, max(x_in, x_body), b, z_top, m_plinth, 2.0)
            add_beveled_box_uv(bm, pf, min(x_in, x_cap), a, z_top, max(x_in, x_cap), b, z_cap,
                               inset=0.032, mat_idx=m_sand, uv_tile=1.5)


def _add_dentil_stringcourse(bm, pf, axis, outer_face, s0, s1, out_sign, z_f1, m_sand, helpers):
    """Continuous Silesian stringcourse cornice + crisp sawtooth/dentil frieze (gzyms kordonowy)."""
    add_box_uv = helpers["add_box_uv"]
    embed = 0.34
    p_back = 0.045
    p_lower = 0.095
    p_dentil = 0.112
    p_upper = 0.150

    z_low0, z_low1 = z_f1 - 0.27, z_f1 - 0.135
    z_den0, z_den1 = z_f1 - 0.135, z_f1 + 0.015
    z_up0, z_up1 = z_f1 + 0.015, z_f1 + 0.085

    def band(sa, sb, proj, za, zb):
        if axis == "u":
            y0, y1 = outer_face - out_sign * embed, outer_face + out_sign * proj
            add_box_uv(bm, pf, sa, min(y0, y1), za, sb, max(y0, y1), zb, m_sand, 1.5)
        else:
            x0, x1 = outer_face - out_sign * embed, outer_face + out_sign * proj
            add_box_uv(bm, pf, min(x0, x1), sa, za, max(x0, x1), sb, zb, m_sand, 1.5)

    # Lower astragal, recessed frieze backing, upper projecting cornice lip
    band(s0, s1, p_lower, z_low0, z_low1)
    band(s0, s1, p_back, z_den0, z_den1)
    band(s0, s1, p_upper, z_up0, z_up1)

    # Crisp repeating dentil / sawtooth blocks (0.095m tooth, 0.19m pitch)
    pitch = 0.19
    tooth_hw = 0.046
    s = s0 + 0.10
    while s < s1 - 0.08:
        if axis == "u":
            y0, y1 = outer_face + out_sign * (p_back - 0.01), outer_face + out_sign * p_dentil
            add_box_uv(bm, pf, s - tooth_hw, min(y0, y1), z_den0 + 0.008,
                       s + tooth_hw, max(y0, y1), z_den1 - 0.004, m_sand, 1.5)
        else:
            x0, x1 = outer_face + out_sign * (p_back - 0.01), outer_face + out_sign * p_dentil
            add_box_uv(bm, pf, min(x0, x1), s - tooth_hw, z_den0 + 0.008,
                       max(x0, x1), s + tooth_hw, z_den1 - 0.004, m_sand, 1.5)
        s += pitch


def _add_eaves_cornice(bm, pf, axis, outer_face, s0, s1, out_sign, z_eave, m_sand, helpers):
    """Multi-stepped molded pale-sandstone eaves cornice (gzyms koronujący)."""
    add_box_uv = helpers["add_box_uv"]
    embed = 0.10
    tiers = [
        (z_eave - 0.28, z_eave - 0.20, 0.095),
        (z_eave - 0.20, z_eave - 0.09, 0.150),
        (z_eave - 0.09, z_eave + 0.03, 0.225),
    ]
    for za, zb, proj in tiers:
        if axis == "u":
            y0, y1 = outer_face - out_sign * embed, outer_face + out_sign * proj
            add_box_uv(bm, pf, s0, min(y0, y1), za, s1, max(y0, y1), zb, m_sand, 1.5)
        else:
            x0, x1 = outer_face - out_sign * embed, outer_face + out_sign * proj
            add_box_uv(bm, pf, min(x0, x1), s0, za, max(x0, x1), s1, zb, m_sand, 1.5)


def _add_wrap_quoins(bm, pf, u_c, v_c, dir_u_in, dir_v_in, z_bot, z_top, m_sand, helpers,
                     len_long=0.44, len_short=0.24, proj=0.018, step=0.38):
    """Authentic Silesian wrap-inward corner quoins protruding strictly `proj` (0.018 m) past each wall face."""
    add_box_uv = helpers["add_box_uv"]
    z = z_bot
    idx = 0
    while z < z_top - 0.10:
        zh = min(step - 0.036, z_top - z)
        lu = len_long if idx % 2 == 0 else len_short
        lv = len_short if idx % 2 == 0 else len_long
        # Outward corner extends only `proj` beyond (u_c, v_c); body wraps inward along dir_u_in / dir_v_in
        u_out = u_c - dir_u_in * proj
        v_out = v_c - dir_v_in * proj
        u_end = u_c + dir_u_in * lu
        v_end = v_c + dir_v_in * lv
        u_in_t = u_c + dir_u_in * 0.10
        v_in_t = v_c + dir_v_in * 0.10
        # Leg along U wall face + leg along V wall face (L-shaped wrap)
        add_box_uv(bm, pf, min(u_out, u_end), min(v_out, v_in_t), z,
                   max(u_out, u_end), max(v_out, v_in_t), z + zh, m_sand, 1.5)
        add_box_uv(bm, pf, min(u_out, u_in_t), min(v_out, v_end), z,
                   max(u_out, u_in_t), max(v_out, v_end), z + zh, m_sand, 1.5)
        z += step
        idx += 1


def _add_turned_baluster(bm, pf, u, v, z_bot, z_top, m_sand, helpers):
    """Classical 3-tier turned stone baluster (base collar -> belly -> neck -> abacus)."""
    add_cylinder_uv = helpers["add_cylinder_uv"]
    h = z_top - z_bot
    add_cylinder_uv(bm, pf, u, v, 0.072, 0.052, z_bot, z_bot + h * 0.20, m_sand, 8)
    add_cylinder_uv(bm, pf, u, v, 0.052, 0.082, z_bot + h * 0.20, z_bot + h * 0.54, m_sand, 8)
    add_cylinder_uv(bm, pf, u, v, 0.082, 0.048, z_bot + h * 0.54, z_bot + h * 0.84, m_sand, 8)
    add_cylinder_uv(bm, pf, u, v, 0.048, 0.068, z_bot + h * 0.84, z_top, m_sand, 8)


def _build_windows_and_steps(bm, pf, plans, mat_idx, helpers):
    """Build all exterior windows (except F1-045) and all 8 exterior entrance granite step flights."""
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_baroque_window_v4 = helpers["add_baroque_window_v4"]
    add_triple_renaissance_window = helpers["add_triple_renaissance_window"]
    poly_bbox = helpers["poly_bbox"]
    point_in_any_poly = helpers["point_in_any_poly"]

    m_sand = mat_idx["sandstone"]
    m_plinth = mat_idx["sandstone_plinth"]
    m_frame = mat_idx["window_frame_wood"]
    m_glass = mat_idx["glass_window"]
    m_cobble = mat_idx["cobble_granite"]

    for floor in (0, 1):
        plan = plans[floor]
        room_polys = [(r["polygon_uv"], poly_bbox(r["polygon_uv"])) for r in plan["rooms"]]
        for o in plan["openings"]:
            kind = o["kind"]
            if kind not in ("window", "exterior_entrance"):
                continue

            oid = o["id"]
            axis = o["axis"]
            uc, vc = o["center_uv"]
            u0, v0, u1, v1 = o["box_uv"]
            w = o["width_m"]

            if axis == "u":
                in_p = point_in_any_poly(uc, v1 + 0.35, room_polys)
                in_m = point_in_any_poly(uc, v0 - 0.35, room_polys)
                out_sign = -1.0 if in_p and not in_m else 1.0
                outer_face = v1 if out_sign > 0 else v0
                recess_coord = outer_face - out_sign * 0.18
                s_center = uc
            else:
                in_p = point_in_any_poly(u1 + 0.35, vc, room_polys)
                in_m = point_in_any_poly(u0 - 0.35, vc, room_polys)
                out_sign = -1.0 if in_p and not in_m else 1.0
                outer_face = u1 if out_sign > 0 else u0
                recess_coord = outer_face - out_sign * 0.18
                s_center = vc

            if kind == "window":
                # F1-045 (tall arched staircase window) is owned by ext_courtyard_portal.py
                if oid == "F1-045":
                    continue

                z_bot, z_top = o["z_bottom"], o["z_top"]

                # Signature ornate triple Renaissance window on courtyard first floor (left of entrance)
                if oid == "F1-041":
                    add_triple_renaissance_window(
                        bm, pf, outer_face, recess_coord, s_center, w, z_bot, z_top,
                        m_frame, m_glass, m_sand, outward_sign=out_sign
                    )
                    continue

                # Slim slit windows on lower tower shaft
                slim = (w < 0.6 and uc < 10.2 and vc < 6.0)
                if slim:
                    z_bot, z_top = (1.35, 2.55) if floor == 0 else (4.50, 5.85)

                add_baroque_window_v4(
                    bm, pf, axis, outer_face, recess_coord, s_center, w, z_bot, z_top,
                    m_frame, m_glass, m_sand, outward_sign=out_sign, slim_tower=slim
                )
            else:
                # Exterior entrance steps: 4 granite/sandstone steps descending from z=0.35 to z=-0.34
                # Each riser <= 0.18m (well within FPP <= 0.32m climbable limit!)
                hw = w * 0.5 + (0.38 if oid == "F0-001" else 0.22)
                for d0, d1, sz_top in [
                    (0.00, 0.34, 0.20),
                    (0.34, 0.68, 0.02),
                    (0.68, 1.02, -0.16),
                    (1.02, 1.36, -0.34),
                ]:
                    if axis == "u":
                        va = outer_face + out_sign * d0
                        vb = outer_face + out_sign * d1
                        add_box_uv(bm, pf, s_center - hw, min(va, vb), -0.50,
                                   s_center + hw, max(va, vb), sz_top - 0.04, m_plinth, 1.5)
                        add_beveled_box_uv(bm, pf, s_center - hw - 0.02, min(va, vb) - 0.01, sz_top - 0.04,
                                           s_center + hw + 0.02, max(va, vb) + 0.01, sz_top,
                                           inset=0.01, mat_idx=m_cobble, uv_tile=1.2)
                    else:
                        ua = outer_face + out_sign * d0
                        ub = outer_face + out_sign * d1
                        add_box_uv(bm, pf, min(ua, ub), s_center - hw, -0.50,
                                   max(ua, ub), s_center + hw, sz_top - 0.04, m_plinth, 1.5)
                        add_beveled_box_uv(bm, pf, min(ua, ub) - 0.01, s_center - hw - 0.02, sz_top - 0.04,
                                           max(ua, ub) + 0.01, s_center + hw + 0.02, sz_top,
                                           inset=0.01, mat_idx=m_cobble, uv_tile=1.2)


def _build_garden_erker(bm, pf, z_f1, z_eave, mat_idx, helpers):
    """
    Garden Erker Bay (wykusz ogrodowy, u=17.80..22.15, v=-1.68..0.40):
      - Sandstone plinth + beveled cap
      - Pale-sandstone corner quoins
      - Wrapping dentil stringcourse
      - Half-timbered (szachulec / Fachwerk) upper storey above z_eave with diagonal braces
      - Faceted octagonal bell spire (hełm) with copper ribs & wrought-iron finial
    """
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_corner_quoins = helpers["add_corner_quoins"]
    add_faceted_bell_cupola = helpers["add_faceted_bell_cupola"]

    m_plaster = mat_idx["plaster_cream"]
    m_sand = mat_idx["sandstone"]
    m_plinth = mat_idx["sandstone_plinth"]
    m_slate = mat_idx["roof_slate"]
    m_zinc = mat_idx["zinc_gutter"]
    m_frame = mat_idx["window_frame_wood"]
    m_glass = mat_idx["glass_window"]
    m_iron = mat_idx["wrought_iron"]
    m_oak = mat_idx["oak_dark"]

    eu0, eu1 = 17.80, 22.15
    ev_front = -1.68
    ev_back = 0.40

    # 1. Coursed sandstone plinth & beveled water-table cap on all 3 projecting faces
    _add_plinth_segment(bm, pf, "u", ev_front, eu0 - 0.04, eu1 + 0.04, -1.0, m_plinth, m_sand, helpers)
    _add_plinth_segment(bm, pf, "v", eu0, ev_front - 0.04, ev_back, -1.0, m_plinth, m_sand, helpers)
    _add_plinth_segment(bm, pf, "v", eu1, ev_front - 0.04, ev_back, +1.0, m_plinth, m_sand, helpers)

    # 2. Refined wrap-inward pale-sandstone corner quoins on the two outer projecting corners (0.018 m relief)
    _add_wrap_quoins(bm, pf, eu0, ev_front, +1.0, +1.0, 0.72, z_eave - 0.08, m_sand, helpers,
                     len_long=0.40, len_short=0.22, proj=0.018, step=0.36)
    _add_wrap_quoins(bm, pf, eu1, ev_front, -1.0, +1.0, 0.72, z_eave - 0.08, m_sand, helpers,
                     len_long=0.40, len_short=0.22, proj=0.018, step=0.36)

    # 3. Dentil stringcourse wrapping all 3 faces at z_f1
    _add_dentil_stringcourse(bm, pf, "u", ev_front, eu0 - 0.04, eu1 + 0.04, -1.0, z_f1, m_sand, helpers)
    _add_dentil_stringcourse(bm, pf, "v", eu0, ev_front - 0.04, ev_back, -1.0, z_f1, m_sand, helpers)
    _add_dentil_stringcourse(bm, pf, "v", eu1, ev_front - 0.04, ev_back, +1.0, z_f1, m_sand, helpers)

    # 4. Half-timbered (szachulec / Fachwerk) upper storey above z_eave (z = 7.12 .. 8.54)
    z_ht0 = z_eave
    z_ht1 = z_eave + 1.38  # 8.50

    # Molded sandstone corbelled sill band supporting the timbered upper frieze
    add_box_uv(bm, pf, eu0 - 0.10, ev_front - 0.10, z_ht0 - 0.14, eu1 + 0.10, ev_back, z_ht0 + 0.04, m_sand, 1.5)
    add_beveled_box_uv(bm, pf, eu0 - 0.12, ev_front - 0.12, z_ht0 + 0.04, eu1 + 0.12, ev_back, z_ht0 + 0.12,
                       inset=0.03, mat_idx=m_sand, uv_tile=1.5)

    # Warm cream plaster core box for the half-timbered storey
    add_box_uv(bm, pf, eu0 + 0.02, ev_front + 0.02, z_ht0 + 0.10, eu1 - 0.02, ev_back - 0.05, z_ht1, m_plaster, 2.5)

    # Timber framing (dark oak, projecting 0.055m proud of plaster on south, west, and east faces)
    z_sill = z_ht0 + 0.14
    z_mid = z_ht0 + 0.72
    z_top = z_ht1 - 0.06
    t_out = 0.09   # thickness perpendicular to wall
    t_face = 0.11  # width of timber beam on facade

    # South front face (v = ev_front - 0.01)
    vf_t = ev_front - 0.01
    for z_beam in (z_sill, z_mid, z_top):
        add_box_uv(bm, pf, eu0 - 0.04, vf_t - 0.045, z_beam - 0.055,
                   eu1 + 0.04, vf_t + 0.045, z_beam + 0.055, m_oak, 1.2)
    # 7 vertical posts along south front (6 bays)
    n_bays_s = 6
    s_posts = [eu0 + (eu1 - eu0) * i / n_bays_s for i in range(n_bays_s + 1)]
    for pu in s_posts:
        add_box_uv(bm, pf, pu - 0.055, vf_t - 0.045, z_sill, pu + 0.055, vf_t + 0.045, z_top, m_oak, 1.2)
    # Diagonal Fachwerk braces in outer & intermediate bays on south front
    _add_diag_beam(bm, pf, (s_posts[0], vf_t, z_sill), (s_posts[1], vf_t, z_top), t_out, t_face, m_oak, axis="u")
    _add_diag_beam(bm, pf, (s_posts[1], vf_t, z_sill), (s_posts[2], vf_t, z_mid), t_out, t_face * 0.85, m_oak, axis="u")
    _add_diag_beam(bm, pf, (s_posts[2], vf_t, z_sill), (s_posts[1], vf_t, z_mid), t_out, t_face * 0.85, m_oak, axis="u")
    _add_diag_beam(bm, pf, (s_posts[4], vf_t, z_sill), (s_posts[5], vf_t, z_mid), t_out, t_face * 0.85, m_oak, axis="u")
    _add_diag_beam(bm, pf, (s_posts[5], vf_t, z_sill), (s_posts[4], vf_t, z_mid), t_out, t_face * 0.85, m_oak, axis="u")
    _add_diag_beam(bm, pf, (s_posts[6], vf_t, z_sill), (s_posts[5], vf_t, z_top), t_out, t_face, m_oak, axis="u")

    # Small recessed glazed attic windows in the 2 central Fachwerk upper bays (bays 2..3 and 3..4)
    for bi in (2, 3):
        wa, wb = s_posts[bi] + 0.08, s_posts[bi + 1] - 0.08
        wz0, wz1 = z_mid + 0.06, z_top - 0.06
        add_box_uv(bm, pf, wa, vf_t - 0.02, wz0, wb, vf_t + 0.04, wz1, m_frame, 1.2)
        add_box_uv(bm, pf, wa + 0.04, vf_t - 0.025, wz0 + 0.04, wb - 0.04, vf_t + 0.01, wz1 - 0.04, m_glass, 1.5)

    # West & East return faces (u = eu0 - 0.01 and u = eu1 + 0.01)
    for u_side in (eu0 - 0.01, eu1 + 0.01):
        for z_beam in (z_sill, z_mid, z_top):
            add_box_uv(bm, pf, u_side - 0.045, ev_front - 0.04, z_beam - 0.055,
                       u_side + 0.045, ev_back - 0.05, z_beam + 0.055, m_oak, 1.2)
        n_bays_side = 3
        v_posts = [ev_front + (ev_back - 0.08 - ev_front) * i / n_bays_side for i in range(n_bays_side + 1)]
        for pv in v_posts:
            add_box_uv(bm, pf, u_side - 0.045, pv - 0.055, z_sill, u_side + 0.045, pv + 0.055, z_top, m_oak, 1.2)
        _add_diag_beam(bm, pf, (u_side, v_posts[0], z_sill), (u_side, v_posts[1], z_top), t_out, t_face, m_oak, axis="v")
        _add_diag_beam(bm, pf, (u_side, v_posts[2], z_sill), (u_side, v_posts[3], z_top), t_out, t_face, m_oak, axis="v")

    # Projecting molded cornice collar at top of half-timbered frieze
    add_box_uv(bm, pf, eu0 - 0.14, ev_front - 0.14, z_ht1 - 0.02, eu1 + 0.14, ev_back + 0.05, z_ht1 + 0.12, m_sand, 1.5)

    # 5. Smooth Concave Bell Spire (hełm dzwonowy) in dark slate with flush zinc ribs & slender iron finial
    add_faceted_bell_cupola(
        bm, pf, 0.5 * (eu0 + eu1), -0.58, 2.38, 1.38, z_ht1 + 0.10, 4.55,
        m_slate, m_zinc, m_iron, segs=8, with_drum=False
    )


def _build_south_portal_and_east_terrace(bm, pf, z_g, mat_idx, helpers):
    """
    Build:
      - South Garden Entrance Portal surround (F0-001 at 24.80, 0.70, doorway 100% CLEAR!),
        flanking stepped sandstone cheek walls with molded coping & wrought-iron handrails.
      - East Wing Stone Balustrade Terrace (u=51.65..55.25, v=0.0..16.5) with turned
        sandstone balusters, corner urn pedestals, and north terrace stairs.
    """
    add_box_uv = helpers["add_box_uv"]
    add_beveled_box_uv = helpers["add_beveled_box_uv"]
    add_cylinder_uv = helpers["add_cylinder_uv"]
    add_urn_finial = helpers["add_urn_finial"]

    m_sand = mat_idx["sandstone"]
    m_plinth = mat_idx["sandstone_plinth"]
    m_iron = mat_idx["wrought_iron"]
    m_cobble = mat_idx["cobble_granite"]

    # --- A. SOUTH GARDEN PORTAL (F0-001 at u=24.80, v=0.39..1.00, w=1.50) ---
    pu_c = 24.80
    # Flanking molded sandstone pilasters (clear of u=23.90..25.70 opening!)
    for side in (-1.0, 1.0):
        px0 = pu_c + side * 0.92 - 0.22
        px1 = pu_c + side * 0.92 + 0.22
        # Plinth base, fluted/molded shaft, capital
        add_box_uv(bm, pf, px0 - 0.04, 0.00, -0.35, px1 + 0.04, 0.48, z_g + 0.35, m_plinth, 1.5)
        add_box_uv(bm, pf, px0, 0.04, z_g + 0.35, px1, 0.46, 2.92, m_sand, 1.5)
        add_beveled_box_uv(bm, pf, px0 - 0.05, -0.02, 2.92, px1 + 0.05, 0.48, 3.08, inset=0.02, mat_idx=m_sand, uv_tile=1.5)

    # Molded entablature, projecting cornice hood & central sculpted keystone
    add_box_uv(bm, pf, pu_c - 1.38, 0.00, 2.96, pu_c + 1.38, 0.48, 3.24, m_sand, 1.5)
    add_beveled_box_uv(bm, pf, pu_c - 1.52, -0.14, 3.24, pu_c + 1.52, 0.50, 3.44, inset=0.03, mat_idx=m_sand, uv_tile=1.5)
    add_box_uv(bm, pf, pu_c - 0.16, -0.08, 2.82, pu_c + 0.16, 0.46, 3.16, m_sand, 1.2)

    # Stepped sandstone cheek walls + molded coping + wrought-iron handrails flanking the garden stairs
    for side in (-1.0, 1.0):
        cw_u = pu_c + side * 1.24
        # Cheek wall body descending along south steps (v = 0.38 -> -1.04)
        add_box_uv(bm, pf, cw_u - 0.13, -1.04, -0.50, cw_u + 0.13, 0.38, 0.34, m_plinth, 1.5)
        add_beveled_box_uv(bm, pf, cw_u - 0.16, -1.07, 0.34, cw_u + 0.16, 0.40, 0.44, inset=0.02, mat_idx=m_sand, uv_tile=1.5)
        # Wrought-iron railing posts & sloped handrail
        for pv, pz in [(0.26, 0.44), (-0.36, 0.44), (-0.96, 0.44)]:
            add_cylinder_uv(bm, pf, cw_u, pv, 0.024, 0.020, pz, pz + 0.88, m_iron, 8)
            add_cylinder_uv(bm, pf, cw_u, pv, 0.040, 0.016, pz + 0.88, pz + 0.96, m_iron, 8)
        add_box_uv(bm, pf, cw_u - 0.028, -0.98, 1.28, cw_u + 0.028, 0.28, 1.33, m_iron, 1.0)
        add_box_uv(bm, pf, cw_u - 0.018, -0.98, 0.56, cw_u + 0.018, 0.28, 0.60, m_iron, 1.0)
        for k in range(1, 6):
            bv = 0.26 - k * (1.22 / 6.0)
            add_cylinder_uv(bm, pf, cw_u, bv, 0.011, 0.011, 0.56, 1.30, m_iron, 6)

    # --- B. EAST WING STONE BALUSTRADE TERRACE (u=51.60..55.30, v=0.0..16.5) ---
    tu0, tu1 = 51.60, 55.30
    tv0, tv1 = 0.00, 16.50
    z_deck = z_g - 0.02  # 0.33m, flush with ground floor

    # Coursed sandstone retaining base & beveled sandstone deck paving/coping
    add_box_uv(bm, pf, tu0, tv0, -0.60, tu1, tv1, z_deck - 0.10, m_plinth, 2.0)
    add_beveled_box_uv(bm, pf, tu0 - 0.02, tv0 - 0.06, z_deck - 0.10, tu1 + 0.06, tv1 + 0.06, z_deck,
                       inset=0.02, mat_idx=m_sand, uv_tile=1.8)

    # Balustrade bottom plinth rail & top molded handrail
    z_b0 = z_deck
    z_b1 = z_deck + 0.14
    z_r0 = z_deck + 0.86
    z_r1 = z_deck + 0.98

    # East edge balustrade (u = 55.12, v = 0.14 .. 16.36)
    add_box_uv(bm, pf, 54.96, tv0 + 0.10, z_b0, 55.28, tv1 - 0.10, z_b1, m_sand, 1.5)
    add_beveled_box_uv(bm, pf, 54.94, tv0 + 0.08, z_r0, 55.30, tv1 - 0.08, z_r1, inset=0.02, mat_idx=m_sand, uv_tile=1.5)

    # South edge balustrade (v = 0.14, u = 51.70 .. 55.12)
    add_box_uv(bm, pf, tu0 + 0.06, tv0 - 0.02, z_b0, 55.26, tv0 + 0.30, z_b1, m_sand, 1.5)
    add_beveled_box_uv(bm, pf, tu0 + 0.04, tv0 - 0.04, z_r0, 55.28, tv0 + 0.32, z_r1, inset=0.02, mat_idx=m_sand, uv_tile=1.5)

    # Square corner & intermediate pedestals with classical urn finials
    ped_coords = [
        (55.12, 0.14), (55.12, 5.55), (55.12, 10.95), (55.12, 16.36),
        (51.85, 0.14), (51.85, 16.36),
    ]
    for pu, pv in ped_coords:
        add_box_uv(bm, pf, pu - 0.20, pv - 0.20, z_b0, pu + 0.20, pv + 0.20, z_r1 + 0.06, m_sand, 1.5)
        add_beveled_box_uv(bm, pf, pu - 0.23, pv - 0.23, z_r1 + 0.06, pu + 0.23, pv + 0.23, z_r1 + 0.14,
                           inset=0.02, mat_idx=m_sand, uv_tile=1.5)
        add_urn_finial(bm, pf, pu, pv, z_r1 + 0.14, m_sand, scale=0.62)

    # Turned balusters along East edge (skipping pedestals)
    v_bal = 0.56
    while v_bal < tv1 - 0.45:
        if all(abs(v_bal - pv) > 0.32 for _, pv in ped_coords[:4]):
            _add_turned_baluster(bm, pf, 55.12, v_bal, z_b1, z_r0, m_sand, helpers)
        v_bal += 0.42

    # Turned balusters along South edge
    u_bal = 52.26
    while u_bal < 54.78:
        _add_turned_baluster(bm, pf, u_bal, 0.14, z_b1, z_r0, m_sand, helpers)
        u_bal += 0.42

    # North terrace access stairs (v = 16.50 .. 17.90, u = 52.10 .. 54.82)
    for si, (d0, d1, sz_top) in enumerate([
        (0.00, 0.35, 0.20),
        (0.35, 0.70, 0.04),
        (0.70, 1.05, -0.12),
        (1.05, 1.40, -0.28),
    ]):
        add_box_uv(bm, pf, 52.10, tv1 + d0, -0.50, 54.82, tv1 + d1, sz_top - 0.04, m_plinth, 1.5)
        add_beveled_box_uv(bm, pf, 52.08, tv1 + d0, sz_top - 0.04, 54.84, tv1 + d1 + 0.02, sz_top,
                           inset=0.01, mat_idx=m_cobble, uv_tile=1.2)
    # Flanking cheek walls for terrace stairs
    for cu in (51.94, 54.98):
        add_box_uv(bm, pf, cu - 0.14, tv1, -0.50, cu + 0.14, tv1 + 1.42, 0.36, m_plinth, 1.5)
        add_beveled_box_uv(bm, pf, cu - 0.17, tv1 - 0.02, 0.36, cu + 0.17, tv1 + 1.45, 0.46,
                           inset=0.02, mat_idx=m_sand, uv_tile=1.5)


def _build_facade_articulation(bm, pf, z_f1, z_eave, mat_idx, helpers):
    """
    Continuous facade articulation on all exterior elevations (avoiding tower, courtyard
    staircase bay, main portal, and west courtyard Baroque bay):
      - Coursed sandstone plinth + beveled water-table cap
      - Continuous dentil stringcourse (gzyms kordonowy) at z_f1
      - Multi-stepped molded eaves cornice (gzyms koronujący) at z_eave
      - Subtle outer corner quoins
      - Vertical zinc downspouts (rury spustowe) with elbows, straps & splash shoes
    """
    add_corner_quoins = helpers["add_corner_quoins"]
    add_downspout = helpers["add_downspout"]

    m_sand = mat_idx["sandstone"]
    m_plinth = mat_idx["sandstone_plinth"]
    m_zinc = mat_idx["zinc_gutter"]

    # (axis, outer_face, s0, s1, out_sign, plinth_door_skips)
    facade_segments = [
        # South Garden Elevation (central west, central east, east wing south)
        ("u", 0.40, 9.72, 17.82, -1.0, ()),
        ("u", 0.22, 22.12, 40.30, -1.0, ((23.62, 25.98),)),            # skip F0-001
        ("u", 0.02, 40.25, 51.62, -1.0, ()),

        # North Courtyard Central Elevation (west & east of stair bay + main portal)
        ("u", 12.22, 10.42, 17.75, +1.0, ((11.44, 12.66), (14.62, 16.02))),  # skip F0-005, F0-004
        ("u", 12.02, 26.20, 40.36, +1.0, ()),

        # West Wing Elevations (outer west, south end west of tower, north gable end, courtyard sides)
        ("v", -0.04, 7.72, 34.94, -1.0, ()),
        ("u", 7.74, -0.04, 4.62, -1.0, ()),
        ("u", 34.92, -0.04, 10.52, +1.0, ()),
        ("v", 10.42, 12.20, 23.42, +1.0, ((13.76, 15.20),)),          # skip F0-006
        ("v", 10.50, 28.04, 34.94, +1.0, ()),

        # East Wing Elevations (outer east, north gable end, courtyard west)
        ("v", 51.60, 0.00, 35.14, +1.0, ()),
        ("u", 35.12, 40.28, 51.62, +1.0, ()),
        ("v", 40.32, 12.00, 35.14, -1.0, ((24.60, 27.14),)),          # skip F0-007
    ]

    for axis, outer_face, s0, s1, out_sign, skips in facade_segments:
        # On North Central East (u=26.20..40.36, v=12.02), align plinth & stringcourse to
        # v=12.11 so they cleanly enclose both the ground-floor slab (v=12.15) and F1 slab (v=12.10).
        is_north_ce = (axis == "u" and abs(outer_face - 12.02) < 0.02 and out_sign > 0)
        adj_face = 12.11 if is_north_ce else outer_face
        _add_plinth_segment(bm, pf, axis, adj_face, s0, s1, out_sign, m_plinth, m_sand, helpers, skips=skips)
        _add_dentil_stringcourse(bm, pf, axis, adj_face, s0, s1, out_sign, z_f1, m_sand, helpers)
        _add_eaves_cornice(bm, pf, axis, outer_face, s0, s1, out_sign, z_eave, m_sand, helpers)

    # Seal the tiny V4 masonry wall seam above F0-058 (u=26.90..27.60, z=2.70..3.35) left of main portal
    helpers["add_box_uv"](
        bm, pf, 26.85, 11.66, 2.68, 27.62, 11.83, z_f1 - 0.18, mat_idx["plaster_cream"], 3.0
    )

    # Subtle wrap-inward Pale-Sandstone Corner Quoins on the 6 outer palace corners (refined 0.018 m relief)
    for qu, qv, du_in, dv_in in [
        (-0.04,  7.74, +1.0, +1.0),
        (-0.04, 34.92, +1.0, -1.0),
        (10.50, 34.92, -1.0, -1.0),
        (40.32, 35.12, +1.0, -1.0),
        (51.60, 35.12, -1.0, -1.0),
        (51.60,  0.02, -1.0, +1.0),
    ]:
        _add_wrap_quoins(bm, pf, qu, qv, du_in, dv_in, 0.72, z_eave - 0.28, m_sand, helpers,
                         len_long=0.46, len_short=0.24, proj=0.018, step=0.38)

    # Vertical Zinc Downspouts (rury spustowe) with swan-neck elbows, wall straps & splash shoes
    downspouts = [
        (10.60, 12.40, +0.22, +0.22),   # Courtyard NW inner corner
        (40.12, 12.22, -0.22, +0.22),   # Courtyard NE inner corner
        (10.66, 34.70, +0.26,  0.00),   # West wing courtyard N corner
        (40.12, 34.88, -0.26,  0.00),   # East wing courtyard N corner
        (51.76, 12.40, +0.26,  0.00),   # East outer facade mid-south
        (51.76, 27.60, +0.26,  0.00),   # East outer facade mid-north
        (-0.20, 17.80, -0.26,  0.00),   # West outer facade mid
        (-0.20, 33.80, -0.26,  0.00),   # West outer facade north
        (17.64,  0.24,  0.00, -0.28),   # South garden facade W of Erker
        (22.32,  0.06,  0.00, -0.28),   # South garden facade E of Erker
        (40.14, -0.10,  0.00, -0.28),   # South garden facade central/east junction
    ]
    for du, dv, edu, edv in downspouts:
        add_downspout(bm, pf, du, dv, z_eave, m_zinc, elbow_du=edu, elbow_dv=edv)


def build_segment(bm, pf, plans, mat_idx, helpers):
    """Entry point called by scripts/08_model_palace_1to1.py."""
    levels = plans[0]["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])      # 0.35
    z_f1 = float(levels["z_floor_1"]["value"])     # 3.50
    z_eave = float(levels["z_eave"]["value"])      # 7.12

    _build_windows_and_steps(bm, pf, plans, mat_idx, helpers)
    _build_garden_erker(bm, pf, z_f1, z_eave, mat_idx, helpers)
    _build_south_portal_and_east_terrace(bm, pf, z_g, mat_idx, helpers)
    _build_facade_articulation(bm, pf, z_f1, z_eave, mat_idx, helpers)
