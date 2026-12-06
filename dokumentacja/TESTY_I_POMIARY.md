# Testy i pomiary — rzeczywiste wyniki (1.0.0 i wersje 0.9.x)

## 1.0.0

`python narzedzia/uruchom_testy.py` → **169 testów, OK** (Linux, Python 3.13, PySide6 offscreen, atrapy FreeCAD). Wszystkie 95 testów z 0.8.0 zachowane (porównanie identyfikatorów). Nowe względem 0.9.2: `test_instalacja` — instalacja z „Download ZIP” z GitHuba, odrzucenie archiwum bez `package.xml`, narzędzie danych publikacyjnych. pyflakes: czysto. bandit (`-r freecad`): 0 zgłoszeń wysokiej i średniej wagi, 14 niskiej. Tłumaczenia: 556 napisów, polski 556/556, niemiecki 493/556, 13 języków 251/556; zgodność pól `{…}` we wszystkich plikach.

Paczka `SurfaceStudio_1.0.0.zip` sprawdzona po rozpakowaniu (szybki zestaw testów z rozpakowanej kopii) i przez makro instalacyjne na atrapach (instalacja do `Mod/SurfaceStudio`). Funkcje silnika bez zmian względem 0.9.2 — pomiary i przykłady poniżej pozostają aktualne.

---


## 0.9.2 — limit siatki bez błędu

`python narzedzia/uruchom_testy.py` → **166 testów, OK** (Linux, Python 3.13, atrapy FreeCAD). Zmiany względem 0.9.1: `TestLimit` w `test_probkowanie.py` sprawdza dopasowanie zamiast odmowy (8 testów, było 4); 2 nowe testy panelu (podziałka startowa idzie za wzorem, dopóki użytkownik jej nie zmieni; treść komunikatu o dopasowaniu); `test_silnik.test_limit` (z 0.8.0) sprawdza nową zasadę — wynik powstaje, nie przekracza limitu, a dopasowanie jest zapisane.

| Scenariusz | Wynik |
|---|---|
| Zgłoszenie autora odtworzone prawdziwym procesem roboczym: ściana 20 × 20 mm, *Szlif perłowy*, podziałka 1 mm, kontrola samoprzecięć | kod 0, 266 230 trójkątów, 10,4 s, `dopasowanie: Face6, podziałka 1,0 → 7,618 mm` |
| Ściana 40 × 40 mm, perlage 1 mm (bez podziału) | podziałka > 10 mm, krok bez zmian, górny szacunek ≤ limit |
| Ściana 100 × 100 mm, romby 10 mm, krok 0,05 mm | krok > 0,3 mm, podziałka bez zmian |
| Ustawienia mieszczące się w limicie | bez zmian |
| Walec 30 × 20 mm perlage 1 mm; płytka 300 × 300 mm krok 0,05 mm; molet RGE dokładny Ø200 × 200 mm, podziałka 0,3 mm | wynik ≤ limit, zmiana zapisana (molet: szacunek przed budową — bez wielogigabajtowej siatki) |

Przykłady z 0.9.1 są aktualne także dla 0.9.2 — żaden nie przekracza limitu, więc dopasowanie ich nie dotyczy.

---


## 0.9.1 — poprawki po pierwszej próbie w FreeCAD

Środowisko jak niżej (Linux, 2 rdzenie, Python 3.13, bez FreeCAD). `python narzedzia/uruchom_testy.py` → **160 testów, OK** (146 z 0.9.0, w tym wszystkie 95 z 0.8.0, + 12 w nowym `test_probkowanie.py` + 2 w `test_panel_qt.py`).

| Nowy test | Co sprawdza | Na kodzie 0.9.0 |
|---|---|---|
| `TestWspolrzedneUjemne` | każdy wzór ma ten sam charakter w ćwiartkach u < 0 i v < 0 | pada dla `perlage` i `pierscienie_zmienne` (sprawdzone) |
| `TestRegula` (4) | krok = min(krok, p/k); najdrobniejszy wzór ściany (drugi, strefy) decyduje; rowki perlage rozdzielone (≥ 7 maksimów na promieniu); tabela zgodna z narzędziem analizy dla 4 wzorów | — (brak reguły) |
| `TestLimit` (4) | ściana 40 × 40 mm z perlage p = 1 mm: odmowa przed podziałem z podziałką ~15 mm, która mieści się w limicie; szacunek 4–8 trójkątów/krok² obejmuje rzeczywisty podział; bryła z propozycją podziałki mieści się w limicie; za mały krok użytkownika → zwykły komunikat | — |
| `TestDrukowalnosc` (3) | ostrzeżenie o szczególe drobniejszym niż dysza z podziałką minimalną; zwykłe wzory bez tego ostrzeżenia; żywica dopuszcza mniejszą podziałkę | — |
| `test_przycisk_glowny_pierwszy_wiekszy_zielony` | „Nałóż wzór” pierwszy w wierszu, wyższy od pozostałych, zielone tło | — |
| `test_podpis_podgladu_2d_z_rozmiarem` | podpis podglądu 2D podaje rozmiar pokazanego pola | — |

Odtworzenie zgłoszenia (silnik poza FreeCAD, ściana górna sześcianu 20 × 20 mm, *Szlif perłowy*, podziałka 1 mm, kod 0.9.0): **135 158 trójkątów** — prawie tyle, ile pokazał FreeCAD u autora (134 646), czyli ściana tej wielkości. Widok z góry wysokości wierzchołków: ziarno w górnej części, dolna część gładka (`dokumentacja/obrazy/perlage_przed_po_0.9.1.png`). Kod 0.9.1: przy 1 mm odmowa z propozycją podziałki; przy 8 mm (20 × 20 mm) i 16 mm (40 × 40 mm) koła z rowkami na całej ścianie, po 266 230 trójkątów, 7,1–7,3 s.

Analiza aliasingu (`narzedzia/probkowanie_wzorow.py`, kilka minut na 2 rdzeniach): 35 z 98 wzorów (bez mapy i równania) potrzebuje więcej niż 8 kroków na podziałkę; największe wymagania: perlage i aluminium szczotkowane 80, Hilbert, piaskowanie, pumeks, skóra bydlęca, trawa, liść, kamień dziki, bieżnik zimowy 32.

Przykłady przegenerowane kodem 0.9.1 (`dokumentacja/skrypty/przyklady.py`): wszystkie 9 szczelne (trimesh); zmienił się tylko stożek „skóra węża” (wzór z k = 16): 24 480 → 62 208 trójkątów, 1,63 s — pozostałe wzory przykładów mają k = 8 albo podziałkę, przy której krok ustawiony ręcznie jest i tak mniejszy.

Benchmark nie był powtarzany dla 0.9.1: zmiana nie dotyczy wzorów z domyślnym próbkowaniem (8), a dla pozostałych zmienia liczbę trójkątów, nie szybkość ich liczenia.

---

## 0.9.0

Środowisko: Linux (maszyna wirtualna, 2 rdzenie x86_64), Python 3.13.18, numpy 2.5.3, PySide6 6.12 (offscreen), trimesh (tylko niezależna kontrola przykładów). **Bez FreeCAD** — moduły FreeCAD/FreeCADGui/Part/Mesh zastąpione atrapami. Data: 5 grudnia 2026. Wszystkie liczby poniżej pochodzą z uruchomień w tym środowisku; nic nie zostało oszacowane.

## Poziomy weryfikacji

| Poziom | Stan 0.9.0 |
|---|---|
| Testy jednostkowe (silnik, geometria, maski, tłumaczenia, instalacja) | 146 metod, wszystkie zaliczone (`testy.log`) |
| Panel Qt z atrapami FreeCAD | 29 metod w `test_panel_qt.py`, zaliczone |
| Obiekt parametryczny na atrapie DocumentObject | 21 metod w `test_obiekt.py`, zaliczone |
| pyflakes, bandit, kontrola plików TS | bez zgłoszeń (bandit: 0 wysokiej i średniej wagi, 14 niskiej — opis w `WYDANIE.md`) |
| GitHub Actions (Linux/Windows/macOS) | przygotowane, **nieuruchomione** (brak repozytorium) |
| Próby w FreeCAD (makro A1–A10, ręczne B01–B25) | **niewykonane** — `PROBY_W_FREECAD.md` |
| Slicer, wydruk | niewykonane |

## Pełny zestaw testów

`python narzedzia/uruchom_testy.py` → `Ran 146 tests in 199.2 s — OK`. Wszystkie 95 testów z 0.8.0 zachowane (porównanie identyfikatorów testów obu wersji: brak usuniętych). Zmiany w dawnych testach: oczekiwane komunikaty porównywane z tekstem polskiego tłumaczenia (`tests/polski.py`) zamiast z napisem wpisanym w kod; profil drukarki wskazywany identyfikatorem; atrapa stanu `Restore`; usunięte dwa nieużywane importy.

| Plik | Metody (nowe) | Zakres |
|---|---|---|
| test_silnik.py | 4 | 100 wzorów × 5 brył × 2 kierunki, limit, ścianka, STL |
| test_rozszerzenia.py | 8 | okresowość wzorów, równania, mieszanie, ściany płaskie/walcowe |
| test_strefy.py | 4 | strefa wzdłuż ściany |
| test_moletowanie.py | 10 | profil zęba, całkowita liczba zębów, 9 typów, podcięcia |
| test_walidacja.py | 8 | topologia, samoprzecięcia (numpy i bez) |
| test_worker_freecad.py | 2 | proces roboczy z atrapą FreeCAD/Part |
| test_panel_qt.py | 29 (+9) | dotychczasowe + odrzucenie wyniku po zmianie bryły w trakcie obliczeń, usunięcie bryły w trakcie, aktualizacja bez bryły, kolejka aktualizacji automatycznej, podgląd na modelu, strefy i maska z obrazu, odrzucenie złego/uszkodzonego zestawu, przywrócenie ustawień i wybór języka, układ po niemiecku i japońsku (bez poziomego przewijania) |
| test_obiekt.py | 21 (+2) | dotychczasowe + usunięta bryła źródłowa, wklejona kopia reaguje na zmiany bez `onDocumentRestored` |
| test_powierzchnie.py | 14 | stożek, kula, torus, płat UV (atrapa), ciągłość 100 wzorów na szwie |
| test_zestawy.py | 8 (+2) | dotychczasowe + uszkodzona biblioteka odkładana, biblioteka z nowszej wersji nienadpisywana |
| test_molet_sciany.py | 6 (nowy) | molet dokładny na ścianie walcowej (profil RAA, głębokość i liczba trójkątów RGE, wgłębny z podcięciem) i płaskiej, ściana z otworem, wyłączenie → próbkowanie |
| test_maski.py | 9 (nowy) | dwie strefy z różnymi wzorami, maska obrazu, maska szkicu z drugim wzorem, maska szkicu numpy = czysty Python, maska wyłącza molet dokładny, wykrywanie otworów, gładki pas, walidacja poprawnych i błędnych opisów |
| test_wydajnosc.py | 7 (nowy) | podział numpy = niezmienniki czystego Pythona, szczelność podziału (regresja błędu remisu zamian), relief identyczny przy 1 i N procesach, diagnostyka: anonimizacja, limit dziennika, raport lokalny |
| test_tlumaczenia.py | 12 (nowy) | polski kompletny, zgodność `{0}` we wszystkich językach, szablon aktualny względem kodu, pliki QM, rezerwa angielska, znaki CJK, nowy język bez zmian w kodzie, dane niezależne od języka |
| test_instalacja.py | 4 (nowy) | makro instalacyjne (atrapy), `package.xml`, nagłówki SPDX, brak sieci i modyfikacji `sys.path` w procesie FreeCAD |

Błąd znaleziony w trakcie prac i opisany testem regresji: wersja numpy zamian przekątnych mogła w jednej partii przyjąć dwie zamiany o **równych** wynikach dzielące trójkąt, co dawało dziurę w siatce (wykryte przez kontrolę topologii przy generowaniu przykładu walec + torus). Poprawka: ranga (wynik, indeks). Test `TestPodzialSzczelnosc` pada na kodzie sprzed poprawki.

## Benchmark (`narzedzia/benchmark.py`)

Dwa uruchomienia tego samego dnia na tej samej maszynie wirtualnej różniły się o 20–30% we wszystkich pozycjach (także w czystym Pythonie) — to zmienność obciążenia maszyny, nie kodu. Tabela podaje oba.

| Pomiar | Trójkąty / punkty | Przebieg 1 (09:56, przed poprawką remisu) | Przebieg 2 (13:41, kod 0.9.0) |
|---|---|---|---|
| podział siatki numpy — walec R10, krok 0,2 | 139 900 | 1,11 s | 1,39 s |
| podział siatki czysty Python — to samo | 139 908 | 5,11 s | 5,95 s |
| relief ściany walcowej — romby p 1,6 | 139 376 | 2,82 s | 3,72 s |
| relief ściany walcowej — Voronoi p 1,6 | 139 376 | 4,24 s | 4,66 s |
| molet dokładny na ścianie — RGE p 1, R15 (82 zęby) | 88 704 | 3,91 s | 5,50 s |
| bryła: pokrętło RGE Ø30×20 | 17 550 | 0,33 s | 0,42 s |
| kontrola samoprzecięć (sama kontrola) | 139 376 | 0,94 s | 1,34 s |
| pełny proces roboczy (start Pythona, STL, 3MF) | 17 730 | 0,84 s | 1,17 s |
| wysokości Voronoi, 1 proces → 2 procesy | 200 000 pkt | 4,08 → 2,07 s | 5,36 → 2,75 s |

Wnioski: podział w numpy 4,3–4,6× szybszy niż w czystym Pythonie; równoległa ocena wysokości skaluje się prawie liniowo na 2 rdzeniach (1,95–1,97×); skalowanie powyżej 2 rdzeni niezmierzone (brak sprzętu). Porównanie z 0.8.0 (ten sam walec 140 tys. trójkątów): podział 5,5 s → 1,1–1,4 s, cały relief „romby” ok. 6,9 s → 2,8–3,7 s.

## Proces roboczy — przykłady

Skrypt `dokumentacja/skrypty/przyklady.py` (pełny proces jak z panelu, kontrola samoprzecięć włączona). Kontrola niezależną biblioteką trimesh: **wszystkie 9 siatek szczelne, spójna orientacja, poprawne bryły** (`wyniki_weryfikacji.json`). Pliki STL/3MF/JSON w pakiecie przekazania, `przyklady/0.9/`.

| Przykład | Trójkąty | Czas | Uwagi |
|---|---|---|---|
| bryła: pokrętło RGE Ø30 × 20 | 17 550 | 1,01 s | 82 zęby, podziałka rzeczywista 0,9954 mm |
| bryła: tuleja RAA Ø30 × 20, otwór 12 | 1 484 | 0,24 s | 79 zębów |
| bryła: stożek — wąż | 24 480 | 0,70 s | |
| bryła: płytka 60 × 40 — cegła polska | 31 498 | 1,01 s | |
| ściana stożkowa — romby | 103 104 | 5,43 s | rozciągnięcie ×1,5 (0.8: 7,1–7,7 s) |
| ściana kulista — łuski | 121 864 | 5,51 s | rozciągnięcie ×3,86 (0.8: 7,2–7,5 s) |
| walec RGE + zaokrąglenie (torus) — punkty | 113 272 | 8,32 s | molet dokładny na walcu (54 zęby) + torus; 0.8: 195 482 trójkątów, 16,1 s |
| ściana walcowa Ø30 × 20 — molet RGE dokładny | 61 364 | 6,00 s | 82 zęby; próbkowanie z krokiem p/8 przekroczyłoby limit 400 tys. |
| płyta 40 × 40 z otworem — maska ze szkicu, gładki pas 1,5 mm | 116 848 | 6,45 s | romby w konturach szkicu, punkty poza nimi |

Pamięć procesu dla przykładów 0.9 nie była mierzona.

## Responsywność panelu (offscreen, atrapy — nie dotyczy FreeCAD)

`test_panel_qt` mierzy przerwy pętli zdarzeń Qt podczas pracy procesu roboczego: maks. 55–62 ms, p95 52–55 ms (trzy przebiegi) przy timerze kontrolnym 50 ms — obliczenia nie blokują GUI. Wczytanie siatki i rysowanie w FreeCAD — do zmierzenia w próbie B06/B20.

## Niezmierzone / niesprawdzone

FreeCAD (każda wersja i system), Windows i macOS, skalowanie powyżej 2 rdzeni, pamięć procesu roboczego, czas `Mesh.Mesh` i rysowania w FreeCAD, slicer, wydruk. GPU nie jest używane (brak kodu GPU).
