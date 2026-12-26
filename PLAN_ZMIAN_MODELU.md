# Plan zmian modelu pałacu w Krzyżowicach

Celem jest odwzorowanie głównego budynku PZS nr 1 przy ul. Głównej w skali **1:1**. Podczas spaceru układ wnętrz, widok z dziedzińca i plan pod klawiszem `L` powinny przedstawiać ten sam budynek.

## Zakres

- Zweryfikować bryłę pałacu, dziedziniec i elewacje zgodnie z [celem projektu](README.md#plan-projektu).
- Dopasować pomieszczenia, otwory i schody do udokumentowanego układu. Zachować rozróżnienie między pomiarem, odczytem ze skanu i przybliżeniem.
- Sprawdzić dostępne trasy i powiązane z nimi punkty nawigacji. Pozostałe budynki służą do ustalenia położenia pałacu na [planie zespołu](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/19).

## Proponowana kolejność zmian

### 1. Ustalić skalę i orientację

Zestawić [parter](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/20) i [piętro](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/22) z inwentaryzacji z 1983 r. Każdy skan skalibrować osobno według podziałki 10 m. Uzgodnić orientację według wieży i wejścia z dziedzińca. Na rzutach północ wskazuje w dół arkusza.

W [modelu pałacu](projekt3/palace.js) współrzędne wyznaczają osie murów. Poniższe oszacowanie odległości między powierzchniami ścian uwzględnia [grubość 0,28 m](projekt3/detail.js) na prostych odcinkach bez dekoracji.

| Odcinek | Między osiami w modelu | Między licami w modelu | Wymiar na s. 20 |
|---|---:|---:|---:|
| Skrzydło po lewej na rzucie | 11,00 m | 11,28 m | 11,12 m |
| Dziedziniec między skrzydłami | 30,00 m | 29,72 m | 30,20 m |
| Skrzydło po prawej na rzucie | 11,20 m | 11,48 m | 10,45 m |
| Szerokość całkowita z sumy odcinków | 52,20 m | 52,48 m | 51,77 m |

Przed przesunięciem ścian ustalić końce linii wymiarowych na skanie. Jeśli 30,20 m oznacza prześwit, dziedziniec trzeba poszerzyć o 0,48 m. Zweryfikować, skąd odmierzono oba wymiary 35 m wzdłuż skrzydeł. Napis 29,43 m na górze rysunku wymaga osobnego sprawdzenia względem podziałki. Nie skalować całego pałacu według tej liczby.

### 2. Dopasować bryłę i elewacje

Skorygować każde skrzydło osobno, zachowując położenie głównej klatki schodowej względem dziedzińca. Nałożyć obrys modelu z góry na rzut i sprawdzić narożniki, wykusz, wieżę i wejścia boczne.

Porównać osie okien, gzymsy, dach i wieżę z elewacjami [od dziedzińca](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/26), [od ogrodu](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/27) i [od wschodu](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/28). Wysokości kondygnacji sprawdzić niezależnie od szerokości budynku.

### 3. Odtworzyć wnętrza kondygnacja po kondygnacji

Najpierw sprawdzić trasę z dziedzińca przez hol do Błękitnej Laguny i schodami do salonu z wykuszem. Następnie dopasować podziały obu skrzydeł, schody boczne oraz otwory w stropach. Po każdej zmianie sprawdzić też położenie drzwi, okien i mebli względem ścian.

Według [spisu ilustracji NID](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/15) starsze rzuty [parteru](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/23) i [piętra](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/25) pochodzą z 1954 r. Wykorzystać je do umiejscowienia sklepień i dekoracji sufitów. Zmiany ścian działowych porównać z [opisem przebudów](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/3) i nowszymi materiałami szkoły.

[Dokumentacja powiatu](https://archiwum.bip.powiatwroclawski.pl/a1367.html) przewiduje pracownię w sali 18 na parterze o powierzchni 24,91 m². Schemat wskazuje budynek, lecz nie lokalizuje sali w skrzydle. Do przypisania numeru potrzebne jest dodatkowe potwierdzenie. Podobnie należy oznaczyć niezweryfikowany układ poddasza.

### 4. Sprawdzić spacer i udokumentować wynik

- Sprawdzić, czy po zmianach [filtr ścian](projekt3/detail.js) nadal uwzględnia cały pałac. Dopasować do położenia ścian [pola i etykiety sal na planie L](projekt3/layout.js) oraz [miejsca docelowe w menu M](projekt3/tour.js).
- Uzgodnić granice kolizji i wysokość chodzenia z geometrią schodów. Sprawdzić wejścia z dziedzińca, przejścia między pokojami oraz wejście i zejście po każdej dostępnej klatce, w tym powrót z poddasza. Zmiana wysokości piętra pałacu nie powinna zmienić wysokości piętra willi.
- Uruchomić `python3 build_pages.py` i otworzyć `dist/index.html` w przeglądarce z WebGL 2. Sprawdzić, czy każdy aktywny punkt pałacu prowadzi do właściwego pomieszczenia i na właściwą kondygnację, bez utknięcia w ścianie.
- Zapisać wymiary po korekcie obok wartości źródłowych. W [opisie modelu](projekt3/README.md) wymienić pozostałe rozbieżności, a w [wykazie źródeł](projekt3/Zrodla.md) podać podstawę każdej istotnej korekty.

## Otwarte pytanie

Jak przedstawiać pomieszczenia, w których rzut z 1983 r. różni się od obecnego modelu, a nowsze materiały nie rozstrzygają układu? Propozycja zakłada odtworzenie ostatniego udokumentowanego układu z oznaczeniem jego daty i niepewności. Alternatywą jest pozostawienie dotychczasowego przybliżenia do czasu uzyskania współczesnego zdjęcia lub pomiaru.
