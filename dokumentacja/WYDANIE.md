# Publikacja Surface Studio 1.0.0 — instrukcja dla autora (nic nie zostało opublikowane ani zgłoszone)

Wydanie 1.0.0 jest gotowe do publikacji. Zgodnie z poleceniem autora projekt **nie** został opublikowany, a zgłoszenie do indeksu dodatków **nie** zostało wysłane — kroki poniżej wykonuje autor, kiedy zdecyduje.

Źródło wymagań: FreeCAD Addon Academy (repozytorium `FreeCAD/Addon-Academy`, rozdziały *Guides/Publishing/Indexed* i *Topics/Addon-Index/Index/Qualities*), sprawdzone 5 grudnia 2026.

## Decyzje podjęte

- **Licencja MIT**: `LICENSE`, `<license file="LICENSE">MIT</license>` w `package.xml`, nagłówek `SPDX-License-Identifier: MIT` w każdym pliku źródłowym (test `test_instalacja`). Komponenty zewnętrzne: `THIRD_PARTY_NOTICES.md` — żaden nie jest dołączony.
- **Modele użytkownika**: bez żadnych ograniczeń (README, THIRD_PARTY_NOTICES).
- **Nazwa** „Surface Studio”, pakiet `SurfaceStudio`, przestrzeń nazw `freecad.SurfaceStudio`. Kolizji nazwy z innymi dodatkami ani znakami towarowymi nie sprawdzano — warto przejrzeć listę w menedżerze dodatków przed zgłoszeniem.
- **Układ repozytorium**: katalog główny = dodatek (`package.xml` w korzeniu), jak wymaga menedżer dodatków. Paczka `SurfaceStudio_1.0.0.zip` zawiera dokładnie ten katalog jako `SurfaceStudio/`.

## Krok po kroku

1. **Dane autora** (jedyne pola, których projekt nie może zgadnąć) — w katalogu głównym:
   ```
   python narzedzia/dane_publikacji.py --email TWOJ@ADRES --repo https://github.com/UZYTKOWNIK/SurfaceStudio
   ```
   Narzędzie wpisuje e-mail opiekuna i trzy adresy (`repository` z gałęzią `release`, `bugtracker`, `readme`). Jeśli GitHub będzie miał inną nazwę użytkownika niż `SQ2KRR`, wpisz właściwą.
2. **Repozytorium** na GitHubie, publiczne, puste (bez README i licencji — są w paczce). Tematy: `freecad`, `freecad-addon`, `3d-printing`, `knurling`.
3. **Wysłanie kodu** (z rozpakowanego folderu `SurfaceStudio`):
   ```
   git init -b main
   git add .
   git commit -m "Surface Studio 1.0.0"
   git remote add origin https://github.com/UZYTKOWNIK/SurfaceStudio.git
   git push -u origin main
   git branch release && git push origin release
   git tag v1.0.0 && git push origin v1.0.0
   ```
   `main` — rozwój, `release` — gałąź śledzona przez indeks (nowe wydanie = scalenie do `release` + tag).
4. **GitHub Actions**: pierwszy push uruchomi `.github/workflows/testy.yml` (Linux, Windows, macOS × Python 3.11 i 3.13). Gdy coś nie przejdzie na Windows/macOS — to pierwsza wiedza o tych systemach; zgłoś mi log.
5. **Wydanie na GitHubie**: *Releases → Draft a new release*, tag `v1.0.0`, tytuł „Surface Studio 1.0.0”, opis z `RELEASE_NOTES.md`, załącznik `SurfaceStudio_1.0.0.zip` i `SHA256SUMS`.
6. **Sprawdzenie instalacji przez menedżer dodatków przed zgłoszeniem**: *Przybory → Menedżer dodatków → ⚙ → Repozytoria niestandardowe*, dodaj adres repozytorium z gałęzią `release`, zainstaluj, uruchom ponownie FreeCAD, makro `Proby_SurfaceStudio.FCMacro`.
7. **Ogłoszenie dla testujących** (zalecane przez indeks — „ślady testów przez użytkowników”): wątek na forum FreeCAD, dział *Addons*, z linkiem do repozytorium.
8. **Zgłoszenie do indeksu** — po decyzji autora i najlepiej po około 30 dniach istnienia publicznego repozytorium (wymóg „repozytorium i kod co najmniej 30 dni”): issue „Addon - Addition” w `FreeCAD/Addons`, treść niżej.

## Zgodność z wymaganiami indeksu (Qualities)

| Wymaganie | Stan |
|---|---|
| Co najmniej jeden aktywny opiekun | autor; e-mail — krok 1 |
| Repozytorium i kod co najmniej 30 dni | po kroku 3 liczyć 30 dni |
| Brak wysyłania danych, przejrzystość połączeń | spełnione: brak sieci i telemetrii (test), raport diagnostyczny tylko lokalnie |
| Licencja spójna w manifeście, LICENSE i SPDX | spełnione (test) |
| Python 3, wrappery Qt FreeCAD (`PySide`) | spełnione; PySide6 tylko w testach |
| Ważny manifest: `<content>`, `<classname>`, `<url branch>` | `classname` jest; `url` — krok 1 |
| Efekty uboczne tylko we własnym środowisku | spełnione: własny pasek i menu |
| Brak kosztownej pracy przy starcie | `init_gui.py` rejestruje tylko ścieżkę tłumaczeń; panel i obliczenia po wybraniu polecenia |
| Zgodność z najnowszym FreeCAD, `<freecadmin>` | `freecadmin 1.0.0`; używany na FreeCAD 26.3 (Windows 11); starsze wersje i inne systemy niesprawdzone (README to mówi) |
| Zależności tylko konieczne | brak deklarowanych; numpy opcjonalny (dostarczany z FreeCAD), są ścieżki bez numpy |
| Bez vendoringu | spełnione |
| Dokumentacja mówi, co działa | README, instrukcje PL/EN, ograniczenia; funkcje eksperymentalne oznaczone |
| Bandit | `bandit -r freecad`: 0 zgłoszeń wysokiej i średniej wagi; zgłoszenia niskiej wagi: `try/except/pass` (celowo — np. brak podpisów paska nie może blokować środowiska), `subprocess` bez powłoki (`zadanie.uruchom_sync` — proces roboczy dla prób, `narzedzia/benchmark.py`), `try/except/continue`; `eval` zastąpiony interpreterem drzewa |
| Dobra praktyka: brak modyfikacji `sys.path` | w procesie FreeCAD — brak; `sys.path` zmienia tylko osobny proces roboczy (`geometria_cad.importuj`) i narzędzia — warto to napisać recenzentowi |
| Dobra praktyka: gałąź wydań | `release` (krok 3) |

## Treść zgłoszenia do indeksu (NIE WYSŁANO)

```
Addon name: Surface Studio
Repository: https://github.com/<OWNER>/SurfaceStudio  (branch: release)
Licence: MIT
Maintainer: Stefan (SQ2KRR) <e-mail>
Version: 1.0.0
Minimum FreeCAD: 1.0 (used on FreeCAD 26.3, Windows 11; other versions/OS not yet tested)
Type: workbench (namespaced freecad/SurfaceStudio layout)
Dependencies: none (numpy is used when available; pure-Python fallbacks exist)

Description:
Surface Studio applies knurling, reliefs and surface textures to selected faces of
existing solids for 3D printing. The result is a closed mesh (the source solid is
not modified) that stays linked to the solid: after editing the solid in Part Design
the relief can be updated with all per-face patterns kept; ambiguous faces are
refused instead of guessed. 100 patterns, exact knurls (mesh aligned to the teeth)
on planar and cylindrical faces, zones, image/sketch masks, a smooth band around
holes, STL/3MF export, printability warnings. Heavy computation runs in a separate
process (QProcess) using FreeCAD's own Python, so the GUI stays responsive; the
mesh adapts to the 400k-triangle limit instead of failing.
UI in 16 languages (English source, Qt TS/QM; Polish complete, others partial).

Network / data: none. No telemetry, no network access. Logs and diagnostic
reports are written locally only, with home paths anonymised.

Notes for reviewers:
- sys.path / add_dll_directory are modified only inside the separate worker
  process (to import FreeCAD's Part module there), never in the FreeCAD process.
- Equations typed by the user are parsed with ast against a whitelist and
  evaluated by a small tree interpreter (no eval).
- Experimental: B-spline/revolved faces (documented as such).
- User testing so far: <forum thread / testers>.
```

Jeżeli formularz pyta o udział narzędzi AI w tworzeniu kodu, należy odpowiedzieć zgodnie z prawdą (kod powstawał z pomocą asystenta AI, pod kierunkiem autora).

## Lista kontrolna

- [x] Licencja MIT spójna (LICENSE, package.xml, SPDX); THIRD_PARTY_NOTICES.md.
- [x] `package.xml` 1.0.0: nazwa, opis EN, data, tagi, `freecadmin`, `pythonmin`, ikony, `classname`; układ repozytorium z `package.xml` w korzeniu.
- [x] README EN + PL, instrukcje, dokumentacja techniczna, katalog wzorów, CONTRIBUTING, opis wydania.
- [x] Instalacja ręczna, makrem (paczka wydania lub ZIP z GitHuba), aktualizacja, odinstalowanie opisane.
- [x] Testy automatyczne zaliczone; CI przygotowane.
- [ ] Krok 1: e-mail i adres repozytorium (`narzedzia/dane_publikacji.py`).
- [ ] Kroki 2–6: repozytorium, CI na trzech systemach, wydanie na GitHubie, instalacja przez menedżer dodatków.
- [ ] Krok 7–8: testujący, zgłoszenie do indeksu — **wyłącznie po decyzji autora**.
