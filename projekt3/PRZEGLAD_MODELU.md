# Jak zbliżyć spacer do rzeczywistej szkoły w Krzyżowicach

Przegląd gałęzi `codex` z 30 grudnia 2026 r. Punktem wyjścia jest `ff4f5c8`, a podstawą weryfikacji są [ustalenia](../USTALENIA.md), [rejestr pomieszczeń](../sale.csv), [zdjęcia](../zdjecia/README.md) i [dokumentacja](../dokumentacja/README.md) z `main`.

**Rekomendacja** — zachować spacer w Three.js. Największą poprawę da odtworzenie rzeczywistych grubości ścian i przejść z planów metrycznych. Zacząć od trasy z dziedzińca przez hol i schody główne na piętro. Połączenia pomieszczeń, ruch gracza i plan pod klawiszem L powinny wynikać z tych samych danych. Blender przyda się do rzeźb, detali portalu i sklepień.

## Spacer według rzutów NID

W drugim etapie powstał osobny wariant tego samego pliku HTML. Przełącznik **Rzuty NID • spacer** otwiera go z parametrem `?nid`. Wariant umeblowany zachowuje kampus i poddasze. Wariant NID umożliwia kontrolę geometrii parteru i piętra przed przeniesieniem wyposażenia. Oba działają lokalnie.

[plans.py](plans.py) łączy [oba rzuty](../plany/README.md) z [rejestrem](../sale.csv) po kodzie. Współrzędne w metrach to `x = 20,54 − u`, `z = v`. W obu kondygnacjach oś schodów znajduje się w punkcie (0, 13,10). Rzędne otworów są względne wobec posadzek. Różnica poziomów wynosi 3,34 m. [survey.js](survey.js) buduje ściany, ścianki i kabiny z 155 wielokątów. Wykorzystuje 187 obrysów otworów do budowy nadproży, parapetów i przejść. Kolizje z murami uwzględniają odległość od krawędzi, a plan L pokazuje te same wielokąty. Opisy pod I uwzględniają także późniejsze zmiany funkcji.

- **Trasy.** Przejście E2–hol–E1 i wejście E3 pod powrotnym biegiem są dostępne w obu kierunkach. Na piętro prowadzą trzy klatki. Główna używa promieni 0,15 i 1,65 m. Liczba 20 stopni głównych, podział biegów i podcięcie E3 są hipotezami. Na zachodzie przyjęto 18 stopni. Brakuje metalowej klatki bocznej i dalszych schodów wieży.
- **Zakres czasowy.** Podstawą jest rok 1983. E4 i E5 są oknami zgodnie z fotografiami. W rezultacie trzy dawne WC (`WC-0A`, `WC-0B`, `WC-0C`) są dostępne tylko przez menu i plan. Ich obecny układ wymaga dokumentacji po remoncie. Historyczne kabiny na piętrze zachodnim pozostają w studium NID. Nowszą adaptację ze schodami na poddasze przedstawia spacer z wyposażeniem.
- **Granice dokładności.** Kody wielokątów nie zawsze odpowiadają numerom na drzwiach. Obrysy stropów, schody, detale portalu, posadzki i oświetlenie są przybliżone. W tym wariancie pominięto dach, otoczenie kampusu i ruchome skrzydła drzwi. Kolejny krok to porównanie przebiegu klatek z pomiarami i dopasowanie wyposażenia do wewnętrznych lic murów.
- **Test.** Po `python build_pages.py` uruchom `node projekt3/test_walk.cjs --survey`. [Test wariantu NID](test_survey.js) wczytuje zbudowany HTML, sprawdza widoki CPU, sześć wejść, trzy klatki, prześwit E3 oraz 69 punktów. Przeszukanie siatki 10 cm od E2 dociera do 66 punktów. To wynik symulacji, bez potwierdzenia aktualnej dostępności budynku.

## Spacer z wyposażeniem • pierwszy etap

- **Z ogrodu na dziedziniec.** W menu M wybierz „Wejście ogrodowe E1”. Przejdź przez dwuskrzydłowe drzwi, korytarz z flizami i hol do portalu E2. Wcześniej w miejscu E1 było niskie okno. Szerokość 1,50 m pochodzi z [planu parteru](../plany/palace_ground_corrected.json), oś pozostaje dopasowana do korytarza modelu. Rysunek skrzydeł i automatyczne otwieranie są umowne. [Rzut NID, s. 20](../dokumentacja/nid/palac-161512/strona-20.jpg) i [film szkoły, 34–38 s](../filmy/oryginaly/tt_7237773466546556187.mp4) dokumentują przejście. Dostępność drzwi w czasie zajęć wymaga potwierdzenia.
- **Z prawej klatki do pracowni.** Na I piętrze przy północnym szczycie jest informatyka 21, a przy korytarzu angielski 22 i 22A. Kody wielokątów [planu piętra](../plany/palace_first_corrected.json) to odpowiednio `22a`, `22`, `21`. Te przypisania służą teraz do wyboru wyposażenia, opisów, punktów i pól na planie. Kod `20` pozostaje salą o nieustalonej funkcji. Liczba komputerów, słuchawki i układ ławek są przykładowe.
- **Od spocznika po poddasze.** [Rzut piętra](../dokumentacja/poddasze-2018/rzut-pietra.pdf) podaje +3,34 m na spoczniku, +3,39 m w sali 21, 2,88 m do sufitu i 2,67 m pod belką. W modelu spocznik i sala mają wspólną posadzkę zgodnie z przyjętym poziomem piętra. Wymaga sprawdzenia, czy różnica 5 cm występuje dziś. Położenie belki i wymiary części okien oszacowano. Na poddaszu [projekt oświetlenia ze stycznia 2007 r., s. 9](../dokumentacja/poddasze-2018/rysunki-poddasze.pdf#page=9) pokazuje w każdej sali układ 3 × 3. Zastąpił on cztery poprzeczne oprawy. Odstępy i wygląd opraw są przybliżone. Strony 10 i 11 przedstawiają zasilanie. Nie określają obecnych podziałów sal.
- **Bryła z dziedzińca i w locie V.** [Profil LiDAR](../pomiary/palace_lidar_profile.json), [ustalenia wysokości](../USTALENIA.md#3-wymiary-i-wysokości-pałacu) i [zdjęcie z 2019 r.](../zdjecia/wikimedia/SM%20Krzyżowice%20pałac%202019.jpg) posłużyły do zmiany proporcji bryły, ceglanego zwieńczenia, blanków, wsporników i zegara. Szczegóły i położenie prętów na wieży są interpretacją zdjęcia.

### Wysokości i niepewność

Silnik przyjmuje posadzkę parteru za zero. Do przeliczenia rzędnych z dokumentacji odejmujemy 0,35 m. To robocza wysokość progu. Bruk i teren nadal są prawie płaskie na poziomie parteru, więc zewnętrzne podejścia nie odwzorowują tej różnicy. Wszystkie wartości modelu w tabeli są w metrach **nad parterem**. Oś kalenicy pomija nakrywę, która wystaje o 11 cm.

| Element | Przed | Teraz | Podstawa |
|---|---:|---:|---|
| I piętro | 3,85 | 3,34 | Rysunek prawego skrzydła, wspólny poziom w pozostałych częściach to założenie |
| Prawe poddasze | 7,05 | 6,54 | 19 × 16,84 cm powyżej piętra |
| Okap | 7,70 | 6,10 | 6,45 względem dziedzińca |
| Kalenica korpusu / wschodnia / zachodnia | 13,75 / 13,50 / 13,35 | 12,50 / 12,50 / 11,80 | Przekroje LiDAR |
| Wierzch blanków | 31,66 | 28,35 | 28,70 względem dziedzińca |
| Najwyższy punkt wieży | 31,66 | 29,27 | 29,62 względem dziedzińca |

Połacie zaczynają się pod kątem 34° i załamują 1,80 m od krawędzi. Górny spadek wynika z rozpiętości i rzędnej kalenicy. Wysięg od osi ściany przyjęto jako 1,10 m i 1,25 m na zachodzie. Szerokość płaskiego sufitu poddasza zmniejszono z 4,56 do 4,28 m, żeby zmieścić podsufitkę i podłogę techniczną. Potrzebny jest pomiar przekroju, szczególnie nad biegiem schodów. Poziom techniczny pozostaje poza trasą.

## Co nadal różni się od szkoły

1. **Schody główne i E3.** W modelu łuk stopni ma promień zewnętrzny ok. 2,53 m (1,32 + 1,21), a [w ustaleniach](../USTALENIA.md#4-układ-wejścia-i-klatki-schodowe-pałacu) 1,65 m. Pełne bryły stopni wypełniają przestrzeń pod biegiem. Na [parterze](../dokumentacja/nid/palac-161512/strona-20.jpg) widać E3 z boku ryzalitu. Żeby je udostępnić, trzeba zbudować spód biegu i sprawdzić prześwit względem [piętra](../dokumentacja/nid/palac-161512/strona-22.jpg). Obecnie można przejść przez pięć z sześciu udokumentowanych wejść. E4 i E5 pozostają oknami. Brakuje też osobnych metalowych schodów bocznych i dalszych biegów wieży.
2. **Wymiary pomieszczeń.** Przykładowo prostokąt sali 21 między osiami ścian ma 10,17 × 6,73 m. W rejestrze wielokąt `22a` ma 50,49 m². Osie obejmują część murów, więc do porównania powierzchni użytkowych potrzebne są wewnętrzne lica i wnęki. Domyślne ściany o grubości 28 cm i prostokątne strefy zniekształcają głębokość ościeży. Także 67 punktów spaceru obejmuje obiekty na zewnątrz, a rejestr 75 pomieszczeń dotyczy samego pałacu.
3. **Przeznaczenie sal.** Zachować osobną pewność dla kształtu sali, funkcji i numeru. Dotyczy to zwłaszcza sekretariatu, biologii, toalet po remoncie i sal 12–14, 16, 18, 23–25. Numery 14 i 18 na poddaszu są pozycjami projektu. [Opis szkoły](../dokumentacja/informacje-o-szkole.md) nie rozstrzyga, które drzwi prowadzą dziś do sali 18 na parterze.
4. **Teren i zabudowania.** W [estate.js](estate.js) sala gimnastyczna ma osie 28 × 13 m, internat 61 × 13,6 m, stajnia 76 × 15,4 m. [Obrysy geodezyjne](../pomiary/campus_buildings_measured.json) mają odpowiednio 29,07 × 10,22 m, 64,95 × 13 m i 49,98 × 15,4 m. Przed przesuwaniem stajni sprawdzić identyfikację `bldg_055` i granice sąsiednich budynków na [ortofotomapie](../pomiary/ortofoto_2025_520m.jpg) oraz [planie zespołu](../dokumentacja/rzuty/zespol-plan-strona-23.jpg). Układy wnętrz bez rzutów traktować jako przykłady.

## Proponowana kolejność prac i wybór technologii

1. **Python do przygotowania danych, Three.js do spaceru.** W czasie budowania przekształcić `wall_polygons`, `partition_polygons` i `openings` obu [planów](../plany/README.md) w jedną geometrię poszczególnych kondygnacji. Zachować identyfikatory źródłowe. Wprowadzać współczesne korekty osobno, np. usunięcie kabin `ZAP-W1` i zamianę E4/E5 na okna. Pomijać stare rzędne pionowe w JSON. Prototyp ograniczyć do holu, przechodu i klatki. Dopasowanie testowe `x = 20,54 − u`, `z = v − 6,50` wiąże tylko oś głównych schodów. Do przebudowy użyć wielu punktów kontrolnych, opisać odchyłki przy narożnikach i otworach.
2. **Wspólne dane do ruchu i prezentacji.** Z tych samych obrysów tworzyć siatkę ścian z ościeżami, kolizje odcinków z promieniem gracza, strefy nazw oraz SVG. Zostawić obecny indeks przestrzenny i test przejść. Przy schodach sprawdzać oddzielnie wysokość pod stopniem i na stopniu. Odbiór pierwszego etapu powinien obejmować spacer w obie strony E1–E2, przez E3 i na piętro bez teleportacji, pomiar prześwitów oraz porównanie z nieprzerwanym nagraniem tej trasy.
3. **Blender i GLB dla rozpoznawalnych detali.** Portal, lew, witraż, hełmy i sklepienia skorzystają z ręcznej siatki, UV i materiałów PBR. Osadzać je w metrach względem kotew otworów, zostawić proste kształty do kolizji. Najpierw porównać portal w identycznym kadrze z fotografią, rozmiar strony i czas klatki na tym samym komputerze. Zachować instancje dla powtarzalnych elementów. Wersja CPU pomija szkło i upraszcza materiały, więc potrzebuje osobnej kontroli czytelności.
4. **Modernizacja renderera jako oddzielna zmiana.** W repozytorium jest Three.js r160 z lokalnego skryptu. Migrację do modułów i bundlera przetestować na materiałach z `onBeforeCompile`, instancjach, drzwiach i trybie CPU. Zachować jeden plik HTML działający lokalnie bez serwera. Pełna wymiana silnika nie rozwiąże błędów planu. Skan fotograficzny może służyć do dopasowania detali po kalibracji, ale wymaga osobnej geometrii przejść.
5. **Otoczenie po kalibracji pałacu.** Przenieść zabudowę, ścieżki, drzewa i siatkę terenu do jednego układu z [pomiarów](../pomiary/README.md). Sprawdzić ciągłą trasę od bramy do wejścia, potem do willi i sali gimnastycznej. Przed zmianą progów zmierzyć różnicę między brukiem a posadzką E2. Najwięcej informacji o wnętrzach dadzą aktualne plany ewakuacyjne i liczba stopni każdej klatki.

## Powtarzalna kontrola

W katalogu głównym gałęzi `codex` uruchom poniższe polecenia.

```powershell
python build_pages.py
node projekt3/test_walk.cjs
node projekt3/test_walk.cjs --cpu --overlay
```

[Budowanie](build.py) czyta i zapisuje UTF-8 również na Windows. Otwórz `Krzyzowice-3.html` lokalnie. Plik `porownanie-lokalne.html` odwołuje się do pełnych skanów NID w tym samym repozytorium. Nakładka jest orientacyjna, z osobną skalą dla każdej strony.

[Testy](test_walk.cjs) sprawdzają 67 punktów, 72 otwory w obu kierunkach, osiągalność punktów pałacu na siatce 20 cm, próbki geometrii dachu, wieży, okien, belki i opraw oraz przejście E1–E2. Minimalne prześwity w próbkach nad stopniami wyniosły 3,02 m na wschodzie, 2,88 m na zachodzie i 2,48 m na poddasze. Wyniki opisują model. Nie stanowią pomiaru obiektu ani oceny bezpieczeństwa.
