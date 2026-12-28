> **Archiwum.** Dokument opisuje poprzedni model, nie zawartość tej gałęzi. Aktualne ustalenia są w [USTALENIA.md](../USTALENIA.md), a plan w [PLAN_BUDOWY_BLENDER.md](../PLAN_BUDOWY_BLENDER.md).

# Cyfrowy Bliźniak 1:1 — Powiatowy Zespół Szkół Nr 1 w Krzyżowicach

Interaktywny projekt odwzorowania **1:1** zabytkowego zespołu pałacowo-parkowego **Powiatowego Zespołu Szkół Nr 1 w Krzyżowicach** (`ul. Główna 2, 55-040 Krzyżowice`, gm. Kobierzyce, pow. wrocławski, woj. dolnośląskie; `50.9948904, 16.8765862`, nr rej. zabytków `499/W`) wraz z pełnymi wnętrzami i najbliższą okolicą (stan aktualny **2025/2026**).

## Stos technologiczny
- **Modelowanie 3D 1:1:** Blender 5.3 (modularna architektura plików `.blend`, automatyzacja `bpy`, eksport PBR `.glb`).
- **Dane przestrzenne i OSINT:** Python (`laspy`, `rasterio`, `shapely`, `pyshp`, `pyproj`, `yt-dlp`, `imageio-ffmpeg`, `opencv`) — oficjalne dane otwarte **GUGiK** (LiDAR `.laz`, Ortofotomapa 2025 GeoTIFF, BDOT10k), **OpenStreetMap**, 48-stronicowa **Biała Karta** (`zabytek.pl`), zasoby strony szkoły, Wikimedia Commons, YouTube (`@szkoakrzyzowice367`) i TikTok (`@pzs1.krzyzowice`).
- **Aplikacja spaceru 1. osoby (FPP):** Web 3D (**Three.js + TypeScript + Vite + three-mesh-bvh**), uruchamiana bezpośrednio w przeglądarce bez instalacji.

## Struktura projektu
- `docs/` — manifest źródeł (`sources_manifest.json`), graf pomieszczeń (`rooms_graph.json`), szablon wniosku o informację publiczną (`udip_wniosek_szablon.md`).
- `scripts/` — w pełni powtarzalny pipeline Python + Blender CLI (`01_` → `08_` + `verify_*.py`).
- `data/` — pobrane geodane, skany Białej Karty, referencje fotograficzne, klatki z filmów YT/TikTok oraz przetworzone siatki metryczne.
- `blender/` — modularne pliki `.blend` (`00_geodetic_base.blend`, `01_blueprints_calibr.blend`, `02_palace_exterior.blend`, `03_palace_interiors.blend`, `04_campus_buildings.blend`, `05_surroundings_park.blend`, `99_master_assembly.blend`).
- `app/` — aplikacja przeglądarkowa 3D FPP (Vite + Three.js).
- `tests/` — testy automatyczne (`pytest`) weryfikujące dokładność metryczną, integralność grafu pomieszczeń i geometrię sceny.

## Szybki start aplikacji spaceru 1. osoby
```powershell
cd app
npm install
npm run dev
```
Następnie otwórz w przeglądarce wskazany adres `http://localhost:5173`.

## Sterowanie w trybie FPP
- `W / A / S / D` — chodzenie (`1.4 m/s`), `Shift` — bieg (`4.2 m/s`), `Ctrl` — kucanie
- `Mysz` (po kliknięciu w ekran) — rozglądanie się
- `E` — otwieranie / zamykanie drzwi sal i wejść
- `F` — latarka
- `V` — przełączenie trybu Dron / Swobodny lot (Noclip)
- `M` lub `Tab` — interaktywna mapa piętra, spis sal i szybka teleportacja
- `1–4` — pora dnia (Poranek / Południe / Złota godzina / Noc)
