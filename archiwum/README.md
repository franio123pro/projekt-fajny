# Archiwum dokumentów z gałęzi implementacyjnych (`archiwum/`)

Katalog zachowuje oryginalne dokumenty projektowe, plany zmian, zasady pracy agentów oraz raporty weryfikacyjne z trzech gałęzi implementacyjnych (`codex`, `gemini`, `claude`) w stanie na 29 grudnia 2026 r.

**Zasada:** dokumenty w `archiwum/` służą wyłącznie do sprawdzenia historii decyzji i pochodzenia starszych ustaleń. W razie jakiejkolwiek sprzeczności **zawsze obowiązuje [../USTALENIA.md](../USTALENIA.md) oraz [../sale.csv](../sale.csv)**.

## Zawartość według gałęzi

### `codex/` (kopia dawnego `main`, commit `ef73174`)
- [codex/zrodla.md](codex/zrodla.md) — źródła i porównania rzutów, otworów, schodów oraz numeracji sal
- [codex/README.md](codex/README.md) — opis projektu spaceru 3D (`projekt3/`)
- [codex/AGENTS.md](codex/AGENTS.md) — zasady odwzorowania 1:1 i pracy na gałęzi `codex`
- [codex/PLAN_ZMIAN_MODELU.md](codex/PLAN_ZMIAN_MODELU.md) — plan korekty modelu względem rzutów 1983/1954 i współczesnej szkoły
- [codex/opis-modelu.md](codex/opis-modelu.md) — szczegółowy opis modelu Three.js z pomiarami porównawczymi i analizą rozbieżności

### `gemini/` (commit `973b9b6`)
- [gemini/README.md](gemini/README.md) — opis pipeline'u Blender 5.3 + Python + Vite/Three.js
- [gemini/PLAN_V4_PALACE_WALLS.md](gemini/PLAN_V4_PALACE_WALLS.md) — opis korekty planów wektorowych pałacu (geometria ścian i otworów nadal aktualna; uwaga: rzędna I piętra `3,50 m` i część numerów sal zostały później skorygowane w [../USTALENIA.md](../USTALENIA.md))
- [gemini/HANDOFF_BLENDER_V3_EXACT_WALLS.md](gemini/HANDOFF_BLENDER_V3_EXACT_WALLS.md) — historyczny opis etapu V3 (w większości zastąpiony przez V4)
- [gemini/exact_vector_plans_qa.md](gemini/exact_vector_plans_qa.md) — raport QA wcześniejszych planów `*_exact.json`

### `claude/` (commit `d4ad28a`)
- [claude/CLAUDE.md](claude/CLAUDE.md) — zasady budowy od zera w Blenderze na gałęzi `claude`
- [claude/PLAN_BUDOWY_BLENDER.md](claude/PLAN_BUDOWY_BLENDER.md) — 10-etapowy plan budowy w Blenderze z warunkami odbioru
- [claude/model-readme.md](claude/model-readme.md) — dokumentacja zbudowanego modelu, komend i wyników kontroli LiDAR/dostępności z 29.12.2026 r.
- [claude/rejestr-wiernosci.csv](claude/rejestr-wiernosci.csv) — rejestr wierności pomieszczeń wygenerowany dla modelu z gałęzi `claude`
