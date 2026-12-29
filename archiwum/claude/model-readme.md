# Model pałacu i spacer: budowa, kontrole, przybliżenia

Stan na 29 grudnia 2026 r. Model powstaje w całości ze skryptów. Ręczna zmiana w `szkola.blend` zginie przy następnej budowie, więc poprawki wprowadzaj w danych i skryptach.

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
| `kontrola/` | rzuty nałożone na skany, różnica dachu względem LiDAR, rendery porównawcze |

## Budowa od nowa

Potrzebne są Blender 5.3 i Python z pakietami `numpy`, `scipy`, `shapely`, `opencv-python` i `laspy[lazrs]`. Polecenia uruchamiaj z głównego katalogu repozytorium. Wypalanie światła na procesorze trwa około godziny, reszta kilka minut.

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
| podłoga pod każdymi drzwiami | `python model/skrypty/test_progi.py` |
| dach względem LiDAR, teren względem punktów gruntu | `python model/skrypty/test_lidar.py` |
| dojście do każdego pomieszczenia i z powrotem | `node spacer/test/dojscie.mjs` |

Wyniki z 29 grudnia 2026 r.:

| Kontrola | Wynik | Ocena |
|---|---|---|
| dojście z dziedzińca i powrót | 74 z 74 pomieszczeń | spełnione |
| podłoga pod drzwiami | 84 z 84 | spełnione |
| lico ścian względem skanu | mediana 0,056 m, 90% do 0,15 m | **niespełnione**, plan wymagał 0,10 m; największe różnice są w prawym skrzydle, przebudowanym po 1983 r. |
| dach względem LiDAR | mediana 0,13 m, 67% punktów do 0,20 m, 86% do 0,50 m | **niespełnione w całości**, plan wymagał 0,20 m; resztę dają głównie hełmy, lukarny i kominy, a lewe skrzydło jest o około 0,2 m za nisko |
| teren poza strefą przy pałacu | mediana 0,02 m, 90% do 0,07 m | spełnione |
| płynność, okno 1024 × 768 | 21–38 kl./s, przy obniżonej rozdzielczości 32–51 kl./s | spełnione dla progu 20 kl./s od Szymona |

Płynność zmierzono na Intel UHD Graphics 620, rysując po 40 klatek pod rząd w siedmiu miejscach. Nie jest to pomiar podczas zwykłego chodzenia. Przy większym oknie jakość automatyczna sama obniża rozdzielczość.

## Co jest przybliżeniem

- Układ ścian pochodzi z rzutów z 1983 r., w prawym skrzydle z projektu z 2006 r. Dzisiejszy układ toalet po przebudowie z 2023 r. nie jest znany.
- Podłoga I piętra leży wszędzie na 3,69 m. Pomiar jest tylko w prawym skrzydle. Liczba stopni klatki głównej i lewej jest założona.
- Pomieszczenia bez zdjęć mają neutralne wykończenie. Spacer opisuje je jako „wykończenie i wyposażenie nieustalone”, a widok pewności (klawisz P) pokazuje je kolorem na podłodze.
- Pozostałe budynki kampusu są tylko bryłami z zewnątrz, bez wnętrz. Ich elewacje są uproszczone.
- Drzewa stoją w miejscach i mają wysokości z LiDAR, ale ich gatunki i kształt koron są przybliżone.
- Postać w spacerze ma promień 0,17 m zamiast 0,22 m z planu. Przy większym nie da się przejść przez łącznik `LACZ-1A`, który na rzucie ma drzwi szerokości około 0,4 m.
