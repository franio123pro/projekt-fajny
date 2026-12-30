# Audyt dokumentacji PZS nr 1 w Krzyżowicach • 30 grudnia 2026

W scalonym zbiorze brakowało trzech stron projektu elektrycznego pałacu. Zmniejszono też 36 skanów karty pałacu i pominięto część notatek porównujących rzuty ze współczesnym układem szkoły.

## Odzyskane rysunki

Źródłem jest `17719d2:dokumentacja/poddasze-2018/rysunki.pdf` z gałęzi `claude`. W [obecnym PDF](poddasze-2018/rysunki-poddasze.pdf) strony 1–8 pozostały na swoich miejscach. Poniżej podano numery stron pliku, niezależnie od numeracji rysunków w tabelkach.

| Oryginał | Obecny PDF | Zawartość |
|---|---|---|
| 9–10 | pominięte | Karty katalogowe producentów |
| 11 | [9](poddasze-2018/rysunki-poddasze.pdf#page=9) | Fragment projektu oświetlenia w skali 1∶100, z oznaczeniami sal seminaryjnych, holu, schodów i sanitariatów |
| 12–13 | [10](poddasze-2018/rysunki-poddasze.pdf#page=10) i [11](poddasze-2018/rysunki-poddasze.pdf#page=11) | Dwa różnie wykadrowane skany schematu zasilania pałacu ze stycznia 2007 r. |

Porównanie obrazu każdej z 11 stron po wyrenderowaniu w PyMuPDF wykazało zgodność piksel po pikselu z odpowiednią stroną źródłową. Oznaczenia na projekcie dokumentują planowane rozwiązania. Sam schemat nie potwierdza dzisiejszego układu pomieszczeń.

## Skany i opisy

- W [karcie pałacu](nid/palac-161512/) przywrócono 48 plików z katalogu `dokumentacja/nid/palac-161512-strony/` w `17719d2`. Strony 1–18 i 31–48 odzyskały większą rozdzielczość. Strony 19–30 miały już pełne wymiary, ale przeszły ponowną kompresję. Tekst OCR obu wersji jest zgodny po ujednoliceniu końców linii.
- Z tego samego commitu pochodzą [rzuty willi i plan zespołu](rzuty/README.md) sprzed ponownej kompresji. Każdy skan ma jedną ścieżkę na gałęzi głównej. Sumy SHA-256 zawierają [wykaz główny](zrodla.csv) i [uzupełnienie](zrodla-uzupelnienie.csv).
- [Notatki porównawcze Codex](../archiwum/codex/zrodla.md) zachowują odsyłacze do materiałów szkoły i powiatu oraz interpretacje rzutów z `73e64e7`. Założenia poszczególnych modeli pozostają w archiwum.

## Zakres i ograniczenia

Punktem odniesienia był `main` w `2217520`. Porównano identyfikatory zawartości plików w drzewach wszystkich 32 commitów poza wspólną podstawą, również plików później usuniętych lub przemianowanych.

| Gałąź | Sprawdzony koniec historii | Commity poza podstawą |
|---|---|---:|
| codex | `6c99070` | 23 |
| claude | `faf7fa1` | 6 |
| gemini | `f6269bd` | 3 |

W katalogu PP PKZ sprawdzono tekst wszystkich 481 stron. Wpisy dla Krzyżowic są na zachowanej stronie 147. Strony 1–28 opisu projektu odpowiadają oryginałowi. Dalej znajdują się dokumenty uprawnień projektantów. Osobny fragment rzutu piętra po wyrenderowaniu jest identyczny z zachowanym rzutem.

Zakres obejmuje dokumentację szkoły dostępną w tej historii Git. Nie obejmuje nieopublikowanych materiałów, wcześniejszych historii niedostępnych po przepisaniu gałęzi ani niezależnej weryfikacji stanu budynków. Pominięto zasoby aplikacji, rendery modeli, hipotetyczne wnętrza, zastąpione wersje planów i materiały innych miejscowości.
