# Historia zmian

## 1.0.0 — 2026-12-05 (pierwsze publiczne wydanie)

Wydanie zatwierdzone przez autora po próbach 0.9.0–0.9.2 w FreeCAD 26.3 (Windows 11). Funkcje jak w 0.9.2; zmiany dotyczą przygotowania do publikacji:

- **Układ repozytorium pod menedżer dodatków**: katalog główny jest dodatkiem (`package.xml`, `LICENSE`, `freecad/SurfaceStudio/` w korzeniu; wcześniej w podkatalogu `SurfaceStudio/`). Paczka `SurfaceStudio_1.0.0.zip` zawiera ten sam katalog jako `SurfaceStudio/` — ręczna instalacja daje to samo co menedżer dodatków.
- **Makro instalacyjne** przyjmuje też „Download ZIP” z GitHuba (folder `SurfaceStudio-main/`): szuka folderu z `package.xml`; archiwum bez niego jest odrzucane.
- **`narzedzia/dane_publikacji.py`** wpisuje e-mail opiekuna i adresy repozytorium do `package.xml`; `dokumentacja/WYDANIE.md` — instrukcja publikacji krok po kroku i treść zgłoszenia do indeksu (niewysłana).
- README, instrukcje i ograniczenia opisują stan sprawdzenia 1.0 (FreeCAD 26.3 / Windows 11 — używany przez autora; pozostałe wersje i systemy — niesprawdzone).
- `.gitignore`; CI na nowe ścieżki (`freecad/`, bandit z progiem średnim).

## 0.9.2 — 2026-12-05 (limit siatki nie przerywa pracy)

Zgłoszenie autora z FreeCAD 26.3 (0.9.1): *Szlif perłowy* przy podziałce 1 mm kończył się oknem błędu „wzór wymaga kroku siatki 0,013 mm: ok. 10 168 000 trójkątów… zwiększ podziałkę do ok. 7,5 mm”. Oczekiwanie autora: program ma pracować — złe lub niezmieniane ustawienia sprowadzić do bezpiecznego zakresu, nawet kosztem „naciągniętego” wyniku.

- **Dopasowanie zamiast błędu** — ściany: `siatka.dopasuj_do_limitu` przed podziałem zgrubia największy region, dopóki górny szacunek liczby trójkątów nie zmieści się w 0,9 limitu: gdy krok wyznacza szczegół wzoru, powiększa wzór (podziałkę), inaczej zwiększa krok siatki (`wzory.zgrub`); jeśli prawdziwy podział i tak przekroczy limit, wszystkie regiony są zgrubiane ×1,3 i podział jest powtarzany. Bryły samodzielne: `silnik.dopasuj_bryle` (dokładna liczba trójkątów z układu siatki); molet dokładny bryły — szacunek przed budową (wcześniej skrajnie mała podziałka mogła zająć gigabajty pamięci przed sprawdzeniem limitu) i ponowienie z większą podziałką.
- **Komunikat zamiast okna błędu**: „Aby nie przekroczyć 400 000 trójkątów, ustawienia zostały dopasowane: Face6: podziałka 1,00 → 7,62 mm. Twoje ustawienia pozostają zapisane…”. Parametry zapisane w reliefie się nie zmieniają.
- **Podziałka startowa dobierana do wzoru**: dopóki użytkownik nie zmieni podziałki, panel ustawia ją przy wyborze wzoru (i drugiego wzoru, i profilu drukarki) tak, by rowki nie były węższe niż dysza — szlif perłowy 16 mm (FDM 0,4), 2 mm (żywica); zwykłe wzory zostają przy 1 mm. Ręczna zmiana, ustawienia wczytane z reliefu lub zestawu — nie są nadpisywane; „Przywróć ustawienia domyślne” przywraca dobór.
- Odtworzenie zgłoszenia prawdziwym procesem roboczym (ściana 20 × 20 mm, perlage 1 mm, kontrola samoprzecięć): kod 0, 266 230 trójkątów, 10,4 s, `dopasowanie: Face6 podziałka 1,0 → 7,618`.
- Test `test_silnik.test_limit` (z 0.8.0) sprawdza teraz nową zasadę: przy 300 × 300 mm i podziałce 0,2 mm wynik powstaje, nie przekracza limitu, a dopasowanie jest zapisane (wcześniej oczekiwał błędu).

## 0.9.1 — 2026-12-05 (poprawki po pierwszej próbie w FreeCAD 26.3)

Zgłoszenie autora z FreeCAD 26.3 (Windows 11): „szlif perłowy” na płaskiej ścianie ok. 20 × 20 mm wychodził jako ziarno, a część ściany była gładka; przycisk „Nałóż wzór” ginął wśród innych.

**Błędy**
- **Połowa ściany gładka**: wzory `perlage` i `pierscienie_zmienne` zwracały stałą dla ujemnej współrzędnej v (wartownik −1 przy numerach wierszy; `max(v, 0)`). Początek układu ściany bywa w jej środku, więc część ściany wychodziła gładka. Poprawione; nowy test sprawdza wszystkie wzory w ćwiartkach ujemnych (na kodzie 0.9.0 pada dla tych dwóch wzorów).
- **Ziarno zamiast wzoru (aliasing)**: wysokość jest liczona w wierzchołkach, a krok siatki był zawsze ≤ podziałka/8. Rowki perlage mają 0,05 podziałki, więc siatka próbkowała je losowo. Teraz każdy wzór ma wymaganą liczbę kroków na podziałkę (`wzory.PROBKI`, 35 wzorów powyżej 8, np. perlage 80, Hilbert 32, cegły 20), wyznaczoną narzędziem `narzedzia/probkowanie_wzorow.py`; ściana bierze najostrzejsze wymaganie spośród wzoru głównego, drugiego i wzorów stref. Dotyczy też brył samodzielnych.
- **Czytelny komunikat zamiast długiego czekania**: przed podziałem siatki szacowana jest liczba trójkątów; gdy wzór przy tej podziałce nie zmieści się w limicie, od razu pada komunikat z podziałką, przy której się zmieści (np. perlage, ściana 40 × 40 mm: „zwiększ podziałkę do około 15,1 mm”).
- **Ostrzeżenie druku** dla wzorów z drobnym szczegółem: gdy rowek jest węższy niż dysza/piksel profilu drukarki, panel podaje minimalną podziałkę (perlage: 16 mm dla dyszy 0,4, 2 mm dla żywicy).
- Podgląd 2D podaje rzeczywisty rozmiar pokazanego pola (drobne wzory są powiększone — dawny podpis „cztery okresy” był dla nich nieprawdziwy).

**Panel**
- „Nałóż wzór na wybrane ściany” (i „Utwórz bryłę”) — pierwszy w wierszu, większy, pogrubiony, zielony (biały tekst, kontrast czytelny w jasnym i ciemnym motywie; wysokość z metryki czcionki, więc skaluje się z DPI). Podpowiedzi, Zestawy, Opcje i Zamknij odsunięte w prawo.

**Narzędzia i dokumentacja**
- `narzedzia/probkowanie_wzorow.py` — analiza aliasingu wszystkich wzorów; katalog wzorów z kolumną minimalnej podziałki (FDM 0,4 / żywica).
- `lupdate -no-obsolete`: napisy usunięte z kodu znikają z plików TS.
- Test `test_silnik.test_wszystkie_wzory`: podziałka wzorów z drobnym szczegółem rośnie proporcjonalnie do ich wymagania, więc siatki mają tyle trójkątów co dawniej i test sprawdza to samo.

## 0.9.0 — 2026-12-05 (wersja rozwojowa; warunki 1.0 RC1 niespełnione — patrz `dokumentacja/OGRANICZENIA_I_ZADANIA.md`)

**Licencja i publikacja**
- Licencja **MIT** dla kodu, ikon i miniatur (`LICENSE`, `package.xml`, nagłówki `SPDX-License-Identifier` we wszystkich plikach źródłowych). `THIRD_PARTY_NOTICES.md`: FreeCAD (LGPL-2.1-or-later), Qt/PySide (LGPL-3.0), numpy (BSD-3-Clause), Python (PSF) — żaden komponent nie jest dołączony. Wprost: modele utworzone w Surface Studio można wykorzystywać bez ograniczeń.
- `package.xml` pod Addon Manager: ikona pakietu, `classname`, opis angielski z informacją o niezależności od projektu FreeCAD; e-mail opiekuna i URL repozytorium do uzupełnienia. Przygotowana (niewysłana) treść zgłoszenia do indeksu: `dokumentacja/WYDANIE.md`.

**Tłumaczenia**
- Interfejs przepisany na angielski tekst źródłowy + mechanizm Qt TS/QM (`translate`, `QT_TRANSLATE_NOOP`, kontekst `App::Property` dla właściwości). 16 języków: polski kompletny (552 napisy), niemiecki 89%, fr/it/es/pt-PT/pt-BR/cs/sk/uk/ru/nl/zh-CN/ja/ko — główny interfejs (45%). Rezerwa: angielski.
- Język FreeCAD domyślnie, ręczny wybór w **Opcje → Język interfejsu**; nowy plik QM wykrywany bez zmian w kodzie.
- Komunikaty błędów z procesu roboczego przekazywane jako szablon + argumenty i tłumaczone w GUI. Opisy 38 wzorów przeniesione z docstringów (zawsze po polsku) do tłumaczonych tekstów.
- Dane niezależne od języka: identyfikatory wzorów, profili i kluczy w dokumentach i zestawach (profile drukarek dostały stałe kody, np. `fdm_04_020`; profil nie był i nie jest zapisywany w dokumencie, więc migracja nie jest potrzebna).

**Integracja parametryczna**
- Wynik policzony ze starszej geometrii bryły (zmiana lub usunięcie bryły w trakcie obliczeń) jest odrzucany; relief zostaje, obliczenie jest powtarzane.
- Kolejka aktualizacji automatycznych — nigdy kilka obliczeń naraz.
- Odczyt FCStd, wklejanie kopii i cofanie nie uruchamiają przeliczeń (`odtwarzany`).
- `zadanie.py`: przygotowanie i zapis reliefu bez GUI (wspólne dla panelu, prób i makr).

**Geometria**
- **Molet dokładny na ścianach płaskich i walcowych istniejących brył** (`molet_sciany.py`): siatka cięta liniami załamań zębów, całkowita liczba zębów na obwodzie, szczelne złącza z sąsiednimi ścianami. Ściana Ø30 × 20 RGE: 61 364 trójkątów (próbkowanie przekroczyłoby limit 400 tys.).
- **Obszary wzoru** (`maski.py`): do 16 stref z różnymi wzorami i wysokościami, maska z obrazu, maska ze szkicu z płynnym przejściem (rozdziela też dwa wzory), gładki pas wokół otworów (elementy montażowe).
- **Podgląd na modelu**: szybki relief tymczasowy w widoku 3D (poza historią cofania).

**Wydajność**
- Podział siatki w numpy (`podzial_np.py`): 4,3–4,6× szybciej niż w czystym Pythonie, z zachowaniem ścieżki bez numpy. Cały relief 140 tys. trójkątów: ok. 6,9 s (0.8) → 2,8–3,7 s.
- Wysokości wzoru liczone równolegle w procesie roboczym od 40 000 punktów (1,95× na 2 rdzeniach), wynik identyczny jak w jednym procesie. GPU i moduły natywne — niezastosowane (uzasadnienie w `OGRANICZENIA_I_ZADANIA.md`).
- Naprawiony błąd: przy remisie wyników zamian przekątnych w jednej partii numpy podział mógł zostawić dziurę w siatce (test regresji).

**Stabilność i bezpieczeństwo**
- Równania obliczane własnym interpreterem drzewa (bez `eval`). Limity rozmiaru i wymiarów obrazów sprawdzane przed dekodowaniem. Zestawy walidowane przy zastosowaniu; uszkodzona biblioteka zestawów odkładana jako `.uszkodzony.json` zamiast blokować zapis; biblioteka z nowszej wersji nie jest nadpisywana.
- Dziennik błędów z limitem 512 KiB i anonimizacją ścieżek domowych i nazwy użytkownika.
- Bandit: 0 zgłoszeń wysokiej i średniej wagi.

**Narzędzia i dokumentacja**
- Raport diagnostyczny (lokalny): wersje, CPU, pamięć, czasy, opóźnienia UI, wyniki prób i benchmarku, ostatnie błędy. `narzedzia/benchmark.py`, `narzedzia/proby_freecad.py` + makro `Proby_SurfaceStudio.FCMacro` (10 prób w prawdziwym FreeCAD — jeszcze nieuruchomione), `narzedzia/uruchom_testy.py`, `narzedzia/tlumaczenia.py`, GitHub Actions (Linux/Windows/macOS × Python 3.11/3.13; nieuruchomione).
- README EN + PL, instrukcje PL/EN, dokumentacja techniczna, DEVELOPERS.md, TLUMACZENIA.md, CONTRIBUTING.md, katalog wzorów (nazwy EN/PL + arkusz miniatur), rendery 9 przykładów, zrzuty panelu (pl/en/de/ja, poza FreeCAD).
- Testy: 146 metod (95 z 0.8.0 zachowanych bez usuwania).

## 0.8.0 — 2026-12-05 (kandydat w drodze do 1.0, nie wydanie stabilne)
- **Relief parametryczny** (`obiekt.py`): relief to `Mesh::FeaturePython` z łączem do bryły źródłowej. Po edycji bryły (np. zmiana wysokości Pad, promienia, kolejności ścian) relief sam oznacza się jako nieaktualny (ikona z wykrzyknikiem, właściwość `Nieaktualny`, `Status`). Polecenie **Aktualizuj relief** (pasek, menu kontekstowe w drzewie) przelicza go w tle z zachowaniem wzoru i parametrów każdej ściany. Opcja `AutoAktualizacja` uruchamia przeliczenie samoczynnie po przeliczeniu dokumentu.
- Odnajdywanie ścian po edycji bryły: nazwa topologiczna FreeCAD (jeśli dostępna), potem dokładny podpis, potem jednoznacznie najbliższa ściana tego samego typu i kierunku (normalna płaszczyzny / oś). Gdy kandydatów jest kilku podobnych albo żaden — odmowa z prośbą o ponowne wskazanie ściany; wzór nie trafia na przypadkową ścianę, a relief pozostaje bez zmian.
- **Bryła ↔ relief**: przełączanie widoczności (właściwość `Aktywny`, polecenie na pasku, menu kontekstowe), operacja cofalna. Dwuklik na reliefie w drzewie otwiera jego ustawienia ze wskazanymi ścianami.
- Migracja: relief z 0.5–0.7 (zwykły `Mesh::Feature`) jest przy pierwszej zmianie zamieniany na parametryczny w tej samej transakcji (etykieta i wpisy ścian zachowane).
- **Nowe rodzaje ścian**: stożkowe, kuliste, toroidalne (np. zaokrąglenia krawędzi) — odwzorowanie analityczne z całkowitą liczbą powtórzeń na obwodzie; dowolne inne (B-spline, obrotowe, wyciągnięte) przez parametry (u, v) FreeCAD przeskalowane średnią metryką ściany (tylko w procesie roboczym, nie w trybie zgodności). Zamknięta ściana bez brzegu (pełna kula, pełny torus) jest dozwolona. Panel podaje rozciągnięcie wzoru, gdy przekracza 15%.
- **Podział siatki**: bisekcja najdłuższej krawędzi + zamiany przekątnych (Delaunay) w obrębie ściany + rzut nowych wierzchołków na rzeczywistą powierzchnię. Na typowej teselacji walca (trójkąty 0,65 × 20 mm) 4,9–5,4× mniej trójkątów niż w 0.7.0, bez drzazg (najkrótsza krawędź 0,08 zamiast 0,005 mm), czas 2,7× krótszy; wierzchołki nie leżą już na cięciwach pod ścianą. Krok podziału osobny dla każdej ściany.
- **Generator brył przywrócony** jako osobne narzędzie paska „Bryła z fakturą”: walec/pokrętło, tuleja, płytka, stożek ścięty, kula; widoczne są tylko wymiary danego kształtu.
- **Zestawy ustawień** (`zestawy.py`, przycisk „Zestawy”): zapis bieżących ustawień pod nazwą, zastosowanie, usuwanie, import (bez nadpisywania — „(import)”) i eksport biblioteki do pliku JSON.
- Faktura z rysunku: zapisywany jest oryginał (plik do 1 MB w base64, nazwa) oraz mapa źródłowa 128 px z ustawieniami obróbki — po ponownym otwarciu można zmienić kontrast bez ponownego wczytania pliku.
- `package.xml`: metadane menedżera dodatków (opis PL/EN, tagi, `freecadmin` 1.0.0, `pythonmin` 3.9); licencja nadal niewybrana (`LicenseRef-Private`, plik LICENSE z wyjaśnieniem).
- Testy: 95 metod (było 48): `test_obiekt.py` (19), `test_powierzchnie.py` (14), `test_zestawy.py` (6), nowe testy panelu (relief parametryczny, aktualizacja, automatyczna aktualizacja, odmowa przy niejednoznaczności, migracja, edycja z drzewa, generator brył, zestawy, oryginał mapy).

## 0.7.0 — 2026-12-05
- Przełącznik „Podpowiedzi”: dymki przy każdym ustawieniu wyjaśniające jego wpływ na wynik i typowe wartości (`pomoc.py`), także opisy zastosowań wzorów w galerii. Stan zapamiętywany między sesjami.
- 34 nowe wzory (razem 100) w nowych kategoriach: Skóry i natura (wąż, krokodyl, skóra bydlęca, struś, jaszczurka, trawa, unerwienie liścia, liście, kamień porowaty), Mur i bruk (cegła: wiązanie wozówkowe, polskie, angielskie, krzyżowe, układ stosowy; kostka granitowa, płyty chodnikowe, kamień łamany, tynk „baranek”, deski, dachówka karpiówka), Bieżniki i chwyty (kierunkowy „V”, terenowy, zimowy z lamelkami, kostkowy, blacha ryflowana), Tkaniny (dżins 3/1, dzianina, pikowanie, sztruks, plecionka), Wykończenia metalu (aluminium szczotkowane, perlage, ślady frezu kulistego, piaskowanie). Każdy okresowy na obwodzie ściany walcowej.
- Faktura z rysunku: odwrócenie, krzywa jasności, wygładzanie, pełny zakres wysokości; kafel zachowuje proporcje obrazu (wcześniej rysunek był rozciągany do kwadratu).
- Testy: 48 (w tym 100 wzorów × 5 brył × 2 kierunki w silniku; nowe wzory sprawdzone na ścianie płaskiej i walcowej z kontrolą samoprzecięć).

## 0.6.0 — 2026-12-05
- Przebudowa pod moletowanie i faktury ścian istniejących brył. Generowanie samodzielnych brył usunięte z interfejsu (silnik i jego testy zostają na później — pokrętła, uchwyty).
- Wskazywanie ścian kliknięciem w widoku 3D przez sam panel (nasłuch myszy i trafienia pod kursorem), niezależnie od zaznaczania FreeCAD. Kliknięcie w relief wybiera najbliższą ścianę ukrytej bryły źródłowej. Naprawa: w 0.5.0 po pierwszym reliefie nie dało się wybrać kolejnej ściany (FreeCAD nie podawał punktu kliknięcia dla siatki).
- Kliknięcie zastępuje wybór, Ctrl+kliknięcie dodaje lub usuwa ścianę; lista wybranych ścian widoczna w panelu.
- Sekcja „Ściany”: Wskazuj ściany, Wyczyść wybór, Wczytaj ustawienia, Usuń relief, Eksport STL/3MF — przyciski z ikonami i podpisami. Główny przycisk: „Nałóż wzór na wybrane ściany”.
- Pasek narzędzi z podpisami pod ikonami: Moletuj ściany, Ustawienia ściany, Usuń relief, Eksport STL/3MF.
- Testy: 46; test panelu przepisany na przepływ ścian z atrapą widoku 3D.

## 0.5.0 — 2026-12-05
- Relief na zaznaczonej ścianie jest trybem domyślnym i pierwszą opcją.
- Wiele ścian na jednym reliefie bryły: każda ściana ma własny wzór i parametry; kolejne „Generuj” dołącza ściany do reliefu tej bryły (cofalnie, bez nakładających się kopii). Zaznaczanie kilku ścian naraz (Ctrl).
- Ścianę można wskazać kliknięciem w istniejący relief: punkt kliknięcia wybiera najbliższą ścianę bryły źródłowej (wcześniej po pierwszym reliefie nie dało się zaznaczyć kolejnej ściany). Bryła źródłowa domyślnie ukrywana.
- „Wczytaj ustawienia” działa dla klikniętej ściany z reliefem; „Usuń relief z zaznaczonych ścian” przelicza pozostałe ściany albo usuwa relief.
- Kategorie wzorów, obiekt docelowy i kierunek wybierane przyciskami z ikonami zamiast list rozwijanych.
- Pasek narzędzi: Relief na ścianie, Molet na walcu, Bryła z teksturą, Wczytaj ustawienia ściany, Usuń relief ze ściany, Eksport reliefu (STL/3MF) oraz dotychczasowy Generator.
- Silnik ścian: regiony z niezależnym odwzorowaniem wzoru, relief wygasa na granicach między ścianami. Zapis w obiekcie: `ScianyJSON` (reliefy z 0.4 są odczytywane).
- Testy: 44 (w tym pełny przepływ wielu ścian w panelu i proces roboczy z dwiema ścianami o różnych wzorach).

## 0.4.3 — 2026-12-05
- Naprawa: relief zaznaczonej ściany w FreeCAD 26.3 kończył się błędem „name 'math' is not defined”. Przyczyna: `import FreeCAD` w procesie obliczeniowym czyści przestrzeń `__main__`, a silnik był uruchamiany jako `__main__`. Silnik jest teraz importowany jako moduł. Test regresji `test_worker_freecad.py` z atrapą FreeCAD odtwarzającą to zachowanie (na 0.4.2 zawodzi, na 0.4.3 przechodzi).

## 0.4.2 — 2026-12-05
- Błąd procesu obliczeniowego: okno z pełnym tekstem i przyciskiem kopiowania, zapis do `SurfaceStudio-bledy.log` w katalogu użytkownika FreeCAD (Widok raportu w FreeCAD 26.3 pozostawał pusty).
- Ładowanie FreeCAD w procesie obliczeniowym: opisany każdy wyjątek, nie tylko ImportError.

## 0.4.1 — 2026-12-05
- Diagnostyka: proces obliczeniowy wypisuje pełny ślad błędu; panel pokazuje ostatni wiersz, a całość zapisuje w Widoku raportu. Powód: błąd „name 'math' is not defined” przy reliefie ściany w FreeCAD 26.3 (nieodtwarzalny poza FreeCAD).

## 0.4.0 — 2026-12-04
- Moletowanie dokładne (`moletowanie.py`): siatka wyrównana do krawędzi zębów dla walca, tulei i płytki; typy RAA, RBL, RBR, RGE, RGV, RKE, RKV, zapadkowe i piramidy kierunkowe; kąt zęba, kąt pochylenia, asymetria, ścięty wierzchołek, wybieg z fazą, strefa; całkowita liczba zębów; opis wyniku (liczba zębów, rzeczywista podziałka, głębokość).
- Pochylenie (podcięcie) dla wszystkich generatorów i ścian istniejących brył; kontrola orientacji liczona względem kierunku przemieszczenia.
- Globalna kontrola samoprzecięć (`walidacja.py`): siatka przestrzenna, test Möllera z przypadkiem współpłaszczyznowym; numpy (jeśli dostępne) tylko jako filtr kandydatów.
- Protokół procesu roboczego: wiersze JSON z postępem na stdout, wynik w ostatnim wierszu (zmiana względem 0.3 — test 3MF/worker dostosowany).
- Panel: rzeczywisty postęp, limit czasu, pomiar przerw pętli Qt i czasów etapów (Raport + `SurfaceStudio-pomiary.jsonl`), parametry moletu i podcięcia, profil drukarki z ostrzeżeniami (`drukowalnosc.py`), wczytanie i zastąpienie wyniku z podpisem ściany, wersja zapisana w obiekcie.
- 8 nowych wzorów w kategorii „Tylko druk 3D”; katalog 66 pozycji, miniatury odtworzone.
- Dno płytek „zamkiem” (`domkniecia.py`) zamiast wachlarza; wspólna kontrola topologii dla wszystkich generatorów.
- Usunięte podwójne liczenie reliefu w pierścieniu walca.
- Testy: 40 metod (było 16), w tym test panelu PySide6 offscreen z atrapami FreeCAD.

## 0.3.0 — 2026-12-04
- Jedna strefa reliefu wzdłuż długości: zakres procentowy, wygaszenie granic, walidacja i podgląd.
- Wspólny silnik maski dla pięciu geometrii oraz istniejącej ściany płaskiej/walcowej.
- Domyślne ustawienia zachowują geometrię 0.2.0. Cztery nowe testy; pełna regresja 16/16.
- Pakiet przekazania projektu z wymaganiami, planem odbioru i ograniczeniami.

## 0.2.0 — 2026-12-04
- 49 pozycji wzorów, kategorie, wyszukiwanie, miniatury i podgląd w osobnym procesie.
- Równania, rastrowe mapy wysokości, drugi wzór, gradient, ziarno, skos.
- Stożek ścięty i kula, relief jednej płaskiej/walcowej ściany istniejącej bryły.
- Spójny podział krawędzi, kontrola topologii i orientacji, STL oraz 3MF Core.
- Domyślna triangulacja BREP w osobnym procesie; jawny tryb zgodności.
- Instalator makro z kopią poprzedniej wersji.

## 0.1.0 — 2026-12-04
- Pierwszy generator siatki, 13 wzorów, płytki, walce i tuleje.
- Panel FreeCAD, osobny proces obliczeniowy, anulowanie, testy topologii.
