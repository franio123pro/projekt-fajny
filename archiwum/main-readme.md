> **Archiwum.** Dokument opisuje poprzedni model, nie zawartość tej gałęzi. Aktualne ustalenia są w [USTALENIA.md](../USTALENIA.md), a plan w [PLAN_BUDOWY_BLENDER.md](../PLAN_BUDOWY_BLENDER.md).

# Szkoła w Krzyżowicach • spacer 3D

Nieoficjalna rekonstrukcja PZS nr 1 w Krzyżowicach. Układ sal, wyposażenie i detale są przybliżone.

[Spacer online](https://krzyzowice-spacer-3d.antiquehorse5.chatgpt.site/) · [Sterowanie i opis modelu](main-opis-modelu.md) · [Źródła i licencje](../dokumentacja/zrodla-rekonstrukcji.md)

## Plan projektu

Celem jest wierne odwzorowanie w skali **1:1** głównego budynku [Powiatowego Zespołu Szkół nr 1 w Krzyżowicach](https://www.google.com/maps/place/Powiatowy+Zesp%C3%B3%C5%82+Szk%C3%B3%C5%82+Nr+1+w+Krzy%C5%BCowicach/@50.995002,16.8784688,16.17z/data=!4m16!1m9!3m8!1s0x470fc6456ee506e3:0x650f529c93f62a0c!2zR8WCw7N3bmEgMiwgNTUtMDQwIEtyennFvG93aWNl!3b1!8m2!3d50.9935852!4d16.8770551!10e5!16s%2Fg%2F11c5fwsg_m!3m5!1s0x4716b2b12fc600cd:0xd618c568112d62ce!8m2!3d50.9948904!4d16.8765862!16s%2Fg%2F1hbpwqb55) – pałacu przy ul. Głównej (50.9948904, 16.8765862).

1. Zweryfikować wymiary bryły, skrzydeł, dziedzińca i wysokości kondygnacji. Jeden metr w modelu ma odpowiadać jednemu metrowi w budynku.
2. Odtworzyć rzeczywisty układ pomieszczeń, schodów, drzwi i okien oraz wygląd elewacji i wnętrz.
3. Porównać model z pomiarami, rzutami i aktualnymi zdjęciami. W [opisie modelu](main-opis-modelu.md#co-odtworzono-i-co-pozostaje-przybliżeniem) oznaczać elementy, które nadal wymagają potwierdzenia.

## Uruchomienie

W katalogu głównym uruchom `python3 build_pages.py` (w Windows `py build_pages.py`). Wystarczy Python 3.8 lub nowszy bez dodatkowych pakietów. Otwórz `dist/index.html` w przeglądarce. Bez WebGL spacer automatycznie przełącza się na uproszczone renderowanie 3D na procesorze. Użyj WASD do chodzenia, myszy do rozglądania, M do wyboru miejsca i L do wyświetlenia planu.

## GitHub Pages

W ustawieniach repozytorium wybierz **Settings → Pages → Build and deployment → Source → GitHub Actions**. Workflow [pages.yml](https://gitlab.com/dom6470052/szkola-krzyzowice/-/blob/ef7317416d4a4974a03bf594f4fe3760416b7d83/.github/workflows/pages.yml) buduje i publikuje stronę po zmianach na domyślnej gałęzi. Można go także uruchomić ręcznie w zakładce Actions na tej gałęzi. Adres opublikowanej strony pojawi się w podsumowaniu wdrożenia.

Plikiem wejściowym jest `projekt3/shell.html`. Kolejność modułów i osadzanie materiałów definiuje `projekt3/build.py`. Publikowany jest wyłącznie katalog `dist`.
