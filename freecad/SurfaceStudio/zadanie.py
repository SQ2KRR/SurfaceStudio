# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Zadanie dla procesu roboczego i zapis wyniku w dokumencie — bez Qt i bez GUI.

Używane przez panel (asynchronicznie, QProcess) oraz przez skrypty i próby automatyczne
w FreeCAD (synchronicznie, uruchom_sync / naloz_relief). Dzięki temu oba tory tworzą
relief tym samym kodem.
"""
import os
import sys
import json
import shutil
import tempfile
import subprocess
from pathlib import Path

import FreeCAD as App

from . import obiekt
from .komunikaty import QT_TRANSLATE_NOOP
from .jezyki import translate

WERSJA = '1.0.0'
KATALOG = Path(__file__).resolve().parent
ROBOCZE = ('sciany', 'brep', 'sciezki_cad', 'wersja_python', 'sciany_wybrane', 'regiony', 'tryb', 'numer_sciany')


def interpreter():
    """Python zgodny z FreeCAD (proces roboczy importuje FreeCAD/Part do teselacji BREP)."""
    exe = 'python.exe' if os.name == 'nt' else 'python3'
    home = Path(App.getHomePath())
    for f in (Path(sys.executable).parent / exe, home / 'bin' / exe, home / exe, Path(sys.prefix) / exe, Path(sys.prefix) / 'bin' / exe):
        if f.is_file():
            return str(f), []
    for nazwa in (('python.exe', 'py.exe') if os.name == 'nt' else ('python3', 'python')):
        f = shutil.which(nazwa)
        if f:
            return f, ['-3'] if nazwa == 'py.exe' else []
    return '', []


def parametry_do_zapisu(p):
    """Ustawienia wzoru bez danych roboczych procesu (siatki, ścieżek, BREP)."""
    return {k: v for k, v in p.items() if k not in ROBOCZE}


def przygotuj_sciane(obj, nazwa, p, katalog, zgodnosc=False):
    """nazwa: 'FaceN' (jedna ściana) albo słownik {'FaceN': parametry} (wiele ścian)."""
    from . import geometria_cad
    s = obiekt.ksztalt_globalny(obj)
    if isinstance(nazwa, dict):
        numer = {int(n[4:]) - 1: u for n, u in nazwa.items()}
        p['sciany_wybrane'] = {str(k): v for k, v in numer.items()}
    else:
        numer = int(nazwa[4:]) - 1
        p['numer_sciany'] = numer
    p['tryb'] = 'powierzchnia'
    if zgodnosc:
        geometria_cad.przygotuj(s, numer, p)
        return
    plik = Path(katalog) / 'zrodlo.brep'
    s.exportBrep(str(plik))
    home = Path(App.getHomePath())
    sciezki = [str(home), str(home / 'bin'), str(home / 'lib'), str(home / 'Mod' / 'Part'), str(home / 'Library' / 'bin'),
               str(Path(sys.executable).parent), *sys.path]
    p.update(brep=str(plik), wersja_python=list(sys.version_info[:2]), sciezki_cad=list(dict.fromkeys(str(x) for x in sciezki if x)))


def zapisz_wlasciwosci(obj, parametry, zrodlo=None, wpisy=None, podpis=''):
    """Właściwości wyniku: parametry, wersja; dla reliefu — źródło, ściany i podpis bryły."""
    for nazwa, typ in (('ParametryJSON', 'App::PropertyString'), ('WersjaSurfaceStudio', 'App::PropertyString')):
        if not hasattr(obj, nazwa):
            obj.addProperty(typ, nazwa, 'Surface Studio')
            obj.setEditorMode(nazwa, 1)
    obj.ParametryJSON = json.dumps(parametry, ensure_ascii=False)
    obj.WersjaSurfaceStudio = WERSJA
    if zrodlo is None:
        return
    for nazwa, typ in (('Zrodlo', 'App::PropertyLink'), ('ScianyJSON', 'App::PropertyString')):
        if not hasattr(obj, nazwa):
            obj.addProperty(typ, nazwa, 'Surface Studio')
    obj.setEditorMode('ScianyJSON', 1)
    obj.Zrodlo = zrodlo
    obj.ScianyJSON = json.dumps(wpisy, ensure_ascii=False)
    if hasattr(obj, 'ScianaZrodlowa'):
        obj.ScianaZrodlowa = ''   # relief z 0.4 przeszedł na zapis wielu ścian
    if obiekt.jest_parametryczny(obj):
        obj.PodpisZrodla = podpis
        obj.Nieaktualny, obj.Status = False, translate('SurfaceStudio', 'Up to date')


def uruchom_sync(p, katalog, limit=600):
    """Proces roboczy synchronicznie (skrypty, próby): ścieżka wyniku STL i opis z ostatniego wiersza."""
    katalog = Path(katalog)
    (katalog / 'parametry.json').write_text(json.dumps(p), encoding='utf-8')
    wynik = katalog / 'wynik.stl'
    exe, argumenty = interpreter()
    proces = subprocess.run([exe, *argumenty, str(KATALOG / 'silnik.py'), str(katalog / 'parametry.json'), str(wynik)],
                            capture_output=True, text=True, timeout=limit)
    if proces.returncode != 0 or not wynik.is_file():
        raise RuntimeError((proces.stderr.strip().splitlines() or [QT_TRANSLATE_NOOP('SurfaceStudio', 'The worker process did not create a file.')])[-1])
    linie = [w for w in proces.stdout.splitlines() if w.startswith('{') and '"trojkaty"' in w]
    return wynik, (json.loads(linie[-1]) if linie else {})


def naloz_relief(zrodlo, wpisy, wspolne, relief=None, limit=600):
    """Relief na ścianach wpisy = {FaceN: {'parametry': {...}, 'podpis': {...}}} — synchronicznie.

    wspolne: ustawienia nienależące do ściany (kontrola_przeciec, eksport_3mf…). Zwraca relief."""
    import Mesh
    doc = zrodlo.Document
    p = dict(wspolne)
    p.setdefault('wzor', next(iter(wpisy.values()))['parametry']['wzor'])
    p.setdefault('kierunek', 'wypukly')
    podpis = obiekt.podpis_zrodla(obiekt.ksztalt_globalny(zrodlo))
    with tempfile.TemporaryDirectory(prefix='surface_studio_') as katalog:
        przygotuj_sciane(zrodlo, {n: w['parametry'] for n, w in wpisy.items()}, p, katalog)
        stl, _ = uruchom_sync(p, katalog, limit)
        siatka = Mesh.Mesh(str(stl))
    doc.openTransaction('Surface Studio — relief')
    try:
        if relief is None:
            relief = obiekt.utworz_relief(doc)
            relief.Label = 'Relief — ' + zrodlo.Label   # etykieta jak w panelu przed tłumaczeniem (skrypty)
        elif not obiekt.jest_parametryczny(relief):
            relief = obiekt.przenies_relief(doc, relief)
        relief.Mesh = siatka
        zapisz_wlasciwosci(relief, parametry_do_zapisu(p), zrodlo, wpisy, podpis)
        doc.recompute()
        doc.commitTransaction()
    except Exception:
        doc.abortTransaction()
        raise
    return relief


def aktualizuj_sync(relief, wspolne=None, limit=600):
    """Aktualizacja reliefu po zmianie bryły (skrypty, próby) — jak polecenie Aktualizuj relief."""
    wpisy = obiekt.dopasuj_wpisy(relief.Zrodlo, obiekt.wpisy_reliefu(relief))
    return naloz_relief(relief.Zrodlo, wpisy, wspolne or json.loads(relief.ParametryJSON or '{}'), relief, limit)
