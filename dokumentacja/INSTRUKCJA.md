# Surface Studio 1.0 — instrukcja użytkownika

Surface Studio to niezależny dodatek społecznościowy do FreeCAD (nie jest produktem zespołu FreeCAD). Licencja MIT, bez gwarancji; modele, które utworzysz, możesz wykorzystywać bez ograniczeń. Wszystkie operacje na dokumencie można cofnąć (Ctrl+Z). Bryła źródłowa nie jest zmieniana — relief jest osobnym obiektem siatkowym.

Spis: [Możliwości](#możliwości) · [Instalacja](#instalacja-aktualizacja-odinstalowanie) · [Szybki start](#szybki-start) · [Teksturowanie ścian](#teksturowanie-ścian) · [Obszary wzoru](#obszary-wzoru-strefy-maski-otwory) · [Dalsza edycja](#dalsza-edycja-bryły-i-aktualizacja-reliefu) · [Generator brył](#generator-brył) · [Katalog wzorów](#katalog-wzorów) · [Własne struktury](#własne-struktury-rysunek-równanie-zestawy) · [Druk](#wskazówki-do-druku-3d) · [Eksport](#eksport) · [Język i opcje](#język-i-opcje) · [Ograniczenia](#ograniczenia) · [Problemy](#gdy-coś-nie-działa) · [Zgłaszanie błędów](#zgłaszanie-błędów) · [Tłumaczenia](#nowe-tłumaczenia) · [Dla programistów](#dla-programistów)

## Możliwości

- Wzór na wskazanych ścianach bryły jako zamknięta siatka do druku; kilka ścian jednej bryły, każda z własnym wzorem, w jednym reliefie.
- Molet dokładny na ścianach płaskich i walcowych istniejących brył (siatka wyrównana do krawędzi zębów, całkowita liczba zębów na obwodzie).
- Ściany płaskie, walcowe, stożkowe, kuliste, toroidalne; ściany B-spline i obrotowe — eksperymentalnie.
- 100 wzorów w 12 kategoriach, własny rysunek i równanie, mieszanie dwóch wzorów.
- Strefy, maski z obrazu i szkicu, gładki pas wokół otworów.
- Relief parametryczny: aktualizacja po zmianie bryły z zachowaniem wzorów, bezpieczna odmowa przy niejednoznaczności.
- Obliczenia w osobnym procesie — FreeCAD nie zawiesza się, a anulowanie nie zmienia dokumentu.
- Szybki podgląd na modelu, kontrola szczelności i samoprzecięć, ostrzeżenia dla profili drukarek, eksport STL i 3MF.

## Instalacja, aktualizacja, odinstalowanie

Wymagany FreeCAD 1.0 lub nowszy (używany na FreeCAD 26.3, Windows 11). Dodatek nie instaluje żadnych pakietów Pythona i nie łączy się z Internetem.

Gdy Surface Studio znajdzie się w indeksie dodatków FreeCAD, najprościej zainstalować go przez *Przybory → Menedżer dodatków* (tam też aktualizacja i odinstalowanie). Bez menedżera:

1. Zamknij FreeCAD. Rozpakuj `SurfaceStudio_1.0.0.zip`.
2. W konsoli Pythona FreeCAD (Widok → Panele → Konsola Pythona) wpisz `import os; os.startfile(App.getUserAppDataDir())` — otworzy się katalog użytkownika. Wejdź do `Mod` (utwórz, jeśli nie istnieje).
3. Starszy folder `SurfaceStudio` przenieś poza `Mod`, potem skopiuj tam nowy folder `SurfaceStudio` (ta sama zawartość, którą instaluje menedżer dodatków).
4. Uruchom FreeCAD i wybierz środowisko pracy **Surface Studio**.

Instalacja makrem: Makro → Makra… → wskaż `Zainstaluj_SurfaceStudio.FCMacro` → Wykonaj, wybierz plik ZIP (paczkę wydania albo „Download ZIP” z GitHuba). Makro zostawia kopię poprzedniej wersji w `SurfaceStudio-kopie` i prosi o ponowne uruchomienie FreeCAD.

Aktualizacja wygląda tak samo. Relief utworzony wcześniejszą wersją (od 0.5) jest odczytywany i aktualizowany bez utraty ustawień ścian (migrację sprawdzono na atrapach FreeCAD — próba B24).

Odinstalowanie: usuń `Mod/SurfaceStudio`. Pliki użytkownika w katalogu FreeCAD — `SurfaceStudio-zestawy.json` (zestawy), `SurfaceStudio-pomiary.jsonl` (czasy), `SurfaceStudio-bledy.log` (błędy), `SurfaceStudio-diagnostyka-*.json/.txt` (raporty), `SurfaceStudio-proby.json` (próby) — usuń ręcznie, jeśli nie są potrzebne.

## Szybki start

1. Otwórz dokument z bryłą (np. Pad w Part Design) i kliknij **Moletuj ściany**.
2. Kliknij ścianę w widoku 3D. Ctrl+kliknięcie dodaje lub odejmuje kolejną ścianę tej samej bryły.
3. Wybierz kategorię (ikony) i wzór z galerii, ustaw **Podziałkę** i **Wysokość reliefu / głębokość zęba**.
4. Opcjonalnie **Podgląd na modelu** — rzadsza siatka, obiekt tymczasowy, znika po nałożeniu wzoru.
5. **Nałóż wzór na wybrane ściany** — zielony przycisk na dole po lewej. Postęp widać na pasku; **Anuluj** przerywa bez zmiany dokumentu.
6. **Eksport STL/3MF** zapisuje relief do pliku dla slicera.

## Pasek narzędzi

| Polecenie | Do czego służy |
|---|---|
| Moletuj ściany | Panel w trybie ścian; kliknięcia w widoku 3D wybierają ściany. |
| Ustawienia ściany | Wczytuje wzór i parametry wybranej ściany z reliefem. |
| Usuń relief | Zdejmuje relief z wybranych ścian (pozostałe są przeliczane). |
| Aktualizuj relief | Przelicza zaznaczony relief albo wszystkie nieaktualne. |
| Bryła ↔ relief | Pokazuje bryłę źródłową do edycji albo z powrotem relief. |
| Bryła z fakturą | Panel w trybie samodzielnej bryły. |
| Eksport STL/3MF | Zapisuje relief do pliku do druku. |

## Teksturowanie ścian

**Wskazywanie ścian.** Przycisk **Wskazuj ściany** jest włączony po otwarciu panelu. Kliknięcie w gotowy relief wybiera ścianę bryły pod nim. **Wyczyść wybór** odznacza wszystkie ściany.

**Parametry podstawowe.**

- **Podziałka** — rozmiar jednego powtórzenia wzoru. Na walcu, stożku, kuli i torusie program dobiera całkowitą liczbę powtórzeń na obwodzie, więc rzeczywista podziałka może się nieznacznie różnić (panel ją podaje). Podpis podglądu 2D podaje rzeczywisty rozmiar pokazanego pola — drobne wzory są w nim powiększone.
- **Wzory z drobnym szczegółem** (szlif perłowy, krzywa Hilberta, cegły i bruk z fugą, piaskowanie, tynk, skóry…) potrzebują gęstszej siatki: program sam zagęszcza ją do szczegółu wzoru. Dopóki nie zmienisz podziałki ręcznie, panel dobiera ją do wzoru i profilu drukarki tak, by rowki nie były węższe niż dysza (np. szlif perłowy: 16 mm dla dyszy 0,4 mm, 2 mm dla żywicy) — po ręcznej zmianie podziałka zostaje Twoja. Gdy przy wpisanej podziałce siatka nie zmieściłaby się w limicie 400 tys. trójkątów, program nie przerywa pracy: powiększa wzór (albo, przy ręcznie zmniejszonym kroku, zgrubia siatkę) tylko na tyle, ile trzeba, i podaje w komunikacie, co zmienił — zapisane ustawienia zostają bez zmian. Minimalne podziałki wszystkich takich wzorów: [KATALOG_WZOROW.md](KATALOG_WZOROW.md).
- **Wysokość reliefu / głębokość zęba** — wysokość wzoru nad ścianą (dla moletu: głębokość rowka).
- **Relief: Wypukły / Wgłębny** — wgłębny wymaga wpisania **dopuszczalnego wgłębienia**, bo program nie zna grubości ścianki.
- **Wygaszenie / wybieg na brzegu** — szerokość pasa przy krawędziach ściany, w którym wzór płynnie zanika. Dla moletu wygaszenie równe głębokości daje fazę 45°.
- **Maksymalny krok siatki** — mniejszy krok to wierniejszy wzór, ale więcej trójkątów i dłuższe obliczenia.
- **Dodatkowy skos**, **Pochylenie (podcięcie)**, **Ziarno losowości** — skos wzoru, przewieszenie zębów (tylko druk 3D), odmiana wzorów losowych.
- **Początek / Koniec / Wygaszenie strefy** — jeden pas wzdłuż ściany (na walcu — wzdłuż osi), w którym leży wzór; do kilku obszarów służą *Strefy* opisane niżej.

Każde pole ma dymek z opisem wpływu na wynik (przycisk **Podpowiedzi** włącza i wyłącza dymki).

**Molet dokładny.** Opcja **Molet dokładny na ścianie płaskiej i walcowej** (domyślnie włączona) buduje siatkę, której krawędzie leżą na krawędziach zębów: profil jest ostry, a liczba trójkątów kilkukrotnie mniejsza niż przy zwykłym próbkowaniu. Działa dla wzorów z kategorii *Moletowanie dokładne* na ścianach płaskich i walcowych, gdy ściana nie ma drugiego wzoru, maski ani stref. W pozostałych przypadkach molet jest liczony zwykłą metodą (próbkowanie wysokości), bez komunikatu o błędzie.

**Parametry zęba moletu**: kąt zęba (domyślnie 90°), kąt pochylenia rowków (30°), asymetria zęba („domyślna dla typu”). Głębokość mniejsza od teoretycznej daje ścięty wierzchołek. **Pochylenie (podcięcie)** przesuwa wierzchołki stycznie — zęby przewieszają się jak haczyki; odwzorowanie jest różnowartościowe, więc nie tworzy samoprzecięć.

**Ściany niepłaskie.** Na stożku, kuli i torusie wzór zmienia skalę razem z promieniem — panel podaje współczynnik, gdy przekracza 15%. Na kuli wzór zagęszcza się ku biegunom: obejmij biegun większym wygaszeniem albo wybierz wzór drobny. Ściany B-spline i obrotowe wymagają procesu z bibliotekami FreeCAD (nie działają w trybie zgodności) i nie były jeszcze sprawdzone w prawdziwym FreeCAD — traktuj je jako eksperymentalne.

**Kolejne ściany.** Wskaż inne ściany, wybierz inny wzór i nałóż ponownie — przy zaznaczonym **Dołączaj ściany do reliefu tej bryły** trafiają do tego samego reliefu. Wcześniejsze ściany zachowują swoje ustawienia.

## Obszary wzoru (strefy, maski, otwory)

Sekcja **Obszary wzoru** w panelu.

- **Gładki pas wokół otworów** (mm) — wokół otworów i wycięć ściany (pętle brzegu krótsze niż połowa najdłuższej) zostaje gładki pas o tej szerokości; dalej wzór narasta na szerokości wygaszenia. Przydatne przy elementach montażowych (śruby, kołki, podkładki).
- **Strefy na ścianie** — **Dodaj strefę** dodaje wiersz: zakresy *U od–do %* (wzdłuż obwodu lub pierwszego kierunku ściany), *V od–do %* (wzdłuż osi lub drugiego kierunku), wzór (*(główny)* = wzór wybrany w galerii) i wysokość. Do 16 stref; poza strefami ściana jest gładka; na nakładaniu się stref wygrywa wyższy relief. Brzeg strefy jest wygładzony.
- **Maska wzoru — Z obrazu…** — jasność obrazu rozciągniętego na całą ścianę: białe = wzór, czarne = gładko (odwracalne). Obraz jest zmniejszany do 128 px.
- **Maska wzoru — Ze szkicu** — zaznacz w drzewie szkic z zamkniętym konturem, kliknij **Ze szkicu**. Wzór powstaje wewnątrz konturów (kontur w konturze = wycięcie), rzutowanych wzdłuż normalnej szkicu na ścianę. **Szerokość przejścia maski** ustala płynne przejście na brzegu konturu, **Odwróć maskę** zamienia wnętrze z zewnętrzem.
- Maska i **Drugi wzór** razem: maska rozdziela dwa wzory (pierwszy wewnątrz, drugi na zewnątrz) z płynnym przejściem.

Maska ze szkicu jest zapamiętywana w ustawieniach ściany jako kontur — późniejsza zmiana szkicu wymaga ponownego kliknięcia **Ze szkicu** i nałożenia wzoru.

## Dalsza edycja bryły i aktualizacja reliefu

1. Zaznacz relief w drzewie i kliknij **Bryła ↔ relief** (albo prawy przycisk na reliefie → *Pokaż bryłę źródłową*). Widoczna jest bryła, relief jest ukryty.
2. Edytuj bryłę jak zwykle (szkic, Pad, zaokrąglenia…). Po przeliczeniu dokumentu relief dostaje ikonę ostrzeżenia, właściwość *Nieaktualny* = prawda, a *Status* opisuje przyczynę.
3. **Aktualizuj relief** (pasek albo menu kontekstowe). Wzór i parametry każdej ściany zostają zachowane; numery ścian (Face1, Face2…) mogą się zmienić — program odnajduje ściany po geometrii (nazwa toponamingu FreeCAD, gdy jest dostępna, dokładny podpis, a potem jedyna najbliższa ściana tego samego rodzaju i kierunku).
4. Gdy ściany nie da się jednoznacznie odnaleźć (zniknęła albo powstały dwie podobne), relief **nie jest zmieniany** i program prosi o ponowne wskazanie ściany.

Bezpieczeństwo aktualizacji: jeżeli w czasie obliczeń bryła znów się zmieni, wynik policzony ze starszej geometrii jest odrzucany, a obliczenie wykonywane ponownie. Przy włączonej właściwości *AutoAktualizacja* kolejne zmiany czekają w kolejce — nie startuje kilka obliczeń naraz. Usunięcie bryły źródłowej, zamknięcie dokumentu lub FreeCAD w trakcie obliczeń przerywa proces bez zmiany innych dokumentów.

Relief zapisuje się w pliku FCStd razem z ustawieniami. Kopia reliefu (Kopiuj/Wklej) zachowuje ustawienia; aktualizacja kopii działa, dopóki istnieje bryła źródłowa. Dwuklik reliefu otwiera panel z jego ścianami.

## Generator brył

**Bryła z fakturą**: wybierz kształt (walec/pokrętło, tuleja, płytka, stożek ścięty, kula), wymiary (widoczne są tylko używane przez kształt), wzór, **Utwórz bryłę**. Na walcu, tulei i płytce molet bez drugiego wzoru ma siatkę wyrównaną do zębów. Powrót do ścian: **Moletuj ściany**.

## Katalog wzorów

100 wzorów w 12 kategoriach z miniaturami i opisami: [KATALOG_WZOROW.md](KATALOG_WZOROW.md). Pole **Szukaj wzoru…** filtruje po nazwie w bieżącym języku. Identyfikatory wzorów (np. `molet_rge`, `romby`) są zapisywane w dokumencie i nie zależą od języka — dokument otwarty z innym językiem interfejsu daje ten sam wynik.

## Własne struktury (rysunek, równanie, zestawy)

**Faktura z rysunku**: **Wczytaj rysunek PNG / JPG / SVG…** (do 10 MB). Jasność = wysokość; obraz zmniejszany do 128 px z zachowaniem proporcji. Odwrócenie, krzywa jasności i wygładzanie działają na kopii — oryginał (plik do 1 MB) i mapa źródłowa są zapisywane z reliefem.

**Równanie (u, v)**: wyrażenie w podziałkach o wartości 0–1, np. `0.5+0.5*sin(tau*u)*cos(tau*v)`. Dozwolone: liczby, `u`, `v`, `pi`, `tau`, działania `+ - * / %` oraz funkcje `sin cos tan tanh sqrt exp log abs floor ceil min max`; potęgi zapisuj jako iloczyny (`u*u`). Najwyżej 300 znaków. Równanie oblicza własny interpreter (bez `eval`), więc nie wykona żadnego kodu — także z zestawu zaimportowanego od innej osoby.

**Zestawy**: przycisk **Zestawy** — zapisz bieżące ustawienia, zastosuj (kliknięcie), usuń, importuj, eksportuj bibliotekę. Biblioteka: `SurfaceStudio-zestawy.json`. Import nie nadpisuje zestawów o tej samej nazwie (dopisuje „(import)”); zestaw jest sprawdzany przy zastosowaniu tą samą walidacją co ustawienia panelu. Gdy plik biblioteki jest uszkodzony, zapisanie nowego zestawu przenosi go do `SurfaceStudio-zestawy.uszkodzony.json` (do ręcznego odzyskania) i zakłada nową bibliotekę.

## Wskazówki do druku 3D

- Wybierz **Profil drukarki** — ostrzeżenia: relief niższy niż warstwa, podziałka za mała dla dyszy, ząb węższy niż dysza, cienka ścianka pod rowkami, nawis podcięcia. Ostrzeżenia nie zmieniają geometrii; progi to wartości startowe do sprawdzenia wydrukiem próbki.
- FDM 0,4 mm: podziałka moletu co najmniej ok. 1 mm, wysokość reliefu co najmniej dwie warstwy.
- Drukuj walce z moletem pionowo; płytki z fakturą — fakturą do góry.
- Podcięcia (pochylenie, wzory z kategorii *Tylko druk 3D*) drukuj bez podpór dopiero po próbce: zależą od drukarki i materiału.
- **Globalna kontrola samoprzecięć** (domyślnie włączona) odrzuca wynik z przecięciami, zanim trafi do dokumentu.

## Eksport

**Eksport STL/3MF**: STL binarny i 3MF (Core) w milimetrach. Relief obejmuje całą bryłę — eksportuj relief, nie bryłę źródłową. Relief to siatka (Mesh); dodatek nie zamienia jej na BREP. Jeżeli potrzebujesz bryły BREP, użyj narzędzi FreeCAD (Part → Utwórz kształt z siatki) świadomie — dla dużych siatek jest to bardzo wolne.

## Język i opcje

**Opcje → Język interfejsu**: *Jak w FreeCAD* (domyślnie) albo wybrany język; zmiana obowiązuje po ponownym uruchomieniu FreeCAD. Brakujące tłumaczenia są wyświetlane po angielsku. **Przywróć ustawienia domyślne** zeruje ustawienia panelu (nie usuwa zestawów ani reliefów). **Raport diagnostyczny…** zapisuje lokalny raport (wersje, procesor, pamięć, czasy, ostatnie błędy).

## Ograniczenia

- Sprawdzony w użyciu na FreeCAD 26.3 i Windows 11; inne wersje FreeCAD (od 1.0), Linux i macOS — niesprawdzone. Lista prób: [PROBY_W_FREECAD.md](PROBY_W_FREECAD.md).
- Wzory z drobnym szczegółem wymagają dużej podziałki (kolumna w katalogu wzorów).
- Relief jest siatką, nie bryłą BREP; nie można na nim wykonywać operacji Part Design.
- Molet dokładny: tylko ściany płaskie i walcowe bez masek, stref i drugiego wzoru.
- Ściany B-spline i obrotowe — eksperymentalnie.
- Tłumaczenia poza polskim, angielskim i niemieckim obejmują główny interfejs; dłuższe podpowiedzi są po angielsku.
- Pełna lista: [OGRANICZENIA_I_ZADANIA.md](OGRANICZENIA_I_ZADANIA.md).

## Gdy coś nie działa

- **Błąd procesu obliczeniowego**: okno z pełnym tekstem (przycisk **Kopiuj do schowka**) i wpis w `SurfaceStudio-bledy.log` (rozmiar ograniczony, ścieżki domowe zanonimizowane).
- **„Nie można załadować bibliotek FreeCAD w procesie obliczeniowym”**: **Wybierz interpreter Python…** i wskaż Pythona dostarczonego z FreeCAD (`…\FreeCAD 26.3\bin\python.exe`).
- **„Aby nie przekroczyć 400 000 trójkątów, ustawienia zostały dopasowane…”**: to nie błąd — wynik powstał z większą podziałką lub rzadszą siatką na wymienionych ścianach. Dokładne wartości uzyskasz na mniejszym obszarze albo dzieląc wzór na mniej ścian.
- **Wzór wygląda inaczej niż w podglądzie 2D**: sprawdź podpis podglądu (rozmiar pokazanego pola) i ostrzeżenia profilu drukarki — przy zbyt małej podziałce szczegół wzoru jest drobniejszy, niż da się wydrukować.
- **Przekroczony limit czasu**: zwiększ **Limit czasu obliczeń** albo zmniejsz liczbę trójkątów.
- **Brak pamięci** w procesie obliczeniowym kończy tylko ten proces; dokument zostaje bez zmian.
- **Relief nie aktualizuje się**: sprawdź *Status* w edytorze właściwości; przy niejednoznaczności wskaż ścianę ponownie.

## Zgłaszanie błędów

Do zgłoszenia dołącz: wersję Surface Studio i FreeCAD, opis kroków, raport z **Opcje → Raport diagnostyczny…** (plik lokalny — przejrzyj go przed wysłaniem), w miarę możliwości mały plik FCStd. Szczegóły: [CONTRIBUTING.md](../CONTRIBUTING.md). Dodatek niczego nie wysyła samodzielnie.

## Nowe tłumaczenia

Zob. [TLUMACZENIA.md](TLUMACZENIA.md) — nowy język dodaje się plikiem `.ts`/`.qm`, bez zmian w kodzie.

## Dla programistów

[TECHNICZNA.md](TECHNICZNA.md) (architektura, proces obliczeniowy, algorytmy, testy) i [DEVELOPERS.md](DEVELOPERS.md) (skrót po angielsku).
