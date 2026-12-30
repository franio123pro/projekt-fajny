# Przegląd modelu i technologii

30 grudnia 2026 r., uzupełniony tego samego dnia o willę i pawilon parkowy. Przegląd porównuje model z gałęzi `claude` ze scaloną dokumentacją: surowymi skanami z 1983 r., projektem z 2006 r., chmurą LiDAR, zdjęciami i filmami.

## Wniosek

Technologia może zostać. Blender z generatorem w Pythonie i Three.js pozwalają poprawić model w danych i zbudować go od nowa. Największe błędy brały się z danych wejściowych i ze zbyt słabych kontroli, nie z narzędzi. Najważniejsze z nich są poprawione.

Najważniejsze nowe ustalenie dotyczy wysokości: parter leży około 0,33 m niżej, niż zakładała dokumentacja, czyli prawie równo z dziedzińcem. Wymaga to potwierdzenia miarką na progu.

Dalszą zgodność ogranicza dziś brak pomiarów wnętrz. Najwięcej da jedna wizyta z dalmierzem, zdjęcia planów ewakuacyjnych i nagranie każdego pomieszczenia. Dopiero potem warto inwestować w lepszą grafikę.

## Co było źle i co poprawiono

| Problem | Dowód | Zmiana |
|---|---|---|
| Wieżyczka schodowa i ryzalit stały do 0,9 m od właściwego miejsca | Pliki `plany/*_corrected.json` powstały przez wygięcie skanu do błędnych narożników BDOT10k. Surowy skan i LiDAR zgadzają się ze sobą. | Obrysy pomieszczeń odczytano ponownie z surowych skanów. Oś wieżyczki to teraz `u = 21,15`, oś ryzalitu `v = 26,05`. |
| Stary test układu sprawdzał model względem tych samych wygiętych plików | Test pokazywał medianę 0,056 m mimo błędów do 0,9 m | Nowa kontrola `kalibracja_rzutu.py` porównuje model z surowym skanem |
| Wszystkie piętra leżały około 0,33 m za wysoko | Zdjęcie dziedzińca z 2019 r. przeliczone na metry, z wysokością wziętą z kalenicy i okapu w LiDAR | Parter obniżono z 0,35 na 0,02 m, I piętro z 3,69 na 3,36 m, poddasze z 6,89 na 6,56 m. Dach został na wysokościach z LiDAR. |
| Okna parteru miały za niskie parapety, dwa okna były za szerokie, a lukarny i kominy za niskie | To samo zdjęcie i LiDAR | Poprawiono wysokości okien, szerokości `F0-055` i `F0-057`, lukarny, hełm wieżyczki i kominy |
| Prawe skrzydło nie zgadzało się z projektem z 2006 r. | Rzut piętra, rzut poddasza i tabela powierzchni | Nowe wymiary sal, okien i parapetów. Korytarz biegnie wzdłuż sal 22A i 20, bo tylko wtedy zgadza się 27,8 m² z tabeli. |
| Główna klatka miała założoną liczbę stopni | Na skanach można policzyć 21 podniesień po 15,9 cm | Bieg odtworzono ze skanu: odcinki proste, zabiegi i podest |
| Dach odbiegał od pomiaru | Przekroje LiDAR | Nowe połacie, trzecia lukarna od dziedzińca, usunięte jedno wole oko, węższy hełm wykuszu z daszkiem łączącym, cofnięte lukarny |
| Łącznik przy wieży był za wysoki | LiDAR pokazuje jego dach na 6,0–6,2 m | Dach obniżono, a strop łącznika na I piętrze przyjęto na 5,82 m |
| Elewacja miała błędne kolory i detale | Zdjęcie z 2019 r. i klatki filmów | Ochrowe lukarny, prawe skrzydło bez gzymsu, granitowy cokół wieżyczki, kamienny podział okna klatki, stalowoszare bramy |
| Drzwi na poddaszu były czarne, a przy skosach zostawały szpary | Przegląd widoków po wypaleniu światła | Poprawiono naprawę światła na skrzydłach drzwi i styki skosów z sufitem |
| Części dachu i elewacji wchodziły do sal, a meble stały w drzwiach | Nowy test `test_przenikanie.py` | Usunięto między innymi rynnę w dawnym salonie, latarnię wewnątrz wieżyczki, pas tynku długości 43 m i regał zasłaniający drzwi biblioteki. Wole oka na poddaszu dostały pełne ościeża zamiast szpar na zewnątrz. |

## Willa i pawilon parkowy

To jedyne poza pałacem budynki, które mają rzuty. Oba zbudowano tym samym generatorem i można do nich wejść.

Willa ma 36 pomieszczeń na parterze, I piętrze i podeście II piętra, kręconą klatkę schodową z toczonymi tralkami, sufity ze sztukaterią i elewacje ze wszystkich stron. Pawilon stoi bez dachu, tak jak pokazuje go LiDAR z 2019 r.

Porównanie źródeł dało kilka ustaleń:

| Ustalenie | Dowód | Pewność |
|---|---|---|
| Rzut parteru willi jest o około 2,3% za wąski względem własnego wymiaru 21,44 m | obrys zmierzony na rysunku | potwierdzone |
| Hełm nad klatką schodową ma oś około 0,18 m bliżej południowego końca, niż wychodziło z rzutu. Jest współśrodkowy ze schodami. | LiDAR | potwierdzone |
| Sala z tabliczką „Sala Lustrzana” ma numer W11, a „Pracownia gastronomiczna” jest po drugiej stronie korytarza | film z 2023 r., 21–24 s | numer potwierdzony, przypisanie do pokoju na rzucie prawdopodobne |
| Do sali z balkonem (W12) prowadzą drzwi, których nie ma na rzucie z 2000 r. | film z 2023 r., 18–19 s | potwierdzone |
| Szczyt od frontu ma w koronie grubość do około 0,7 m | LiDAR | prawdopodobne |
| Okna parteru od frontu mają dwie wysokości: na południe od ryzalitu górna krawędź jest o około 0,17 m wyżej niż na północ od niego | fotografie 1, 8 i 12 z karty | prawdopodobne |
| Do wejścia prowadzą dwa stopnie, a konsole z wolutą stoją tylko na skrajnych murkach | fotografia 8 i opis w karcie | potwierdzone dla 2000 r. |
| Szczyt ma jeden gzyms na wysokości około 10,4 m, pod nim ślimaki zwinięte ku osi, a nad nim uskok i łuk do około 12,4 m | fotografia 11 i LiDAR | potwierdzone |
| Pawilon ma 5,23 × 5,87 m. Warstwa tekstowa karty podaje błędnie 5,37 m. | rysunek na karcie | potwierdzone |
| Pawilon nie ma już dachu, a jego mury kończą się na 3,3–4,0 m | LiDAR z 2019 r. | potwierdzone dla 2019 r. |

## Wyniki

| Kontrola | Przed | Po | Ocena |
|---|---:|---:|---|
| Lico ścian względem surowego skanu, parter: 90% krawędzi / największa różnica | 0,24 / 0,52 m | 0,04 / 0,16 m | cel 0,10 m spełniony dla 90% krawędzi |
| To samo, I piętro | 0,36 / 0,94 m | 0,16 / 0,80 m | cel niespełniony; największe różnice są w prawym skrzydle, które celowo odtwarza projekt z 2006 r. |
| Dach względem LiDAR: mediana | 0,130 m | 0,078 m | |
| Punkty dachu do 0,20 m | 67,1% | 78,8% | cel 0,20 m niespełniony w całości; zostają głównie lukarny, hełmy, kominy i krawędzie |
| Punkty dachu do 0,50 m | 86,2% | 90,9% | |
| Narożniki okien względem zdjęcia z 2019 r.: mediana / 90% / największa różnica | 0,36 / 0,52 / 0,85 m* | 0,09 / 0,26 / 0,40 m | największe różnice są przy bramie `F0-008` i w prawym skrzydle |
| Dach willi względem LiDAR: mediana / punkty do 0,20 m | nie mierzono | 0,06 m / 87% | cel 0,20 m niespełniony w całości |
| Mury pawilonu względem LiDAR: mediana | nie było | 0,11 m | |
| Teren: mediana | 0,022 m | 0,022 m | bez zmian |
| Dojście do pomieszczeń pałacu i powrót | 74 z 74 | 74 z 74 | spełnione |
| Dojście do pomieszczeń willi i pawilonu | nie było | 37 z 37 | spełnione |
| Rozdzielczość map światła wnętrz i elewacji | 12–17 px/m | 27–36 px/m | |

\* Wartość „przed” policzono na modelu z poprawionym rzutem, ale jeszcze z parterem na 0,35 m.

Okna ustawiano według tego samego zdjęcia, więc ta kontrola pokazuje zgodność z nim, a nie niezależną dokładność. Obniżenie pięter opiera się na jednym zdjęciu i dwóch wysokościach z LiDAR; oceniam jego błąd na około 0,1 m.

Różnica względem skanu nie jest niezależną miarą dokładności, bo obrysy odczytano z tego samego skanu. Mówi, że model wiernie powtarza rysunek w skali 1:200. Niezależnie potwierdza go LiDAR w osiach wieżyczki, ryzalitu i wykuszu. Błędu samego rysunku nie da się poznać bez pomiaru w budynku.

## Przegląd technologii

| Element | Ocena | Zalecenie |
|---|---|---|
| Dane w `palac.json` i generator w Pythonie | Każdą poprawkę można prześledzić i odtworzyć. Skrypty są trudne do czytania. | Zostawić. Nowe pomiary dopisywać do danych, a duże skrypty dzielić przy okazji zmian. |
| Blender 5.3 i Cycles | Dobre światło pośrednie. Na procesorze było wolne. | Zostawić. Wypalanie używa teraz karty graficznej, a bez niej procesora. |
| Three.js i `three-mesh-bvh` | Działa w przeglądarce i na zintegrowanej karcie | Zostawić. Unreal lub Unity dałyby ładniejsze światło, ale nie lepsze wymiary, za to utrudniłyby udostępnianie. |
| Tekstury proceduralne | Nie pokazują prawdziwych powierzchni | Zastępować je własnymi zdjęciami podłóg, drzwi, kafli i boazerii, robionymi na wprost, z miarką w kadrze |
| Jeden plik `palac.glb`, około 27 MB | Całość ładuje się przed startem | Podzielić na skrzydła i użyć kompresji `meshopt`; mapy światła zapisać w KTX2 |
| Kontrole uruchamiane ręcznie | Łatwo je pominąć | Uruchamiać je automatycznie na GitHubie przy każdej zmianie modelu |

## Proponowana kolejność prac

### 1. Pomiary i nagrania w szkole

To największy możliwy zysk. Na miejscu potrzebne są:

1. Zdjęcia planów ewakuacyjnych ze wszystkich pięter. Rozstrzygną dzisiejszy układ, toalety po 2023 r. i numery sal.
2. Przekątna i dwa boki każdej sali zmierzone dalmierzem oraz wysokość jednej sali na każdym piętrze i skrzydle.
3. Próg wejścia głównego nad dziedzińcem. Ze zdjęcia wychodzi około 0 m, a dokumentacja zakłada 0,35 m. Zależą od tego wszystkie piętra. W modelu poprawia się to jedną liczbą: `posadowienie` w `dane/palac.json`.
4. Różnica poziomu I piętra między skrzydłami. Teraz wszędzie przyjęto 3,36 m.
5. Zdjęcia z czterech narożników każdej sali. Pomieszczenia bez zdjęć mają dziś neutralne wykończenie.

Nagrania z uczniami, dokumentami lub ekranami wymagają zgody szkoły i nie powinny trafić do publicznego repozytorium.

### 2. Skan telefonem

Telefon z LiDAR i aplikacją eksportującą chmurę punktów da układ sali znacznie szybciej niż miarka. Bez LiDAR wystarczy fotogrametria z filmu. Skan powinien służyć jako wzorzec do poprawienia `palac.json`, a nie jako gotowa siatka do spaceru, bo ma dziury i zniekształcenia na długich korytarzach. Zacząłbym od głównej klatki, holu i pokoju holenderskiego.

Gaussian splatting może pokazać te trzy miejsca niemal jak na filmie. Nie nadaje się na podstawę modelu, bo nie daje czystych ścian ani wymiarów. Warto dodać go później jako osobny podgląd.

### 3. Porównanie z kolejnymi zdjęciami

Skrypt `kontrola_zdjecia.py` wyznacza położenie aparatu z narożników okien i podaje błędy modelu w metrach. Działa już dla zdjęcia dziedzińca z 2019 r. i to on ujawnił błąd wysokości. Tak samo trzeba opracować elewację ogrodową, zewnętrzne ściany skrzydeł i wieżę. Tam wysokości okien parteru są na razie przeniesione z dziedzińca. Wynik dla dziedzińca pokazuje [porownanie_dziedziniec.jpg](kontrola/porownanie_dziedziniec.jpg): bryła i okna się zgadzają, ale tynk w modelu jest ciemniejszy i bardziej szary niż na zdjęciu, a rzeźbiony detal kamienny jest uproszczony.

### 4. Rzuty pozostałych budynków

Internat ze stołówką, sala gimnastyczna, stajnia, kryta ujeżdżalnia, spichlerz i CKM nie mają w dokumentacji rzutów. Najwięcej dadzą zdjęcia planów ewakuacyjnych. Jako następną proponuję salę gimnastyczną. Ma opis, znaną powierzchnię 280 m², zdjęcia i filmy wnętrza, więc nawet bez rzutu dałoby się ją odtworzyć jako wyraźnie oznaczone przybliżenie.

W samej willi brakuje zdjęć sal, rzutu II piętra i piwnicy oraz pomiaru wysokości choć jednego pokoju.

### 5. Wydajność i grafika

Podział modelu na części, KTX2 i `meshopt`, potem dokładniejsze odbicia w marmurze i szkle. WebGPU warto rozważyć dopiero wtedy, gdy WebGL okaże się ograniczeniem.

## Poprawki proponowane do dokumentacji na `main`

Tych plików nie zmieniono na gałęzi `claude`, bo ich wspólna wersja należy do `main`.

| Miejsce | Obecny zapis | Propozycja | Pewność |
|---|---|---|---|
| `USTALENIA.md`, rozdział 3 | Przesunięcie hełmów o 0,6 m: nieustalone, czy to błąd rzutu, czy kalibracji | Błąd wektoryzacji w `plany/`. Surowy skan z 1983 r. zgadza się z LiDAR. | potwierdzone |
| `USTALENIA.md`, rozdział 4 | Główna klatka: środek `(20,54; 13,10)`, promień `1,65 m` | środek `(21,15; 13,05)`, promień `1,82 m` | prawdopodobne |
| `USTALENIA.md`, rozdział 4 | brak liczby stopni głównej klatki | 21 podniesień po 15,9 cm | prawdopodobne |
| `USTALENIA.md`, tabela rzędnych | Parter `0,35`, I piętro `3,69`, sufit I piętra `6,57`, poddasze `6,89` | około `0,0`, `3,36`, `6,24`, `6,56`; różnice między piętrami bez zmian | prawdopodobne, do sprawdzenia miarką |
| `USTALENIA.md`, rozdział 3 | Kalenica główna 12,85 m | 12,97 m z dopasowania połaci do LiDAR | prawdopodobne |
| `USTALENIA.md`, rozdział 3 | brak wysokości łącznika przy wieży | dach na 6,0–6,2 m, strop I piętra niżej niż w skrzydłach | dach potwierdzony, strop prawdopodobny |
| `sale.csv`, `21-P` | 7,92 m², korytarz przy sali 22A | 27,8 m², korytarz wzdłuż sal 22A i 20 | prawdopodobne |
| `USTALENIA.md`, rozdział 6 | Willa: rzuty i film z wnętrza | dopisać: W11 to Sala Lustrzana, po drugiej stronie korytarza jest pracownia gastronomiczna, W12 to sala z balkonem; odległości na rzucie parteru wymagają powiększenia wzdłuż budynku o 2,3% | prawdopodobne |
| `USTALENIA.md`, rozdział 6 | Pawilon parkowy bez identyfikatora i stanu | `bldg_027`, 5,23 × 5,87 m, w 2019 r. bez dachu | potwierdzone |
| `sale.csv` | brak pomieszczeń willi | przenieść 36 wierszy `W0-*`, `W1*` i `W2-HOL` z `model/rejestr-wiernosci.csv` | prawdopodobne |
| `plany/README.md` lub opis plików | `*_corrected.json` jako podstawa układu | ostrzeżenie, że przy wieżyczce i ryzalicie są wygięte | potwierdzone |

Do wyjaśnienia zostaje przypisanie gabinetu i sekretariatu. Artykuł powiatu umieszcza sekretariat w dawnym gabinecie właściciela z dębową boazerią, a dyrekcję w dawnej sypialni. `sale.csv` podaje odwrotnie: boazerię przypisuje gabinetowi dyrektora. W modelu zostawiono wersję z `sale.csv`.

## Co nadal jest przybliżeniem

- Wysokość pięter względem dziedzińca wynika ze zdjęcia i LiDAR, nie z pomiaru na miejscu.
- Drzwi z korytarza do sali 20 (`F1-20`) są założeniem. Projekt ich nie pokazuje w dostępnym fragmencie.
- Ustawienie większości mebli jest przykładowe. Przy przesuwaniu ścian zachowano ich położenie względem pomieszczenia.
- Układ toalet po remoncie z 2023 r., piwnice oraz poddasza środkowej części i lewego skrzydła nie są odtworzone, bo brakuje ich rzutów.
- Wykończenie pomieszczeń bez zdjęć jest neutralne. W spacerze klawisz `P` pokazuje poziom pewności.
