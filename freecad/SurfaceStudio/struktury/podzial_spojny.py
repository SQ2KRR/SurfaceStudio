# SPDX-License-Identifier: MIT
"""Podział siatki równoległymi płaszczyznami, bez narastania błędu interpolacji."""
from collections import defaultdict
import numpy as np
import trimesh

CYFRY = 9  # Zgodność z siatkami styku P05, w milimetrach.


def podziel_siatke(m, ciecia, kanoniczne=False):
    """Przecinaj wyłącznie oryginalne krawędzie, nigdy krawędzie już przycięte.

    Każdy punkt przecięcia trafia do obu pasów. Kolejność obiegu krawędzi
    zachowuje normalną. Powierzchnie styku o odwróconej orientacji dostają
    ten sam podział, gdy kanoniczne=True. Współrzędne wejściowe są uzgodnione
    na siatce 10⁻⁹ mm, jak w P05; wynik nie jest ponownie zaokrąglany.
    """
    c = np.asarray(ciecia, dtype=float)
    if c.ndim != 1 or not np.isfinite(c).all():
        raise ValueError('Nieprawidłowe płaszczyzny cięcia.')
    c = np.unique(np.round(c, CYFRY))
    if not m.is_volume:
        raise ValueError('Wymagana zamknięta siatka wejściowa.')
    v = np.round(np.asarray(m.vertices), CYFRY)
    w, f, indeks = [], [], {}
    przeciecia = {}

    def numer(p):
        klucz = tuple(p)
        if klucz not in indeks:
            indeks[klucz] = len(w)
            w.append(klucz)
        return indeks[klucz]

    def punkt(a, b, j):
        klucz = min(a, b), max(a, b), j
        if klucz not in przeciecia:
            # Kierunek interpolacji zależy od położenia, nie orientacji ściany.
            p, q = sorted((v[a], v[b]), key=lambda x: x[0])
            x = c[j]
            r = p + (q-p) * ((x-p[0])/(q[0]-p[0]))
            r[0] = x
            przeciecia[klucz] = r
        return przeciecia[klucz]

    def dodaj(poly):
        if len(poly) < 3:
            return
        if kanoniczne:
            i = min(range(len(poly)), key=lambda j: tuple(poly[j]))
            poly = poly[i:] + poly[:i]
        # W razie współliniowych wierzchołków użyj środka zamiast gubienia
        # fragmentów brzegu (szczególnie przy cięciu w istniejący wierzchołek).
        pole = [np.linalg.norm(np.cross(poly[i]-poly[0], poly[i+1]-poly[0]))
                for i in range(1, len(poly)-1)]
        if max(pole) == 0:
            return
        ids = [numer(p) for p in poly]
        if min(pole) > 0:
            f.extend((ids[0], ids[i], ids[i+1]) for i in range(1,len(ids)-1))
        else:
            srodek = np.mean(sorted(poly, key=tuple), axis=0)
            s = numer(srodek)
            f.extend((s, a, b) for a,b in zip(ids,ids[1:]+ids[:1]))

    for face in m.faces:
        t = v[face]
        if np.all(t[:,0] == t[0,0]):
            dodaj(list(t))
            continue
        pasy = defaultdict(list)
        for a,b in zip(face, np.roll(face,-1)):
            x,y = v[a,0],v[b,0]
            lewy = int(np.searchsorted(c,x,'left'))
            prawy = int(np.searchsorted(c,x,'right'))
            for i in range(lewy,prawy+1):
                pasy[i].append(v[a])
            lo = int(np.searchsorted(c,min(x,y),'right'))
            hi = int(np.searchsorted(c,max(x,y),'left'))
            for j in (range(lo,hi) if x<y else range(hi-1,lo-1,-1)):
                p = punkt(int(a),int(b),j)
                pasy[j].append(p)
                pasy[j+1].append(p)
        for i in sorted(pasy):
            dodaj(pasy[i])
    wynik = trimesh.Trimesh(w,f,process=False)
    if not wynik.is_volume or wynik.euler_number != m.euler_number:
        raise ValueError('Podział uszkodził topologię siatki.')
    return wynik
