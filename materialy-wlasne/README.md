# Materiały własne z terenu (`materialy-wlasne/`)

To jest dedykowana strefa na gałęzi `main` do wrzucania **własnych nagrań, zdjęć, planów ewakuacyjnych, pomiarów i odpowiedzi na wnioski UDIP** zebranych bezpośrednio w szkole. Każda wrzutka tutaj po zacommitowaniu na `main` staje się od razu dostępna dla wszystkich trzech gałęzi implementacyjnych (`codex`, `claude`, `gemini`) po zwykłym `git rebase origin/main`.

## Gdzie co wrzucać

| Podkatalog | Co tu wrzucać | Zalecane nazewnictwo |
|---|---|---|
| `plany-ewakuacyjne/` | Zdjęcia planów ewakuacyjnych ze ścian każdego piętra i budynku (priorytet nr 1!) | `RRRR-MM-DD_palac_parter.jpg`, `RRRR-MM-DD_willa_p1.jpg` |
| `pomiary-terenowe/` | Notatki w Markdown/CSV z pomiarów miarką lub dalmierzem (wysokość stopni, progu `E2`, różnice poziomów, szerokości drzwi) | `RRRR-MM-DD_pomiary_schody_progi.md` |
| `zdjecia/` | Zdjęcia konkretnych sal, korytarzy, detali, tabliczek z numerami sal | `RRRR-MM-DD_palac_sala-18_01.jpg` |
| `filmy/` | Ciągłe nagrania przejścia korytarzami i klatkami schodowymi (najlepiej < 40 MB na plik; cięższe filmy warto przed commitem skompresować H.264 CRF 24 lub zapisać klatki) | `RRRR-MM-DD_palac_lewe-skrzydlo.mp4` |
| `dokumenty-udip/` | Odpowiedzi szkoły lub Starostwa Powiatowego na [wniosek UDIP](../dokumentacja/wniosek-udip-szablon.md) (rzuty powykonawcze PDF/DWG) | `RRRR-MM-DD_udip_rzuty-palacu.pdf` |

## Jak najlepiej nagrywać w szkole (krótka instrukcja)

1. **Plany ewakuacyjne:** rób zdjęcie prostopadle do tablicy, z całego arkusza (czytelne numery sal i oznaczenia drzwi), po jednym na każdą kondygnację.
2. **Nagrania wideo:** trzymaj telefon poziomo, idź powoli i **nie przerywaj nagrania** przy przechodzeniu między korytarzem, klatką schodową a salą — ciągłość ujęcia pozwala bezbłędnie połączyć pomieszczenia na rzucie. Na starcie filmu powiedz na głos, w którym budynku i na którym piętrze zaczynasz.
3. **Pomiary miarką/dalmierzem:** najcenniejsze 4 liczby to (a) wysokość progu wejścia głównego `E2` nad dziedzińcem, (b) liczba i wysokość stopni głównej klatki schodowej, (c) czy podłoga I piętra jest na jednym poziomie między skrzydłami, (d) wysokość pomieszczeń parteru i I piętra.

## Checklista po dorzuceniu nowych materiałów (na `main`)

1. Skopiuj pliki do właściwego podkatalogu w `materialy-wlasne/`.
2. Jeśli plik przekracza 40 MB (np. długie wideo 4K z telefonu), zmniejsz go przed commitem (np. `ffmpeg -i wejscie.mp4 -vf scale=-2:1080 -c:v libx264 -crf 24 -c:a aac -b:a 96k -movflags +faststart wyjscie.mp4`), aby nie wywoływać ostrzeżeń GitHuba.
3. Zaktualizuj fakty i status pewności w [../USTALENIA.md](../USTALENIA.md) oraz [../sale.csv](../sale.csv) (zmień `nieustalone`/`prawdopodobne` na `potwierdzone` i wskaż nowy plik jako źródło).
4. Zacommituj zmiany na `main` i wypchnij (`git push origin main`).
5. Na każdej gałęzi implementacyjnej (`codex`, `claude`, `gemini`), gdy zechcesz uwzględnić nową dokumentację, wykonaj `git rebase origin/main`.
