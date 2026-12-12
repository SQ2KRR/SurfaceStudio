# SPDX-License-Identifier: MIT
"""P08a: automatyczne rozmieszczenie teselacji Y na atlasie bryłowym."""
from dataclasses import dataclass
from math import cos, sin, sqrt, isfinite, floor, ceil
import numpy as np
from shapely.affinity import affine_transform, translate
from shapely.ops import unary_union
from atlas_brylowy import odwzoruj, SIATKA_MM
from teselacja_y import ParametryTeselacji, kontur


@dataclass(frozen=True)
class WynikRozmieszczenia:
    obiekty: tuple
    pole_dostepne_mm2: float
    pole_wzoru_mm2: float
    liczba_przycietych: int
    liczba_komorek: int


@dataclass(frozen=True)
class PlanRozmieszczenia:
    komorki: tuple
    pole_dostepne_mm2: float
    kandydaci: int


def baza_wzoru(p, kat):
    rot = np.array([[cos(kat),-sin(kat)],[sin(kat),cos(kat)]])
    return p.podzialka*np.array([[sqrt(3)/2,.5],[0.,1.]]) @ rot.T


def planuj(geometria, p=ParametryTeselacji(), *, faza=(0.,0.), kat=0.,
           limit_komorek=2000):
    """Wspólna geometria 2D dla oceny dopasowania i właściwego generatora."""
    if (len(faza)!=2 or not all(isfinite(x) for x in (*faza,kat))
            or type(limit_komorek) is not int or limit_komorek<1):
        raise ValueError('Nieprawidłowe parametry rozmieszczenia.')
    if p.podzialka <= 100*SIATKA_MM or p.luz <= 2*SIATKA_MM:
        raise ValueError('Atlas wymaga dodatniego luzu między elementami.')
    rot = np.array([[cos(kat),-sin(kat)],[sin(kat),cos(kat)]])
    baza = baza_wzoru(p,kat)
    inv = np.linalg.inv(baza)
    wzor = affine_transform(kontur(p), [*rot[0],*rot[1],0.,0.])
    xmin,ymin,xmax,ymax = wzor.bounds
    wynik = []; dostepne = 0.; kandydaci = 0
    for wyspa in sorted(set(geometria.atlas.wyspy.values())):
        domena = unary_union([g for s,g in geometria.domeny.items() if geometria.atlas.wyspy[s]==wyspa])
        dostepne += domena.area
        a,b,c,d = domena.bounds
        krance = (np.array([[x,y] for x in (a-xmax,c-xmin) for y in (b-ymax,d-ymin)])-faza) @ inv
        if not np.isfinite(krance).all() or np.max(np.abs(krance))>2**40:
            raise ValueError('Faza lub podziałka przekracza zakres numeryczny.')
        lo = tuple(map(floor, krance.min(axis=0))); hi = tuple(map(ceil, krance.max(axis=0)))
        kandydaci += (hi[0]-lo[0]+1)*(hi[1]-lo[1]+1)
        if kandydaci>limit_komorek:
            raise ValueError('Przekroczono limit kandydatów wzoru atlasu.')
        for i in range(lo[0],hi[0]+1):
            for j in range(lo[1],hi[1]+1):
                x,y = np.array([i,j]) @ baza + faza
                pol = translate(wzor,x,y)
                fragment = pol.intersection(domena)
                if fragment.area <= SIATKA_MM**2:
                    continue
                uciety = not domena.covers(pol)
                wynik.append((wyspa,i,j,pol,fragment.area,uciety))
    return PlanRozmieszczenia(tuple(wynik),dostepne,kandydaci)


def rozmiesc(geometria, p=ParametryTeselacji(), *, faza=(0.,0.), kat=0.,
             dol=0., cale_elementy=False, limit_komorek=2000, limit_trojkatow=400000):
    """Kąt w radianach, faza w mm w układzie UV każdej wyspy.

    Wymiary bryły pozostają bez zmian, komórki nie są rozciągane na siłę.
    Obcięte fragmenty są osobnymi zamkniętymi siatkami. Ograniczenie
    dotyczy kandydatów przed generowaniem, nie tylko gotowych elementów.
    """
    if not isfinite(dol) or type(limit_trojkatow) is not int or limit_trojkatow<1:
        raise ValueError('Nieprawidłowa głębokość lub limit trójkątów.')
    plan = planuj(geometria,p,faza=faza,kat=kat,limit_komorek=limit_komorek)
    wynik=[]; pole=0.; komorki=przyciete=trojkaty=0
    for wyspa,i,j,pol,pole_fragmentu,uciety in plan.komorki:
        if uciety and cale_elementy:
            continue
        siatki = odwzoruj(geometria,wyspa,pol,dol,dol+p.grubosc)
        if not siatki:
            raise ValueError('Utracono niepustą komórkę wzoru.')
        if hasattr(geometria, "zbuduj_warstwe"):
            # Pole neutralne nie wynika z jednego współczynnika objętości.
            pole += pole_fragmentu
        else:
            r = geometria.promien
            wsp = ((r+dol+p.grubosc)**3-(r+dol)**3)/(3*r*r)
            pole += sum(m.volume for m in siatki)/wsp
        komorki += 1; przyciete += int(uciety)
        for k,m in enumerate(siatki):
            trojkaty += len(m.faces)
            if trojkaty > limit_trojkatow:
                raise ValueError('Przekroczono limit trójkątów atlasu.')
            wynik.append((f'Y {wyspa} {i},{j}/{k}',(i+2*j)%3,m))
    return WynikRozmieszczenia(tuple(wynik),plan.pole_dostepne_mm2,pole,przyciete,komorki)
