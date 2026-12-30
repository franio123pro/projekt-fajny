# Szkoła w Krzyżowicach — spacer 3D (`codex`)

[Przegląd modelu, źródła i plan dalszych prac](projekt3/PRZEGLAD_MODELU.md)

Uruchom `python build_pages.py` i otwórz `Krzyzowice-3.html`. Kliknij widok i poruszaj się klawiszami **WASD**. **M** otwiera listę miejsc, **L** plan, **I** opis źródeł, **V** widok z lotu. Trasę przez pałac możesz zacząć w punkcie „Wejście ogrodowe E1”.

### Spacer według rzutów NID

Wybierz **Rzuty NID • spacer** w prawym górnym rogu lub w menu **M**. Przejdź z dziedzińca przez portal E2 do ogrodu E1 albo wejdź bocznymi drzwiami E3 pod schody. Na planie **L** możesz wybrać każde z 69 pomieszczeń parteru i piętra. **I** pokazuje opis, źródło i pewność ustaleń. Przycisk **Spacer z wyposażeniem** przywraca widok całego kampusu i poddasza.

[Co odwzorowuje tryb NID i jak sprawdzić trasy](projekt3/PRZEGLAD_MODELU.md#spacer-według-rzutów-nid)

## Wspólna dokumentacja projektu

Główna gałąź (`main`) pełni rolę **wspólnego, zweryfikowanego źródła prawdy (Golden Source)** dla projektu cyfrowego bliźniaka 1:1 **Powiatowego Zespołu Szkół nr 1 w Krzyżowicach** (ul. Główna 2, 55-040 Krzyżowice, gm. Kobierzyce, pow. wrocławski, nr rej. zabytków `499/W`).

Na gałęzi `main` **celowo nie ma kodu aplikacji, modeli 3D (`.blend`/`.glb`) ani wygenerowanych tekstur**. Stanowi ona lekką, posegregowaną i kompletną bazę dokumentacyjną dla trzech niezależnych gałęzi implementacyjnych:

| Gałąź | Rola | Technologia |
|---|---|---|
| **`main`** | **Golden Source dokumentacji** (ta gałąź) | Dokumenty, karty NID, rzuty, geodane, zdjęcia, filmy, ustalenia, strefa na własne nagrania |
| **`codex`** | Implementacja nr 1 (kopia dawnego `main`) | Three.js (`projekt3/`), spacer 3D w przeglądarce |
| **`claude`** | Implementacja nr 2 | Blender 5.3 + skryptowa budowa + spacer 3D (`model/`, `spacer/`) |
| **`gemini`** | Implementacja nr 3 | Blender 5.3 + pipeline Python + Vite/Three.js (`scripts/`, `blender/`, `app/`) |

---

## Zacznij tutaj

| Plik | Do czego służy |
|---|---|
| [USTALENIA.md](USTALENIA.md) | **Jedno źródło prawdy** — hierarchia źródeł, układ współrzędnych, wysokości, rozstrzygnięcia sporów i lista pytań do sprawdzenia na miejscu |
| [sale.csv](sale.csv) | **Kanoniczny rejestr pomieszczeń pałacu** (75 pozycji: parter, I piętro, poddasze zachodnie) z poziomem pewności i źródłem |
| [dokumentacja/README.md](dokumentacja/README.md) | Pełny katalog kart zabytków NID, rzutów, dokumentów powiatu, projektu budowlanego 2006 / przetargu 2018 i wykazu źródeł |
| [materialy-wlasne/README.md](materialy-wlasne/README.md) | **Jak dorzucać własne nagrania, zdjęcia i pomiary ze szkoły** oraz propagować je na gałęzie implementacyjne |

---

## Mapa katalogów

| Katalog | Zawartość | Indeks |
|---|---|---|
| `dokumentacja/` | Karty ewidencyjne NID (pałac, zespół, willa, pawilon), wyciąg katalogu PP PKZ, projekt 2006 / przetarg 2018 (`poddasze-2018/`), projekt powiatu „Czas na Krzyżowice”, plan lekcji, warstwy tekstowe PDF, szablon wniosku UDIP, wykazy źródeł z SHA-256 | [dokumentacja/README.md](dokumentacja/README.md) |
| `plany/` | Zweryfikowane, metryczne plany wektorowe parteru i I piętra pałacu (`*_corrected.json`) oraz obrazy kontrolne QA (nałożenie na skany 1983, sklepienia i sztukaterie 1954) | [plany/README.md](plany/README.md) |
| `pomiary/` | Oficjalne geodane GUGiK i OSM: chmura LiDAR przycięta do kampusu (`±260 m`), NMT, ortofotomapa 2025, pomierzone obrysy i wysokości wszystkich budynków, drzewa z LiDAR, działki, początek układu EPSG:2180 | [pomiary/README.md](pomiary/README.md) |
| `zdjecia/` | Fotografie referencyjne: baza dydaktyczna (16), internat i stołówka (22), Wikimedia Commons / Fotopolska (24 + manifest) oraz arkusze podglądowe (contact sheets) wszystkich kart i filmów | [zdjecia/README.md](zdjecia/README.md) |
| `filmy/` | 15 filmów źródłowych (spacery TikTok PZS, filmy YouTube szkoły, 2 reportaże Telewizji Echo24) + wycięte klatki kluczowe + spis zawartości | [filmy/README.md](filmy/README.md) |
| `materialy-wlasne/` | **Strefa robocza na przyszłe materiały własne** (zdjęcia planów ewakuacyjnych, pomiary miarką/dalmierzem, nagrania wideo z telefonu, odpowiedzi UDIP) | [materialy-wlasne/README.md](materialy-wlasne/README.md) |
| `archiwum/` | Historyczne plany, zasady pracy i raporty ze wszystkich trzech gałęzi (`codex/`, `gemini/`, `claude/`) — wyłącznie dla kontekstu i prześledzenia pochodzenia ustaleń | [archiwum/README.md](archiwum/README.md) |

---

## Praca z gałęziami (rebase na `main`)

`main` zawiera wyłącznie bazę dokumentacyjną i nigdy nie modyfikuje katalogów implementacyjnych (`projekt3/`, `model/`, `spacer/`, `app/`, `blender/`, `scripts/`).

### 1. Dodawanie nowych materiałów z terenu (na `main`)
1. Przełącz się na `main`: `git checkout main`
2. Wrzuć nowe zdjęcia, filmy, plany ewakuacyjne lub pomiary do odpowiedniego podkatalogu w [materialy-wlasne/](materialy-wlasne/README.md).
3. Zaktualizuj [USTALENIA.md](USTALENIA.md), [sale.csv](sale.csv) i [dokumentacja/zrodla-uzupelnienie.csv](dokumentacja/zrodla-uzupelnienie.csv).
4. Zrób commit i wypchnij na `origin/main`.

### 2. Aktualizacja gałęzi implementacyjnej (`codex`, `claude`, `gemini`) po zmianach na `main`
- **Jednorazowe podpięcie istniejącej gałęzi pod nowy korzeń `main`** (ponieważ `codex`, `claude` i `gemini` miały wcześniej niezależne historie):
  ```powershell
  git checkout <nazwa-galezi>
  git merge main --allow-unrelated-histories
  ```
  *(Alternatywnie, jeśli chcesz przenieść commity gałęzi bezpośrednio na `main`: `git rebase --onto main --root <nazwa-galezi>`.)*
- **Każda kolejna aktualizacja po dopisaniu nowej dokumentacji na `main`:**
  ```powershell
  git fetch origin
  git checkout <nazwa-galezi>
  git rebase origin/main
  ```

---

## Audyt, przycięcie i optymalizacja plików źródłowych

[Wyniki audytu historii gałęzi](dokumentacja/audyt.md) obejmują odzyskane rysunki instalacji elektrycznej pałacu, skany NID i notatki o rekonstrukcji.

| Plik źródłowy | Przed | Po | Co zrobiono |
|---|---:|---:|---|
| `dokumentacja/nid/katalog-pp-pkz.pdf` → [katalog-pp-pkz-krzyzowice.pdf](dokumentacja/nid/katalog-pp-pkz-krzyzowice.pdf) | 6,49 MB (481 str.) | **0,20 MB (3 str.)** | Wycięto 478 stron innych miejscowości Dolnego Śląska; zachowano okładkę, wstęp i str. 147 (Krzyżowice) |
| [dokumentacja/nid/zespol-161508.pdf](dokumentacja/nid/zespol-161508.pdf) | 91,85 MB (32 str.) | **17,46 MB (32 str.)** | Cały plik dotyczy Krzyżowic; zachowano 100% stron, OCR i pełną rozdzielczość planu s. 23, zoptymalizowano skany stron tekstowych (szarość) |
| [dokumentacja/nid/willa-161514.pdf](dokumentacja/nid/willa-161514.pdf) | 40,95 MB (16 str.) | **8,52 MB (16 str.)** | Zachowano 100% stron, OCR i pełną rozdzielczość rzutów (s. 11–12), zoptymalizowano skany tekstu |
| [dokumentacja/nid/pawilon-161526.pdf](dokumentacja/nid/pawilon-161526.pdf) | 38,48 MB (10 str.) | **5,42 MB (10 str.)** | Zachowano 100% stron, OCR i pełną rozdzielczość planów parku (s. 7–8), zoptymalizowano tekst |
| [dokumentacja/nid/palac-161512/](dokumentacja/nid/palac-161512/) (48 str.) | 31,31 MiB po scaleniu | **130,99 MiB** | Przywrócono wszystkie 48 skanów z `17719d2` bez ponownej kompresji. |
| `przekroj.pdf` → [opis-projektu-2006-willa-i-palac.pdf](dokumentacja/poddasze-2018/opis-projektu-2006-willa-i-palac.pdf) | 1,68 MB (44 str.) | **1,11 MB (28 str.)** | Zachowano cały opis techniczny willi (s. 3–12) i pałacu (s. 13–28); usunięto 16 stron skanów uprawnień i adresów prywatnych projektantów (s. 29–44) |
| `rysunki.pdf` → [rysunki-poddasze.pdf](dokumentacja/poddasze-2018/rysunki-poddasze.pdf) | 0,50 MB (13 str.) | **0,37 MiB (11 str.)** | Zachowano s. 1–8 i 11–13. Pominięto tylko karty katalogowe na s. 9–10. |
| `rzut-pietra-czesc.pdf` | 0,09 MB (1 str.) | *usunięto* | Identyczny skan jak [rzut-pietra.pdf](dokumentacja/poddasze-2018/rzut-pietra.pdf) |
| `filmy/oryginaly/*.mp4` (6 największych plików > 15 MB) | 242,93 MB (15 plików) | **200,81 MB (15 plików)** | Rekompresja H.264 CRF 24 (m.in. `yt_L2sUCDzRdoY.mp4` z 54,04 MB → 36,40 MB), brak plików przekraczających próg 50 MB GitHuba |

---

*Prawa do archiwalnych skanów NID, dokumentów powiatu, zdjęć i filmów należą do ich autorów. Repozytorium służy do dokumentacji i pracy nad cyfrowym modelem szkoły.*
