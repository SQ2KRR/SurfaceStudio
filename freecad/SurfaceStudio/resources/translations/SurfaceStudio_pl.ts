<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="pl_PL" sourcelanguage="en">
<context>
    <name>App::Property</name>
    <message>
        <location filename="../../obiekt.py" line="221"/>
        <source>Solid whose faces carry the relief</source>
        <translation>Bryła, na której ścianach leży relief</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="222"/>
        <source>Pattern and parameters of each face (JSON)</source>
        <translation>Wzór i parametry każdej ściany (JSON)</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="223"/>
        <source>Last used settings (JSON)</source>
        <translation>Ostatnio użyte ustawienia (JSON)</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="224"/>
        <source>Add-on version that created the mesh</source>
        <translation>Wersja dodatku, która utworzyła siatkę</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="225"/>
        <source>Hash of the solid geometry at generation time</source>
        <translation>Skrót geometrii bryły w chwili generowania</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="226"/>
        <source>The solid has changed since the last generation</source>
        <translation>Bryła zmieniła się od ostatniego generowania</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="227"/>
        <source>Last update message</source>
        <translation>Ostatni komunikat aktualizacji</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="228"/>
        <source>Recompute the relief automatically (in the background) after the solid changes</source>
        <translation>Po zmianie bryły przelicz relief automatycznie (w tle)</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="229"/>
        <source>Show the relief instead of the source solid</source>
        <translation>Pokazuj relief zamiast bryły źródłowej</translation>
    </message>
</context>
<context>
    <name>SurfaceStudio</name>
    <message>
        <location filename="../../diagnostyka.py" line="146"/>
        <source>Surface Studio — diagnostic report {0}</source>
        <translation>Surface Studio — raport diagnostyczny {0}</translation>
    </message>
    <message>
        <location filename="../../diagnostyka.py" line="148"/>
        <source>memory: {0}</source>
        <translation>pamięć: {0}</translation>
    </message>
    <message>
        <location filename="../../diagnostyka.py" line="154"/>
        <source>Recent errors:</source>
        <translation>Ostatnie błędy:</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="26"/>
        <source>No warnings</source>
        <translation>Bez ostrzeżeń</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="27"/>
        <source>FDM — 0.4 mm nozzle, 0.2 mm layer</source>
        <translation>FDM — dysza 0,4 mm, warstwa 0,2 mm</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="28"/>
        <source>FDM — 0.4 mm nozzle, 0.12 mm layer</source>
        <translation>FDM — dysza 0,4 mm, warstwa 0,12 mm</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="29"/>
        <source>FDM — 0.25 mm nozzle, 0.1 mm layer</source>
        <translation>FDM — dysza 0,25 mm, warstwa 0,1 mm</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="30"/>
        <source>FDM — 0.6 mm nozzle, 0.3 mm layer</source>
        <translation>FDM — dysza 0,6 mm, warstwa 0,3 mm</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="31"/>
        <source>Resin (MSLA) — 0.05 mm pixel, 0.05 mm layer</source>
        <translation>Żywica (MSLA) — piksel 0,05 mm, warstwa 0,05 mm</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="48"/>
        <source>The relief is lower than the layer height: it may disappear on horizontal surfaces.</source>
        <translation>Relief niższy niż wysokość warstwy: na powierzchniach poziomych może zaniknąć.</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="55"/>
        <source>Pitch below {0:.2f} mm (≈{1:.1f}× nozzle/pixel): neighbouring teeth may merge.</source>
        <translation>Podziałka poniżej {0:.2f} mm (≈{1:.1f}× dysza/piksel): sąsiednie zęby mogą się zlać.</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="71"/>
        <source>The finest details of this pattern are about {0:.2f} mm — smaller than the nozzle/pixel ({1:.2f} mm). For this printer use a pitch of at least {2:.1f} mm.</source>
        <translation>Najdrobniejsze szczegóły tego wzoru mają około {0:.2f} mm — mniej niż dysza/piksel ({1:.2f} mm). Dla tej drukarki użyj podziałki co najmniej {2:.1f} mm.</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="99"/>
        <source>At half height the tooth is about {0:.2f} mm wide — less than the nozzle; consider a larger pitch or a smaller tooth angle.</source>
        <translation>Ząb w połowie wysokości ma ok. {0:.2f} mm — mniej niż dysza; rozważ większą podziałkę lub mniejszy kąt zęba.</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="109"/>
        <source>Only {0:.2f} mm of material remains under the grooves — less than two extrusion lines.</source>
        <translation>Pod rowkami zostaje {0:.2f} mm materiału — mniej niż dwie ścieżki.</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="118"/>
        <source>Undercut: print with the axis vertical — the undercut walls are then vertical and need no supports.</source>
        <translation>Podcięcie: drukuj z osią pionowo — ściany podcięte są wtedy pionowe i nie wymagają podpór.</translation>
    </message>
    <message>
        <location filename="../../drukowalnosc.py" line="120"/>
        <source>A {0:.0f}° undercut on a flat-lying plate creates an overhang; print the plate on its side or with supports.</source>
        <translation>Podcięcie {0:.0f}° na płytce leżącej daje nawis; drukuj płytkę na boku lub z podporami.</translation>
    </message>
    <message>
        <location filename="../../eksport.py" line="17"/>
        <source>Mesh limit exceeded.</source>
        <translation>Przekroczono limit siatki.</translation>
    </message>
    <message>
        <location filename="../../geometria_cad.py" line="16"/>
        <source>The interpreter must have the same Python version as FreeCAD. Select the interpreter shipped with FreeCAD.</source>
        <translation>Interpreter musi mieć tę samą wersję Python co FreeCAD. Wskaż interpreter dostarczony z FreeCAD.</translation>
    </message>
    <message>
        <location filename="../../geometria_cad.py" line="28"/>
        <source>Cannot load the FreeCAD libraries in the computation process. Select a compatible interpreter or use the explicit compatibility mode in the panel. {0}</source>
        <translation>Nie można załadować bibliotek FreeCAD w procesie obliczeniowym. Wskaż zgodny interpreter lub użyj jawnego trybu zgodności w panelu. {0}</translation>
    </message>
    <message>
        <location filename="../../geometria_cad.py" line="84"/>
        <source>The source must be a single valid closed solid.</source>
        <translation>Źródło musi być jedną poprawną bryłą zamkniętą.</translation>
    </message>
    <message>
        <location filename="../../geometria_cad.py" line="100"/>
        <location filename="../../siatka.py" line="46"/>
        <source>Source mesh too large.</source>
        <translation>Zbyt duża siatka źródłowa.</translation>
    </message>
    <message>
        <location filename="../../init_gui.py" line="15"/>
        <source>Knurling and face textures for 3D printing</source>
        <translation>Moletowanie i faktury ścian do druku 3D</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="29"/>
        <source>Zones: at most {0}.</source>
        <translation>Strefy: najwyżej {0}.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="38"/>
        <source>Parameter {0}: 0–{1:g} mm.</source>
        <translation>Parametr {0}: 0–{1:g} mm.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="47"/>
        <source>Invalid zone description.</source>
        <translation>Nieprawidłowy opis strefy.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="50"/>
        <source>Zone: ranges 0–100%, start lower than end.</source>
        <translation>Strefa: zakresy 0–100%, początek mniejszy od końca.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="52"/>
        <source>Zone: fade 0–50%.</source>
        <translation>Strefa: wygaszenie 0–50%.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="54"/>
        <source>Zone: unknown pattern.</source>
        <translation>Strefa: nieznany wzór.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="56"/>
        <source>Zone: height 0–10 mm.</source>
        <translation>Strefa: wysokość 0–10 mm.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="63"/>
        <location filename="../../maski.py" line="66"/>
        <source>Invalid image mask or map.</source>
        <translation>Nieprawidłowa maska lub mapa obrazu.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="71"/>
        <source>Invalid sketch mask.</source>
        <translation>Nieprawidłowa maska ze szkicu.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="74"/>
        <source>Invalid placement of the mask sketch.</source>
        <translation>Nieprawidłowe położenie szkicu maski.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="77"/>
        <source>The sketch mask has no closed contours.</source>
        <translation>Maska ze szkicu nie ma zamkniętych konturów.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="79"/>
        <source>The sketch mask has too many points.</source>
        <translation>Maska ze szkicu ma zbyt wiele punktów.</translation>
    </message>
    <message>
        <location filename="../../maski.py" line="83"/>
        <source>Invalid contour in the sketch mask.</source>
        <translation>Nieprawidłowy kontur maski ze szkicu.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="31"/>
        <source>RAA — straight, axial</source>
        <translation>RAA — proste osiowe</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="32"/>
        <source>RBL — diagonal, left-hand</source>
        <translation>RBL — skośne lewe</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="33"/>
        <source>RBR — diagonal, right-hand</source>
        <translation>RBR — skośne prawe</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="34"/>
        <source>RGE — crossed, raised points</source>
        <translation>RGE — krzyżowe, wierzchołki wypukłe</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="35"/>
        <source>RGV — crossed, recessed points</source>
        <translation>RGV — krzyżowe, wierzchołki wklęsłe</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="36"/>
        <source>RKE — square grid, raised points</source>
        <translation>RKE — siatkowe, wierzchołki wypukłe</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="37"/>
        <source>RKV — square grid, recessed points</source>
        <translation>RKV — siatkowe, wierzchołki wklęsłe</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="38"/>
        <source>Asymmetric ratchet (3D printing)</source>
        <translation>Zapadkowe asymetryczne (druk 3D)</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="39"/>
        <source>Directional pyramids (3D printing)</source>
        <translation>Piramidy kierunkowe (druk 3D)</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="56"/>
        <source>Tooth angle: 30–150°.</source>
        <translation>Kąt zęba: 30–150°.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="58"/>
        <source>Tooth asymmetry: from −95% to 95%.</source>
        <translation>Asymetria zęba: od −95% do 95%.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="62"/>
        <source>The tooth flank exceeds 85° from the normal: reduce the tooth angle or the asymmetry.</source>
        <translation>Bok zęba przekracza 85° od normalnej: zmniejsz kąt zęba lub asymetrię.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="365"/>
        <location filename="../../silnik.py" line="105"/>
        <source>Knurl helix angle: 1–60°.</source>
        <translation>Kąt pochylenia moletu: 1–60°.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="593"/>
        <source>splitting into cells</source>
        <translation>podział na komórki</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="599"/>
        <source>mesh consistency</source>
        <translation>spójność siatki</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="640"/>
        <source>An undercut needs a run-out at the edges (margin &gt; 0) so that the edge of the solid stays flat.</source>
        <translation>Podcięcie wymaga wybiegu na brzegach (margines &gt; 0), aby brzeg bryły pozostał płaski.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="675"/>
        <source>Ambiguous boundary of the knurled surface.</source>
        <translation>Niejednoznaczny brzeg powierzchni moletu.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="682"/>
        <source>The boundary of the knurled surface is not a closed loop.</source>
        <translation>Brzeg powierzchni moletu nie tworzy pętli.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="719"/>
        <source>The plate under the knurl grooves is too thin.</source>
        <translation>Zbyt cienka płytka pod rowkami moletu.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="748"/>
        <source>Exact knurling: cylinder, sleeve or plate.</source>
        <translation>Moletowanie dokładne: walec, tuleja lub płytka.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="750"/>
        <source>The knurl needs {0:,} triangles; the limit is {1:,}. Increase the pitch.</source>
        <translation>Molet wymaga {0:,} trójkątów; limit {1:,}. Zwiększ podziałkę.</translation>
    </message>
    <message>
        <location filename="../../moletowanie.py" line="751"/>
        <source>topology check</source>
        <translation>kontrola topologii</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="138"/>
        <source>The source face does not exist: {0}</source>
        <translation>Ściana źródłowa nie istnieje: {0}</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="151"/>
        <source>After the solid was changed, face {0} cannot be identified unambiguously ({1} similar). Select this face again and apply the pattern.</source>
        <translation>Po zmianie bryły nie można jednoznacznie odnaleźć ściany {0} ({1} podobnych). Wskaż tę ścianę ponownie i nałóż wzór.</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="209"/>
        <source>After the change, face {0} and another one point to the same surface {1}. Select the faces again.</source>
        <translation>Ściany {0} i inna wskazują po zmianie tę samą powierzchnię {1}. Wskaż ściany ponownie.</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="290"/>
        <source>No source solid</source>
        <translation>Brak bryły źródłowej</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="295"/>
        <source>Cannot read the solid: {0}</source>
        <translation>Nie można odczytać bryły: {0}</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="297"/>
        <source>Solid changed — the relief needs an update</source>
        <translation>Bryła zmieniona — relief wymaga aktualizacji</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="298"/>
        <location filename="../../zadanie.py" line="89"/>
        <source>Up to date</source>
        <translation>Aktualny</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="385"/>
        <source>Edit relief</source>
        <translation>Edytuj relief</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="386"/>
        <location filename="../../surface_panel.py" line="1840"/>
        <source>Update relief</source>
        <translation>Aktualizuj relief</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="387"/>
        <source>Show source solid</source>
        <translation>Pokaż bryłę źródłową</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="387"/>
        <source>Show relief</source>
        <translation>Pokaż relief</translation>
    </message>
    <message>
        <location filename="../../obiekt.py" line="408"/>
        <source>Surface Studio — toggle relief</source>
        <translation>Surface Studio — przełącz relief</translation>
    </message>
    <message>
        <location filename="../../podzial_np.py" line="152"/>
        <location filename="../../siatka.py" line="147"/>
        <source>The limit of {0:,} triangles was exceeded; reduce the area or increase the pitch.</source>
        <translation>Przekroczono limit {0:,} trójkątów; zmniejsz obszar lub zwiększ podziałkę.</translation>
    </message>
    <message>
        <location filename="../../podzial_np.py" line="164"/>
        <location filename="../../siatka.py" line="156"/>
        <source>The required resolution was not reached.</source>
        <translation>Nie osiągnięto wymaganej rozdzielczości.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="14"/>
        <source>Shape of the new standalone solid. A cylinder suits a knob or handle, a sleeve fits over a shaft or tube, a plate makes a textured panel. The solid is not linked to any model.</source>
        <translation>Kształt nowej, samodzielnej bryły. Walec nadaje się na pokrętło lub uchwyt, tuleja na nakładkę na oś lub rurkę, płytka na panel z fakturą. Bryła nie jest związana z żadnym modelem.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="15"/>
        <source>Diameter of the cylinder, sleeve, sphere and cone base, or width of the plate, in mm.</source>
        <translation>Średnica walca, tulei, kuli i dolnej podstawy stożka albo szerokość płytki, w mm.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="16"/>
        <source>Height of the cylinder, sleeve or cone, or length of the plate, in mm.</source>
        <translation>Wysokość walca, tulei lub stożka albo długość płytki, w mm.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="17"/>
        <source>Hole diameter of the sleeve. The wall (diameter − hole)/2 must stay thicker than an inward relief.</source>
        <translation>Średnica otworu tulei. Ścianka (średnica − otwór)/2 musi pozostać grubsza niż relief wgłębny.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="18"/>
        <source>Thickness of the plate under the relief, in mm.</source>
        <translation>Grubość płytki pod reliefem, w mm.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="19"/>
        <source>Diameter of the top of the truncated cone. Equal to the base gives a cylinder, smaller gives a cone.</source>
        <translation>Średnica górnej podstawy stożka ściętego. Równa dolnej daje walec, mniejsza — stożek.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="20"/>
        <source>When on, clicking in the 3D view selects a face of the solid. Ctrl+click adds or removes more faces. You can also click an existing relief — the face of the solid underneath is selected.</source>
        <translation>Gdy włączone, kliknięcie w widoku 3D wybiera ścianę bryły. Ctrl+kliknięcie dodaje lub odejmuje kolejne ściany. Można klikać także w gotowy relief — wybrana zostanie ściana bryły pod nim.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="21"/>
        <source>Deselects all selected faces. Does not change the model.</source>
        <translation>Odznacza wszystkie wybrane ściany. Nie zmienia modelu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="22"/>
        <source>Sets the panel as it was when the pattern was last applied to the selected face. Change the settings and apply again to correct this face.</source>
        <translation>Ustawia panel tak, jak przy ostatnim nakładaniu wzoru na wybraną ścianę. Zmień ustawienia i nałóż ponownie, aby poprawić tę ścianę.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="23"/>
        <source>Removes the relief from the selected faces; the other faces keep theirs. When none is left, the relief is deleted and the source solid is shown again. Ctrl+Z undoes it.</source>
        <translation>Zdejmuje relief z wybranych ścian; pozostałe ściany zostają. Gdy nie zostanie żadna, relief jest usuwany, a bryła źródłowa znów widoczna. Ctrl+Z cofa.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="24"/>
        <source>Saves the relief of the selected solid to STL or 3MF — the file used by the slicer.</source>
        <translation>Zapisuje relief wybranej bryły do STL lub 3MF — tego pliku używa slicer.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="25"/>
        <source>Pattern groups. “Exact knurling” contains workshop knurls, the other categories are decorative and functional textures.</source>
        <translation>Grupy wzorów. „Moletowanie dokładne” to molety warsztatowe, pozostałe kategorie to faktury dekoracyjne i użytkowe.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="26"/>
        <source>Filters patterns by name, e.g. “brick”, “tread”, “leather”.</source>
        <translation>Filtruje wzory po nazwie, np. „cegła”, „bieżnik”, „skóra”.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="27"/>
        <source>Click a thumbnail to select a pattern. The preview at the top shows its height (light = higher).</source>
        <translation>Kliknij miniaturę, aby wybrać wzór. Podgląd u góry pokazuje jego wysokość (jasne = wyżej).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="28"/>
        <source>Height map of the pattern: light areas are higher, dark areas lower. This previews the function, not the final mesh.</source>
        <translation>Mapa wysokości wzoru: jasne miejsca są wyżej, ciemne niżej. To podgląd funkcji, nie gotowa siatka.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="29"/>
        <source>On: further faces join one relief of the solid, each with its own pattern. Off: a separate relief is created from the selected faces only.</source>
        <translation>Włączone: kolejne ściany trafiają do jednego reliefu bryły, każda z własnym wzorem. Wyłączone: powstaje osobny relief tylko z wybranych ścian.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="30"/>
        <source>Raised — the pattern stands out of the face (the solid grows). Inward — the pattern is cut into the face; requires the allowed depth.</source>
        <translation>Wypukły — wzór wystaje ponad ścianę (bryła rośnie). Wgłębny — wzór jest wycinany w głąb ściany; wymaga podania dopuszczalnego wgłębienia.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="31"/>
        <source>Size of one repeat of the pattern in mm (e.g. distance between knurl teeth, length of a brick). A larger pitch gives a coarser, clearer pattern. For FDM printing with a 0.4 mm nozzle usually 1–3 mm.</source>
        <translation>Rozmiar jednego powtórzenia wzoru w mm (np. odległość zębów moletu, długość cegły). Większa podziałka = grubszy, wyraźniejszy wzór. Dla druku FDM z dyszą 0,4 mm zwykle 1–3 mm.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="32"/>
        <source>Relief height in mm (for a knurl — tooth depth). Too small disappears in the print layers, too large causes overhangs. For FDM start with 0.3–0.6 mm.</source>
        <translation>Wysokość reliefu w mm (dla moletu — głębokość zęba). Za mała zniknie w warstwach druku, za duża daje nawisy. Dla FDM zacznij od 0,3–0,6 mm.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="33"/>
        <source>Width of the band along the face edge where the relief fades to zero (for a knurl: a 45° chamfer when equal to the depth). The edge of the solid stays clean, with no step between faces.</source>
        <translation>Szerokość pasa przy krawędzi ściany, w którym relief łagodnie zanika do zera (dla moletu: faza 45°, gdy równa głębokości). Krawędź bryły zostaje czysta i nie ma stopnia między ścianami.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="34"/>
        <source>Longest mesh edge on the face. A smaller step gives sharper details but more triangles and longer computation. The program never uses more than pitch/8; the exact knurl does not need it.</source>
        <translation>Największa długość krawędzi siatki na ścianie. Mniejszy krok = ostrzejsze detale, ale więcej trójkątów i dłuższe liczenie. Program i tak nie użyje więcej niż podziałka/8; molet dokładny go nie potrzebuje.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="35"/>
        <source>The program does not know the wall thickness of the solid. Enter how many mm can be cut in safely; an inward relief deeper than this is rejected.</source>
        <translation>Program nie zna grubości ścianki bryły. Wpisz, ile mm można bezpiecznie wyciąć w głąb; relief wgłębny głębszy niż ta wartość zostanie odrzucony.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="36"/>
        <source>Smooth band of this width around holes in the face (mounting holes, screw seats). 0 — holes are treated like the outer edge.</source>
        <translation>Gładki pas tej szerokości wokół otworów w ścianie (otwory montażowe, gniazda śrub). 0 — otwory traktowane jak zewnętrzna krawędź.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="37"/>
        <source>Width of the smooth transition along the mask edge, in mm (sketch masks).</source>
        <translation>Szerokość płynnego przejścia na granicy maski, w mm (maska ze szkicu).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="38"/>
        <source>Rotates the pattern on the face by the given angle (e.g. diagonal stripes instead of straight ones).</source>
        <translation>Obraca wzór na ścianie o podany kąt (np. ukośne prążki zamiast prostych).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="39"/>
        <source>Shifts the pattern peaks sideways in proportion to their height. Small values give leaning teeth, large values hooks with an undercut — possible only with 3D printing. For FDM, orient the part so that undercut walls are vertical.</source>
        <translation>Przesuwa wierzchołki wzoru w bok proporcjonalnie do wysokości. Małe wartości dają zęby pochylone, duże — haczyki z podcięciem, możliwe tylko w druku 3D. Przy druku FDM ustaw część tak, by podcięte ściany były pionowe.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="40"/>
        <source>Number controlling randomness (Voronoi, leathers, stones, grass). Change it to get a different layout of the same pattern; the same number always gives the same result.</source>
        <translation>Liczba sterująca losowością (Voronoi, skóry, kamienie, trawa). Zmień, aby dostać inny układ tego samego wzoru; ta sama liczba zawsze daje ten sam wynik.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="41"/>
        <source>Start of the relief band along the face (in % of its length). Outside the band the face stays smooth.</source>
        <translation>Początek pasa reliefu wzdłuż ściany (w % jej długości). Poza pasem ściana zostaje gładka.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="42"/>
        <source>End of the relief band along the face (in %).</source>
        <translation>Koniec pasa reliefu wzdłuż ściany (w %).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="43"/>
        <source>How gently the relief fades at the band limits (in % of the face length).</source>
        <translation>Jak łagodnie relief zanika na granicach strefy (w % długości ściany).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="44"/>
        <source>Apex angle of the knurl tooth. 90° is the workshop standard; a smaller angle gives slimmer, taller teeth and a stronger grip, but they are more delicate to print.</source>
        <translation>Kąt wierzchołkowy zęba moletu. 90° to standard warsztatowy; mniejszy kąt = smuklejsze, wyższe zęby i mocniejszy chwyt, ale delikatniejsze w druku.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="45"/>
        <source>Angle of the grooves of diagonal and crossed knurls relative to the axis (30° as standard). A larger angle gives more horizontal grooves.</source>
        <translation>Kąt rowków moletu skośnego i krzyżowego względem osi (standardowo 30°). Większy kąt = bardziej poziome rowki.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="46"/>
        <source>Shifts the tooth tip sideways: one flank steep, the other gentle. Gives a directional (ratchet) grip — it holds firmly one way and slips easily the other way.</source>
        <translation>Przesuwa wierzchołek zęba w bok: jeden bok stromy, drugi łagodny. Daje chwyt kierunkowy (zapadkowy) — mocno trzyma w jedną stronę, łatwo ślizga się w drugą.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="47"/>
        <source>Second pattern blended with the main one, e.g. brick + noise for an old wall. With a mask, the mask decides where each pattern is used.</source>
        <translation>Drugi wzór mieszany z głównym, np. cegła + szum dla starego muru. Z maską — maska decyduje, gdzie który wzór.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="48"/>
        <source>Share of the second pattern in the result (0% — only the first, 100% — only the second).</source>
        <translation>Udział drugiego wzoru w wyniku (0% — tylko pierwszy, 100% — tylko drugi).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="49"/>
        <source>Instead of a constant share — a smooth transition from the first to the second pattern along the face.</source>
        <translation>Zamiast stałego udziału — płynne przejście od pierwszego do drugiego wzoru wzdłuż ściany.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="50"/>
        <source>Your own pattern as a mathematical formula in variables u, v (in pitches). Result 0–1, e.g. 0.5+0.5*sin(tau*u)*cos(tau*v).</source>
        <translation>Własny wzór jako wzór matematyczny w zmiennych u, v (w podziałkach). Wynik 0–1, np. 0.5+0.5*sin(tau*u)*cos(tau*v).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="51"/>
        <source>Texture from an image: the brightness of a PNG/JPG/SVG becomes height. The tile is one pitch wide and keeps the image proportions. Choose the “Height map” pattern in the “Custom” category.</source>
        <translation>Faktura z rysunku: jasność obrazu PNG/JPG/SVG staje się wysokością. Kafel ma szerokość jednej podziałki i proporcje obrazu. Wybierz wzór „Mapa wysokości” w kategorii „Własne”.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="52"/>
        <source>Swaps light and dark: what was raised becomes recessed.</source>
        <translation>Zamienia jasne z ciemnymi: to, co było wypukłe, stanie się wgłębione.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="53"/>
        <source>Brightness curve of the image. Below 1 — light details stand out, above 1 — dark details stand out.</source>
        <translation>Krzywa jasności rysunku. Poniżej 1 — wyraźniejsze jasne detale, powyżej 1 — wyraźniejsze ciemne.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="54"/>
        <source>Blurs the image by the given number of pixels: removes noise and sharp steps that print badly.</source>
        <translation>Rozmywa rysunek o podaną liczbę pikseli: usuwa szum i ostre schodki, które źle się drukują.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="55"/>
        <source>Builds knurls on flat and cylindrical faces with mesh edges on the tooth edges: an exact profile with far fewer triangles. Switch off only to compare with the sampled mesh.</source>
        <translation>Molet na ścianach płaskich i walcowych budowany z krawędziami siatki na krawędziach zębów: profil dokładny przy znacznie mniejszej liczbie trójkątów. Wyłącz tylko dla porównania z siatką próbkującą.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="56"/>
        <source>Independent zones on one face, in % of the face extent (U around a cylinder or along the first plane axis, V along the axis). Each zone can have its own pattern and height; outside the zones the face stays smooth.</source>
        <translation>Niezależne strefy na jednej ścianie, w % rozwinięcia (U po obwodzie walca lub wzdłuż pierwszej osi płaszczyzny, V wzdłuż osi). Każda strefa może mieć własny wzór i wysokość; poza strefami ściana jest gładka.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="57"/>
        <source>Mask from an image stretched over the face: white — pattern, black — smooth surface (or the second pattern). Grey gives a smooth transition.</source>
        <translation>Maska z obrazu rozciągniętego na ścianę: białe — wzór, czarne — gładka powierzchnia (albo drugi wzór). Szarości dają płynne przejście.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="58"/>
        <source>Mask from closed contours of the sketch selected in the tree, projected onto the face along the sketch normal: pattern inside the contours.</source>
        <translation>Maska z zamkniętych konturów szkicu zaznaczonego w drzewie, rzutowanych na ścianę wzdłuż normalnej szkicu: wzór wewnątrz konturów.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="59"/>
        <source>Swaps the inside and outside of the mask.</source>
        <translation>Zamienia wnętrze z zewnętrzem maski.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="60"/>
        <source>Printer for which the program warns about details that are too fine. Warnings do not change the geometry.</source>
        <translation>Drukarka, dla której program ostrzega o zbyt drobnych detalach. Ostrzeżenia nie zmieniają geometrii.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="61"/>
        <source>After generation, checks that the mesh does not intersect itself. A result with intersections is not added to the model. Adds a few seconds.</source>
        <translation>Po wygenerowaniu sprawdza, czy siatka nie przecina sama siebie. Wynik z przecięciami nie trafia do modelu. Wydłuża obliczenia o kilka sekund.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="62"/>
        <source>After this time the computation is stopped and the model stays unchanged.</source>
        <translation>Po tym czasie obliczenia są przerywane, a model pozostaje bez zmian.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="63"/>
        <source>Also prepares a 3MF file (next to the STL) to be saved with the export button.</source>
        <translation>Przygotowuje także plik 3MF (obok STL) do zapisania przyciskiem eksportu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="64"/>
        <source>Fallback computation mode when the normal one fails. May block FreeCAD briefly with large solids.</source>
        <translation>Awaryjny sposób liczenia, gdy zwykły zawodzi. Może na chwilę zablokować FreeCAD przy dużych bryłach.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="65"/>
        <source>Selects the Python from the FreeCAD folder (bin\python.exe) if it was not found automatically.</source>
        <translation>Wskazuje Python z katalogu FreeCAD (bin\python.exe), gdyby nie został znaleziony sam.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="66"/>
        <source>After applying the pattern hides the source solid so that it does not cover the relief. The solid is not deleted.</source>
        <translation>Po nałożeniu wzoru ukrywa bryłę źródłową, żeby nie zasłaniała reliefu. Bryła nie jest usuwana.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="67"/>
        <source>Quick, simplified relief in the 3D view as a temporary object. The relief and the model stay unchanged; the preview disappears after “Apply” or when the panel is closed.</source>
        <translation>Szybki, uproszczony relief w widoku 3D jako obiekt tymczasowy. Relief i model pozostają bez zmian; podgląd znika po „Nałóż” lub zamknięciu panelu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="68"/>
        <source>Applies the selected pattern with the current settings to the selected faces. The computation runs in the background — you can keep working in FreeCAD.</source>
        <translation>Nakłada wybrany wzór z bieżącymi ustawieniami na wybrane ściany. Obliczenia idą w tle — można dalej pracować w FreeCAD.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="69"/>
        <source>Stops the computation without changing the model.</source>
        <translation>Przerywa obliczenia bez zmiany modelu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="74"/>
        <source>Straight knurl (grooves along the axis): knobs, buttons, handles turned with the fingers.</source>
        <translation>Molet prosty (rowki wzdłuż osi): pokrętła, przyciski, uchwyty obracane palcami.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="75"/>
        <source>Left-hand diagonal knurl: grip for pushing and turning; usually paired with the right-hand one on two parts.</source>
        <translation>Molet skośny lewy: chwyt przy pchaniu i obracaniu; zwykle w parze z prawym na dwóch częściach.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="76"/>
        <source>Right-hand diagonal knurl: like the left-hand one, with grooves in the opposite direction.</source>
        <translation>Molet skośny prawy: jak lewy, z rowkami w przeciwną stronę.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="77"/>
        <source>Crossed knurl with raised points (small pyramids): the strongest grip, typical for knurled nuts.</source>
        <translation>Molet krzyżowy z wypukłymi wierzchołkami (piramidki): najmocniejszy chwyt, typowy dla nakrętek radełkowanych.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="78"/>
        <source>Crossed knurl with recessed points: smoother to the touch, easier to clean.</source>
        <translation>Molet krzyżowy z wgłębionymi wierzchołkami: gładszy w dotyku, łatwiejszy w czyszczeniu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="79"/>
        <source>Square-grid knurl (grooves along and across the axis): square pyramids.</source>
        <translation>Molet siatkowy (rowki wzdłuż i w poprzek osi): kwadratowe piramidki.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="80"/>
        <source>Square-grid knurl with recessed points.</source>
        <translation>Molet siatkowy z wgłębionymi wierzchołkami.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="81"/>
        <source>Asymmetric teeth: they hold one way and slip the other way. With lean — hooks.</source>
        <translation>Zęby asymetryczne: trzymają w jedną stronę, ślizgają się w drugą. Z pochyleniem — haczyki.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="82"/>
        <source>Asymmetric pyramids: directional grip on large surfaces.</source>
        <translation>Piramidki asymetryczne: chwyt kierunkowy na dużych powierzchniach.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="83"/>
        <source>Height from the brightness of a loaded PNG/JPG/SVG image.</source>
        <translation>Wysokość z jasności wczytanego rysunku PNG/JPG/SVG.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="84"/>
        <source>Height from your own mathematical formula.</source>
        <translation>Wysokość z własnego wzoru matematycznego.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="85"/>
        <source>Interlocking rings: the ring height changes with the angle, giving the illusion of a weave.</source>
        <translation>Kółka splecione: wysokość pierścienia zmienia się z kątem, dając złudzenie przeplotu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="86"/>
        <source>Scales with a sharp edge in one direction: friction depends on the direction of movement.</source>
        <translation>Łuski z ostrą krawędzią w jednym kierunku: tarcie zależne od kierunku ruchu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="87"/>
        <source>The pitch grows along the axis (1 → about 1.8 after 10 pitches) — impossible with a fixed knurling wheel.</source>
        <translation>Podziałka rośnie wzdłuż osi (1 → ok. 1,8 po 10 podziałkach) — niemożliwe stałym radełkiem.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="88"/>
        <source>Octagonal faceted cut: two rings of planes and a table — piecewise flat.</source>
        <translation>Ośmiokątny szlif fasetowy: dwa pierścienie płaszczyzn i tafla — kawałkami płaski.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="89"/>
        <source>Snake scales: rhombic, in rows offset by half a scale, with a groove between the scales.</source>
        <translation>Łuski węża: rombowe, w rzędach przesuniętych o pół łuski, z bruzdą między łuskami.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="90"/>
        <source>Large rectangular plates separated by deep grooves.</source>
        <translation>Duże prostokątne tarcze rozdzielone głębokimi bruzdami.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="91"/>
        <source>Cowhide grain: fine irregular grain and gentle wrinkles.</source>
        <translation>Lico skóry bydlęcej: drobne nieregularne ziarno i łagodne zmarszczki.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="92"/>
        <source>Ostrich leather: scattered quill bumps on a fine grain.</source>
        <translation>Skóra strusia: rozproszone guzki po piórach na drobnym ziarnie.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="93"/>
        <source>Beaded lizard scales in a hexagonal arrangement, of different sizes.</source>
        <translation>Paciorkowate łuski jaszczurki w układzie heksagonalnym, o różnej wielkości.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="94"/>
        <source>Blades of grass: slender, slightly bent, tapering upwards.</source>
        <translation>Źdźbła trawy: smukłe, lekko wygięte, zwężające się ku górze.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="95"/>
        <source>Leaf venation: a main vein and side veins branching off at an angle.</source>
        <translation>Unerwienie liścia: nerw główny i nerwy boczne odchodzące pod kątem.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="96"/>
        <source>Mosaic of overlapping leaves with a main vein.</source>
        <translation>Mozaika zachodzących liści z nerwem głównym.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="97"/>
        <source>Porous stone: densely scattered pits of different sizes.</source>
        <translation>Kamień porowaty: gęsto rozsiane wgłębienia różnej wielkości.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="98"/>
        <source>Stretcher (running) bond: each course offset by half a brick.</source>
        <translation>Wiązanie wozówkowe (pospolite): każda warstwa przesunięta o pół cegły.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="99"/>
        <source>Flemish (Gothic) bond: stretchers and headers alternate within each course.</source>
        <translation>Wiązanie polskie (gotyckie): w warstwie na przemian wozówka i główka.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="100"/>
        <source>English bond: stretcher courses alternate with header courses.</source>
        <translation>Wiązanie pospolite angielskie: warstwy wozówkowe na przemian z główkowymi.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="101"/>
        <source>English cross bond: like English bond, but every other stretcher course is offset by half a brick.</source>
        <translation>Wiązanie krzyżowe: jak angielskie, ale co druga warstwa wozówkowa przesunięta o pół cegły.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="102"/>
        <source>Stack bond (no overlap): vertical joints in one line.</source>
        <translation>Układ stosowy (bez przewiązania): spoiny pionowe w jednej linii.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="103"/>
        <source>Paving setts: rows of setts of random length, slightly domed faces.</source>
        <translation>Kostka brukowa: rzędy kostek o losowej długości, lekko wypukłe lica.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="104"/>
        <source>Paving slabs with chamfered edges and fine sandblasting.</source>
        <translation>Płyty chodnikowe z fazowanymi krawędziami i drobnym piaskowaniem.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="105"/>
        <source>Rubble stone wall: flattened stones in mortar.</source>
        <translation>Mur z kamienia łamanego: spłaszczone kamienie w zaprawie.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="106"/>
        <source>Scraped (grain) plaster: dense, irregular grains.</source>
        <translation>Tynk „baranek”: gęste, nieregularne ziarna.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="107"/>
        <source>Boards with joints and wood grain; board ends at random positions.</source>
        <translation>Deski z fugami i usłojeniem; łączenia desek w losowych miejscach.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="108"/>
        <source>Beaver-tail roof tiles: rounded lower edges, each overlapping the one below.</source>
        <translation>Dachówka karpiówka: zaokrąglone dolne krawędzie, każda zachodzi na niższą.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="109"/>
        <source>Directional “V” tread: diagonal grooves from the centre to the shoulders and a central groove.</source>
        <translation>Bieżnik kierunkowy „V”: skośne rowki od środka ku barkom i rowek środkowy.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="110"/>
        <source>Off-road tread: large staggered blocks with wide self-cleaning grooves.</source>
        <translation>Bieżnik terenowy: duże przestawne klocki z szerokimi rowkami samooczyszczającymi.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="111"/>
        <source>Winter tread: blocks with zigzag sipes (cuts).</source>
        <translation>Bieżnik zimowy: klocki z zygzakowatymi lamelkami (nacięciami).</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="112"/>
        <source>Knobby tread (bicycle, off-road motorcycle): knobs in a checkerboard.</source>
        <translation>Bieżnik kostkowy (rower, motocykl terenowy): kostki w szachownicę.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="113"/>
        <source>Tread plate (teardrop): raised lenses alternating at ±45°.</source>
        <translation>Blacha ryflowana (łezkowa): wypukłe soczewki naprzemiennie pod ±45°.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="114"/>
        <source>Denim: 3/1 twill weave (diagonal ribs) with uneven yarn.</source>
        <translation>Dżins: splot skośny 3/1 (przekątne prążki) z nierównomierną przędzą.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="115"/>
        <source>Knit (purl/plain stitches): rows of V-shaped chains.</source>
        <translation>Dzianina (oczka lewe/prawe): rzędy łańcuszków w kształcie litery V.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="116"/>
        <source>Diamond quilting: padded cushions and stitching.</source>
        <translation>Pikowanie w romby: wypełnione poduszki i przeszycia.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="117"/>
        <source>Corduroy: rounded ribs with a short pile.</source>
        <translation>Sztruks: zaokrąglone prążki z krótkim włosem.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="118"/>
        <source>Basket weave: strands in threes, alternating along and across.</source>
        <translation>Plecionka koszykowa: pasma po trzy, naprzemiennie wzdłuż i w poprzek.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="119"/>
        <source>Linear (brushed) finish: fine, long scratches along u.</source>
        <translation>Szlif liniowy (szczotkowanie): drobne, długie rysy wzdłuż u.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="120"/>
        <source>Perlage (pearl finish): overlapping circles with fine grooves, as in watchmaking.</source>
        <translation>Szlif perłowy (perlage): nachodzące koła z drobnymi rowkami, jak w zegarmistrzostwie.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="121"/>
        <source>Ball-end mill marks: scallops between passes and fine feed marks.</source>
        <translation>Ślady frezu kulistego: muszelki między przejściami i drobne znaki posuwu.</translation>
    </message>
    <message>
        <location filename="../../pomoc.py" line="122"/>
        <source>Sandblasting: dense, shallow pits.</source>
        <translation>Piaskowanie: gęste, płytkie wżery.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="23"/>
        <source>Cannot determine the surface direction.</source>
        <translation>Nie można ustalić kierunku powierzchni.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="40"/>
        <source>Invalid point.</source>
        <translation>Nieprawidłowy punkt.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="175"/>
        <source>Unsupported surface type: {0}</source>
        <translation>Nieobsługiwany rodzaj powierzchni: {0}</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="177"/>
        <source>For an existing solid, set the allowed depth explicitly. The wall thickness is unknown.</source>
        <translation>Dla istniejącej bryły podaj świadomie dopuszczalne wgłębienie. Nie znamy grubości ścianki.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="211"/>
        <source>Invalid radius.</source>
        <translation>Nieprawidłowy promień.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="224"/>
        <source>Conical face without a circumference.</source>
        <translation>Ściana stożkowa bez obwodu.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="268"/>
        <source>This surface needs the FreeCAD libraries in the computation process (compatibility mode does not support it).</source>
        <translation>Ta powierzchnia wymaga bibliotek FreeCAD w procesie obliczeniowym (tryb zgodności jej nie obsługuje).</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="356"/>
        <location filename="../../silnik.py" line="143"/>
        <source>exact knurl</source>
        <translation>molet dokładny</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="445"/>
        <source>reading the face</source>
        <translation>wczytanie ściany</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="448"/>
        <source>A face refers to a non-existent parameter set.</source>
        <translation>Ściana wskazuje nieistniejący zestaw parametrów.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="451"/>
        <source>mesh subdivision</source>
        <translation>podział siatki</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="455"/>
        <source>No face selected.</source>
        <translation>Nie wybrano ściany.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="469"/>
        <source>The selected face must have a boundary separating it from the other faces.</source>
        <translation>Wybrana ściana musi mieć brzeg odgraniczający ją od pozostałych ścian.</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="491"/>
        <location filename="../../silnik.py" line="184"/>
        <location filename="../../silnik.py" line="208"/>
        <location filename="../../silnik.py" line="243"/>
        <source>relief</source>
        <translation>relief</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="516"/>
        <source>checking</source>
        <translation>kontrola</translation>
    </message>
    <message>
        <location filename="../../siatka.py" line="526"/>
        <source>The relief flipped a triangle; reduce the height or the lean.</source>
        <translation>Relief odwrócił trójkąt; zmniejsz amplitudę lub pochylenie.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="66"/>
        <source>Unknown shape or pattern.</source>
        <translation>Nieznany kształt lub wzór.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="67"/>
        <source>Unknown relief direction.</source>
        <translation>Nieznany kierunek reliefu.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="70"/>
        <location filename="../../silnik.py" line="98"/>
        <location filename="../../silnik.py" line="102"/>
        <source>Parameter is not finite: {0}</source>
        <translation>Parametr nie jest skończony: {0}</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="71"/>
        <source>Parameters out of the allowed range.</source>
        <translation>Parametry poza dopuszczalnym zakresem.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="72"/>
        <source>Negative hole diameter.</source>
        <translation>Ujemna średnica otworu.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="73"/>
        <source>The hole must be smaller than the cylinder.</source>
        <translation>Otwór musi być mniejszy od walca.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="75"/>
        <source>The wall would be too thin after applying the relief.</source>
        <translation>Zbyt cienka ścianka po wykonaniu reliefu.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="77"/>
        <source>Top diameter of the truncated cone: 0.8–300 mm.</source>
        <translation>Górna średnica stożka ściętego: 0,8–300 mm.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="78"/>
        <source>The relief is too deep for this radius.</source>
        <translation>Relief jest zbyt głęboki dla tego promienia.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="80"/>
        <source>Unknown second pattern.</source>
        <translation>Nieznany drugi wzór.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="81"/>
        <source>Invalid blend or skew.</source>
        <translation>Nieprawidłowe mieszanie lub skos.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="82"/>
        <source>Invalid random seed.</source>
        <translation>Nieprawidłowe ziarno.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="91"/>
        <source>Invalid height map.</source>
        <translation>Nieprawidłowa mapa wysokości.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="99"/>
        <source>Lean (undercut): from −60° to 60°.</source>
        <translation>Pochylenie (podcięcie): od −60° do 60°.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="38"/>
        <source>The mesh needs {0:,} triangles; the limit is {1:,}. Increase the pitch or reduce the dimensions.</source>
        <translation>Siatka wymaga {0:,} trójkątów; limit {1:,}. Zwiększ podziałkę lub zmniejsz wymiary.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="261"/>
        <source>Degenerate triangle.</source>
        <translation>Zdegenerowany trójkąt.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="297"/>
        <location filename="../../silnik.py" line="299"/>
        <source>self-intersection check</source>
        <translation>kontrola samoprzecięć</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="302"/>
        <source>The result has self-intersections ({0} triangle pairs), e.g. near {1} mm. Reduce the relief height or the lean.</source>
        <translation>Wynik ma samoprzecięcia ({0} par trójkątów), m.in. w okolicy {1} mm. Zmniejsz wysokość reliefu lub pochylenie.</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="312"/>
        <source>3MF export</source>
        <translation>eksport 3MF</translation>
    </message>
    <message>
        <location filename="../../silnik.py" line="323"/>
        <source>Not enough memory for this mesh. Increase the pitch or the mesh step, or select fewer faces.</source>
        <translation>Za mało pamięci na tę siatkę. Zwiększ podziałkę lub krok siatki albo wybierz mniej ścian.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="58"/>
        <source>Select faces of a single solid.</source>
        <translation>Zaznacz ściany jednej bryły.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="62"/>
        <source>Select a face of a solid (Ctrl — several faces). You can also click an existing relief.</source>
        <translation>Zaznacz ścianę bryły (Ctrl — kilka ścian). Można kliknąć także w istniejący relief.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="145"/>
        <source>No faces selected. Click a face of a solid or its relief in the 3D view (Ctrl — more faces).</source>
        <translation>Brak wybranych ścian. Kliknij ścianę bryły lub jej relief w widoku 3D (Ctrl — kolejne ściany).</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="146"/>
        <source>Selected: {0} — {1}</source>
        <translation>Wybrane: {0} — {1}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="153"/>
        <source>Select exactly one face of an existing solid.</source>
        <translation>Zaznacz dokładnie jedną ścianę istniejącej bryły.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="239"/>
        <source>Image file limit: 10 MB.</source>
        <translation>Limit pliku obrazu: 10 MB.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="243"/>
        <source>Image dimensions too large.</source>
        <translation>Zbyt duże wymiary obrazu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="248"/>
        <source>Qt could not read the image. Try PNG.</source>
        <translation>Qt nie odczytał obrazu. Spróbuj PNG.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="252"/>
        <source>The image is too narrow.</source>
        <translation>Obraz jest zbyt wąski.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="269"/>
        <source>The sketch contains no closed contours.</source>
        <translation>Szkic nie zawiera zamkniętych konturów.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="364"/>
        <source>Cylinder / knob</source>
        <translation>Walec / pokrętło</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="364"/>
        <source>Sleeve</source>
        <translation>Tuleja</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="364"/>
        <source>Plate</source>
        <translation>Płytka</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="365"/>
        <source>Truncated cone</source>
        <translation>Stożek ścięty</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="365"/>
        <source>Sphere</source>
        <translation>Kula</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="366"/>
        <source>Diameter / width</source>
        <translation>Średnica / szerokość</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="366"/>
        <source>Height / length</source>
        <translation>Wysokość / długość</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="367"/>
        <source>Hole diameter</source>
        <translation>Średnica otworu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="367"/>
        <source>Plate thickness</source>
        <translation>Grubość płytki</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="368"/>
        <source>Top cone diameter</source>
        <translation>Górna średnica stożka</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="391"/>
        <source>pitch {0} → {1} mm</source>
        <translation>podziałka {0} → {1} mm</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="392"/>
        <source>mesh step {0} → {1} mm</source>
        <translation>krok siatki {0} → {1} mm</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="394"/>
        <source>To stay within {0:,} triangles the settings were adapted: {1}. Your settings are kept; for the exact values texture a smaller area.</source>
        <translation>Aby nie przekroczyć {0:,} trójkątów, ustawienia zostały dopasowane: {1}. Twoje ustawienia pozostają zapisane; dokładne wartości uzyskasz na mniejszym obszarze.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="417"/>
        <location filename="../../surface_panel.py" line="564"/>
        <source>Surface Studio {0} — knurling and face textures</source>
        <translation>Surface Studio {0} — moletowanie i faktury ścian</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="453"/>
        <source>Height preview</source>
        <translation>Podgląd wysokości</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="464"/>
        <source>FACES</source>
        <translation>ŚCIANY</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="491"/>
        <source>Ready. The result will be a separate mesh object.</source>
        <translation>Gotowy. Wynik będzie osobnym obiektem siatkowym.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="506"/>
        <source>PATTERN LIBRARY</source>
        <translation>BIBLIOTEKA WZORÓW</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="507"/>
        <source>All</source>
        <translation>Wszystkie</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="511"/>
        <source>Search patterns…</source>
        <translation>Szukaj wzoru…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="539"/>
        <source>&lt;b&gt;Standalone textured solid&lt;/b&gt;</source>
        <translation>&lt;b&gt;Samodzielna bryła z fakturą&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="563"/>
        <source>Surface Studio {0} — textured solid</source>
        <translation>Surface Studio {0} — bryła z fakturą</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="565"/>
        <source>Create solid</source>
        <translation>Utwórz bryłę</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="565"/>
        <location filename="../../surface_panel.py" line="874"/>
        <source>Apply pattern to selected faces</source>
        <translation>Nałóż wzór na wybrane ściany</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="578"/>
        <source>Add faces to the relief of this solid</source>
        <translation>Dołączaj ściany do reliefu tej bryły</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="581"/>
        <source>Raised</source>
        <translation>Wypukły</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="582"/>
        <source>Inward</source>
        <translation>Wgłębny</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="583"/>
        <source>Relief</source>
        <translation>Relief</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="585"/>
        <source>Pitch</source>
        <translation>Podziałka</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="586"/>
        <source>Relief height / tooth depth</source>
        <translation>Wysokość reliefu / głębokość zęba</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="587"/>
        <source>Edge fade / run-out</source>
        <translation>Wygaszenie / wybieg na brzegu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="588"/>
        <source>Maximum mesh step</source>
        <translation>Maksymalny krok siatki</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="588"/>
        <source>Allowed depth¹</source>
        <translation>Dopuszczalne wgłębienie¹</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="590"/>
        <source>¹ The wall thickness is unknown — a depth greater than this value is rejected.</source>
        <translation>¹ Grubości ścianki nie znamy — wgłębienie większe niż ta wartość zostanie odrzucone.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="593"/>
        <source>Additional skew</source>
        <translation>Dodatkowy skos</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="594"/>
        <source>Lean (undercut)²</source>
        <translation>Pochylenie (podcięcie)²</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="595"/>
        <source>² Tangential shift proportional to height: leaning teeth, also with an undercut — geometry possible only with 3D printing. No self-intersections by design.</source>
        <translation>² Przesunięcie styczne proporcjonalne do wysokości: zęby pochylone, także z podcięciem — geometria możliwa tylko w druku 3D. Bez samoprzecięć z założenia.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="601"/>
        <source>Random seed</source>
        <translation>Ziarno losowości</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="603"/>
        <source>Band start</source>
        <translation>Początek strefy</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="603"/>
        <source>Band end</source>
        <translation>Koniec strefy</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="603"/>
        <source>Band fade</source>
        <translation>Wygaszenie strefy</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="605"/>
        <source>Band along the face (for a cylindrical face — along the axis).</source>
        <translation>Strefa wzdłuż ściany (dla ściany walcowej — wzdłuż osi).</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="610"/>
        <source>&lt;b&gt;Knurl tooth parameters&lt;/b&gt;</source>
        <translation>&lt;b&gt;Parametry zęba moletu&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="613"/>
        <source>Tooth angle</source>
        <translation>Kąt zęba</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="614"/>
        <source>Groove helix angle</source>
        <translation>Kąt pochylenia rowków</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="617"/>
        <source>default for the type</source>
        <translation>domyślna dla typu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="620"/>
        <source>Tooth asymmetry</source>
        <translation>Asymetria zęba</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="627"/>
        <source>None</source>
        <translation>Brak</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="631"/>
        <source>Second pattern</source>
        <translation>Drugi wzór</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="636"/>
        <source>Share of the second</source>
        <translation>Udział drugiego</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="637"/>
        <source>Smooth transition along the length</source>
        <translation>Płynne przejście wzdłuż długości</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="640"/>
        <source>Equation (u, v)</source>
        <translation>Równanie (u, v)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="641"/>
        <source>Load a PNG / JPG / SVG image…</source>
        <translation>Wczytaj rysunek PNG / JPG / SVG…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="642"/>
        <source>Texture from image</source>
        <translation>Faktura z rysunku</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="643"/>
        <source>Invert (light = recessed)</source>
        <translation>Odwróć (jasne = wgłębione)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="645"/>
        <source>Image brightness curve</source>
        <translation>Krzywa jasności rysunku</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="649"/>
        <source>Image smoothing</source>
        <translation>Wygładzanie rysunku</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="657"/>
        <source>&lt;b&gt;Pattern areas&lt;/b&gt;</source>
        <translation>&lt;b&gt;Obszary wzoru&lt;/b&gt;</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="658"/>
        <source>Exact knurl on flat and cylindrical faces</source>
        <translation>Molet dokładny na ścianie płaskiej i walcowej</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="661"/>
        <source>Smooth band around holes</source>
        <translation>Gładki pas wokół otworów</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="663"/>
        <source>U from %</source>
        <translation>U od %</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="663"/>
        <source>U to %</source>
        <translation>U do %</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="664"/>
        <source>V from %</source>
        <translation>V od %</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="664"/>
        <source>V to %</source>
        <translation>V do %</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="665"/>
        <source>Pattern</source>
        <translation>Wzór</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="665"/>
        <source>Height</source>
        <translation>Wysokość</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="670"/>
        <source>Add zone</source>
        <translation>Dodaj strefę</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="670"/>
        <source>Remove zone</source>
        <translation>Usuń strefę</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="674"/>
        <source>Zones on the face</source>
        <translation>Strefy na ścianie</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="676"/>
        <source>From image…</source>
        <translation>Z obrazu…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="677"/>
        <source>From sketch</source>
        <translation>Ze szkicu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="678"/>
        <source>Remove mask</source>
        <translation>Usuń maskę</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="683"/>
        <location filename="../../surface_panel.py" line="731"/>
        <source>Pattern mask</source>
        <translation>Maska wzoru</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="684"/>
        <location filename="../../surface_panel.py" line="757"/>
        <source>No mask — pattern on the whole face.</source>
        <translation>Brak maski — wzór na całej ścianie.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="687"/>
        <source>Invert mask</source>
        <translation>Odwróć maskę</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="689"/>
        <source>Mask transition width</source>
        <translation>Szerokość przejścia maski</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="703"/>
        <source>(main)</source>
        <translation>(główny)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="731"/>
        <location filename="../../surface_panel.py" line="1080"/>
        <source>Images (*.png *.svg *.jpg *.bmp)</source>
        <translation>Obrazy (*.png *.svg *.jpg *.bmp)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="739"/>
        <source>Image mask: {0} (white — pattern, black — smooth or second pattern).</source>
        <translation>Maska z obrazu: {0} (białe — wzór, czarne — gładko lub drugi wzór).</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="745"/>
        <source>Select a sketch with a closed contour in the tree, then click “From sketch”.</source>
        <translation>Zaznacz w drzewie szkic z zamkniętym konturem, a potem kliknij „Ze szkicu”.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="750"/>
        <source>Sketch mask error: {0}</source>
        <translation>Błąd maski ze szkicu: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="752"/>
        <source>Sketch mask: {0} (contours: {1}). Pattern inside the contours, projected along the sketch normal.</source>
        <translation>Maska ze szkicu: {0} (konturów: {1}). Wzór wewnątrz konturów, rzut wzdłuż normalnej szkicu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="764"/>
        <source>Printer profile</source>
        <translation>Profil drukarki</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="765"/>
        <source>Global self-intersection check (in the computation process)</source>
        <translation>Globalna kontrola samoprzecięć (w procesie obliczeniowym)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="772"/>
        <source>Computation time limit</source>
        <translation>Limit czasu obliczeń</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="773"/>
        <source>Also prepare a 3MF file</source>
        <translation>Przygotuj także plik 3MF</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="775"/>
        <source>Compatibility mode: triangulation in the GUI (may block)</source>
        <translation>Tryb zgodności: triangulacja w GUI (może blokować)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="777"/>
        <source>Choose Python interpreter…</source>
        <translation>Wybierz interpreter Python…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="779"/>
        <source>Hide the source solid after success (without deleting it)</source>
        <translation>Ukryj bryłę źródłową po powodzeniu (bez usuwania)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="823"/>
        <source>Pick faces</source>
        <translation>Wskazuj ściany</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="824"/>
        <source>Click faces in the 3D view (Ctrl — more faces). Also works on the relief.</source>
        <translation>Klikaj ściany w widoku 3D (Ctrl — kolejne ściany). Działa też na reliefie.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="826"/>
        <source>Clear selection</source>
        <translation>Wyczyść wybór</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="826"/>
        <source>Deselect all selected faces</source>
        <translation>Odznacz wszystkie wybrane ściany</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="828"/>
        <source>Load settings</source>
        <translation>Wczytaj ustawienia</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="829"/>
        <source>Show the pattern and parameters of the selected textured face to change them</source>
        <translation>Pokaż wzór i parametry wybranej ściany z reliefem, aby je zmienić</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="831"/>
        <location filename="../../surface_panel.py" line="1839"/>
        <source>Remove relief</source>
        <translation>Usuń relief</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="831"/>
        <location filename="../../surface_panel.py" line="1839"/>
        <source>Remove the relief from the selected faces (Ctrl+Z undoes)</source>
        <translation>Usuń relief z wybranych ścian (Ctrl+Z cofa)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="833"/>
        <location filename="../../surface_panel.py" line="1849"/>
        <source>Export STL/3MF</source>
        <translation>Eksport STL/3MF</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="833"/>
        <location filename="../../surface_panel.py" line="1849"/>
        <source>Save the relief to a file for printing</source>
        <translation>Zapisz relief do pliku do druku</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="841"/>
        <source>No open 3D view — open a document with a solid.</source>
        <translation>Brak otwartego widoku 3D — otwórz dokument z bryłą.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="866"/>
        <source>The selected solid no longer exists. Select the faces again.</source>
        <translation>Wybrana bryła już nie istnieje. Wskaż ściany ponownie.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="884"/>
        <source>Tooltips</source>
        <translation>Podpowiedzi</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="885"/>
        <source>Show tooltips explaining how each setting changes the result</source>
        <translation>Włącz dymki z objaśnieniem, jak każde ustawienie zmienia wynik</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="887"/>
        <source>Presets</source>
        <translation>Zestawy</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="888"/>
        <source>Saved setting presets: apply, save current, import or export the library</source>
        <translation>Zapisane zestawy ustawień: zastosuj, zapisz bieżące, importuj lub eksportuj bibliotekę</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="889"/>
        <source>Options</source>
        <translation>Opcje</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="890"/>
        <source>Interface language, restore defaults, diagnostic report</source>
        <translation>Język interfejsu, przywrócenie ustawień domyślnych, raport diagnostyczny</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="876"/>
        <source>Preview on model</source>
        <translation>Podgląd na modelu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="457"/>
        <source>2D preview of the pattern.</source>
        <translation>Podgląd 2D wzoru.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="877"/>
        <source>Quick, simplified relief in the 3D view (temporary object, the relief is not changed)</source>
        <translation>Szybki, uproszczony relief w widoku 3D (obiekt tymczasowy, bez zmiany reliefu)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="878"/>
        <source>Cancel</source>
        <translation>Anuluj</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="891"/>
        <source>Close</source>
        <translation>Zamknij</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="918"/>
        <source>Preset library error: {0}</source>
        <translation>Błąd biblioteki zestawów: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="923"/>
        <source>Save current settings as a preset…</source>
        <translation>Zapisz bieżące ustawienia jako zestaw…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="924"/>
        <source>Delete preset</source>
        <translation>Usuń zestaw</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="928"/>
        <source>Import presets from file…</source>
        <translation>Importuj zestawy z pliku…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="929"/>
        <source>Export library to file…</source>
        <translation>Eksportuj bibliotekę do pliku…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="933"/>
        <source>Save preset</source>
        <translation>Zapisz zestaw</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="933"/>
        <source>Preset name:</source>
        <translation>Nazwa zestawu:</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="942"/>
        <location filename="../../surface_panel.py" line="1266"/>
        <location filename="../../surface_panel.py" line="1280"/>
        <location filename="../../surface_panel.py" line="1305"/>
        <location filename="../../surface_panel.py" line="1345"/>
        <location filename="../../surface_panel.py" line="1389"/>
        <location filename="../../surface_panel.py" line="1519"/>
        <source>Error: {0}</source>
        <translation>Błąd: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="944"/>
        <source>Preset “{0}” saved.</source>
        <translation>Zapisano zestaw „{0}”.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="953"/>
        <source>Preset error: {0}</source>
        <translation>Błąd zestawu: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="955"/>
        <source>Preset “{0}” applied.</source>
        <translation>Zastosowano zestaw „{0}”.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="959"/>
        <source>Preset “{0}” deleted.</source>
        <translation>Usunięto zestaw „{0}”.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="962"/>
        <source>Import presets</source>
        <translation>Importuj zestawy</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="962"/>
        <location filename="../../surface_panel.py" line="974"/>
        <source>Surface Studio presets (*.json)</source>
        <translation>Zestawy Surface Studio (*.json)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="968"/>
        <source>Import error: {0}</source>
        <translation>Błąd importu: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="970"/>
        <source>Presets imported: {0} new.</source>
        <translation>Zaimportowano zestawy: {0} nowych.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="973"/>
        <source>Export presets</source>
        <translation>Eksportuj zestawy</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="980"/>
        <source>Export error: {0}</source>
        <translation>Błąd eksportu: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="982"/>
        <source>Preset library exported: {0}</source>
        <translation>Wyeksportowano bibliotekę zestawów: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1025"/>
        <source>Pitch set to {0} mm for this pattern, so that its finest grooves are not narrower than the nozzle. You can change it.</source>
        <translation>Podziałka dobrana do wzoru: {0} mm — najdrobniejsze rowki nie są węższe niż dysza. Możesz ją zmienić.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1066"/>
        <source>No matching patterns.</source>
        <translation>Brak pasujących wzorów.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1073"/>
        <source>Select the Python interpreter shipped with FreeCAD</source>
        <translation>Wskaż interpreter Python dostarczony z FreeCAD</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1076"/>
        <source>Interpreter: {0}</source>
        <translation>Interpreter: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1080"/>
        <source>Height map</source>
        <translation>Mapa wysokości</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1105"/>
        <source>Loaded image</source>
        <translation>Wczytany rysunek</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1188"/>
        <source>Mask loaded from saved settings.</source>
        <translation>Maska wczytana z zapisanych ustawień.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1203"/>
        <source>Tooth parameters apply to patterns in the “Exact knurling” category.</source>
        <translation>Parametry zęba dotyczą wzorów z kategorii „Moletowanie dokładne”.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1208"/>
        <source>Tooth parameter error: {0}</source>
        <translation>Błąd parametrów zęba: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1210"/>
        <source>Sharp tooth depth {0:.3f} mm, used {1:.3f} mm. On flat and cylindrical faces the knurl is built exactly; on other faces it is sampled by the mesh (reduce “Maximum mesh step” for sharper edges).</source>
        <translation>Głębokość ostrego zęba {0:.3f} mm, użyta {1:.3f} mm. Na ścianach płaskich i walcowych molet jest budowany dokładnie; na innych jest próbkowany siatką (dla ostrzejszych krawędzi zmniejsz „Maksymalny krok siatki”).</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1246"/>
        <source>2D preview of a {0} × {0} mm area (not the final geometry).</source>
        <translation>Podgląd 2D pola {0} × {0} mm (nie gotowa geometria).</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1249"/>
        <source>Preview unavailable: check the map, equation or tooth parameters.</source>
        <translation>Podgląd niedostępny: sprawdź mapę, równanie lub parametry zęba.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1270"/>
        <source>The selected face has no relief yet.</source>
        <translation>Wybrana ściana nie ma jeszcze reliefu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1273"/>
        <source>Settings of face {0} loaded. Change them and apply the pattern again — the face will be replaced.</source>
        <translation>Wczytano ustawienia ściany {0}. Zmień je i nałóż wzór ponownie — ściana zostanie zastąpiona.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1287"/>
        <source>Editing the relief: change the settings and apply the pattern to replace the selected faces.</source>
        <translation>Edycja reliefu: zmień ustawienia i nałóż wzór, aby zastąpić wybrane ściany.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1295"/>
        <source>A computation is running — start the update after it finishes.</source>
        <translation>Trwa obliczanie — aktualizację uruchom po jego zakończeniu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1298"/>
        <source>The relief has no source solid (deleted?) — it cannot be updated.</source>
        <translation>Relief nie ma bryły źródłowej (usunięta?) — nie można go zaktualizować.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1308"/>
        <source>The relief has no saved faces — apply the pattern again.</source>
        <translation>Relief nie ma zapisanych ścian — nałóż wzór ponownie.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1319"/>
        <source>No out-of-date reliefs. Select a relief in the tree to recompute it anyway.</source>
        <translation>Brak nieaktualnych reliefów. Zaznacz relief w drzewie, aby przeliczyć go mimo to.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1330"/>
        <source>Select a relief in the tree to toggle it with the source solid.</source>
        <translation>Zaznacz relief w drzewie, aby przełączyć go z bryłą źródłową.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1334"/>
        <source>The source solid is shown — you can edit it.</source>
        <translation>Pokazano bryłę źródłową — możesz ją edytować.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1334"/>
        <source>The relief is shown.</source>
        <translation>Pokazano relief.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1349"/>
        <source>The selected faces have no relief.</source>
        <translation>Zaznaczone ściany nie mają reliefu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1355"/>
        <source>Surface Studio — remove relief</source>
        <translation>Surface Studio — usuń relief</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1362"/>
        <source>Relief removed (Ctrl+Z undoes). The source solid is visible again.</source>
        <translation>Usunięto relief (Ctrl+Z cofa). Bryła źródłowa jest znów widoczna.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1381"/>
        <source>Select a Python 3.9 or newer interpreter</source>
        <translation>Wskaż interpreter Python 3.9 lub nowszy</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1400"/>
        <source>Choose a pattern.</source>
        <translation>Wybierz wzór.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1453"/>
        <source>Computing in a separate process. You can keep working in FreeCAD.</source>
        <translation>Obliczanie w osobnym procesie. Możesz nadal pracować w FreeCAD.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1477"/>
        <source>Computing in a separate process: {0}. You can keep working.</source>
        <translation>Obliczanie w osobnym procesie: {0}. Możesz nadal pracować.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1485"/>
        <source>Cancelling…</source>
        <translation>Anulowanie…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1494"/>
        <source>Python could not be started: {0}</source>
        <translation>Nie uruchomiono Pythona: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1508"/>
        <source>Time limit exceeded; the model was not changed.</source>
        <translation>Przekroczono limit czasu; nie zmieniono modelu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1509"/>
        <source>Cancelled. The model was not changed.</source>
        <translation>Anulowano. Nie zmieniono modelu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1513"/>
        <source>{0} (details in a separate window)</source>
        <translation>{0} (szczegóły w osobnym oknie)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1516"/>
        <source>The target document was closed.</source>
        <translation>Dokument docelowy został zamknięty.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1538"/>
        <source>Surface Studio — error details</source>
        <translation>Surface Studio — szczegóły błędu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1544"/>
        <source>Copy to clipboard</source>
        <translation>Kopiuj do schowka</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1559"/>
        <source>Surface Studio preview (temporary)</source>
        <translation>Podgląd Surface Studio (tymczasowy)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1568"/>
        <source>Preview: {0:,} triangles (simplified). “Apply pattern” creates the real relief; the preview will disappear.</source>
        <translation>Podgląd: {0:,} trójkątów (uproszczony). „Nałóż wzór” utworzy właściwy relief; podgląd zniknie.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1586"/>
        <source>Interface language</source>
        <translation>Język interfejsu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1589"/>
        <source>Same as FreeCAD</source>
        <translation>Jak w FreeCAD</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1594"/>
        <source>Restore default settings</source>
        <translation>Przywróć ustawienia domyślne</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1595"/>
        <source>Diagnostic report…</source>
        <translation>Raport diagnostyczny…</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1599"/>
        <source>The language will change after FreeCAD is restarted.</source>
        <translation>Język zostanie zmieniony po ponownym uruchomieniu FreeCAD.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1604"/>
        <source>Default settings restored.</source>
        <translation>Przywrócono ustawienia domyślne.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1612"/>
        <source>Diagnostic report error: {0}</source>
        <translation>Błąd raportu diagnostycznego: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1614"/>
        <source>Report saved locally (nothing is sent): {0}</source>
        <translation>Raport zapisano lokalnie (nic nie jest wysyłane): {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1624"/>
        <source>The source solid was deleted during the computation — the result was discarded.</source>
        <translation>Bryła źródłowa została usunięta podczas obliczeń — wynik odrzucono.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1628"/>
        <source>The source solid cannot be read — the result was discarded.</source>
        <translation>Nie można odczytać bryły źródłowej — wynik odrzucono.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1630"/>
        <source>The solid changed during the computation — the result was discarded, the relief is unchanged.</source>
        <translation>Bryła zmieniła się podczas obliczeń — wynik odrzucono, relief pozostał bez zmian.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1666"/>
        <source>Relief — {0}</source>
        <translation>Relief — {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1668"/>
        <source>Surface Studio — relief</source>
        <translation>Surface Studio — relief</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1708"/>
        <source>Done: {0:,} triangles. The source was not changed.</source>
        <translation>Gotowe: {0:,} trójkątów. Źródło nie zostało zmienione.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1710"/>
        <source>Faces with relief: {0}.</source>
        <translation>Ściany z reliefem: {0}.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1712"/>
        <source>Teeth around the circumference: {0}, pitch {1} mm.</source>
        <translation>Zębów na obwodzie: {0}, podziałka {1} mm.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1714"/>
        <source>Self-intersection check: none found.</source>
        <translation>Kontrola samoprzecięć: brak.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1718"/>
        <source>Note: on this face the pattern changes scale up to ×{0:.2f} (cone, sphere, torus or uneven surface) — check the preview on the model.</source>
        <translation>Uwaga: na tej ścianie wzór zmienia skalę do ×{0:.2f} (stożek, kula, torus lub nierównomierna powierzchnia) — sprawdź podgląd na modelu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1726"/>
        <source>Save result</source>
        <translation>Zapisz wynik</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1735"/>
        <location filename="../../surface_panel.py" line="1782"/>
        <source>Saved {0}</source>
        <translation>Zapisano {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1737"/>
        <location filename="../../surface_panel.py" line="1784"/>
        <source>Save error: {0}</source>
        <translation>Błąd zapisu: {0}</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1772"/>
        <source>Pick a textured face or select a relief in the tree to export it.</source>
        <translation>Wskaż ścianę z reliefem albo zaznacz relief w drzewie, aby go wyeksportować.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1774"/>
        <source>Export relief</source>
        <translation>Eksport reliefu</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1815"/>
        <source>Texture generator</source>
        <translation>Generator struktur</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1816"/>
        <source>Generate a solid, knurl or relief of the selected face for 3D printing</source>
        <translation>Generuj bryłę, molet lub relief wybranej ściany do druku 3D</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1834"/>
        <source>Texture faces</source>
        <translation>Moletuj ściany</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1835"/>
        <source>Open the panel: click faces of the solid, choose a pattern, apply. Further faces join the relief.</source>
        <translation>Otwórz panel: klikaj ściany bryły, wybierz wzór, nałóż. Kolejne ściany dołączają się do reliefu.</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1837"/>
        <source>Face settings</source>
        <translation>Ustawienia ściany</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1838"/>
        <source>Load the pattern and parameters of the selected textured face to change them</source>
        <translation>Wczytaj wzór i parametry wybranej ściany z reliefem, aby je zmienić</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1841"/>
        <source>Recompute the relief after the solid changed — patterns and face parameters are kept</source>
        <translation>Przelicz relief po zmianie bryły — wzory i parametry ścian zostają zachowane</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1843"/>
        <source>Solid ↔ relief</source>
        <translation>Bryła ↔ relief</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1844"/>
        <source>Show the source solid for further editing, or the relief again (Ctrl+Z undoes)</source>
        <translation>Pokaż bryłę źródłową do dalszej edycji albo z powrotem relief (Ctrl+Z cofa)</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1846"/>
        <source>Textured solid</source>
        <translation>Bryła z fakturą</translation>
    </message>
    <message>
        <location filename="../../surface_panel.py" line="1847"/>
        <source>New standalone solid with a pattern: cylinder/knob, sleeve, plate, cone, sphere</source>
        <translation>Nowa samodzielna bryła z wzorem: walec/pokrętło, tuleja, płytka, stożek, kula</translation>
    </message>
    <message>
        <location filename="../../walidacja.py" line="16"/>
        <source>The source or resulting mesh is not closed and consistently oriented. Operation stopped; the source was kept.</source>
        <translation>Siatka źródłowa lub wynikowa nie jest zamknięta i spójnie zorientowana. Operacja przerwana; źródło zachowano.</translation>
    </message>
    <message>
        <location filename="../../walidacja.py" line="43"/>
        <source>Degenerate mesh triangle.</source>
        <translation>Zdegenerowany trójkąt siatki.</translation>
    </message>
    <message>
        <location filename="../../walidacja.py" line="52"/>
        <source>The mesh does not have a positive volume.</source>
        <translation>Siatka nie ma dodatniej objętości.</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="15"/>
        <source>Exact knurling</source>
        <translation>Moletowanie dokładne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Classic</source>
        <translation>Klasyczne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Straight</source>
        <translation>Proste</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Diagonal right</source>
        <translation>Skośne prawe</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Diagonal left</source>
        <translation>Skośne lewe</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Raised diamonds</source>
        <translation>Romby wypukłe</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Recessed diamonds</source>
        <translation>Romby wklęsłe</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Raised grid</source>
        <translation>Kratka wypukła</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="16"/>
        <source>Recessed grid</source>
        <translation>Kratka wklęsła</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Geometric</source>
        <translation>Geometryczne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Periodic cells</source>
        <translation>Komórki okresowe</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Hemispheres</source>
        <translation>Półkule</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Pyramids</source>
        <translation>Piramidy</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Cones</source>
        <translation>Stożki</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Rings</source>
        <translation>Pierścienie</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Flutes</source>
        <translation>Ryfle</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Herringbone</source>
        <translation>Jodełka</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Checkerboard</source>
        <translation>Szachownica</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Small bricks</source>
        <translation>Cegiełki</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Honeycomb</source>
        <translation>Plaster miodu</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Triangles</source>
        <translation>Trójkąty</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Weave</source>
        <translation>Splot</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Twill weave</source>
        <translation>Splot skośny</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Spirals</source>
        <translation>Spirale</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Crosses</source>
        <translation>Krzyże</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Rosettes</source>
        <translation>Rozety</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="17"/>
        <source>Eyelets</source>
        <translation>Oczka</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Mathematical</source>
        <translation>Matematyczne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Wave interference</source>
        <translation>Interferencja fal</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Wavy maze</source>
        <translation>Labirynt falisty</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Gyroid-inspired relief</source>
        <translation>Relief inspirowany gyroidem</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Voronoi — edges</source>
        <translation>Voronoi — granice</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Voronoi — cells</source>
        <translation>Voronoi — komórki</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Gradient noise</source>
        <translation>Szum gradientowy</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Fractal noise</source>
        <translation>Szum fraktalny</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Fivefold quasicrystal</source>
        <translation>Kwazikryształ pięciokrotny</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Logarithmic spiral — golden ratio</source>
        <translation>Spirala logarytmiczna — złoty podział</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Reaction–diffusion</source>
        <translation>Reakcja–dyfuzja</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Moiré</source>
        <translation>Mora</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Irregular waves</source>
        <translation>Fale nieregularne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="18"/>
        <source>Swirling bands</source>
        <translation>Wirujące pasy</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Organic</source>
        <translation>Organiczne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Stylised scales</source>
        <translation>Łuski stylizowane</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Grained leather</source>
        <translation>Skóra ziarnista</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Bark</source>
        <translation>Kora</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Wood grain</source>
        <translation>Usłojenie drewna</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Hammered finish</source>
        <translation>Młotkowanie</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Sharkskin-inspired riblets</source>
        <translation>Żeberka inspirowane skórą rekina</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Fingerprint lines</source>
        <translation>Linie papilarne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Stylised coral</source>
        <translation>Koral stylizowany</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Pebbles</source>
        <translation>Otoczaki</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="19"/>
        <source>Dunes</source>
        <translation>Wydmy</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>3D printing only</source>
        <translation>Tylko druk 3D</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Phyllotaxis — golden angle</source>
        <translation>Filotaksja — złoty kąt</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Truchet tiles</source>
        <translation>Kafle Truchet</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Hilbert curve (8×8 tile)</source>
        <translation>Krzywa Hilberta (kafel 8×8)</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Chain mail</source>
        <translation>Kolczuga</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Directional scales</source>
        <translation>Łuski kierunkowe</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Rings with increasing pitch</source>
        <translation>Pierścienie o rosnącej podziałce</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Eight-pointed stars</source>
        <translation>Gwiazdy ośmioramienne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="20"/>
        <source>Diamond cut</source>
        <translation>Szlif diamentowy</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="21"/>
        <source>Custom</source>
        <translation>Własne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="21"/>
        <source>Height map from PNG / SVG</source>
        <translation>Mapa wysokości PNG / SVG</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="21"/>
        <source>Mathematical equation</source>
        <translation>Równanie matematyczne</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="88"/>
        <source>Equation: limit of 300 characters.</source>
        <translation>Równanie: limit 300 znaków.</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="91"/>
        <source>The equation is too complex.</source>
        <translation>Równanie jest zbyt złożone.</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="93"/>
        <source>Element not allowed in the equation; write powers as products.</source>
        <translation>Niedozwolony element równania; potęgi zapisuj jako iloczyn.</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="94"/>
        <source>Unknown name in the equation: {0}</source>
        <translation>Nieznana nazwa w równaniu: {0}</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="95"/>
        <source>Function not allowed.</source>
        <translation>Niedozwolona funkcja.</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="96"/>
        <source>Constant not allowed.</source>
        <translation>Niedozwolona stała.</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="175"/>
        <source>The equation returns an infinite value.</source>
        <translation>Równanie zwraca wartość nieskończoną.</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="177"/>
        <source>Unknown pattern: {0}</source>
        <translation>Nieznany wzór: {0}</translation>
    </message>
    <message>
        <location filename="../../wzory.py" line="331"/>
        <source>Zone: start &lt; end, range 0–100%, fade &gt; 0 and up to 50%.</source>
        <translation>Strefa: początek &lt; koniec, zakres 0–100%, wygaszenie &gt; 0 i do 50%.</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="400"/>
        <source>Leathers and nature</source>
        <translation>Skóry i natura</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="400"/>
        <source>Snakeskin</source>
        <translation>Skóra węża</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="400"/>
        <source>Crocodile leather</source>
        <translation>Skóra krokodyla</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="400"/>
        <source>Cowhide (grain side)</source>
        <translation>Skóra bydlęca (lico)</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="401"/>
        <source>Ostrich leather</source>
        <translation>Skóra strusia</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="401"/>
        <source>Lizard scales</source>
        <translation>Łuski jaszczurki</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="401"/>
        <source>Grass</source>
        <translation>Trawa</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="402"/>
        <source>Leaf venation</source>
        <translation>Unerwienie liścia</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="402"/>
        <source>Leaves</source>
        <translation>Liście</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="402"/>
        <source>Porous stone</source>
        <translation>Kamień porowaty</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="403"/>
        <source>Masonry and paving</source>
        <translation>Mur i bruk</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="403"/>
        <source>Brick — stretcher bond</source>
        <translation>Cegła — wiązanie wozówkowe</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="403"/>
        <source>Brick — Flemish (Polish) bond</source>
        <translation>Cegła — wiązanie polskie</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="404"/>
        <source>Brick — English bond</source>
        <translation>Cegła — wiązanie angielskie</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="404"/>
        <source>Brick — English cross bond</source>
        <translation>Cegła — wiązanie krzyżowe</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="405"/>
        <source>Brick — stack bond</source>
        <translation>Cegła — układ stosowy</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="405"/>
        <source>Granite setts</source>
        <translation>Kostka granitowa</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="406"/>
        <source>Paving slabs</source>
        <translation>Płyty chodnikowe</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="406"/>
        <source>Rubble stone</source>
        <translation>Kamień łamany</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="407"/>
        <source>Textured render (“lamb” plaster)</source>
        <translation>Tynk „baranek”</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="407"/>
        <source>Boards</source>
        <translation>Deski</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="407"/>
        <source>Beaver-tail roof tiles</source>
        <translation>Dachówka karpiówka</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="408"/>
        <source>Treads and grips</source>
        <translation>Bieżniki i chwyty</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="408"/>
        <source>Directional “V” tread</source>
        <translation>Bieżnik kierunkowy „V”</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="408"/>
        <source>Off-road tread</source>
        <translation>Bieżnik terenowy</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="409"/>
        <source>Winter tread with sipes</source>
        <translation>Bieżnik zimowy z lamelkami</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="409"/>
        <source>Block tread</source>
        <translation>Bieżnik kostkowy</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="410"/>
        <source>Chequer plate (teardrop)</source>
        <translation>Blacha ryflowana (łezkowa)</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="411"/>
        <source>Fabrics</source>
        <translation>Tkaniny</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="411"/>
        <source>Denim (3/1 twill)</source>
        <translation>Dżins (splot 3/1)</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="411"/>
        <source>Knit</source>
        <translation>Dzianina</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="411"/>
        <source>Diamond quilting</source>
        <translation>Pikowanie w romby</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="412"/>
        <source>Corduroy</source>
        <translation>Sztruks</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="412"/>
        <source>Basket weave</source>
        <translation>Plecionka koszykowa</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="413"/>
        <source>Metal finishes</source>
        <translation>Wykończenia metalu</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="413"/>
        <source>Brushed aluminium</source>
        <translation>Aluminium szczotkowane</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="413"/>
        <source>Perlage (pearl grain)</source>
        <translation>Szlif perłowy (perlage)</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="414"/>
        <source>Ball-end mill marks</source>
        <translation>Ślady frezu kulistego</translation>
    </message>
    <message>
        <location filename="../../wzory_dodatkowe.py" line="414"/>
        <source>Sandblasted</source>
        <translation>Piaskowanie</translation>
    </message>
    <message>
        <location filename="../../zadanie.py" line="101"/>
        <source>The worker process did not create a file.</source>
        <translation>Proces roboczy nie utworzył pliku.</translation>
    </message>
    <message>
        <location filename="../../zestawy.py" line="30"/>
        <source>The preset file is too large.</source>
        <translation>Plik zestawów jest zbyt duży.</translation>
    </message>
    <message>
        <location filename="../../zestawy.py" line="34"/>
        <source>The preset library is damaged. Saving a new preset keeps a copy of the damaged file.</source>
        <translation>Biblioteka zestawów jest uszkodzona. Zapisanie nowego zestawu zachowa kopię uszkodzonego pliku.</translation>
    </message>
    <message>
        <location filename="../../zestawy.py" line="36"/>
        <source>This is not a Surface Studio preset file.</source>
        <translation>To nie jest plik zestawów Surface Studio.</translation>
    </message>
    <message>
        <location filename="../../zestawy.py" line="38"/>
        <source>The preset file comes from a newer version of Surface Studio.</source>
        <translation>Plik zestawów pochodzi z nowszej wersji Surface Studio.</translation>
    </message>
    <message>
        <location filename="../../zestawy.py" line="74"/>
        <source>Enter a preset name.</source>
        <translation>Podaj nazwę zestawu.</translation>
    </message>
</context>
</TS>
