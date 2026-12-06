# Próby Surface Studio 1.0 w prawdziwym FreeCAD

Testy automatyczne (169 metod w 1.0.0) działają bez FreeCAD — na atrapach. Próby poniżej sprawdzają to, czego atrapy nie mogą: dokument, przeliczanie, zapis FCStd, cofanie, toponaming, rysowanie, Part/BREP na danym systemie. **Wydanie 1.0.0 opiera się na próbach i ocenie autora w FreeCAD 26.3 (Windows 11) — tabela na końcu; pozostałe próby czekają.** Wyniki proszę zapisywać w tabeli na końcu (OK / błąd + opis), dołączając `SurfaceStudio-proby.json`, `SurfaceStudio-bledy.log`, `SurfaceStudio-pomiary.jsonl` i raport z **Opcje → Raport diagnostyczny…**.

## Część A — próby automatyczne (makro, ok. 1–2 min)

Makro → Makra… → `Proby_SurfaceStudio.FCMacro` → Wykonaj (plik leży obok `README.md`; można go też skopiować do katalogu makr). Makro tworzy wyłącznie dokumenty tymczasowe `SSProba…` i zamyka je po każdej próbie. Wynik: podsumowanie w Widoku raportu i `SurfaceStudio-proby.json` w katalogu użytkownika FreeCAD.

| Nr | Próba (`narzedzia/proby_freecad.py`) | Co sprawdza |
|---|---|---|
| A1 | `proba_relief_i_wysokosc` | relief na górnej ścianie Pad: obiekt FeaturePython, siatka zamknięta, wysokość zgodna z parametrem |
| A2 | `proba_zmiana_bryly_i_aktualizacja` | zmiana długości Pad → *Nieaktualny*, aktualizacja → relief na nowej wysokości, wzór zachowany |
| A3 | `proba_cofanie` | ponowne nałożenie z inną podziałką, potem cofnij / ponów — wraca właściwa siatka |
| A4 | `proba_zapis_odczyt` | zapis FCStd, zamknięcie, otwarcie: proxy, właściwości, łącze do bryły, *AutoAktualizacja*; po odczycie relief nie jest fałszywie nieaktualny |
| A5 | `proba_kopia_i_usuniecie_bryly` | kopia reliefu ma proxy; zmiana etykiet nie zrywa powiązania; usunięcie bryły → relief nieaktualny, siatka zachowana |
| A6 | `proba_dwa_dokumenty` | dwa dokumenty jednocześnie: każdy relief trafia do swojego dokumentu; zamknięcie jednego nie psuje drugiego |
| A7 | `proba_topologia` | szkic zmieniony na trójkąt (inna numeracja ścian) → górna ściana odnaleziona |
| A8 | `proba_niejednoznacznosc` | ściana nie do odnalezienia (podpis zmieniony celowo) → odmowa, relief zachowany |
| A9 | `proba_walec_molet_dokladny` | molet RGE dokładny na walcu Part: siatka zamknięta, promień z zębami w zakresie |
| A10 | `proba_jezyk_niezaleznosc` | w dokumencie zapisane są identyfikatory, nie przetłumaczone nazwy |

Makro nie było jeszcze uruchomione w FreeCAD — możliwe są błędy samego makra (np. inna nazwa właściwości Pad w danej wersji FreeCAD). Taki wynik też proszę zgłosić; w `SurfaceStudio-proby.json` jest ślad błędu każdej próby.

## Część B — próby ręczne

Przygotowanie: nowy dokument, Part Design → Body → szkic prostokąta 30 × 20 → Pad 10 mm.

| Nr | Próba | Oczekiwany wynik |
|---|---|---|
| B01 | Moletuj ściany → kliknij górną ścianę → RGE → Nałóż | Relief w drzewie z ikoną reliefu; bryła ukryta; brak ostrzeżeń w Widoku raportu |
| B02 | Podgląd na modelu (przed Nałóż) | Tymczasowy obiekt podglądu w kilka sekund; znika po Nałóż; Ctrl+Z nie cofa podglądu |
| B03 | Bryła ↔ relief; zmiana Pad na 15 mm; F5 | Relief z ikoną ostrzeżenia, *Nieaktualny* = true, *Status* opisuje zmianę |
| B04 | Aktualizuj relief; potem Ctrl+Z | Relief na nowej górnej ścianie, wzór zachowany; Ctrl+Z przywraca poprzednią siatkę |
| B05 | Podczas obliczeń zmień Pad jeszcze raz | Wynik ze starszej bryły odrzucony, obliczenie powtórzone; relief odpowiada ostatniej bryle |
| B06 | *AutoAktualizacja* = true, kilka szybkich zmian Pad | Jedno obliczenie naraz, na końcu relief aktualny, FreeCAD responsywny |
| B07 | Walec Part Design Ø30 × 20, ściana boczna, molet RGE p = 1, *Molet dokładny* zaznaczony | Ostre zęby, komunikat „Zębów na obwodzie: …”, ok. 60 tys. trójkątów; porównaj z odznaczoną opcją |
| B08 | Płyta 40 × 40 × 4 z otworem 12 × 12: *Gładki pas wokół otworów* 1,5 mm | Gładki pas wokół otworu, wzór dalej |
| B09 | Szkic z dwoma prostokątami na górnej ścianie płyty → zaznacz szkic → *Ze szkicu* → Nałóż | Wzór tylko w prostokątach (z drugim wzorem — drugi wzór poza nimi) |
| B10 | Dwie strefy na ścianie walca (U 0–50% RGE, U 50–100% romby) | Dwa obszary z płynną granicą; poza strefami gładko |
| B11 | Maska z obrazu (czarno-biały PNG) | Wzór tylko w jasnych miejscach |
| B12 | Walec z zaokrągleniem górnej krawędzi (R 3): molet na walcu + wzór na zaokrągleniu | Relief na obu ścianach bez szczeliny |
| B13 | Stożek, kula (Part) — wzór na ścianie | Wzór bez skoku na szwie; komunikat o rozciągnięciu |
| B14 | Ściana B-spline (Loft) — wzór | Relief bez błędu albo czytelny komunikat; zanotuj wygląd (funkcja eksperymentalna) |
| B15 | Bryła z fakturą: pokrętło, tuleja, płytka, stożek, kula | Nowe obiekty siatkowe; bryły w dokumencie nietknięte |
| B16 | Zestawy: zapisz, zastosuj, eksportuj, usuń, importuj; potem uszkodź plik `SurfaceStudio-zestawy.json` i zapisz nowy zestaw | Działa jak w instrukcji; uszkodzony plik zostaje jako `.uszkodzony.json` |
| B17 | Opcje → Język interfejsu → Deutsch, restart; potem *Jak w FreeCAD* | Panel po niemiecku; brakujące napisy po angielsku; dokument z reliefem otwiera się i aktualizuje identycznie |
| B18 | Zmień język FreeCAD na angielski i japoński (Edycja → Preferencje → Ogólne) | Panel w danym języku; nic nie wychodzi poza okno panelu |
| B19 | Motyw ciemny FreeCAD; skalowanie ekranu 150–200% | Ikony i miniatury czytelne, teksty niezasłonięte |
| B20 | Podczas obliczeń: obracaj widok, Anuluj; zamknij dokument; zamknij FreeCAD | Brak zawieszenia; po Anuluj dokument bez zmian; zamknięcie nie zostawia procesu `python` w Menedżerze zadań |
| B21 | Usuń bryłę źródłową w trakcie obliczeń | Wynik odrzucony z komunikatem, brak błędu Pythona |
| B22 | Eksport STL/3MF → slicer (PrusaSlicer/Orca/Cura) | Wymiary w mm zgodne, brak błędów siatki |
| B23 | Opcje → Raport diagnostyczny… | Plik w katalogu użytkownika; ścieżki domowe zastąpione `~` |
| B24 | Instalacja makrem `Zainstaluj_SurfaceStudio.FCMacro` na czystym FreeCAD i aktualizacja z 0.8 | Kopia 0.8 w `SurfaceStudio-kopie`; reliefy z 0.8 otwierają się i aktualizują |
| B25 | Wydruk próbki: płytka RGE p = 0,8 / 1,2 / 1,6 mm, głębokość 0,4 mm, FDM 0,4 | Ocena czytelności zębów — podstawa korekty progów ostrzeżeń |
| B26 | Płyta ok. 20 × 20 mm, *Szlif perłowy* (podziałki nie zmieniać) → Nałóż; potem wpisać podziałkę 1 mm → Nałóż | Bez zmiany: podziałka sama ustawia się na 16 mm (profil FDM 0,4) z komunikatem, koła z rowkami na całej ścianie. Przy 1 mm: **bez błędu**, wynik z komunikatem „ustawienia zostały dopasowane: Face…: podziałka 1,00 → ok. 7,6 mm”, ok. 270 tys. trójkątów, plus ostrzeżenie o szczególe drobniejszym niż dysza |
| B27 | Dolny wiersz panelu w jasnym i ciemnym motywie, skalowanie 100% i 150% | „Nałóż wzór na wybrane ściany” pierwszy, większy, zielony, tekst czytelny; ostrzeżenia czytelne w ciemnym motywie |

## Platformy

| System | FreeCAD | Stan |
|---|---|---|
| Windows 11 | 26.3 | 0.6–0.7 sprawdzane przez użytkownika (wskazywanie ścian, molet na tulei); 0.9.0–0.9.2: próby i ocena autora 5 grudnia 2026 (patrz wyniki) — podstawa wydania 1.0.0 |
| Windows 11 | 1.0 | niesprawdzone |
| Linux | dowolna | niesprawdzone w FreeCAD; testy jednostkowe zaliczone (Linux, Python 3.13, bez FreeCAD) |
| macOS | dowolna | niesprawdzone; przygotowano CI (GitHub Actions), jeszcze nieuruchomione |

## Wyniki (do uzupełnienia)

| Nr | Data | System / FreeCAD | Wynik | Uwagi |
|---|---|---|---|---|
| B01 (część) | 2026-12-05 | Windows 11 / FreeCAD 26.3.0 / 0.9.0 | OK z błędem wzoru | Instalacja, środowisko i panel po polsku (język FreeCAD), wskazanie Face6 płyty (Pad 10 mm), relief „Relief — Pad” 134 646 trójkątów, kontrola samoprzecięć bez uwag. Błąd: *Szlif perłowy* przy podziałce 1 mm wyszedł jako ziarno, a część ściany gładka — przyczyny (aliasing, ujemne v) poprawione w 0.9.1, test B26. Uwaga ergonomiczna: przycisk „Nałóż wzór” za mało widoczny — poprawione w 0.9.1, test B27. |
| B26 (wersja 0.9.1) | 2026-12-05 | Windows 11 / FreeCAD 26.3.0 / 0.9.1 | błąd (zgłoszony) | Instalacja 0.9.1, zielony przycisk widoczny, podpis i ostrzeżenie o szczególe drobniejszym niż dysza widoczne. *Szlif perłowy* przy podziałce 1 mm na płycie: okno błędu „wzór wymaga kroku siatki 0,013 mm: ok. 10 168 000 trójkątów… zwiększ podziałkę do ok. 7,5 mm”. Autor: zamiast błędu program ma dopasować ustawienia — zrobione w 0.9.2 (dopasowanie do limitu, podziałka startowa dobierana do wzoru); B26 opisuje nowe oczekiwanie. |
| ocena | 2026-12-05 | Windows 11 / FreeCAD 26.3 / 0.9.2 | akceptacja | Autor: „jestem zadowolony, przygotuj wersję do wydania na gotowo 1.0”. Szczegóły tej próby nie zostały przekazane; B26/B27 dla 0.9.2 i makro A1–A10 nie mają zapisanych wyników. |
| A1–A10 | | | | |
