# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Zestawy ustawień użytkownika: zapis, import i eksport biblioteki.

Plik biblioteki to JSON {"format": "SurfaceStudio-zestawy", "wersja": 1,
"zestawy": {nazwa: parametry}}. Ten sam format służy do eksportu, więc
bibliotekę można przenieść na inny komputer jednym plikiem. Moduł nie
zależy od FreeCAD ani Qt — panel podaje tylko ścieżkę.
"""
import json
import os
from pathlib import Path

try:
    from .komunikaty import Blad, QT_TRANSLATE_NOOP
except ImportError:
    from komunikaty import Blad, QT_TRANSLATE_NOOP

FORMAT = 'SurfaceStudio-zestawy'
WERSJA = 1
MAKS_ROZMIAR = 20 * 1024 * 1024   # chroni przed omyłkowym wczytaniem dużego, obcego pliku


def wczytaj(sciezka):
    """Zestawy z pliku; brak pliku to pusta biblioteka, a nie błąd."""
    sciezka = Path(sciezka)
    if not sciezka.is_file():
        return {}
    if sciezka.stat().st_size > MAKS_ROZMIAR:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The preset file is too large.'))
    try:
        dane = json.loads(sciezka.read_text(encoding='utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise UszkodzonaBiblioteka(QT_TRANSLATE_NOOP('SurfaceStudio', 'The preset library is damaged. Saving a new preset keeps a copy of the damaged file.')) from e
    if not isinstance(dane, dict) or dane.get('format') != FORMAT or not isinstance(dane.get('zestawy'), dict):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'This is not a Surface Studio preset file.'))
    if int(dane.get('wersja', 0)) > WERSJA:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The preset file comes from a newer version of Surface Studio.'))
    # Tylko zestawy o rozsądnej nazwie i parametrach będących słownikiem; reszta jest pomijana.
    return {n: p for n, p in dane['zestawy'].items()
            if isinstance(n, str) and 0 < len(n) <= 200 and isinstance(p, dict) and isinstance(p.get('wzor'), str)}


class UszkodzonaBiblioteka(Blad):
    """Plik nie jest poprawnym JSON — w odróżnieniu od pliku z nowszej wersji wolno go odłożyć."""


def do_zapisu(sciezka):
    """Biblioteka, do której dopisujemy; uszkodzoną przenosimy obok zamiast nadpisywać.

    Bez tego jeden zepsuty plik blokowałby zapisywanie zestawów na zawsze, a nadpisanie
    zniszczyłoby dane, które użytkownik może jeszcze ręcznie odzyskać."""
    try:
        return wczytaj(sciezka)
    except UszkodzonaBiblioteka:
        sciezka = Path(sciezka)
        os.replace(sciezka, sciezka.with_name(sciezka.stem + '.uszkodzony.json'))
        return {}


def zapisz(sciezka, zestawy):
    """Zapis atomowy: przerwany zapis nie niszczy dotychczasowej biblioteki."""
    sciezka = Path(sciezka)
    sciezka.parent.mkdir(parents=True, exist_ok=True)
    tymczasowy = sciezka.with_suffix('.tmp')
    tymczasowy.write_text(json.dumps(dict(format=FORMAT, wersja=WERSJA, zestawy=zestawy), ensure_ascii=False, indent=1),
                          encoding='utf-8')
    os.replace(tymczasowy, sciezka)


def dodaj(sciezka, nazwa, parametry):
    nazwa = nazwa.strip()
    if not nazwa:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Enter a preset name.'))
    zestawy = do_zapisu(sciezka)
    zestawy[nazwa] = parametry
    zapisz(sciezka, zestawy)
    return zestawy


def usun(sciezka, nazwa):
    zestawy = wczytaj(sciezka)
    zestawy.pop(nazwa, None)
    zapisz(sciezka, zestawy)
    return zestawy


def importuj(sciezka, plik):
    """Dołącza zestawy z pliku; przy powtórzonej nazwie dopisuje „(import)”, nie nadpisuje."""
    nowe_zestawy = wczytaj(plik)   # najpierw plik obcy: jego błąd nie może ruszyć biblioteki
    zestawy = do_zapisu(sciezka)
    nowe = 0
    for nazwa, p in nowe_zestawy.items():
        docelowa = nazwa
        while docelowa in zestawy and zestawy[docelowa] != p:
            docelowa += ' (import)'
        nowe += docelowa not in zestawy
        zestawy[docelowa] = p
    zapisz(sciezka, zestawy)
    return nowe


def eksportuj(sciezka, plik):
    zapisz(plik, wczytaj(sciezka))
