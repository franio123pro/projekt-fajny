"""
Interior Specialist Module: Adapted West (Right) Wing Attic (II Piętro / Poddasze Zachodnie)
Based on `dokumentacja/poddasze-2018/rzut-poddasza.pdf`, `rzut-pietra.pdf`, `st2018.pdf`,
and `USTALENIA.md` §3–§5 (`PODD-14`, `PODD-15`, `PODD-16`, `PODD-17`, `PODD-18`, `PODD-20`).

Builds:
  1. Turning wooden staircase from F1 (`ZAP-W1`, z=3.69 m) to F2 (`PODD-20`, z=6.89 m):
     19 risers × 16.84 cm, 1.30 m flight width, with oak treads & guardrails.
  2. Attic floor slab (z=6.57..6.89 m) with stairwell cutout.
  3. 0.80 m knee walls (`ścianki kolankowe`), sloped plaster ceilings following the roof,
     and collar-beam ceiling at z=9.55 m with technical OSB loft hatch in `PODD-15`.
  4. Partition walls with clean 0.90 × 2.00 m doorway openings for `F2-D20..F2-D16`.
  5. Two interior oval window frames in the north gable of `PODD-18` (matching exterior gable).
  6. Contemporary classroom desks in `PODD-14` & `PODD-18`; neutral finishes in `PODD-16` & `PODD-17`.
"""
import math


def _add_wall_with_doors(bm, pf, axis, coord, thick, s0, s1, z0, z1, doors, mat_idx, helpers):
    """Build a clean partition wall from s0..s1, z0..z1 leaving exact clear openings for `doors = [(sc, w, z_top), ...]`."""
    add_box = helpers["add_box_uv"]
    ht = thick * 0.5
    sorted_doors = sorted(doors, key=lambda d: d[0])
    cur = s0
    for sc, w, zt in sorted_doors:
        da, db = sc - w * 0.5, sc + w * 0.5
        if da > cur + 0.01:
            if axis == "u":
                add_box(bm, pf, cur, coord - ht, z0, da, coord + ht, z1, mat_idx, 2.5)
            else:
                add_box(bm, pf, coord - ht, cur, z0, coord + ht, da, z1, mat_idx, 2.5)
        # Lintel above door
        if z1 > zt + 0.01:
            if axis == "u":
                add_box(bm, pf, da, coord - ht, zt, db, coord + ht, z1, mat_idx, 2.5)
            else:
                add_box(bm, pf, coord - ht, da, zt, coord + ht, db, z1, mat_idx, 2.5)
        cur = max(cur, db)
    if s1 > cur + 0.01:
        if axis == "u":
            add_box(bm, pf, cur, coord - ht, z0, s1, coord + ht, z1, mat_idx, 2.5)
        else:
            add_box(bm, pf, coord - ht, cur, z0, coord + ht, s1, z1, mat_idx, 2.5)


def build_rooms(bm, pf, plans, graph, mat_idx, helpers):
    add_box = helpers["add_box_uv"]
    add_ring = helpers["add_ring_uv"]
    add_cyl = helpers["add_cylinder_uv"]

    m_plaster = mat_idx["plaster_cream"]
    m_white = mat_idx["plaster_white"]
    m_parquet = mat_idx["parquet_oak"]
    m_tile = mat_idx["tile_modern"]
    m_oak = mat_idx["oak_dark"]
    m_honey = mat_idx["oak_honey"]
    m_desk = mat_idx["wood_desk"]
    m_iron = mat_idx["wrought_iron"]
    m_lamp = mat_idx["lamp_warm"]
    m_chair = mat_idx["chair_blue"]
    m_board = mat_idx["whiteboard"]
    m_glass = mat_idx["glass_window"]

    lv = plans[0]["levels_z"]
    z_f1 = float(lv["z_floor_1"]["value"])          # 3.69
    z_c1 = float(lv["z_ceiling_1"]["value"])        # 6.57
    z_f2 = float(lv["z_floor_2"]["value"])          # 6.89
    z_c2 = float(plans[2]["levels_z"]["z_ceiling_2"]["value"])  # 9.55
    z_knee = z_f2 + 0.80                            # 7.69

    # =========================================================================
    # 1. TURNING WOODEN STAIRCASE F1 (ZAP-W1) -> F2 (PODD-20): 19 × 16.84 cm
    # =========================================================================
    n_steps = 19
    riser_h = (z_f2 - z_f1) / n_steps  # 0.16842 m
    tread_t = 0.08

    # Lower flight: 7 steps heading south along west wall (u = 0.88..2.18, v = 26.75 -> 24.85)
    dv_lo = (26.75 - 24.85) / 7.0
    for i in range(7):
        zt = z_f1 + (i + 1) * riser_h
        vb = 26.75 - i * dv_lo + 0.02
        va = 26.75 - (i + 1) * dv_lo
        add_box(bm, pf, 0.88, va, zt - tread_t, 2.18, vb, zt, m_honey, 1.4)

    # Corner turn / winder landing (4 steps turning from south to east at u=0.88..2.18, v=23.45..24.85)
    for i in range(4):
        zt = z_f1 + (7 + i + 1) * riser_h
        frac0 = i / 4.0
        frac1 = (i + 1) / 4.0
        # Stepped diagonal quarter-turn
        ua = 0.88 + frac0 * 0.65
        vb = 24.85 - frac0 * 0.70
        add_box(bm, pf, ua, 23.45, zt - tread_t, 2.18, vb, zt, m_honey, 1.4)

    # Upper flight: 8 steps heading east to attic door F2-D20 (u = 2.18 -> 4.50, v = 23.45..24.75)
    du_hi = (4.50 - 2.18) / 8.0
    for i in range(8):
        zt = z_f1 + (11 + i + 1) * riser_h
        ua = 2.18 + i * du_hi - 0.02
        ub = 2.18 + (i + 1) * du_hi
        add_box(bm, pf, ua, 23.45, zt - tread_t, ub, 24.75, zt, m_honey, 1.4)

    # Inner timber handrail & guardrail posts along stair flights
    add_box(bm, pf, 2.16, 24.80, z_f1 + 0.85, 2.24, 26.75, z_f1 + 0.93, m_oak, 1.2)
    add_box(bm, pf, 2.18, 24.72, z_f2 - 0.05, 4.52, 24.82, z_f2 + 0.95, m_oak, 1.2)
    # Guardrail around attic stairwell opening on F2 (protecting east & north edges of stairwell)
    add_box(bm, pf, 0.88, 25.58, z_f2, 4.52, 25.68, z_f2 + 1.00, m_oak, 1.2)

    # =========================================================================
    # 2. ATTIC FLOOR SLAB (z = z_c1..z_f2) WITH STAIRWELL CUTOUT
    # =========================================================================
    # South zone (PODD-14): u=0.82..9.72, v=16.55..23.25
    add_box(bm, pf, 0.82, 16.55, z_c1, 9.72, 23.25, z_f2, m_parquet, 2.2)
    # Central-east corridor (PODD-15): u=4.52..9.72, v=23.25..28.60
    add_box(bm, pf, 4.52, 23.25, z_c1, 9.72, 28.60, z_f2, m_tile, 2.0)
    # Utility rooms (PODD-17 & PODD-16) north of stairwell: u=0.82..4.52, v=25.68..28.60
    add_box(bm, pf, 0.82, 25.68, z_c1, 4.52, 28.60, z_f2, m_tile, 2.0)
    # North classroom (PODD-18): u=0.82..9.72, v=28.60..34.45
    add_box(bm, pf, 0.82, 28.60, z_c1, 9.72, 34.45, z_f2, m_parquet, 2.2)

    # =========================================================================
    # 3. KNEE WALLS (0.80 m), SLOPED ROOF CEILINGS & COLLAR-BEAM CEILING (9.55 m)
    # =========================================================================
    u_w, u_e = 0.86, 9.68
    v_s, v_n = 16.55, 34.45
    # 0.80 m knee walls (ścianki kolankowe) along west and east eaves
    add_box(bm, pf, u_w - 0.14, v_s, z_f2, u_w, v_n, z_knee, m_plaster, 2.5)
    add_box(bm, pf, u_e, v_s, z_f2, u_e + 0.14, v_n, z_knee, m_plaster, 2.5)

    # Sloped drywall ceilings from top of knee walls (z=7.69) up to flat collar ceiling (z=9.55)
    u_flat_w = 2.65
    u_flat_e = 7.90
    uv_l = bm.loops.layers.uv.verify()
    for p0, p1, p2, p3 in [
        # West inward-facing slope
        ((u_w, v_s, z_knee), (u_w, v_n, z_knee), (u_flat_w, v_n, z_c2), (u_flat_w, v_s, z_c2)),
        # East inward-facing slope
        ((u_e, v_n, z_knee), (u_e, v_s, z_knee), (u_flat_e, v_s, z_c2), (u_flat_e, v_n, z_c2)),
    ]:
        vs = [bm.verts.new(pf.pt(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = bm.faces.new(vs)
            f.material_index = m_white
            for loop, uv in zip(f.loops, [(0, 0), (6, 0), (6, 1.5), (0, 1.5)]):
                loop[uv_l].uv = uv
        except ValueError:
            pass

    # Flat collar-beam ceiling (z = 9.55..9.70) + technical OSB floor hatch in PODD-15 (st2018.pdf)
    add_box(bm, pf, u_flat_w, v_s, z_c2, u_flat_e, v_n, z_c2 + 0.16, m_white, 2.5)
    add_box(bm, pf, 6.45, 25.45, z_c2 - 0.03, 7.35, 26.35, z_c2 + 0.01, m_oak, 1.0)  # Loft hatch frame

    # =========================================================================
    # 4. PARTITION WALLS & DOORWAY OPENINGS (F2-D20..F2-D16)
    # =========================================================================
    dh = 2.00
    # South end wall closing PODD-14
    add_box(bm, pf, u_w, v_s - 0.14, z_f2, u_e, v_s, z_c2, m_plaster, 2.5)
    # Wall between PODD-14 & PODD-15/PODD-20 (v = 23.20, door F2-D14 at u = 6.50)
    _add_wall_with_doors(bm, pf, "u", 23.20, 0.14, u_w, u_e, z_f2, z_c2, [(6.50, 0.90, z_f2 + dh)], m_plaster, helpers)
    # Corridor wall along u = 4.60 (doors F2-D20 at v=24.45, F2-D17 at v=26.55, F2-D16 at v=28.00)
    _add_wall_with_doors(
        bm, pf, "v", 4.60, 0.14, 23.20, 28.60, z_f2, z_c2,
        [(24.45, 0.90, z_f2 + dh), (26.55, 0.90, z_f2 + dh), (28.00, 0.90, z_f2 + dh)],
        m_plaster, helpers,
    )
    # Dividers between PODD-20/17 (v=25.70) and PODD-17/16 (v=27.40)
    add_box(bm, pf, u_w, 25.63, z_f2, 4.53, 25.77, z_c2, m_plaster, 2.5)
    add_box(bm, pf, u_w, 27.33, z_f2, 4.53, 27.47, z_c2, m_plaster, 2.5)
    # Wall between PODD-15/16 & PODD-18 (v = 28.60, door F2-D18 at u = 6.50)
    _add_wall_with_doors(bm, pf, "u", 28.60, 0.14, u_w, u_e, z_f2, z_c2, [(6.50, 0.90, z_f2 + dh)], m_plaster, helpers)

    # North gable interior wall of PODD-18 (v = 34.42) with TWO OVAL WINDOWS (rx=0.47, rz=0.31 at u=5.28±2.34, z=8.35)
    add_box(bm, pf, u_w, 34.36, z_f2, u_e, 34.50, 7.98, m_plaster, 2.5)  # below ovals
    add_box(bm, pf, u_w, 34.36, 8.72, u_e, 34.50, z_c2, m_plaster, 2.5)  # above ovals
    # Piers between & beside oval windows (u = 2.94 ± 0.47 -> 2.47..3.41; u = 7.62 ± 0.47 -> 7.15..8.09)
    add_box(bm, pf, u_w, 34.36, 7.98, 2.47, 34.50, 8.72, m_plaster, 2.5)
    add_box(bm, pf, 3.41, 34.36, 7.98, 7.15, 34.50, 8.72, m_plaster, 2.5)
    add_box(bm, pf, 8.09, 34.36, 7.98, u_e, 34.50, 8.72, m_plaster, 2.5)
    for ou in (2.94, 7.62):
        add_ring(bm, pf, "u", 34.32, 34.56, ou, 8.35, 0.39, 0.25, 0.49, 0.34, m_oak, segs=18, uv_tile=1.2)
        add_box(bm, pf, ou - 0.40, 34.42, 8.33, ou + 0.40, 34.46, 8.37, m_oak, 1.0)
        add_box(bm, pf, ou - 0.02, 34.42, 8.08, ou + 0.02, 34.46, 8.62, m_oak, 1.0)

    # =========================================================================
    # 5. CONTEMPORARY ATTIC CLASSROOM FURNISHINGS (PODD-14 & PODD-18) & LIGHTING
    #    (PODD-16 & PODD-17 intentionally left clean/neutral per SIWZ 2018!)
    # =========================================================================
    # Whiteboards on interior partition walls
    add_box(bm, pf, 3.60, 23.08, z_f2 + 1.05, 5.60, 23.12, z_f2 + 2.05, m_board, 1.5)  # PODD-14
    add_box(bm, pf, 3.60, 28.68, z_f2 + 1.05, 5.60, 28.72, z_f2 + 2.05, m_board, 1.5)  # PODD-18

    # Simple walkable rows of modern school desks in PODD-14 & PODD-18 (clear of doors & spawn_uv)
    for room_v_rows in ([18.0, 20.5], [30.4, 32.6]):
        for dv in room_v_rows:
            for du in (3.0, 7.5):
                # Desk top + 4 slim legs
                add_box(bm, pf, du - 0.65, dv - 0.30, z_f2 + 0.72, du + 0.65, dv + 0.30, z_f2 + 0.76, m_desk, 1.2)
                for lx in (-0.58, 0.58):
                    for ly in (-0.24, 0.24):
                        add_box(bm, pf, du + lx - 0.02, dv + ly - 0.02, z_f2, du + lx + 0.02, dv + ly + 0.02, z_f2 + 0.72, m_iron, 0.5)
                # Two simple chairs
                for cx in (-0.34, 0.34):
                    cy = dv + 0.44 if dv < 25.0 else dv - 0.44
                    add_box(bm, pf, du + cx - 0.18, cy - 0.16, z_f2 + 0.43, du + cx + 0.18, cy + 0.16, z_f2 + 0.46, m_chair, 0.8)

    # Linear LED ceiling fixtures in PODD-14, PODD-15, PODD-18
    for lu, lv_pos in [(5.28, 18.8), (5.28, 21.4), (6.90, 25.9), (5.28, 30.5), (5.28, 32.8)]:
        add_box(bm, pf, lu - 0.65, lv_pos - 0.08, z_c2 - 0.06, lu + 0.65, lv_pos + 0.08, z_c2 - 0.01, m_lamp, 1.0)
