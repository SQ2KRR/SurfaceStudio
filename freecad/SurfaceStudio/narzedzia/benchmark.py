# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Benchmark Surface Studio na komputerze użytkownika — wyniki zapisywane lokalnie.

Uruchomienie (Windows, Python dostarczony z FreeCAD):
    "C:\\Program Files\\FreeCAD 26.3\\bin\\python.exe" benchmark.py [plik_wyniku.json]
albo z panelu: Opcje → Raport diagnostyczny dołącza ostatni wynik.

Mierzy: podział siatki (numpy i czysty Python), relief ściany walcowej, molet dokładny na
ścianie, bryłę samodzielną, kontrolę samoprzecięć, pełny proces roboczy oraz skalowanie
równoległej oceny wysokości wzoru dla 1…N procesów (dane do decyzji o wielordzeniowości).
Nie wymaga FreeCAD ani internetu.
"""
import os
import sys
import json
import math
import time
import platform
import subprocess
import tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

MODUL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODUL))   # tylko w tym osobnym procesie, nie w FreeCAD

import siatka  # noqa: E402
import silnik  # noqa: E402
import walidacja  # noqa: E402
import wzory  # noqa: E402


def walec(n=96, r=10., h=20.):
    """Walec jak z teselacji FreeCAD: wąskie trójkąty boku, wachlarze podstaw; bok wybrany."""
    p = [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for z in (0, h) for i in range(n)] + [(0, 0, 0), (0, 0, h)]
    bok, dol, gora = [], [], []
    for i in range(n):
        j = (i + 1) % n
        bok += [(i, j, j + n), (i, j + n, i + n)]
        dol.append((2 * n, j, i))
        gora.append((2 * n + 1, i + n, j + n))
    return [dict(punkty=p, trojkaty=bok, region=1), dict(punkty=p, trojkaty=dol, region=0), dict(punkty=p, trojkaty=gora, region=0)]


def sciana(r, wzor, podzialka, krok, **zm):
    return dict(tryb='powierzchnia', sciany=walec(96, r, 20.), rodzaj_sciany='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0],
                promien=r, wzor=wzor, kierunek='wypukly', podzialka=podzialka, amplituda=.4, margines=.8, krok=krok, **zm)


def mierz(nazwa, funkcja, wyniki):
    t = time.perf_counter()
    try:
        opis = funkcja()
        wyniki[nazwa] = dict(czas_s=round(time.perf_counter() - t, 3), **(opis or {}))
    except Exception as e:
        wyniki[nazwa] = dict(blad=str(e))
    print(f'{nazwa:45s} {wyniki[nazwa]}', flush=True)


def relief(d):
    info = {}
    n = sum(1 for _ in siatka.generuj(d, info))
    return dict(trojkaty=n, **{k: v for k, v in info.items() if k in ('liczba_zebow', 'rozciagniecie')})


def podzial(numpy):
    d = sciana(10., 'romby', 1.6, .2)
    pts, t = siatka.wczytaj(d)
    p2, t2 = siatka.podziel(pts, t, .2, None, numpy=numpy)
    return dict(trojkaty=len(t2))


def kontrola():
    with tempfile.TemporaryDirectory() as k:
        silnik.zapis_stl(sciana(10., 'romby', 1.6, .2), Path(k) / 'w.stl')
        pk, tr = silnik.wczytaj_stl(Path(k) / 'w.stl')
        t = time.perf_counter()
        pary = walidacja.samoprzeciecia(pk, tr)
        return dict(trojkaty=len(tr), sama_kontrola_s=round(time.perf_counter() - t, 3), przeciecia=len(pary))


def proces_roboczy():
    p = dict(ksztalt='walec', szerokosc=30, wysokosc=20, grubosc=3, otwor=8, wzor='molet_rge', kierunek='wypukly', podzialka=1,
             amplituda=.5, margines=.5, krok=.25, kontrola_przeciec=True, eksport_3mf=True)
    with tempfile.TemporaryDirectory() as k:
        (Path(k) / 'p.json').write_text(json.dumps(p), encoding='utf-8')
        r = subprocess.run([sys.executable, str(MODUL / 'silnik.py'), str(Path(k) / 'p.json'), str(Path(k) / 'w.stl')],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr.strip().splitlines()[-1])
        return dict(trojkaty=json.loads(r.stdout.splitlines()[-1])['trojkaty'])


def _wysokosci(fragment):
    p = dict(wzor='voronoi', wzor2='', ziarno=42, skos=0, mieszanie=.5)
    return [wzory.relief(u, v, p, 60, .5) for u, v in fragment]


def skalowanie(punktow=200000):
    """Ocena wysokości wzoru (Voronoi) w 1…N procesach — czy wielordzeniowość by się opłaciła."""
    uv = [((i * .37) % 60, (i * .011) % 20) for i in range(punktow)]
    wynik = {}
    for n in sorted({1, 2, 4, os.cpu_count() or 1}):
        if n > (os.cpu_count() or 1):
            continue
        t = time.perf_counter()
        if n == 1:
            _wysokosci(uv)
        else:
            kawalki = [uv[i::n] for i in range(n)]
            with ProcessPoolExecutor(n) as pula:
                list(pula.map(_wysokosci, kawalki))
        wynik[str(n)] = round(time.perf_counter() - t, 3)
    return dict(punktow=punktow, czas_s_wg_procesow=wynik)


def main():
    wyniki = dict(system=platform.platform(), python=sys.version.split()[0], rdzenie=os.cpu_count(),
                  procesor=platform.processor() or platform.machine(), czas=time.strftime('%Y-%m-%d %H:%M:%S'))
    try:
        import numpy
        wyniki['numpy'] = numpy.__version__
    except ImportError:
        wyniki['numpy'] = None
    pomiary = {}
    mierz('podział siatki (numpy) — walec R10, krok 0,2', lambda: podzial(True), pomiary)
    mierz('podział siatki (czysty Python) — to samo', lambda: podzial(False), pomiary)
    mierz('relief ściany walcowej — romby p 1,6', lambda: relief(sciana(10., 'romby', 1.6, .2)), pomiary)
    mierz('relief ściany walcowej — Voronoi p 1,6', lambda: relief(sciana(10., 'voronoi', 1.6, .2)), pomiary)
    mierz('molet dokładny na ścianie — RGE p 1, R15', lambda: relief(sciana(15., 'molet_rge', 1., .25)), pomiary)
    mierz('bryła: pokrętło RGE Ø30×20 (w procesie)', lambda: dict(trojkaty=sum(1 for _ in silnik.generuj(dict(
        ksztalt='walec', szerokosc=30, wysokosc=20, grubosc=3, otwor=0, wzor='molet_rge', kierunek='wypukly',
        podzialka=1, amplituda=.5, margines=.5, krok=.25)))), pomiary)
    mierz('kontrola samoprzecięć', kontrola, pomiary)
    mierz('pełny proces roboczy (start Pythona, STL, 3MF)', proces_roboczy, pomiary)
    mierz('skalowanie oceny wysokości (Voronoi)', skalowanie, pomiary)
    wyniki['pomiary'] = pomiary
    wyniki['podsumowanie'] = {k: v.get('czas_s') for k, v in pomiary.items()}
    cel = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd() / 'SurfaceStudio-benchmark.json'
    cel.write_text(json.dumps(wyniki, ensure_ascii=False, indent=1), encoding='utf-8')
    print('Zapisano', cel)


if __name__ == '__main__':
    main()
