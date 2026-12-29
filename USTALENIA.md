# Ustalenia o budynku szkoły (Single Source of Truth)

Stan na **29 grudnia 2026 r.** Ten plik godzi rozbieżności między źródłami ze wszystkich gałęzi (`codex`, `claude`, `gemini`) i stanowi bazę dla wszystkich implementacji. Gdy przeczy mu dokument z katalogu [archiwum/](archiwum/README.md), obowiązuje ten plik. Gdy przeczy mu nowe zdjęcie, nagranie z [materialy-wlasne/](materialy-wlasne/README.md), pomiar w terenie lub informacja od osoby znającej szkołę — zaktualizuj ten plik na gałęzi `main`.

Oznaczenia pewności:
- **potwierdzone** — bezpośrednio udokumentowane w źródle (rysunek wymiarowany, pomiar LiDAR, zdjęcie/film),
- **prawdopodobne** — spójny wniosek z kilku źródeł, wymaga prostego potwierdzenia na miejscu,
- **nieustalone** — brak dowodu (w modelu należy wyraźnie oznaczyć jako przybliżenie / nieustalone).

---

## 1. Hierarchia ważności źródeł

1. **Własne pomiary, plany ewakuacyjne i nagrania ze szkoły** (`materialy-wlasne/`) oraz informacje od osób znających szkołę.
2. **Współczesne zdjęcia i filmy** (`zdjecia/`, `filmy/`). Pokazują stan po remontach (2018–2026), bez dokładnych wymiarów.
3. **Geodane: LiDAR, NMT i ortofotomapa 2025** (`pomiary/`). Najlepsze źródło bryły, dachów, wysokości bezwzględnych i ukształtowania terenu.
4. **Projekt budowlany 2006 i dokumentacja przetargu ZP/3/2018** (`dokumentacja/poddasze-2018/`). Najdokładniejsze wymiary I piętra i poddasza prawego skrzydła oraz opis techniczny pałacu i willi.
5. **Rzuty z inwentaryzacji 1983 r.** — s. 20 i 22 [karty pałacu](dokumentacja/nid/palac-161512/strona-20.jpg). Podstawowy układ ścian całego pałacu (wektoryzacja w `plany/`).
6. **Rysunki z inwentaryzacji 1954 r.** — s. 23 i 25–30 [karty pałacu](dokumentacja/nid/palac-161512/strona-23.jpg). Źródło sklepień, dekoracji sufitów i elewacji. Przy sporze o ścianę lub otwór wygrywają rzuty z 1983 r. (lub nowsze materiały).

Modele, grafy pomieszczeń i funkcje sal z dawnych gałęzi (`archiwum/`) **nie są źródłem pierwotnym**.

---

## 2. Układ współrzędnych

| Element | Wartość |
|---|---|
| Układ lokalny pałacu | `u` od zachodu na wschód (`0–51,58 m`), `v` z południa na północ, `z` w górę (`0,00 m` = poziom dziedzińca) |
| Początek układu pałacu w świecie modelu | `(-27,647; -8,994; 0,263)` m |
| Obrót układu pałacu | `-10,074°` |
| Początek świata w EPSG:2180 | `E = 351061,4442`, `N = 349705,2561`, wysokość `144,805 m` n.p.m. (EVRF2007) |
| Współrzędne WGS84 / działki | `50.9948904° N, 16.8765862° E`; działki `82/35` (kampus główny) i `82/39` (stajnia) |

**Uwaga dot. orientacji:** Na skanach s. 20 i 22 karty pałacu północ jest **u dołu**, a wschód **po lewej stronie**. W filmach szkoły „**prawe skrzydło**” to skrzydło **zachodnie**, a „**lewe skrzydło**” to skrzydło **wschodnie** (perspektywa osoby stojącej na dziedzińcu przodem do wejścia głównego).

---

## 3. Wymiary i wysokości pałacu

### Dane gabarytowe z projektu budowlanego 2006
Według części opisowej projektu z 2006 r. ([opis-projektu-2006-willa-i-palac.pdf, s. 13](dokumentacja/poddasze-2018/opis-projektu-2006-willa-i-palac.pdf)):
- powierzchnia zabudowy: `1113,1 m²`, kubatura: `10 045,1 m³`,
- szerokość: `52,34 m`, długość: `35,02 m`,
- wysokość budynku w kalenicy (projekt): `13,30 m`; wysokość do górnej krawędzi izolacji termicznej nad stropem poddasza: `10,145 m` (obiekt niski, 3 kondygnacje z użytkowym poddaszem).

### Poziomy i wysokości zweryfikowane z LiDAR i rysunków

| Poziom | `z` [m] | Pewność | Podstawa |
|---|---:|---|---|
| Dziedziniec | `0,00` | przyjęte | początek układu pionowego |
| Parter | `0,35` | założenie | do sprawdzenia miarką na progu wejścia głównego |
| I piętro, prawe skrzydło | `3,69` | prawdopodobne | rysunek z 2006 r.: `+3,34` na spoczniku i `+3,39` w sali 21, liczone od parteru `0,35` |
| Sufit I piętra, prawe skrzydło | `6,57` | prawdopodobne | wysokość sal `2,88 m`, pod belką `2,67 m` |
| Poddasze, prawe skrzydło | `6,89` | prawdopodobne | 19 stopni po `16,84 cm`, razem `3,20 m` nad I piętrem |
| Krawędź okapu | ok. `6,45` | potwierdzone | przekroje chmury LiDAR (`pomiary/`); wcześniejsze `7,12 m` to punkt połaci ~1 m od krawędzi |
| Kalenica główna i lewego skrzydła | `12,85` | potwierdzone | przekroje chmury LiDAR; wcześniejsze `15,09 m` to wierzchy kominów |
| Kalenica prawego skrzydła | `12,15` | potwierdzone | przekroje chmury LiDAR |
| Platforma wieży / wierzch blanków | `27,73` / `28,70` | potwierdzone | LiDAR |
| Najwyższy punkt wieży | `29,62` | potwierdzone | LiDAR (`29,88 m` w układzie świata minus rzędna dziedzińca `0,263 m`) |

Dodatkowe ustalenia wymiarowe:
- Schody parter → I piętro w prawym skrzydle mają **18 stopni po ok. `18,6 cm`** (`3,35 m`, zgodne z rzędną `+3,34`).
- Pliki wektorowe w `plany/palace_*_corrected.json` mają wpisane stare rzędne z Planu V4 (`3,50 m` dla I piętra). **Przed budową modelu przelicz pola `levels_z`, `z_bottom` i `z_top` na wartości z powyższej tabeli.**
- Parapety I piętra w prawym skrzydle: `0,83–1,11 m` nad podłogą; okna: `0,98–1,15 m` szer. × `1,27–1,46 m` wys.
- Drzwi w projekcie prawego skrzydła: `0,94 × 1,93 m` oraz `0,90 × 2,00 m`.
- Połacie dachu są łamane: przy okapie ok. `34°`, wyżej ok. `47°` (punkt załamania ok. `1,8 m` od krawędzi okapu).
- Hełmy wieżyczki schodowej i ryzalitu prawego skrzydła wypadają w chmurze LiDAR ok. `0,6 m` obok osi z rzutu 1983 r. **Nieustalone**, czy to błąd rzutu, czy kalibracji.
- **Nieustalone:** czy I piętro części środkowej i lewego skrzydła leży na tej samej rzędnej co prawe skrzydło (`3,69 m`). Do czasu pomiaru przyjmij `3,69 m` wszędzie.

---

## 4. Układ, wejścia i klatki schodowe pałacu

- Parter ma **37** pomieszczeń, I piętro **32**, poddasze prawego skrzydła **6** wydzielonych przestrzeni (łącznie 75 wpisów w [sale.csv](sale.csv)).
- Na rzucie z 1983 r. oznaczono 8 wejść (`E1–E8` w `plany/palace_ground_corrected.json`): `E1` ogród, `E2` wejście główne (portal), `E3` boczne przy wieżyczce schodowej, `E4`/`E5` dawne WC, `E6` „Bunkier”, `E7` lewe (wschodnie) skrzydło, `E8` prawe (zachodnie) skrzydło.
- **Korekta współczesna:** zdjęcia potwierdzają, że w miejscach `E4` i `E5` są dziś **okna, nie drzwi** — czynnych wejść z zewnątrz jest **sześć**.
- **Taras południowo-wschodni** z rysunków 1954 r. został rozebrany (nie modelować), a prowadzące nań drzwi w bibliotece zamurowano na okno.
- **Klatki schodowe (5):** główna (okrągła, marmurowa, z rzeźbą lwa z rogiem obfitości i witrażem), prawego skrzydła (drewniana, przedłużona na poddasze), lewego skrzydła, mała boczna (metalowa z ażurowymi podstopnicami) oraz schody w wieży.
- **Główna klatka:** środek `(20,54; 13,10)`, promień zewn. `1,65 m`, wewn. `0,15 m` (użyj wspólnej osi dla obu kondygnacji; pliki JSON podają lekko rozbieżne środki osobno dla parteru i piętra).
- **Przebudowy I piętra i poddasza (projekt 2006):** część opisowa ([opis-projektu-2006-willa-i-palac.pdf, s. 14](dokumentacja/poddasze-2018/opis-projektu-2006-willa-i-palac.pdf)) wymienia w projekcie docelowym: wydzielenie korytarza łączącego skrzydło zachodnie z głównym, otworzenie korytarza głównego przy głównej klatce kosztem likwidacji jednej sali, modernizację węzłów sanitarnych na parterze oraz adaptację całego poddasza (20 pozycji w tabeli na s. 14). Przetarg ZP/3/2018 zrealizował etap prawego skrzydła (poz. 14–18 i 20 z tego zestawienia).

---

## 5. Numery i funkcje sal (korekty wobec dawnych planów)

**Kody w plikach `plany/*.json` to wyłącznie identyfikatory wielokątów z Planu V4, a NIE pewne numery na drzwiach.** Kanoniczny wykaz pewności znajduje się w [sale.csv](sale.csv).

| Kod w JSON | Ustalona rzeczywistość | Pewność |
|---|---|---|
| `22a` | **Sala 21** (informatyczna), północny koniec prawego skrzydła | potwierdzone |
| `22` | **Sala 22** (j. angielski) | potwierdzone |
| `21` | **Sala 22A** (j. angielski) | potwierdzone |
| `INF` | Nie jest pracownią informatyczną (funkcja nieznana) | sprzeczne z V4 |
| `GAB-DYR` | Pokój z wykuszem — sekretariat | prawdopodobne |
| `GAB-W0` | Gabinet dyrektora z dębową boazerią i wejściem do wieży | prawdopodobne |
| `SEKR` | Funkcja nieznana (nazwa z V4 sprzeczna z filmem) | sprzeczne z V4 |
| `12`, `13`, `14` | Wg sprawozdania powiatu (2020) sale 12–14 leżą przy korytarzu głównej klatki | sprzeczne z V4 |
| `24`, `25` | Pasują raczej do sal na poddaszu (wg zdjęć i planu lekcji) | sprzeczne z V4 |

Podstawy:
- Numery **21, 22 i 22A** widnieją wprost na [rzucie I piętra](dokumentacja/poddasze-2018/rzut-pietra.pdf); [plan lekcji](dokumentacja/plan-lekcji/DobryPlanNowy.html) wiąże 21 z informatyką, a 22 i 22A z angielskim; [film TikTok cz. 1](filmy/oryginaly/tt_7237773466546556187.mp4) (64–70 s) potwierdza to samo.
- **Sekretariat i gabinet:** film w 36. sekundzie podpisuje ujęcie wykusza „Sekretariat szkolny oraz biuro Pani Dyrektor”.
- **Poddasze prawego skrzydła:** film (68–70 s) podpisuje II piętro „również informatyczna oraz j. angielski”. Dwie sale mają wg projektu `55,32 m²` (poz. 14) i `33,82 m²` (poz. 18); to numery pozycji projektowych, niekoniecznie numery na drzwiach.
- **Sala 18:** PFU powiatu ([01-program.pdf, s. 7](dokumentacja/powiat/01-program.pdf)) umieszcza ją na parterze (`24,91 m²`, z zapleczem), a errata wspomina sztukaterię i magazynek pod schodami. Najbliżej tego opisu jest kształt `5` (`26,19 m²` przy schodach bocznych) — hipoteza, lokalizacja pozostaje **nieustalona**.

---

## 6. Pozostałe budynki kampusu

Obrysy geodezyjne, okapy i kalenice wszystkich budynków znajdują się w [pomiary/campus_buildings_measured.json](pomiary/campus_buildings_measured.json). Przed modelowaniem każdej bryły potwierdź jej funkcję na zdjęciach i planie zespołu ([zespol-plan-strona-23.jpg](dokumentacja/rzuty/zespol-plan-strona-23.jpg)).

| Budynek | `uid` | Dostępne źródła i kluczowe wymiary |
|---|---|---|
| **Pałac** (ul. Główna 2a) | `bldg_065` | Pełne rzuty 2 kondygnacji, poddasze zachodnie, elewacje, 48 str. karty NID, filmy i zdjęcia |
| **Willa pałacowa** (ul. Główna 2b) | `bldg_067` | [Rzuty parteru i piętra](dokumentacja/rzuty/willa-parter-strona-11.jpg) (`21,44 × 12,77 m`, wys. parter+piętro `6,50 m`), opis techniczny projektu 2006 ([s. 3–12](dokumentacja/poddasze-2018/opis-projektu-2006-willa-i-palac.pdf): `21,50 × 12,90 m`, kalenica `12,60 m`), film z wnętrza ([TikTok cz. 2](filmy/oryginaly/tt_7293258472861240609.mp4)) |
| **Sala gimnastyczna** (dawna ujeżdżalnia, ul. Główna 2d) | `bldg_066` | Opis i zdjęcia w [karcie zespołu](dokumentacja/nid/zespol-161508.pdf) (s. 7–8, 27–30), sklepienie kolebkowe z lunetami, 7 osi, `280 m²`, zdjęcia i filmy wnętrza — **brak rzutu** |
| **Stajnia** (dawna obora I, dz. 82/39) | `bldg_055` | Opis i zdjęcia w karcie zespołu (s. 11–12), film Echo24 (`yt_S7J4knoAVLQ`, 120 s) i TikTok (`tt_7436115702697790743`), **trzy nawy, okrągłe kolumny** — **brak rzutu** |
| **Internat i stołówka** (ul. Główna 2c) | `bldg_010` | 22 zdjęcia (`zdjecia/internat/`), film o remoncie 2016–2020 z wizualizacją elewacji (`yt_HXx4ugS3DNE`), obrys ok. `65 × 13 m` — **brak rzutu** |
| **Kryta ujeżdżalnia** (stadnina „Tarant”) | `bldg_057` | Zdjęcie wnętrza (`zdjecia/baza/`), zdjęcia z drona (`yt_qotwLqKQLmM`), obrys |
| **Spichlerz** | `bldg_012` | Opis w karcie zespołu, zdjęcia, obrys |
| **Centrum Kształcenia Młodzieży (CKM)** | `bldg_061` | Film z zewnątrz (`tt_7293258472861240609`, 48 s), opis prac w PFU powiatu, obrys |
| **Pawilon parkowy** | *(w parku)* | Pełna [karta NID](dokumentacja/nid/pawilon-161526.pdf) (`31 m²`, kubatura `124 m³`, 10 str. z planem parku) |

Wnętrza budynków bez rzutów można modelować wyłącznie jako wyraźnie oznaczone przybliżenie.

---

## 7. Priorytetowa lista do sprawdzenia na miejscu (w szkole)

Materiały zebrane podczas wizyty wrzucaj bezpośrednio do [materialy-wlasne/](materialy-wlasne/README.md). Do większości punktów wystarczy smartfon i miarka/dalmierz:

1. **Zdjęcia planów ewakuacyjnych ze ścian** — po jednym z każdej kondygnacji i każdego budynku (`materialy-wlasne/plany-ewakuacyjne/`). Jednym ruchem rozstrzygają współczesne podziały ścian, numerację sal i większość pytań poniżej.
2. **Liczba stopni i wysokość jednego stopnia** na głównej klatce schodowej (parter → I piętro) oraz na klatce wschodniej.
3. **Różnica poziomów podłóg I piętra** między prawym skrzydłem, częścią środkową a lewym skrzydłem.
4. **Wysokość progu wejścia głównego (`E2`)** względem bruku dziedzińca.
5. **Aktualne numery na drzwiach sal:** szczególnie gdzie są dziś sale `5`, `12`, `13`, `14`, `16`, `18`, `23`, `24`, `25`.
6. **Potwierdzenie sekretariatu i gabinetu dyrektora** (czy sekretariat to pokój z wykuszem `GAB-DYR`).
7. **Układ toalet po przebudowie z 2023 r.** (przetarg `2023/BZP 00138592/01`).
8. **Krótkie ciągłe nagrania wideo z przejścia korytarzami** oraz zdjęcia pomieszczeń mających w [sale.csv](sale.csv) status `nieustalone` lub `sprzeczne`.

Do formalnego pozyskania rzutów powykonawczych od szkoły lub Starostwa Powiatowego służy gotowy [szablon wniosku UDIP](dokumentacja/wniosek-udip-szablon.md).
