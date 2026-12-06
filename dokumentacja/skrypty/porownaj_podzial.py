# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Pomiar podziału siatki i reliefu na ścianie walcowej (bez FreeCAD).

Użycie: python porownaj_podzial.py <katalog modułu SurfaceStudio>   (np. z rozpakowanej starszej wersji)
Ścieżka testów projektu jest wyznaczana względem tego pliku.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, sys.argv[1])
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests'))
import siatka  # noqa: E402
import silnik  # noqa: E402
from test_rozszerzenia import walec  # noqa: E402

silnik.LIMIT = 10 ** 7   # pomiar także powyżej limitu, aby porównać stare wersje
orig, czas = siatka.podziel, {}


def mierz(*a, **k):
    t = time.perf_counter()
    wynik = orig(*a, **k)
    czas['podzial'] = time.perf_counter() - t
    return wynik


siatka.podziel = mierz
for wzor, pod, krok in (('romby', 3.2, .4), ('romby', 1.6, .2), ('voronoi', 1.6, .2)):
    d = dict(tryb='powierzchnia', sciany=walec(n=96, r=10, h=20), rodzaj_sciany='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0],
             promien=10, wzor=wzor, kierunek='wypukly', podzialka=pod, amplituda=.4, margines=.8, krok=krok)
    t = time.perf_counter()
    n = sum(1 for _ in siatka.generuj(d))
    c = time.perf_counter() - t
    print(f'{wzor} podziałka {pod} krok {min(krok, pod / 8)}: {n} trójkątów, {c:.1f} s, podział {czas["podzial"]:.1f} s')
