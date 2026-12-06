# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Ocena wysokości wzoru w kilku procesach (tylko w procesie roboczym, nigdy w GUI FreeCAD).

Pomiar (benchmark, 2 rdzenie): 200 tys. punktów Voronoi 4,08 s → 2,07 s w 2 procesach.
Wysokość punktu jest czystą funkcją (u, v, parametry), więc wynik jest identyczny jak
w jednym procesie — kolejność składania fragmentów jest stała. Przy małych siatkach
koszt startu procesów (na Windows kilkaset ms) przewyższa zysk, stąd próg PROG.
Każdy błąd puli (brak pamięci, zablokowane procesy potomne) → obliczenie w jednym procesie.
"""
import os

try:
    from . import maski
except ImportError:
    import maski

PROG = 40000   # punktów; poniżej liczymy w jednym procesie


def liczba_procesow():
    zadana = os.environ.get('SURFACE_STUDIO_PROCESY', '')
    if zadana.isdigit() and int(zadana) > 0:
        return int(zadana)
    return max(1, min(os.cpu_count() or 1, 16))


def oblicz(p, okres, punkty):
    """punkty: [(u, v, vn, un, t_maski)] → wysokości względne."""
    return [maski.wysokosc(u, v, p, okres, vn, un, t) for u, v, vn, un, t in punkty]


def _fragment(zadanie):
    return oblicz(*zadanie)


def wysokosci(zadania, procesy=None):
    """zadania: [(p, okres, punkty)] → [[wysokości]] w tej samej kolejności."""
    n = procesy or liczba_procesow()
    razem = sum(len(z[2]) for z in zadania)
    if n <= 1 or razem < PROG:
        return [oblicz(*z) for z in zadania]
    rozmiar = max(2000, -(-razem // (4 * n)))   # ~4 fragmenty na proces: równe obciążenie
    fragmenty, gdzie = [], []
    for k, (p, okres, punkty) in enumerate(zadania):
        for s in range(0, len(punkty), rozmiar):
            fragmenty.append((p, okres, punkty[s:s + rozmiar]))
            gdzie.append(k)
    try:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(n) as pula:
            czesci = list(pula.map(_fragment, fragmenty))
    except Exception:
        return [oblicz(*z) for z in zadania]
    wynik = [[] for _ in zadania]
    for k, czesc in zip(gdzie, czesci):
        wynik[k].extend(czesc)
    return wynik
