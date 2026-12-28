> **Archiwum.** Dokument opisuje poprzedni model, nie zawartość tej gałęzi. Aktualne ustalenia są w [USTALENIA.md](../USTALENIA.md), a plan w [PLAN_BUDOWY_BLENDER.md](../PLAN_BUDOWY_BLENDER.md).

# Specyfikacja Przekazania (Handoff) — Implementacja v3: Dokładna Ekstruzja 3D Ścian, Zaobleń, Drzwi i Wejść z Wektorowych Planów 1:200

> **Cel dla kolejnego AI:** Na podstawie już wygenerowanych i zweryfikowanych **dokładnych wektorowych planów CAD 1:1** (`data/processed/plans/*.json`) przebuduj geometrię ścian, drzwi, wejść, okien oraz krętych schodów w **Blenderze 5.3** (`scripts/08_model_palace_1to1.py`, `scripts/09_model_campus_buildings.py`), zaktualizuj graf pomieszczeń i drzwi (`docs/rooms_graph.json`, `palace_doors.json`, `campus_doors.json`), wyeksportuj `.glb` oraz skompiluj i zweryfikuj aplikację **Web 3D (Three.js)** w `app/`.

---

## 1. Środowisko i Ograniczenia Techniczne (WAŻNE!)

- **System:** Windows, powłoka **PowerShell 5.1** (NIE używaj `&&` ani `||` — używaj `;` i sprawdzaj `$LASTEXITCODE`).
- **Workspace:** `c:\Users\Admin\Projekty\szkola`
- **Python venv:** `.\.venv\Scripts\python.exe` (Python 3.13; zainstalowane: `cv2 5.1.0`, `shapely 2.2.0`, `scipy 1.18.1`, `numpy`, `PIL`, `pytest`).
  - **UWAGA:** Nie instaluj `pyproj` (blokowane przez Windows App Control). Projekcje geodezyjne obsługuje pure-Python `scripts/geo_utils.py`.
- **Blender:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (uruchamiaj z `--background --python <skrypt>`).
- **Web 3D App:** `app/` (Vite + TypeScript + Three.js + `three-mesh-bvh`).
  - Build: `Push-Location app; npm run build; Pop-Location`
  - Podgląd: `Push-Location app; npm run preview` (bez dodatkowych flag CLI — host `127.0.0.1` i port `4173` są już w `package.json`).
- **Oświetlenie i Materiały (JUŻ NAPRAWIONE w v2 — NIE psuj!):**
  - `scripts/blender_materials.py` zawiera 21 znormalizowanych, bezszwowych fototekstur PBR ze zdjęć obiektów (tynk, łupek, kostka, cegła, kamień wieży, herb, boazerie, sztukateria, turkusowa kopuła, kominki, 15 portretów królów Polski, kafle z Delft, drzwi barokowe).
  - `app/src/world/LightingSystem.ts` ma już naprawioną ekspozycję (usunięty HDR Sky PMREM blowout, miękka ograniczona kopuła środowiskowa, dynamiczne przejście `updateEnvironment(indoors, dt)`). **Zachowaj ten system bez zmian.**

---

## 2. Wygenerowane Pliki Wejściowe (Wektorowe Plany 1:1)

Wszystkie plany wygenerował skrypt `scripts/07_vectorize_exact_plans.py` z czystych skanów 1:200 Białej Karty (`page_20.jpg` — Parter, `page_22.jpg` — I Piętro) oraz pomiarów BDOT10k/LiDAR dla pozostałych budynków:

| Plik JSON | Budynek / Kondygnacja | Obraz kontrolny QA (2D) |
| :--- | :--- | :--- |
| `data/processed/plans/palace_ground_exact.json` | Pałac — Parter (`floor=0`, z `page_20.jpg`) | `data/processed/plans/qa_palace_ground_exact.png` oraz `qa_palace_ground_on_vaults.png` |
| `data/processed/plans/palace_first_exact.json` | Pałac — I Piętro (`floor=1`, z `page_22.jpg`) | `data/processed/plans/qa_palace_first_exact.png` oraz `qa_palace_first_on_stucco.png` |
| `data/processed/plans/campus_willa_f0_exact.json` | Willa Pałacowa — Parter (`bldg_067`, `W11–W12` + baszta) | `data/processed/plans/qa_campus_buildings_grid.png` |
| `data/processed/plans/campus_willa_f1_exact.json` | Willa Pałacowa — I Piętro (`bldg_067`, `W13–W15` + baszta) | `data/processed/plans/qa_campus_buildings_grid.png` |
| `data/processed/plans/campus_internat_f0_exact.json` | Internat i Stołówka — Parter (`bldg_010`, 65 m, 12 pokoi + 4 kolumny) | `data/processed/plans/qa_campus_buildings_grid.png` |
| `data/processed/plans/campus_stajnia_exact.json` | Stajnia Szkolna `KZ` (`bldg_055`, 18 filarów + 18 boksów) | `data/processed/plans/qa_campus_buildings_grid.png` |
| `data/processed/plans/campus_gym_exact.json` | Sala Gimnastyczna `SG` (`bldg_066`, pilastry pod żebra łukowe) | `data/processed/plans/qa_campus_buildings_grid.png` |
| `data/processed/plans/campus_gz_exact.json` | Oficyna `GZ` (`bldg_023`) | `data/processed/plans/qa_campus_buildings_grid.png` |
| `data/processed/plans/campus_ckm_exact.json` | Oficyna `CKM` (`bldg_061`) | `data/processed/plans/qa_campus_buildings_grid.png` |

### Struktura JSON każdego planu (`*_exact.json`)
```json
{
  "building": "palac",
  "floor": 0,
  "calibration": { "u_span_m": 51.58, "v_min_m": -1.70, "v_max_m": 35.10, "px_per_m": 30.3 },
  "wall_polygons": [
    {
      "exterior": [[u0, v0], [u1, v1], "..."],
      "holes": [[[hu0, hv0], "..."]],
      "area_m2": 12.34
    }
  ],
  "openings": [
    {
      "kind": "exterior_entrance | interior_door | window",
      "label": "Wejście Boczne — Skrzydło Wschodnie (SCHODY-E)",
      "axis": "u | v",
      "center_uv": [40.4, 25.4],
      "box_uv": [40.1, 24.65, 40.7, 26.15],
      "width_m": 1.5,
      "wall_thickness_m": 0.56,
      "sill_z_m": 0.0,
      "lintel_z_m": 2.75
    }
  ],
  "rooms": [
    {
      "code": "HALL-0",
      "name": "Sień Główna (Wielki Hall)",
      "area_m2": 36.2,
      "spawn_uv": [24.8, 9.1],
      "clearance_r_m": 2.4,
      "polygon_uv": [[u0, v0], "..."]
    }
  ]
}
```

### Układ Współrzędnych 1:1
- **Pałac (lokalny układ `(u, v, z)`):**
  - `u ∈ [0.0, 51.58]` (Zachód → Wschód; uwaga: na skanach Białej Karty Wschód jest po lewej!)
  - `v ∈ [-1.70, 35.10]` (Południe/wykusz ogrodowy → Północ/końce skrzydeł; uwaga: na skanach Południe jest na górze!)
  - Transformacja do świata Blendera (`X, Y, Z`): z `docs/rooms_graph.json -> palace_transform` (klasa `PalaceFrame.pt(u, v, z)` w `scripts/08_model_palace_1to1.py`).
  - Poziomy kondygnacji Pałacu:
    - Parter: podłoga `z_g = 0.35 m`, sufit `3.92 m` (mur zewnętrzny schodzi fundamentem do `z_base = -0.60 m`)
    - I Piętro: podłoga `z_f1 = 4.15 m`, sufit `7.68 m`, okap `z_eave = 7.75 m`
- **Blender → Three.js:** `(x, y, z)_blender -> (x, z, -y)_three` (funkcja `blenderToThree()` w `app/src/types.ts`).

---

## 3. Szczegółowe Zadania do Wykonania w Blenderze 5.3 i Web 3D

### Zadanie 1: Ekstruzja Wielokątów Ścian 3D z Otworami i Zaobleniami (`scripts/08_model_palace_1to1.py`)

1. **Zastąp ręczne ściany zewnętrzne i działowe (`add_wall_with_openings`) bezpośrednią ekstruzją `wall_polygons` z `palace_ground_exact.json` i `palace_first_exact.json`:**
   - **UWAGA na wklęsłe wielokąty z dziurami (`holes`)!** NIE używaj prostego `bm.faces.new(verts)` na wklęsłym wielokącie z dziurami. Zamiast tego użyj niezawodnej w Blenderze 5.3 metody **2D Curve → Mesh → Extrude** (albo `shapely` + `bmesh.ops.triangle_fill`), np.:
     ```python
     def add_extruded_wall_poly_uv(col, pf: PalaceFrame, poly_dict: dict, z0: float, z1: float, mat, name="WallPoly"):
         """Bezpieczna ekstruzja dowolnego wklęsłego wielokąta 2D z dziurami i łukami w Blenderze 5.3!"""
         curve_data = bpy.data.curves.new(name=name, type='CURVE')
         curve_data.dimensions = '2D'
         curve_data.fill_mode = 'BOTH'
         curve_data.extrude = (z1 - z0) * 0.5

         def add_spline(ring_uv):
             sp = curve_data.splines.new('POLY')
             sp.points.add(len(ring_uv) - 1)
             for i, (u, v) in enumerate(ring_uv):
                 sp.points[i].co = (u, v, 0.0, 1.0)
             sp.use_cyclic_u = True

         add_spline(poly_dict["exterior"])
         for hole in poly_dict.get("holes", []):
             add_spline(hole)

         obj = bpy.data.objects.new(name, curve_data)
         col.objects.link(obj)
         # Transformuj lokalny (u, v, z_mid) -> World (X, Y, Z)
         z_mid = 0.5 * (z0 + z1)
         obj.matrix_world = Matrix.Translation(pf.pt(0.0, 0.0, z_mid)) @ Matrix.Rotation(pf.theta, 4, 'Z')
         # Konwertuj krzywą do siatki z czystymi normalnymi i box-UV:
         bpy.context.view_layer.objects.active = obj
         obj.select_set(True)
         bpy.ops.object.convert(target='MESH')
         obj.select_set(False)
         # Zastosuj transformację do wierzchołków (scale=1, rot=0, loc=0 — wymagane przez verify_blender_scenes.py!)
         obj.data.transform(obj.matrix_world)
         obj.matrix_world = Matrix.Identity(4)
         obj.data.materials.append(mat)
         return obj
     ```
   - Po wygenerowaniu wszystkich wielokątów ścian kondygnacji scal je (`bmesh` / `bpy.ops.object.join`) w jeden czysty obiekt `Palace_Exterior_Shell` (ściany zewnętrzne + dach + wieża `29,86 m` + lukarny + szczyty wolutowe + hełmy) oraz `Palace_Interiors_1to1` (ściany działowe + posadzki + sklepienia + meble), pamiętając o wygenerowaniu metrycznych UV (box projection `2.5 m`) i `bmesh.ops.recalc_face_normals`!
   - **Kluczowe:** Jeśli ekstruzja `wall_polygons` generuje jednocześnie ściany zewnętrzne i wewnętrzne Parteru (`-0.60 → 3.92 m`) oraz I Piętra (`3.92 → 7.75 m`), uniknij duplikowania starych ręcznych ścian `add_wall_with_openings` — stare ręczne ściany należy usunąć, zostawiając:
     - dachy łupkowe, szczyty wolutowe, lukarny, kominy ceglane, rynny miedziane,
     - portal główny z kolumnami i balkonem, herb piaskowcowy nad klatką, taras z balustradą,
     - dwukolorową wieżę neogotycką `29,86 m` (trzon kamienny + korona ceglana + zegar + balkon),
     - hełm dzwonowy wykusza klatki `SCHODY-G` i wykusza południowego (mur pruski 3D).

2. **Automatyczne nadproża, parapety, okna i wszystkie 6 wejść zewnętrznych z `openings[]`:**
   - Dla każdego wpisu w `openings[]` z `palace_ground_exact.json` i `palace_first_exact.json`:
     - **`kind == "window"`**:
       - Dodaj mur podokienny (`z_floor .. z_floor + 0.88 m`) oraz nadproże (`z_floor + 2.82 m .. z_ceil`) dokładnie na `box_uv`.
       - Wstaw 6-polowe ciemne drewniane okno z szybą i piaskowcową opaską (`add_baroque_window`).
     - **`kind == "interior_door"`**:
       - Dodaj nadproże (`z_floor + 2.48 m .. z_ceil`) na `box_uv`.
       - Wstaw dębową ościeżnicę i zarejestruj interaktywne drzwi w `palace_doors.json` (`hinge_world`, `yaw_rad`, `width_m`, `height_m`, `double=(width_m >= 1.45)`).
     - **`kind == "exterior_entrance"`** (WSZYSTKIE 6 wejść `▷` na Parterze, w tym oba wejścia boczne dziedzińcowe przy `SCHODY-E` i `SCHODY-W`!):
       - Dodaj nadproże (`z_g + 2.75 m .. 3.92 m`), portalową opaskę piaskowcową, 2–3 stopnie granitowe na zewnątrz (aby gracz płynnie wchodził bez progu!) i zarejestruj interaktywne drzwi w `palace_doors.json`.

3. **Prawdziwa Zaoblona Klatka Schodowa `SCHODY-G` (wachlarzowe stopnie marmurowe):**
   - Wewnątrz zaoblonej półkolistej absydy `SCHODY-G` (`u ≈ 18.2..23.2, v ≈ 11.2..15.8`) wymodeluj **kręty bieg schodów marmurowych** (`24` stopnie od `z = 0.35 m` do `z = 4.15 m`):
     - Bieg dolny prosty (8 stopni w górę ku północy przy ścianie wschodniej klatki),
     - **Bieg zakrzywiony/wachlarzowy** (8 klinowych stopni obracających się o `180°` dokładnie wzdłuż łuku absydy `r_inner = 0.35 m .. r_outer = 2.35 m`, środek łuku `(u_c, v_c) ≈ (20.6, 13.6)`),
     - Bieg górny prosty (8 stopni wracających ku południowi do `HALL-1` na `z = 4.15 m`),
     - Powyżej: wygięta 3D **turkusowo-złota kopuła** (`staircase_dome_turquoise`) i 8-ramienny żyrandol!
   - Upewnij się, że strop I piętra (`z = 3.92..4.15 m`) ma otwór klatki schodowej wycięty dokładnie po kształcie absydy `SCHODY-G` (oraz otwory nad `SCHODY-W` i `SCHODY-E` w ich rzeczywistych położeniach z `page_20.jpg`!).

4. **Wnętrza reprezentacyjne i sklepienia 3D:**
   - Zachowaj wszystkie elementy z v2 dopasowane do realnych wielokątów pomieszczeń z `rooms[]`:
     - **Pokój Holenderski (`DELFT`)**: okładziny kafli z Delft, kominek narożny z lustrem, sztukateria sufitowa, stół, żyrandole.
     - **Wielka Sala Kominkowa (`KOMINK`)**: centralny filar kwadratowy, kominek z `fireplace_ballroom`, pilastry terakotowe, gładki jasny sufit.
     - **Sala Historyczna (`HIST`, I piętro)**: 15 portretów Królów Polski (`portraits_gallery`), marmoryzowany pseudokominek (`fireplace_historyczna`), boazeria dębowa, kasetonowe belki + sztukateria rokokowa.
     - **Pokój Nauczycielski (`PN`, I piętro)**: dwa zielone cylindryczne piece kaflowe + sztukateria.
     - **7 pomieszczeń ze sklepieniami krzyżowymi 3D (`add_cross_vault`)**: `WIEZA-0`, `7`, `KOR-W0`, `SKLEP-W`, `8`, `14`, `SKLEP-E`.

---

### Zadanie 2: Pozostałe Budynki Kampusu (`scripts/09_model_campus_buildings.py`)

- Zastąp proste pudełkowe ściany Willi (`bldg_067`), Internatu/Stołówki (`bldg_010`), Stajni (`bldg_055`), Sali Gimnastycznej (`bldg_066`) oraz Oficyn (`bldg_023`, `bldg_061`) bezpośrednią ekstruzją `wall_polygons` + `openings` z plików `data/processed/plans/campus_*_exact.json`:
  - **Willa (`W11–W15`)**: prawdziwe ściany działowe parteru i I piętra, korytarz, klatka schodowa oraz otwarta wewnątrz okrągła baszta narożna (`W-BASZTA`) z gładkim hełmem dzwonowym.
  - **Internat i Stołówka (`65 m`)**: 12 rzeczywistych pokoi po obu stronach korytarza (`INT-KOR`) z otworami drzwiowymi + otwarta Stołówka z 4 okrągłymi kolumnami.
  - **Stajnia (`KZ`)**: 18 filarów i 18 boksów z podłogą na `z = +0.72 m` (bez przenikania terenu!) i ceglanym sklepieniem (`brick_vault`).
  - **Sala Gimnastyczna (`SG`)**: wewnętrzne pilastry pod 5 żebrami sklepienia łukowego (i pamiętaj: ogrodzenie z `10_model_surroundings_and_assemble.py` kończy się na `y = 40.0`, przed południową ścianą sali!).

---

### Zadanie 3: Synchronizacja Grafu Pomieszczeń, Drzwi i Web 3D (`app/`)

1. Zaktualizuj `scripts/07_build_blueprints_and_rooms_graph.py`, aby pobierał `polygon_uv`, `area_m2` oraz bezpieczne punkty `spawn_uv` bezpośrednio z `palace_ground_exact.json` i `palace_first_exact.json` (z zachowaniem pokrycia wszystkich **26 kodów sal z planu lekcji** `timetable_rooms.json` i 100% osiągalności BFS od `ext_main_gate`!).
2. Skopiuj zaktualizowane pliki do `app/public/data/`:
   - `docs/rooms_graph.json` → `app/public/data/rooms_graph.json`
   - `data/processed/plans/qa_palace_ground_exact.png` (lub czysty zrektyfikowany `page_20`/`page_23`) oraz `page_22`/`page_25` do minimapy w `app/src/ui/HudManager.ts`.
3. Zaktualizuj w `app/src/main.ts` współrzędne `teleportToRoom` wyłącznie tam, gdzie zmieniło się położenie spawnu (najlepiej czytać bezpośrednio `room.world_spawn` wyliczone przez `distanceTransform`, bo gwarantuje ono brak kolizji ze ścianą!).

---

## 4. Kolejność Uruchamiania i Weryfikacji (Checklist)

Po wprowadzeniu zmian uruchom kolejno w PowerShell 5.1:

```powershell
# 1. Odbudowa grafu pomieszczeń
.\.venv\Scripts\python.exe scripts\07_build_blueprints_and_rooms_graph.py

# 2. Przebudowa wszystkich scen Blender 5.3 i eksport GLB
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts\08_model_palace_1to1.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts\09_model_campus_buildings.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts\10_model_surroundings_and_assemble.py

# 3. Synchronizacja danych i build produkcyjny Web 3D
Copy-Item -Force docs\rooms_graph.json app\public\data\rooms_graph.json
Push-Location app; npm run build; Pop-Location

# 4. Audyt sceny master w Blenderze + testy automatyczne pytest
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts\verify_blender_scenes.py
.\.venv\Scripts\pytest.exe -v tests\test_project_verification.py

# 5. Fotorealistyczne rendery kontrolne Cycles PBR (opcjonalnie)
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts\11_render_v2_verification.py
```

### Kryteria Akceptacji (Definition of Done)
1. **Zgodność ścian 1:1:** Wszystkie ściany 3D (w tym ściana `HALL-0`/`KOR-0W`, pilastry, kominy, wnęki, zaoblona absyda `SCHODY-G` i wszystkie 6 wejść zewnętrznych `▷`) dokładnie odpowiadają `qa_palace_ground_exact.png` i `qa_palace_first_exact.png`.
2. **Brak błędów w testach:** `verify_blender_scenes.py` zwraca `[PASS]` (jednostkowe skale `(1,1,1)`, układ `METRIC 1:1`), `pytest` zwraca **6/6 PASSED**, `npm run build` kończy się z **0 błędów TS**.
3. **Przechodzenie przez wszystkie drzwi i schody w FPP:** Gracz w `http://127.0.0.1:4173/` może wejść każdym z 6 wejść zewnętrznych na parter, otwierać drzwi (`E`) we właściwych miejscach oraz płynnie wejść po krętych schodach `SCHODY-G` na I piętro bez blokowania się o kolizje BVH.
