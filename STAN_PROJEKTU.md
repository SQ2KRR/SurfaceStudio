# Stan projektu — 1.0.0 — 2026-12-05

## 1.0.0 — wydanie gotowe do publikacji (nieopublikowane)

Autor po próbach 0.9.0–0.9.2 w FreeCAD 26.3 (Windows 11): „jestem zadowolony, przygotuj wersję do wydania na gotowo 1.0”. Funkcje jak w 0.9.2; 1.0.0 dodaje przygotowanie do publikacji:

| Zakres | Stan | Weryfikacja |
|---|---|---|
| Układ repozytorium pod menedżer dodatków (`package.xml` w korzeniu) | zrobione; paczka `SurfaceStudio_1.0.0.zip` = ten sam katalog jako `SurfaceStudio/` | `test_instalacja` (manifest, ikony, `classname`, wersja kodu = manifest) |
| Makro instalacyjne: paczka wydania i „Download ZIP” z GitHuba | zrobione | `test_instalacja` (instalacja, aktualizacja z kopią, ZIP z GitHuba, archiwum obce, niedozwolona ścieżka) |
| Dane publikacyjne | narzędzie `narzedzia/dane_publikacji.py`; e-mail i adres repozytorium wpisuje autor | `test_instalacja.test_dane_publikacji` |
| Instrukcja publikacji i treść zgłoszenia | `dokumentacja/WYDANIE.md` — **nic nie wysłano** | — |
| Dokumentacja 1.0 | README EN/PL, instrukcje, ograniczenia ze stanem sprawdzenia, opis wydania | przegląd |

Sprawdzenie 1.0.0: pełne testy, pyflakes, bandit, kontrola tłumaczeń — wyniki w `testy.log` i `dokumentacja/TESTY_I_POMIARY.md`. Co **nie** jest sprawdzone (inne wersje FreeCAD, Linux, macOS, tłumaczenia poza polskim, makro prób A1–A10): `dokumentacja/OGRANICZENIA_I_ZADANIA.md`.

---

# Stan projektu — 0.9.2 — 2026-12-05

## 0.9.2 — limit siatki nie przerywa pracy

Autor sprawdził 0.9.1 w FreeCAD 26.3 (Windows 11): instalacja, zielony przycisk i ostrzeżenie o szczególe drobniejszym niż dysza działają, ale *Szlif perłowy* przy podziałce 1 mm kończył się oknem błędu z propozycją podziałki 7,5 mm. Oczekiwanie: program ma pracować, a złe lub niezmieniane ustawienia sprowadzać do bezpiecznego zakresu.

| Zgłoszenie | Stan 0.9.2 | Weryfikacja |
|---|---|---|
| Błąd przy przekroczeniu limitu siatki | dopasowanie zamiast błędu: większy wzór albo rzadsza siatka (ściany, bryły, molet dokładny), komunikat z listą zmian, zapisane ustawienia bez zmian | `test_probkowanie.TestLimit` (8), `test_silnik.test_limit`, prawdziwy proces roboczy na scenariuszu zgłoszenia (kod 0, 266 230 trójkątów); **w FreeCAD — próba B26** |
| Niezmieniane ustawienia mają być bezpieczne | podziałka startowa dobierana do wzoru i profilu drukarki, dopóki użytkownik jej nie zmieni | `test_panel_qt` (2 nowe) |

Testy: 166/166. Warunki RC1 — jak niżej.

---

# Stan projektu — 0.9.1 — 2026-12-05

## 0.9.1 — poprawki po pierwszej próbie w prawdziwym FreeCAD

Autor zainstalował 0.9.0 w FreeCAD 26.3.0 (Windows 11): instalacja, środowisko, panel po polsku (język FreeCAD), wskazanie ściany płyty i nałożenie reliefu zadziałały (134 646 trójkątów, kontrola samoprzecięć bez uwag). Zgłoszone problemy i stan:

| Zgłoszenie | Przyczyna | Stan 0.9.1 | Weryfikacja |
|---|---|---|---|
| „Szlif perłowy” wychodzi jako ziarno | rowki 0,05 podziałki, krok siatki p/8 — aliasing | krok zależny od wzoru (`wzory.PROBKI`, 35 wzorów > 8), szacunek liczby trójkątów przed podziałem z propozycją podziałki, ostrzeżenie o szczególe drobniejszym niż dysza, podpis podglądu 2D z rozmiarem pola | `test_probkowanie` (12), odtworzenie zgłoszenia silnikiem (135 158 trójkątów jak u autora) i obraz przed/po; **w FreeCAD — próba B26** |
| Część ściany gładka | `perlage` i `pierscienie_zmienne` zwracały stałą przy v < 0 | poprawione; test wszystkich wzorów w ćwiartkach ujemnych | test pada na 0.9.0, przechodzi na 0.9.1 |
| Przycisk „Nałóż wzór” mało widoczny | — | pierwszy w wierszu, większy, zielony; ostrzeżenia czytelne w ciemnym motywie | `test_panel_qt` (2 nowe); **w FreeCAD — próba B27** |

Testy: 160/160 (Linux, atrapy). Przykłady przegenerowane: 9/9 szczelne. Nadal niespełnione warunki RC1 — jak niżej (pełne próby w FreeCAD, tłumaczenia, dane publikacyjne).

---

# Stan projektu — 0.9.0 — 2026-12-05

Wersja rozwojowa przygotowana według dokumentu „Surface Studio – przygotowanie pierwszego publicznego wydania”. **Nie jest to 1.0.0 RC1**: warunki kandydata wydania nie są spełnione — przeszkody w `dokumentacja/OGRANICZENIA_I_ZADANIA.md` (najważniejsza: żadna próba w prawdziwym FreeCAD). Nic nie zostało opublikowane ani zgłoszone do indeksu.

## Etap 0.9.0 — punkty dokumentu wydania

| Punkt | Stan | Weryfikacja |
|---|---|---|
| 1. Licencja MIT, audyt licencji, LICENSE, SPDX, package.xml, THIRD_PARTY_NOTICES, brak gwarancji, swoboda wykorzystania modeli | Zrobione | `test_instalacja` (SPDX we wszystkich plikach, licencja w manifeście); audyt: brak dołączonych komponentów zewnętrznych |
| 2. Wielojęzyczność Qt TS/QM, 16 języków, język FreeCAD + ręczny wybór, rezerwa EN, dane niezależne od języka, nowy język bez zmian w kodzie | Mechanizm zrobiony; **tłumaczenia częściowe**: pl 100%, de 89%, 13 języków 45%; poza polskim niezweryfikowane | `test_tlumaczenia` (12), `test_panel_qt` (układ de/ja), zrzuty panelu pl/en/de/ja (poza FreeCAD) |
| 3. Integracja parametryczna: zmiany, regeneracja, widoczność, FCStd, migracja, cofanie, kopiowanie, kilka dokumentów, usuwanie bryły, topologia, anulowanie, odrzucanie wyniku ze starszej geometrii | Zaimplementowane | Atrapy (`test_obiekt` 21, `test_panel_qt` 29); **w FreeCAD niesprawdzone** — makro prób A1–A10 gotowe, nieuruchomione |
| 4. Molet dokładny na ścianach płaskich i walcowych, stożek/kula/torus, otwory, gładkie obszary, strefy, maski obraz/szkic, płynne przejścia, szybki podgląd 3D; B-spline bez deklaracji pełnego wsparcia; bez nowych wzorów | Zaimplementowane (molet dokładny tylko płaskie/walcowe bez masek; B-spline eksperymentalne); liczba wzorów bez zmian (100) | `test_molet_sciany`, `test_maski`, `test_powierzchnie`; 9 przykładów szczelnych (trimesh) |
| 5. Optymalizacja podziału, równoległość, benchmark użytkownika, GPU opcjonalne | numpy (4,3–4,6×), równoległe wysokości (1,95× na 2 rdzeniach), `benchmark.py`; GPU i C — nieuzasadnione pomiarem, nie dodane | `test_wydajnosc`, `TESTY_I_POMIARY.md` |
| 6. Stabilność i bezpieczeństwo (awarie, pamięć, limit czasu, anulowanie, zamknięcie dokumentu, uszkodzone konfiguracje, równania, zestawy, SVG, obrazy, logi) | Zaimplementowane | Testy panelu (błąd procesu, limit czasu, anulowanie, usunięcie bryły w trakcie, złe i uszkodzone zestawy, błędne parametry), `test_zestawy`, `test_maski` (walidacja), `test_wydajnosc` (logi), bandit; zamknięcie dokumentu w trakcie obsłużone w kodzie, bez osobnego testu |
| 7. Addon Manager: struktura, namespace, package.xml, ikony, tłumaczenia, instalacja/aktualizacja/odinstalowanie, platformy | Przygotowane; **brak e-maila opiekuna i URL repozytorium**; testowany tylko Linux bez FreeCAD | `test_instalacja`; treść zgłoszenia w `WYDANIE.md` (niewysłana) |
| 8. Ergonomia: ikony, DPI, motywy, rozdzielczości, długość tłumaczeń, przywracanie ustawień | Układ bez poziomego przewijania przy długich tłumaczeniach, zawijanie wierszy formularza, przywracanie ustawień domyślnych | Test układu de/ja; **motyw ciemny i HiDPI w FreeCAD niesprawdzone** |
| 9. Dokumentacja PL i EN, materiały z rzeczywistych modeli, niezależność od FreeCAD | Zrobione | README EN/PL, INSTRUKCJA, MANUAL_EN, TECHNICZNA, DEVELOPERS, TLUMACZENIA, CONTRIBUTING, KATALOG_WZOROW, rendery STL |
| 10. 95 testów zachowanych, rozbudowa, CI, próby w FreeCAD, narzędzie diagnostyczne | 146 testów (95 dawnych zachowanych), CI przygotowane, makro prób, raport diagnostyczny | `testy.log`; CI i makro **nieuruchomione** |
| 11–12. Komplet plików, SHA-256 | Pakiet 0.9.0 (zamiast RC1) | `SHA256SUMS.txt` |

## Weryfikacja 0.9.0

`python narzedzia/uruchom_testy.py`: 146/146 (Linux, Python 3.13, PySide6 6.12 offscreen, numpy 2.5, atrapy FreeCAD). pyflakes: czysto. bandit: 0 zgłoszeń wysokiej i średniej wagi. `narzedzia/tlumaczenia.py sprawdz`: brak niezgodnych pól. Przykłady 0.9 z prawdziwego procesu roboczego: 9/9 szczelne (trimesh). Nie testowano: FreeCAD (żadna wersja), Windows, macOS, slicer, wydruk.

## Najbliższy etap

1. Makro `Proby_SurfaceStudio.FCMacro` i próby ręczne B01–B25 w FreeCAD 26.3 (Windows 11) i FreeCAD 1.0; poprawki.
2. Publiczne repozytorium, e-mail opiekuna, uruchomienie CI.
3. Weryfikacja tłumaczeń, testy kilku użytkowników, wydruk próbek.
4. 1.0.0 RC1.

---

## Poprzedni etap 0.8.0

Wersja rozwojowa w drodze do 1.0 (nie wydanie stabilne). Kryteria 1.0, które nie są jeszcze spełnione: próby P01–P21 w prawdziwym FreeCAD (`dokumentacja/PROBY_W_FREECAD.md`), interfejs angielski, decyzja o licencji. Zakres i zasady: dokument użytkownika „Surface Studio – przygotowanie do wydania 1.0”.

## Etap 0.8.0

| Obszar (punkt dokumentu 1.0) | Stan | Weryfikacja |
|---|---|---|
| 1. Relief parametryczny: wykrycie zmiany bryły, oznaczenie w drzewie, Aktualizuj, AutoAktualizacja, bryła ↔ relief, odmowa przy niejednoznaczności, migracja 0.5–0.7, zapis stanu we właściwościach | Zaimplementowane (`obiekt.py`) | Atrapy DocumentObject i panelu (19 + 7 testów). **Niesprawdzone w FreeCAD**: recompute, FCStd, cofanie, ikony, menu kontekstowe, toponaming |
| 1. Parametryczny molet BREP | Nie — świadoma decyzja (patrz ograniczenia) | — |
| 2. Stożek, kula, torus, ściany dowolne (UV), ściany zamknięte | Zaimplementowane (`siatka.py`, `geometria_cad.py`) | Siatki analityczne + ciągłość 100 wzorów na szwie; UV tylko na atrapie powierzchni |
| 2. Wymiary bryły pod reliefem | Ulepszone: nowe wierzchołki rzutowane na powierzchnię | Testy: wierzchołki na walcu/stożku/kuli |
| 3. Fragment ściany, maski, wiele stref | Bez zmian (jedna strefa wzdłuż, gradient) | — |
| 4. Zestawy użytkownika, oryginał obrazu | Zaimplementowane (`zestawy.py`, `mapa_zrodlo`) | 6 + 2 testy |
| 4. Motywy 3D, wzory wielowarstwowe, import/eksport wzorów jako kodu | Nie | — |
| 5. Dokładność: podział bez drzazg, mniej trójkątów | Zaimplementowane (bisekcja + Delaunay + rzut) | 4,9–5,4× mniej trójkątów, 2,7× szybciej (`dokumentacja/TESTY_I_POMIARY.md`) |
| 5. Molet dokładny na ścianie istniejącej bryły | Nie (tylko bryły samodzielne) | — |
| 6. Wydajność: pomiary, pamięć | Zmierzone; pula procesów i GPU nieuzasadnione pomiarem | Pomiary w `TESTY_I_POMIARY.md` |
| 7. Generator brył jako osobne narzędzie | Zaimplementowane („Bryła z fakturą”) | Test panelu, przykłady STL/3MF |
| 7. Podgląd 3D na modelu | Nie | — |
| 8. Profile druku, ostrzeżenia | Bez zmian od 0.4 (FDM 0,25/0,4/0,6, żywica) | Testy reguł; progi bez wydruku |
| 9. Metadane, dokumentacja PL/EN, licencje zależności, lista publikacji | Przygotowane (`package.xml`, `dokumentacja/`); nic nie opublikowano | — |
| 9. Interfejs EN | Nie (instrukcja EN jest) | — |
| 10. Testy | 95 metod, wszystkie zaliczone (było 48) | `testy.log` |

## Weryfikacja 0.8.0

`python -m unittest discover -s tests -v`: 95/95 (Linux, Python 3.13, PySide6 6.12 offscreen, atrapy FreeCAD). Przykłady w `przyklady/0.8/` — prawdziwy proces roboczy, kontrola trimesh: szczelne, spójna orientacja. Nie testowano: FreeCAD 26.3 i 1.0 (instalacja FreeCAD w środowisku testowym niemożliwa), Windows, slicer, wydruk.

## Najbliższy etap

1. Próby P01–P21 w FreeCAD 26.3 (użytkownik) i poprawki.
2. Tłumaczenie interfejsu (PL/EN, pliki Qt).
3. Molet dokładny na ścianie walcowej istniejącej bryły; maski i wiele stref.

## Etapy 0.5.0–0.7.0 (skrót; szczegóły w CHANGELOG.md)

0.5.0 — wiele ścian jednej bryły w jednym reliefie, każda z własnym wzorem; 0.6.0 — wskazywanie ścian kliknięciem przez sam panel (potwierdzone przez użytkownika w FreeCAD 26.3), generator brył usunięty z interfejsu; 0.7.0 — podpowiedzi, 100 wzorów, obróbka faktury z rysunku. 0.4.1–0.4.3 — diagnostyka i naprawa błędu „name 'math' is not defined” w FreeCAD 26.3 (potwierdzone przez użytkownika).

## Poprzedni etap 0.4.0

Zachowano wszystkie funkcje 0.3.0. Główne kierunki etapu: eleganckie moletowanie, struktury możliwe tylko w druku 3D i praca bez blokowania FreeCAD.

| Obszar | Stan | Weryfikacja |
|---|---|---|
| Moletowanie dokładne (walec, tuleja, płytka; 9 typów) | Zaimplementowane | 54 kombinacje + 1200 losowych konfiguracji bez błędu; odchyłka profilu < 1e-6 mm; trimesh: szczelne, spójna orientacja |
| Podcięcia (pochylenie) | Zaimplementowane dla wszystkich brył i ścian | Brak samoprzecięć w testach do 55°; przekrój pokazuje haczyki |
| Kontrola samoprzecięć | Zaimplementowana w procesie roboczym | Przypadki kolidujące wykrywane, obie ścieżki (numpy / bez) zgodne |
| Postęp, limit czasu, anulowanie, pomiar pętli Qt | Zaimplementowane | Test panelu PySide6 offscreen z atrapami FreeCAD; brak pomiaru w FreeCAD |
| Edycja i zastąpienie wyniku, podpis ściany | Zaimplementowane | Test panelu z atrapami (bez rzeczywistego dokumentu FreeCAD i cofania) |
| Ostrzeżenia drukowalności | Zaimplementowane | Testy reguł; progi niezweryfikowane wydrukiem |
| 8 wzorów „Tylko druk 3D” | Zaimplementowane | Okresowość i ciągłość szwu, topologia na 5 bryłach |

Liczby (Linux, Python 3.13, bez FreeCAD): RGE 30°, p = 1 mm, tuleja Ø30×20 — 17 730 trójkątów, generowanie 0,4–0,6 s, pełny proces roboczy z kontrolą samoprzecięć i 3MF 1,1 s. Ta sama tuleja siatką regularną (krok 0,125 mm): ok. 241 tys. trójkątów, błąd profilu do 82 µm. Kontrola samoprzecięć: 70 tys. trójkątów ok. 3,5 s, 159 tys. ok. 2 s, 130 tys. (płytka) ok. 3,5 s.

## Weryfikacja 0.4.0

`python -m unittest discover -s tests -v`: 40/40 metod (patrz `testy.log`). W tym 660 kombinacji 66 wzorów × 5 brył × 2 kierunki, 11 testów moletowania, 8 testów walidacji i workera, 6 testów panelu Qt (PySide6 6.12, tryb offscreen, atrapy FreeCAD/FreeCADGui/Mesh). Przykłady w `przyklady/` wygenerowane prawdziwym procesem roboczym i sprawdzone biblioteką trimesh.

Nie testowano: FreeCAD 26.3 (próba instalacji FreeCAD w środowisku testowym nie była możliwa), Windows, rzeczywistego Part/BREP, cofania w dokumencie, rysowania Coin3D, slicera ani wydruku. Pomiar przerw pętli w teście offscreen (maks. ~60 ms podczas obliczeń) nie dotyczy FreeCAD.

## Najbliższy etap

1. Próby F01–F14 w FreeCAD 26.3 na Windows, w tym pomiar z `SurfaceStudio-pomiary.jsonl` (F13) i edycja wyniku (F14).
2. Wydruk płytek próbnych moletu (podziałki 0,8/1,2/1,6, kąty 90°/70°, podcięcie 0/30/45°) i korekta progów ostrzeżeń.
3. Dowolne krzywizny istniejących ścian (stożek, sfera, B-spline) i wiele ścian; molet dokładny na zaznaczonej ścianie walcowej.

## Poprzedni etap 0.3.0

## Nowy etap

Zachowano pełne funkcje 0.2.0. Dodano maskę strefy reliefu z płynnym wygaszaniem: początek i koniec wzdłuż znormalizowanej długości, szerokość wygaszania. Implementacja wspólna dla generatorów podstawowych brył, istniejących ścian oraz podglądu. Dla całego zakresu 0–100% maska zwraca 1, więc dotychczasowe parametry zachowują geometrię. Parametry przechowywane w JSON obiektu. Nie jest to wielostrefowe maskowanie ani maska 2D dowolnego kształtu.

## Weryfikacja

Python 3.13.5, Linux: kompilacja składni pakietu i testów zakończona pomyślnie. `python -m unittest discover -s tests -v`: 16/16 metod, 39,759 s. W tym 490 kombinacji 49 wzorów × 5 geometrii × 2 kierunki reliefu, cztery nowe testy stref (maska, błędne parametry, 5 brył, ściana płaska i walcowa). Patrz `testy.log`. Nie testowano GUI FreeCAD, ładowania bibliotek BREP na Windows, rzeczywistej responsywności, slicera ani fizycznego wydruku. Nie gwarantuje to braku globalnych samoprzecięć.

## Najbliższy etap

Instalacja 0.3.0 w rzeczywistym FreeCAD 26.3 i wykonanie prób F01–F12 z dokumentacji przekazania. Następnie pomiary responsywności, walidacja globalna, dowolne krzywizny, maskowanie wielostrefowe i parametryczna regeneracja. Całkowity zakres w dokumentacji przekazania, nie traktować obecnej wersji jako końcowej.

## Poprzedni etap 0.2.0

# Stan projektu — 0.2.0 — 2026-12-04

Rozwinięcie kodu 0.1.0, bez usuwania jego funkcji. 49 pozycji katalogu: 47 proceduralnych i 2 własne. Panel Qt z kategoriami, wyszukiwaniem i miniaturami generowanymi rzeczywistą funkcją; 2D podgląd w osobnym procesie. Pięć geometrii: płytka, walec, tuleja, stożek ścięty, kula. Dodatkowo zaznaczona pojedyncza płaska lub walcowa ściana istniejącej bryły, spójne dzielenie krawędzi i wygaszenie przy brzegach. Domyślnie BREP → osobny interpreter zgodny z FreeCAD → triangulacja → relief → STL i opcjonalnie 3MF. Tryb zgodności świadomie przenosi triangulację do GUI. Kontrola topologii i orientacji, lokalnego odwrócenia trójkątów, limit 400 tys.; brak globalnego testu samoprzecięć. Import i wyświetlanie mogą blokować krótko. Własny PNG/SVG jako raster, równania z ograniczonym AST, mieszanie i gradient. Brak pełnego BREP i dowolnych krzywizn, maskowania stref, automatycznej regeneracji, importu własnego motywu 3D. Testy są programowe, a GUI, zewnętrzne ładowanie bibliotek CAD i slicer pozostają do sprawdzenia na Windows.

Weryfikacja 0.2.0: 12 metod unittest, 41,343 s, 490 kombinacji wzorów i brył. Próbka tulei 70 218 trójkątów, 2,134 s generowania bez importu do FreeCAD (pomiar z poprzedniego etapu).

## Poprzedni etap 0.1.0

13 wzorów, płytki, pełne walce i tuleje, relief wypukły/wgłębny, gładkie zakończenia i okresowy szew, binarny STL, 400 tys. trójkątów limitu. Panel Qt z QProcess, anulowanie, zapis parametrów JSON w Mesh::Feature. 78 konfiguracji topologii, orientacji i objętości zaliczonych w poprzednim etapie. Przykład tulei Ø30 × 20 mm, otwór 8 mm, podziałka 2 mm, relief 0,5 mm: 70 218 trójkątów, 0,159 s generowania; nie jest to pomiar aktualnej wersji. Brak testu GUI i wydruku.
