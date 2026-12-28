# Dokładne Plany Wektorowe 2D (QA) — Pałac (Parter, I Piętro) i Budynki Kampusu

Poniżej znajdują się wygenerowane przez [07_vectorize_exact_plans.py](file:///c:/Users/Admin/Projekty/szkola/scripts/07_vectorize_exact_plans.py) wektorowe obrysy 1:1 nałożone bezpośrednio na oryginalne skany 1:200 Białej Karty (`page_20.jpg` i `page_22.jpg`) oraz zbiorcza plansza dla pozostałych budynków kampusu:

- **Czerwony:** dokładne wektorowe wielokąty murów (wraz z pilastrami, kominami, niszami, glifami, filarem w `KOMINK`, właściwą ścianą `HALL-0`/`KOR-0W` oraz **dokładnym zaobleniem półkolistej absydy i ośmioboku `SCHODY-G`**).
- **Zielony (z obwódką / kołem):** wszystkie 6 wejść zewnętrznych `▷` (w tym oba wejścia boczne dziedzińcowe przy `SCHODY-E` i `SCHODY-W`) oraz otwory drzwiowe wewnętrzne.
- **Niebieski:** wszystkie otwory okienne (43 na parterze, 49 na I piętrze).

````carousel
![Pałac Parter — Wektorowa nakładka QA 1:200 na skanie page_20.jpg (zaoblenie SCHODY-G, ściana HALL-0/KOR-0W, 6 wejść ▷, filar KOMINK)](C:/Users/Admin/.gemini/antigravity/brain/e9270248-2cb6-49ba-b3a2-f6261fc856de/media/qa_palace_ground_exact.png)
<!-- slide -->
![Pałac I Piętro — Wektorowa nakładka QA 1:200 na skanie page_22.jpg (wszystkie ściany działowe, zaoblenie SCHODY-G1, drzwi i okna)](C:/Users/Admin/.gemini/antigravity/brain/e9270248-2cb6-49ba-b3a2-f6261fc856de/media/qa_palace_first_exact.png)
<!-- slide -->
![Pozostałe budynki kampusu — Willa F0/F1 z basztą, Internat i Stołówka 65m, Stajnia KZ, Sala Gimnastyczna SG, Oficyna GZ](C:/Users/Admin/.gemini/antigravity/brain/e9270248-2cb6-49ba-b3a2-f6261fc856de/media/qa_campus_buildings_grid.png)
````

### Pliki robocze i instrukcja przekazania dla kolejnego AI
- **Instrukcja implementacji 3D w Blenderze 5.3 + Web 3D (dla kolejnego AI):** [HANDOFF_BLENDER_V3_EXACT_WALLS.md](file:///c:/Users/Admin/Projekty/szkola/docs/HANDOFF_BLENDER_V3_EXACT_WALLS.md)
- **Zwektoryzowane pliki JSON:** katalog [data/processed/plans/](file:///c:/Users/Admin/Projekty/szkola/data/processed/plans) (`palace_ground_exact.json`, `palace_first_exact.json`, `campus_willa_f0_exact.json`, `campus_willa_f1_exact.json`, `campus_internat_f0_exact.json`, `campus_stajnia_exact.json`, `campus_gym_exact.json`, `campus_gz_exact.json`, `campus_ckm_exact.json`).
