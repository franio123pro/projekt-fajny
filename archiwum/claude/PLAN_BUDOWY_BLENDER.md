# Plan budowy szkoły w Blenderze i spaceru 3D

Plan zakłada budowę od zera. Całość wykonuje Claude Opus: pisze skrypty, uruchamia Blendera, ogląda rendery i sam sprawdza wynik. Szymon odpowiada na pytania o budynek i ogląda kolejne wersje.

## 1. Co powstanie

1. **Spacer po całej szkole w przeglądarce.** Chodzenie z wysokości oczu, kolizje ze ścianami, otwierane drzwi, schody, wszystkie dostępne kondygnacje.
2. **Pliki Blendera** z budynkami w skali 1:1, w których 1 jednostka to 1 metr.
3. **Rejestr wierności:** dla każdego pomieszczenia źródło i pewność. Podczas spaceru można włączyć podgląd, który zaznacza miejsca przybliżone.

Pierwsza wersja do przejścia powstaje już po etapie 4, jeszcze bez wykończenia wnętrz.

### Zakres według dostępnych dowodów

| Zakres | Podstawa | Co da się zrobić |
|---|---|---|
| Pałac: parter i I piętro | rzuty, elewacje, filmy, zdjęcia | układ 1:1, wnętrza wierne tam, gdzie są zdjęcia |
| Pałac: poddasze prawego skrzydła | projekt i film | układ według projektu |
| Willa: parter i I piętro | rzuty i film | układ 1:1, wnętrza częściowo |
| Sala gimnastyczna, stajnia, kryta ujeżdżalnia | opis, zdjęcia, obrys | bryła wierna, wnętrze przybliżone |
| Internat i pozostałe budynki | obrys, LiDAR, zdjęcia | bryła wierna, wnętrza dopiero po zdobyciu rzutów |
| Teren, drogi, park | NMT, LiDAR, ortofotomapa | wierny teren i położenie drzew |

## 2. Najważniejsze decyzje

- **Model na gałęzi `claude`.** Szymon zdecydował 29 grudnia 2026 r., że model i spacer powstają na tej samej gałęzi co dokumentacja. Pliki `.blend` i `.glb` trafiają do Git LFS.
- **Jedno źródło geometrii.** Wymiary są w plikach danych, a skrypty budują z nich model. Ręczna zmiana w pliku `.blend` zginie przy następnej budowie, więc poprawki wprowadza się w danych.
- **Blender 5.3 bez okna.** Każdy krok działa poleceniem `blender --background --factory-startup --python <skrypt>`.
- **Nic ze starych modeli.** Skrypty powstają od nowa. Z dawnej pracy pochodzą tylko pomiary i poprawione rzuty z katalogu `plany/`.
- **Spacer w przeglądarce, nie w samym Blenderze.** Tryb Walk Navigation w Blenderze ma grawitację, ale nie blokuje przechodzenia przez ściany i nie otwiera drzwi. Nadaje się do szybkiego podglądu.

### Układ plików

Poniżej układ planowany. Zbudowany układ i sposób uruchomienia opisuje [model/README.md](model/README.md).

```text
model/
  dane/        poziomy.json, palac_parter.json, palac_pietro.json,
               palac_poddasze.json, willa.json, kampus.json, sale.csv
  skrypty/     wspolne/ oraz jeden skrypt na etap
  blend/       palac.blend, willa.blend, kampus.blend, teren.blend, calosc.blend
  tekstury/    materiały wraz ze źródłem i licencją
  kontrola/    testy i rendery porównawcze
spacer/        aplikacja przeglądarkowa i wyeksportowane pliki .glb
```

## 3. Zasady techniczne

### Geometria

- Układ współrzędnych i rzędne: [USTALENIA.md](USTALENIA.md), punkty 2 i 3. Pałac buduj w jego układzie lokalnym, a obrót i przesunięcie nadaj jednemu obiektowi nadrzędnemu.
- Mur powstaje przez wyciągnięcie wielokąta z otworami (krzywa 2D zamieniona na siatkę). Po zamianie scal wierzchołki w odległości 0,0001 m i przelicz normalne.
- Otwory wycinaj z `gap_polygon_uv`, bo uwzględnia rozglifione ościeża. `box_uv` jest tylko prostokątem pomocniczym. Mur pod parapetem i nad nadprożem uzupełnij jako osobne bryły.
- Unikaj operacji logicznych na całym budynku. Dziel mur na odcinki między otworami, wtedy siatka jest czysta i powtarzalna.
- Lico wewnętrzne i zewnętrzne rozpoznawaj punktem odsuniętym o 0,10 m od ściany: jeśli leży w wielokącie pomieszczenia, ściana dostaje materiał tego pomieszczenia.
- Mury mają wspólną bryłę, ale podłoga, sufit i cokół powstają osobno dla każdego pomieszczenia. Dzięki temu wnętrza można wykańczać po kolei.

### Nazwy i opis obiektów

- Nazwa: `budynek_kondygnacja_pomieszczenie_element_numer`, na przykład `palac_p0_HALL-0_boazeria_03`.
- Własności każdego obiektu: `zrodlo`, `pewnosc`, `pomieszczenie`, `kolizja`. Eksport do glTF je zachowuje.
- Kolekcje: jedna na budynek, w niej jedna na kondygnację, w niej jedna na pomieszczenie.

### Spacer

- Oczy na 1,65 m, promień postaci 0,22 m, maksymalny stopień 0,32 m. Najwęższe drzwi na rzutach mają około 0,5 m, więc większy promień zamknąłby przejścia.
- Kolizje liczy osobna, uproszczona siatka: ściany, podłogi, pochylnie zamiast stopni, meble jako prostopadłościany.
- Każde drzwi są osobnym obiektem z punktem obrotu na zawiasie. Strona otwierania pochodzi z łuku na rzucie.
- Każda kondygnacja jest osobnym plikiem `.glb`, doczytywanym po zbliżeniu się. Światło wnętrz jest wypalone w Blenderze do map światła.
- Cel wydajności: 60 klatek na sekundę na laptopie ze zintegrowaną grafiką, do 150 MB pobrania na cały pałac. Gdy cel koliduje z wiernością, decyduje Szymon.

## 4. Etapy

Jeden etap to jedno zadanie dla Opusa i co najmniej jeden commit. Następny etap zaczyna się po spełnieniu warunków odbioru.

### Etap 0. Przygotowanie

- Utwórz układ katalogów i Git LFS.
- Napisz wspólne moduły: wczytanie danych, bryła z wielokąta, otwór, materiał, własności obiektu, render kontrolny.
- **Odbiór:** testowy pokój 4 × 3 m z oknem i drzwiami jest zamkniętą bryłą, objętość zgadza się z obliczoną do 0,1%, a plik `.glb` otwiera się w przeglądarce.

### Etap 1. Dane

- Przenieś plany z `plany/` do nowych plików danych. Przelicz poziomy według USTALENIA, punkt 3, i popraw wysokości okien.
- Ustal jedną oś głównej klatki dla obu kondygnacji.
- Porównaj prawe skrzydło I piętra z [rysunkiem z 2006 r.](dokumentacja/poddasze-2018/rzut-pietra.pdf). Ten rysunek ma pierwszeństwo przed inwentaryzacją z 1983 r., więc usuń między innymi kabiny w `ZAP-W1`.
- Przerysuj na współrzędne [poddasze](dokumentacja/poddasze-2018/rzut-poddasza.pdf) (osie 4,80, 5,385 i 4,895 m) oraz [rzuty willi](dokumentacja/rzuty/willa/).
- Każde okno elewacji dostaje własną wysokość ze s. 26–28 karty i zdjęć. Dotyczy to zwłaszcza okna klatki głównej, wykusza i wieży.
- Do skanów używaj stron w pełnej rozdzielczości z `dokumentacja/nid/palac-161512-strony/`. Mają inną liczbę pikseli niż `karta-palacu/pages/`, na których oparto obecne plany.
- **Odbiór:** dane nałożone na skany pokrywają ściany z odchyłką do 0,10 m. Liczby otworów zgadzają się z rzutami: 8 wejść, 42 okna parteru, 50 okien I piętra przed uwzględnieniem zmian z 2006 r. Każda zmiana ma podane źródło. Każde pomieszczenie ma co najmniej jedno wyjście.

### Etap 2. Mury i stropy pałacu

- Mury i ścianki parteru, I piętra i poddasza zachodniego, otwory, stropy z wycięciami nad klatkami.
- Sklepienia krzyżowe w `WIEZA-0`, `7`, `SKLEP-W` (dwa przęsła), `SKLEP-W2` i `SKLEP-E`, sufit żebrowy w `14`.
- **Odbiór:** przekroje poziome 1,5 m nad każdą podłogą zgadzają się z danymi do 0,02 m. Obrys zgadza się z BDOT10k do 0,15 m. Brak nieszczelnych brył i nakładających się ścian.

### Etap 3. Schody

- Klatka główna, prawego skrzydła, lewego skrzydła, mała boczna i schody w wieży, stopnie zewnętrzne przy 8 wejściach.
- Prawe skrzydło: 18 stopni po 18,6 cm na I piętro i 19 po 16,84 cm na poddasze, bieg szerokości 1,30 m. Zabieg według rysunku.
- Pozostałe klatki dostają liczbę stopni z rzutu, dopasowaną do różnicy poziomów, z oznaczeniem „prawdopodobne”.
- **Odbiór:** stopnie w biegu mają równą wysokość, prześwit nad schodami wynosi co najmniej 1,90 m tam, gdzie nie ma skosu, a każda klatka łączy właściwe pomieszczenia.

### Etap 4. Pierwszy spacer

- Eksport do `.glb`, siatka kolizji, chodzenie, drzwi, plan kondygnacji z zaznaczoną pozycją.
- Test, który z dziedzińca dociera do każdego pomieszczenia i wraca.
- **Odbiór:** wejście przez wszystkie 8 drzwi, dojście do wszystkich dostępnych pomieszczeń i na poddasze bez przechodzenia przez ściany. **Szymon przechodzi trasę i zgłasza błędy układu, zanim zaczną się wnętrza.**

### Etap 5. Dachy, wieża i elewacje

- Dachy z profilu LiDAR: okap 7,12 m, kalenica 15,09 m, szczyt wieży 29,62 m. Lukarny, kominy, blanki i zegar.
- Portal, wykusz, szczyty z owalnymi oknami, obramienia i gzymsy według s. 2–14 i 26–28 karty oraz zdjęć.
- Taras południowo-wschodni pomiń, bo został rozebrany.
- **Odbiór:** dach modelu odbiega od chmury LiDAR średnio najwyżej o 0,15 m. Rendery z ujęć odpowiadających zdjęciom i klatkom filmu mają te same osie okien i linię dachu.

### Etap 6. Wnętrza pałacu

Kolejność wynika z liczby dowodów:

1. Hol główny, Błękitna Laguna (`DELFT`), klatka główna.
2. Pokój z wykuszem, gabinet z boazerią, przechód z flizami.
3. Hol I piętra, sala historyczna, biologia, chemia.
4. Biblioteka i wnętrze ze sztandarem.
5. Prawe skrzydło: 21, 22, 22A, klatka i poddasze.
6. Lewe skrzydło: sklepiony gabinet pedagoga, klatka, sale.
7. Pozostałe sale, toalety i pomieszczenia techniczne.

Dla każdego pomieszczenia: zbierz zdjęcia, klatki i opis z karty, spisz listę elementów z ich źródłem, zbuduj posadzkę, ściany, sufit, stolarkę i wyposażenie stałe, na końcu meble. Sala bez zdjęć dostaje proste, neutralne wykończenie i oznaczenie „nieustalone”. Nie wypełniaj jej zmyślonym wyposażeniem.

- **Odbiór pomieszczenia:** render z tego samego miejsca co zdjęcie lub klatka, zestawiony obok oryginału. Zgadza się liczba i położenie okien, drzwi, boazerii, sztukaterii i wzór posadzki. Różnice są spisane.

### Etap 7. Willa

- Rzuty z karty (21,44 × 12,77 m, wysokość 6,50 m), bryła i dach z LiDAR, drewniane schody zabiegowe, sale widoczne na filmie. Północ na rzutach willi jest po prawej stronie.
- II piętro nie ma rzutu, więc powstaje jako przybliżenie na podstawie filmu.
- **Odbiór:** jak w etapach 2–6.

### Etap 8. Pozostałe budynki

- Bryły, dachy i elewacje według obrysów, LiDAR i zdjęć. Przed budową potwierdź funkcję każdego budynku na planie zespołu i zdjęciu.
- Wnętrze sali gimnastycznej (kolebka z lunetami, 7 osi), stajni (trzy nawy, okrągłe kolumny) i krytej ujeżdżalni jako oznaczone przybliżenie.
- **Odbiór:** obrys do 0,20 m, okap i kalenica do 0,20 m względem LiDAR.

### Etap 9. Teren

- Powierzchnia z NMT, drogi, bruk dziedzińca, ogrodzenie, brama, przystanek, boisko i plac manewrowy z ortofotomapy i filmów. Drzewa w położeniach z LiDAR, z wysokością z pomiaru.
- **Odbiór:** teren odbiega od NMT najwyżej o 0,10 m, a przejścia między budynkami da się przejść bez progów.

### Etap 10. Światło, całość i wydanie

- Wypalenie światła, optymalizacja, doczytywanie kondygnacji, plan kampusu, podgląd pewności.
- **Odbiór:** ciągła trasa z obu filmów szkoły odtworzona w modelu, pełny test dostępności, cel wydajności z punktu 3 oraz lista wszystkich miejsc przybliżonych. Ostatni przegląd wykonuje Szymon.

## 5. Jak Opus sprawdza własną pracę

| Kontrola | Jak | Kiedy |
|---|---|---|
| Zgodność z rzutem | przekrój modelu nałożony na skan | etapy 1–3, 7 |
| Zgodność z bryłą | odległość powierzchni od chmury LiDAR | etapy 5, 7, 8 |
| Zgodność z wyglądem | render obok zdjęcia lub klatki, obejrzany w pełnej wielkości | etapy 5–8 |
| Siatka | szczelność, normalne, nakładające się ściany, rozmiar pliku | po każdym etapie |
| Dostępność | automatyczne przejście do każdego pomieszczenia i z powrotem | od etapu 4 |
| Spacer | prawdziwa przeglądarka, zrzuty z ustalonych punktów, brak błędów w konsoli | od etapu 4 |

Test potwierdza spójność modelu, a nie zgodność z rzeczywistością. O zgodności rozstrzygają źródła i Szymon.

## 6. Ryzyka

| Ryzyko | Co robimy |
|---|---|
| Rzuty pokazują stan z 1983 r. | Prawe skrzydło według projektu z 2006 r., reszta porównana z filmami. Najpewniejsze rozwiązanie to zdjęcia planów ewakuacyjnych |
| Rzędna I piętra nie jest zmierzona | Jedna wartość w `poziomy.json`, zmiana przebudowuje cały model |
| Większość sal nie ma zdjęć | Neutralne wykończenie i oznaczenie. Kolejne zdjęcia uzupełniają pojedyncze sale bez zmian w reszcie |
| Projekt poddasza mógł różnić się od wykonania | Pewność „prawdopodobne” do czasu zdjęć |
| Duży model spowolni przeglądarkę | Podział na kondygnacje i wypalone światło od początku, pomiar wydajności po każdym etapie |

## 7. Czego brakuje

Budowę można zacząć od razu. Lista pytań do sprawdzenia w szkole jest w [USTALENIA.md](USTALENIA.md), punkt 7. Dwa pierwsze (plany ewakuacyjne i liczba stopni klatki głównej) najlepiej rozstrzygnąć przed etapem 2.

## 8. Polecenie do rozpoczęcia

> Przeczytaj CLAUDE.md, USTALENIA.md i PLAN_BUDOWY_BLENDER.md z gałęzi `claude`. Wykonaj na niej etapy 0 i 1. Pokaż mi wyniki warunków odbioru i nałożenie danych na skany.
