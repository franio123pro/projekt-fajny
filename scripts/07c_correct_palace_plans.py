"""
07c - Corrected palace plans (ground + first floor), replacing the palace half of 07_vectorize_exact_plans.py.

Reads   data/references/karta_biala/pages/page_20.jpg (ground), page_22.jpg (first floor)
        data/processed/campus_buildings_measured.json, docs/rooms_graph.json (palace frame)
Writes  data/processed/plans/palace_{ground,first}_corrected.json
        data/processed/plans/qa_palace_{ground,first}_corrected.png
Nothing written by 07_vectorize_exact_plans.py is touched.

What is automatic: thick masonry outlines (same ink threshold as script 07).
What is curated by eye from the scans: thin partitions, every opening, room seeds. All of these are in
CROP PIXELS (x, y) of the scan crop used by script 07, so they can be checked on the QA image.
"""
import json
import math
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator
from shapely.geometry import Polygon
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "data/references/karta_biala/pages"
PLANS = ROOT / "data/processed/plans"

# Heights above the courtyard (local z, same zero as script 08). See docs/PLAN_V4_PALACE_WALLS.md.
LEVELS = json.loads("""{
 "z_eave":        {"value": 7.12, "status": "measured",  "source": "LiDAR h_eave_m"},
 "z_ridge":       {"value": 15.09, "status": "measured", "source": "LiDAR h_ridge_m"},
 "z_floor_0":     {"value": 0.35, "status": "assumed",   "source": "script 08"},
 "z_ceiling_0":   {"value": 3.25, "status": "estimated", "source": "z_floor_1 - 0.25 m slab"},
 "z_floor_1":     {"value": 3.50, "status": "estimated", "source": "string course and sills on the elevations, pages 26-28"},
 "z_ceiling_1":   {"value": 6.90, "status": "estimated", "source": "just below the eave"}
}""")
WINDOW_Z = {0: (0.95, 2.70), 1: (4.30, 6.05)}  # estimated from the elevations, absolute local z
DOOR_H = {"interior_door": 2.10, "exterior_entrance": 2.45, "passage": 2.50, "cubicle_door": 2.00}

FLOORS = {
    0: dict(
        name="ground", newel=(1006, 541),
        straight=[(0, 1), (3, 2), (6, 5), (10, 26)], page="page_20.jpg", crop=(0.12, 0.11, 0.94, 0.85), radius=4,
        # scan pixel -> surveyed BDOT10k footprint corner (u, v)
        control=[
            ((105, 158), (51.58, 0.00)), ((99, 1219), (51.58, 35.10)), ((435, 1219), (40.40, 35.18)),
            ((435, 510), (40.37, 12.00)), ((1327, 1179), (10.42, 34.91)), ((1639, 1177), (0.05, 34.93)),
            ((1633, 366), (0.00, 7.74)), ((1398, 365), (7.39, 7.67)), ((1398, 292), (7.40, 5.51)),
            ((1343, 151), (9.84, 0.44)), ((1324, 505), (10.35, 12.34)),
            ((1086, 505), (17.68, 12.25)), ((1086, 567), (17.72, 14.10)), ((1040, 614), (19.39, 15.92)),
            ((971, 614), (21.90, 15.94)), ((937, 570), (23.43, 14.03)),
            ((1275, 872), (11.87, 24.40)), ((1275, 957), (11.84, 27.19)), ((1310, 982), (11.09, 27.99)),
            ((1310, 848), (11.07, 23.42)),
            ((990, 89), (21.57, -1.70)), ((1088, 89), (18.35, -1.68)), ((977, 115), (22.12, -0.71)),
            ((1102, 115), (17.78, -0.71)), ((977, 153), (22.15, 0.30)), ((1103, 152), (17.81, 0.34)), ((1326, 847), (10.36, 23.36)),
        ],
        # (x0, y0, x1, y1, thickness_px, kind, [door gaps along the line])
        partitions=[
            (588, 175, 588, 290, 7, "partition", [(196, 228)]),
            (131, 746, 261, 746, 4, "partition", [(171, 191)]),
            (142, 919, 239, 919, 4, "partition", [(156, 176)]),
            (1516, 895, 1605, 895, 4, "partition", []),
            (1351, 868, 1351, 958, 4, "partition", [(897, 927)]),
            (1129, 435, 1221, 435, 4, "partition", [(1164, 1184)]),
            (1162, 328, 1162, 435, 3, "cubicle", [(338, 358), (374, 394), (410, 430)]),
            (1188, 328, 1188, 435, 3, "cubicle", [(338, 358), (374, 394), (410, 430)]),
            (1129, 367, 1162, 367, 3, "cubicle", []), (1129, 402, 1162, 402, 3, "cubicle", []),
            (1188, 367, 1221, 367, 3, "cubicle", []), (1188, 402, 1221, 402, 3, "cubicle", []),
            (1286, 328, 1286, 482, 3, "cubicle", [(336, 355), (365, 385), (395, 415), (424, 444), (455, 475)]),
            (1286, 360, 1320, 360, 3, "cubicle", []), (1286, 389, 1320, 389, 3, "cubicle", []),
            (1286, 419, 1320, 419, 3, "cubicle", []), (1286, 448, 1320, 448, 3, "cubicle", []),
        ],
        # (x, y, wall axis, half span px, kind, label)
        openings=[
            (901, 165, "u", 28, "exterior_entrance", "E1 Garden entrance"),
            (902, 542, "u", 26, "exterior_entrance", "E2 Main entrance (portal)"),
            (1074, 540, "v", 22, "exterior_entrance", "E3 Staircase turret side door"),
            (1161, 494, "u", 26, "exterior_entrance", "E4 WC door, east"),
            (1267, 494, "u", 23, "exterior_entrance", "E5 WC door, west"),
            (1330, 573, "v", 24, "exterior_entrance", "E6 West wing corridor"),
            (426, 935, "v", 42, "exterior_entrance", "E7 East wing staircase"),
            (1286, 914, "v", 31, "exterior_entrance", "E8 West wing staircase bay"),
            (900, 494, "u", 34, "passage", "Main portal to hall"),
            (979, 494, "u", 27, "passage", "Hall to main staircase"),
            (420, 211, "v", 18, "interior_door", ""), (658, 209, "v", 15, "interior_door", ""),
            (849, 213, "v", 24, "interior_door", ""), (949, 205, "v", 21, "interior_door", ""),
            (1131, 268, "v", 16, "interior_door", ""), (1352, 237, "v", 16, "interior_door", "Tower passage"),
            (177, 314, "u", 21, "interior_door", ""), (324, 313, "u", 22, "interior_door", ""),
            (898, 323, "u", 28, "interior_door", ""), (1033, 323, "u", 16, "interior_door", ""),
            (400, 385, "v", 24, "interior_door", "Through the fireplace wall"),
            (658, 393, "v", 25, "interior_door", ""), (815, 397, "v", 25, "interior_door", ""),
            (1010, 408, "v", 18, "interior_door", ""), (1044, 494, "u", 22, "interior_door", ""),
            (1376, 540, "u", 20, "interior_door", ""), (1473, 573, "v", 17, "interior_door", ""),
            (1421, 658, "u", 26, "interior_door", ""), (1397, 828, "u", 25, "interior_door", ""),
            (1565, 827, "u", 24, "interior_door", ""), (1505, 870, "v", 23, "interior_door", ""),
            (1400, 1001, "u", 19, "interior_door", ""), (1566, 1001, "u", 24, "interior_door", ""),
            (173, 654, "u", 30, "interior_door", ""), (329, 654, "u", 29, "interior_door", ""),
            (269, 688, "v", 17, "interior_door", ""), (180, 825, "u", 14, "interior_door", ""),
            (335, 825, "u", 28, "interior_door", ""), (248, 938, "v", 28, "interior_door", ""),
            (190, 993, "u", 29, "interior_door", ""), (298, 1089, "v", 18, "interior_door", ""),
        ] + [(x, y, a, h, "window", "Check on site: page 27 shows an arched terrace door here" if (x, y) == (200, 170) else "") for x, y, a, h in [
            (200, 170, "u", 32), (332, 170, "u", 29), (477, 170, "u", 27), (554, 170, "u", 26), (624, 170, "u", 26),
            (718, 170, "u", 26), (788, 170, "u", 26), (1017, 96, "u", 17), (1055, 96, "u", 17),
            (985, 139, "v", 17), (1096, 139, "v", 17), (1173, 164, "u", 28), (1276, 164, "u", 28),
            (485, 494, "u", 26), (582, 494, "u", 25), (735, 494, "u", 29), (834, 494, "u", 12), (1098, 494, "u", 18),
            (866, 521, "v", 11),
            (116, 373, "v", 34), (116, 479, "v", 34), (116, 583, "v", 34), (116, 690, "v", 28), (116, 786, "v", 31),
            (116, 890, "v", 36), (114, 1098, "v", 30), (217, 1205, "u", 25), (349, 1205, "u", 23), (421, 740, "v", 23),
            (1410, 378, "u", 25), (1550, 378, "u", 27), (1623, 453, "v", 28), (1623, 579, "v", 26), (1621, 743, "v", 30),
            (1621, 921, "v", 24), (1624, 1077, "v", 25), (1340, 743, "v", 29), (1341, 1079, "v", 25),
            (1424, 1164, "u", 28), (1541, 1164, "u", 26), (1423, 160, "u", 15), (1417, 275, "u", 19)]],
        rooms=[
            ("BIBL", 270, 240, ""), ("SEKR", 500, 240, "stucco"), ("KL-S0", 610, 265, ""), ("5", 750, 250, "stucco"),
            ("OGROD-0", 899, 250, ""), ("GAB-DYR", 1040, 230, "stucco"), ("GAB-W0", 1225, 240, "beams"),
            ("WIEZA-0", 1422, 215, "cross_vault"), ("KOMINK", 200, 500, ""), ("SAL-E0", 540, 390, "stucco"),
            ("DELFT", 735, 400, ""), ("HALL-0", 910, 410, "beams"), ("KOR-0W", 1060, 410, ""),
            ("WC-0A", 1175, 460, ""), ("WC-0C", 1175, 385, ""), ("PORTAL", 900, 520, ""), ("WC-0B", 1255, 400, ""), ("7", 1400, 450, "cross_vault"),
            ("SKLEP-W", 1555, 540, "cross_vault"), ("KOR-W0", 1400, 575, ""), ("MAG-W0", 1390, 625, ""),
            ("P-W1", 1420, 745, ""), ("SKLEP-W2", 1560, 745, "cross_vault"), ("P-W2", 1560, 870, "vault_arches"),
            ("P-W3", 1560, 940, "vault_arches"), ("SCHODY-W", 1390, 890, ""), ("WIATR-W", 1325, 914, ""),
            ("8", 1470, 1090, ""), ("13", 190, 700, ""), ("13A", 190, 785, ""), ("12", 340, 740, ""),
            ("P-E1", 180, 880, ""), ("P-E2", 190, 950, ""), ("SCHODY-E", 350, 900, ""),
            ("SKLEP-E", 210, 1090, "cross_vault"), ("14", 355, 1090, "ribbed_panels"), ("SCHODY-G", 990, 560, ""),
        ],
    ),
    1: dict(
        name="first", newel=(975, 494),
        straight=[(0, 1), (3, 2), (6, 5), (9, 25)], page="page_22.jpg", crop=(0.10, 0.14, 0.93, 0.85), radius=3,
        control=[
            ((81, 110), (51.58, 0.00)), ((67, 1166), (51.58, 35.10)), ((397, 1169), (40.40, 35.18)),
            ((406, 461), (40.37, 12.00)), ((1285, 1144), (10.42, 34.91)), ((1600, 1146), (0.05, 34.93)),
            ((1602, 328), (0.00, 7.74)), ((1369, 327), (7.39, 7.67)), ((1314, 117), (9.84, 0.44)),
            ((1299, 467), (10.35, 12.34)),
            ((1051, 466), (17.68, 12.25)), ((1051, 524), (17.72, 14.10)), ((1008, 576), (19.39, 15.92)),
            ((936, 576), (21.90, 15.94)), ((890, 522), (23.43, 14.03)),
            ((1237, 831), (11.87, 24.40)), ((1237, 917), (11.84, 27.19)), ((1273, 943), (11.09, 27.99)),
            ((1271, 806), (11.07, 23.42)),
            ((962, 53), (21.57, -1.70)), ((1058, 53), (18.35, -1.68)), ((945, 80), (22.12, -0.71)),
            ((1077, 78), (17.78, -0.71)), ((945, 117), (22.15, 0.30)), ((1077, 117), (17.81, 0.34)), ((1293, 805), (10.36, 23.36)),
        ],
        partitions=[
            (562, 133, 562, 247, 6, "partition", [(144, 173)]),
            (824, 133, 824, 277, 5, "partition", [(164, 202)]),
            (967, 292, 967, 446, 5, "partition", [(349, 400)]),
            (1206, 338, 1304, 338, 5, "partition", [(1278, 1301)]),
            (1206, 396, 1304, 396, 5, "partition", [(1208, 1232)]),
            (1313, 288, 1369, 288, 6, "partition", []), (1366, 260, 1366, 328, 5, "partition", [(266, 280, "window"), (299, 315, "window")]),
            (1365, 478, 1365, 570, 6, "partition", [(510, 531)]), (1362, 567, 1413, 567, 6, "partition", []),
            (1411, 567, 1411, 608, 6, "partition", []),
            (1473, 798, 1473, 954, 5, "partition", [(867, 890)]), (1473, 832, 1556, 832, 4, "partition", [(1500, 1519)]),
            (1473, 911, 1586, 911, 3, "cubicle", [(1479, 1496), (1504, 1524), (1533, 1552), (1561, 1580)]),
            (1499, 911, 1499, 954, 3, "cubicle", []), (1528, 911, 1528, 954, 3, "cubicle", []),
            (1556, 911, 1556, 954, 3, "cubicle", []),
            (213, 700, 213, 764, 3, "partition", []), (341, 465, 341, 600, 4, "partition", [(569, 596)]),
            (335, 775, 382, 775, 4, "partition", [(339, 377)]), (270, 1081, 377, 1081, 4, "partition", [(274, 299)]),
        ],
        openings=[
            (1006, 455, "u", 24, "passage", "Main staircase to hall"),
            (391, 170, "v", 23, "interior_door", ""), (621, 160, "v", 19, "interior_door", ""),
            (1207, 186, "v", 22, "interior_door", ""), (1331, 160, "v", 17, "interior_door", "Tower"),
            (272, 263, "u", 27, "interior_door", ""), (723, 279, "u", 22, "interior_door", ""),
            (859, 280, "u", 24, "interior_door", ""), (1145, 283, "u", 24, "interior_door", ""),
            (350, 362, "v", 22, "interior_door", ""), (389, 362, "v", 22, "interior_door", ""),
            (617, 367, "v", 23, "interior_door", ""), (1203, 368, "v", 22, "interior_door", ""),
            (1307, 372, "v", 18, "interior_door", ""), (1315, 271, "v", 12, "interior_door", ""),
            (1308, 305, "v", 14, "interior_door", ""), (1327, 607, "u", 18, "interior_door", ""),
            (1351, 794, "u", 17, "interior_door", ""), (1347, 956, "u", 17, "interior_door", ""),
            (220, 673, "v", 23, "interior_door", ""), (252, 604, "u", 15, "interior_door", ""),
            (218, 891, "v", 25, "interior_door", ""), (316, 943, "u", 25, "interior_door", ""),
        ] + [(x, y, a, h, "window", "") for x, y, a, h in [
            (177, 123, "u", 27), (301, 123, "u", 28), (447, 124, "u", 25), (532, 124, "u", 22), (593, 124, "u", 23),
            (690, 126, "u", 26), (758, 126, "u", 25), (869, 127, "u", 28), (1145, 127, "u", 28), (1243, 127, "u", 27),
            (1390, 128, "u", 22), (991, 62, "u", 17), (1027, 62, "u", 17), (952, 101, "v", 13), (1069, 101, "v", 13),
            (453, 453, "u", 25), (550, 453, "u", 25), (707, 454, "u", 36), (851, 454, "u", 25), (1129, 455, "u", 27),
            (1248, 455, "u", 27), (972, 564, "u", 30), (90, 325, "v", 26), (89, 433, "v", 27), (87, 534, "v", 27),
            (86, 641, "v", 28), (85, 738, "v", 29), (84, 842, "v", 31), (82, 1048, "v", 30), (182, 1154, "u", 28),
            (311, 1154, "u", 26), (395, 530, "v", 27), (393, 698, "v", 28), (390, 896, "v", 28), (387, 1053, "v", 25),
            (1412, 335, "u", 25), (1519, 335, "u", 26), (1594, 411, "v", 25), (1594, 549, "v", 25), (1594, 726, "v", 24),
            (1593, 880, "v", 23), (1592, 1033, "v", 28), (1306, 537, "v", 23), (1301, 702, "v", 22), (1293, 1040, "v", 22),
            (1249, 872, "v", 30), (1378, 1134, "u", 25), (1496, 1135, "u", 28)]],
        rooms=[
            ("23", 250, 190, ""), ("17", 480, 200, ""), ("KL-S1", 598, 155, ""), ("15", 720, 200, ""),
            ("HIST", 1010, 200, "stucco"), ("16", 1260, 210, "stucco"), ("WIEZA-1", 1400, 170, ""),
            ("INF", 200, 480, ""), ("INF-Z", 365, 530, ""), ("KOMIN-1", 370, 362, ""), ("24", 500, 360, "stucco"),
            ("18", 790, 360, ""), ("HALL-1", 1090, 370, ""), ("KOR-1A", 1255, 315, ""), ("KOR-1B", 1255, 367, ""),
            ("KOR-1C", 1255, 425, ""), ("LACZ-1A", 1342, 274, ""), ("LACZ-1B", 1335, 305, ""),
            ("20", 1450, 410, ""), ("21", 1480, 530, ""), ("21-P", 1335, 540, ""), ("22", 1400, 690, ""),
            ("SCHODY-W1", 1390, 850, ""), ("ZAP-W1", 1530, 870, ""), ("22a", 1450, 1040, ""),
            ("25", 145, 680, ""), ("P-E3", 300, 690, ""), ("P-E4", 150, 850, ""), ("SCHODY-E1", 320, 870, ""),
            ("PN", 180, 1030, "stucco"), ("PN-Z", 320, 1115, ""), ("SCHODY-G1", 970, 520, ""),
        ],
    ),
}


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def masonry_mask(gray, radius):
    dark = (gray < 125).astype(np.uint8) * 255
    core = cv2.morphologyEx(dark, cv2.MORPH_OPEN, disc(radius))
    rec = cv2.bitwise_and(cv2.dilate(core, disc(2)), dark)
    # pinholes in the photocopied ink are not holes in the wall
    inv = cv2.bitwise_not(rec)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 40:
            rec[lab == i] = 255
    n, lab, st, ctr = cv2.connectedComponentsWithStats(rec, connectivity=8)
    h, w = gray.shape
    out = np.zeros_like(rec)
    for i in range(1, n):
        cx, cy = ctr[i][0] / w, ctr[i][1] / h
        if st[i, cv2.CC_STAT_AREA] < 80 or (0.28 < cx < 0.72 and 0.50 < cy < 0.85 and st[i, cv2.CC_STAT_AREA] < 4000):
            continue
        out[lab == i] = 255
    return out


def run_at(line, c):
    """[start, end) of the solid run containing index c, or None."""
    if c < 0 or c >= len(line) or not line[c]:
        return None
    a = b = c
    while a > 0 and line[a - 1]:
        a -= 1
    while b < len(line) and line[b]:
        b += 1
    return a, b


# Wall faces (across the wall, px) where the jambs meet a cross wall and cannot be read automatically.
FACES = {(902, 542): (537, 548), (900, 494): (482, 506), (979, 494): (482, 506), (400, 385): (371, 429),
         (1098, 494): (481, 506), (1315, 271): (1312, 1320), (1308, 305): (1304, 1312), (866, 521): (858, 874),
         (1017, 96): (89, 104), (1055, 96): (89, 104), (985, 139): (977, 992), (1096, 139): (1088, 1103),
         (1624, 1077): (1609, 1638), (834, 494): (481, 506), (972, 564): (540, 578), (421, 740): (407, 435)}
# Masonry the scan prints too faintly to detect: (floor) -> pixel rectangles
PATCHES = {0: [(1576, 1171, 1614, 1178), (1609, 1100, 1615, 1178)], 1: [(120, 764, 177, 771)]}


def opening_gap(mask, x, y, axis, half):
    """Pixels of the gap between the two jambs, bounded by the two wall faces."""
    m = mask if axis == "u" else mask.T
    s, t = (x, y) if axis == "u" else (y, x)          # s = along the wall, t = across it
    faces = []
    for side in (-1, 1):
        for off in range(half, half + 14):
            hits = [r for d in range(-14, 15) if (r := run_at(m[:, s + side * off] > 0, t + d))]
            hits = [r for r in hits if r[1] - r[0] >= 6]
            if hits:
                faces.append(min(hits, key=lambda r: r[1] - r[0]))
                break
    if (x, y) in FACES:
        faces = [FACES[(x, y)]]
    if not faces:
        raise ValueError(f"no jambs next to opening at {(x, y)}")
    t0, t1 = min(faces, key=lambda r: r[1] - r[0])
    gap = np.zeros_like(m)
    gap[t0:t1, s - half - 3:s + half + 4] = 255
    gap[m > 0] = 0
    band = gap.copy()
    band[t0:t1, s - half - 3:s + half + 4] = 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(gap, connectivity=4)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 12]
    if not keep:
        raise ValueError(f"no gap at {(x, y)}")
    gap = np.isin(lab, keep).astype(np.uint8) * 255
    # window sash lines are ink too: close over them so the gap is one piece
    gap = cv2.morphologyEx(gap, cv2.MORPH_CLOSE, np.ones((7, 3), np.uint8)) & band
    clear = int(min(np.count_nonzero(row) for row in gap[t0:t1] if row.any()))
    return (gap if axis == "u" else gap.T), clear, t1 - t0


def face_px(walls, p0, p1, f):
    """Outer wall face near the point a fraction f along the facade p0 -> p1 (snaps across the facade by up to 8 px)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    c = p0 + f * (p1 - p0)
    along_y = abs(p1[1] - p0[1]) > abs(p1[0] - p0[0])
    k = 0 if along_y else 1
    h, w = walls.shape
    inside = None
    for sgn in (1, -1):                          # which side is masonry
        q = c.copy()
        q[k] += 9 * sgn
        a, b = int(q[1]), int(q[0])
        win = walls[max(0, a - 40):a + 40, b] if along_y else walls[a, max(0, b - 40):b + 40]
        if np.count_nonzero(win) > 20:
            inside = sgn
            break
    if inside is None:
        return tuple(c)
    hits = []
    for d in range(-40, 41, 4):
        for off in range(-8, 9):
            q = c.copy()
            q[k] += off * inside
            q[1 - k] += d
            if walls[int(round(q[1])), int(round(q[0]))]:
                hits.append(off)
                break
    if hits:
        c[k] += float(np.median(hits)) * inside
    return tuple(c)


def main():
    for floor, cfg in FLOORS.items():
        img = cv2.imread(str(PAGES / cfg["page"]))
        H, W = img.shape[:2]
        a, b, c, d = cfg["crop"]
        crop = img[int(H * b):int(H * d), int(W * a):int(W * c)]
        walls = masonry_mask(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), cfg["radius"])
        for x0, y0, x1, y1 in PATCHES[floor]:
            walls[y0:y1 + 1, x0:x1 + 1] = 255
        gaps_px = [opening_gap(walls, *o[:4]) for o in cfg["openings"]]
        for g, _, _ in gaps_px:
            walls[g > 0] = 0

        control = list(cfg["control"])
        for i, j in cfg["straight"]:             # long facades are straight in the survey: pin them midway too
            (p0, q0), (p1, q1) = cfg["control"][i], cfg["control"][j]
            for f in (0.25, 0.5, 0.75):
                control.append((face_px(walls, p0, p1, f), tuple(np.array(q0) + f * (np.array(q1) - np.array(q0)))))
        px = np.array([p for p, _ in control], float)
        uv = np.array([q for _, q in control], float)
        A = np.c_[px, np.ones(len(px))]
        aff, *_ = np.linalg.lstsq(A, uv, rcond=None)
        res = uv - A @ aff
        warp = RBFInterpolator(px / 1000, res, kernel="thin_plate_spline", smoothing=2e-3, degree=1)

        def to_uv(pts):
            pts = np.atleast_2d(np.asarray(pts, float))
            return np.c_[pts, np.ones(len(pts))] @ aff + warp(pts / 1000)

        fit = np.hypot(*(to_uv(px) - uv).T)
        m_per_px = math.sqrt(abs(np.linalg.det(aff[:2])))

        def polys(mask, eps=1.3, min_area=0.02):
            out = []
            cs, hi = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
            for i, cnt in enumerate(cs):
                if hi[0][i][3] != -1:
                    continue
                ring = cv2.approxPolyDP(cnt, eps, True)
                if len(ring) < 3:
                    continue
                holes, j = [], hi[0][i][2]
                while j != -1:
                    h = cv2.approxPolyDP(cs[j], eps, True)
                    if len(h) >= 3 and cv2.contourArea(cs[j]) >= 40:
                        holes.append(to_uv(h[:, 0]))
                    j = hi[0][j][0]
                g = make_valid(Polygon(to_uv(ring[:, 0]), holes))
                for p in getattr(g, "geoms", [g]):
                    if p.geom_type == "Polygon" and p.area >= min_area:
                        out.append({
                            "exterior": [[round(x, 3), round(y, 3)] for x, y in p.exterior.coords[:-1]],
                            "holes": [[[round(x, 3), round(y, 3)] for x, y in r.coords[:-1]] for r in p.interiors],
                            "area_m2": round(p.area, 3)})
            return out

        openings, closed, thin_all = [], walls.copy(), np.zeros_like(walls)

        def add(kind, label, axis, gap, clear_px, thick_px, height=None):
            shape = polys(gap, eps=1.0)
            if not shape:
                raise ValueError(f"empty opening {label or kind}")
            shape = max(shape, key=lambda s: s["area_m2"])
            q = np.array(shape["exterior"])
            z0, z1 = WINDOW_Z[floor] if kind == "window" else (
                LEVELS[f"z_floor_{floor}"]["value"], LEVELS[f"z_floor_{floor}"]["value"] + DOOR_H[kind])
            cen = Polygon(q).centroid
            openings.append({
                "id": f"F{floor}-{len(openings) + 1:03d}", "kind": kind, "label": label, "axis": axis,
                "center_uv": [round(cen.x, 3), round(cen.y, 3)],
                "box_uv": [round(float(v), 3) for v in (*q.min(0), *q.max(0))],
                "gap_polygon_uv": shape["exterior"],
                "width_m": round(clear_px * m_per_px, 2), "wall_thickness_m": round(thick_px * m_per_px, 2),
                "z_bottom": z0, "z_top": round(z1, 2)})

        for (x, y, axis, half, kind, label), (gap, clear, thick) in zip(cfg["openings"], gaps_px):
            add(kind, label, axis, gap, clear, thick)
            closed |= gap
        thin = {"partition": np.zeros_like(walls), "cubicle": np.zeros_like(walls)}
        for x0, y0, x1, y1, t, kind, gaps in cfg["partitions"]:
            horiz = y0 == y1
            lo, hi = -(t // 2), t - t // 2
            solid = np.zeros_like(walls)
            if horiz:
                solid[y0 + lo:y0 + hi, x0:x1 + 1] = 255
            else:
                solid[y0:y1 + 1, x0 + lo:x0 + hi] = 255
            for ga, gb, *gk in gaps:
                gap = np.zeros_like(walls)
                if horiz:
                    gap[y0 + lo:y0 + hi, ga:gb] = 255
                else:
                    gap[ga:gb, x0 + lo:x0 + hi] = 255
                solid[gap > 0] = 0
                add(gk[0] if gk else "cubicle_door" if kind == "cubicle" else "interior_door", "", "u" if horiz else "v", gap, gb - ga, t)
                closed |= gap
            solid[walls > 0] = 0
            thin[kind] |= solid
            thin_all |= solid
        closed |= thin_all

        rooms = []
        free = cv2.bitwise_not(cv2.dilate(closed, np.ones((3, 3), np.uint8)))
        n, lab, st, _ = cv2.connectedComponentsWithStats(free, connectivity=4)
        outside = lab[2, 2]
        used = {}
        for code, x, y, ceiling in cfg["rooms"]:
            i = lab[y, x]
            if i == 0 or i == outside or i in used:
                raise ValueError(f"floor {floor}: room {code} is on a wall, outside, or merged with {used.get(i)}")
            used[i] = code
            m = cv2.dilate((lab == i).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
            dist = cv2.distanceTransform(cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1]
            _, r, _, loc = cv2.minMaxLoc(dist)
            p = max(polys(m), key=lambda s: s["area_m2"])
            area = p["area_m2"]
            s = to_uv([loc])[0]
            rooms.append({"code": code, "area_m2": round(area, 2), "ceiling": ceiling or "flat",
                          "spawn_uv": [round(float(v), 3) for v in s], "clearance_r_m": round(r * m_per_px, 2),
                          "polygon_uv": p["exterior"]})
        unnamed = [(i, round(float(st[i, 4]) * m_per_px ** 2, 1), [int(v) for v in st[i, :4]])
                   for i in range(1, n) if i != outside and i not in used and st[i, 4] * m_per_px ** 2 > 1.0]

        counts = {k: sum(o["kind"] == k for o in openings) for k in
                  ("exterior_entrance", "passage", "interior_door", "cubicle_door", "window")}
        nx, ny = cfg["newel"]
        ring = []
        for deg in range(20, 161, 5):            # north half of the apse, scan y grows to the north
            t = 8
            while not walls[int(round(ny + t * math.sin(math.radians(deg)))), int(round(nx + t * math.cos(math.radians(deg))))]:
                t += 0.5
                if t > 80:
                    break
            if t <= 80:
                ring.append(t)
        n_uv = to_uv([cfg["newel"]])[0]
        stair = {"room": f"SCHODY-G{'1' if floor else ''}", "newel_uv": [round(float(v), 2) for v in n_uv],
                 "r_inner_m": 0.15, "r_outer_m": round(float(np.percentile(ring, 10)) * m_per_px - 0.03, 2),
                 "note": "lower flight on the east side, turns 180 deg along the apse, upper flight on the west side"}
        out = {
            "main_staircase": stair, "building": "palac", "floor": floor, "source_scan": cfg["page"], "generator": Path(__file__).name,
            "calibration": {"method": "affine + thin-plate warp to surveyed BDOT10k footprint corners",
                            "control_points": len(px), "affine_residual_max_m": round(float(np.hypot(*res.T).max()), 3),
                            "residual_mean_m": round(float(fit.mean()), 3), "residual_max_m": round(float(fit.max()), 3)},
            "levels_z": LEVELS, "window_z_status": "estimated from hand-drawn elevations, pages 26-28",
            "stats": {**counts, "rooms": len(rooms)},
            "wall_polygons": polys(walls), "partition_polygons": polys(thin["partition"], 1.0, 0.01),
            "cubicle_polygons": polys(thin["cubicle"], 1.0, 0.01), "openings": openings, "rooms": rooms}
        (PLANS / f"palace_{cfg['name']}_corrected.json").write_text(
            json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")

        vis = crop.copy()
        tint = vis.copy()
        tint[walls > 0] = (60, 60, 200)
        tint[thin_all > 0] = (200, 0, 200)
        colors = {"exterior_entrance": (0, 140, 0), "passage": (0, 190, 190), "interior_door": (60, 210, 90),
                  "cubicle_door": (150, 220, 170), "window": (235, 130, 30)}
        k = 0
        for o, (gap, _, _) in zip(cfg["openings"], gaps_px):
            tint[gap > 0] = colors[o[4]]
        for x0, y0, x1, y1, t, kind, gaps in cfg["partitions"]:
            for ga, gb, *gk in gaps:
                p, q = ((ga, y0 - 2), (gb, y0 + 2)) if y0 == y1 else ((x0 - 2, ga), (x0 + 2, gb))
                cv2.rectangle(tint, p, q, colors[gk[0] if gk else "cubicle_door" if kind == "cubicle" else "interior_door"], -1)
        vis = cv2.addWeighted(tint, 0.75, vis, 0.25, 0)
        for (code, x, y, _), r in zip(cfg["rooms"], rooms):
            cv2.putText(vis, f"{code} {r['area_m2']:.0f}", (x - 28, y), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (160, 0, 0), 1, cv2.LINE_AA)
        for x, y, axis, half, kind, label in cfg["openings"]:
            if kind == "exterior_entrance":
                cv2.putText(vis, label[:2], (x - 10, y + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.imwrite(str(PLANS / f"qa_palace_{cfg['name']}_corrected.png"), vis)
        print(cfg["name"], out["calibration"], out["stats"], stair, "unnamed areas:", unnamed)


if __name__ == "__main__":
    main()
