"""Checks the corrected palace plans against the surveyed footprint and the scans' own facts."""
import json
from collections import deque
from pathlib import Path

import pytest
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
PLANS = ROOT / "data/processed/plans"
SHARED_STAIR = {"newel_uv": (20.54, 13.10), "r_outer_m": 1.65}  # used by docs/PLAN_V4_PALACE_WALLS.md


def load(name):
    p = json.loads((PLANS / f"palace_{name}_corrected.json").read_text(encoding="utf-8"))
    p["W"] = unary_union([Polygon(w["exterior"], w["holes"]).buffer(0)
                          for k in ("wall_polygons", "partition_polygons", "cubicle_polygons") for w in p[k]])
    return p


@pytest.fixture(scope="module", params=["ground", "first"])
def plan(request):
    return load(request.param)


def footprint():
    b = next(b for b in json.loads((ROOT / "data/processed/campus_buildings_measured.json").read_text(encoding="utf-8")) if b["is_palace"])
    t = json.loads((ROOT / "docs/rooms_graph.json").read_text(encoding="utf-8"))["palace_transform"]
    ox, oy, _ = t["origin_world"]
    return Polygon([((x - ox) * t["vx"][0] + (y - oy) * t["vx"][1], (x - ox) * t["vy"][0] + (y - oy) * t["vy"][1])
                    for x, y in b["footprint"]])


def test_walls_sit_on_surveyed_footprint(plan):
    # The tower (u 5..10, v < 6) is not part of the BDOT10k palace footprint.
    tower = box(4.0, -1.0, 10.2, 5.8)
    portal = box(22.5, 11.9, 27.0, 15.0)
    outside = plan["W"].difference(footprint().buffer(0.35)).difference(tower).difference(portal)
    assert outside.area < 0.5
    assert plan["calibration"]["residual_max_m"] <= 0.15


def test_long_facades_are_straight(plan):
    def face(line, i):
        return plan["W"].intersection(LineString(line)).bounds[i]
    for v in (12.9, 15.8, 18.6, 21.9, 28.2, 29.4, 33.0):
        w = [face([(-2, v + d), (4, v + d)], 0) for d in (-0.5, 0, 0.5)]
        w = [x for x in w if x == x]  # nan = the line runs through a window
        e = [face([(47.5, v + d), (54, v + d)], 2) for d in (-0.5, 0, 0.5)]
        e = [x for x in e if x == x]
        assert abs(min(w) - 0.03) < 0.25 and abs(max(e) - 51.58) < 0.25, (v, w, e)


def test_openings_are_real_gaps(plan):
    for o in plan["openings"]:
        gap = Polygon(o["gap_polygon_uv"]).buffer(0)
        assert gap.intersection(plan["W"]).area < 0.12 * gap.area + 0.01, o["id"]
        assert 0.35 <= o["width_m"] <= 2.6, (o["id"], o["width_m"])
        u, v = o["center_uv"]
        r = 0.5 * max(o["box_uv"][2] - o["box_uv"][0], o["box_uv"][3] - o["box_uv"][1]) + 0.35
        ends = [Point(u - r, v), Point(u + r, v)] if o["axis"] == "u" else [Point(u, v - r), Point(u, v + r)]
        assert all(e.buffer(0.3).intersects(plan["W"]) for e in ends), f"{o['id']} has no jamb"
    polys = [Polygon(o["gap_polygon_uv"]).buffer(0) for o in plan["openings"]]
    assert all(polys[i].intersection(polys[j]).area < 0.02 for i in range(len(polys)) for j in range(i))


def test_eight_entrances_on_ground_floor():
    kinds = [o["kind"] for o in load("ground")["openings"]]
    assert kinds.count("exterior_entrance") == 8  # triangles on page_20.jpg


def test_every_room_is_reachable():
    links, rooms = {}, []
    for name in ("ground", "first"):
        p = load(name)
        polys = {r["code"]: Polygon(r["polygon_uv"]).buffer(0) for r in p["rooms"]}
        rooms += list(polys)
        for o in p["openings"]:
            if o["kind"] == "window":
                continue
            near = [c for c, q in polys.items() if q.distance(Polygon(o["gap_polygon_uv"]).buffer(0)) < 0.12]
            if o["kind"] == "exterior_entrance":
                near.append("OUTSIDE")
            for a in near:
                links.setdefault(a, set()).update(near)
    for a, b in [("SCHODY-G", "SCHODY-G1"), ("SCHODY-E", "SCHODY-E1"), ("SCHODY-W", "SCHODY-W1"), ("KL-S0", "KL-S1")]:
        links.setdefault(a, set()).add(b)
        links.setdefault(b, set()).add(a)
    seen, todo = {"OUTSIDE"}, deque(["OUTSIDE"])
    while todo:
        for n in links.get(todo.popleft(), ()):
            if n not in seen:
                seen.add(n)
                todo.append(n)
    unreachable = set(rooms) - seen
    assert not unreachable, unreachable


def test_timetable_rooms_present():
    codes = {r["code"] for n in ("ground", "first") for r in load(n)["rooms"]}
    need = {"5", "7", "8", "12", "13", "14", "15", "16", "17", "18", "20", "21", "22", "22a", "23", "24", "25"}
    assert need <= codes


def test_staircase_clears_the_walls_on_both_floors():
    c, r = SHARED_STAIR["newel_uv"], SHARED_STAIR["r_outer_m"]
    half = Point(c).buffer(r).intersection(box(0, c[1] + 0.35, 52, 40))
    for name in ("ground", "first"):
        assert half.intersection(load(name)["W"]).area < 0.12, name


def test_floors_line_up():
    a, b = load("ground")["W"], load("first")["W"]
    for line in (LineString([(-2, 30.0), (12, 30.0)]), LineString([(38, 30.0), (54, 30.0)]), LineString([(35.0, -3), (35.0, 1.0)]),
                 LineString([(32.0, 11.5), (32.0, 14)])):
        ga, gb = a.intersection(line).bounds, b.intersection(line).bounds
        assert max(abs(x - y) for x, y in zip(ga, gb)) < 0.30, (ga, gb)
