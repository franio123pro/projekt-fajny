> **Archiwum.** Dokument opisuje poprzedni model, nie zawartość tej gałęzi. Aktualne ustalenia są w [USTALENIA.md](../USTALENIA.md), a plan w [PLAN_BUDOWY_BLENDER.md](../PLAN_BUDOWY_BLENDER.md).

# Nadrzędny cel projektu

Celem projektu jest odwzorowanie w skali 1:1 rzeczywistego budynku Powiatowego Zespołu Szkół nr 1 w Krzyżowicach, zarówno na zewnątrz, jak i wewnątrz.

- Priorytetem jest zgodność z rzeczywistością.
- Zachowuj rzeczywiste wymiary, proporcje i układ przestrzenny.
- Opieraj zmiany na dokumentacji, zdjęciach, nagraniach, pomiarach i informacjach od użytkownika.
- Nie wymyślaj detali, jeśli można je zweryfikować.
- Wyraźnie oznaczaj elementy przybliżone i niepotwierdzone.
- Nie poświęcaj wierności odwzorowania na rzecz estetyki ani optymalizacji bez uzgodnienia z użytkownikiem.
- Lokalizacja i cel projektu znajdują się w [README.md](main-readme.md#plan-projektu). Przed pracą nad modelem przeczytaj [plan zmian i wykaz dokumentów](main-plan-zmian-modelu.md). Odtwarzaj współczesny układ szkoły. Rzuty historyczne porównuj z materiałami po przebudowach.

# Praca z Gitem

- Katalog główny projektu ma być lokalnym repozytorium Git. Jeśli repozytorium jeszcze nie istnieje, utwórz je tutaj poleceniem `git init -b main`.
- Pracuj bezpośrednio na gałęzi `main`. Po każdej ukończonej i sprawdzonej zmianie utwórz osobny commit z krótkim opisem. Uwzględnij tylko własne zmiany związane z zadaniem.
- Zaraz po każdym commicie wykonaj `git push origin main` i sprawdź wynik. Jeśli push się nie powiedzie, zachowaj lokalny commit i zgłoś przyczynę. Nie używaj wymuszonego pushowania ani nie dodawaj nowego zdalnego repozytorium bez wyraźnego polecenia użytkownika.

# Weryfikacja postępów w Firefoksie

- Do oceny wyglądu i działania spaceru domyślnie używaj systemowego Firefoksa (Flatpak `org.mozilla.firefox`) na hoście. Po istotnych zmianach wizualnych i przed zapisaniem zmian modelu uruchom w katalogu głównym `python3 verify_firefox.py`. W Distrobox skrypt korzysta z `distrobox-host-exec`. Potrzebuje dostępu do sesji graficznej i lokalnego gniazda poza piaskownicą.
- Skrypt buduje stronę, otwiera osobne okno z tymczasowym profilem, sprawdza WebGL 1 i 2, tryb renderowania spaceru, plany trzech kondygnacji i przejście do Laguny. Zamyka własną instancję. Dołącz miejsca objęte zmianą według numerów z menu M, np. `python3 verify_firefox.py --miejsca 2 5 6` dla holu, schodów i sali historycznej.
- Obejrzyj aktualne zrzuty PNG z `weryfikacja-firefox/` i porównaj zmieniony fragment z materiałami źródłowymi. Sprawdź, czy obraz odpowiada podpisowi i czy widać właściwe ściany, otwory i wyposażenie. Zrzuty pozostają lokalne. Przy zmianach geometrii lub sterowania uruchom też `node projekt3/test_walk.cjs` i `node projekt3/test_walk.cjs --cpu`.
- Jeśli test Firefoksa się nie powiedzie, podaj przyczynę i zakres niewykonanej kontroli. Tryb CPU w przeglądarce Codex jest dodatkowym testem awaryjnym. Nie potwierdza działania WebGL.
