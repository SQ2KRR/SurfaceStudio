# Surface Studio 1.0 — stan sprawdzenia, znane ograniczenia i dalsze zadania

## Wydanie 1.0.0 — decyzja i stan sprawdzenia

Autor zdecydował 5 grudnia 2026 r. o wydaniu 1.0.0. Podstawa: próby 0.9.0 i 0.9.1 w FreeCAD 26.3 na Windows 11 (instalacja, panel, nakładanie wzorów na ściany, szlif perłowy), poprawki znalezionych błędów w 0.9.1–0.9.2 i ocena autora po 0.9.2 („jestem zadowolony”). Poniżej to, czego wydanie **nie** obejmuje sprawdzeniem — warto to wiedzieć przed zgłoszeniem błędu albo publikacją.

| Obszar | Stan |
|---|---|
| Windows 11, FreeCAD 26.3 | używany przez autora; pełna lista prób z `PROBY_W_FREECAD.md` (makro A1–A10, B01–B27) nie została formalnie odhaczona |
| FreeCAD 1.0 – 26.2, Linux, macOS | niesprawdzone w FreeCAD; testy jednostkowe zaliczone na Linuksie (bez FreeCAD); CI dla trzech systemów przygotowane, uruchomi się po utworzeniu repozytorium |
| Tłumaczenia | polski kompletny, angielski źródłowy, niemiecki 89%, 13 języków 45% (główny interfejs) — poza polskim niezweryfikowane przez rodzimych użytkowników; brakujące napisy po angielsku |
| Ściany B-spline i obrotowe | eksperymentalne |
| Przykłady FCStd | brak (wymagają FreeCAD); są STL/3MF z procesu roboczego i parametry JSON |
| Publikacja | dane do uzupełnienia przez autora (e-mail, repozytorium) — `narzedzia/dane_publikacji.py`, instrukcja w `WYDANIE.md` |

## Ograniczenia znane

**Integracja z FreeCAD**
- Relief jest siatką (`Mesh::FeaturePython`), nie bryłą BREP. Dalsze operacje Part Design wykonuje się na bryle źródłowej, a relief aktualizuje. Dodatek nie wymusza konwersji siatki na BREP.
- Wykrywanie nieaktualności porównuje podpis całej bryły — zmiana ściany bez reliefu też oznacza relief jako nieaktualny (bezpieczna nadgorliwość).
- Nazwy topologiczne FreeCAD (`getElementMappedName`) są używane, jeśli są dostępne; zachowanie w prawdziwym FreeCAD niesprawdzone. Bez nich działa dopasowanie geometryczne.
- Maska ze szkicu jest zapamiętywana jako kontur w chwili kliknięcia „Ze szkicu” — późniejsza zmiana szkicu nie aktualizuje maski samoczynnie.
- Kopia reliefu wskazuje tę samą bryłę źródłową; aktualizacja kopii i oryginału daje ten sam wynik.

**Geometria**
- Molet dokładny na ścianach istniejących brył: tylko płaskie i walcowe, bez drugiego wzoru, masek i stref. W pasie wybiegu profil jest dokładny w przybliżeniu (faza liniowa między wierzchołkami). Na pozostałych ścianach molet jest próbkowany siatką (krok ≤ podziałka/8) — wierzchołki zębów lekko zaokrąglone.
- Stożek, kula, torus: wzór zmienia skalę z promieniem; na kuli zagęszczenie przy biegunach. Brak przejść liczby powtórzeń.
- Ściany dowolne (B-spline, obrotowe) — **eksperymentalne**: metryka uśredniona, sprawdzone tylko na atrapie powierzchni.
- Na granicy dwóch wybranych ścian relief wygasa do zera (wzór nie przechodzi ciągle przez krawędź).
- Strefy są prostokątami w rozwinięciu ściany (zakresy U/V), nie dowolnymi obszarami — do dowolnych kształtów służy maska ze szkicu lub obrazu.
- Wykrywanie otworów: pętla brzegu krótsza niż połowa najdłuższej. Na ścianie z kilkoma podobnej długości brzegami (np. pierścień) gładki pas nie zostanie założony.
- Kontrola samoprzecięć pomija pary trójkątów ze wspólnym wierzchołkiem (obejmuje je kontrola orientacji). Grubość ścianki pod reliefem wgłębnym kontroluje tylko „dopuszczalne wgłębienie”.
- Nie deklarujemy zgodności z DIN 82; oznaczenia RAA…RKV są orientacyjne.

**Wzory z drobnym szczegółem**
- 35 wzorów wymaga gęstszej siatki niż podziałka/8 (`wzory.PROBKI`). Przy małej podziałce na dużej ścianie program powiększa wzór (lub zgrubia siatkę), aby zmieścić się w limicie 400 tys. trójkątów, i mówi o tym — wynik ma wtedy inną podziałkę niż wpisana („naciągnięty”, ale bez błędu). Szlif perłowy na ścianie 40 × 40 mm zmieści się od ok. 15 mm, a do druku dyszą 0,4 mm potrzebuje 16 mm.
- Reguła 0,3 kontrastu jest kompromisem: przy niej wzory losowe (piaskowanie, tynk) mogą jeszcze lekko zmieniać charakter ziarna; ostrzejszy próg zwiększyłby siatki 2–4×.
- Dokumenty z 0.9.0: relief z drobnym wzorem po aktualizacji ma gęstszą siatkę albo — gdy nie mieści się w limicie — większą podziałkę (z komunikatem).

**Wydajność** (pomiary: `TESTY_I_POMIARY.md`)
- Podział siatki w numpy (4,3× szybciej niż w czystym Pythonie); bez numpy działa wolniejsza ścieżka.
- Wysokości wzoru liczone równolegle od 40 000 punktów; zysk zależy od liczby rdzeni i kosztu startu procesów (Windows: spawn).
- GPU nie jest używane: żaden etap tego nie uzasadnia, a wymagałoby zależności od sterowników konkretnego producenta. Moduł natywny (C) nie został dodany — po numpy największe etapy to ocena wysokości (rozproszona na procesy) i kontrola samoprzecięć; kompilacja dla trzech systemów nie jest uzasadniona zmierzonym zyskiem.
- Wczytanie wyniku do dokumentu (`Mesh.Mesh`) i rysowanie odbywają się w wątku GUI; czas w FreeCAD dla 400 tys. trójkątów niezmierzony.
- Limit 400 tys. trójkątów na relief.

**Interfejs**
- Zrzuty panelu w dokumentacji są narysowane poza FreeCAD (Qt offscreen, atrapy). W FreeCAD 26.3 autor pracował z panelem w ciemnym motywie; skalowanie HiDPI i motyw jasny w FreeCAD niesprawdzone.
- Długie nazwy wzorów w galerii są skracane (pełna nazwa w dymku i w opisie wzoru).
- Profil druku nie uwzględnia orientacji wydruku ani przewieszeń wynikających z położenia ściany.

## Dalsze zadania (po 1.0)

1. Publikacja według `WYDANIE.md` (dane autora, repozytorium, CI, zgłoszenie do indeksu po decyzji autora).
2. Makro prób `Proby_SurfaceStudio.FCMacro` na FreeCAD 26.3 i FreeCAD 1.0 (Windows), potem Linux; zgłoszenia użytkowników.
3. Weryfikacja tłumaczeń przez rodzimych użytkowników (np. Crowdin lub forum); dymki co najmniej po niemiecku.
4. Wydruk próbek — korekta progów ostrzeżeń i tabeli minimalnych podziałek.
5. Przykłady FCStd z prawdziwego FreeCAD.
6. Rozwój: molet dokładny na stożku; maska ze szkicu śledząca zmiany szkicu; ciągłe przejście wzoru przez krawędź między ścianami; profil druku z orientacją.
