# Katalog dokumentacji źródłowej

Wszystkie materiały pisane, skany kart ewidencyjnych NID, rysunki techniczne i dokumenty przetargowe zebrane z gałęzi `codex`, `claude` i `gemini`. Pełne wykazy z adresami URL, uwagami o przycięciu/optymalizacji oraz aktualnymi sumami SHA-256 znajdują się w:
- [zrodla.csv](zrodla.csv) — dokumenty PDF i skany archiwalne,
- [zrodla-uzupelnienie.csv](zrodla-uzupelnienie.csv) — filmy źródłowe, chmura LiDAR i 48 stron karty pałacu,
- [zrodla-manifest.json](zrodla-manifest.json) — maszynowy manifest źródeł (GUGiK, OSM, e-Zamówienia, YouTube, TikTok, WWW).

Dodatkowe opracowania tekstowe w tym katalogu:
- [informacje-o-szkole.md](informacje-o-szkole.md) — syntetyczna historia szkoły i pałacu oraz znane funkcje wnętrz,
- [zrodla-rekonstrukcji.md](zrodla-rekonstrukcji.md) — szczegółowy opis źródeł i porównań z gałęzi `codex`/`claude`,
- [wniosek-udip-szablon.md](wniosek-udip-szablon.md) — gotowy szablon wniosku o udostępnienie rzutów w trybie informacji publicznej,
- [tekst/](tekst/) — czyste warstwy tekstowe wyekstrahowane ze wszystkich PDF-ów (do szybkiego przeszukiwania).

---

[Audyt kompletności i numeracja przywróconych stron](audyt.md)

## 1. Karty ewidencyjne NID i wyciąg katalogu PP PKZ (`nid/`)

Karty z 2000 r. (autorka: Iwona Rybka-Ceglecka) dla zespołu wpisanego do rejestru zabytków pod nr `499/W`. Duże pliki PDF zostały zoptymalizowane z pełnym zachowaniem stron, warstwy OCR i pełnej rozdzielczości na arkuszach rzutów/planów.

| Plik lokalny | Zakres i rozmiar | Źródło |
|---|---:|---|
| [nid/palac-161512/](nid/palac-161512/) | 48 stron JPG + OCR (`karta_biala_text.txt`, `karta_biala_ocr.json`) | [NID 161512](https://zabytek.pl/pl/api/download?type=doc_pdf&doc=PL.1.9.ZIPOZ.NID_N_02_EN.161512) |
| [nid/zespol-161508.pdf](nid/zespol-161508.pdf) | 32 str., 17,46 MB *(zoptymalizowane z 91,85 MB)* — plan całego zespołu na s. 23 | [NID 161508](https://zabytek.pl/pl/api/download?type=doc_pdf&doc=PL.1.9.ZIPOZ.NID_N_02_EN.161508) |
| [nid/willa-161514.pdf](nid/willa-161514.pdf) | 16 str., 8,52 MB *(zoptymalizowane z 40,95 MB)* — rzuty parteru i piętra na s. 11–12 | [NID 161514](https://zabytek.pl/pl/api/download?type=doc_pdf&doc=PL.1.9.ZIPOZ.NID_N_02_EN.161514) |
| [nid/pawilon-161526.pdf](nid/pawilon-161526.pdf) | 10 str., 5,42 MB *(zoptymalizowane z 38,48 MB)* — plan parku i pawilonu na s. 7–8 | [NID 161526](https://zabytek.pl/pl/api/download?type=doc_pdf&doc=PL.1.9.ZIPOZ.NID_N_02_EN.161526) |
| [nid/katalog-pp-pkz-krzyzowice.pdf](nid/katalog-pp-pkz-krzyzowice.pdf) | 3 str., 0,20 MB *(wyciąg z 481 str. / 6,49 MB: str. 1–2 i 147 — tylko Krzyżowice)* | [NID katalog PP PKZ](https://nid.pl/wp-content/uploads/2021/07/04_PP-PKZ-Wroclaw-Pracownia-Projektowa.pdf) |

### Najważniejsze strony karty pałacu (`nid/palac-161512/`)
*(Jedna kanoniczna kopia bez duplikatów; wszystkie 48 stron w pełnej rozdzielczości z archiwum gałęzi `claude`.)*

| Strona | Zawartość |
|---|---|
| [strona-01.jpg](nid/palac-161512/strona-01.jpg) | Strona tytułowa, widok pałacu od dziedzińca, metryczka |
| [strona-03.jpg](nid/palac-161512/strona-03.jpg) | Prace budowlane, kubatura, przebudowy do 2000 r. |
| [strona-12.jpg](nid/palac-161512/strona-12.jpg) – [strona-14.jpg](nid/palac-161512/strona-14.jpg) | Szczegółowy opis reprezentacyjnych wnętrz (hol, pokój holenderski, kancelaria, gabinet, klatka, salon, wieża) |
| [strona-15.jpg](nid/palac-161512/strona-15.jpg) | Spis ilustracji i datowanie inwentaryzacji (1954 i 1983) |
| [strona-19.jpg](nid/palac-161512/strona-19.jpg) | Plan sytuacyjny kampusu z funkcjami budynków |
| [strona-20.jpg](nid/palac-161512/strona-20.jpg) | **Rzut parteru z wymiarami (1983)** — główna podstawa wektoryzacji |
| [strona-22.jpg](nid/palac-161512/strona-22.jpg) | **Rzut I piętra (1983)** — główna podstawa wektoryzacji |
| [strona-23.jpg](nid/palac-161512/strona-23.jpg) | **Rzut parteru (1954)** — sklepienia i nazwy historyczne wnętrz |
| [strona-25.jpg](nid/palac-161512/strona-25.jpg) | **Rzut I piętra (1954)** — układ reprezentacyjny i salon z wykuszem |
| [strona-26.jpg](nid/palac-161512/strona-26.jpg) | **Elewacja północna (od dziedzińca)** |
| [strona-27.jpg](nid/palac-161512/strona-27.jpg) | **Elewacja południowa (od ogrodu)** |
| [strona-28.jpg](nid/palac-161512/strona-28.jpg) | **Elewacja wschodnia** |
| [strona-29.jpg](nid/palac-161512/strona-29.jpg) – [strona-30.jpg](nid/palac-161512/strona-30.jpg) | Schematy dekoracji sufitów parteru i I piętra |
| [strona-31.jpg](nid/palac-161512/strona-31.jpg) – [strona-48.jpg](nid/palac-161512/strona-48.jpg) | Fotografie archiwalne elewacji, portalu, detali, wnętrz, pieców, klatki schodowej i więźby |

Wyodrębnione rzuty willi i plan zespołu do szybkiego podglądu znajdują się w [rzuty/README.md](rzuty/README.md).

---

## 2. Projekt budowlany 2006 i adaptacja prawego poddasza 2018 (`poddasze-2018/`)

Załączniki przetargu `ZP/3/2018` ([archiwum szkoły](https://archiwum.pzs-krzyzowice.wroc.pl/przetargi/)), oparte na starszym projekcie budowlanym z 2006 r.

| Plik lokalny | Strony | Zawartość |
|---|---:|---|
| [opis-projektu-2006-willa-i-palac.pdf](poddasze-2018/opis-projektu-2006-willa-i-palac.pdf) | 28 str. | **Przycięte z `przekroj.pdf` (44 str.):** str. 1–2 spis, str. 3–12 opis techniczny **willi pałacowej**, str. 13–28 opis techniczny **pałacu** (wymiary, kubatura, tabela wszystkich 20 pomieszczeń poddasza, wentylacja, elektryka). Usunięto str. 29–44 (skany uprawnień i adresów prywatnych projektantów). |
| [rysunki-poddasze.pdf](poddasze-2018/rysunki-poddasze.pdf) | 11 str. | Rzuty i instalacje poddasza (s. 1–8), [oświetlenie pałacu](poddasze-2018/rysunki-poddasze.pdf#page=9) i [schemat zasilania](poddasze-2018/rysunki-poddasze.pdf#page=10) (s. 10–11). Pominięto karty katalogowe na s. 9–10 oryginału. |
| [rzut-poddasza.pdf](poddasze-2018/rzut-poddasza.pdf) | 1 str. | Rzut adaptowanego prawego poddasza (sale proj. 14 i 18, korytarz 15, pom. 16–17, schody 20: 19 × 16,84 cm; skan obrócony o 180°). |
| [rzut-pietra.pdf](poddasze-2018/rzut-pietra.pdf) | 1 str. | Rzut I piętra prawego skrzydła z numerami klas **1.21, 1.22, 1.22A**, rzędną `+3,34 m` i schodami (`18 × 18,6 cm`). *(Usunięto identyczny duplikat `rzut-pietra-czesc.pdf`.)* |
| [wiezba2018.pdf](poddasze-2018/wiezba2018.pdf) | 1 str. | Rzut więźby dachowej i otworów w połaciach prawego skrzydła. |
| [siwz.pdf](poddasze-2018/siwz.pdf) | 23 str. | SIWZ postępowania `ZP/3/2018` (zakres: 2 sale, 2 pom. gospodarcze, korytarz, schody). |
| [st2018.pdf](poddasze-2018/st2018.pdf) | 58 str. | Specyfikacja techniczna (podłoga OSB nad jętkami, właz, ścianki kolankowe `0,80 m`, wykładzina, stolarka). |
| [odpowiedzi2018.pdf](poddasze-2018/odpowiedzi2018.pdf) | 1 str. | Odpowiedzi szkoły (podtrzymanie podłogi technicznej i dwoje drzwi gospodarczych). |
| [wybor.pdf](poddasze-2018/wybor.pdf) | 2 str. | Zawiadomienie o wyborze wykonawcy z 6 czerwca 2018 r. |

---

## 3. Powiat wrocławski — projekt „Czas na Krzyżowice” (`powiat/`)

| Plik lokalny | Strony | Opis |
|---|---:|---|
| [powiat/01-program.pdf](powiat/01-program.pdf) | 36 str. | Program funkcjonalno-użytkowy (wrzesień 2018): opis prac w pałacu (sala 18 na s. 7), stajni, CKM, gabinecie zabiegowym |
| [powiat/02-errata.pdf](powiat/02-errata.pdf) | 4 str. | Errata do PFU (zmiany w pałacu i magazynku pod schodami na s. 1–2) |
| [powiat/03-opis-zamowienia.pdf](powiat/03-opis-zamowienia.pdf) | 10 str. | Opis przedmiotu zamówienia |
| [powiat/04-schemat-terenu.pdf](powiat/04-schemat-terenu.pdf) | 1 str. | Schemat lokalizacji budynków 1:2000 (pałac = 1, stajnia, ujeżdżalnia, CKM) |
| [powiat/05-realizacja.pdf](powiat/05-realizacja.pdf) | 2 str. | Raport z wykonanych prac (adaptacja sali 18 na s. 1) |

---

## 4. Plan lekcji (`plan-lekcji/`)

- [DobryPlanNowy.html](plan-lekcji/DobryPlanNowy.html) — pobrany publiczny plan lekcji PZS nr 1 (październik 2026) z pełnym wykazem symboli sal (`5`, `7`, `8`, `12–18`, `20–25`, `22a`, `W11–W15`, `CKM`, `GZ`, `KZ`, `SG`).
- [timetable_rooms.json](plan-lekcji/timetable_rooms.json) — przetworzone zestawienie sal, przedmiotów i liczby godzin lekcyjnych.
