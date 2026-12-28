> **Archiwum.** Dokument opisuje poprzedni model, nie zawartość tej gałęzi. Aktualne ustalenia są w [USTALENIA.md](../USTALENIA.md), a plan w [PLAN_BUDOWY_BLENDER.md](../PLAN_BUDOWY_BLENDER.md).

# Plan zmian modelu współczesnej szkoły w Krzyżowicach

Celem jest odwzorowanie **dzisiejszego układu szkoły w skali 1:1** w głównym budynku PZS nr 1 przy ul. Głównej. Osoba znająca szkołę powinna rozpoznać wejścia, kondygnacje i drogę do sal zarówno podczas spaceru, jak i na planie pod klawiszem `L`.

## Zakres

- Zweryfikować bryłę pałacu, dziedziniec i elewacje zgodnie z [celem projektu](main-readme.md#plan-projektu).
- Odtworzyć współczesne ściany działowe, drzwi, schody, funkcje i numery sal. Osobno oceniać pewność położenia pomieszczenia, jego wymiarów i sposobu użytkowania.
- Sprawdzić dostępne trasy i powiązane z nimi punkty nawigacji. Pozostałe budynki służą do ustalenia położenia pałacu na [planie zespołu](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/19).

## Proponowana kolejność zmian

### 1. Ustalić współczesny układ szkoły

**Pierwszeństwo mają informacje o stanie po ostatniej przebudowie.** Zebrać aktualne rzuty, pomiary, zdjęcia, nagrania i relacje osób znających szkołę. Dla każdej kondygnacji zanotować źródło, datę obserwacji i zakres potwierdzenia. Rozbieżności rozstrzygać dla konkretnej ściany, otworu lub funkcji sali.

| Materiał | Co można na jego podstawie ustalić | Co wymaga sprawdzenia |
|---|---|---|
| [Opis filmu szkoły](../dokumentacja/zrodla-rekonstrukcji.md#filmy), 15–32 s | Przedsionek, Błękitna Laguna i główne schody | Wymiary oraz obecny przebieg przejść po remontach |
| Film, 33–47 s | Wygląd sekretariatu i biblioteki | Montaż przerywa trasę do biblioteki. Nie zakładać sąsiedztwa na podstawie kolejności ujęć. |
| Film, 48–92 s | Wejścia boczne, schody i użytkowanie wyższych kondygnacji | Rozmieszczenie poszczególnych klas i podziały poddasza |
| [Galerie PZS](https://www.pzs-krzyzowice.wroc.pl/baza-dydaktyczna-szkoly/) i [plan lekcji](https://www.pzs-krzyzowice.wroc.pl/wp-content/uploads/2026/10/DobryPlanNowy.html) | Wygląd pracowni i oznaczenia sal w danym okresie | Przypisanie numeru do konkretnych drzwi na rzucie |

Jeśli jedyną przesłanką jest archiwalny rzut, zachować dany fragment jako przybliżenie do weryfikacji. Nie przywracać dawnej ściany, przejścia ani funkcji sali wyłącznie dlatego, że występuje na starym planie. Gdy współczesne źródła są sprzeczne, opisać rozbieżność i wskazać potrzebny pomiar lub widok.

### 2. Ustalić skalę i orientację

Zestawić [parter](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/20) i [piętro](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/22) z inwentaryzacji z 1983 r. Każdy skan skalibrować osobno według podziałki 10 m. Uzgodnić orientację według wieży i wejścia z dziedzińca. Na rzutach północ wskazuje w dół arkusza.

W [modelu pałacu](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/ef7317416d4a4974a03bf594f4fe3760416b7d83/projekt3/palace.js) współrzędne wyznaczają osie murów. Poniższe oszacowanie odległości między powierzchniami ścian uwzględnia [grubość 0,28 m](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/ef7317416d4a4974a03bf594f4fe3760416b7d83/projekt3/detail.js) na prostych odcinkach bez dekoracji.

| Odcinek | Między osiami w modelu | Między licami w modelu | Wymiar na s. 20 |
|---|---:|---:|---:|
| Skrzydło po lewej na rzucie | 11,00 m | 11,28 m | 11,12 m |
| Dziedziniec między skrzydłami | 30,00 m | 29,72 m | 30,20 m |
| Skrzydło po prawej na rzucie | 11,20 m | 11,48 m | 10,45 m |
| Szerokość całkowita z sumy odcinków | 52,20 m | 52,48 m | 51,77 m |

Przed przesunięciem ścian ustalić końce linii wymiarowych na skanie i porównać je z dzisiejszym obrysem. Poszerzenie dziedzińca o 0,48 m ma uzasadnienie, jeśli 30,20 m oznacza prześwit i nadal odpowiada stanowi budynku. Zweryfikować, skąd odmierzono oba wymiary 35 m wzdłuż skrzydeł. Napis 29,43 m na górze rysunku wymaga osobnego sprawdzenia względem podziałki. Nie skalować całego pałacu według tej liczby.

### 3. Dopasować bryłę i elewacje

Skorygować każde skrzydło osobno. Nałożyć obrys modelu z góry na rzut i sprawdzić narożniki, wykusz, wieżę i wejścia boczne względem współczesnych zdjęć. Zachować późniejsze zmiany widoczne na budynku.

Porównać osie okien, gzymsy, dach i wieżę z elewacjami [od dziedzińca](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/26), [od ogrodu](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/27) i [od wschodu](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/28). Wysokości kondygnacji sprawdzić niezależnie od szerokości budynku.

### 4. Odtworzyć wnętrza kondygnacja po kondygnacji

Najpierw sprawdzić trasę z dziedzińca przez hol i przedsionek do Błękitnej Laguny. Po powrocie do holu przejść schodami na piętro i sprawdzić dojście do pomieszczenia z wykuszem. Następnie dopasować podziały obu skrzydeł, schody boczne oraz otwory w stropach. Po każdej zmianie sprawdzić też położenie drzwi, okien i mebli względem ścian.

Według [spisu ilustracji NID](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/15) starsze rzuty [parteru](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/23) i [piętra](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/25) pochodzą z 1954 r. Wykorzystać je do umiejscowienia sklepień i dekoracji sufitów. Zmiany ścian działowych porównać z [opisem przebudów](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/3) i nowszymi materiałami szkoły.

**Przykład weryfikacji sali 18.** [Dokumentacja przetargowa](https://archiwum.bip.powiatwroclawski.pl/a1367.html) wskazuje parter i powierzchnię 24,91 m². [Sprawozdanie powiatu, s. 1](https://www.powiatwroclawski.pl/files/file_add/download/1948_zrealizowane-dzialania-i-wskazniki-w-projekcie-7.2.2-czas-na-krzyzowice.pdf#page=1) potwierdza przebudowę sali 18 z zapleczem na pracownię przepisów ruchu drogowego. Przed oznaczeniem sali na planie sprawdzić jej obecny numer i położenie względem schodów lub sąsiednich drzwi.

### 5. Sprawdzić spacer i udokumentować wynik

- Sprawdzić, czy po zmianach [filtr ścian](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/ef7317416d4a4974a03bf594f4fe3760416b7d83/projekt3/detail.js) nadal uwzględnia cały pałac. Dopasować do położenia ścian [pola i etykiety sal na planie L](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/ef7317416d4a4974a03bf594f4fe3760416b7d83/projekt3/layout.js) oraz [miejsca docelowe w menu M](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/ef7317416d4a4974a03bf594f4fe3760416b7d83/projekt3/tour.js).
- Uzgodnić granice kolizji i wysokość chodzenia z geometrią schodów. Sprawdzić wejścia z dziedzińca, przejścia między pokojami oraz wejście i zejście po każdej dostępnej klatce, w tym powrót z poddasza. Zmiana wysokości piętra pałacu nie powinna zmienić wysokości piętra willi.
- Uruchomić `python3 build_pages.py` i otworzyć `dist/index.html` w przeglądarce z WebGL 2. Sprawdzić, czy każdy aktywny punkt pałacu prowadzi do właściwego pomieszczenia i na właściwą kondygnację, bez utknięcia w ścianie.
- Porównać kolejność drzwi i skrętów na każdej trasie ze współczesnym materiałem lub przejściem potwierdzonym przez osobę znającą szkołę. Samo działanie spaceru potwierdza tylko spójność modelu.
- Oznaczyć niepewne położenia tekstem „lokalizacja przybliżona” na planie `L`, w menu `M` i w [opisach pod klawiszem I](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/ef7317416d4a4974a03bf594f4fe3760416b7d83/projekt3/notes.js). Zielony kolor nadal oznacza możliwość przeniesienia się. W opisie sekretariatu rozdzielić datę opracowania karty NID od daty inwentaryzacji.
- Zapisać wymiary po korekcie obok wartości źródłowych. W [opisie modelu](main-opis-modelu.md) wymienić pozostałe rozbieżności, a w [wykazie źródeł](../dokumentacja/zrodla-rekonstrukcji.md) podać podstawę każdej istotnej korekty. Dopóki pozostają niepotwierdzone fragmenty, opisywać wynik jako częściowo zweryfikowaną rekonstrukcję współczesnej szkoły.

## Dokumenty do dalszej pracy

[Lokalny wykaz dokumentacji](../dokumentacja/README.md) prowadzi do kopii PDF i skanów JPG dostępnych w tym folderze projektu bez internetu. Zacznij od [raportu o wykonanych pracach](../dokumentacja/powiat/05-realizacja.pdf), a następnie porównaj [parter](../dokumentacja/rzuty/20-parter-1983.jpg) i [piętro](../dokumentacja/rzuty/22-pietro-1983.jpg) z materiałami współczesnymi. Szczegóły zawiera [pełna karta pałacu](../dokumentacja/nid/palac-161512-strony/strona-01.jpg).

Kopie pozostają lokalne. Git przechowuje [adresy źródeł i sumy kontrolne](../dokumentacja/zrodla.csv). Galerie internetowe, plan lekcji i film szkoły są podlinkowane osobno.

### Karta pałacu NID

[Karta ewidencyjna pałacu w Krzyżowicach](https://zabytek.pl/pl/obiekty/krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/1) ma identyfikator `PL.1.9.ZIPOZ.NID_N_02_EN.161512`. Iwona Rybka-Ceglecka opracowała ją w 2000 r. Daty poszczególnych inwentaryzacji podaje [spis ilustracji](https://zabytek.pl/public/upload/docs_pages/zoom/6114871b9003a.jpg?v=1628735260).

| Materiał | Bezpośrednie odnośniki do skanów |
|---|---|
| Lokalizacja i przebudowy | [Plan zespołu, s. 19](https://zabytek.pl/public/upload/docs_pages/zoom/61148720cde3f.jpg?v=1628735266) · [Opis zmian, s. 3](https://zabytek.pl/public/upload/docs_pages/zoom/6114870b0832f.jpg?v=1628735244) |
| Rzuty z 1983 r. | [Parter z wymiarami, s. 20](https://zabytek.pl/public/upload/docs_pages/zoom/6114872218b69.jpg?v=1628735267) · [Piętro, s. 22](https://zabytek.pl/public/upload/docs_pages/zoom/6114872520ec0.jpg?v=1628735270) |
| Rzuty z 1954 r. | [Parter, s. 23](https://zabytek.pl/public/upload/docs_pages/zoom/61148726e4fc8.jpg?v=1628735272) · [Piętro, s. 25](https://zabytek.pl/public/upload/docs_pages/zoom/61148729e30a4.jpg?v=1628735275) |
| Elewacje | [Frontowa, s. 26](https://zabytek.pl/public/upload/docs_pages/zoom/6114872bb66a2.jpg?v=1628735276) · [Ogrodowa, s. 27](https://zabytek.pl/public/upload/docs_pages/zoom/6114872cde54c.jpg?v=1628735278) · [Wschodnia, s. 28](https://zabytek.pl/public/upload/docs_pages/zoom/6114872e1908f.jpg?v=1628735279) |
| Dekoracje sufitów | [Parter, s. 29](https://zabytek.pl/public/upload/docs_pages/zoom/6114872f42731.jpg?v=1628735280) · [Piętro, s. 30](https://zabytek.pl/public/upload/docs_pages/zoom/611487307b611.jpg?v=1628735281) |

### Dokumentacja powiatu i szkoły

W [archiwum BIP powiatu](https://archiwum.bip.powiatwroclawski.pl/a1367.html) postępowanie ma numer `SP.ZP.272.57.2020.II.FR`. W sprawie pracowni należy porównać dokumenty zamówienia z [raportem o wykonaniu prac](https://www.powiatwroclawski.pl/files/file_add/download/1948_zrealizowane-dzialania-i-wskazniki-w-projekcie-7.2.2-czas-na-krzyzowice.pdf#page=1).

- [Program funkcjonalno-użytkowy, załącznik 6.1, s. 7](https://archiwum.bip.powiatwroclawski.pl/pliki/8879/Za%C5%82%C4%85cznik_nr_6.1._do_SIWZ_-_PFU.pdf#page=7) i [errata, załącznik 6.2, s. 1–2](https://archiwum.bip.powiatwroclawski.pl/pliki/8880/Za%C5%82%C4%85cznik_nr_6.2._do_SIWZ_-_Errata_do_PFU.pdf) opisują zakres zmian w pałacu.
- [Opis przedmiotu zamówienia, załącznik 6.3](https://archiwum.bip.powiatwroclawski.pl/pliki/8881/Za%C5%82%C4%85cznik_nr_6.3._do_SIWZ_-_OPZ.pdf) i [schemat lokalizacji w skali 1:2000](https://archiwum.bip.powiatwroclawski.pl/pliki/8882/Schemat_lokalizacji_pomieszcze%C5%84_w_budynkach_PZS_nr_1_w_Krzyzowicach.pdf) pozwalają rozróżnić budynki objęte pracami. Na schemacie pałac oznaczono numerem 1.
- [Źródła projektu](../dokumentacja/zrodla-rekonstrukcji.md) zawierają odnośniki do galerii szkoły, kart innych budynków oraz opis ujęć filmu PZS z czasami. Sam plik MP4 nie jest dołączony do repozytorium.

### Materiały znane z katalogu

[Spis projektów PP PKZ we Wrocławiu, s. 147](https://nid.pl/wp-content/uploads/2021/07/04_PP-PKZ-Wroclaw-Pracownia-Projektowa.pdf#page=147) potwierdza istnienie inwentaryzacji pałacu O. Mycaka z 1983 r. (`Proj. 903/4`, 30 rysunków) i dokumentacji fotograficznej (`DFI 17`, 89 zdjęć). Pełnych teczek nie zweryfikowano. O ich dostępność można zapytać [Oddział Terenowy NID we Wrocławiu](https://nid.pl/zasoby/dokumentacja-pp-pkz/).

W tym samym katalogu są też willa (`Proj. 903/1`), pawilon ogrodowy (`Proj. 903/2`), zespół trzech budynków (`Proj. 903/3`), internat (`Proj. 903/5`) i park (`Proj. 1069/1–3`).

## Otwarte pytanie

Czy dostępny jest aktualny rzut szkoły, choćby jednej kondygnacji, z numerami sal? W przejrzanych materiałach publicznych brakuje takiego dokumentu. Bez niego trzeba weryfikować poszczególne trasy i pomieszczenia osobno.

## Kontrola II i III piętra

[Informacja powiatu o planowanych remontach, s. 10](https://powiatwroclawski.bip.net.pl/?action=save&bar_id=2054&id=12796&p=document#page=10) wskazuje rzeczywiste powiązanie sali 16 z wieżą. Ustalić poziom wejścia do tej sali, wymiary otworu i poziomy stropów wieży. Osobna pozycja dokumentu dotyczy planowanej adaptacji poddasza. Sprawdzić jej stan realizacji oraz rozróżnić poddasze prawego skrzydła od kondygnacji wieży. Dla II i III piętra potrzebne są podpisane rzuty powykonawcze albo ciągły materiał z przejścia od schodów do wszystkich drzwi. Źródła i rozbieżności zestawiono w [opisie wyższych kondygnacji](../dokumentacja/zrodla-rekonstrukcji.md#kontrola-wyższych-kondygnacji).

Znaleziony [projekt adaptacji prawego poddasza](../dokumentacja/README.md#adaptacja-prawego-poddasza-pałacu-z-2018-r) pozwala skorygować dotychczasowe II piętro. Dwie sale mają osobne wejścia z korytarza, a klatka górna skręca przy zewnętrznej ścianie. Skalę rysunku odnieść do osi ryzalitu i wymiaru 5,385 m w części środkowej. Wprowadzić także korekty I piętra pod nową klatką. Postępowanie obejmuje wskazaną część poddasza. Dokumentacja innych części dachu i III piętra wymaga dalszego ustalenia.

[Specyfikacja i odpowiedzi szkoły z 2018 r.](../dokumentacja/README.md#adaptacja-prawego-poddasza-pałacu-z-2018-r) potwierdzają podłogę techniczną nad salami prawego poddasza i dostęp przez właz z korytarza. Do odwzorowania 1:1 potrzebny jest rzut z rozmieszczeniem jętek, wymiarami włazu i powykonawczym zasięgiem podłogi. Informacja dotyczy prawego skrzydła.
