<p align="center">
  <img src="docs/media/banner_pl.png" alt="Surface Studio — FreeCAD workbench" width="100%">
</p>
<p align="center"><strong>Polski</strong> · <a href="README.md"><strong>English</strong></a> · <a href="LICENSE">Licencja MIT</a></p>

# Surface Studio dla FreeCAD

**Zamień zwykłe ściany modelu CAD w rzeczywiste, funkcjonalne i dekoracyjne struktury przestrzenne.**

Projekt zaczął się od praktycznej potrzeby: jak wykonać moletowanie elementu do druku 3D bez tworzenia setek osobnych operacji konstrukcyjnych? Z czasem powstało całe środowisko robocze FreeCAD do generowania struktur powierzchniowych, dokładnego moletowania i reliefów. Nie jest to nakładanie tekstury graficznej — powstaje rzeczywista geometria, którą można wyeksportować do programu przygotowującego wydruk.

| 100 wzorów | Model parametryczny | STL / 3MF | Otwarty kod |
| :---: | :---: | :---: | :---: |
| Techniczne, organiczne i dekoracyjne | Dalsza edycja bryły źródłowej | Rzeczywista siatka | MIT · offline · bez rejestracji |

## Zobacz program w działaniu

![Surface Studio 1.0.0 — faktura organiczna na obudowie w FreeCAD](docs/media/organic.png)

*Rzeczywista sesja Surface Studio 1.0.0 w FreeCAD 26.3 pod Windows. Obudowa pochodzi z projektu hobbystycznego, nie jest makietą demonstracyjną.*

| Pikowanie w romby | Struktura inspirowana szlifem perłowym |
| :---: | :---: |
| ![Pikowanie na modelu](docs/media/diamond.png) | ![Szlif perłowy na modelu](docs/media/perlage.png) |

## Znacznie więcej niż moletowanie

- **Powierzchnie użytkowe:** pokrętła, uchwyty, rękojeści, bieżniki i wzory techniczne.
- **Powierzchnie dekoracyjne:** skóry, tkaniny, bruk, struktury organiczne i matematyczne, faktury inspirowane obróbką metalu.
- **Dokładne moletowanie:** profile inspirowane RAA/RBL/RBR/RGE/RGV/RKE/RKV na obsługiwanych ścianach płaskich i walcowych, z regulacją podziałki i profilu. Nie deklarujemy zgodności z DIN 82.
- **Swobodne rozmieszczanie struktur:** wiele ścian i stref, maski z obrazu lub szkicu, wygaszanie na krawędziach, reliefy wypukłe i wgłębne oraz mieszanie wzorów.
- **Własne projekty:** mapy wysokości PNG/JPG/SVG, równania matematyczne i zapisywane zestawy parametrów.
- **Generator samodzielnych brył:** pokrętła, tuleje, płytki, stożki i kule z fakturą.

<details>
<summary><strong>Zobacz bibliotekę wzorów</strong></summary>

![Katalog wzorów proceduralnych](dokumentacja/obrazy/katalog_wzorow.png)

[Pełny katalog wzorów](dokumentacja/KATALOG_WZOROW.md)
</details>

## Projektowanie bez utraty modelu źródłowego

1. Otwórz bryłę parametryczną i wybierz środowisko **Surface Studio**.
2. Wskaż jedną lub kilka ścian w widoku 3D, wybierz wzór i ustaw podziałkę, wysokość oraz pozostałe parametry.
3. Sprawdź podgląd i nałóż wzór. Główne obliczenia są wykonywane w osobnym procesie, z paskiem postępu i możliwością anulowania.
4. Kontynuuj projektowanie przez **Bryła ↔ relief**. Po zmianie geometrii zaktualizuj powiązany relief; niejednoznaczne dopasowanie ścian wymaga ponownego wskazania.
5. Wyeksportuj **relief**, a nie jednocześnie relief i bryłę źródłową, do STL lub 3MF.

![Obliczenia w osobnym procesie — rzeczywista sesja FreeCAD](docs/media/processing.png)

Bryła źródłowa pozostaje zachowana. Wynik teksturowania jest siatką, nie kolejną bryłową operacją Part Design. Dodatek jest przeznaczony przede wszystkim do druku 3D. Dokładne moletowanie dotyczy obsługiwanych ścian płaskich i walcowych oraz zgodnych ustawień; powierzchnie krzywoliniowe mają dodatkowe ograniczenia.

## Instalacja

[Pobierz ZIP z kodem dodatku](https://github.com/SQ2KRR/SurfaceStudio/archive/refs/heads/main.zip). Makro instalacyjne obsługuje także archiwum pobrane bezpośrednio z GitHuba.

**Aktualne wydanie: 1.0.0.** Opracowane i używane w FreeCAD 26.3 pod Windows. Pakiet deklaruje minimalną wersję FreeCAD 1.0; pozostałe wersje i systemy wymagają dalszych prób.

1. Pobierz `SurfaceStudio_1.0.0.zip` z zakładki [Releases](../../releases).
2. W FreeCAD włącz **Widok → Panele → Konsola Pythona**. W Windows wykonaj:

   ```python
   import os; os.startfile(os.path.join(App.getUserAppDataDir(), "Mod"))
   ```

   W innych systemach `print(App.getUserAppDataDir())` pokaże katalog danych użytkownika; otwórz jego podfolder `Mod`.
3. Zamknij FreeCAD. Przenieś starszą wersję dodatku poza `Mod`, a następnie wypakuj do `Mod` katalog `SurfaceStudio` (ma zawierać `package.xml`).
4. Uruchom FreeCAD i wybierz środowisko **Surface Studio**.

Standardowa instalacja FreeCAD nie powinna wymagać dodatkowych pakietów. Dostępne jest również makro instalacyjne. Zgłoszenie do oficjalnego menedżera dodatków jest planowane — dodatek nie jest jeszcze deklarowany jako wpisany do indeksu.

## Dokumentacja i pomoc

| Materiał | Odnośnik |
| --- | --- |
| Instrukcja użytkownika | [Polski](dokumentacja/INSTRUKCJA.md) · [English](dokumentacja/MANUAL_EN.md) |
| Biblioteka wzorów | [Katalog](dokumentacja/KATALOG_WZOROW.md) |
| Ograniczenia | [Znane ograniczenia](dokumentacja/OGRANICZENIA_I_ZADANIA.md) |
| Tłumaczenia | [Stan i instrukcja](dokumentacja/TLUMACZENIA.md) |
| Rozwój | [Dokumentacja techniczna](dokumentacja/TECHNICZNA.md) · [Współpraca](CONTRIBUTING.md) |
| Testy | [Procedury prób](dokumentacja/PROBY_W_FREECAD.md) · [Pomiary](dokumentacja/TESTY_I_POMIARY.md) |
| Zgłaszanie błędów | [Issues](../../issues) |

## Stan wydania i ograniczenia

Wersja 1.0.0 to pierwsze wydanie przeznaczone dla społeczności. Zrzuty pokazują praktyczne użycie panelu i generowanie struktur. Dostarczony raport rozwojowy podaje 169 testów automatycznych; niezależna regresja na Linuksie zakończyła się 131 zaliczonymi, 38 pominiętymi (brak narzędzi Qt) i bez błędów. Nie zastępuje to pełnych prób integracyjnych FreeCAD ani fizycznego wydruku. Autor korzystał z Windows i FreeCAD 26.3; Linux, macOS oraz starsze FreeCAD nie zostały sprawdzone w rzeczywistym programie. Konfiguracja CI jest przygotowana, ale nie ma jeszcze potwierdzonych wyników.

- Interfejs obejmuje 16 języków. Polski i angielski według raportu projektu są kompletne; niemiecki i pozostałe 13 języków są częściowe, z angielskimi napisami rezerwowymi. Tłumaczenia poza polskim wymagają weryfikacji językowej.
- Zaimplementowano ściany płaskie, walcowe, stożkowe, kuliste i toroidalne. Ściany B-spline i obrotowe są eksperymentalne.
- Limit to 400 tys. trójkątów na relief. Program może zwiększyć podziałkę wzoru lub zgrubić siatkę i informuje o zmianie. Przy zastosowaniach technicznych sprawdź uzyskane wymiary.
- Kontrola siatki i ostrzeżenia technologiczne nie są gwarancją drukowalności. Sprawdź model w slicerze. Obliczenia odbywają się poza głównym procesem, ale wczytywanie i wyświetlanie dużych siatek nadal może obciążyć interfejs.

## Wolne oprogramowanie — bez sztucznych ograniczeń

Surface Studio jest niezależnym projektem otwartoźródłowym na licencji [MIT](LICENSE). Możesz go używać prywatnie i komercyjnie, modyfikować, rozpowszechniać i rozwijać z zachowaniem wymaganych informacji o autorstwie i licencji. Zależności zachowują własne licencje: [informacje](THIRD_PARTY_NOTICES.md).

**Twoje modele pozostają Twoje.** Surface Studio nie nakłada dodatkowych ograniczeń na wygenerowaną geometrię; obowiązują prawa do wykorzystanych modeli wejściowych. Program jest dostarczany bez gwarancji. Bez aktywacji, abonamentu, telemetrii i obowiązkowego połączenia z Internetem.

Projekt powstał w Polsce z praktycznej potrzeby inżynierskiej. Opiekun: **SQ2KRR i współtwórcy**. Surface Studio nie jest oficjalnym produktem FreeCAD ani Microsoft i nie jest przez te podmioty sponsorowany.

[Zapraszamy do współpracy](CONTRIBUTING.md) · [Licencja MIT](LICENSE)
