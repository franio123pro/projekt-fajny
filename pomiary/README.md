# Pomiary i dane geodezyjne (`pomiary/`)

Oficjalne dane przestrzenne GUGiK (dane otwarte), OpenStreetMap oraz przetworzone z nich profile metryczne kampusu PZS nr 1 w Krzyżowicach. Adresy pełnych arkuszy źródłowych zapisano w [../dokumentacja/zrodla-manifest.json](../dokumentacja/zrodla-manifest.json).

## Układ odniesienia
- **Układ geodezyjny:** `EPSG:2180` (PUWG 1992), wysokości `EVRF2007` (PL-EVRF2007-NH).
- **Początek lokalnego układu świata:** opisany w [geodetic_origin.json](geodetic_origin.json) (`E = 351061,4442`, `N = 349705,2561`, `Z0 = 144,805 m` n.p.m.).

## Zawartość katalogu

| Plik | Zawartość |
|---|---|
| [geodetic_origin.json](geodetic_origin.json) | Parametry transformacji między `EPSG:2180` a lokalnym układem modelu |
| [lidar_kampus_M-33-46-B-a-2-2-2.laz](lidar_kampus_M-33-46-B-a-2-2-2.laz), [lidar_kampus_M-33-46-B-b-1-1-1.laz](lidar_kampus_M-33-46-B-b-1-1-1.laz) | Sklasyfikowana chmura punktów LiDAR (2019, EVRF2007) przycięta do kwadratu `±260 m` wokół pałacu |
| [lidar_campus_buildings.npz](lidar_campus_buildings.npz) | Punkty LiDAR wyekstrahowane dla dachów i brył budynków kampusu |
| [nmt_grid_z.npy](nmt_grid_z.npy) | Regularna siatka wysokości terenu (Numeryczny Model Terenu) |
| [ortofoto_2025_520m.jpg](ortofoto_2025_520m.jpg), [ortofoto_2025_campus_260m.jpg](ortofoto_2025_campus_260m.jpg) | Ortofotomapa lotnicza GUGiK z 2025 r. (wycinki `520 m` i `260 m`) |
| [geodetic_overview_map.png](geodetic_overview_map.png) | Mapa poglądowa terenu z obrysami i układem lokalnym |
| [campus_buildings_measured.json](campus_buildings_measured.json) | Obrysy, okapy i kalenice wszystkich budynków kampusu zmierzone z BDOT10k + LiDAR |
| [palace_lidar_profile.json](palace_lidar_profile.json), [palace_roof_heightmap.png](palace_roof_heightmap.png) | Profil wysokościowy dachu i wieży pałacu z chmury LiDAR |
| [park_trees_lidar.json](park_trees_lidar.json) | Położenia, wysokości i promienie koron drzew w parku i otoczeniu (z LiDAR) |
| [site_vectors_local.json](site_vectors_local.json) | Wektory dróg, nawierzchni i granic w układzie lokalnym |
| [parcels_2180.json](parcels_2180.json) | Granice działek ewidencyjnych (`82/35`, `82/39`) w EPSG:2180 |
| [krzyzowice_osm_450m.json](krzyzowice_osm_450m.json) | Wyciąg z OpenStreetMap w promieniu `450 m` od szkoły |
