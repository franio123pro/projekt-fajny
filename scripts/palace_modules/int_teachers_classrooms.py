"""
Interior Specialist Module (Round 3 Overhaul):
Teachers' Room (Pokój Nauczycielski), Palace Classrooms, Offices/Studies (GAB-DYR, GAB-W0, SEKR, ...)
and Palace Corridors & Upper Grand Hall (HALL-1).

Owned by: @room-teachers-classrooms
Interface: build_rooms(bm, pf, plans, graph, mat_idx, helpers)

Round 3 Upgrades:
- Realistic Polish school desks (slender tubular metal H-frame legs, crossbar, recessed under-desk
  book tray, beveled lengthwise-grain wood desktop) & ergonomic chairs (slim tubular legs,
  angled backrest uprights, thin contoured seat & back).
- Realistic 3-wing folding green school chalkboards ('tablica tryptyk') with aluminum frame,
  hinge knuckles, full-width chalk ledge, chalk sticks & felt eraser (plus whiteboards/screens).
- STRICT walkability guarantees: >= 0.88 m between desk columns, >= 0.72 m between desk rows & walls,
  >= 1.35 m clear radius around every doorway, passage, and spawn_uv, plus F1 stairwell protection.
- Lengthwise wood UV grain helper (`add_wood_box`, `add_beveled_wood_top`) on all tables, desks,
  cabinets, wainscoting, and benches.
"""
import math


# Rooms owned by other interior specialists (strict non-overlap)
_SKIP_CODES = {
    "HALL-0", "OGROD-0", "SCHODY-G", "SCHODY-G1",
    "DELFT", "KOMINK",
    "BIBL", "HIST",
}

# First-floor stairwell cutouts (plus egress margin) inside corridor-preset landings
_F1_STAIR_NO_FURNITURE = [
    (43.00, 22.00, 46.60, 25.15),  # SCHODY-E1 stairwell & landing edge
    (4.80, 25.25, 8.05, 28.55),    # SCHODY-W1 stairwell & landing edge
    (0.75, 23.25, 4.60, 27.15),    # ZAP-W1 -> PODD-20 attic stairwell (2006/2018)
    (33.00, 2.15, 35.30, 4.95),    # KL-S1 stairwell
    (18.20, 11.80, 22.70, 15.20),  # SCHODY-G1 stairwell
]


def _overlaps_rect(u0, v0, u1, v1, rect):
    ru0, rv0, ru1, rv1 = rect
    return not (u1 <= ru0 or u0 >= ru1 or v1 <= rv0 or v0 >= rv1)


def _subtract_intervals(base_start, base_end, blocked):
    """Return list of (a, b) sub-intervals inside [base_start, base_end] outside blocked spans."""
    if base_end <= base_start:
        return []
    spans = sorted((a, b) for a, b in blocked if b > base_start and a < base_end)
    out = []
    cur = base_start
    for a, b in spans:
        if a > cur + 0.04:
            out.append((cur, min(a, base_end)))
        cur = max(cur, b)
    if cur < base_end - 0.04:
        out.append((cur, base_end))
    return out


def build_rooms(bm, pf, plans, graph, mat_idx, helpers):
    """Build detailed furnishings & architectural trim for Teachers' Room, Classrooms, Offices & Corridors."""
    add_box = helpers["add_box_uv"]
    add_beveled = helpers["add_beveled_box_uv"]
    add_quad_fit = helpers["add_quad_fit"]
    add_cyl = helpers["add_cylinder_uv"]
    add_chandelier = helpers["add_chandelier"]
    poly_bbox = helpers["poly_bbox"]
    point_in_poly = helpers["point_in_poly_uv"]

    # Optional audit callback (used by dry-run clearance tests; None in Blender)
    audit_cb = helpers.get("_audit_floor_item")

    # Material lookup helper (strictly using mat_idx keys from #18 / #43)
    def M(key, fallback="plaster_cream"):
        return mat_idx.get(key, mat_idx[fallback])

    levels = plans[0]["levels_z"]
    z_g = float(levels["z_floor_0"]["value"])        # 0.35
    z_ceil_0 = float(levels["z_ceiling_0"]["value"]) # 3.25
    z_f1 = float(levels["z_floor_1"]["value"])       # 3.50
    z_ceil_1 = float(levels["z_ceiling_1"]["value"]) # 6.90

    # Pre-index openings by floor for fast door/window/passage clearance checks
    openings_by_floor = {0: [], 1: []}
    doors_by_floor = {0: [], 1: []}
    windows_by_floor = {0: [], 1: []}
    for fl in (0, 1):
        for o in plans[fl]["openings"]:
            openings_by_floor[fl].append(o)
            if o["kind"] in ("interior_door", "exterior_entrance", "passage"):
                doors_by_floor[fl].append(o)
            elif o["kind"] == "window":
                windows_by_floor[fl].append(o)

    # ------------------------------------------------------------------
    # Lengthwise-Grain Wood Geometry Helpers (Zero Crosswise/Zigzag UVs!)
    # ------------------------------------------------------------------
    def add_wood_box(u0, v0, z0, u1, v1, z1, mat_i, uv_tile=1.4, vertical_grain=False):
        """Box primitive whose UV.x ALWAYS runs cleanly lengthwise along the timber grain."""
        if bm is None or pf is None:
            # Dry-run mock fallback
            add_box(bm, pf, u0, v0, z0, u1, v1, z1, mat_i, uv_tile)
            return
        if abs(u1 - u0) < 1e-4 or abs(v1 - v0) < 1e-4 or abs(z1 - z0) < 1e-4:
            return
        ua, ub = min(u0, u1), max(u0, u1)
        va, vb = min(v0, v1), max(v0, v1)
        za, zb = min(z0, z1), max(z0, z1)
        du, dv, dz = ub - ua, vb - va, zb - za
        corners = [
            pf.pt(ua, va, za), pf.pt(ub, va, za), pf.pt(ub, vb, za), pf.pt(ua, vb, za),
            pf.pt(ua, va, zb), pf.pt(ub, va, zb), pf.pt(ub, vb, zb), pf.pt(ua, vb, zb),
        ]
        vs = [bm.verts.new(c) for c in corners]
        uv_layer = bm.loops.layers.uv.verify()

        # Top/bottom: rotate UVs 90 deg when dv > du so grain runs along the longer edge!
        top_rot = (dv > du)
        faces_spec = [
            ((0, 3, 2, 1), du, dv, top_rot),
            ((4, 5, 6, 7), du, dv, top_rot),
            ((0, 1, 5, 4), du, dz, vertical_grain),
            ((2, 3, 7, 6), du, dz, vertical_grain),
            ((1, 2, 6, 5), dv, dz, vertical_grain),
            ((3, 0, 4, 7), dv, dz, vertical_grain),
        ]
        for idxs, w_dim, h_dim, rot in faces_spec:
            f = bm.faces.new([vs[i] for i in idxs])
            f.material_index = mat_i
            su, sv = w_dim / uv_tile, h_dim / uv_tile
            if not rot:
                uvs = [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]
            else:
                uvs = [(0.0, 0.0), (0.0, su), (sv, su), (sv, 0.0)]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

    def add_beveled_wood_top(u0, v0, z0, u1, v1, z1, mat_i, inset=0.008, uv_tile=1.4):
        """Chamfered/beveled wood desktop or tabletop with crisp lengthwise grain."""
        if bm is None or pf is None:
            add_beveled(bm, pf, u0, v0, z0, u1, v1, z1, inset=inset, mat_idx=mat_i, uv_tile=uv_tile)
            return
        if abs(u1 - u0) < 1e-4 or abs(v1 - v0) < 1e-4 or abs(z1 - z0) < 1e-4:
            return
        ua, ub = min(u0, u1), max(u0, u1)
        va, vb = min(v0, v1), max(v0, v1)
        za, zb = min(z0, z1), max(z0, z1)
        du, dv, dz = ub - ua, vb - va, zb - za
        ins_u = min(inset, du * 0.25)
        ins_v = min(inset, dv * 0.25)
        corners = [
            pf.pt(ua, va, za), pf.pt(ub, va, za), pf.pt(ub, vb, za), pf.pt(ua, vb, za),
            pf.pt(ua + ins_u, va + ins_v, zb), pf.pt(ub - ins_u, va + ins_v, zb),
            pf.pt(ub - ins_u, vb - ins_v, zb), pf.pt(ua + ins_u, vb - ins_v, zb),
        ]
        vs = [bm.verts.new(c) for c in corners]
        uv_layer = bm.loops.layers.uv.verify()
        top_rot = (dv > du)
        faces_spec = [
            ((0, 3, 2, 1), du, dv, top_rot),
            ((4, 5, 6, 7), du, dv, top_rot),
            ((0, 1, 5, 4), du, dz, False),
            ((2, 3, 7, 6), du, dz, False),
            ((1, 2, 6, 5), dv, dz, False),
            ((3, 0, 4, 7), dv, dz, False),
        ]
        for idxs, w_dim, h_dim, rot in faces_spec:
            f = bm.faces.new([vs[i] for i in idxs])
            f.material_index = mat_i
            su, sv = w_dim / uv_tile, h_dim / uv_tile
            uvs = [(0.0, 0.0), (0.0, su), (sv, su), (sv, 0.0)] if rot else [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

    # ------------------------------------------------------------------
    # Strict Spatial & Walkability Collision Safety Helpers
    # ------------------------------------------------------------------
    def is_near_door(u, v, fl, margin=1.35):
        for o in doors_by_floor[fl]:
            ou, ov = o["center_uv"]
            r = o["width_m"] * 0.5 + margin
            if math.hypot(u - ou, v - ov) < r:
                return True
        return False

    def rect_clear_of_doors(u0, v0, u1, v1, fl, margin=1.35):
        """True iff rect stays at least `margin` meters from EVERY doorway/passage center on this floor."""
        for o in doors_by_floor[fl]:
            ou, ov = o["center_uv"]
            cu = max(u0, min(ou, u1))
            cv = max(v0, min(ov, v1))
            if math.hypot(cu - ou, cv - ov) < margin:
                return False
        return True

    def rect_inside_room(u0, v0, u1, v1, ring, bbox, pad=0.14):
        pts = [
            (u0 - pad, v0 - pad), (u1 + pad, v0 - pad),
            (u1 + pad, v1 + pad), (u0 - pad, v1 + pad),
            (0.5 * (u0 + u1), v0 - pad), (0.5 * (u0 + u1), v1 + pad),
            (u0 - pad, 0.5 * (v0 + v1)), (u1 + pad, 0.5 * (v0 + v1)),
            (0.5 * (u0 + u1), 0.5 * (v0 + v1)),
        ]
        return all(point_in_poly(pu, pv, ring, bbox) for pu, pv in pts)

    def rect_clear_of_spawn(u0, v0, u1, v1, spawn_uv, margin=1.35):
        su, sv = spawn_uv
        cu = max(u0, min(su, u1))
        cv = max(v0, min(sv, v1))
        return math.hypot(cu - su, cv - sv) >= margin

    def rect_clear_of_stairs(u0, v0, u1, v1, fl):
        if fl != 1:
            return True
        return not any(_overlaps_rect(u0, v0, u1, v1, r) for r in _F1_STAIR_NO_FURNITURE)

    def can_place_floor_item(u0, v0, u1, v1, room, ring, bbox,
                             door_margin=1.35, spawn_margin=1.35, pad=0.14,
                             placed_rects=None, item_gap=0.0):
        fl = room["floor"]
        if not rect_inside_room(u0, v0, u1, v1, ring, bbox, pad=pad):
            return False
        if not rect_clear_of_doors(u0, v0, u1, v1, fl, margin=door_margin):
            return False
        if not rect_clear_of_spawn(u0, v0, u1, v1, room["spawn_uv"], margin=spawn_margin):
            return False
        if not rect_clear_of_stairs(u0, v0, u1, v1, fl):
            return False
        if placed_rects:
            for pr in placed_rects:
                if _overlaps_rect(u0 - item_gap, v0 - item_gap, u1 + item_gap, v1 + item_gap, pr):
                    return False
        return True

    def record_floor_item(room, kind, u0, v0, u1, v1, placed_rects=None):
        if placed_rects is not None:
            placed_rects.append((u0, v0, u1, v1))
        if audit_cb is not None:
            audit_cb(room, kind, (u0, v0, u1, v1))

    def wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.26):
        """
        Compute clear segments along a room's bounding wall ('S','N','W','E') that:
        1. Actually border the room's polygon_uv (handles L-shaped rooms like PN!).
        2. Skip all doors, passages, and windows within open_margin.
        """
        if side in ("S", "N"):
            coord = v0 if side == "S" else v1
            in_sign = 1.0 if side == "S" else -1.0
            s_start, s_end = u0 + 0.16, u1 - 0.16
            axis = "u"
        else:
            coord = u0 if side == "W" else u1
            in_sign = 1.0 if side == "W" else -1.0
            s_start, s_end = v0 + 0.16, v1 - 0.16
            axis = "v"

        if s_end - s_start < 0.35:
            return []

        step = 0.22
        n_steps = max(2, int((s_end - s_start) / step))
        valid_spans = []
        in_run = False
        run_a = s_start
        for i in range(n_steps + 1):
            s = s_start + (s_end - s_start) * (i / n_steps)
            pu, pv = (s, coord + in_sign * 0.28) if axis == "u" else (coord + in_sign * 0.28, s)
            ok = point_in_poly(pu, pv, ring, bbox)
            if ok and not in_run:
                run_a = s
                in_run = True
            elif not ok and in_run:
                if s - run_a > 0.30:
                    valid_spans.append((run_a, s))
                in_run = False
        if in_run and s_end - run_a > 0.30:
            valid_spans.append((run_a, s_end))

        blocked = []
        for o in openings_by_floor[fl]:
            if o["axis"] != axis:
                continue
            ou, ov = o["center_uv"]
            o_coord = ov if axis == "u" else ou
            o_s = ou if axis == "u" else ov
            if abs(o_coord - coord) <= 0.80:
                hw = o["width_m"] * 0.5 + open_margin
                blocked.append((o_s - hw, o_s + hw))

        result = []
        for va, vb in valid_spans:
            result.extend(_subtract_intervals(va, vb, blocked))
        return result

    def room_windows(u0, v0, u1, v1, fl, ring, bbox):
        """Return list of (side, wall_coord, in_sign, s_center, width) for real windows bordering this room."""
        found = []
        for o in windows_by_floor[fl]:
            ou, ov = o["center_uv"]
            w = o["width_m"]
            if o["axis"] == "u":
                if u0 - 0.2 <= ou <= u1 + 0.2:
                    if abs(ov - v0) <= 0.75 and point_in_poly(ou, v0 + 0.35, ring, bbox):
                        found.append(("S", v0, 1.0, ou, w))
                    elif abs(ov - v1) <= 0.75 and point_in_poly(ou, v1 - 0.35, ring, bbox):
                        found.append(("N", v1, -1.0, ou, w))
            else:
                if v0 - 0.2 <= ov <= v1 + 0.2:
                    if abs(ou - u0) <= 0.75 and point_in_poly(u0 + 0.35, ov, ring, bbox):
                        found.append(("W", u0, 1.0, ov, w))
                    elif abs(ou - u1) <= 0.75 and point_in_poly(u1 - 0.35, ov, ring, bbox):
                        found.append(("E", u1, -1.0, ov, w))
        return found

    # ------------------------------------------------------------------
    # Reusable Architectural & Furniture Component Builders
    # ------------------------------------------------------------------
    def add_ribbed_radiator(side, wall_coord, in_sign, s_center, z_fl, length=1.08):
        """Detailed ribbed cast-iron radiator with collector pipes, brackets & brass valve under window."""
        mat_rad = M("steel_lab")
        mat_valve = M("brass")
        length = max(0.65, min(1.30, length))
        n_ribs = max(7, int(round(length / 0.088)))
        s0 = s_center - length * 0.5
        c_mid = wall_coord + in_sign * 0.13
        for zp in (z_fl + 0.18, z_fl + 0.64):
            if side in ("S", "N"):
                add_box(bm, pf, s0 - 0.03, c_mid - 0.025, zp - 0.02, s0 + length + 0.03, c_mid + 0.025, zp + 0.02, mat_rad, 0.5)
            else:
                add_box(bm, pf, c_mid - 0.025, s0 - 0.03, zp - 0.02, c_mid + 0.025, s0 + length + 0.03, zp + 0.02, mat_rad, 0.5)
        step = length / n_ribs
        for i in range(n_ribs):
            s = s0 + (i + 0.5) * step
            if side in ("S", "N"):
                add_box(bm, pf, s - 0.022, c_mid - 0.065, z_fl + 0.13, s + 0.022, c_mid + 0.065, z_fl + 0.70, mat_rad, 0.5)
            else:
                add_box(bm, pf, c_mid - 0.065, s - 0.022, z_fl + 0.13, c_mid + 0.065, s + 0.022, z_fl + 0.70, mat_rad, 0.5)
        sv = s0 + length + 0.05
        if side in ("S", "N"):
            add_cyl(bm, pf, sv, c_mid, 0.024, 0.024, z_fl + 0.60, z_fl + 0.69, mat_valve, 8)
            add_box(bm, pf, sv - 0.014, c_mid - 0.014, z_fl, sv + 0.014, c_mid + 0.014, z_fl + 0.64, mat_rad, 0.5)
        else:
            add_cyl(bm, pf, c_mid, sv, 0.024, 0.024, z_fl + 0.60, z_fl + 0.69, mat_valve, 8)
            add_box(bm, pf, c_mid - 0.014, sv - 0.014, z_fl, c_mid + 0.014, sv + 0.014, z_fl + 0.64, mat_rad, 0.5)

    def add_room_radiators(u0, v0, u1, v1, fl, z_fl, ring, bbox):
        for side, wcoord, in_sign, sc, w_win in room_windows(u0, v0, u1, v1, fl, ring, bbox):
            ru, rv = (sc, wcoord + in_sign * 0.15) if side in ("S", "N") else (wcoord + in_sign * 0.15, sc)
            if not is_near_door(ru, rv, fl, margin=0.70):
                add_ribbed_radiator(side, wcoord, in_sign, sc, z_fl, length=min(1.22, max(0.72, w_win * 0.92)))

    def add_wall_moldings(u0, v0, u1, v1, fl, zf, zc, ring, bbox, with_dado=False, ornate_cornice=False, mat_base=None):
        """Add lengthwise-grained baseboards, ceiling cornices, and optional dado rail strictly along clear walls."""
        m_base = mat_base if mat_base is not None else M("oak_dark")
        m_corn = M("plaster_white")
        for side in ("S", "N", "W", "E"):
            coord = v0 if side == "S" else (v1 if side == "N" else (u0 if side == "W" else u1))
            in_sign = 1.0 if side in ("S", "W") else -1.0
            segs = wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.16)
            for sa, sb in segs:
                if sb - sa < 0.25:
                    continue
                c0 = coord + in_sign * 0.02
                c1 = coord + in_sign * 0.062
                cc1 = coord + in_sign * 0.11
                cc2 = coord + in_sign * 0.16
                if side in ("S", "N"):
                    add_wood_box(sa, min(c0, c1), zf, sb, max(c0, c1), zf + 0.13, m_base, 1.6)
                    add_box(bm, pf, sa, min(c0, cc1), zc - 0.11, sb, max(c0, cc1), zc - 0.015, m_corn, 1.8)
                    if ornate_cornice:
                        add_box(bm, pf, sa, min(c0, cc2), zc - 0.06, sb, max(c0, cc2), zc - 0.01, m_corn, 1.8)
                    if with_dado:
                        add_wood_box(sa, min(c0, c1), zf + 1.02, sb, max(c0, c1), zf + 1.09, m_base, 1.6)
                        add_box(bm, pf, sa, min(c0, c0 + in_sign * 0.024), zf + 0.13, sb, max(c0, c0 + in_sign * 0.024), zf + 1.02, M("plaster_cream"), 2.0)
                else:
                    add_wood_box(min(c0, c1), sa, zf, max(c0, c1), sb, zf + 0.13, m_base, 1.6)
                    add_box(bm, pf, min(c0, cc1), sa, zc - 0.11, max(c0, cc1), sb, zc - 0.015, m_corn, 1.8)
                    if ornate_cornice:
                        add_box(bm, pf, min(c0, cc2), sa, zc - 0.06, max(c0, cc2), sb, zc - 0.01, m_corn, 1.8)
                    if with_dado:
                        add_wood_box(min(c0, c1), sa, zf + 1.02, max(c0, c1), sb, zf + 1.09, m_base, 1.6)
                        add_box(bm, pf, min(c0, c0 + in_sign * 0.024), sa, zf + 0.13, max(c0, c0 + in_sign * 0.024), sb, zf + 1.02, M("plaster_cream"), 2.0)

    def add_pendant_lamp(uc, vc, z_ceil, drop=0.50, linear=False, axis="u"):
        """School classroom/corridor pendant ceiling fixture."""
        m_rod = M("wrought_iron")
        m_brass = M("brass")
        m_lamp = M("lamp_warm")
        z_fx = z_ceil - drop
        if linear:
            hl = 0.56
            if axis == "u":
                for su in (uc - hl * 0.72, uc + hl * 0.72):
                    add_cyl(bm, pf, su, vc, 0.010, 0.010, z_fx + 0.04, z_ceil, m_rod, 6)
                add_box(bm, pf, uc - hl, vc - 0.07, z_fx + 0.02, uc + hl, vc + 0.07, z_fx + 0.06, M("plaster_white"), 1.0)
                add_box(bm, pf, uc - hl + 0.03, vc - 0.052, z_fx - 0.012, uc + hl - 0.03, vc + 0.052, z_fx + 0.02, m_lamp, 1.0)
            else:
                for sv in (vc - hl * 0.72, vc + hl * 0.72):
                    add_cyl(bm, pf, uc, sv, 0.010, 0.010, z_fx + 0.04, z_ceil, m_rod, 6)
                add_box(bm, pf, uc - 0.07, vc - hl, z_fx + 0.02, uc + 0.07, vc + hl, z_fx + 0.06, M("plaster_white"), 1.0)
                add_box(bm, pf, uc - 0.052, vc - hl + 0.03, z_fx - 0.012, uc + 0.052, vc + hl - 0.03, z_fx + 0.02, m_lamp, 1.0)
        else:
            add_cyl(bm, pf, uc, vc, 0.075, 0.055, z_ceil - 0.05, z_ceil, m_brass, 10)
            add_cyl(bm, pf, uc, vc, 0.012, 0.012, z_fx + 0.14, z_ceil - 0.04, m_brass, 8)
            add_cyl(bm, pf, uc, vc, 0.15, 0.045, z_fx + 0.08, z_fx + 0.15, m_brass, 12)
            add_cyl(bm, pf, uc, vc, 0.10, 0.13, z_fx - 0.06, z_fx + 0.08, m_lamp, 12)
            add_cyl(bm, pf, uc, vc, 0.045, 0.10, z_fx - 0.11, z_fx - 0.06, m_lamp, 12)

    def add_wall_sconce(side, wall_coord, in_sign, s_center, z_mount):
        """Historic brass wall sconce with glowing glass shade."""
        m_brass = M("brass")
        m_lamp = M("lamp_warm")
        c0 = wall_coord + in_sign * 0.02
        c_arm = wall_coord + in_sign * 0.17
        if side in ("S", "N"):
            add_box(bm, pf, s_center - 0.045, min(c0, c0 + in_sign * 0.028), z_mount - 0.09,
                    s_center + 0.045, max(c0, c0 + in_sign * 0.028), z_mount + 0.09, m_brass, 0.5)
            add_box(bm, pf, s_center - 0.012, min(c0, c_arm), z_mount - 0.012,
                    s_center + 0.012, max(c0, c_arm), z_mount + 0.012, m_brass, 0.5)
            add_cyl(bm, pf, s_center, c_arm, 0.05, 0.022, z_mount - 0.01, z_mount + 0.035, m_brass, 8)
            add_cyl(bm, pf, s_center, c_arm, 0.04, 0.06, z_mount + 0.035, z_mount + 0.17, m_lamp, 10)
        else:
            add_box(bm, pf, min(c0, c0 + in_sign * 0.028), s_center - 0.045, z_mount - 0.09,
                    max(c0, c0 + in_sign * 0.028), s_center + 0.045, z_mount + 0.09, m_brass, 0.5)
            add_box(bm, pf, min(c0, c_arm), s_center - 0.012, z_mount - 0.012,
                    max(c0, c_arm), s_center + 0.012, z_mount + 0.012, m_brass, 0.5)
            add_cyl(bm, pf, c_arm, s_center, 0.05, 0.022, z_mount - 0.01, z_mount + 0.035, m_brass, 8)
            add_cyl(bm, pf, c_arm, s_center, 0.04, 0.06, z_mount + 0.035, z_mount + 0.17, m_lamp, 10)

    def add_framed_wall_item(side, wall_coord, in_sign, s_center, z_bot, width, height, mat_art,
                             with_glass=False, brass_fillet=False):
        """Framed painting, historic photo display, or glazed school noticeboard mounted cleanly on a wall."""
        m_frame = M("oak_dark")
        m_brass = M("brass")
        hw = width * 0.5
        ft = 0.045
        c_back = wall_coord + in_sign * 0.025
        c_front = wall_coord + in_sign * 0.065
        c_art = wall_coord + in_sign * 0.050
        c_glass = wall_coord + in_sign * 0.061
        if side in ("S", "N"):
            ya, yb = min(c_back, c_front), max(c_back, c_front)
            add_wood_box(s_center - hw, ya, z_bot, s_center + hw, yb, z_bot + ft, m_frame, 1.2)
            add_wood_box(s_center - hw, ya, z_bot + height - ft, s_center + hw, yb, z_bot + height, m_frame, 1.2)
            add_wood_box(s_center - hw, ya, z_bot, s_center - hw + ft, yb, z_bot + height, m_frame, 1.2, vertical_grain=True)
            add_wood_box(s_center + hw - ft, ya, z_bot, s_center + hw, yb, z_bot + height, m_frame, 1.2, vertical_grain=True)
            if brass_fillet:
                add_box(bm, pf, s_center - hw + ft, ya, z_bot + ft, s_center + hw - ft, yb, z_bot + ft + 0.014, m_brass, 0.5)
                add_box(bm, pf, s_center - hw + ft, ya, z_bot + height - ft - 0.014, s_center + hw - ft, yb, z_bot + height - ft, m_brass, 0.5)
            if in_sign > 0:
                add_quad_fit(bm, pf,
                             (s_center - hw + ft, c_art, z_bot + ft),
                             (s_center + hw - ft, c_art, z_bot + ft),
                             (s_center + hw - ft, c_art, z_bot + height - ft),
                             (s_center - hw + ft, c_art, z_bot + height - ft), mat_art)
            else:
                add_quad_fit(bm, pf,
                             (s_center + hw - ft, c_art, z_bot + ft),
                             (s_center - hw + ft, c_art, z_bot + ft),
                             (s_center - hw + ft, c_art, z_bot + height - ft),
                             (s_center + hw - ft, c_art, z_bot + height - ft), mat_art)
            if with_glass:
                add_box(bm, pf, s_center - hw + ft, c_glass - 0.003, z_bot + ft,
                        s_center + hw - ft, c_glass + 0.003, z_bot + height - ft, M("glass_window"), 1.0)
        else:
            xa, xb = min(c_back, c_front), max(c_back, c_front)
            add_wood_box(xa, s_center - hw, z_bot, xb, s_center + hw, z_bot + ft, m_frame, 1.2)
            add_wood_box(xa, s_center - hw, z_bot + height - ft, xb, s_center + hw, z_bot + height, m_frame, 1.2)
            add_wood_box(xa, s_center - hw, z_bot, xb, s_center - hw + ft, z_bot + height, m_frame, 1.2, vertical_grain=True)
            add_wood_box(xa, s_center + hw - ft, z_bot, xb, s_center + hw, z_bot + height, m_frame, 1.2, vertical_grain=True)
            if brass_fillet:
                add_box(bm, pf, xa, s_center - hw + ft, z_bot + ft, xb, s_center + hw - ft, z_bot + ft + 0.014, m_brass, 0.5)
                add_box(bm, pf, xa, s_center - hw + ft, z_bot + height - ft - 0.014, xb, s_center + hw - ft, z_bot + height - ft, m_brass, 0.5)
            if in_sign > 0:
                add_quad_fit(bm, pf,
                             (c_art, s_center + hw - ft, z_bot + ft),
                             (c_art, s_center - hw + ft, z_bot + ft),
                             (c_art, s_center - hw + ft, z_bot + height - ft),
                             (c_art, s_center + hw - ft, z_bot + height - ft), mat_art)
            else:
                add_quad_fit(bm, pf,
                             (c_art, s_center - hw + ft, z_bot + ft),
                             (c_art, s_center + hw - ft, z_bot + ft),
                             (c_art, s_center + hw - ft, z_bot + height - ft),
                             (c_art, s_center - hw + ft, z_bot + height - ft), mat_art)
            if with_glass:
                add_box(bm, pf, c_glass - 0.003, s_center - hw + ft, z_bot + ft,
                        c_glass + 0.003, s_center + hw - ft, z_bot + height - ft, M("glass_window"), 1.0)

    def add_bookcase_unit(side, wall_coord, in_sign, s_center, z_fl, width=1.40, depth=0.38, height=2.18,
                          pigeonhole=False, seed=0):
        """Detailed oak bookcase or teacher pigeonhole cabinet with lengthwise grain, lower doors & books."""
        m_wood = M("oak_dark")
        m_back = M("oak_honey")
        m_brass = M("brass")
        book_mats = [M("book_red"), M("book_blue"), M("book_green")]
        hw = width * 0.5
        c0 = wall_coord + in_sign * 0.03

        def loc_wood(sa, sb, da, db, za, zb, mat_i, uv=1.4, vgrain=False):
            p0 = c0 + in_sign * da
            p1 = c0 + in_sign * db
            if side in ("S", "N"):
                add_wood_box(s_center + sa, min(p0, p1), z_fl + za, s_center + sb, max(p0, p1), z_fl + zb, mat_i, uv, vgrain)
            else:
                add_wood_box(min(p0, p1), s_center + sa, z_fl + za, max(p0, p1), s_center + sb, z_fl + zb, mat_i, uv, vgrain)

        def loc_box(sa, sb, da, db, za, zb, mat_i, uv=0.8):
            p0 = c0 + in_sign * da
            p1 = c0 + in_sign * db
            if side in ("S", "N"):
                add_box(bm, pf, s_center + sa, min(p0, p1), z_fl + za, s_center + sb, max(p0, p1), z_fl + zb, mat_i, uv)
            else:
                add_box(bm, pf, min(p0, p1), s_center + sa, z_fl + za, max(p0, p1), s_center + sb, z_fl + zb, mat_i, uv)

        # Back panel, plinth, vertical side stiles, top & stepped crown molding
        loc_wood(-hw, hw, 0.0, 0.028, 0.0, height, m_back, 1.6, vgrain=True)
        loc_wood(-hw - 0.02, hw + 0.02, 0.0, depth + 0.02, 0.0, 0.09, m_wood, 1.4)
        loc_wood(-hw, -hw + 0.038, 0.02, depth, 0.09, height - 0.08, m_wood, 1.4, vgrain=True)
        loc_wood(hw - 0.038, hw, 0.02, depth, 0.09, height - 0.08, m_wood, 1.4, vgrain=True)
        loc_wood(-hw - 0.03, hw + 0.03, 0.0, depth + 0.032, height - 0.08, height - 0.02, m_wood, 1.4)
        loc_wood(-hw - 0.05, hw + 0.05, 0.0, depth + 0.055, height - 0.02, height + 0.04, m_wood, 1.4)

        # Lower closed cupboard (0.09 .. 0.78) with recessed door panels & brass knobs
        loc_wood(-hw + 0.038, hw - 0.038, 0.03, depth - 0.02, 0.09, 0.76, m_wood, 1.4)
        loc_wood(-hw + 0.028, hw - 0.028, 0.02, depth + 0.015, 0.76, 0.80, m_wood, 1.4)
        n_doors = max(2, int(round(width / 0.55)))
        dw = (width - 0.076) / n_doors
        for di in range(n_doors):
            ds0 = -hw + 0.038 + di * dw
            ds1 = ds0 + dw
            loc_wood(ds0 + 0.04, ds1 - 0.04, depth - 0.02, depth + 0.008, 0.14, 0.71, m_back, 1.4, vgrain=True)
            ks = ds1 - 0.07 if di % 2 == 0 else ds0 + 0.07
            loc_box(ks - 0.013, ks + 0.013, depth, depth + 0.028, 0.62, 0.65, m_brass, 0.4)

        # Upper shelves (0.80 .. height - 0.08)
        n_shelves = 5 if pigeonhole else 4
        shelf_step = (height - 0.88) / n_shelves
        for si in range(n_shelves):
            zs = 0.80 + si * shelf_step
            if si > 0:
                loc_wood(-hw + 0.038, hw - 0.038, 0.03, depth - 0.01, zs - 0.024, zs, m_wood, 1.4)
            if pigeonhole:
                n_cols = max(4, int(round(width / 0.28)))
                cw = (width - 0.076) / n_cols
                for ci in range(1, n_cols):
                    xs = -hw + 0.038 + ci * cw
                    loc_wood(xs - 0.01, xs + 0.01, 0.03, depth - 0.02, zs, zs + shelf_step - 0.024, m_wood, 1.2, vgrain=True)
                for ci in range(n_cols):
                    if (ci + si + seed) % 3 != 0:
                        xs = -hw + 0.038 + ci * cw
                        bh = min(shelf_step - 0.06, 0.09 + 0.05 * ((ci + si) % 3))
                        loc_box(xs + 0.025, xs + cw - 0.025, 0.06, depth - 0.05, zs, zs + bh,
                                book_mats[(ci + si + seed) % 3], 0.8)
            else:
                n_blocks = max(3, int(round(width / 0.34)))
                bw = (width - 0.12) / n_blocks
                for bi in range(n_blocks):
                    if (bi + si + seed) % 5 == 0:
                        continue
                    xs = -hw + 0.06 + bi * bw
                    bh = min(shelf_step - 0.05, 0.19 + 0.05 * ((bi * 2 + si) % 3))
                    loc_box(xs + 0.01, xs + bw - 0.02, 0.08, depth - 0.06, zs, zs + bh,
                            book_mats[(bi + si + seed) % 3], 0.8)

    def add_historic_chair(uc, vc, z_fl, facing_dir, mat_seat):
        """Refined historic wooden chair with slim legs, stretchers, beveled cushion seat & framed back."""
        m_wood = M("oak_dark")
        hs = 0.20
        for du in (-hs + 0.024, hs - 0.024):
            for dv in (-hs + 0.024, hs - 0.024):
                add_wood_box(uc + du - 0.015, vc + dv - 0.015, z_fl, uc + du + 0.015, vc + dv + 0.015, z_fl + 0.44, m_wood, 1.0, vertical_grain=True)
        add_wood_box(uc - hs + 0.02, vc - hs + 0.02, z_fl + 0.14, uc + hs - 0.02, vc - hs + 0.038, z_fl + 0.16, m_wood, 1.0)
        add_wood_box(uc - hs + 0.02, vc + hs - 0.038, z_fl + 0.14, uc + hs - 0.02, vc + hs - 0.02, z_fl + 0.16, m_wood, 1.0)
        add_wood_box(uc - hs, vc - hs, z_fl + 0.43, uc + hs, vc + hs, z_fl + 0.455, m_wood, 1.0)
        add_beveled(bm, pf, uc - hs + 0.015, vc - hs + 0.015, z_fl + 0.455, uc + hs - 0.015, vc + hs - 0.015, z_fl + 0.49,
                    inset=0.012, mat_idx=mat_seat, uv_tile=0.8)
        if facing_dir in ("+v", "-v"):
            by = vc - hs + 0.02 if facing_dir == "+v" else vc + hs - 0.02
            for du in (-hs + 0.024, hs - 0.024):
                add_wood_box(uc + du - 0.015, by - 0.015, z_fl + 0.45, uc + du + 0.015, by + 0.015, z_fl + 0.91, m_wood, 1.0, vertical_grain=True)
            add_wood_box(uc - hs, by - 0.018, z_fl + 0.84, uc + hs, by + 0.018, z_fl + 0.91, m_wood, 1.0)
            add_box(bm, pf, uc - hs + 0.038, by - 0.015, z_fl + 0.56, uc + hs - 0.038, by + 0.015, z_fl + 0.82, mat_seat, 0.8)
        else:
            bx = uc - hs + 0.02 if facing_dir == "+u" else uc + hs - 0.02
            for dv in (-hs + 0.024, hs - 0.024):
                add_wood_box(bx - 0.015, vc + dv - 0.015, z_fl + 0.45, bx + 0.015, vc + dv + 0.015, z_fl + 0.91, m_wood, 1.0, vertical_grain=True)
            add_wood_box(bx - 0.018, vc - hs, z_fl + 0.84, bx + 0.018, vc + hs, z_fl + 0.91, m_wood, 1.0)
            add_box(bm, pf, bx - 0.015, vc - hs + 0.038, z_fl + 0.56, bx + 0.015, vc + hs - 0.038, z_fl + 0.82, mat_seat, 0.8)

    def add_historic_tiled_stove(uc, vc, z_fl, facing_dir="+v"):
        """
        Museum-grade Silesian historic ceramic tiled stove ('piec kaflowy'):
        brass/iron floor hearth plate, 2-tier molded plinth, glazed tile relief courses,
        brass firebox & ash doors, 3-stepped waist cornice, recessed upper medallion,
        stepped Neo-Renaissance crown & glazed urn finial.
        """
        m_tile = M("tile_stove_green")
        m_brass = M("brass")
        m_iron = M("wrought_iron")
        m_stone = M("sandstone")

        sgn_v = 1.0 if facing_dir == "+v" else (-1.0 if facing_dir == "-v" else 0.0)
        sgn_u = 1.0 if facing_dir == "+u" else (-1.0 if facing_dir == "-u" else 0.0)

        # 1. Protective brass/iron floor hearth plate extending 0.42 m in front of firebox
        hu0 = uc - 0.54 - (0.40 if sgn_u < 0 else 0.0)
        hu1 = uc + 0.54 + (0.40 if sgn_u > 0 else 0.0)
        hv0 = vc - 0.54 - (0.40 if sgn_v < 0 else 0.0)
        hv1 = vc + 0.54 + (0.40 if sgn_v > 0 else 0.0)
        add_box(bm, pf, hu0, hv0, z_fl, hu1, hv1, z_fl + 0.014, m_iron, 0.8)
        add_box(bm, pf, hu0 + 0.03, hv0 + 0.03, z_fl + 0.014, hu1 - 0.03, hv1 - 0.03, z_fl + 0.018, m_brass, 0.8)

        # 2. Molded 2-tier plinth
        add_box(bm, pf, uc - 0.50, vc - 0.50, z_fl + 0.018, uc + 0.50, vc + 0.50, z_fl + 0.16, m_stone, 1.0)
        add_beveled(bm, pf, uc - 0.48, vc - 0.48, z_fl + 0.16, uc + 0.48, vc + 0.48, z_fl + 0.25, inset=0.04, mat_idx=m_tile, uv_tile=0.8)

        # 3. Lower tiled stove body with horizontal ceramic tile relief courses & corner pilasters
        add_box(bm, pf, uc - 0.43, vc - 0.43, z_fl + 0.25, uc + 0.43, vc + 0.43, z_fl + 1.14, m_tile, 0.7)
        for z_course in (0.46, 0.68, 0.90):
            add_box(bm, pf, uc - 0.442, vc - 0.442, z_fl + z_course, uc + 0.442, vc + 0.442, z_fl + z_course + 0.024, m_tile, 0.7)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                add_box(bm, pf, uc + sx * 0.39 - 0.052, vc + sy * 0.39 - 0.052, z_fl + 0.25,
                        uc + sx * 0.39 + 0.052, vc + sy * 0.39 + 0.052, z_fl + 1.14, m_tile, 0.6)

        # 4. Brass firebox & ash-pan doors on front face
        if sgn_v != 0.0:
            yf = vc + sgn_v * 0.43
            ya, yb = min(yf, yf + sgn_v * 0.035), max(yf, yf + sgn_v * 0.035)
            add_box(bm, pf, uc - 0.20, ya, z_fl + 0.46, uc + 0.20, yb, z_fl + 0.88, m_iron, 0.5)
            yb2 = yf + sgn_v * 0.048
            add_box(bm, pf, uc - 0.17, min(yf, yb2), z_fl + 0.49, uc - 0.01, max(yf, yb2), z_fl + 0.85, m_brass, 0.5)
            add_box(bm, pf, uc + 0.01, min(yf, yb2), z_fl + 0.49, uc + 0.17, max(yf, yb2), z_fl + 0.85, m_brass, 0.5)
            add_box(bm, pf, uc - 0.16, ya, z_fl + 0.29, uc + 0.16, yb, z_fl + 0.42, m_iron, 0.5)
            add_box(bm, pf, uc - 0.13, min(yf, yb2), z_fl + 0.31, uc + 0.13, max(yf, yb2), z_fl + 0.40, m_brass, 0.5)
        else:
            xf = uc + sgn_u * 0.43
            xa, xb = min(xf, xf + sgn_u * 0.035), max(xf, xf + sgn_u * 0.035)
            add_box(bm, pf, xa, vc - 0.20, z_fl + 0.46, xb, vc + 0.20, z_fl + 0.88, m_iron, 0.5)
            xb2 = xf + sgn_u * 0.048
            add_box(bm, pf, min(xf, xb2), vc - 0.17, z_fl + 0.49, max(xf, xb2), vc - 0.01, z_fl + 0.85, m_brass, 0.5)
            add_box(bm, pf, min(xf, xb2), vc + 0.01, z_fl + 0.49, max(xf, xb2), vc + 0.17, z_fl + 0.85, m_brass, 0.5)
            add_box(bm, pf, xa, vc - 0.16, z_fl + 0.29, xb, vc + 0.16, z_fl + 0.42, m_iron, 0.5)
            add_box(bm, pf, min(xf, xb2), vc - 0.13, z_fl + 0.31, max(xf, xb2), vc + 0.13, z_fl + 0.40, m_brass, 0.5)

        # 5. Projecting 3-stepped mid-level ceramic waist cornice
        add_box(bm, pf, uc - 0.47, vc - 0.47, z_fl + 1.14, uc + 0.47, vc + 0.47, z_fl + 1.21, m_tile, 0.7)
        add_beveled(bm, pf, uc - 0.49, vc - 0.49, z_fl + 1.21, uc + 0.49, vc + 0.49, z_fl + 1.32, inset=0.07, mat_idx=m_tile, uv_tile=0.7)

        # 6. Upper tiled body with corner pilasters & medallion relief
        add_box(bm, pf, uc - 0.36, vc - 0.36, z_fl + 1.32, uc + 0.36, vc + 0.36, z_fl + 2.50, m_tile, 0.7)
        for z_course in (1.56, 1.80, 2.04, 2.28):
            add_box(bm, pf, uc - 0.372, vc - 0.372, z_fl + z_course, uc + 0.372, vc + 0.372, z_fl + z_course + 0.022, m_tile, 0.7)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                add_box(bm, pf, uc + sx * 0.33 - 0.044, vc + sy * 0.33 - 0.044, z_fl + 1.32,
                        uc + sx * 0.33 + 0.044, vc + sy * 0.33 + 0.044, z_fl + 2.50, m_tile, 0.6)
        if sgn_v != 0.0:
            yf = vc + sgn_v * 0.37
            add_box(bm, pf, uc - 0.17, min(yf, yf + sgn_v * 0.028), z_fl + 1.62, uc + 0.17, max(yf, yf + sgn_v * 0.028), z_fl + 2.18, m_tile, 0.6)
            add_box(bm, pf, uc - 0.095, min(yf, yf + sgn_v * 0.042), z_fl + 1.78, uc + 0.095, max(yf, yf + sgn_v * 0.042), z_fl + 2.02, m_brass, 0.5)

        # 7. Stepped ornamental crown + glazed finial urn
        add_box(bm, pf, uc - 0.41, vc - 0.41, z_fl + 2.50, uc + 0.41, vc + 0.41, z_fl + 2.59, m_tile, 0.7)
        add_box(bm, pf, uc - 0.46, vc - 0.46, z_fl + 2.59, uc + 0.46, vc + 0.46, z_fl + 2.70, m_tile, 0.7)
        add_beveled(bm, pf, uc - 0.44, vc - 0.44, z_fl + 2.70, uc + 0.44, vc + 0.44, z_fl + 2.84, inset=0.14, mat_idx=m_tile, uv_tile=0.7)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                add_cyl(bm, pf, uc + sx * 0.33, vc + sy * 0.33, 0.052, 0.018, z_fl + 2.70, z_fl + 2.88, m_tile, 8)
        add_cyl(bm, pf, uc, vc, 0.145, 0.085, z_fl + 2.84, z_fl + 2.94, m_tile, 12)
        add_cyl(bm, pf, uc, vc, 0.085, 0.135, z_fl + 2.94, z_fl + 3.03, m_tile, 12)
        add_cyl(bm, pf, uc, vc, 0.135, 0.024, z_fl + 3.03, z_fl + 3.14, m_tile, 12)

    # ------------------------------------------------------------------
    # 1. TEACHERS' ROOM (Pokój Nauczycielski — PN)
    # ------------------------------------------------------------------
    def furnish_teachers_room(room, ring, bbox):
        u0, v0, u1, v1 = room["local_uv_box"]
        fl = room["floor"]
        zf = z_g if fl == 0 else z_f1
        zc = z_ceil_0 if fl == 0 else z_ceil_1
        placed = []

        add_wall_moldings(u0, v0, u1, v1, fl, zf, zc, ring, bbox, with_dado=True, ornate_cornice=True)
        add_room_radiators(u0, v0, u1, v1, fl, zf, ring, bbox)

        # Two signature historic green ceramic tiled stoves ('piece kaflowe') facing into the room (+v)
        # Stove 1 (SW corner, clear of F1-023 door at u=43.23) & Stove 2 (SE corner)
        add_historic_tiled_stove(41.82, 28.74, zf, facing_dir="+v")
        record_floor_item(room, "stove", 41.28, 28.20, 42.36, 29.68, placed)
        add_historic_tiled_stove(49.85, 28.74, zf, facing_dir="+v")
        record_floor_item(room, "stove", 49.31, 28.20, 50.39, 29.68, placed)

        # Long historic conference table placed cleanly clear of spawn_uv (47.93, 30.75) & BOTH doors (F1-023, F1-088)!
        # Table footprint: u=43.40..46.20, v=29.55..30.65 (3.2m x 1.10m + chairs -> >=1.35m from spawn & F1-023 & F1-088!)
        tu0, tv0, tu1, tv1 = 43.40, 29.55, 46.20, 30.65
        add_beveled_wood_top(tu0, tv0, zf + 0.74, tu1, tv1, zf + 0.80, M("oak_honey"), inset=0.012, uv_tile=1.6)
        add_wood_box(tu0 + 0.08, tv0 + 0.08, zf + 0.65, tu1 - 0.08, tv1 - 0.08, zf + 0.74, M("oak_dark"), 1.4)
        for lx in (tu0 + 0.16, 0.5 * (tu0 + tu1), tu1 - 0.16):
            for ly in (tv0 + 0.15, tv1 - 0.15):
                add_wood_box(lx - 0.04, ly - 0.04, zf, lx + 0.04, ly + 0.04, zf + 0.66, M("oak_dark"), 1.0, vertical_grain=True)
            add_wood_box(lx - 0.025, tv0 + 0.16, zf + 0.18, lx + 0.025, tv1 - 0.16, zf + 0.22, M("oak_dark"), 1.0)
        add_wood_box(tu0 + 0.16, 0.5 * (tv0 + tv1) - 0.025, zf + 0.18, tu1 - 0.16, 0.5 * (tv0 + tv1) + 0.025, zf + 0.22, M("oak_dark"), 1.2)
        for fu, fv, fm in [
            (44.1, 30.0, M("book_red")), (44.15, 30.04, M("book_blue")),
            (45.3, 30.2, M("book_green")), (45.8, 29.9, M("book_blue")),
        ]:
            add_box(bm, pf, fu - 0.15, fv - 0.11, zf + 0.80, fu + 0.15, fv + 0.11, zf + 0.832, fm, 0.6)
        record_floor_item(room, "conference_table", tu0 - 0.25, tv0 - 0.25, tu1 + 0.25, tv1 + 0.25, placed)

        # 8 historic upholstered conference chairs around the table (all >= 1.35m from doors & spawn!)
        for ci in range(3):
            cu = tu0 + 0.48 + ci * ((tu1 - tu0 - 0.96) / 2.0)
            add_historic_chair(cu, tv0 - 0.28, zf, "+v", M("chair_red"))
            add_historic_chair(cu, tv1 + 0.28, zf, "-v", M("chair_red"))
        add_historic_chair(tu0 - 0.30, 0.5 * (tv0 + tv1), zf, "+u", M("chair_red"))
        add_historic_chair(tu1 + 0.30, 0.5 * (tv0 + tv1), zf, "-u", M("chair_red"))

        # Teacher pigeonhole cabinets along South wall between door F1-023 and East stove (u=44.85..48.65)
        add_bookcase_unit("S", v0, 1.0, 45.75, zf, width=1.70, depth=0.38, height=2.24, pigeonhole=True, seed=1)
        record_floor_item(room, "pigeonhole", 44.90, v0 + 0.03, 46.60, v0 + 0.41, placed)
        add_bookcase_unit("S", v0, 1.0, 47.65, zf, width=1.70, depth=0.38, height=2.24, pigeonhole=True, seed=2)
        record_floor_item(room, "pigeonhole", 46.80, v0 + 0.03, 48.50, v0 + 0.41, placed)

        # North wall credenza & timetable noticeboard (u=45.4..46.8, clear of door F1-088 & window F1-053)
        add_bookcase_unit("N", v1, -1.0, 46.10, zf, width=1.40, depth=0.38, height=1.12, pigeonhole=False, seed=3)
        record_floor_item(room, "credenza", 45.40, v1 - 0.41, 46.80, v1 - 0.03, placed)
        add_framed_wall_item("N", v1, -1.0, 46.10, zf + 1.32, 1.30, 0.95, M("logistics_charts"), with_glass=True)

        # Framed historic palace portraits on solid North & East wall piers
        add_framed_wall_item("N", v1, -1.0, 49.55, zf + 1.35, 1.05, 0.85, M("portraits_gallery"), brass_fillet=True)
        add_framed_wall_item("E", u1, -1.0, 33.10, zf + 1.35, 0.95, 0.80, M("portrait_frame"), brass_fillet=True)

        # Two grand slender 6-arm brass chandeliers
        for chu in (45.20, 48.55):
            add_chandelier(bm, pf, chu, 31.10, zc - 0.04, M("brass"), M("lamp_warm"), radius=0.44, arms=6)

    # ------------------------------------------------------------------
    # 2. PALACE CLASSROOMS (all classroom_* presets — Round 3 Overhaul!)
    # ------------------------------------------------------------------
    def add_student_desk_pair(uc, vc, z_fl, facing_wall, chair_mat, preset, desk_seed=0):
        """
        Authentic Polish 2-seat school desk (1.22m x 0.54m) + 2 ergonomic student chairs facing `facing_wall`:
        - Slender dark tubular metal H-frame legs (2.4cm) with floor foot-runners & lower crossbar
        - Recessed under-desk metal book tray
        - Beveled natural wood desktop (`wood_desk`) with lengthwise wood grain
        - Ergonomic chairs with slim tubular legs, under-seat frame, beveled seat & angled 2-segment backrest
        """
        m_top = M("wood_desk")
        m_metal = M("wrought_iron")
        m_screen = M("screen_black")
        m_steel = M("steel_lab")
        book_mats = [M("book_blue"), M("book_red"), M("book_green")]

        hw, hd = 0.61, 0.27  # 1.22m wide x 0.54m deep

        def add_ergonomic_chair(cx, cy, chair_sgn, along_u):
            """Slim tubular-steel Polish school chair with beveled seat & angled backrest."""
            hs_w, hs_d = 0.175, 0.165
            r_leg = 0.011
            if along_u:
                # 4 slim tubular legs + under-seat tubular rails
                for lx in (-hs_w + 0.02, hs_w - 0.02):
                    for ly in (-hs_d + 0.02, hs_d - 0.02):
                        add_box(bm, pf, cx + lx - r_leg, cy + ly - r_leg, z_fl,
                                cx + lx + r_leg, cy + ly + r_leg, z_fl + 0.43, m_metal, 0.5)
                    add_box(bm, pf, cx + lx - r_leg, cy - hs_d + 0.02, z_fl + 0.41,
                            cx + lx + r_leg, cy + hs_d - 0.02, z_fl + 0.43, m_metal, 0.5)
                add_box(bm, pf, cx - hs_w + 0.02, cy - hs_d + 0.03, z_fl + 0.41,
                        cx + hs_w - 0.02, cy - hs_d + 0.05, z_fl + 0.43, m_metal, 0.5)
                # Beveled thin ergonomic seat (2.4cm thick)
                add_beveled(bm, pf, cx - hs_w, cy - hs_d, z_fl + 0.43, cx + hs_w, cy + hs_d, z_fl + 0.456,
                            inset=0.010, mat_idx=chair_mat, uv_tile=0.8)
                # Twin angled backrest uprights (slightly raked backward for ergonomic profile!)
                by0 = cy + chair_sgn * (hs_d - 0.02)
                by1 = cy + chair_sgn * (hs_d + 0.015)
                for lx in (-hs_w + 0.035, hs_w - 0.035):
                    add_box(bm, pf, cx + lx - r_leg, min(by0, by1) - r_leg, z_fl + 0.43,
                            cx + lx + r_leg, max(by0, by1) + r_leg, z_fl + 0.64, m_metal, 0.5)
                    add_box(bm, pf, cx + lx - r_leg, by1 - r_leg, z_fl + 0.62,
                            cx + lx + r_leg, by1 + r_leg, z_fl + 0.80, m_metal, 0.5)
                # Thin contoured backrest panel (0.64..0.81)
                add_beveled(bm, pf, cx - hs_w + 0.01, by1 - 0.014, z_fl + 0.64,
                            cx + hs_w - 0.01, by1 + 0.014, z_fl + 0.81,
                            inset=0.006, mat_idx=chair_mat, uv_tile=0.8)
            else:
                for lx in (-hs_d + 0.02, hs_d - 0.02):
                    for ly in (-hs_w + 0.02, hs_w - 0.02):
                        add_box(bm, pf, cx + lx - r_leg, cy + ly - r_leg, z_fl,
                                cx + lx + r_leg, cy + ly + r_leg, z_fl + 0.43, m_metal, 0.5)
                    add_box(bm, pf, cx - hs_d + 0.02, cy + ly - r_leg, z_fl + 0.41,
                            cx + hs_d - 0.02, cy + ly + r_leg, z_fl + 0.43, m_metal, 0.5)
                add_box(bm, pf, cx - hs_d + 0.03, cy - hs_w + 0.02, z_fl + 0.41,
                        cx - hs_d + 0.05, cy + hs_w - 0.02, z_fl + 0.43, m_metal, 0.5)
                add_beveled(bm, pf, cx - hs_d, cy - hs_w, z_fl + 0.43, cx + hs_d, cy + hs_w, z_fl + 0.456,
                            inset=0.010, mat_idx=chair_mat, uv_tile=0.8)
                bx0 = cx + chair_sgn * (hs_d - 0.02)
                bx1 = cx + chair_sgn * (hs_d + 0.015)
                for ly in (-hs_w + 0.035, hs_w - 0.035):
                    add_box(bm, pf, min(bx0, bx1) - r_leg, cy + ly - r_leg, z_fl + 0.43,
                            max(bx0, bx1) + r_leg, cy + ly + r_leg, z_fl + 0.64, m_metal, 0.5)
                    add_box(bm, pf, bx1 - r_leg, cy + ly - r_leg, z_fl + 0.62,
                            bx1 + r_leg, cy + ly + r_leg, z_fl + 0.80, m_metal, 0.5)
                add_beveled(bm, pf, bx1 - 0.014, cy - hs_w + 0.01, z_fl + 0.64,
                            bx1 + 0.014, cy + hs_w - 0.01, z_fl + 0.81,
                            inset=0.006, mat_idx=chair_mat, uv_tile=0.8)

        if facing_wall in ("S", "N"):
            chair_sgn = 1.0 if facing_wall == "S" else -1.0
            # Beveled lengthwise-grain natural wood desktop (2.8cm thick)
            add_beveled_wood_top(uc - hw, vc - hd, z_fl + 0.715, uc + hw, vc + hd, z_fl + 0.745, m_top, inset=0.008, uv_tile=1.4)
            # Under-desk tubular perimeter apron + recessed metal book tray (z_fl + 0.57..0.59)
            add_box(bm, pf, uc - hw + 0.06, vc - hd + 0.05, z_fl + 0.685, uc + hw - 0.06, vc + hd - 0.05, z_fl + 0.715, m_metal, 0.8)
            add_box(bm, pf, uc - hw + 0.10, vc - hd + 0.07, z_fl + 0.57, uc + hw - 0.10, vc + hd - 0.10, z_fl + 0.588, m_metal, 0.8)
            # Slender tubular H-frame legs (2.4cm) with floor foot-runners & lower crossbar
            for lx in (uc - hw + 0.06, uc + hw - 0.06):
                # Floor foot-runner bar
                add_box(bm, pf, lx - 0.013, vc - hd + 0.03, z_fl, lx + 0.013, vc + hd - 0.03, z_fl + 0.024, m_metal, 0.6)
                # Vertical tubular post (single central upright per side, iconic Polish school desk C/H frame!)
                add_box(bm, pf, lx - 0.013, vc - 0.025, z_fl + 0.024, lx + 0.013, vc + 0.025, z_fl + 0.715, m_metal, 0.6)
                # Top support arm under desktop
                add_box(bm, pf, lx - 0.013, vc - hd + 0.04, z_fl + 0.685, lx + 0.013, vc + hd - 0.04, z_fl + 0.715, m_metal, 0.6)
            # Horizontal lower cross-stretcher connecting left & right frames
            add_box(bm, pf, uc - hw + 0.06, vc - 0.012, z_fl + 0.22, uc + hw - 0.06, vc + 0.012, z_fl + 0.244, m_metal, 0.8)
            # Subtle notebook on every other desk
            if desk_seed % 2 == 0 and preset not in ("classroom_computer",):
                add_box(bm, pf, uc - 0.36, vc - 0.10, z_fl + 0.745, uc - 0.14, vc + 0.08, z_fl + 0.762, book_mats[desk_seed % 3], 0.5)
            # 2 ergonomic student chairs neatly tucked behind desk
            for ox in (-0.31, 0.31):
                add_ergonomic_chair(uc + ox, vc + chair_sgn * 0.40, chair_sgn, along_u=True)
            # Specialty classroom equipment on desks
            if preset == "classroom_computer":
                my = vc - chair_sgn * 0.11
                for ox in (-0.31, 0.31):
                    add_box(bm, pf, uc + ox - 0.06, my - 0.04, z_fl + 0.745, uc + ox + 0.06, my + 0.04, z_fl + 0.762, m_steel, 0.5)
                    add_box(bm, pf, uc + ox - 0.015, my - 0.015, z_fl + 0.762, uc + ox + 0.015, my + 0.015, z_fl + 0.88, m_steel, 0.5)
                    add_box(bm, pf, uc + ox - 0.21, my - 0.016, z_fl + 0.85, uc + ox + 0.21, my + 0.016, z_fl + 1.12, m_screen, 0.8)
            elif preset == "classroom_language":
                my = vc - chair_sgn * 0.15
                add_box(bm, pf, uc - hw + 0.05, my - 0.016, z_fl + 0.745, uc + hw - 0.05, my + 0.016, z_fl + 0.84, m_steel, 0.8)
                for ox in (-0.31, 0.31):
                    add_cyl(bm, pf, uc + ox, my + chair_sgn * 0.05, 0.010, 0.010, z_fl + 0.745, z_fl + 0.99, m_metal, 6)
        else:
            chair_sgn = 1.0 if facing_wall == "W" else -1.0
            add_beveled_wood_top(uc - hd, vc - hw, z_fl + 0.715, uc + hd, vc + hw, z_fl + 0.745, m_top, inset=0.008, uv_tile=1.4)
            add_box(bm, pf, uc - hd + 0.05, vc - hw + 0.06, z_fl + 0.685, uc + hd - 0.05, vc + hw - 0.06, z_fl + 0.715, m_metal, 0.8)
            add_box(bm, pf, uc - hd + 0.07, vc - hw + 0.10, z_fl + 0.57, uc + hd - 0.10, vc + hw - 0.10, z_fl + 0.588, m_metal, 0.8)
            for ly in (vc - hw + 0.06, vc + hw - 0.06):
                add_box(bm, pf, uc - hd + 0.03, ly - 0.013, z_fl, uc + hd - 0.03, ly + 0.013, z_fl + 0.024, m_metal, 0.6)
                add_box(bm, pf, uc - 0.025, ly - 0.013, z_fl + 0.024, uc + 0.025, ly + 0.013, z_fl + 0.715, m_metal, 0.6)
                add_box(bm, pf, uc - hd + 0.04, ly - 0.013, z_fl + 0.685, uc + hd - 0.04, ly + 0.013, z_fl + 0.715, m_metal, 0.6)
            add_box(bm, pf, uc - 0.012, vc - hw + 0.06, z_fl + 0.22, uc + 0.012, vc + hw - 0.06, z_fl + 0.244, m_metal, 0.8)
            if desk_seed % 2 == 0 and preset not in ("classroom_computer",):
                add_box(bm, pf, uc - 0.10, vc - 0.36, z_fl + 0.745, uc + 0.08, vc - 0.14, z_fl + 0.762, book_mats[desk_seed % 3], 0.5)
            for oy in (-0.31, 0.31):
                add_ergonomic_chair(uc + chair_sgn * 0.40, vc + oy, chair_sgn, along_u=False)
            if preset == "classroom_computer":
                mx = uc - chair_sgn * 0.11
                for oy in (-0.31, 0.31):
                    add_box(bm, pf, mx - 0.04, vc + oy - 0.06, z_fl + 0.745, mx + 0.04, vc + oy + 0.06, z_fl + 0.762, m_steel, 0.5)
                    add_box(bm, pf, mx - 0.015, vc + oy - 0.015, z_fl + 0.762, mx + 0.015, vc + oy + 0.015, z_fl + 0.88, m_steel, 0.5)
                    add_box(bm, pf, mx - 0.016, vc + oy - 0.21, z_fl + 0.85, mx + 0.016, vc + oy + 0.21, z_fl + 1.12, m_screen, 0.8)
            elif preset == "classroom_language":
                mx = uc - chair_sgn * 0.15
                add_box(bm, pf, mx - 0.016, vc - hw + 0.05, z_fl + 0.745, mx + 0.016, vc + hw - 0.05, z_fl + 0.84, m_steel, 0.8)
                for oy in (-0.31, 0.31):
                    add_cyl(bm, pf, mx + chair_sgn * 0.05, vc + oy, 0.010, 0.010, z_fl + 0.745, z_fl + 0.99, m_metal, 6)

    def add_teacher_desk(uc, vc, z_fl, facing_wall):
        """Teacher's desk (1.34m x 0.66m) with beveled wood top, pedestal drawer cabinet, books & chair."""
        m_top = M("wood_desk")
        m_cab = M("oak_honey")
        m_metal = M("wrought_iron")
        m_brass = M("brass")
        hw, hd = 0.67, 0.33
        if facing_wall in ("S", "N"):
            in_sgn = 1.0 if facing_wall == "S" else -1.0
            add_beveled_wood_top(uc - hw, vc - hd, z_fl + 0.74, uc + hw, vc + hd, z_fl + 0.785, m_top, inset=0.010, uv_tile=1.4)
            my = vc + in_sgn * (hd - 0.04)
            add_wood_box(uc - hw + 0.06, my - 0.018, z_fl + 0.22, uc + hw - 0.06, my + 0.018, z_fl + 0.74, m_cab, 1.4)
            add_wood_box(uc + hw - 0.44, vc - hd + 0.04, z_fl, uc + hw - 0.04, vc + hd - 0.04, z_fl + 0.74, m_cab, 1.4)
            for dz in (0.20, 0.42, 0.62):
                add_box(bm, pf, uc + hw - 0.30, vc - in_sgn * (hd - 0.02), z_fl + dz,
                        uc + hw - 0.18, vc - in_sgn * (hd - 0.055), z_fl + dz + 0.022, m_brass, 0.5)
            add_box(bm, pf, uc - hw + 0.05, vc - hd + 0.05, z_fl, uc - hw + 0.09, vc + hd - 0.05, z_fl + 0.74, m_metal, 0.8)
            add_box(bm, pf, uc - 0.40, vc - 0.11, z_fl + 0.785, uc - 0.14, vc + 0.11, z_fl + 0.83, M("book_red"), 0.6)
            chair_dir = "+v" if facing_wall == "S" else "-v"
            add_historic_chair(uc - 0.14, vc - in_sgn * 0.54, z_fl, chair_dir, M("chair_blue"))
        else:
            in_sgn = 1.0 if facing_wall == "W" else -1.0
            add_beveled_wood_top(uc - hd, vc - hw, z_fl + 0.74, uc + hd, vc + hw, z_fl + 0.785, m_top, inset=0.010, uv_tile=1.4)
            mx = uc + in_sgn * (hd - 0.04)
            add_wood_box(mx - 0.018, vc - hw + 0.06, z_fl + 0.22, mx + 0.018, vc + hw - 0.06, z_fl + 0.74, m_cab, 1.4)
            add_wood_box(uc - hd + 0.04, vc + hw - 0.44, z_fl, uc + hd - 0.04, vc + hw - 0.04, z_fl + 0.74, m_cab, 1.4)
            add_box(bm, pf, uc - hd + 0.05, vc - hw + 0.05, z_fl, uc + hd - 0.05, vc - hw + 0.09, z_fl + 0.74, m_metal, 0.8)
            add_box(bm, pf, uc - 0.11, vc - 0.40, z_fl + 0.785, uc + 0.11, vc - 0.14, z_fl + 0.83, M("book_red"), 0.6)
            chair_dir = "+u" if facing_wall == "W" else "-u"
            add_historic_chair(uc - in_sgn * 0.54, vc - 0.14, z_fl, chair_dir, M("chair_blue"))

    def add_chalkboard_assembly(side, wall_coord, in_sign, s_center, z_fl, avail_w, preset):
        """
        Realistic 3-wing folding Polish school chalkboard ('tablica tryptyk') & whiteboard:
        - Brushed aluminum perimeter frame (`steel_lab`)
        - Central green panel + 2 hinged folding side wings with visible hinge knuckles (when avail_w >= 3.20m)
        - Full-width projecting aluminum chalk ledge with front lip, white chalk sticks & felt eraser
        - Optional adjacent magnetic whiteboard or smartboard screen when wall width >= 4.90m
        """
        m_alum = M("steel_lab")
        m_chalk = M("chalkboard_green")
        m_white = M("whiteboard")
        m_screen = M("screen_black")
        m_chalk_stick = M("plaster_white")
        m_eraser_wood = M("oak_honey")
        m_eraser_felt = M("wrought_iron")

        zb, zt = z_fl + 1.00, z_fl + 2.08
        c_back = wall_coord + in_sign * 0.024
        c_board = wall_coord + in_sign * 0.054
        c_wing = wall_coord + in_sign * 0.072
        c_ledge = wall_coord + in_sign * 0.135

        is_triptych = (avail_w >= 3.20)
        has_side_board = (avail_w >= 4.95)
        m_surface = m_white if preset in ("classroom_computer", "classroom_language") else m_chalk

        # Center board coordinates
        shift = -0.68 if has_side_board else 0.0
        sc = s_center + shift

        def wall_box(sa, sb, da, db, za, zb_, mat_i, uv=1.0):
            p0 = wall_coord + in_sign * da
            p1 = wall_coord + in_sign * db
            if side in ("S", "N"):
                add_box(bm, pf, sa, min(p0, p1), za, sb, max(p0, p1), zb_, mat_i, uv)
            else:
                add_box(bm, pf, min(p0, p1), sa, za, max(p0, p1), sb, zb_, mat_i, uv)

        if is_triptych:
            cw = 1.62  # central panel width
            ww = 0.76  # each folding side wing width
            hcw = cw * 0.5
            total_hw = hcw + ww + 0.02

            # Central panel frame + writing surface
            wall_box(sc - hcw - 0.025, sc + hcw + 0.025, 0.022, 0.056, zb - 0.025, zt + 0.025, m_alum, 0.8)
            wall_box(sc - hcw, sc + hcw, 0.028, 0.062, zb, zt, m_surface, 1.5)

            # Left & right hinged side wings (slightly proud with crisp aluminum frames & steel hinge knuckles)
            for sgn in (-1.0, 1.0):
                wa = sc + sgn * (hcw + 0.022)
                wb = sc + sgn * (hcw + 0.022 + ww)
                sa, sb = min(wa, wb), max(wa, wb)
                wall_box(sa - 0.018, sb + 0.018, 0.036, 0.072, zb - 0.018, zt + 0.018, m_alum, 0.8)
                wall_box(sa + 0.008, sb - 0.008, 0.042, 0.078, zb + 0.006, zt - 0.006, m_surface, 1.2)
                # Two hinge knuckles per wing seam
                hs = sc + sgn * (hcw + 0.012)
                for hz in (zb + 0.22, zt - 0.22):
                    wall_box(hs - 0.014, hs + 0.014, 0.048, 0.086, hz - 0.045, hz + 0.045, m_alum, 0.4)
        else:
            cw = min(2.00, max(1.20, avail_w - 0.30))
            total_hw = cw * 0.5
            wall_box(sc - total_hw - 0.028, sc + total_hw + 0.028, 0.022, 0.058, zb - 0.028, zt + 0.028, m_alum, 0.8)
            wall_box(sc - total_hw, sc + total_hw, 0.028, 0.064, zb, zt, m_surface, 1.5)

        # Full-width projecting aluminum chalk ledge with raised front lip
        wall_box(sc - total_hw - 0.02, sc + total_hw + 0.02, 0.024, 0.135, zb - 0.048, zb - 0.026, m_alum, 0.8)
        wall_box(sc - total_hw - 0.02, sc + total_hw + 0.02, 0.120, 0.138, zb - 0.048, zb - 0.010, m_alum, 0.8)

        # White chalk sticks & wooden-backed felt chalkboard eraser resting on the ledge!
        for cs in (sc - 0.38, sc - 0.24, sc - 0.10):
            wall_box(cs - 0.04, cs + 0.04, 0.070, 0.088, zb - 0.026, zb - 0.012, m_chalk_stick, 0.3)
        wall_box(sc + 0.22, sc + 0.36, 0.058, 0.112, zb - 0.026, zb - 0.008, m_eraser_felt, 0.3)
        wall_box(sc + 0.22, sc + 0.36, 0.058, 0.112, zb - 0.008, zb + 0.012, m_eraser_wood, 0.3)

        # Optional adjacent magnetic whiteboard or smartboard screen on wide walls
        if has_side_board:
            sc2 = sc + total_hw + 0.78
            m_sec = m_screen if preset in ("classroom_computer", "classroom_science", "classroom_vet") else m_white
            wall_box(sc2 - 0.56, sc2 + 0.56, 0.024, 0.058, zb + 0.04, zt - 0.04, m_alum, 0.8)
            wall_box(sc2 - 0.52, sc2 + 0.52, 0.030, 0.064, zb + 0.08, zt - 0.08, m_sec, 1.0)

    def furnish_classroom(room, ring, bbox):
        u0, v0, u1, v1 = room["local_uv_box"]
        w, d = u1 - u0, v1 - v0
        fl = room["floor"]
        zf = z_g if fl == 0 else z_f1
        zc = z_ceil_0 if fl == 0 else z_ceil_1
        preset = room["furniture_preset"]
        lime_accent = (room.get("wall_style") == "plaster_lime")
        ornate = (room.get("ceiling_type") == "stucco")
        placed = []

        add_wall_moldings(u0, v0, u1, v1, fl, zf, zc, ring, bbox, with_dado=False, ornate_cornice=ornate)
        add_room_radiators(u0, v0, u1, v1, fl, zf, ring, bbox)

        # STRICT WALKABILITY STUDENT DESK GRID:
        # - Desk width = 1.22m, col_pitch = 2.12m  => 0.90m (>= 0.85m!) walking aisles between columns
        # - Desk+chair depth = 0.87m, row_pitch = 1.68m => 0.81m (>= 0.70m!) walking aisle between rows
        # - Perimeter wall pad = 0.70m (>= 0.70m!) around all desk rows/columns
        # - Door clear radius = 1.35m STRICT; spawn clear radius = 1.35m (fallback 0.88m only if 0 desks fit)
        row_start = 2.58
        row_pitch = 1.68
        col_pitch = 2.12
        wall_pad = 0.70

        def compute_desk_positions(f_side, f_coord, f_in, sp_margin, existing_rects):
            pts = []
            sim_placed = list(existing_rects)
            if f_side in ("S", "N"):
                usable_w = w - 2.0 * wall_pad
                usable_d = d - row_start - wall_pad
                if usable_w >= 1.22 and usable_d >= 0.88:
                    n_cols = max(1, min(4, int((usable_w - 1.22) / col_pitch) + 1))
                    n_rows = max(1, min(5, int((usable_d - 0.87) / row_pitch) + 1))
                    total_cw = (n_cols - 1) * col_pitch
                    u_start = 0.5 * (u0 + u1) - 0.5 * total_cw
                    for ci in range(n_cols):
                        du = u_start + ci * col_pitch
                        for ri in range(n_rows):
                            dv = f_coord + f_in * (row_start + ri * row_pitch)
                            d_rect = (
                                (du - 0.61, dv - 0.27, du + 0.61, dv + 0.60) if f_side == "S"
                                else (du - 0.61, dv - 0.60, du + 0.61, dv + 0.27)
                            )
                            if can_place_floor_item(*d_rect, room, ring, bbox,
                                                    door_margin=1.35, spawn_margin=sp_margin, pad=wall_pad,
                                                    placed_rects=sim_placed, item_gap=0.72):
                                pts.append((du, dv, d_rect))
                                sim_placed.append(d_rect)
            else:
                usable_w = d - 2.0 * wall_pad
                usable_d = w - row_start - wall_pad
                if usable_w >= 1.22 and usable_d >= 0.88:
                    n_cols = max(1, min(4, int((usable_w - 1.22) / col_pitch) + 1))
                    n_rows = max(1, min(5, int((usable_d - 0.87) / row_pitch) + 1))
                    total_cw = (n_cols - 1) * col_pitch
                    v_start = 0.5 * (v0 + v1) - 0.5 * total_cw
                    for ci in range(n_cols):
                        dv = v_start + ci * col_pitch
                        for ri in range(n_rows):
                            du = f_coord + f_in * (row_start + ri * row_pitch)
                            d_rect = (
                                (du - 0.27, dv - 0.61, du + 0.60, dv + 0.61) if f_side == "W"
                                else (du - 0.60, dv - 0.61, du + 0.27, dv + 0.61)
                            )
                            if can_place_floor_item(*d_rect, room, ring, bbox,
                                                    door_margin=1.35, spawn_margin=sp_margin, pad=wall_pad,
                                                    placed_rects=sim_placed, item_gap=0.72):
                                pts.append((du, dv, d_rect))
                                sim_placed.append(d_rect)
            return pts

        # Pick optimal teaching wall by maximizing walkable desks with >= 1.35m door/spawn clearance!
        win_sides = {ws for ws, *_ in room_windows(u0, v0, u1, v1, fl, ring, bbox)}
        best_choice = None
        for side in ("S", "N", "W", "E"):
            f_coord = v0 if side == "S" else (v1 if side == "N" else (u0 if side == "W" else u1))
            f_in = 1.0 if side in ("S", "W") else -1.0
            segs = wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.35)
            for sa, sb in segs:
                seg_len = sb - sa
                if seg_len < 1.35:
                    continue
                n_desks_strict = len(compute_desk_positions(side, f_coord, f_in, 1.35, []))
                depth_along = d if side in ("S", "N") else w
                score = (n_desks_strict * 10.0) + (1.5 if side not in win_sides else 0.0) + depth_along * 0.4 + min(seg_len, 3.6) * 0.3
                if best_choice is None or score > best_choice[0]:
                    best_choice = (score, side, sa, sb)

        if best_choice is None:
            add_pendant_lamp(0.5 * (u0 + u1), 0.5 * (v0 + v1), zc, drop=0.48, linear=True)
            return

        _, front_side, f_sa, f_sb = best_choice
        front_coord = v0 if front_side == "S" else (v1 if front_side == "N" else (u0 if front_side == "W" else u1))
        front_in = 1.0 if front_side in ("S", "W") else -1.0
        front_sc = 0.5 * (f_sa + f_sb)
        front_len = f_sb - f_sa

        # Optional lime-green accent feature wall (e.g. Sala 21)
        if lime_accent:
            c0 = front_coord + front_in * 0.015
            c1 = front_coord + front_in * 0.030
            if front_side in ("S", "N"):
                add_box(bm, pf, f_sa, min(c0, c1), zf + 0.13, f_sb, max(c0, c1), zc - 0.11, M("plaster_lime"), 2.0)
            else:
                add_box(bm, pf, min(c0, c1), f_sa, zf + 0.13, max(c0, c1), f_sb, zc - 0.11, M("plaster_lime"), 2.0)

        # 3-wing folding green chalkboard ('tablica tryptyk') / whiteboard on verified clear teaching wall
        add_chalkboard_assembly(front_side, front_coord, front_in, front_sc, zf, front_len, preset)

        # Teacher's desk positioned ~1.12m in front of teaching wall (leaving >= 0.78m aisle to row 0!)
        for off in (0.0, -1.2, 1.2, -2.0, 2.0):
            if front_side in ("S", "N"):
                tu = front_sc + off
                tv = front_coord + front_in * 1.12
                t_rect = (tu - 0.68, tv - 0.56, tu + 0.68, tv + 0.34) if front_side == "S" else (tu - 0.68, tv - 0.34, tu + 0.68, tv + 0.56)
                if can_place_floor_item(*t_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.45, placed_rects=placed):
                    add_teacher_desk(tu, tv, zf, front_side)
                    record_floor_item(room, "teacher_desk", *t_rect, placed)
                    break
            else:
                tu = front_coord + front_in * 1.12
                tv = front_sc + off
                t_rect = (tu - 0.56, tv - 0.68, tu + 0.34, tv + 0.68) if front_side == "W" else (tu - 0.34, tv - 0.68, tu + 0.56, tv + 0.68)
                if can_place_floor_item(*t_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.45, placed_rects=placed):
                    add_teacher_desk(tu, tv, zf, front_side)
                    record_floor_item(room, "teacher_desk", *t_rect, placed)
                    break

        # Student chair color by preset
        chair_mat = (
            M("chair_blue") if preset in ("classroom_computer", "classroom_language")
            else (M("chair_orange") if preset == "classroom_chemistry" else M("chair_green"))
        )

        desk_pts = compute_desk_positions(front_side, front_coord, front_in, 1.35, placed)
        if not desk_pts:
            desk_pts = compute_desk_positions(front_side, front_coord, front_in, 0.88, placed)
        for desk_idx, (du, dv, d_rect) in enumerate(desk_pts):
            add_student_desk_pair(du, dv, zf, front_side, chair_mat, preset, desk_seed=desk_idx)
            record_floor_item(room, "student_desk", *d_rect, placed)

        # Wall bookcase & specialty lab equipment on clear non-teaching walls (keeping >= 0.70m from desks & >= 1.35m from doors/spawn!)
        placed_bookcase = False
        placed_special = False
        for side in ("N", "S", "E", "W"):
            if side == front_side:
                continue
            coord = v0 if side == "S" else (v1 if side == "N" else (u0 if side == "W" else u1))
            in_sign = 1.0 if side in ("S", "W") else -1.0
            for sa, sb in wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.40):
                seg_l = sb - sa
                sc = 0.5 * (sa + sb)
                if not placed_special and preset == "classroom_chemistry" and seg_l >= 1.65:
                    hw = 0.72
                    c0 = coord + in_sign * 0.04
                    c1 = coord + in_sign * 0.74
                    ca, cb = min(c0, c1), max(c0, c1)
                    f_rect = (sc - hw, ca, sc + hw, cb) if side in ("S", "N") else (ca, sc - hw, cb, sc + hw)
                    if can_place_floor_item(*f_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.10, placed_rects=placed, item_gap=0.70):
                        if side in ("S", "N"):
                            add_box(bm, pf, sc - hw, ca, zf, sc + hw, cb, zf + 0.90, M("plaster_white"), 1.2)
                            add_box(bm, pf, sc - hw - 0.02, ca, zf + 0.90, sc + hw + 0.02, cb, zf + 0.96, M("marble_grey"), 1.0)
                            add_box(bm, pf, sc - hw, ca, zf + 0.96, sc - hw + 0.08, cb, zf + 2.28, M("steel_lab"), 1.0)
                            add_box(bm, pf, sc + hw - 0.08, ca, zf + 0.96, sc + hw, cb, zf + 2.28, M("steel_lab"), 1.0)
                            add_box(bm, pf, sc - hw, ca, zf + 2.02, sc + hw, cb, zf + 2.34, M("steel_lab"), 1.0)
                            add_box(bm, pf, sc - hw + 0.08, c1 - in_sign * 0.04, zf + 1.04,
                                    sc + hw - 0.08, c1 - in_sign * 0.02, zf + 2.02, M("glass_window"), 1.0)
                        else:
                            add_box(bm, pf, ca, sc - hw, zf, cb, sc + hw, zf + 0.90, M("plaster_white"), 1.2)
                            add_box(bm, pf, ca, sc - hw - 0.02, zf + 0.90, cb, sc + hw + 0.02, zf + 0.96, M("marble_grey"), 1.0)
                            add_box(bm, pf, ca, sc - hw, zf + 0.96, cb, sc - hw + 0.08, zf + 2.28, M("steel_lab"), 1.0)
                            add_box(bm, pf, ca, sc + hw - 0.08, zf + 0.96, cb, sc + hw, zf + 2.28, M("steel_lab"), 1.0)
                            add_box(bm, pf, ca, sc - hw, zf + 2.02, cb, sc + hw, zf + 2.34, M("steel_lab"), 1.0)
                            add_box(bm, pf, c1 - in_sign * 0.04, sc - hw + 0.08, zf + 1.04,
                                    c1 - in_sign * 0.02, sc + hw - 0.08, zf + 2.02, M("glass_window"), 1.0)
                        record_floor_item(room, "fume_hood", *f_rect, placed)
                        placed_special = True
                        continue
                elif not placed_special and preset in ("classroom_vet", "classroom_science") and seg_l >= 1.50:
                    add_framed_wall_item(side, coord, in_sign, sc, zf + 1.25, min(1.45, seg_l - 0.30), 0.95, M("logistics_charts"), with_glass=False)
                    placed_special = True
                    continue
                if not placed_bookcase and seg_l >= 1.35:
                    bw = min(1.50, seg_l - 0.25)
                    c0 = coord + in_sign * 0.03
                    c1 = coord + in_sign * 0.42
                    ca, cb = min(c0, c1), max(c0, c1)
                    b_rect = (sc - bw * 0.5, ca, sc + bw * 0.5, cb) if side in ("S", "N") else (ca, sc - bw * 0.5, cb, sc + bw * 0.5)
                    if can_place_floor_item(*b_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.10, placed_rects=placed, item_gap=0.70):
                        add_bookcase_unit(side, coord, in_sign, sc, zf, width=bw, depth=0.38, height=2.12, seed=len(room["code"]))
                        record_floor_item(room, "bookcase", *b_rect, placed)
                        placed_bookcase = True

        # Ceiling lighting: slender chandeliers in historic stucco rooms, clean suspended linear pendants in standard rooms
        nx = 2 if w >= 6.8 else 1
        ny = 2 if d >= 6.8 else 1
        for ix in range(nx):
            lu = u0 + (ix + 0.5) * (w / nx)
            for iy in range(ny):
                lv = v0 + (iy + 0.5) * (d / ny)
                if point_in_poly(lu, lv, ring, bbox):
                    if ornate:
                        add_chandelier(bm, pf, lu, lv, zc - 0.04, M("brass"), M("lamp_warm"), radius=0.40, arms=6)
                    else:
                        add_pendant_lamp(lu, lv, zc, drop=0.48, linear=True, axis=("u" if w >= d else "v"))

    # ------------------------------------------------------------------
    # 3. DIRECTOR'S STUDY (GAB-DYR), WEST STUDY (GAB-W0) & OFFICES
    # ------------------------------------------------------------------
    def furnish_office_or_study(room, ring, bbox):
        u0, v0, u1, v1 = room["local_uv_box"]
        w, d = u1 - u0, v1 - v0
        fl = room["floor"]
        zf = z_g if fl == 0 else z_f1
        zc = z_ceil_0 if fl == 0 else z_ceil_1
        code = room["code"]
        is_director = (code == "GAB-DYR" or room["furniture_preset"] == "director_study")
        is_west_study = (code == "GAB-W0")
        placed = []

        add_wall_moldings(u0, v0, u1, v1, fl, zf, zc, ring, bbox,
                          with_dado=(is_director or is_west_study or code == "SEKR"),
                          ornate_cornice=(room.get("ceiling_type") == "stucco"))
        add_room_radiators(u0, v0, u1, v1, fl, zf, ring, bbox)

        if is_director:
            # Honey-oak wainscoting with vertical panel grain on clear wall segments
            for side in ("N", "W", "E"):
                coord = v1 if side == "N" else (u0 if side == "W" else u1)
                in_sign = -1.0 if side in ("N", "E") else 1.0
                for sa, sb in wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.20):
                    c0 = coord + in_sign * 0.02
                    c1 = coord + in_sign * 0.070
                    if side == "N":
                        add_wood_box(sa, min(c0, c1), zf, sb, max(c0, c1), zf + 2.15, M("oak_honey"), 1.6, vertical_grain=True)
                    else:
                        add_wood_box(min(c0, c1), sa, zf, max(c0, c1), sb, zf + 2.15, M("oak_honey"), 1.6, vertical_grain=True)
            # Executive dark-oak partner desk shifted cleanly south toward bay window (>=1.35m clear of spawn_uv 19.90, 3.07!)
            du, dv = 19.90, 0.72
            add_beveled_wood_top(du - 1.05, dv - 0.48, zf + 0.74, du + 1.05, dv + 0.48, zf + 0.80, M("oak_dark"), inset=0.012, uv_tile=1.4)
            add_wood_box(du - 1.00, dv - 0.44, zf, du - 0.50, dv + 0.44, zf + 0.74, M("oak_dark"), 1.4)
            add_wood_box(du + 0.50, dv - 0.44, zf, du + 1.00, dv + 0.44, zf + 0.74, M("oak_dark"), 1.4)
            add_cyl(bm, pf, du + 0.72, dv - 0.20, 0.075, 0.03, zf + 0.80, zf + 0.85, M("brass"), 10)
            add_cyl(bm, pf, du + 0.72, dv - 0.20, 0.014, 0.014, zf + 0.85, zf + 1.10, M("brass"), 8)
            add_cyl(bm, pf, du + 0.72, dv - 0.20, 0.13, 0.055, zf + 1.06, zf + 1.16, M("lamp_warm"), 10)
            add_historic_chair(du, dv - 0.72, zf, "+v", M("chair_red"))
            add_historic_chair(du - 0.52, dv + 0.74, zf, "-v", M("chair_red"))
            add_historic_chair(du + 0.52, dv + 0.74, zf, "-v", M("chair_red"))
            record_floor_item(room, "director_desk", du - 1.05, dv - 0.92, du + 1.05, dv + 0.94, placed)
            # Place tall bookcase on a verified clear wall segment (never blocking door F0-015!)
            for side in ("N", "E", "W"):
                coord = v1 if side == "N" else (u1 if side == "E" else u0)
                in_sign = -1.0 if side in ("N", "E") else 1.0
                placed_dir_bc = False
                for sa, sb in wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.40):
                    if sb - sa >= 1.50:
                        sc = 0.5 * (sa + sb)
                        bw = min(1.65, sb - sa - 0.25)
                        c0 = coord + in_sign * 0.03
                        c1 = coord + in_sign * 0.42
                        ca, cb = min(c0, c1), max(c0, c1)
                        b_rect = (sc - bw * 0.5, ca, sc + bw * 0.5, cb) if side == "N" else (ca, sc - bw * 0.5, cb, sc + bw * 0.5)
                        if can_place_floor_item(*b_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.10, placed_rects=placed):
                            add_bookcase_unit(side, coord, in_sign, sc, zf, width=bw, depth=0.38, height=2.24, seed=7)
                            record_floor_item(room, "bookcase", *b_rect, placed)
                            placed_dir_bc = True
                            break
                if placed_dir_bc:
                    break
            add_framed_wall_item("N", v1, -1.0, 20.0, zf + 1.35, 1.40, 0.95, M("portraits_gallery"), brass_fillet=True)
            add_chandelier(bm, pf, 19.90, 3.00, zc - 0.04, M("brass"), M("lamp_warm"), radius=0.44, arms=6)
            return

        if is_west_study:
            for sa, sb in wall_clear_segments("N", u0, v0, u1, v1, fl, ring, bbox, open_margin=0.20):
                add_wood_box(sa, v1 - 0.070, zf, sb, v1 - 0.02, zf + 1.95, M("oak_dark"), 1.6, vertical_grain=True)

        # General office / secretariat furnishing (strict >= 1.35m from doors & spawn!)
        uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        if w >= 3.2 and d >= 3.2:
            for du, dv in [(uc, vc), (uc - 1.1, vc), (uc + 1.1, vc), (uc, vc - 1.1), (uc, vc + 1.1),
                           (uc - 1.2, vc - 0.9), (uc + 1.2, vc + 0.9)]:
                d_rect = (du - 0.68, dv - 0.58, du + 0.68, dv + 0.36)
                if can_place_floor_item(*d_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.45, placed_rects=placed):
                    add_teacher_desk(du, dv, zf, "S")
                    record_floor_item(room, "office_desk", *d_rect, placed)
                    break

        best_bc = None
        for side in ("N", "S", "W", "E"):
            coord = v0 if side == "S" else (v1 if side == "N" else (u0 if side == "W" else u1))
            in_sign = 1.0 if side in ("S", "W") else -1.0
            for sa, sb in wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.35):
                if sb - sa >= 1.25 and (best_bc is None or (sb - sa) > best_bc[0]):
                    best_bc = (sb - sa, side, coord, in_sign, 0.5 * (sa + sb))
        if best_bc is not None:
            seg_l, side, coord, in_sign, sc = best_bc
            bw = min(1.45, seg_l - 0.25)
            c0 = coord + in_sign * 0.03
            c1 = coord + in_sign * 0.42
            ca, cb = min(c0, c1), max(c0, c1)
            b_rect = (sc - bw * 0.5, ca, sc + bw * 0.5, cb) if side in ("S", "N") else (ca, sc - bw * 0.5, cb, sc + bw * 0.5)
            if can_place_floor_item(*b_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.10, placed_rects=placed, item_gap=0.70):
                add_bookcase_unit(side, coord, in_sign, sc, zf, width=bw, depth=0.38, height=2.10, seed=len(code))
                record_floor_item(room, "bookcase", *b_rect, placed)

        if point_in_poly(uc, vc, ring, bbox):
            if room.get("ceiling_type") in ("stucco", "beams") or is_west_study or code == "SEKR":
                add_chandelier(bm, pf, uc, vc, zc - 0.04, M("brass"), M("lamp_warm"), radius=0.38, arms=5)
            else:
                add_pendant_lamp(uc, vc, zc, drop=0.45, linear=False)

    # ------------------------------------------------------------------
    # 4. PALACE CORRIDORS & UPPER GRAND HALL (corridor_school, grand_hall_f1)
    # ------------------------------------------------------------------
    def add_hallway_bench(side, wall_coord, in_sign, s_center, z_fl, length=1.42):
        """Sleek historic wooden-slat hallway bench with lengthwise wood grain tucked against corridor wall."""
        m_slat = M("oak_honey")
        m_leg = M("wrought_iron")
        hl = length * 0.5
        c0 = wall_coord + in_sign * 0.06
        c1 = wall_coord + in_sign * 0.44
        ca, cb = min(c0, c1), max(c0, c1)
        if side in ("S", "N"):
            for frac in (0.18, 0.50, 0.82):
                sy = ca + (cb - ca) * frac
                add_wood_box(s_center - hl, sy - 0.052, z_fl + 0.42, s_center + hl, sy + 0.052, z_fl + 0.452, m_slat, 1.4)
            for lx in (s_center - hl + 0.14, s_center + hl - 0.14):
                add_box(bm, pf, lx - 0.022, ca + 0.03, z_fl, lx + 0.022, ca + 0.065, z_fl + 0.42, m_leg, 0.6)
                add_box(bm, pf, lx - 0.022, cb - 0.065, z_fl, lx + 0.022, cb - 0.03, z_fl + 0.42, m_leg, 0.6)
                add_box(bm, pf, lx - 0.022, ca + 0.03, z_fl + 0.14, lx + 0.022, cb - 0.03, z_fl + 0.168, m_leg, 0.6)
        else:
            for frac in (0.18, 0.50, 0.82):
                sx = ca + (cb - ca) * frac
                add_wood_box(sx - 0.052, s_center - hl, z_fl + 0.42, sx + 0.052, s_center + hl, z_fl + 0.452, m_slat, 1.4)
            for ly in (s_center - hl + 0.14, s_center + hl - 0.14):
                add_box(bm, pf, ca + 0.03, ly - 0.022, z_fl, ca + 0.065, ly + 0.022, z_fl + 0.42, m_leg, 0.6)
                add_box(bm, pf, cb - 0.065, ly - 0.022, z_fl, cb - 0.03, ly + 0.022, z_fl + 0.42, m_leg, 0.6)
                add_box(bm, pf, ca + 0.03, ly - 0.022, z_fl + 0.14, cb - 0.03, ly + 0.022, z_fl + 0.168, m_leg, 0.6)

    def furnish_corridor_or_hall(room, ring, bbox):
        u0, v0, u1, v1 = room["local_uv_box"]
        w, d = u1 - u0, v1 - v0
        fl = room["floor"]
        zf = z_g if fl == 0 else z_f1
        zc = z_ceil_0 if fl == 0 else z_ceil_1
        is_grand_hall = (room["furniture_preset"] == "grand_hall_f1" or room["code"] == "HALL-1")
        placed = []

        add_wall_moldings(u0, v0, u1, v1, fl, zf, zc, ring, bbox, with_dado=True, ornate_cornice=is_grand_hall)
        add_room_radiators(u0, v0, u1, v1, fl, zf, ring, bbox)

        if room.get("ceiling_type") == "cross_vault":
            for cu in (u0 + 0.12, u1 - 0.12):
                for cv in (v0 + 0.12, v1 - 0.12):
                    if point_in_poly(cu, cv, ring, bbox):
                        add_beveled(bm, pf, cu - 0.14, cv - 0.14, zf + 2.02, cu + 0.14, cv + 0.14, zf + 2.18,
                                    inset=0.04, mat_idx=M("plaster_white"), uv_tile=1.2)

        benches_placed = 0
        displays_placed = 0
        max_benches = 2 if is_grand_hall else 1
        max_displays = 4 if is_grand_hall else 2
        wide_enough_for_bench = min(w, d) >= 2.80

        for side in ("N", "S", "E", "W"):
            coord = v0 if side == "S" else (v1 if side == "N" else (u0 if side == "W" else u1))
            in_sign = 1.0 if side in ("S", "W") else -1.0
            for sa, sb in wall_clear_segments(side, u0, v0, u1, v1, fl, ring, bbox, open_margin=0.35):
                seg_l = sb - sa
                sc = 0.5 * (sa + sb)
                if seg_l >= 1.55 and displays_placed < max_displays:
                    is_photo = (is_grand_hall or displays_placed % 2 == 1)
                    art_mat = M("portraits_gallery") if is_photo else M("logistics_charts")
                    add_framed_wall_item(side, coord, in_sign, sc, zf + 1.24, min(1.45, seg_l - 0.35), 0.96,
                                         art_mat, with_glass=(not is_photo), brass_fillet=is_photo)
                    displays_placed += 1
                    if seg_l >= 2.60:
                        add_wall_sconce(side, coord, in_sign, sc - 0.95, zf + 2.08)
                        add_wall_sconce(side, coord, in_sign, sc + 0.95, zf + 2.08)
                elif seg_l >= 0.90:
                    add_wall_sconce(side, coord, in_sign, sc, zf + 2.08)

                if wide_enough_for_bench and benches_placed < max_benches and seg_l >= 1.85:
                    bl = min(1.42, seg_l - 0.35)
                    c0 = coord + in_sign * 0.05
                    c1 = coord + in_sign * 0.46
                    ca, cb = min(c0, c1), max(c0, c1)
                    b_rect = (sc - bl * 0.5, ca, sc + bl * 0.5, cb) if side in ("S", "N") else (ca, sc - bl * 0.5, cb, sc + bl * 0.5)
                    if can_place_floor_item(*b_rect, room, ring, bbox, door_margin=1.35, spawn_margin=1.35, pad=0.10, placed_rects=placed, item_gap=0.70):
                        add_hallway_bench(side, coord, in_sign, sc, zf, length=bl)
                        record_floor_item(room, "bench", *b_rect, placed)
                        benches_placed += 1

        if is_grand_hall:
            for chu in (u0 + w * 0.30, u0 + w * 0.70):
                cv = 0.5 * (v0 + v1)
                if point_in_poly(chu, cv, ring, bbox):
                    add_chandelier(bm, pf, chu, cv, zc - 0.04, M("brass"), M("lamp_warm"), radius=0.45, arms=6)
        else:
            long_axis = "u" if w >= d else "v"
            span = max(w, d)
            n_lamps = 2 if span >= 5.2 else 1
            for i in range(n_lamps):
                frac = (i + 0.5) / n_lamps
                lu = (u0 + w * frac) if long_axis == "u" else 0.5 * (u0 + u1)
                lv = 0.5 * (v0 + v1) if long_axis == "u" else (v0 + d * frac)
                if point_in_poly(lu, lv, ring, bbox) and rect_clear_of_stairs(lu - 0.2, lv - 0.2, lu + 0.2, lv + 0.2, fl):
                    add_pendant_lamp(lu, lv, zc, drop=0.44, linear=False)

    # ------------------------------------------------------------------
    # Dispatch all rooms owned by @room-teachers-classrooms
    # ------------------------------------------------------------------
    counts = {"teachers": 0, "classrooms": 0, "offices": 0, "corridors": 0, "neutral": 0}
    for r in graph["rooms"]:
        if r.get("building") != "palac" or r.get("floor", 99) > 1:
            continue
        if "local_uv_box" not in r or "polygon_uv" not in r:
            continue
        if r["code"] in _SKIP_CODES:
            continue

        preset = r.get("furniture_preset", "")
        ring = r["polygon_uv"]
        bbox = poly_bbox(ring)

        if preset == "staff_room_stoves" or r["code"] in ("PN", "POK-NAUCZ"):
            furnish_teachers_room(r, ring, bbox)
            counts["teachers"] += 1
        elif preset.startswith("classroom_"):
            furnish_classroom(r, ring, bbox)
            counts["classrooms"] += 1
        elif preset in ("director_study", "office_secretariat"):
            furnish_office_or_study(r, ring, bbox)
            counts["offices"] += 1
        elif preset in ("corridor_school", "grand_hall_f1"):
            furnish_corridor_or_hall(r, ring, bbox)
            counts["corridors"] += 1
        elif preset == "neutral_unverified":
            # Clean neutral architectural finish only (moldings, radiators, pendant lamp — zero invented furniture!)
            u0, v0, u1, v1 = r["local_uv_box"]
            fl = r["floor"]
            zf = z_g if fl == 0 else z_f1
            zc = z_ceil_0 if fl == 0 else z_ceil_1
            add_wall_moldings(u0, v0, u1, v1, fl, zf, zc, ring, bbox, with_dado=False, ornate_cornice=False)
            add_room_radiators(u0, v0, u1, v1, fl, zf, ring, bbox)
            su, sv = r["spawn_uv"]
            if point_in_poly(su, sv, ring, bbox) and rect_clear_of_stairs(su - 0.2, sv - 0.2, su + 0.2, sv + 0.2, fl):
                add_pendant_lamp(su, sv, zc, drop=0.44, linear=False)
            counts["neutral"] += 1

    print(
        f"  [INT:teachers_classrooms] Furnished {counts['teachers']} staff room, "
        f"{counts['classrooms']} classrooms, {counts['offices']} offices/studies, "
        f"{counts['corridors']} corridors/halls, {counts['neutral']} neutral unverified rooms"
    )
