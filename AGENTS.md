# Zasady rozwoju

Zachowuj działające funkcje. Polskie nazwy i komentarze poza API. Silnik bez zależności od FreeCAD, obliczenia nie blokują GUI. Nie zmieniaj modelu źródłowego. Zawsze uruchamiaj testy, odróżniaj je od testu FreeCAD i wydruku. Aktualizuj README, STAN_PROJEKTU i CHANGELOG. Nie publikuj bez zgody.

Od 0.4.0:
- Proces roboczy (`silnik.py` uruchamiany jako skrypt) wypisuje postęp jako wiersze JSON `{"etap", "postep"}`; wynik to ostatni wiersz z kluczem `trojkaty`. Błąd: kod 1 i komunikat na stderr.
- Każdy generator kończy się `walidacja.sprawdz_topologie`; nowy kod geometrii testuj też `walidacja.samoprzeciecia` i niezależnie (np. trimesh).
- numpy wolno używać tylko jako opcjonalnego przyspieszenia z identycznym wynikiem ścieżki bez numpy (test obu ścieżek).
- Poziomy weryfikacji opisuj osobno: testy silnika, test panelu PySide6 z atrapami, próba w FreeCAD, slicer, wydruk.
- Skrypty modułu działają też bez `-I`/`-P` (proces roboczy importuje sąsiednie pliki z katalogu skryptu).

Od 0.8.0:
- `obiekt.py`: nazwy modułu, klas (`Relief`, `WidokReliefu`) i właściwości są zapisane w plikach FCStd. Zmiana wymaga migracji w `onDocumentRestored`/`dodaj_wlasciwosci`. Nowe właściwości dodawaj w `WLASCIWOSCI` — stare dokumenty dostaną je przy otwarciu.
- `execute` reliefu nie może liczyć geometrii ani blokować GUI: tylko porównanie podpisu i ewentualne zaplanowanie przeliczenia (`_planista`, poza recompute).
- Ściany po edycji bryły: nigdy nie zgaduj. Niejednoznaczność → `BladOdnajdywania` i komunikat z prośbą o ponowne wskazanie; relief bez zmian.
- Nowy rodzaj powierzchni: funkcja `mapa_…` w `siatka.MAPY` (u, v w podziałkach, całkowita liczba okresów na zamkniętym obwodzie, zwrot normalnej ustalony raz, rozciągnięcie), `rzut_regionu` dla nowych wierzchołków, opis w `geometria_cad.opis_powierzchni`, test na siatce analitycznej w `test_powierzchnie.py`. Nie deklaruj obsługi bez testu.
- Obiekty niebędące JSON (np. `_powierzchnia`) mogą żyć tylko w procesie roboczym; wszystko, co trafia do `parametry.json` lub właściwości dokumentu, musi być serializowalne.
- Wydajność: mierz (skrypty w `dokumentacja/TESTY_I_POMIARY.md`) przed optymalizacją; zapisuj liczby przed/po.
- Nie publikuj, nie wybieraj licencji i nie zgłaszaj dodatku do indeksu bez zgody autora (`dokumentacja/WYDANIE.md`).

Od 0.9.0:
- Licencja MIT. Każdy nowy plik źródłowy zaczyna się od `# SPDX-License-Identifier: MIT` (test `test_instalacja`). Nie dołączaj cudzego kodu, czcionek ani grafik bez wpisu w `THIRD_PARTY_NOTICES.md`; nie zmieniaj licencji cudzych komponentów.
- Teksty dla użytkownika piszemy **po angielsku** (tekst źródłowy Qt): w GUI `translate('SurfaceStudio', 'Text {0}').format(...)`, w danych i modułach bez GUI `QT_TRANSLATE_NOOP('SurfaceStudio', ...)` i tłumaczenie przy wyświetleniu (`jezyki.tr`), opisy właściwości w kontekście `App::Property`. Błędy: `komunikaty.Blad(szablon, *argumenty)` — nigdy gotowe zdanie po polsku. Docstringi i komentarze zostają po polsku i nie trafiają do interfejsu.
- Po zmianie napisów: `python narzedzia/tlumaczenia.py aktualizuj`, uzupełnij polski (musi być kompletny — test), `kompiluj`, `sprawdz`. Nie zmieniaj `{0}` w tłumaczeniach.
- Dane zapisywane w dokumentach i zestawach są niezależne od języka: identyfikatory (ASCII), nie nazwy wyświetlane. Nie zmieniaj istniejących identyfikatorów wzorów.
- Proces GUI nie modyfikuje `sys.path`, nie łączy się z siecią, nie instaluje pakietów. Telemetria, klucze licencyjne, rejestracja — zakazane.
- Wynik z procesu roboczego wolno wstawić tylko, jeśli podpis bryły się nie zmienił od startu obliczeń (`powod_odrzucenia`); przy wątpliwości zostaje ostatni relief.
- Molet dokładny na ścianach: `molet_sciany.py`; każda zmiana — test szczelności (`walidacja.sprawdz_topologie`) i kontrola trimesh przykładów (`dokumentacja/skrypty/przyklady.py`).
- numpy: ścieżki numpy i bez numpy muszą dawać ten sam wynik (testy w `test_wydajnosc.py`, `test_maski.py`). Przy przetwarzaniu partiami rozstrzygaj remisy deterministycznie (indeks), inaczej grożą dziury w siatce.
- Obrazy w dokumentacji: rendery STL i zrzuty panelu poza FreeCAD muszą być tak podpisane; nie przedstawiaj ich jako zrzutów z FreeCAD.
- Wersja: `zadanie.WERSJA` i `package.xml` (test pilnuje zgodności). 1.0 RC1 dopiero po próbach w prawdziwym FreeCAD (`dokumentacja/PROBY_W_FREECAD.md`).

Od 0.9.1:
- Krok siatki zależy od wzoru: `wzory.krok_wzoru(p)` (min. z kroku użytkownika i podziałka/`wzory.PROBKI`). Nie wpisuj na sztywno „podziałka/8”. Nowy wzór (albo zmiana istniejącego) — uruchom `python narzedzia/probkowanie_wzorow.py` i uzupełnij `PROBKI`; przy wartości > 8 katalog wzorów pokaże minimalną podziałkę.
- Funkcja wzoru musi być określona dla ujemnych u i v (początek układu ściany bywa w środku ściany); wartowniki typu −1 przy numerach komórek są zakazane — test `TestWspolrzedneUjemne`.
- Podgląd 2D nie jest dowodem: wygląda dobrze przy każdej podziałce. Zmianę wzoru sprawdzaj na siatce z prawdziwego kroku (np. widok z góry wysokości wierzchołków, jak `dokumentacja/obrazy/perlage_przed_po_0.9.1.png`).
- Limit trójkątów nie przerywa pracy (prośba autora, 0.9.2): przy przekroczeniu silnik dopasowuje ustawienia (`siatka.dopasuj_do_limitu`, `silnik.dopasuj_bryle`, `wzory.zgrub`) i zapisuje to w `info['dopasowanie']`. Nowy kod nie może zamieniać złych lub domyślnych ustawień w błąd, jeśli da się policzyć sensowny wynik — wtedy liczy i mówi, co zmienił. Błędem zostają tylko sytuacje bez sensownej odpowiedzi (np. wgłębienie bez podanej grubości ścianki).
- Przycisk akcji głównej panelu: `wyroznij_glowny()` — pierwszy w wierszu, zielony; kolory zależne od motywu przez paletę (`kolor_ostrzezen`), nie stałe.

Od 1.0.0:
- Katalog główny repozytorium jest dodatkiem: `package.xml`, `LICENSE`, `freecad/SurfaceStudio/` w korzeniu (wymóg menedżera dodatków). Nie przenoś ich do podkatalogu. Ścieżki w testach i narzędziach: `PROJEKT / 'freecad' / 'SurfaceStudio'`.
- Paczka wydania: `SurfaceStudio_<wersja>.zip` z jednym folderem `SurfaceStudio/` = zawartość repozytorium (bez `__pycache__`, bez `.git`).
- Wersja w `freecad/SurfaceStudio/zadanie.py` (`WERSJA`) i `package.xml` — test pilnuje zgodności. Nowe wydanie: CHANGELOG, RELEASE_NOTES, STAN_PROJEKTU, tag `vX.Y.Z` na gałęzi `release` (`dokumentacja/WYDANIE.md`).
- Publikacja i zgłoszenie do indeksu — wyłącznie na wyraźne polecenie autora.
