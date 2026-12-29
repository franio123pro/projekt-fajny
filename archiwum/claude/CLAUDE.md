# Zasady pracy na tej gałęzi

Cel: odwzorowanie w skali 1:1 Powiatowego Zespołu Szkół nr 1 w Krzyżowicach i spacer 3D po szkole. Całość buduje od zera Claude Opus w Blenderze.

## Przed pracą przeczytaj

1. [USTALENIA.md](USTALENIA.md): co wiadomo i co jest sporne.
2. [PLAN_BUDOWY_BLENDER.md](PLAN_BUDOWY_BLENDER.md): etapy, zasady techniczne i warunki odbioru. Wykonuj jeden etap naraz.
3. [sale.csv](sale.csv): rejestr pomieszczeń.

## Wierność

- Zgodność z rzeczywistością jest ważniejsza niż wygląd i wydajność. Uproszczenia uzgadniaj z Szymonem.
- Nie wymyślaj ścian, drzwi, numerów sal ani wyposażenia. Brak dowodu zapisz jako „nieustalone”.
- Każdy obiekt w modelu ma własności `zrodlo` i `pewnosc`.
- Kody pomieszczeń z plików JSON to identyfikatory geometrii. Numer na drzwiach bierz z `sale.csv`.
- Zanim zbudujesz pomieszczenie, obejrzyj jego zdjęcia, klatki filmu i strony karty. Po zbudowaniu porównaj z nimi render.
- Nie przenoś geometrii, skryptów ani tekstur z gałęzi `main` i `snapshot-2026-12-28`. Katalog `archiwum/` służy tylko do sprawdzenia, skąd wzięło się dawne ustalenie.

## Praca

- Oryginałów w `dokumentacja/`, `zdjecia/`, `filmy/` i `pomiary/` nie zmieniaj. Dane przetworzone zapisuj osobno.
- Nowe źródło dopisz do `dokumentacja/zrodla-uzupelnienie.csv` z adresem i sumą SHA-256.
- Nowe ustalenie od razu wpisz do `USTALENIA.md` i `sale.csv`.
- Po każdym etapie wykonaj wszystkie kontrole z planu i podaj ich wynik, także negatywny.
- Nie zmieniaj innych gałęzi i nie używaj wymuszonego pushowania.
- GitLab odrzuca pliki powyżej 100 MB. Pliki `.blend` i `.glb` zapisuj przez Git LFS.
