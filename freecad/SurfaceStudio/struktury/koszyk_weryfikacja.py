# SPDX-License-Identifier: MIT
"""Dokładniejsze ograniczenie odstępu rur P02, bez próbkowania samych osi."""
from itertools import combinations
from math import isfinite
import numpy as np
from scipy.spatial import cKDTree
from prototyp_p02 import kostka


def dolny_odstep(osi, podzial=4):
    """Dolna granica odległości dowolnych punktów różnych łamanych.

    Każdy pododcinek mieści się w kuli o promieniu połowy długości.
    Odległość najbliższych środków minus oba maksymalne promienie
    jest konserwatywnym ograniczeniem, nie pomiarem minimum.
    """
    if type(podzial) is not int or not 1<=podzial<=32 or len(osi)<2:
        raise ValueError('Nieprawidłowa liczba osi lub podział odcinków.')
    dane=[]
    for os in osi:
        p=np.asarray(os,dtype=float)
        if p.ndim!=2 or p.shape[1]!=3 or len(p)<3 or not np.isfinite(p).all():
            raise ValueError('Nieprawidłowa oś włókna.')
        d=np.roll(p,-1,axis=0)-p
        t=(np.arange(podzial)+.5)/podzial
        c=(p[:,None,:]+d[:,None,:]*t[None,:,None]).reshape(-1,3)
        dane.append((c,cKDTree(c),float(np.linalg.norm(d,axis=1).max()/(2*podzial))))
    return min(float(tree.query(c)[0].min())-ra-rb for (_,tree,ra),(c,_,rb) in combinations(dane,2))


def koszyk_skala(bok=20., probki=480):
    """Jednorodne skalowanie zweryfikowanego wzoru P02; nie zmienia proporcji.

    Każdy trójkąt rury mieści się w kapsule odpowiedniego odcinka osi,
    ponieważ jego wierzchołki leżą w kulach na końcach odcinka.
    Dodatnia granica odstępu kapsuł wyklucza przecięcie powierzchni
    różnych włókien; nie jest testem samoprzecięć pojedynczego włókna.
    """
    if not isfinite(bok) or not 1<=bok<=1000 or type(probki) is not int or not 240<=probki<=2000:
        raise ValueError('Nieprawidłowe wymiary lub próbkowanie koszyka.')
    skala=bok/20.
    obiekty,osie=kostka(probki=probki)
    osie=[p*skala for p in osie]
    for (_,_,m),p in zip(obiekty,osie):
        m.apply_scale(skala)
        if not m.is_volume or np.max(np.linalg.norm(m.vertices.reshape(len(p),12,3)-p[:,None,:],axis=2))>.55*skala+1e-8:
            raise ValueError('Siatka włókna poza zakresem walidacji.')
    luz=dolny_odstep(osie)-1.1*skala
    if luz<=1e-8:
        raise ValueError('Nie potwierdzono dodatniego odstępu różnych włókien.')
    return obiekty,osie,luz
