# Surface Studio 1.0 — dokumentacja techniczna

Dla osoby, która przejmuje rozwój bez dostępu do wcześniejszych rozmów. Zasady pracy: `AGENTS.md`. Skrót po angielsku: `DEVELOPERS.md`.

## Układ plików

```
SurfaceStudio/   ← katalog główny repozytorium = dodatek (menedżer dodatków klonuje go do Mod/SurfaceStudio)
  package.xml, LICENSE, README*.md, CHANGELOG.md, THIRD_PARTY_NOTICES.md, CONTRIBUTING.md, AGENTS.md
  freecad/SurfaceStudio/            przestrzeń nazw freecad.SurfaceStudio — jedyna część potrzebna w działaniu
    init_gui.py        środowisko pracy, tłumaczenia (jezyki.zainstaluj), polecenia z surface_panel.POLECENIA
    surface_panel.py   panel Qt (niemodalny), wskazywanie ścian, QProcess, podgląd, opcje, polecenia paska
    obiekt.py          relief parametryczny: proxy Relief, widok WidokReliefu, odnajdywanie ścian
    zadanie.py         przygotowanie zadania i zapis wyniku bez GUI (wspólne dla panelu, prób i makr)
    komunikaty.py      Blad / Komunikat: szablon angielski + argumenty, tłumaczone dopiero w GUI
    jezyki.py          wybór języka, QTranslator, translate(), tekst_bledu(), tekst_procesu()
    zestawy.py         biblioteka zestawów ustawień (JSON), bez Qt i FreeCAD
    pomoc.py           teksty dymków i opisy wzorów (angielskie, QT_TRANSLATE_NOOP)
    diagnostyka.py     raport lokalny, dziennik błędów z limitem i anonimizacją
    silnik.py          proces roboczy: parametry → STL (+3MF); generatory brył samodzielnych
    siatka.py          relief na ścianach istniejącej bryły (regiony, odwzorowania, podział, wysokości)
    podzial_np.py      podział siatki w numpy (bisekcja, domknięcie, zamiany Delaunaya)
    molet_sciany.py    molet dokładny na płaskiej i walcowej ścianie istniejącej bryły
    maski.py           strefy, maska z obrazu i szkicu, gładki pas wokół otworów, odległości
    rownolegle.py      ocena wysokości w kilku procesach (tylko proces roboczy)
    geometria_cad.py   BREP → teselacja i opis powierzchni (tylko w procesie z FreeCAD)
    moletowanie.py     molet dokładny brył samodzielnych (rodziny załamań, podział komórki)
    wzory.py, wzory_dodatkowe.py   funkcje wysokości 100 wzorów, katalog, interpreter równań
    walidacja.py       topologia, samoprzecięcia (numpy jako filtr kandydatów)
    drukowalnosc.py    ostrzeżenia dla profili drukarek
    domkniecia.py, postep.py, eksport.py (3MF), podglad.py, generuj_miniatury.py
    narzedzia/         benchmark.py, proby_freecad.py (próby w prawdziwym FreeCAD)
    resources/translations/   SurfaceStudio.ts (szablon) + SurfaceStudio_<kod>.ts/.qm
    ikony/, miniatury/ (100 PNG), ikona.svg
  Zainstaluj_SurfaceStudio.FCMacro  instalacja z ZIP (paczka wydania lub „Download ZIP” z GitHuba; kopia poprzedniej wersji)
  Proby_SurfaceStudio.FCMacro       uruchamia freecad/SurfaceStudio/narzedzia/proby_freecad.py w FreeCAD
  tests/                            unittest; bez FreeCAD (atrapy)
  narzedzia/                        uruchom_testy.py, tlumaczenia.py, probkowanie_wzorow.py, dane_publikacji.py
  dokumentacja/                     instrukcje, ta dokumentacja, wyniki, obrazy, skrypty obrazów
  .github/workflows/testy.yml       CI: Linux/Windows/macOS × Python 3.11/3.13
```

Do 0.9.2 dodatek leżał w podkatalogu `SurfaceStudio/` projektu; od 1.0 katalog główny jest dodatkiem, bo menedżer dodatków wymaga `package.xml` w korzeniu repozytorium. Paczka `SurfaceStudio_1.0.0.zip` zawiera ten sam katalog pod nazwą `SurfaceStudio/`, więc ręczne skopiowanie do `Mod` daje to samo co menedżer dodatków.

## Przepływ obliczeń

1. GUI (szybko): odczyt ustawień, walidacja `silnik.parametry`, `zadanie.przygotuj_sciane` — zapis bryły do BREP (`Shape.exportBrep`) i `parametry.json` w katalogu tymczasowym. Zapamiętywany jest podpis bryły z chwili startu.
2. `QProcess`: `python silnik.py parametry.json wynik.stl`. Interpreter: Python dostarczony z FreeCAD (proces importuje `FreeCAD`/`Part` do teselacji). Silnik jest importowany jako moduł, bo `import FreeCAD` czyści przestrzeń `__main__`. Modyfikacja `sys.path` i `os.add_dll_directory` odbywa się wyłącznie w tym osobnym procesie.
3. Proces: `geometria_cad.z_brep` → teselacja wszystkich ścian (wspólne wierzchołki krawędzi) i opis wybranych ścian → `siatka.generuj` → STL; opcjonalnie kontrola samoprzecięć i 3MF.
4. stdout: wiersze JSON `{"etap": ..., "postep": 0..1}` (etap to angielski klucz tłumaczony w GUI), ostatni wiersz — wynik `{"trojkaty": n, ...}`. Błąd: kod 1, ślad na stderr, **ostatni wiersz stderr = JSON `{"szablon", "argumenty"}`** — panel tłumaczy go na język interfejsu (`jezyki.tekst_procesu`).
5. GUI: `powod_odrzucenia` — jeśli bryła została usunięta albo jej podpis różni się od podpisu ze startu, wynik jest odrzucany (relief zostaje), a obliczenie planowane ponownie (`zaplanuj_ponownie`). Inaczej `Mesh.Mesh(wynik.stl)`, jedna transakcja dokumentu, `zadanie.zapisz_wlasciwosci`.
6. Kolejka: aktualizacja automatyczna w trakcie innego obliczenia trafia do `oczekujace`; `uruchom_oczekujace` startuje po zakończeniu bieżącego (nigdy dwa procesy naraz z jednego panelu).

Tryb zgodności (pole w panelu) robi krok 3 w GUI i przekazuje siatkę w JSON — blokuje GUI i nie obsługuje ścian dowolnych.

Podgląd na modelu: ten sam proces z rzadszą siatką, bez kontroli samoprzecięć i 3MF; wynik to obiekt `SurfaceStudioPodglad` dodawany poza transakcją (nie zaśmieca historii cofania) i usuwany przy nałożeniu wzoru, zamknięciu panelu lub kolejnym podglądzie.

## Obiekt reliefu (`obiekt.py`)

`Mesh::FeaturePython`, nazwa `SurfaceStudioRelief`, proxy `obiekt.Relief`, widok `obiekt.WidokReliefu`. **Ścieżka modułu (`freecad.SurfaceStudio.obiekt`) i nazwy klas są zapisane w FCStd — nie zmieniać bez migracji.** Serializacja: `dumps`/`loads` i `__getstate__`/`__setstate__` zwracają `None`; cały stan jest we właściwościach. Opisy właściwości są angielskie (`QT_TRANSLATE_NOOP('App::Property', …)`) — FreeCAD tłumaczy je w edytorze właściwości.

| Właściwość | Typ | Znaczenie |
|---|---|---|
| Zrodlo | PropertyLinkGlobal | bryła źródłowa (zależność → przeliczenie reliefu po jej zmianie) |
| ScianyJSON | String | `{"FaceN": {"parametry": {...}, "podpis": {...}}}` |
| ParametryJSON | String | ostatnie ustawienia panelu |
| WersjaSurfaceStudio | String | wersja, która policzyła siatkę |
| PodpisZrodla | String | SHA-1 (`usedforsecurity=False`) geometrii bryły w chwili startu obliczeń |
| Nieaktualny, Status | Bool, String | wynik porównania podpisu w `execute`; Status w języku interfejsu |
| AutoAktualizacja | Bool | `execute` wywołuje `obiekt._planista` (z GUI: `QTimer.singleShot(0, …)`) |
| Aktywny | Bool | widoczny relief (prawda) albo bryła (fałsz) |

`execute` nigdy nie liczy reliefu w wątku GUI: tylko porównuje podpisy. `odtwarzany(obj)` (stan `Restore` albo `Document.Restoring`) blokuje reakcje `onChanged`/`execute` w czasie wczytywania pliku, wklejania kopii i cofania — inaczej odczyt FCStd uruchamiałby przeliczenia.

Migracja: `Mesh::Feature` z właściwościami 0.5–0.7 zamienia `przenies_relief` przy pierwszym zapisie wyniku (jedna transakcja). Parametry zapisane przez 0.8 są czytane bez zmian — identyfikatory wzorów i kluczy JSON się nie zmieniły, zmieniły się tylko wyświetlane nazwy.

### Odnajdywanie ścian (`odnajdz_sciane`)

Podpis ściany: typ powierzchni, pole, środek masy, niezmienniki (`kierunek` normalnej płaszczyzny, `os` i `promien` walca/stożka/torusa, `promien` kuli) oraz — jeśli FreeCAD podaje — nazwa z mapy elementów (`getElementMappedName`). Kolejność: (1) nazwa topologiczna → `getElementName`, jeśli typ się zgadza; (2) dokładna zgodność dotychczasowej `FaceN`; (3) jedyna dokładnie zgodna ściana; (4) ocena kandydatów tego samego typu i kierunku: względna zmiana pola + przesunięcie środka / √pole + względna zmiana promienia. Akceptacja tylko gdy najlepsza ocena < 0,75 i druga jest > 2 × najlepsza + 0,05. Inaczej `BladOdnajdywania` — relief się nie zmienia. Dwa wpisy wskazujące tę samą ścianę też są odrzucane.

## Odwzorowanie wzoru na ścianę (`siatka.py`)

Każda wybrana ściana to region (numer w czwartym polu trójkąta; 0 = reszta bryły). `odwzorowanie` zwraca funkcję punkt → (u, v, normalna, styczna) w podziałkach, liczbę okresów na obwodzie i rozciągnięcie:

| Rodzaj | u | v | Uwagi |
|---|---|---|---|
| Plane | rzut na bazę stałą | rzut | rozciągnięcie 1 |
| Cylinder | kąt × okresy | wysokość / podziałka | okresy = round(2πR / p) |
| Cone | kąt × okresy | długość tworzącej | okresy wg średniego promienia; rozciągnięcie = R_max / R_min |
| Sphere | długość geogr. × okresy | szerokość × R | rozciągnięcie = 1 / cos(φ_max) |
| Toroid | kąt wokół osi × okresy | kąt wokół rury × okresy_v | oba obwody całkowite |
| UV | parametr u × średnia metryka | jw. dla v | `geometria_cad.Powierzchnia`; eksperymentalne |

Wysokość: `maski.wysokosc` (strefy, maski) → `wzory.relief(u, v, p, okres, proporcja)` × wygaszenie (odległość od brzegu regionu). Przemieszczenie wzdłuż n + tg(pochylenie) · styczna. Dla siatek ≥ `rownolegle.PROG` (40 000 punktów) wysokości liczy `ProcessPoolExecutor` (liczba procesów = rdzenie ≤ 16 albo `SURFACE_STUDIO_PROCESY`); wynik jest identyczny jak w jednym procesie (test `TestRownolegle`), a każdy błąd puli kończy się obliczeniem w jednym procesie.

## Podział siatki (`podzial_np.py`, `siatka.podziel`)

Bisekcja najdłuższej krawędzi (Rivara) z domknięciem (`domknij`), potem zamiany przekątnych wg warunku Delaunaya (ctg α + ctg β < 0) tylko w obrębie regionu i dla prawie współpłaszczyznowych par. Nowe wierzchołki rzutowane na powierzchnię (`rzut_regionu`). Wersja numpy przetwarza całe partie krawędzi; kolizje zamian w jednej partii rozstrzyga ranga (wynik, indeks) — **remis wyników bez indeksu prowadził w 0.9 do dziury w siatce** (test regresji `TestPodzialSzczelnosc`). Brak numpy → wersja w czystym Pythonie (te same niezmienniki, test `TestPodzial`). Limit `silnik.LIMIT` = 400 000 trójkątów; dla regionów moletu dokładnego krok bazowy `KROK_BAZOWY × max(margines, podziałka)`.

### Krok siatki zależny od wzoru (0.9.1)

Wysokość jest liczona tylko w wierzchołkach, więc szczegół drobniejszy niż krok nie znika, lecz zamienia się w szum lub mory (aliasing). Krok regionu: `wzory.krok_wzoru(p)` = min(krok użytkownika, podziałka / `wzory.probki(p)`), gdzie `probki` to największa wartość `wzory.PROBKI` (domyślnie 8) spośród wzoru głównego, drugiego i wzorów stref. Tabelę wyznacza `narzedzia/probkowanie_wzorow.py`: dla każdego wzoru najmniejsze k ∈ {8, 10, 16, 20, 32, 40, 80}, przy którym próbkowanie punktowe w kroku p/k różni się od uśrednienia w tym kroku o mniej niż 0,3 kontrastu wzoru (siatka odniesienia 160 próbek na podziałkę). Test `test_tabela_zgodna_z_narzedziem` pilnuje zgodności dla wzorów reprezentatywnych. Ta sama reguła obowiązuje w bryłach samodzielnych.

**Limit nie przerywa pracy (0.9.2).** Przed podziałem `siatka.dopasuj_do_limitu` szacuje liczbę trójkątów (bisekcja najdłuższej krawędzi: końcowy trójkąt prostokątny równoramienny ma pole krok²/8…krok²/4, więc 4–8 trójkątów na krok², `GESTOSC_PODZIALU`; pomiar 4,3–7,0) i z górnym szacunkiem ≤ 0,9 limitu zgrubia największy region: `wzory.zgrub` powiększa podziałkę, gdy krok wyznacza szczegół wzoru (rzadsza siatka dałaby szum), a w przeciwnym razie zwiększa krok. Gdy prawdziwy podział mimo to przekroczy limit (`komunikaty.PrzekroczonyLimit`), `podziel_w_limicie` zgrubia wszystkie regiony ×1,3 i próbuje ponownie (do 5 razy). Bryły samodzielne: `silnik.dopasuj_bryle` z dokładną liczbą trójkątów z `uklad_walca_plytki` / `uklad_obrotowej`; molet dokładny bryły — szacunek przed budową (≤ 25 trójkątów na komórkę) i ponowienie z większą podziałką. Zmiany trafiają do `info['dopasowanie']` = [ściana, 'podzialka'|'krok', przed, po]; panel układa z nich komunikat (`surface_panel.opis_dopasowania`). Parametry zapisane w reliefie się nie zmieniają — dopasowanie jest liczone przy każdym przeliczeniu.

**Podziałka startowa (0.9.2).** Dopóki użytkownik nie zmieni podziałki (`Panel.podzialka_reczna`), panel ustawia `drukowalnosc.zalecana_podzialka` przy zmianie wzoru, drugiego wzoru i profilu drukarki; wczytanie ustawień z reliefu lub zestawu traktujemy jak zmianę ręczną, „Przywróć ustawienia domyślne” — przeciwnie. `drukowalnosc._szczegol` ostrzega, gdy rowek (≈ 2·p/k) jest węższy niż dysza/piksel profilu, i podaje podziałkę minimalną dysza·k/2.

Wzory muszą być określone dla ujemnych u i v (początek układu ściany bywa w jej środku) — test `TestWspolrzedneUjemne`.

## Molet dokładny na ścianie (`molet_sciany.py`)

Warunek: `obslugiwany(p, rodzaj)` — wzór moletu, ściana Plane/Cylinder, bez drugiego wzoru, maski i stref, `molet_dokladny` włączony. Trójkąty bazowe regionu są rozwijane na płaszczyznę (x, z w mm), cięte liniami załamań rodzin `moletowanie.Rodzina` i granicami `podziel_komorke`, scalane (`Scalanie`, eps 2·10⁻⁶ mm), wracają na ścianę (barycentrycznie + rzut). Punkty na krawędzi z inną ścianą nie są rzutowane (zostają na wspólnej krawędzi). Złącza T z sąsiednimi trójkątami naprawia `napraw_t` (jedna podzielona krawędź → wachlarz z przeciwległego wierzchołka, kilka → wachlarz od środka; `wachlarz` unika trójkątów zdegenerowanych przy punktach współliniowych). Wybieg: min(profil, H · d / margines), d — odległość euklidesowa od brzegu (`siatka.odleglosci_dokladne`).

## Obszary wzoru (`maski.py`)

- Strefy: do 16, zakresy u/v w ułamkach rozwinięcia ściany, brzeg wygładzany `wzory.glad`, poza strefami 0, na nakładaniu się maksimum.
- Maska z obrazu: rastr ≤ 256 × 256, próbkowanie dwuliniowe, wiersz 0 = góra obrazu.
- Maska ze szkicu: kontury w układzie szkicu (`Placement` odwrócone), reguła parzystości, przejście `smoothstep` na szerokości `przejscie`; ≤ 20 000 punktów. Wersja numpy i czysta dają identyczne wyniki (test).
- Gładki pas wokół otworów: pętle brzegu krótsze niż połowa najdłuższej; odległość efektywna = max(0, d − margines_otworow).
- `sprawdz(p)` waliduje wszystko przed obliczeniami (te same zakresy w panelu i w procesie).

## Tłumaczenia (`jezyki.py`, `komunikaty.py`)

- Tekst źródłowy jest **angielski**. W GUI: `translate('SurfaceStudio', 'Text {0}')` (nazwa funkcji wymagana przez lupdate); w modułach bez GUI i w danych: `QT_TRANSLATE_NOOP('SurfaceStudio', ...)`, tłumaczone przy wyświetleniu (`tr(tekst)`). Opisy właściwości: kontekst `App::Property`.
- Błędy: `Blad(szablon, *argumenty)` — szablon angielski z `{0}`; `tekst_bledu(e)` tłumaczy w GUI. Proces roboczy wysyła szablon i argumenty jako JSON.
- Język: domyślnie FreeCAD (`Gui.addLanguagePath` + `Gui.updateLocale`); ręczny wybór (QSettings `SurfaceStudio/Panel/jezyk`) ładuje własny `QTranslator`. Brak tłumaczenia → angielski.
- Dane są niezależne od języka: identyfikatory wzorów, profili, kierunków i kluczy JSON są stałe (test `test_tlumaczenia` i próba P10).
- Narzędzie: `python narzedzia/tlumaczenia.py aktualizuj|sprawdz|kompiluj` (pyside6-lupdate/lrelease). Szczegóły: `TLUMACZENIA.md`.

## Bezpieczeństwo danych wejściowych

- Równanie: `ast.parse` + biała lista węzłów i nazw, ≤ 300 znaków, ≤ 100 węzłów, stałe |x| ≤ 10⁶, obliczanie własnym interpreterem drzewa (`wzory.oblicz`), bez `eval`.
- Zestawy: plik ≤ 20 MB, sprawdzony format i wersja; przy zastosowaniu pełna walidacja `silnik.parametry`; zapis atomowy; uszkodzona biblioteka odkładana jako `.uszkodzony.json`.
- Obrazy: plik ≤ 10 MB, wymiary ≤ 16384 px sprawdzane przed dekodowaniem (`QImageReader.size`), skalowanie podczas dekodowania; SVG renderuje Qt bez zasobów zewnętrznych.
- Parametry z dokumentu i procesu: `silnik.parametry` (zakresy, skończoność), `maski.sprawdz`.
- Dziennik błędów: ≤ 512 KiB (rotacja), ścieżka domowa zastępowana `~`, nazwa użytkownika usuwana; raport diagnostyczny tylko lokalnie.
- Bandit (`-lll`): brak zgłoszeń. Brak połączeń sieciowych i telemetrii (test `test_instalacja`).

## Diagnostyka (`diagnostyka.py`, `narzedzia/`)

Raport: wersje (Surface Studio, FreeCAD, Python, Qt/PySide, numpy), system, procesor, rdzenie, pamięć, ostatnie pomiary (`SurfaceStudio-pomiary.jsonl`: czasy etapów, maks. przerwa pętli zdarzeń GUI), ostatnie błędy, wynik benchmarku i prób, jeśli istnieją. `benchmark.py` działa bez FreeCAD; `proby_freecad.py` wymaga FreeCAD (makro `Proby_SurfaceStudio.FCMacro`).

## Walidacja geometrii

`walidacja.sprawdz_topologie` (każda krawędź dokładnie 2× w przeciwnych kierunkach) po każdym generatorze; lokalna kontrola odwrócenia trójkątów; opcjonalnie globalne `samoprzeciecia` (siatka komórek 3D, numpy do odsiewu kandydatów, decyzja w `przecinaja_sie`).

## Dodanie wzoru

Funkcja `(u, v, p, okres) → 0..1` w `wzory_dodatkowe.py` (słownik `FUNKCJE`) i wpis w `KATALOG` (identyfikator ASCII, nazwa angielska w `QT_TRANSLATE_NOOP`). Wymagania: okresowość w u z okresem 1; losowość przez `hash2` z `okres`; skończone nachylenie na granicach kafla. Miniatura: `python generuj_miniatury.py`. Potem `narzedzia/tlumaczenia.py aktualizuj` i tłumaczenie nazwy co najmniej na polski. Testy `test_silnik.py` i `test_rozszerzenia.py` obejmują wszystkie wzory automatycznie. Zasada projektu: nie dodawać wzorów tylko dla liczby.

## Testy

`python narzedzia/uruchom_testy.py` (zapisuje `testy.log`; `--szybkie` pomija najdłuższe). Atrapy: `test_worker_freecad.py` (`FreeCAD`/`Part` dla procesu roboczego), `test_panel_qt.py` (FreeCAD, FreeCADGui, Mesh, PySide → PySide6 offscreen), `test_obiekt.py` (DocumentObject), `test_powierzchnie.py` (siatki analityczne). **Atrapy odwzorowują tylko używane fragmenty API — nie dowodzą zgodności z prawdziwym FreeCAD.** Do tego służy `narzedzia/proby_freecad.py`.
