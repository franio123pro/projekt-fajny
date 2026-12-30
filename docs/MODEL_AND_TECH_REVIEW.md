# Review & Improvement Proposal: `gemini` 3D Model & Technology Stack

**Date:** 2026-12-30  
**Branch:** `gemini`  
**Golden Source Baseline:** `main` (`9589083`, consolidating [USTALENIA.md](../USTALENIA.md), [sale.csv](../sale.csv), [dokumentacja/](../dokumentacja/README.md), [plany/](../plany/README.md), [pomiary/](../pomiary/README.md), [zdjecia/](../zdjecia/README.md), [filmy/](../filmy/README.md))

---

## Executive Summary

The current `gemini` implementation (Blender 5.3 Python `bpy` pipeline + Vite/TypeScript/Three.js + `three-mesh-bvh`) already has a strong foundation: a geodetically anchored EPSG:2180/EVRF2007 coordinate frame, exact 1:200 concave wall extrusion with splayed window reveals from `palace_*_corrected.json`, seamless toroidal PBR textures, modular `palace_modules/` exterior/interior builders, instanced interactive doors, and an accessible zero-install browser walkthrough.

However, auditing our model and technology against the **newly consolidated Golden Source documentation on `main`** exposes major factual, geometric, architectural, and technical gaps that hold it back from representing the real **Powiatowy Zespół Szkół nr 1 w Krzyżowicach**:

1. **Vertical & roof geometry is significantly off:** `z_f1` is `3.50 m` instead of `3.69 m`, `z_eave` is `7.12 m` instead of `~6.45 m`, and the main roof ridge is `15.05 m` (mistakenly derived from LiDAR chimney tops) instead of **`12.85 m`** (`+2.20 m` too tall), with single-slope roofs instead of the real broken pitch (`34° / 47°`).
2. **An entire documented, walkable floor is missing:** The adapted west/right-wing attic (`II piętro / poddasze zachodnie`, `z = 6.89 m`, 6 spaces in `sale.csv`) and the 2006 right-wing first-floor layout (`rzut-pietra.pdf`, `rzut-poddasza.pdf`) are completely absent.
3. **Several exterior elements contradict the modern school:** The demolished 1954 east/south-east stone balustrade terrace is still modeled; former courtyard entrances `E4` and `E5` are still doors with steps instead of modern windows; and Willa Pałacowa is a hollow box with a misplaced corner turret instead of its newly available 1:1 NID floor plans (`willa-parter-strona-11.jpg`, `willa-pietro-strona-12.jpg`).
4. **Room numbering & functions contradict `sale.csv` and videos:** Right-wing F1 classes `21`, `22`, `22A`, `INF`, `GAB-DYR`, `GAB-W0`, `SEKR`, `SKLEP-E`, `12–14`, `18`, `24–25`, and `PN` have swapped or unverified labels, and unverified rooms are heavily furnished without marking uncertainty.
5. **The technology stack hits realism & scalability limits:** Merging everything into 2 giant meshes (`54.2 MB` uncompressed GLB) prevents floor streaming and GPU instancing; interiors have shadows disabled with only 4 non-shadow point lights (no Cycles lightmap baking); and full-mesh 2-ray BVH collision lets players walk through closed doors while snagging on trim/stairs.

Below is a structured audit of the **model** (Part 1), the **technology stack** (Part 2), and concrete, prioritized **change proposals** (Part 3).

---

## Part 1 — Model Review Against Newly Consolidated Documentation

### 1.1 Vertical Elevations, Roofs & Tower (`USTALENIA.md` §3)

Current `gemini` scripts (`scripts/08_model_palace_1to1.py`, `scripts/palace_modules/ext_roof_dormers.py`, `scripts/palace_modules/ext_tower.py`) still use the superseded Plan V4 heights from `data/processed/plans/palace_*_corrected.json` plus hardcoded constants:

| Element | Current `gemini` Model | Verified Golden Source (`USTALENIA.md` §3) | Discrepancy & Impact |
|---|---|---|---|
| Ground floor (`z_floor_0`) | `0.35 m` | `0.35 m` *(assumption to verify on site)* | Matches baseline |
| First floor (`z_floor_1`) | `3.50 m` | **`3.69 m`** (`+3.34 m` landing / `+3.39 m` room 21 on `rzut-pietra.pdf`) | `-0.19 m` too low; breaks stair riser match (`18 × 18.6 cm`) |
| F1 ceiling (`z_ceiling_1`) | `6.90 m` | **`6.57 m`** (`2.88 m` clear height; `2.67 m` under beam) | `+0.33 m` too tall |
| West attic floor (`z_floor_2`) | *(missing)* | **`6.89 m`** (`19 × 16.84 cm = 3.20 m` above F1) | Entire walkable floor missing |
| Eaves edge (`z_eave`) | `7.12 m` | **`~6.45 m`** (LiDAR cross-sections; `7.12 m` was ~1 m up-slope) | `+0.67 m` too high; distorts facade proportions |
| Main & east wing ridge | `15.05 m` / `13.85 m` | **`12.85 m`** (LiDAR; `15.09 m` was chimney tops; 2006 project: `13.30 m`) | **`+2.20 m`** (main) & **`+1.00 m`** (east wing) too tall |
| West (right) wing ridge | `13.85 m` | **`12.15 m`** (LiDAR) | **`+1.70 m`** too tall |
| Roof slope profile | Single flat plane (`~50.6°`) | **Broken pitch (`połacie łamane`)**: `~34°` near eaves, `~47°` above ~1.8 m from eaves | Noticeably wrong silhouette vs. `SM Krzyżowice pałac 2019.jpg` |
| Tower platform / battlements / peak | Deck `28.03 m`, battlements `29.86 m`, spire `31.41 m` | Platform **`27.73 m`**, battlements **`28.70 m`**, peak **`29.62 m`** (courtyard-relative) | `~1.16 m` too tall relative to courtyard `z = 0.00` |
| Main staircase axis | `08_model_palace_1to1.py` uses `(20.54, 13.10)`, but JSONs differ (`20.70, 13.26` vs `20.37, 13.13`) | Single axis **`(20.54, 13.10)`**, `r_out = 1.65 m`, `r_in = 0.15 m` | Already aligned in `int_staircase_hall.py`, needs JSON normalization |
| F1 right-wing windows & doors | Uniform floor-wide `z_bot=4.30..6.05` | Sills `0.83–1.11 m`, windows `0.98–1.15 × 1.27–1.46 m`, doors `0.94×1.93 m` & `0.90×2.00 m` | Window/door heights need per-opening values from `rzut-pietra.pdf` & NID s. 26–28 |

### 1.2 Missing Walkable Attic & Outdated Right-Wing First Floor (`dokumentacja/poddasze-2018/`)

The tender `ZP/3/2018` and 2006 project package (`rzut-pietra.pdf`, `rzut-poddasza.pdf`, `rysunki-poddasze.pdf`, `wiezba2018.pdf`, `siwz.pdf`, `st2018.pdf`, `odpowiedzi2018.pdf`, `opis-projektu-2006-willa-i-palac.pdf`) is not reflected in `gemini` at all:

- **First floor west/right wing (`ZAP-W1`, `SCHODY-W1`, `21`, `22`, `22a`):**
  - `08_model_palace_1to1.py` still extrudes the **1983 WC cubicles in `ZAP-W1`** and seals the ceiling at `z = 6.90..7.12 m`.
  - Per `rzut-pietra.pdf` and TikTok cz. 1 (`64–70 s`), those cubicles were removed to form an open stair landing with wooden stairs ascending to the attic (`19 × 16.84 cm`, `1.30 m` width, `1.60 m` and `1.90 m` straight runs with winder turn).
- **Second floor / adapted right-wing attic (`PODD-14` through `PODD-20` in `sale.csv`):**
  - Completely absent from geometry, `rooms_graph.json`, `palace_doors.json`, and minimap.
  - Should include: `PODD-14` (`55.32 m²` classroom), `PODD-18` (`33.82 m²` classroom at the north gable with **two real walkable-view oval windows** visible in `yt_qotwLqKQLmM.mp4` and NID s. 26/37), corridor `PODD-15` (`17.70 m²`), utility rooms `PODD-16` (`5.62 m²`) and `PODD-17` (`10.02 m²`, kept neutral per SIWZ vs. 2006 WC difference), `0.80 m` knee walls (`ścianki kolankowe`), exposed roof slopes, and optionally the OSB technical deck above collar beams (`jętki`) via corridor hatch (`st2018.pdf`, `odpowiedzi2018.pdf`).

### 1.3 Exterior Discrepancies Against the Real School (`USTALENIA.md` §4, Photos, Videos)

Comparing `blender/renders/blender_01_courtyard.png` and `scripts/palace_modules/` directly with `zdjecia/wikimedia/SM Krzyżowice pałac 2019.jpg` and `filmy/oryginaly/tt_7237773466546556187.mp4`:

1. **Demolished east/SE stone balustrade terrace is still modeled:** `scripts/palace_modules/ext_garden_facades.py` (`_build_south_portal_and_east_terrace`, lines 486–550) builds a `3.7 m × 16.5 m` terrace with turned balusters, pedestals, and stairs along `u = 51.60..55.30`. Both `USTALENIA.md` §4 and NID s. 3 confirm this 1954 terrace was demolished. It must be removed.
2. **Courtyard entrances `E4` (`F0-004`) and `E5` (`F0-005`) are windows today:** `blender_01_courtyard.png` clearly shows two full-height doorways with granite steps jutting into the courtyard just west of the main staircase turret. `SM Krzyżowice pałac 2019.jpg` and `USTALENIA.md` §4 prove both are **windows** above the continuous sandstone plinth. Only **6** active exterior entrances exist (`E1`, `E2`, `E3`, `E6`, `E7`, `E8`).
3. **Tower interior vertical circulation missing:** `WIEZA-0` and `WIEZA-1` exist in `rooms_graph.json` and `palac_tower_top` is a teleport node at `+28.2 m`, but no stairs are modeled inside the tower shaft, and the connection through `Sala 16` (`USTALENIA.md` / Powiat BIP s. 10) is not reflected.
4. **Courtyard & street foreground (`10_model_surroundings_and_assemble.py`):**
   - `SM Krzyżowice pałac 2019.jpg` and TikTok `0–14 s` show an **open granite courtyard** with concentric circular cobblestone arcs and potted shrubs near the walls — not 5 scattered wooden benches and a wooden park map board inside the courtyard.
   - The ul. Główna frontage in TikTok `0–14 s` includes the blue bus stop (`przystanek`) and school entrance signage, which are currently absent.
5. **Visual fidelity of trees (`10_model_surroundings_and_assemble.py`):** While tree positions and heights accurately come from LiDAR (`park_trees_lidar.json`), the geometry consists of 5-lobe low-subdivision icospheres and flat cones (`blender_02_aerial_campus.png`), which visually clashes with the photorealistic PBR palace facade.

### 1.4 Room Numbers, Functions, Interior Accuracy & Epistemic Honesty (`sale.csv`, `USTALENIA.md` §5)

Cross-checking `scripts/07_build_blueprints_and_rooms_graph.py` (`PALACE_ROOM_META`) and `scripts/palace_modules/int_*.py` against `sale.csv`:

| Plan Code | Current `gemini` Model | Canonical Reality (`sale.csv` / `USTALENIA.md`) | Action Required |
|---|---|---|---|
| `22a` (F1) | *Sala 22a (Języki Zawodowe)* — language desks | **Sala 21 (informatyczna)** (`potwierdzone`, `rzut-pietra.pdf`) | Fix code/name, furnish as computer lab |
| `21` (F1) | *Sala 21 (Diagnostyka Wet.)* — lime walls! | **Sala 22A (j. angielski)** (`potwierdzone`, `rzut-pietra.pdf`) | Fix code/name, remove invented lime wall & vet props |
| `INF` (F1) | *Pracownia Informatyczna (24 laptopy + drukarka 3D)* (`photo_video_verified`!) | **Function unknown — NOT computer lab** (`sprzeczne`) | Remove computer lab preset; set neutral/unverified |
| `GAB-DYR` (F0) | *Gabinet Dyrektora z Wykuszem* | **Sekretariat** (bay window room, `prawdopodobne`, TikTok 36 s) | Update label & layout |
| `GAB-W0` (F0) | *Gabinet Zachodni* | **Gabinet Dyrektora** (oak paneling, beamed ceiling, tower door, `prawdopodobne`) | Update label & preserve tower access |
| `SEKR` (F0) | *Sekretariat Szkoły* | **Function unknown** (`sprzeczne` with V4) | Strip secretariat label; mark unverified |
| `SKLEP-E` (F0) | *Komnata ze Sklepieniem Krzyżowym* (generic office) | **Gabinet pedagoga nr 1** (`prawdopodobne`, TikTok 78–80 s & Standardy PZS) | Update name, source & interior |
| `DELFT` (F0) | Formal historic dining room | **„Błękitna Laguna”** — modern light tables & navy-blue armchairs (`potwierdzone`, TikTok 18–20 s) | Update furniture to match contemporary school lounge |
| `KL-S0` / `KL-S1` | Solid stone-tile box stairs (`08_model_palace_1to1.py:1510`) | **Open-riser metal stairs** (`metalowe z ażurowymi podstopnicami`, `potwierdzone`, TikTok 48–50 s) | Rebuild as dark metal stringers + open treads/railings |
| `12`, `13`, `14` (F0) | Science/vet/math classrooms | **Contradicts Powiat 2020 report** (places 12–14 by main stair corridor, `sprzeczne`) | Mark `sprzeczne`; remove invented vet/science props |
| `18` (F1) | *Sala 18 (Polski / Hodowla Koni)* (`photo_video_verified`!) | **Unconfirmed**; PFU s. 7 puts Sala 18 (`24.91 m²`, traffic rules) on **ground floor** (possibly `5`) | Mark `nieustalone`; never tag `photo_video_verified` |
| `24`, `25` (F1) | Vet & language classrooms (`photo_video_verified`) | **Likely attic rooms**, not F1 (`sprzeczne`) | Mark `sprzeczne`; neutralize furnishings |
| `PN` (F1) | *Pokój Nauczycielski* (`photo_video_verified`) with conference table & pigeonholes | **Two historic stoves confirmed**, but current teachers'-room function is **`nieustalone`** | Keep the two green tiled stoves; mark room function & furniture as `nieustalone` |
| `17` (F1), `15` (F1), `HIST` (F1), `BIBL` (F0) | Chemistry, Biology, History, Library | Aligned (`prawdopodobne` in `sale.csv`) | Keep, but refine `HIST` / `BIBL` / `17` / `15` confidence badges and check `BIBL` bricked-up terrace window |
| ~30 unnamed rooms (`P-W*`, `P-E*`, `KOR-*`, `20`, `23`, etc.) | Furnished with guessed desks/offices | **`nieustalone`** | Use clean neutral finishes + visual uncertainty marker instead of invented clutter |

### 1.5 Campus Buildings vs. Newly Added Blueprints & Media (`scripts/09_model_campus_buildings.py`, `USTALENIA.md` §6)

1. **Willa Pałacowa (`bldg_067`) — Major Structural Error:**
   - Newly consolidated NID scans ([willa-parter-strona-11.jpg](../dokumentacja/rzuty/willa-parter-strona-11.jpg), [willa-pietro-strona-12.jpg](../dokumentacja/rzuty/willa-pietro-strona-12.jpg)) and `opis-projektu-2006-willa-i-palac.pdf` (s. 3–12) give exact dimensions (`21.44 × 12.77 m`, `h = 6.50 m` ground+first, ridge `12.60 m`) and full room-by-room floor plans featuring a **central through-corridor** and a **semicircular staircase apse centered on the rear facade** (not a corner turret!).
   - Current `09_model_campus_buildings.py:181-225` builds Willa as an empty `21.1 × 15.2 m` shell with **zero interior partition walls**, a straight stair floating inside, and a **fabricated round corner turret** at `(-hl, -hw)`.
   - TikTok cz. 2 (`tt_7293258472861240609.mp4`, 0–31 s) also documents the entrance portal, ground-floor staff offices, wooden winder staircase, F1 German/vocational rooms, and F2 attic classrooms.
2. **Stajnia Szkolna (`bldg_055`, `KZ`):**
   - Current `09_model_campus_buildings.py:290-296` builds **heavy square pillars (`0.84 × 0.84 m`)** and a **flat ceiling slab** (`mat=30`).
   - `USTALENIA.md` §6, NID `zespol-161508.pdf` (s. 11–12), Echo24 (`yt_S7J4knoAVLQ`), and TikTok (`tt_7436115702697790743`) show a **three-aisle interior with round columns (`okrągłe kolumny`)** supporting true cross vaults.
3. **Sala Gimnastyczna (`bldg_066`, `SG`):**
   - NID `zespol-161508.pdf` (s. 7–8, 27–30) specifies a **barrel vault with lunettes (`sklepienie kolebkowe z lunetami`)** and **7 window bays** (`7 osi`, `280 m²`). Current model uses 6 uneven bays and a plain barrel cylinder without lunettes.
4. **Pawilon Parkowy (`bldg_071` / park):** Now has a full 10-page NID card ([pawilon-161526.pdf](../dokumentacja/nid/pawilon-161526.pdf), `31 m²`, `124 m³`, park plan on s. 7–8); currently a generic box.
5. **Kryta ujeżdżalnia (`bldg_057`) & Internat (`bldg_010`) / `GZ` / `CKM`:**
   - `bldg_057` is currently a sealed exterior box despite interior photo (`zdjecia/baza/`) and drone footage.
   - `Internat`, `GZ`, `CKM` have **no floor plans** — per `USTALENIA.md` §6, any interiors must be explicitly tagged as approximate (`przybliżenie`), and building assignments (`bldg_023`, `bldg_061`, `bldg_066`, `bldg_057`) should be cross-verified against [zespol-plan-strona-23.jpg](../dokumentacja/rzuty/zespol-plan-strona-23.jpg) and [powiat/04-schemat-terenu.pdf](../dokumentacja/powiat/04-schemat-terenu.pdf).

### 1.6 Broken Pipeline References & Stale Tests After Golden-Source Consolidation (`77f17b7`)

- `scripts/06_extract_real_textures.py` references deleted `data/references/karta_biala/pages`, `data/references/wikimedia`, `data/references/school_site`, and `data/references/video_frames` instead of `dokumentacja/nid/palac-161512/`, `zdjecia/`, and `filmy/klatki/`.
- `scripts/07_build_blueprints_and_rooms_graph.py`, `08_model_palace_1to1.py`, `09_model_campus_buildings.py`, and `10_model_surroundings_and_assemble.py` still read duplicated files under `data/processed/` instead of reading directly from `plany/`, `pomiary/`, `sale.csv`, and `dokumentacja/plan-lekcji/`.
- `tests/test_project_verification.py` fails on `data/references/karta_biala/pages` (deleted), asserts obsolete `14.0 <= h_ridge_m <= 16.0` (wrong LiDAR chimney height), and requires gitignored `app/dist/index.html`.
- `app/index.html:69` still displays `"Spis Sal (61 stref)"` even though `rooms_graph.json` already contains **89 nodes**.

---

## Part 2 — Technology & Architecture Review

### 2.1 Current Stack Assessment

| Layer | Current Technology (`gemini`) | Strengths | Key Weaknesses for a Realistic Walkable School |
|---|---|---|---|
| **Data & Geodesy** | Python (`shapely`, `numpy`, `cv2`, `PIL`, `geo_utils.py`) | Pure-Python EPSG:2180 projection works cleanly on Windows; reproducible 1:1 metric frame | Duplicate copies in `data/processed/`; vertical levels & room metadata duplicated across Python dicts and JSONs |
| **3D Modeling** | Blender 5.3 headless `bpy` + `bmesh` (`08_`–`10_`, `palace_modules/`) | Reproducible, version-controlled, clean 2D Curve→Mesh concave wall extrusion, headless CI-friendly | Merges entire palace into **2 giant meshes** (`Palace_Exterior_Shell`, `Palace_Interiors_1to1`) — zero culling/streaming, zero instancing, lost per-room metadata; hundreds of hardcoded `(u, v, z)` constants; blocky `bmesh` trees/sculptures |
| **Materials & Lighting** | Seamless 1024px PBR (Color/Normal/Roughness) + real-time Three.js `Sky`, 1 static sun shadow map, 4 pooled non-shadow `PointLight`s | Good outdoor albedo/normal detail; smooth day/night presets; 60 FPS target | **`interiors` has `castShadow=false, receiveShadow=false`!** No Cycles lightmaps or AO -> flat, "gamey" interior shading with no bounce light or contact shadows |
| **Asset Packaging** | Raw Blender glTF `.glb` export (uncompressed mesh + JPEG/PNG) | Simple single-step export | **`54.2 MB` total GLB** (`palace_exterior` 14.65 MB, `palace_interiors` 17.74 MB, `terrain_surroundings` 17.74 MB, `campus` 2.93 MB, `trees` 1.16 MB); serial startup download blocks first frame |
| **Web Runtime** | Vite 6 + TypeScript + Three.js 0.174 + `three-mesh-bvh` | Zero-install browser access, cross-platform, lightweight bundle, fast `InstancedMesh` doors | Serial loading; no floor streaming or LOD; no WebGPU path; no post-processing AO/AA option |
| **Physics & Walkability** | Client-side merged full-render-mesh BVH + 2 horizontal raycasts (`hOff=0.55, 1.35`) + 1 vertical raycast | Zero extra physics engine dependency; `playerRadius=0.22 m` fits narrow `0.5 m` doors | Merges hundreds of thousands of decorative triangles (moldings, radiators, books) into BVH on main thread; **2-ray test clips corners & snags on trim/stairs**; **closed doors have zero collision** |
| **UI & Verification** | Vanilla TS `HudManager`, `pytest`, `verify_blender_scenes.py` | Clean minimap & search, fast headless tests | No confidence/source inspector (`sale.csv`); minimap uses 1954 scans (`page_23/25`) without attic/Willa layers; no LiDAR RMSE check, no 2D cut-slice verification, no automated browser walkability test |

### 2.2 Evaluation of Alternative Technologies

Before proposing changes, we evaluated whether switching core engines would better serve the goal (*"represent as best as possible Szkoła w Krzyżowicach as a walkable 3D model"*):

| Alternative | Pros | Cons | Verdict |
|---|---|---|---|
| **Keep & Upgrade: Blender 5.3 + Cycles Lightmap Baking + `gltf-transform` (Meshopt/KTX2) + Three.js** | Instant browser access, `<15 MB` compressed download, near-Cycles photorealistic interiors at 60 FPS on integrated laptops, 100% reproducible pipeline from Golden Source docs, supports incremental room upgrades | Requires building a clean lightmap UV1 baking script & chunked loader | **Recommended primary stack** — best balance of photorealism, walkability, reproducibility, and universal browser access |
| **Unreal Engine 5 (Lumen / Nanite) + Pixel Streaming** | Best-in-class real-time GI out of the box | Requires paid GPU cloud servers for web users (or multi-GB Windows download), poor automation with Git/Python CAD plans, high maintenance | **Not recommended** for primary delivery (optional offline showcase only) |
| **Unity / Godot WebGL** | Built-in character controller & lightmapper | Heavy WASM runtime (`30–100+ MB`), slower mobile/browser startup, harder to version-control and script procedurally than Blender Python + Three.js | **Not recommended** — Three.js + `three-mesh-bvh` capsule collision gives equal walkability at a fraction of the weight |
| **3D Gaussian Splatting (3DGS) / Photogrammetry (e.g., PostShot / Nerfstudio + SparkJS / GaussianSplats3D in Three.js)** | Unmatched photorealism for intricate real-world rooms, sculptures, and tiled walls once dense video scans exist | Cannot reconstruct rooms without dense multi-view video (we lack footage of ~50 rooms), no metric floor-plan editing, large per-room splat files, no native collision mesh | **Recommended as a future hybrid layer inside Three.js** once on-site phone videos (`materialy-wlasne/filmy/`) are captured — drop hero splats/scans (marble lion, Delft walls, Baroque portal, tiled stoves) right into our 1:1 metric frame |
| **Full BIM / IFC (`IfcOpenShell` / Bonsai)** | Industry standard for modern buildings | Over-engineered for an 18th-century palace with irregular splayed masonry and historic ornament; steep authoring overhead | **Not recommended** — a lightweight custom JSON schema (`model_spec/`) gives 100% of the parametric benefit with minimal friction |

---

## Part 3 — Concrete Proposals to Improve the Model & Technology

### Proposal 1 — Unify Data Around Golden Source & Eliminate Hardcoded Geometry

1. **Create a single parametric specification layer (`data/spec/` or `model_spec/`):**
   - `levels.json`: Single source of truth for all vertical elevations (`z_floor_0=0.35`, `z_floor_1=3.69`, `z_ceiling_1=6.57`, `z_floor_2=6.89`, `z_eave=6.45`, `z_ridge_main=12.85`, `z_ridge_west=12.15`, `z_ridge_east=12.85`, roof break angle `34°/47°`, tower platform `27.73` / battlements `28.70` / peak `29.62`). Every `ext_*` and `int_*` module reads from `levels.json` — zero hardcoded heights!
   - Point all scripts directly at `plany/`, `pomiary/`, `sale.csv`, `dokumentacja/`, `zdjecia/`, and `filmy/` so `git rebase origin/main` automatically propagates new on-site data without maintaining duplicate copies in `data/references/` or `data/processed/`.
   - **Parametric room registry:** Generate `rooms_graph.json` directly by merging `plany/palace_*_corrected.json` + `poddasze` + `willa` geometry with **`sale.csv`** (`ustalenie`, `pewnosc`, `podstawa`), guaranteeing room names, numbers, and confidence levels can never drift from the Golden Source.
2. **Fix broken pipeline & tests immediately:**
   - Update `scripts/06_extract_real_textures.py` paths to `dokumentacja/nid/palac-161512/`, `zdjecia/`, and `filmy/klatki/`.
   - Update `tests/test_project_verification.py` to validate against `dokumentacja/nid/palac-161512/strona-*.jpg`, `USTALENIA.md` roof/tower heights, and `sale.csv` parity.

### Proposal 2 — Model Fidelity Overhaul (Aligned to Real-Life School)

Ordered by impact on real-world recognition by someone who knows the school:

1. **Phase M1 — Correct Palace Shell, Roofs, Openings & Exterior (Highest Visual Impact):**
   - Recompute all palace masonry, windows, stringcourses, dormers, and gables to `USTALENIA.md` §3 heights (`z_f1 = 3.69 m`, `z_eave = 6.45 m`, `z_ridge_main = 12.85 m`, `z_ridge_west = 12.15 m`, `z_ridge_east = 12.85 m`).
   - Upgrade `ext_roof_dormers.py` to **two-pitch broken roofs (`34°` lower apron → `47°` upper slope, break ~1.8 m from eave)** and validate roof surfaces directly against the LiDAR point cloud (`pomiary/lidar_campus_buildings.npz`).
   - **Remove the demolished east/SE stone balustrade terrace** from `ext_garden_facades.py`.
   - **Convert courtyard `E4` (`F0-004`) and `E5` (`F0-005`) from doors+steps to recessed windows** above a continuous sandstone plinth (leaving 6 active entrances).
   - Adjust tower vertical elevations to courtyard-relative LiDAR (`27.73 / 28.70 / 29.62 m`) and add interior walkable stairs (`WIEZA-0 → WIEZA-1 → WIEZA-TOP`) plus `Sala 16` doorway connection.
   - Refine courtyard foreground to match `SM Krzyżowice pałac 2019.jpg` (concentric cobble paving arcs, clear courtyard, potted shrubs along walls) and add ul. Główna bus stop & school entrance sign from TikTok `0–14 s`.

2. **Phase M2 — Add Walkable West-Wing Attic (`II piętro`) & Update West-Wing First Floor:**
   - Digitize `dokumentacja/poddasze-2018/rzut-pietra.pdf` and `rzut-poddasza.pdf` (plus `wiezba2018.pdf`) into metric `(u, v)` JSON plans (`palace_first_west_2006.json`, `palace_attic_west_2018.json`).
   - Remove the 1983 WC cubicles in `ZAP-W1`, cut the F1 ceiling slab for the attic stairs, and build the `19 × 16.84 cm` turning wooden staircase (`1.30 m` wide) up to `z = 6.89 m`.
   - Build all 6 attic spaces (`PODD-14`, `PODD-15`, `PODD-16`, `PODD-17`, `PODD-18`, `PODD-20`) with `0.80 m` knee walls, sloped ceilings, exposed dormer alcoves, and **real cut-out oval windows** in the north gable of `PODD-18` (2 in the classroom + 1 in the technical loft above).
   - Add the OSB technical floor above collar beams (`jętki`) and ceiling hatch in `PODD-15`.

3. **Phase M3 — Correct Palace Room Functions, Signage & Epistemic Honesty:**
   - Apply all `sale.csv` corrections: `22a` → Sala 21 (IT), `21` → Sala 22A (English), `22` → Sala 22 (English), `GAB-DYR` → Secretariat, `GAB-W0` → Director's Office, `SKLEP-E` → Counselor's Office nr 1, `DELFT` → contemporary "Błękitna Laguna" lounge (light tables + navy armchairs), `KL-S0/S1` → open-riser metal staircase.
   - Strip invented furniture from `nieustalone` and `sprzeczne` rooms (`INF`, `SEKR`, `12–14`, `18`, `24–25`, `P-W*`, `P-E*`, etc.), replacing them with clean neutral architectural shells (plaster, floor, radiators, lighting) so users never mistake speculation for reality. Keep confirmed architectural features (e.g., the two green tiled stoves in `PN`, vaults, stucco ceilings from NID s. 29–30).

4. **Phase M4 — Rebuild Campus Buildings from Newly Added Plans & Evidence:**
   - **Willa Pałacowa (`bldg_067`):** Vectorize [willa-parter-strona-11.jpg](../dokumentacja/rzuty/willa-parter-strona-11.jpg) and [willa-pietro-strona-12.jpg](../dokumentacja/rzuty/willa-pietro-strona-12.jpg) (`21.44 × 12.77 m`, `h = 6.50 m`) into exact wall/room polygons, replace the misplaced corner turret with the real **central rear semicircular staircase apse** and wooden winder stairs, and model the F2 attic approximation based on TikTok cz. 2.
   - **Stajnia (`bldg_055`):** Replace square pillars and flat slab with **three aisles, round columns, and true 3D cross vaults**.
   - **Sala Gimnastyczna (`bldg_066`):** Upgrade to **7 window bays** and **barrel vault with lunettes**.
   - **Pawilon Parkowy & Kryta Ujeżdżalnia (`bldg_057`):** Model Pawilon from [pawilon-161526.pdf](../dokumentacja/nid/pawilon-161526.pdf) and open `bldg_057` as a walkable approximate interior.
   - Tag `Internat`, `GZ`, `CKM`, `SG`, `KZ`, and `bldg_057` interiors explicitly as `przybliżenie` in metadata and HUD until floor plans are acquired.

### Proposal 3 — Technology Upgrades for Photorealism, Performance & Walkability

1. **Baked Cycles Lightmaps + Ambient Occlusion (`UV1`) — Highest Visual Quality Upgrade:**
   - Since Blender 5.3 Cycles is already in our pipeline, add a dedicated lightmap-baking pass (`scripts/12_bake_lightmaps.py`) that packs non-overlapping `UV1` atlases per floor/zone (`2048×2048` per palace floor) and bakes **Cycles indirect GI + soft skylight through real window openings + AO**.
   - Export as compressed WebP/KTX2 lightmaps loaded onto `material.lightMap` (`channel: 1`) in Three.js, combined with real-time sun shadows and subtle warm chandelier fills.
   - Result: dramatic leap in interior realism (window daylight falloff, vaulted ceiling shading, soft furniture contact shadows) at **60 FPS on integrated laptops**.

2. **Chunked Multi-Object GLB Architecture + `gltf-transform` (Meshopt/Draco + KTX2):**
   - Stop collapsing everything into 2 giant meshes. Keep **separate named objects/collections per building, floor, and room** (`palac_p0_HALL-0`, etc.) with glTF `extras` (`room_id`, `confidence`, `source`).
   - Split exports into streamable chunks:
     - `terrain_courtyard.glb` + `palace_exterior.glb` (loaded first for `< 2 s` interactive courtyard spawn),
     - `palace_f0.glb`, `palace_f1.glb`, `palace_f2_attic.glb` (streamed in parallel / prioritized by proximity),
     - `willa.glb`, `campus_exteriors.glb`, `campus_interiors.glb`, `park_trees_instanced.glb`.
   - Run a post-export optimization step via `@gltf-transform/cli` (dedupe + **Meshopt or Draco** geometry compression + **KTX2/BasisU** textures + `EXT_mesh_gpu_instancing` for desks, chairs, windows, balusters, and trees). Target: cut total download from **`54.2 MB` down to `~10–15 MB`** and reduce GPU VRAM usage by 4×.

3. **Dedicated Collision Proxy Mesh + Capsule-vs-BVH Physics + Dynamic Door Colliders:**
   - Export a lightweight, clean **`world_collider.glb`** directly from Blender containing only:
     - simplified watertight walls & slabs,
     - **smooth invisible ramps** over every stair flight (main curved marble stair, right-wing F0→F1→F2 stairs, `KL-S0`, east stairs, Willa stairs, entrance steps) so walking up/down stairs is buttery-smooth with zero jitter,
     - simplified bounding boxes for major furniture (never moldings, radiators, chandeliers, or books).
   - Upgrade `FirstPersonController.ts` from 2 horizontal raycasts to **`three-mesh-bvh` swept capsule-vs-triangle collision** (`shapecast` with `playerRadius = 0.22 m`, `eyeHeight = 1.65 m`, `maxStepHeight = 0.32 m`) — completely eliminates diagonal corner clipping and frame snagging.
   - Add **dynamic AABB/OBB collision per closed door** in `InteractiveDoors.ts` (blocking passage when `openProgress < 0.6`), apply **blueprint-accurate hinge side & swing direction** (`rzut-pietra.pdf`, `rzut-poddasza.pdf`, NID s. 20/22), and add optional auto-open on approach + clean contextual prompts (removing bulky dark floating boxes over every historical doorway).

4. **Hybrid Asset Library for Organic/Sculptural Realism (+ Future 3DGS Hook):**
   - Replace blobby icosphere/cone LiDAR trees with **3–5 realistic stylized/low-poly deciduous & conifer tree archetypes** (alpha-tested leaf cards, CC0 textures) placed at exact LiDAR `(x, y, z, height, crown_r)` positions using **`THREE.InstancedMesh` / `EXT_mesh_gpu_instancing`** — 10× more realistic park scenery in `< 5` draw calls!
   - Support importing sculpted/photogrammetric `.glb` hero assets (heraldic lion, Baroque cartouche, tiled stoves, chairs) into Blender scenes rather than approximating organic sculpture with `bmesh` ellipsoids.
   - Design the Three.js scene loader with an optional **3DGS / Gaussian Splat overlay hook** (`@mkkellogg/gaussian-splats-3d` or `SparkJS`) aligned to `PalaceFrame`, so when on-site walkthrough videos are added to `materialy-wlasne/filmy/`, hero spaces (e.g., `DELFT`, `SCHODY-G` lion, main portal) can optionally display captured splats on top of the metric 1:1 collider.

5. **Epistemic Transparency & Guided Walkthrough UX in `HudManager.ts`:**
   - Add a **Fidelity / Confidence Overlay toggle** (`potwierdzone` = green, `prawdopodobne` = amber, `nieustalone` = grey, `sprzeczne` = red) driven directly by `sale.csv` and glTF `extras`.
   - Add a **Source Inspector panel** (`I` key) showing the exact NID page, blueprint, photo, or TikTok timestamp backing the room the user is currently in.
   - Upgrade the minimap (`M` key) to include **Parter (1983 corrected)**, **I Piętro (1983 + 2006 right wing)**, **Poddasze Zachodnie (2018)**, **Willa (NID s. 11–12)**, and **Ortofotomapa 2025**, drawing live room polygons and confidence color-coding.
   - Add **Guided Tour presets** recreating the continuous walkthroughs from TikTok cz. 1 (Palace) and cz. 2 (Willa & Campus).

6. **Automated Geometric, Visual & Walkability QA Pipeline:**
   - **LiDAR-to-mesh roof accuracy test:** Compute point-to-surface RMSE between `pomiary/lidar_campus_buildings.npz` and exported palace/campus roofs (target `< 0.15 m` mean error).
   - **2D horizontal cut-slice overlay test:** Slice Blender meshes at `floor + 1.5 m` for F0, F1, F2, and Willa and automatically overlay them on `plany/qa_*.png` and `rzut-poddasza.pdf` / `willa-*.jpg`.
   - **Headless browser walkability test (Playwright):** Automated agent walks from courtyard through all 6 entrances, up all 4 palace staircases (including the new attic stairs), and into every reachable room — failing CI if any doorway blocks a `0.22 m` capsule or any console error occurs.
   - **Photo-matched verification renders:** Fixed camera viewpoints matching `SM Krzyżowice pałac 2019.jpg`, `122254.jpg`, `122259.jpg`, and key TikTok frames for rapid visual diffing after every change.

---

## Summary Roadmap & Priority Matrix

| Priority | Workstream | Effort | Fidelity Impact | Key Deliverables |
|---|---|---:|---:|---|
| **P0** | Golden Source Path Sync, `levels.json` & Test Repair | Low | High | Single `levels.json`, `sale.csv`-driven `rooms_graph.json`, fixed `06_extract_real_textures.py` & passing `pytest` |
| **P0** | Palace Heights, Broken Roofs, Remove Terrace, `E4`/`E5` Windows | Medium | **Very High** | Accurate `6.45 m` eave / `12.85 m` & `12.15 m` broken roofs, 6 entrances, LiDAR RMSE `< 0.15 m` |
| **P1** | West-Wing F1 (2006) + Walkable Attic (`II piętro`, 2018) | Medium | **Very High** | Walkable `PODD-14..20` with oval gable windows, removed `ZAP-W1` cubicles, `19×16.84 cm` stairs |
| **P1** | Collision Proxy + Capsule-vs-BVH + Door Colliders + Swing Arcs | Medium | **Very High** | Smooth stairs, zero clipping, solid closed doors, instant startup BVH |
| **P2** | Cycles Lightmap/AO Baking (`UV1`) + Chunked `gltf-transform` (KTX2/Meshopt) | Medium–High | **Very High** | Photorealistic interior lighting at 60 FPS, `< 15 MB` total download, progressive loading |
| **P2** | Room Function Corrections & Confidence HUD Overlay | Low–Medium | High | Accurate `sale.csv` labels, neutral `nieustalone` rooms, `I` source panel & confidence toggle |
| **P3** | Willa 1:1 Blueprint Rebuild + Stajnia Columns + Gym 7 Bays + Instanced Trees | Medium–High | High | Accurate Willa with rear stair apse, round-column vaulted Stajnia, realistic instanced park trees |
| **P4** | On-Site Data Integration (`materialy-wlasne/`) & Optional Hero 3DGS | Ongoing | Very High | Drop-in updates once evacuation plans, staircase riser counts, and phone videos are collected |
