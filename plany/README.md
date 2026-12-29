# Plany wektorowe pałacu (`plany/`)

Zweryfikowane, metryczne plany ścian, ścianek działowych, otworów i pomieszczeń pałacu w lokalnym układzie współrzędnych `(u, v)` w metrach, skalibrowane do obrysu geodezyjnego BDOT10k (średni błąd dopasowania `0,03 m`, maks. `0,12 m`).

## Zawartość

| Plik | Opis |
|---|---|
| [palace_ground_corrected.json](palace_ground_corrected.json) | Parter: wielokąty murów nośnych, ścianek działowych, kabin WC, 8 wejść (`E1–E8`), 36 drzwi wewnętrznych, 42 okna, 37 pomieszczeń ze sklepieniami |
| [palace_first_corrected.json](palace_first_corrected.json) | I piętro: wielokąty murów i ścianek, 33 drzwi wewnętrzne, 50 okien, 32 pomieszczenia |
| [qa_palace_ground_corrected.png](qa_palace_ground_corrected.png) | Kontrola wzrokowa parteru nałożona na skan s. 20 (1983) |
| [qa_palace_first_corrected.png](qa_palace_first_corrected.png) | Kontrola wzrokowa I piętra nałożona na skan s. 22 (1983) |
| [qa_palace_ground_on_vaults.png](qa_palace_ground_on_vaults.png) | Parter nałożony na rysunek sklepień s. 23 (1954) |
| [qa_palace_first_on_stucco.png](qa_palace_first_on_stucco.png) | I piętro nałożone na rysunek sztukaterii s. 25 (1954) |

## Ważne zastrzeżenia przed użyciem w modelu

1. **Rzędne pionowe (`levels_z`, `z_bottom`, `z_top`)** zapisane wewnątrz plików JSON pochodzą jeszcze z Planu V4 (`I piętro = 3,50 m`, `okap = 7,12 m`). Zgodnie z [../USTALENIA.md](../USTALENIA.md#3-wymiary-i-wysokości-pałacu) należy je przeliczyć do zweryfikowanych poziomów (`I piętro = 3,69 m`, `okap = 6,45 m`, `kalenica główna = 12,85 m`).
2. **Wejścia `E4` i `E5`** (dawne WC od dziedzińca) są dziś **oknami** — patrz [../USTALENIA.md](../USTALENIA.md#4-układ-wejścia-i-klatki-schodowe-pałacu).
3. **Kody pomieszczeń** to identyfikatory geometrii, niekoniecznie współczesne numery na drzwiach — aktualną mapę numerów i pewność sprawdź w [../sale.csv](../sale.csv).
4. **Oś klatki głównej** w obu plikach różni się o kilkanaście centymetrów; stosuj wspólną oś `(20,54; 13,10)` z [../USTALENIA.md](../USTALENIA.md).
5. **Prawe skrzydło I piętra:** rysunek projektu z 2006 r. ([../dokumentacja/poddasze-2018/rzut-pietra.pdf](../dokumentacja/poddasze-2018/rzut-pietra.pdf)) ma pierwszeństwo przed rzutem 1983 (m.in. usunięte kabiny w `ZAP-W1` i nowe schody na poddasze).

Celowo pominięto dawne pliki `palace_*_exact.json` i `campus_*_exact.json` (zastąpione wersjami `*_corrected.json` lub zawierające zgadywane wnętrza).
