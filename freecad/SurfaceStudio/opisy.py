# SPDX-License-Identifier: MIT
"""Teksty pomocy (PL/EN) bez zależności od Qt i FreeCAD: kontrolki P12, opisy wzorów, pola struktur 3MF.

Pary (polski, angielski); wybór języka przy wyświetleniu (precision_ui.tlumacz). Kompletność
sprawdzają testy (test_p11o, test_p12_panel).
"""

# ---------------------------------------------------------------- kontrolki panelu (P12)

TEKSTY_P12 = {
    'tryby': ('Gdzie trafi wzór. Na ścianach: relief na wskazanych ścianach istniejącej bryły (bryła się nie zmienia). '
              'Nowa bryła: samodzielny walec, tuleja, płytka, stożek lub kula z wzorem. Struktury 3MF: osobne, '
              'splecione elementy przestrzenne (wymagają przygotowanego Pythona).',
              'Where the pattern goes. On faces: a relief on picked faces of an existing solid (the solid is not changed). '
              'New solid: a standalone cylinder, sleeve, plate, cone or sphere with the pattern. 3MF structures: separate '
              'interlaced spatial parts (need a prepared Python).'),
    'kategoria': ('Rodzina wzorów; liczba w nawiasie to liczba wzorów. „Wszystkie wzory” pokazuje całą bibliotekę.',
                  'Pattern family; the number is how many patterns it has. “All patterns” shows the whole library.'),
    'szukaj': ('Filtruje wzory po nazwie (polskiej lub angielskiej), rodzinie i kodzie; wielkość liter i ogonki nie mają znaczenia. '
               'Przykład: „cegla”, „węzeł”, „splot”.',
               'Filters patterns by name (Polish or English), family and code; case and accents are ignored. '
               'Example: “brick”, “knot”, “weave”.'),
    'lista': ('Kliknij miniaturę, aby wybrać wzór. Miniatura i podgląd obok pokazują to samo pole wysokości, z którego powstaje '
              'geometria (jasne = wyżej). Formularz poniżej pokazuje tylko ustawienia działające dla tego wzoru. '
              'Obraz (PNG, JPG, SVG) można też przeciągnąć na panel.',
              'Click a thumbnail to pick a pattern. The thumbnail and the preview show the same height field the geometry is built '
              'from (light = higher). The form below shows only the settings that apply to this pattern. You can also drop an image '
              '(PNG, JPG, SVG) onto the panel.'),
    'mapa_przycisk': ('Wczytuje obraz PNG, JPG, BMP lub SVG: jasność staje się wysokością. Przy wzorze „Obraz na całą ścianę” obraz '
                      'pokrywa jedną ścianę z zachowaniem proporcji; przy „Mapa wysokości” powtarza się co podziałkę jak kafel. '
                      'Obraz możesz też przeciągnąć na panel. Obraz jest zapisywany w dokumencie (do 1 MB).',
                      'Loads a PNG, JPG, BMP or SVG image: brightness becomes height. With “Image over the whole face” the image covers one '
                      'face keeping its proportions; with “Height map” it repeats every pitch like a tile. You can also drop the image onto '
                      'the panel. The image is stored in the document (up to 1 MB).'),
    'obraz_wypelnienie': ('Jaką część ściany zajmuje obraz (w %, po dłuższym dopasowanym boku). 100% — obraz dotyka krawędzi ściany, '
                          'mniej — wokół zostaje gładki margines. Proporcje obrazu są zawsze zachowane.',
                          'How much of the face the image covers (%, along the fitted side). 100% — the image touches the face edges, '
                          'less — a smooth margin remains around it. The image proportions are always kept.'),
    'obraz_obrot': ('Obraca obraz na ścianie o 90°, 180° lub 270°. Kierunek „do góry” zależy od parametryzacji ściany w FreeCAD — '
                    'jeśli po podglądzie obraz leży bokiem, zmień obrót.',
                    'Rotates the image on the face by 90°, 180° or 270°. Which way is “up” depends on the FreeCAD face parametrisation — '
                    'if the preview shows the image sideways, change the rotation.'),
    'obraz_lustro': ('Odbija obraz lustrzanie. Włącz, gdy napis lub logo wychodzi odwrócone (zależy od zwrotu ściany).',
                     'Mirrors the image. Turn on when text or a logo comes out reversed (depends on the face orientation).'),
    'dolaczaj': ('Włączone: nowe ściany dołączają do istniejącego reliefu bryły (każda z własnym wzorem), wcześniejsze zostają. '
                 'Wyłączone: powstaje nowy relief tylko z bieżącego wyboru.',
                 'On: new faces join the existing relief of the solid (each with its own pattern), earlier ones stay. '
                 'Off: a new relief is made from the current selection only.'),
    'grupa_wiecej': ('Rzadziej potrzebne ustawienia: drugi wzór, strefy i maski, pochylenie, krok siatki, profil drukarki, kontrola '
                     'samoprzecięć, limit czasu i środowisko Pythona. Zwinięcie nie wyłącza żadnej opcji.',
                     'Less frequent settings: second pattern, zones and masks, lean, mesh step, printer profile, self-intersection '
                     'check, time limit and Python environment. Collapsing does not switch anything off.'),
    'pola.krok': ('Najdłuższa krawędź siatki na ścianie (mm). Mniejszy krok — ostrzejsze szczegóły, więcej trójkątów i dłuższe liczenie. '
                  'Wzór z drobnym szczegółem może wymagać gęstszej siatki. Gdy wynik przekroczyłby 400 000 trójkątów, silnik '
                  'zwiększa krok lub podziałkę i podaje w komunikacie wartości zadane i użyte.',
                  'Longest mesh edge on the face (mm). Smaller — sharper details, more triangles, longer computation. A pattern with '
                  'fine detail may need a denser mesh. If the result would exceed 400,000 triangles, the engine increases the step '
                  'or pitch and reports the requested and used values.'),
    'podpowiedzi': ('Pokazuje pole objaśnień w dole doku i rozszerzone dymki. Wyłączenie zostawia krótkie dymki.',
                    'Shows the explanation box at the bottom of the dock and extended tooltips. Off leaves short tooltips.'),
    'zestawy_przycisk': ('Zapisane zestawy nastaw: zastosuj, zapisz bieżące, importuj lub eksportuj bibliotekę. Zestaw zmienia tylko '
                         'panel; geometria zmienia się po ponownym nałożeniu wzoru.',
                         'Saved presets: apply, save current, import or export the library. A preset changes only the panel; '
                         'the geometry changes after applying the pattern again.'),
    'opcje': ('Język interfejsu, przywrócenie ustawień domyślnych, raport diagnostyczny i pełny opis ustawień.',
              'Interface language, default settings, diagnostic report and the full settings guide.'),
    'dodaj_strefe_przycisk': ('Dodaje strefę z własnym wzorem i wysokością. Granice U/V wpisz w procentach rozwinięcia ściany.',
                              'Adds a zone with its own pattern and height. Enter the U/V limits in percent of the face extent.'),
    'usun_strefe_przycisk': ('Usuwa zaznaczony wiersz strefy (albo ostatni). Nie usuwa ściany z dokumentu.',
                             'Removes the selected zone row (or the last one). Does not delete a face from the document.'),
    'maska_usun_przycisk': ('Usuwa maskę z ustawień; wzór znów obejmie całą ścianę.', 'Removes the mask; the pattern covers the whole face again.'),
    'precision.motyw': ('Kolorystyka panelu (wspólna dla dodatków STUDIO); nie wpływa na model.', 'Panel colours (shared by STUDIO add-ons); does not affect the model.'),
    'precision.gestosc': ('Odstępy i wysokość kontrolek; nie wpływa na model.', 'Control spacing and height; does not affect the model.'),
}


# ---------------------------------------------------------------- opisy wzorów bez wpisu w pomoc.OPISY_WZOROW

OPISY = {
    'proste': ('Proste rowki wzdłuż osi — najprostszy uchwyt na pokrętle.', 'Straight grooves along the axis — the simplest knob grip.'),
    'skosne_prawe': ('Skośne rowki w prawo, jak gwint o dużym skoku.', 'Right-hand diagonal grooves, like a coarse thread.'),
    'skosne_lewe': ('Skośne rowki w lewo.', 'Left-hand diagonal grooves.'),
    'romby': ('Wypukłe romby z dwóch rodzin rowków — klasyczny chwyt.', 'Raised diamonds from two groove families — a classic grip.'),
    'romby_wklesle': ('Wklęsłe romby: gładsza w dotyku odmiana chwytu.', 'Recessed diamonds: a smoother-feeling grip.'),
    'kratka': ('Wypukła kratka prostokątna.', 'Raised square grid.'),
    'kratka_wklesla': ('Wklęsła kratka prostokątna.', 'Recessed square grid.'),
    'komorki': ('Okresowe komórki o miękkich krawędziach (wzór trójkierunkowy).', 'Periodic cells with soft edges (three-way pattern).'),
    'punkty': ('Półkule w siatce kwadratowej — chwyt antypoślizgowy.', 'Hemispheres on a square grid — an anti-slip grip.'),
    'piramidy': ('Ostrosłupy w siatce kwadratowej.', 'Pyramids on a square grid.'),
    'stozki': ('Stożki w siatce kwadratowej.', 'Cones on a square grid.'),
    'pierscienie': ('Pierścienie w siatce kwadratowej.', 'Rings on a square grid.'),
    'ryfle': ('Zaokrąglone żłobki (kanelury), jak na kolumnie.', 'Rounded flutes, like on a column.'),
    'jodelka': ('Jodełka: zygzak równoległych pasów.', 'Herringbone: a zigzag of parallel bands.'),
    'szachownica': ('Szachownica z wypukłych i wklęsłych pól.', 'Checkerboard of raised and recessed squares.'),
    'cegly': ('Drobne cegiełki z fugami.', 'Small bricks with mortar joints.'),
    'plaster_miodu_regularny': ('Regularne sześciokąty w płaskim rozwinięciu; podziałka to odstęp środków komórek.',
                                'Regular hexagons in the developed plane; the pitch is the cell-centre spacing.'),
    'szesciokaty': ('Dawny wariant plastra miodu (zachowany dla starszych dokumentów; komórki lekko wydłużone).',
                    'Legacy honeycomb (kept for older documents; cells slightly elongated).'),
    'trojkaty': ('Faliste pole trójkątne.', 'Wavy triangular field.'),
    'splot': ('Dawny „splot”: falista kratka (nie osobne nitki). Prawdziwe sploty są w rodzinie Tkaniny.',
              'Legacy “weave”: a wavy grid (not separate threads). Real weaves are in the Fabrics family.'),
    'twill': ('Dawny „skośny”: ukośne fale. Prawdziwy splot skośny 2/2 jest w rodzinie Tkaniny.',
              'Legacy “twill”: diagonal waves. A real 2/2 twill is in the Fabrics family.'),
    'spirale': ('Spirale w kaflach.', 'Spirals in tiles.'),
    'krzyze': ('Krzyże w siatce kwadratowej.', 'Crosses on a square grid.'),
    'rozety': ('Drobne rozety z płatkami.', 'Small petal rosettes.'),
    'oczka': ('Oczka — pierścienie z otworem pośrodku.', 'Eyelets — rings with a hole in the centre.'),
    'fale': ('Interferencja dwóch fal — miękka, organiczna faktura.', 'Interference of two waves — a soft organic texture.'),
    'labirynt': ('Falisty labirynt o ostrych zboczach.', 'Wavy maze with sharp slopes.'),
    'gyroid': ('Relief inspirowany powierzchnią gyroidy.', 'Relief inspired by the gyroid surface.'),
    'voronoi': ('Krawędzie komórek Voronoia — siatka nieregularnych żeber. Zależy od ziarna.', 'Voronoi cell edges — an irregular rib network. Depends on the seed.'),
    'voronoi_komorki': ('Wypukłe komórki Voronoia z rowkami. Zależy od ziarna.', 'Raised Voronoi cells with grooves. Depends on the seed.'),
    'perlin': ('Szum gradientowy — łagodne nierówności. Zależy od ziarna.', 'Gradient noise — gentle unevenness. Depends on the seed.'),
    'fraktal': ('Szum fraktalny (kilka skal) — faktura jak odlew piaskowy. Zależy od ziarna.', 'Fractal noise (several scales) — a sand-cast look. Depends on the seed.'),
    'kwazikrysztal': ('Kwazikryształ pięciokrotny — wzór uporządkowany, ale nieokresowy.', 'Fivefold quasicrystal — ordered but non-periodic.'),
    'fibonacci': ('Spirala logarytmiczna o złotej proporcji.', 'Logarithmic spiral of the golden ratio.'),
    'turing': ('Wzór reakcji-dyfuzji (Turinga) — plamy i paski jak na skórze zwierząt. Zależy od ziarna.', 'Reaction–diffusion (Turing) — spots and stripes like animal skin. Depends on the seed.'),
    'moire': ('Mora z dwóch nałożonych fal.', 'Moiré of two overlapping waves.'),
    'szum_falowy': ('Nieregularne fale. Zależy od ziarna.', 'Irregular waves. Depends on the seed.'),
    'pasy_wirujace': ('Wirujące pasy.', 'Swirling bands.'),
    'luski': ('Stylizowane łuski w rzędach.', 'Stylised scales in rows.'),
    'skora': ('Skóra ziarnista. Zależy od ziarna.', 'Grained leather. Depends on the seed.'),
    'kora': ('Kora drzewa — pionowe spękania. Zależy od ziarna.', 'Tree bark — vertical cracks. Depends on the seed.'),
    'drewno': ('Słoje drewna. Zależy od ziarna.', 'Wood grain. Depends on the seed.'),
    'mlotek': ('Wykończenie młotkowe — płytkie wgniecenia. Zależy od ziarna.', 'Hammered finish — shallow dents. Depends on the seed.'),
    'rekin': ('Ryblety inspirowane skórą rekina — drobne żeberka.', 'Sharkskin-inspired riblets — fine ribs.'),
    'papilarne': ('Linie papilarne.', 'Fingerprint lines.'),
    'koral': ('Stylizowany koral. Zależy od ziarna.', 'Stylised coral. Depends on the seed.'),
    'kamienie': ('Otoczaki. Zależy od ziarna.', 'Pebbles. Depends on the seed.'),
    'wydmy': ('Wydmy — długie łagodne grzbiety.', 'Dunes — long gentle ridges.'),
    'filotaksja': ('Guzki ułożone złotym kątem jak w słoneczniku; na walcu spirale Fibonacciego.', 'Bumps placed at the golden angle like a sunflower; Fibonacci spirals on a cylinder.'),
    'truchet': ('Kafle Truchet — łuki łączące się w losowe ścieżki. Zależy od ziarna.', 'Truchet tiles — arcs joining into random paths. Depends on the seed.'),
    'hilbert': ('Krzywa Hilberta 8×8 w jednym kaflu: podziałka 8 mm daje kanał co 1 mm.', 'Hilbert curve 8×8 in one tile: an 8 mm pitch gives a 1 mm channel.'),
    'gwiazdy': ('Gwiazdy ośmioramienne z obrysem.', 'Outlined eight-pointed stars.'),
    # Majowie: autorskie kompozycje inspirowane sztuką Mezoameryki, nie odwzorowania konkretnych glifów.
    'majowie_maska': ('Maska stylizowana na kamienną rzeźbę Majów (kompozycja autorska).', 'Mask styled after Maya stone carving (original composition).'),
    'majowie_schody': ('Świątynia schodkowa w reliefie.', 'Stepped temple in relief.'),
    'majowie_meander': ('Zwój — spirala prostokątna.', 'Scroll — a rectangular spiral.'),
    'majowie_wezowy': ('Fryz geometryczny o rytmie łusek węża.', 'Geometric frieze with a serpent-scale rhythm.'),
    'majowie_stela': ('Stela z ramą i motywem centralnym.', 'Stela with a frame and a central motif.'),
    'majowie_sloneczny': ('Motyw słoneczny w ramie schodkowej.', 'Sun motif in a stepped frame.'),
    'majowie_waz_pierzasty': ('Pierzasty wąż z głową i okiem.', 'Feathered serpent with a head and an eye.'),
    'majowie_waz_podwojny': ('Dwa węże zwrócone ku sobie.', 'Two serpents facing each other.'),
    'majowie_waz_kanciasty': ('Wąż z kanciastych odcinków.', 'Serpent made of angular segments.'),
    'majowie_jaguar': ('Maska jaguara w ramie.', 'Jaguar mask in a frame.'),
    'majowie_mozaika': ('Mozaika kamienna ze schodkowych pól.', 'Stone mosaic of stepped fields.'),
    'majowie_krzyz': ('Krzyż schodkowy.', 'Stepped cross.'),
    'majowie_oko': ('Kamienne oko — motyw pojedynczy.', 'Stone eye — a single motif.'),
    'majowie_ptak': ('Stylizowany ptak.', 'Stylised bird.'),
    'majowie_greka': ('Greka schodkowa — ciągły pas.', 'Stepped fret — a continuous band.'),
    'majowie_pasy': ('Bordiura z pasów geometrycznych.', 'Border of geometric bands.'),
    'majowie_romby': ('Romby jak na tkaninie.', 'Diamonds as on woven textiles.'),
    'majowie_rozeta': ('Monument radialny — tarcza z promieniami.', 'Radial monument — a disc with rays.'),
    'majowie_glify_pas': ('Pas prostokątnych pól „glifów” (kompozycja autorska, nie zapis językowy).', 'Band of rectangular “glyph” fields (original composition, not a script).'),
    'majowie_kamien': ('Fryz kamienny z ciosów.', 'Stone frieze of ashlar blocks.'),
    'celtycki_dwa': ('Plecionka dwupasmowa.', 'Two-strand braid.'),
    'celtycki_trzy': ('Plecionka trójpasmowa.', 'Three-strand braid.'),
    'celtycki_cztery': ('Plecionka czteropasmowa.', 'Four-strand braid.'),
    'celtycki_wezel': ('Węzeł bez końca.', 'Endless knot.'),
    'celtycki_pierscienie': ('Splecione pierścienie.', 'Linked rings.'),
    'celtycki_trojlistny': ('Węzeł z trzech pętli.', 'Three-loop knot.'),
    'celtycki_triskele': ('Potrójna spirala (triskelion).', 'Triple spiral (triskelion).'),
    'celtycki_romb': ('Przeplot rombowy.', 'Diamond interlace.'),
    'celtycki_trefl': ('Zamknięty węzeł trójlistny (trefl).', 'Closed trefoil knot.'),
    'celtycki_pieciolistny': ('Węzeł pięciolistny.', 'Cinquefoil knot.'),
    'celtycki_rozetowy': ('Węzeł rozetowy.', 'Rosette knot.'),
    'celtycki_mandel': ('Medalion ze splecionych okręgów.', 'Medallion of interlaced circles.'),
    'celtycki_bordiura': ('Bordiura przeplatana — pas ozdobny.', 'Interlaced border — a decorative band.'),
    'celtycki_ramka': ('Kwadratowa rama z węzłami.', 'Square frame with knots.'),
    'celtycki_plecionka': ('Ciągła plecionka po przekątnych: pasma na przemian nad i pod, szczelina przy każdym przejściu pod spodem.',
                           'Continuous diagonal plaitwork: strands alternate over and under, with a gap at every under-crossing.'),
    'celtycki_pas': ('Poziome pasy plecionki odbijające się od niewidocznych granic — bordiury na walcu lub płytce.',
                     'Horizontal braided bands bouncing off invisible borders — borders for a cylinder or plate.'),
    'celtycki_kwadrat': ('Zamknięte węzły w kwadratach 3×3: każdy kafel to osobny węzeł z czytelnym nad/pod.',
                         'Closed knots in 3×3 squares: each tile is a separate knot with clear over/under.'),
    'celtycki_krzyz': ('Węzły czteropętlowe: kwadrat z krzyżem przerw w środku.', 'Four-loop knots: a square with a cross of breaks inside.'),
    'splot_plocienny': ('Splot płócienny: każda nitka na przemian nad i pod. Nitki okrągłe, ze szczeliną — czytelny na wydruku.',
                        'Plain weave: each thread alternately over and under. Round threads with gaps — readable when printed.'),
    'splot_koszykowy': ('Splot panama 2×2: pary nitek jak w koszyku.', 'Hopsack 2×2: pairs of threads, like a basket.'),
    'splot_skosny': ('Splot skośny 2/2: ukośne prążki jak w drelichu.', 'Twill 2/2: diagonal ribs like drill fabric.'),
    'splot_jodelkowy': ('Jodełka tkana: skośne prążki zmieniają kierunek co cztery nitki. Wymaga większej podziałki.',
                        'Herringbone weave: twill ribs change direction every four threads. Needs a larger pitch.'),
    'splot_atlasowy': ('Atłas: długie flotowania osnowy dają gładką, połyskliwą powierzchnię.', 'Satin: long warp floats give a smooth, glossy surface.'),
    'meander_grecki': ('Meander grecki — ciągła linia schodkowa w pasach.', 'Greek key meander — a continuous stepped line in bands.'),
    'gilosz_liniowy': ('Gilosz liniowy: dwie rodziny fal tworzą przeplatające się wstęgi, jak na tarczy zegarka. Potrzebuje dużej podziałki.',
                       'Linear guilloché: two wave families form interlacing ribbons, like a watch dial. Needs a large pitch.'),
    'gilosz_rozeta': ('Rozeta giloszowa w każdym kaflu: falujące pierścienie. Bardzo drobna — podziałka co najmniej kilkanaście mm (FDM).',
                      'Guilloché rosette in each tile: undulating rings. Very fine — use a pitch of at least ~15 mm (FDM).'),
    'fale_seigaiha': ('Seigaiha: zachodzące półkola z koncentrycznymi pierścieniami (tradycyjny wzór japoński „fale morza”).',
                      'Seigaiha: overlapping semicircles with concentric rings (traditional Japanese “ocean waves”).'),
    'asanoha': ('Asanoha: trójkąty równoboczne podzielone na „liście konopi”; fasety rozdzielone rowkami. Okres w pionie √3 podziałki.',
                'Asanoha: equilateral triangles divided into “hemp leaves”; facets separated by grooves. Vertical period √3 pitches.'),
    'shippo': ('Shippō: zachodzące okręgi tworzą soczewki i gwiazdki.', 'Shippō: overlapping circles form lenses and stars.'),
    'gwiazda_krzyz': ('Gwiazda i krzyż: ośmioramienne gwiazdy z lekko wypukłym środkiem; krzyże powstają między nimi.',
                      'Star and cross: eight-pointed stars with a slightly raised centre; crosses form between them.'),
    'rozeta_szesciolistna': ('Rozeta sześciopłatkowa kreślona cyrklem — motyw znany m.in. z ciesiołki i snycerki ludowej.',
                             'Compass-drawn six-petal rosette — a motif known from folk carpentry and carving.'),
    'maswerk': ('Maswerk gotycki: czwórliść w okręgu, żebra wypukłe, pola wgłębione.', 'Gothic tracery: a quatrefoil in a circle, raised ribs, recessed fields.'),
    'wachlarze_deco': ('Wachlarze art déco: zachodzące łuki z promieniami.', 'Art Deco fans: overlapping arcs with rays.'),
    'obraz_sciana': ('Twój obraz (PNG, JPG, SVG) raz na całej ścianie, z zachowaniem proporcji: jasne = wyżej. Przeciągnij plik na panel '
                     'albo użyj przycisku „Wybierz obraz…”. Dobre do logo, napisów i emblematów.',
                     'Your image (PNG, JPG, SVG) once over the whole face, keeping proportions: light = higher. Drop the file onto the '
                     'panel or use “Choose image…”. Good for logos, lettering and emblems.'),
}


# ---------------------------------------------------------------- struktury 3MF (z P11o)

POLA = {
    'Width': ('Szerokość obszaru w mm.', 'Area width in mm.'),
    'Height': ('Wysokość lub długość obszaru w mm, zależnie od konstrukcji.', 'Area height or length in mm, depending on construction.'),
    'Depth': ('Głębokość prostopadłościanu w mm.', 'Cuboid depth in mm.'),
    'Radius': ('Promień, nie średnica. Średnica wynosi dwa razy tyle.', 'Radius, not diameter. Diameter is twice this value.'),
    'Bottom radius': ('Promień podstawy stożka.', 'Radius at the cone base.'),
    'Top radius': ('Promień górnej podstawy stożka.', 'Radius at the top of the cone.'),
    'Straight length': ('Długość prostego odcinka przed zaokrągleniem.', 'Length of the straight portion before the fillet.'),
    'Fillet radius': ('Promień łuku zaokrąglenia.', 'Radius of the fillet arc.'),
    'Fillet angle': ('Kąt łuku zaokrąglenia w stopniach.', 'Fillet arc angle in degrees.'),
    'Loop radius': ('Promień pętli lub ogniwa, a nie grubość włókna.', 'Loop or link radius, not strand thickness.'),
    'Columns': ('Liczba kolumn powtarzanych elementów. Więcej kolumn zwiększa rozmiar i koszt obliczeń.', 'Number of repeated columns. More columns increase size and computation.'),
    'Rows': ('Liczba rzędów powtarzanych elementów.', 'Number of repeated rows.'),
    'Links': ('Liczba ogniw w łańcuchu.', 'Number of links in the chain.'),
    'Neutral cube side': ('Bok kostki odniesienia koszyka; nie jest to grubość włókna.', 'Reference cube side of the basket, not strand thickness.'),
    'Bend radius': ('Promień zagięcia. Zbyt mały może zmniejszyć luz lub spowodować kolizję.', 'Bend radius. Too small may reduce clearance or cause a collision.'),
    'First bend radius': ('Promień pierwszego zagięcia.', 'Radius of the first bend.'),
    'Second bend radius': ('Promień drugiego zagięcia.', 'Radius of the second bend.'),
    'First bend angle': ('Kąt pierwszego zagięcia; znak określa kierunek.', 'First bend angle; sign determines direction.'),
    'Second bend angle': ('Kąt drugiego zagięcia; znak określa kierunek.', 'Second bend angle; sign determines direction.'),
    'Distance between bends': ('Odległość między zagięciami w rozwinięciu.', 'Distance between bends in the developed layout.'),
    'Pitch': ('Odległość powtarzania wzoru. Większa podziałka zwykle oznacza mniej elementów.', 'Pattern repeat distance. Larger pitch usually means fewer elements.'),
    'Band width': ('Szerokość pasma w płaszczyźnie wzoru.', 'Band width in the pattern plane.'),
    'Feature width': ('Szerokość elementu wzoru, nie całej komórki.', 'Feature width, not the full cell.'),
    'Thickness': ('Grubość przestrzennego elementu. Nie jest wysokością przeplotu.', 'Spatial element thickness, not weave amplitude.'),
    'Weave amplitude': ('Wysokość odchylenia przeplatanych pasm od ich płaszczyzny odniesienia.', 'Height of weave deviation from its reference plane.'),
    'Base thickness': ('Grubość podłoża pod strukturą.', 'Thickness of the supporting base.'),
    'Clearance above base': ('Odstęp między przeplotem a podłożem.', 'Clearance between weave and base.'),
    'Base margin': ('Szerokość obrzeża podłoża poza wzorem.', 'Width of the base margin outside the pattern.'),
    'Tooth depth': ('Głębokość zęba w konturze elementu Y, nie wysokość reliefu.', 'Tooth depth in the Y element outline, not relief height.'),
    'Tile separation': ('Luz między sąsiednimi kaflami intarsji.', 'Clearance between adjacent inlay tiles.'),
    'Pocket depth': ('Głębokość gniazd intarsji w podłożu.', 'Depth of inlay pockets in the base.'),
    'Raised height': ('Wysunięcie intarsji ponad powierzchnię podłoża.', 'Inlay protrusion above the base surface.'),
    'Clearance before bending': ('Luz w rozwinięciu przed zagięciem; po zagięciu może być inny.', 'Clearance before bending; it may differ after bending.'),
    'Bridge width': ('Szerokość mostka łączącego elementy.', 'Width of the bridge joining elements.'),
    'Extra clearance allowance (0 = off)': ('Dodatkowa rezerwa luzu podczas kompensacji zagięcia. Zero ją wyłącza.', 'Extra clearance allowance during bend compensation. Zero disables it.'),
    'Vertical crossing clearance': ('Pionowy odstęp pasm na skrzyżowaniu.', 'Vertical clearance between crossing bands.'),
    'Strand radius': ('Promień przekroju włókna; jego średnica jest dwukrotnie większa.', 'Strand cross-section radius; its diameter is twice this value.'),
    'Clearance': ('Zadany odstęp między elementami; nie gwarantuje swobodnego ruchu po wydruku.', 'Requested gap between elements; does not guarantee movement after printing.'),
    'Scale length': ('Długość jednej łuski.', 'Length of one scale.'),
    'Scale width': ('Szerokość jednej łuski.', 'Width of one scale.'),
}

KONSTRUKCJE = {
    'plytka': ('Płaski obszar z powtarzalnych elementów. Wybierz profil wzoru.', 'Flat area of repeated elements. Select a pattern profile.'),
    'prostopadloscian': ('Struktura na ścianach prostopadłościanu.', 'Structure mapped onto cuboid faces.'),
    'walec': ('Struktura na obwodzie walca.', 'Structure on a cylinder circumference.'),
    'stozek': ('Struktura na powierzchni stożka ściętego.', 'Structure on a truncated cone.'),
    'zaokraglenie': ('Struktura na profilu prostym połączonym z łukiem.', 'Structure on a straight profile joined to an arc.'),
    'splot_trojkierunkowy': ('Przeplot pasm w trzech kierunkach.', 'Weave with bands in three directions.'),
    'petle': ('Przeplatane pętle przestrzenne.', 'Interlaced spatial loops.'),
    'lancuch': ('Szereg połączonych ogniw.', 'Series of linked rings.'),
    'luski': ('Zachodzące na siebie przestrzenne łuski.', 'Overlapping spatial scales.'),
    'kolczuga': ('Siatka połączonych pierścieni.', 'Mesh of linked rings.'),
    'koszyk': ('Zamknięty koszyk o układzie kostki, z wieloma włóknami.', 'Closed cube basket with multiple strands.'),
    'przeplot_y': ('Przestrzenny przeplot pasm o układzie Y.', 'Spatial weave of Y-arranged bands.'),
    'przeplot_y_giety': ('Przeplot Y z dwoma zagięciami.', 'Y weave with two bends.'),
    'siec_y': ('Ciągłe sieci pasm Y z pionowym luzem na skrzyżowaniach.', 'Continuous Y networks with vertical crossing clearance.'),
    'siec_y_gieta': ('Ciągła sieć Y odwzorowana na zagiętym profilu.', 'Continuous Y network mapped onto a bent profile.'),
    'gesty_ciagly_y': ('Gęsty układ ciągłych elementów Y z mostkami.', 'Dense arrangement of continuous Y elements with bridges.'),
    'gesty_ciagly_y_giety': ('Gęsty układ Y z zagięciami i opcją kompensacji luzu.', 'Dense Y layout with bends and optional clearance compensation.'),
    'gesty_ciagly_y_wieloosiowy': ('Gęsty układ Y z dwoma zagięciami w różnych osiach.', 'Dense Y layout with bends around different axes.'),
    'intarsja_y': ('Osobne kafle Y osadzone w gniazdach podłoża.', 'Separate Y tiles seated in base pockets.'),
    'intarsja_y_gieta': ('Intarsja Y na zagiętym podłożu.', 'Y inlay on a bent base.'),
    'przeplot_y_podparty': ('Przeplot Y nad podłożem z zadanym odstępem.', 'Y weave above a base with specified clearance.'),
    'przeplot_y_podparty_giety': ('Przeplot Y z podłożem i zagięciami.', 'Y weave with base and bends.'),
}

STRUKTURY_STALE = {
    'profil': ('Profil komórki dla płytki lub prostopadłościanu.', 'Cell profile for flat panel or cuboid.'),
    'cale': ('Nie przycinaj komórek na granicy obszaru; pomiń niepełne.', 'Do not clip cells at the boundary; omit incomplete cells.'),
    'kat': ('Obrót wzoru w płaszczyźnie.', 'Pattern rotation in the plane.'),
    'limit': ('Budżet trójkątów; zabezpiecza przed nadmiernym rozmiarem obliczeń.', 'Triangle budget; guards against excessive computation.'),
    'maks_skala': ('1 oznacza brak skalowania. Większa wartość zezwala na powiększenie wzoru, aby zmieścić się w budżecie.',
                   '1 means no scaling. Larger values permit enlarging the pattern to fit the budget.'),
    'generuj': ('Sprawdź środowisko i oblicz geometrię. Nie wstawia jeszcze wyniku do dokumentu.', 'Check the environment and compute geometry. Does not insert the result yet.'),
    'anuluj': ('Przerwij diagnostykę lub generowanie; poprzedni wynik zostaje.', 'Cancel diagnostics or generation; the previous result is kept.'),
    'wstaw': ('Wstaw aktualny wynik do dokumentu FreeCAD.', 'Insert the current result into the FreeCAD document.'),
    'eksport': ('Zapisz aktualny model 3MF z osobnymi elementami.', 'Save the current 3MF model with separate parts.'),
    'rodzaj': ('Rodzaj konstrukcji przestrzennej.', 'Kind of spatial construction.'),
}


# ---------------------------------------------------------------- polskie napisy panelu struktur 3MF
# Formularz struktur tłumaczy nazwy przez jezyki.tr; te napisy nie trafiały do plików TS (P11a–P11p:
# w polskim interfejsie formularz struktur był po angielsku).

NAPISY_STRUKTUR = {
    'Structures': 'Struktury', 'Dimensions': 'Wymiary', 'Pattern': 'Wzór', 'Whole elements only': 'Tylko całe elementy',
    'Pattern rotation': 'Obrót wzoru', 'Pattern phase': 'Przesunięcie wzoru', 'Triangle limit': 'Limit trójkątów',
    'Maximum pattern scale (1 = unchanged)': 'Maks. skala wzoru (1 = bez zmian)', 'Change Python interpreter': 'Zmień interpreter Pythona',
    'Interpreter changed.': 'Zmieniono interpreter.', 'Generate to see geometry': 'Wygeneruj, aby zobaczyć geometrię',
    'Generate': 'Generuj', 'Cancel': 'Anuluj', 'Insert into document': 'Wstaw do dokumentu', 'Export 3MF': 'Eksport 3MF',
    'Settings changed. Generate again before insert or export.': 'Zmieniono ustawienia. Wygeneruj ponownie przed wstawieniem lub eksportem.',
    'Generating geometry…': 'Generuję geometrię…', 'Preview unavailable. Geometry is ready.': 'Podgląd niedostępny. Geometria jest gotowa.',
    'Result: {0} parts, {1} triangles.': 'Wynik: {0} elementów, {1} trójkątów.',
    'Actual pitch: {0:.3f} mm (scale {1:.3f}).': 'Podziałka zastosowana: {0:.3f} mm (skala {1:.3f}).',
    'Clearance at least {0:.3f} mm (within numerical tolerance).': 'Luz co najmniej {0:.3f} mm (w granicach tolerancji obliczeń).',
    'Clearance: {0:.3f} mm (target {1:.3f} mm). Clearance reduced after bending.': 'Luz: {0:.3f} mm (zadany {1:.3f} mm). Luz zmniejszony po zagięciu.',
    'Actual flat clearance: {0:.3f} mm; attempts: {1}.': 'Luz w rozwinięciu: {0:.3f} mm; prób: {1}.',
    'Calculation stopped.': 'Obliczenia przerwane.', 'Calculation cancelled. Previous result retained.': 'Anulowano. Poprzedni wynik zachowany.',
    'No active document.': 'Brak aktywnego dokumentu.', 'Result inserted into document.': 'Wynik wstawiony do dokumentu.',
    '3MF exported.': 'Wyeksportowano 3MF.', 'Spatial structures': 'Struktury przestrzenne',
    'Create or edit multicolour spatial structures': 'Utwórz lub edytuj wielobarwne struktury przestrzenne',
    'Select only one structure.': 'Zaznacz tylko jedną strukturę.',
    'Select a linked structure and one face of its source.': 'Zaznacz powiązaną strukturę i jedną ścianę jej źródła.',
    'Update the structure using selected face {0}? The previous result will be replaced only after successful generation and confirmation.':
        'Zaktualizować strukturę na podstawie ściany {0}? Poprzedni wynik zostanie zastąpiony dopiero po udanym generowaniu i potwierdzeniu.',
    'Select exactly one supported face.': 'Zaznacz dokładnie jedną obsługiwaną ścianę.',
    'Original document is no longer available.': 'Dokument źródłowy nie jest już dostępny.',
    'Saved options are not editable in this panel.': 'Zapisanych opcji nie można edytować w tym panelu.',
    'Previous actual pitch: {0:.3f} mm (scale {1:.3f}).': 'Poprzednia podziałka zastosowana: {0:.3f} mm (skala {1:.3f}).',
    'Selected source face': 'Wybrana ściana źródłowa',
    # konstrukcje i profile
    'Bent Y inlay with base': 'Intarsja Y z podłożem, gięta', 'Bent continuous Y networks': 'Ciągłe sieci Y, gięte',
    'Bent dense linked Y': 'Gęsty ciągły splot Y, gięty', 'Bent interwoven Y': 'Przeplot Y, gięty',
    'Bent supported interwoven Y': 'Przeplot Y z podłożem, gięty', 'Chain': 'Łańcuch', 'Closed cube basket': 'Zamknięty koszyk kostkowy',
    'Continuous Y networks': 'Ciągłe sieci Y', 'Cuboid': 'Prostopadłościan', 'Cylinder': 'Walec', 'Dense linked Y': 'Gęsty ciągły splot Y',
    'Flat panel': 'Płytka', 'Honeycomb': 'Plaster miodu', 'Interlaced loops': 'Przeplatane pętle', 'Interlocking Y': 'Zazębione Y',
    'Interwoven Y': 'Przeplot Y', 'Linked ring mesh': 'Siatka splecionych pierścieni', 'Multi-axis dense linked Y': 'Gęsty splot Y, gięty w dwóch osiach',
    'Overlapping scales': 'Zachodzące łuski', 'Rounded profile': 'Profil z zaokrągleniem', 'Stepped ornament': 'Ornament schodkowy (inkaski)',
    'Supported interwoven Y': 'Przeplot Y z podłożem', 'Triaxial weave': 'Splot trójkierunkowy', 'Truncated cone': 'Stożek ścięty',
    'Y inlay with base': 'Intarsja Y z podłożem',
    # pola formularza
    'Band width': 'Szerokość pasma', 'Base margin': 'Margines podłoża', 'Base thickness': 'Grubość podłoża', 'Bend radius': 'Promień gięcia',
    'Bottom radius': 'Promień dolny', 'Bridge width': 'Szerokość mostka', 'Clearance': 'Luz', 'Clearance above base': 'Odstęp nad podłożem',
    'Clearance before bending': 'Luz przed gięciem', 'Columns': 'Kolumny', 'Depth': 'Głębokość', 'Distance between bends': 'Odstęp między gięciami',
    'Extra clearance allowance (0 = off)': 'Dodatkowa rezerwa luzu (0 = wył.)', 'Feature width': 'Szerokość elementu', 'Fillet angle': 'Kąt zaokrąglenia',
    'Fillet radius': 'Promień zaokrąglenia', 'First bend angle': 'Kąt pierwszego gięcia', 'First bend radius': 'Promień pierwszego gięcia',
    'Height': 'Wysokość', 'Links': 'Ogniwa', 'Loop radius': 'Promień pętli', 'Neutral cube side': 'Bok kostki odniesienia', 'Pitch': 'Podziałka',
    'Pocket depth': 'Głębokość gniazda', 'Radius': 'Promień', 'Raised height': 'Wysunięcie', 'Rows': 'Rzędy', 'Scale length': 'Długość łuski',
    'Scale width': 'Szerokość łuski', 'Second bend angle': 'Kąt drugiego gięcia', 'Second bend radius': 'Promień drugiego gięcia',
    'Straight length': 'Długość odcinka prostego', 'Strand radius': 'Promień włókna', 'Thickness': 'Grubość', 'Tile separation': 'Odstęp kafli',
    'Tooth depth': 'Głębokość zęba', 'Top radius': 'Promień górny', 'Vertical crossing clearance': 'Odstęp pionowy na skrzyżowaniu',
    'Weave amplitude': 'Amplituda przeplotu', 'Width': 'Szerokość',
}

# W2: autorskie pola wysokości, nie skany historycznych ornamentów.
OPISY.update({
    'kagome_siatka': ('Regularna siatka trójkątów i sześciokątów. Podziałka to poziomy okres wzoru; dobry relief obudów i uchwytów.',
                      'Regular lattice of triangles and hexagons. Pitch is the horizontal repeat; suited to housings and grips.'),
    'osmio_kwadraty': ('Regularne ośmiokąty i kwadraty o wspólnych bokach. Szerokie grzbiety, geometryczne okładziny i faktury.',
                      'Regular octagons and squares with shared edges. Broad ridges for geometric panels and textures.'),
    'kostki_izometryczne': ('Iluzja przestrzennych kostek: trzy powierzchnie o różnych wysokościach. To relief, nie osobne bryły.',
                            'Isometric cube illusion with three height levels. A relief, not separate solids.'),
    'rozeta_kompasowa': ('Ośmioramienna rozeta z obrzeżem i naprzemienną długością ramion. Dobry wzór na pokrętła i tabliczki.',
                         'Eight-pointed rose with a border and alternating ray lengths, suited to knobs and plaques.'),
    'palmeta_wachlarzowa': ('Autorski ornament roślinny z pięciu zaokrąglonych płatków. Powiększ podziałkę dla wyraźnego druku.',
                           'Original floral ornament with five rounded petals. Increase pitch for a clear print.'),
    'warstwice': ('Okresowe poziomice umownego terenu, nie mapa rzeczywistego obszaru. Grzbiety dają efekt falujących warstw.',
                  'Periodic contours of an abstract terrain, not a real map. Ridges produce flowing layers.'),
})

# W3: opisy nowych rodzin, także przy pracy poza GUI.
if __package__:
    from .wzory_p12_w3 import OPISY as _opisy_w3
else:
    from wzory_p12_w3 import OPISY as _opisy_w3
OPISY.update(_opisy_w3)
