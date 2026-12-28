> **Archiwum.** Dokument opisuje poprzedni model, nie zawartość tej gałęzi. Aktualne ustalenia są w [USTALENIA.md](../USTALENIA.md), a plan w [PLAN_BUDOWY_BLENDER.md](../PLAN_BUDOWY_BLENDER.md).

# Plan V4: palace walls, doors and stairs

Date: 2026-12-28. Replaces the palace part (Task 1, and the palace half of Task 3) of `HANDOFF_BLENDER_V3_EXACT_WALLS.md`.
Status: the plan data is corrected and checked. **The Blender model, the room graph and the web app have not been changed yet.**

## 1. What to build from

| File | Content |
| :--- | :--- |
| `data/processed/plans/palace_ground_corrected.json` | Ground floor walls, partitions, openings, rooms |
| `data/processed/plans/palace_first_corrected.json` | First floor, same structure |
| [`qa_palace_ground_corrected.png`](../plany/qa_palace_ground_corrected.png), [`qa_palace_first_corrected.png`](../plany/qa_palace_first_corrected.png) | The data drawn over the scans, for checking by eye |
| [`preview_palace_ground_corrected.png`](../plany/preview_palace_ground_corrected.png) | Test build of the ground floor walls in Blender, cut open at the top |
| `scripts/07c_correct_palace_plans.py` | Regenerates the two JSON files and the two QA images |
| `tests/test_palace_plans_corrected.py` | 11 checks on the data |

Do not use `palace_ground_exact.json` or `palace_first_exact.json` any more. They are kept only for comparison.

To move a door or a partition, edit the pixel lists at the top of `07c_correct_palace_plans.py`, run it, and look at the QA image.

### Images

Red: walls. Purple: thin partitions. Dark green (E1-E8): entrances. Light green: interior doors. Blue: windows. Yellow: open passages. Numbers after room codes are areas in m2.

**Ground floor**

![Ground floor plan over the page 20 scan](../plany/qa_palace_ground_corrected.png)

**First floor**

![First floor plan over the page 22 scan](../plany/qa_palace_first_corrected.png)

**Ground floor walls, test build in Blender**

![Ground floor walls in 3D](../plany/preview_palace_ground_corrected.png)

## 2. What changed from Gemini's data

| Topic | Before | Now |
| :--- | :--- | :--- |
| Position | Stretched to one bounding box; south facade 0.3-0.4 m off | Fitted to the surveyed footprint corners (BDOT10k). Fit error: 0.03 m on average, 0.12 m at most |
| Ground floor entrances | 6 claimed, 10 records, 2 real ones stored as windows, 1 missing | 8, matching the 8 triangles on page 20 |
| Interior doors | 121 records, about half false | 69 (36 ground, 33 first), each placed by eye from the scan, plus 15 WC cubicle doors |
| Windows | 43 and 49, some false or missing | 42 and 50. Facade counts were compared with the elevations on pages 26-28 |
| Thin partitions | Erased | Restored. Sala 15 / Sala Historyczna and Sala 18 / upper hall are separate again; Sala 21 has its label |
| Main staircase | Centre (20.6, 13.6), radius 2.35 m, cuts into the wall | Centre (20.54, 13.10), radius 1.65 m, clears the walls on both floors |
| Eaves | 7.75 m | 7.12 m (LiDAR) |
| Vaults | Included Sala 8 and the west hall | Only rooms with vault lines on pages 20 and 23 |

### The 8 entrances (u, v in metres)

| No. | Where | Centre | Clear width |
| :--- | :--- | :--- | :--- |
| E1 | Garden | 24.80, 0.70 | 1.50 |
| E2 | Main portal | 24.66, 13.03 | 1.60 |
| E3 | Staircase turret, side door | 18.15, 13.34 | 1.00 |
| E4 | WC, east door | 15.34, 11.83 | 0.97 |
| E5 | WC, west door | 12.05, 11.89 | 0.87 |
| E6 | West wing corridor | 10.17, 14.49 | 1.27 |
| E7 | East wing staircase | 40.92, 25.87 | 1.30 |
| E8 | West wing staircase, in the bay | 11.55, 25.75 | 1.70 |

## 3. Heights

Local z, with 0 at the courtyard, as in script 08. They are stored in `levels_z` in both JSON files.

| Level | Value | How sure |
| :--- | :--- | :--- |
| Eaves | 7.12 | Measured (LiDAR) |
| Main ridge | 15.09 | Measured (LiDAR) |
| Ground floor | 0.35 | Assumed, taken from script 08 |
| First floor | 3.50 | **Estimate** from the string course and window sills on pages 26-28 |
| Ceilings | 3.25 and 6.90 | **Estimate**, follows from the two above |
| Window sill to head, ground | 0.95 to 2.70 | **Estimate** from pages 26-28 |
| Window sill to head, first | 4.30 to 6.05 | **Estimate** from pages 26-28 |

The three elevations are hand tracings of a 1954 survey and differ from each other by up to about 0.4 m, so treat the estimates as +/- 0.3 m.
**One site measurement fixes most of this:** count the risers of one staircase from the ground floor to the first floor and measure one riser.

## 4. Build steps

### Step 1: walls (`scripts/08_model_palace_1to1.py`)

1. Remove the palace `add_wall_with_openings` calls, the hand-placed interior walls, and the turret, erker and bay wall boxes.
2. Use `add_extruded_wall_poly_uv` from the V3 handoff. It was run in Blender 5.3.1 on this data and every solid came out closed, with the right volume.
   - `wall_polygons`: ground floor from -0.60 to 3.50, first floor from 3.50 to 7.12.
   - `partition_polygons`: from floor to ceiling of their storey.
   - `cubicle_polygons`: 2.00 m high.
3. Weld vertices (`remove_doubles`, 0.0001) and recalculate normals after the conversion. The raw conversion leaves the caps unwelded.
4. Outer and inner walls are joined in the same polygons, so one material per object is not enough. For each vertical face, test a point 0.10 m in front of it: inside a `rooms` polygon means interior paint, otherwise exterior plaster. Split into `Palace_Exterior_Shell` and `Palace_Interiors_1to1` by the same test. `verify_blender_scenes.py` needs both names.

### Step 2: openings

For each entry in `openings`, use `gap_polygon_uv`, which follows the splayed reveals. Do not use `box_uv` for masonry.

- Fill below `z_bottom` and above `z_top` with wall. Skip this for `cubicle_door`.
- `window`: add the frame, glass and surround, `width_m` wide.
- `exterior_entrance`: add steps outside so that no single rise exceeds 0.32 m, the player's step limit. Register the door in `palace_doors.json`.
- `interior_door`: register the door in `palace_doors.json`.
- `passage`: open, no door leaf.
- `cubicle_door`: a simple leaf, not interactive.

28 doors are narrower than 0.9 m on the drawing. `test_project_verification.py` rejects those, so lower its limit to 0.5 m. Do not widen the doors.

The narrowest are 0.5 to 0.7 m and the player is 0.68 m wide (`playerRadius = 0.34`). Set `playerRadius` to about 0.22 or those doors cannot be walked through.

### Step 3: roofs and details to move with the walls

- Change the hard-coded `z_eave = 7.75` to 7.12 and `z_f1 = 4.15` to 3.50, and replace the literal heights that follow from them (3.92, 3.88, 7.64 and similar).
- Keep the ridges at 15.05 (main) and 13.85 (wings). The roofs become slightly steeper.
- Keep the turret, erker, gables, dormers and portal, but check each against the new wall faces.
- Remove the south-east terrace and its balustrade, which V3 says to keep. According to the heritage card it was demolished between 1954 and 1983.

### Step 4: main staircase (SCHODY-G)

- 20 risers of 0.1575 m, from z = 0.35 to 3.50. The count is an estimate; the drawings show about 21.
- Centre (20.54, 13.10), inner radius 0.15 m, outer radius 1.65 m.
- Lower flight on the east side starting at the hall, a 180 degree turn along the apse, upper flight on the west side ending at the upper hall.
- Cut the first-floor slab to the `SCHODY-G1` room polygon.
- Also cut the slab over the stairs in `SCHODY-E1`, `SCHODY-W1` and `KL-S1`. The small stair `KL-S0` / `KL-S1` was missing from the V3 plan.

### Step 5: ceilings

Each room has a `ceiling` value. Cross vaults: `WIEZA-0`, `7`, `SKLEP-W` (two bays), `SKLEP-W2`, `SKLEP-E`. `P-W2` and `P-W3` only show vault arches at the ends. `14` has a ribbed panel pattern, not a cross vault.

### Step 6: room graph and web app

1. Read palace `polygon_uv`, `area_m2` and `spawn_uv` from the corrected files in `07_build_blueprints_and_rooms_graph.py`. Build `connected_to` from the openings.
2. Keep the existing room ids. Two codes now mean a smaller space: `KOR-W0` is only the corridor behind E6, and `SKLEP-W` is the vaulted room west of it. The room between that corridor and the west staircase is new, `P-W1`.
3. Codes starting with `P-`, `KL-`, `KOR-1`, `LACZ-`, `MAG-`, `WIATR-` and `ZAP-` are working names for rooms the drawings do not name.
4. In `main.ts`, replace the fixed teleport positions with the new spawn points.
5. The minimap uses page 23 and page 25 with fixed margins in `HudManager.ts`. If the image changes, those margins must change too.

## 5. Done when

1. `pytest tests/test_palace_plans_corrected.py` passes (11 checks).
2. `test_project_verification.py` and `verify_blender_scenes.py` pass, with the door limit changed as above.
3. A top view of the finished model, cut at 1.5 m above each floor, matches the two QA images.
4. In the web app the player can enter through all 8 entrances and walk up the main staircase.

## 6. Still uncertain

- **The floor plans are based on a 1983 survey.** Pages 20 and 22 are corrected tracings of it, made for the heritage card of November 2000 (list of illustrations, page 15). The card does not say what was corrected, so changes after 1983 may be missing and changes after 2000 certainly are.
- **Pages 23, 25 and the elevations on pages 26-28 are tracings of a 1954 survey.** Use them for vaults, ceilings and heights. Where they disagree with pages 20 and 22 about a door, window or partition, follow pages 20 and 22.
- **Library, easternmost south opening: settled, it is a window.** Page 27 shows the 1954 terrace door. The card says the south-east terrace was removed between 1954 and 1983 and its door was bricked up into a window. Ignore the "Check on site" label on this opening in the JSON.
- **First floor, between `P-E3` and the east staircase:** drawn as a thin double line. It is stored as a glazed door.
- **Window heights** are the same for the whole floor. The large staircase window and the small tower windows need their own heights.
- **Tower:** it is not part of the surveyed palace footprint, so its position is less certain than the rest.

## 7. Other buildings

Not covered here. The `campus_*_exact.json` files have measured outer sizes only; rooms, doors and windows in them are guesses. Leave the current campus models as they are until floor plans or measurements exist. The school's photo of the stable shows round columns, not square pillars.
