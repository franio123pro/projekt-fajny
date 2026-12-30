# Model pałacu i spacer: budowa, kontrole, przybliżenia

Stan na 30 grudnia 2026 r. Ocena modelu i technologii oraz propozycje dalszych prac są w [PRZEGLAD_MODELU.md](PRZEGLAD_MODELU.md).

Model powstaje w całości ze skryptów. Ręczna zmiana w `szkola.blend` zginie przy następnej budowie, więc poprawki wprowadzaj w danych i skryptach.

## Pliki

| Ścieżka | Zawartość |
|---|---|
| `dane/palac.json` | obrysy, pomieszczenia, otwory, rzędne i poprawki do rzutów |
| `skrypty/sciany.py`, `mury.py`, `dachy.py` | mury, otwory, schody, dachy, wieża, detal elewacji |
| `skrypty/wnetrza.py` | wykończenie i wyposażenie pomieszczeń |
| `skrypty/okolica.py` | teren, nawierzchnie, drzewa z LiDAR, budynki kampusu |
| `skrypty/tekstury.py`, `tekstury_dod.py` | tekstury tworzone proceduralnie, bez obcych plików |
| `skrypty/bl_wypal.py`, `napraw_atlas.py`, `bl_odszum.py` | światło pośrednie liczone w Cycles i jego odszumianie |
| `skrypty/eksport.py` | zapis modelu, map światła, kolizji i opisu pomieszczeń do `spacer/public` |
| `skrypty/bl_scena.py` | zapis sceny `szkola.blend` z własnościami `zrodlo` i `pewnosc` |
| `rejestr-wiernosci.csv` | dla każdego pomieszczenia: źródło, pewność układu i pochodzenie wykończenia |
| `skrypty/kalibracja_rzutu.py` | dopasowanie surowych skanów z 1983 r. i porównanie z nimi ścian modelu |
| `skrypty/kontrola_zdjecia.py` | położenie aparatu na zdjęciu dziedzińca z 2019 r. i porównanie z nim okien modelu |
| `kontrola/` | model nałożony na surowe skany (`skan_*.jpg`), różnica dachu względem LiDAR, zdjęcie dziedzińca obok widoku modelu z tego samego miejsca (`porownanie_dziedziniec.jpg`) |

## Budowa od nowa

Potrzebne są Blender 5.3 i Python z pakietami `numpy`, `scipy`, `shapely`, `opencv-python` i `laspy[lazrs]`. Polecenia uruchamiaj z głównego katalogu repozytorium. Wypalanie światła używa karty graficznej, a gdy jej nie ma, procesora. Dopisz `cpu` na końcu polecenia, żeby wymusić procesor. Na GeForce GTX 1050 samo wypalanie trwa około 17 minut, a wszystkie polecenia od `bl_wypal.py` około 22 minut.

```powershell
python model/skrypty/tekstury.py
python model/skrypty/tekstury_dod.py
python model/skrypty/buduj.py geo
blender -b -P model/skrypty/bl_wypal.py -- p0,p1,p2,ext,bud,V 48
python model/skrypty/napraw_atlas.py p0,p1,p2,ext,bud
blender -b -P model/skrypty/bl_odszum.py -- p0,p1,p2,ext,bud
python model/skrypty/napraw_atlas.py p0,p1,p2,ext,bud po
python model/skrypty/buduj.py glb
blender -b --factory-startup -P model/skrypty/bl_scena.py
```

## Kontrole

| Kontrola | Polecenie |
|---|---|
| nakładanie się pomieszczeń i otworów | `python model/skrypty/test_dane.py` |
| ściany względem surowych skanów z 1983 r. (`-v` wypisuje największe różnice) | `python model/skrypty/kalibracja_rzutu.py` |
| dach i elewacja poza salami, meble poza ścianami i drzwiami | `python model/skrypty/test_przenikanie.py` |
| okna od dziedzińca względem zdjęcia z 2019 r. | `python model/skrypty/kontrola_zdjecia.py` |
| podłoga pod każdymi drzwiami | `python model/skrypty/test_progi.py` |
| dach względem LiDAR, teren względem punktów gruntu | `python model/skrypty/test_lidar.py` |
| dojście do każdego pomieszczenia i z powrotem | `node spacer/test/dojscie.mjs` |

Kontrole `test_progi.py`, `test_przenikanie.py` i `test_lidar.py` uruchamiaj po `buduj.py geo`.

Wyniki z 30 grudnia 2026 r. (płynność z 29 grudnia, na poprzedniej wersji modelu):

| Kontrola | Wynik | Ocena |
|---|---|---|
| dojście z dziedzińca i powrót | 74 z 74 pomieszczeń | spełnione |
| podłoga pod drzwiami | 85 z 85 | spełnione |
| elementy dachu w salach, meble w ścianach i drzwiach | brak | spełnione |
| lico ścian względem surowego skanu, parter | mediana poniżej 0,01 m, 90% do 0,04 m, największa różnica 0,16 m | spełnione dla 90% krawędzi, plan wymagał 0,10 m |
| lico ścian względem surowego skanu, I piętro | mediana 0,02 m, 90% do 0,16 m, największa różnica 0,80 m | **niespełnione**; największe różnice są w prawym skrzydle, które odtwarza projekt z 2006 r. |
| dach względem LiDAR | mediana 0,08 m, 79% punktów do 0,20 m, 91% do 0,50 m | **niespełnione w całości**, plan wymagał 0,20 m; resztę dają głównie hełmy, lukarny, kominy i krawędzie |
| okna od dziedzińca względem zdjęcia z 2019 r. | mediana 0,09 m, 90% do 0,26 m, największa różnica 0,40 m | bez progu w planie; okna ustawiano według tego samego zdjęcia |
| teren poza strefą przy pałacu | mediana 0,02 m, 90% do 0,07 m | spełnione |
| płynność, okno 1024 × 768 | 21–38 kl./s, przy obniżonej rozdzielczości 32–51 kl./s | spełnione dla progu 20 kl./s od Szymona |

Płynność zmierzono na Intel UHD Graphics 620, rysując po 40 klatek pod rząd w siedmiu miejscach. Nie jest to pomiar podczas zwykłego chodzenia. Przy większym oknie jakość automatyczna sama obniża rozdzielczość.

## Co jest przybliżeniem

- Układ ścian pochodzi z rzutów z 1983 r., w prawym skrzydle z projektu z 2006 r. Dzisiejszy układ toalet po przebudowie z 2023 r. nie jest znany.
- Parter leży na 0,02 m, a nie na założonych w `USTALENIA.md` 0,35 m. Wynika to ze zdjęcia z 2019 r. i wysokości dachu z LiDAR, z błędem około 0,1 m. Po zmierzeniu progu popraw jedną liczbę, `posadowienie` w `dane/palac.json`. Rzędne pięter w tym pliku są zapisane przed tym przesunięciem.
- Podłoga I piętra leży wszędzie na 3,36 m, choć wysokość między piętrami pochodzi z rysunku prawego skrzydła. Klatka główna ma 21 podniesień policzonych na skanach. Liczba stopni klatki lewej jest założona.
- Korytarz `21-P` przechodzi wzdłuż sal 22A i 20, bo tylko tak zgadza się powierzchnia z tabeli z 2006 r. Drzwi `F1-20` z korytarza do sali 20 są założeniem.
- Strop łącznika przy wieży (`LACZ-1A`, `LACZ-1B`) przyjęto na 5,82 m, bo według LiDAR jego dach leży na 6,0–6,2 m.
- Parapety okien parteru od ogrodu i na zewnętrznych ścianach skrzydeł mają wysokość zmierzoną od dziedzińca.
- Pomieszczenia bez zdjęć mają neutralne wykończenie. Spacer opisuje je jako „wykończenie i wyposażenie nieustalone”, a widok pewności (klawisz P) pokazuje je kolorem na podłodze.
- Pozostałe budynki kampusu są tylko bryłami z zewnątrz, bez wnętrz. Ich elewacje są uproszczone.
- Drzewa stoją w miejscach i mają wysokości z LiDAR, ale ich gatunki i kształt koron są przybliżone.
- Postać w spacerze ma promień 0,17 m zamiast 0,22 m z planu. Przy większym nie da się przejść przez łącznik `LACZ-1A`, który na rzucie ma drzwi szerokości około 0,4 m.
