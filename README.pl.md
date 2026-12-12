# Surface Studio 1.2.0-rc.1 dla FreeCAD

[English](README.md) · [MIT](LICENSE) · [Zgłaszanie błędów](https://github.com/SQ2KRR/SurfaceStudio/issues)

Niezależne środowisko FreeCAD do tworzenia funkcjonalnych i dekoracyjnych reliefów oraz drukowalnych struktur przestrzennych. **182 wzory i tryby, 22 rodziny, kokpit Precision 02 (Kaliber)**. Powstaje rzeczywista siatka, a nie faktura graficzna. Źródłową bryłę można dalej edytować. Praca offline, bez rejestracji i telemetrii.

## Instalacja

1. Zamknij FreeCAD. Poprzedni folder `SurfaceStudio` przenieś poza `Mod` jako kopię zapasową.
2. Rozpakuj cały folder `SurfaceStudio` do katalogu `Mod` użytkownika. Ścieżkę odczytasz w konsoli Pythona FreeCAD poleceniem `print(App.getUserAppDataDir())`. Plik `package.xml` ma znajdować się w `Mod/SurfaceStudio`.
3. Uruchom FreeCAD i wybierz Surface Studio. Pierwsze próby wykonuj na kopii modelu.

## Funkcje

- Dokładne moletowanie obsługiwanych płaszczyzn i walców, reliefy dekoracyjne, maski, strefy, mieszanie wzorów, mapa wysokości z obrazu oraz obraz dopasowany do całej ściany.
- Siedem nowych rodzin atlasu: polskie zdobnictwo, secesja, antyk, geometria optyczna, mechanika precyzyjna, bionika i ornamenty zwierzęce. Autorskie interpretacje, nie wierne kopie zabytków.
- Struktury 3MF: przeplecione elementy, koszyki i inne konstrukcje. Osobny Python i biblioteki — użyj diagnostyki i poleceń przygotowania w panelu. Program nie instaluje ich samoczynnie. Zwykłe reliefy korzystają ze środowiska FreeCAD.
- Metadane `OpisPowierzchniJSON` dla rysunków technicznych; rozróżnienie wartości zadanych i zastosowanych, jeżeli są dostępne. Nie są to pomiary Ra/Rz ani potwierdzenie zgodności z normą.
- W4: **Udostępnij ściany bryły** umożliwia zaznaczenie ściany źródłowej pod reliefem, **Pokaż tylko siatkę reliefu** pozwala ocenić także faktury wklęsłe. Po dodaniu operacji w Part Design wybierz **Przelicz na końcu Body**. W razie niejednoznacznego dopasowania wskaż ściany ręcznie. Eksportuj sam relief. Eksport w panelu sprawdza aktualność źródła, ale niezależne polecenia eksportowe FreeCAD nie wykonują tej kontroli.

## Języki

Polski, angielski, niemiecki, francuski, włoski, hiszpański, portugalski (Portugalia i Brazylia), czeski, słowacki, ukraiński, rosyjski, niderlandzki, chiński uproszczony, japoński, koreański. Wybierz Opcje → Język i uruchom ponownie FreeCAD. Wszystkie 182 nazwy wzorów i 22 nazwy rodzin mają wpisy we wszystkich 16 wariantach językowych. Część specjalistycznej pomocy i komunikatów w innych językach niż polski i angielski pozostaje po angielsku. Nie wykonano niezależnego odbioru językowego i graficznego wszystkich tłumaczeń.

## Stan wydania

Wersja kandydująca, nie potwierdzone wydanie stabilne. Zaliczone lokalne próby atlasu (21 płytek, 7 małych walców), katalogów językowych oraz logiki aktualności źródła W4. W4 wcześniej testowano w FreeCAD 1.0 w osobnym środowisku. Przed stabilnym wydaniem nadal potrzebne są: natywny odbiór Windows/Linux w FreeCAD 1.1.3, pełna regresja, rzeczywista integracja TechDraw i próby wydruków. Atlas działa obecnie jako powtarzalne kafle. Nie dołączono przekonwertowanych fontów; Precision 02 używa zainstalowanych IBM Plex lub zamienników systemowych. Zobacz `RELEASE_NOTES.md` i `THIRD_PARTY_NOTICES.md`.


[Download / Pobierz ZIP](wydania/SurfaceStudio_1.2.0-rc.1_MOD.zip?raw=true)
