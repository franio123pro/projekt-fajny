> **Archiwum.** Dokument opisuje poprzedni model, nie zawartość tej gałęzi. Aktualne ustalenia są w [USTALENIA.md](../USTALENIA.md), a plan w [PLAN_BUDOWY_BLENDER.md](../PLAN_BUDOWY_BLENDER.md).

# Dokładne Plany Wektorowe 2D (QA) — Pałac (Parter, I Piętro) i Budynki Kampusu

Poniżej znajdują się wygenerowane przez [07_vectorize_exact_plans.py](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/3bb62348b1c3087b5cb2d11ab81ccc813d011739/scripts/07_vectorize_exact_plans.py) wektorowe obrysy 1:1 nałożone bezpośrednio na oryginalne skany 1:200 Białej Karty (`page_20.jpg` i `page_22.jpg`) oraz zbiorcza plansza dla pozostałych budynków kampusu:

- **Czerwony:** dokładne wektorowe wielokąty murów (wraz z pilastrami, kominami, niszami, glifami, filarem w `KOMINK`, właściwą ścianą `HALL-0`/`KOR-0W` oraz **dokładnym zaobleniem półkolistej absydy i ośmioboku `SCHODY-G`**).
- **Zielony (z obwódką / kołem):** wszystkie 6 wejść zewnętrznych `▷` (w tym oba wejścia boczne dziedzińcowe przy `SCHODY-E` i `SCHODY-W`) oraz otwory drzwiowe wewnętrzne.
- **Niebieski:** wszystkie otwory okienne (43 na parterze, 49 na I piętrze).

````carousel
Pałac Parter — Wektorowa nakładka QA 1:200 na skanie page_20.jpg (zaoblenie SCHODY-G, ściana HALL-0/KOR-0W, 6 wejść ▷, filar KOMINK)
<!-- slide -->
Pałac I Piętro — Wektorowa nakładka QA 1:200 na skanie page_22.jpg (wszystkie ściany działowe, zaoblenie SCHODY-G1, drzwi i okna)
<!-- slide -->
Pozostałe budynki kampusu — Willa F0/F1 z basztą, Internat i Stołówka 65m, Stajnia KZ, Sala Gimnastyczna SG, Oficyna GZ
````

### Pliki robocze i instrukcja przekazania dla kolejnego AI
- **Instrukcja implementacji 3D w Blenderze 5.3 + Web 3D (dla kolejnego AI):** [HANDOFF_BLENDER_V3_EXACT_WALLS.md](snapshot-handoff-v3.md)
- **Zwektoryzowane pliki JSON:** katalog data/processed/plans/ (`palace_ground_exact.json`, `palace_first_exact.json`, `campus_willa_f0_exact.json`, `campus_willa_f1_exact.json`, `campus_internat_f0_exact.json`, `campus_stajnia_exact.json`, `campus_gym_exact.json`, `campus_gz_exact.json`, `campus_ckm_exact.json`).
