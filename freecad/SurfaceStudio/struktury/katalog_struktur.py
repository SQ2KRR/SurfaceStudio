# SPDX-License-Identifier: MIT
"""P09a: okresowe profile przestrzenne, jednostki mm, identyfikatory trwałe."""
from dataclasses import dataclass
from math import cos, sin, pi, sqrt, isfinite, floor, ceil
import numpy as np
from shapely.geometry import Polygon, box
from shapely import set_precision
from shapely.affinity import translate, rotate
from atlas_brylowy import odwzoruj, poligony, SIATKA_MM
from atlas_walca import wyciagnij_profil
from shapely.ops import unary_union
from teselacja_y import ParametryTeselacji, kontur

IDENTYFIKATORY = ('y', 'plaster_miodu', 'inkaski_schodkowy')


class LimitStruktury(ValueError):
    """Przekroczenie budżetu; tylko ten wyjątek pozwala ponowić próbę dopasowania."""

@dataclass(frozen=True)
class ParametryStruktury:
    rodzaj: str = 'y'
    podzialka: float = 8.
    luz: float = .25
    grubosc: float = .8
    szerokosc: float = 1.2

    def __post_init__(self):
        if (self.rodzaj not in IDENTYFIKATORY or not all(map(isfinite,(self.podzialka,self.luz,self.grubosc,self.szerokosc)))
                or self.podzialka <= 100*SIATKA_MM or self.grubosc <= 0
                or not 2*SIATKA_MM < self.luz <= .05*self.podzialka
                or not .03*self.podzialka <= self.szerokosc <= .18*self.podzialka):
            raise ValueError('Nieprawidłowe parametry struktury.')


def profil_i_baza(p):
    """Profil pojedynczej komórki i dwa wektory translacji."""
    d=p.podzialka
    if p.rodzaj == 'y':
        pol=kontur(ParametryTeselacji(d,p.szerokosc,p.luz,p.grubosc))
    elif p.rodzaj == 'plaster_miodu':
        pol=Polygon([(d/sqrt(3)*cos(i*pi/3),d/sqrt(3)*sin(i*pi/3)) for i in range(6)])
        pol=pol.buffer(-p.luz/2,join_style=2)
        otwor=pol.buffer(-p.szerokosc,join_style=2)
        if otwor.is_empty: raise ValueError('Ścianka usuwa otwór komórki.')
        pol=pol.difference(otwor)
    else:
        # Przeciwległe krawędzie mają identyczny profil schodkowy,
        # przesunięty o podziałkę; sąsiednie kafle dopełniają się.
        t=d/2; a=p.szerokosc
        pol=Polygon([(-t,-t),(-t/2,-t),(-t/2,-t+a),(t/2,-t+a),(t/2,-t),(t,-t),
                     (t,t),(t/2,t),(t/2,t+a),(-t/2,t+a),(-t/2,t),(-t,t)])
        pol=pol.buffer(-p.luz/2,join_style=2)
    if not pol.is_valid or pol.is_empty or pol.geom_type!='Polygon':
        raise ValueError('Nieprawidłowy kontur struktury.')
    baza=d*np.array([[1.,0.],[0.,1.]]) if p.rodzaj=='inkaski_schodkowy' else d*np.array([[sqrt(3)/2,.5],[0.,1.]])
    return pol,baza


def kolor(p,i,j):
    return (i+j)%2 if p.rodzaj=='inkaski_schodkowy' else (i+2*j)%3


def rozmiesc_profile(p,domena,*,kat=0.,faza=(0.,0.),limit=2000):
    """Wspólny plan przyciętych profili; faza mm, kąt w radianach."""
    if (not domena.is_valid or domena.is_empty or len(faza)!=2 or not all(map(isfinite,(*faza,kat)))
            or type(limit) is not int or limit<1):
        raise ValueError('Nieprawidłowa domena lub limit.')
    pol,baza=profil_i_baza(p)
    rot=np.array([[cos(kat),-sin(kat)],[sin(kat),cos(kat)]])
    baza=baza@rot.T; pol=rotate(pol,kat,origin=(0,0),use_radians=True)
    a,b,c,d=domena.bounds; x,y,X,Y=pol.bounds
    krance=(np.array([[u,v] for u in (a-X,c-x) for v in (b-Y,d-y)])-faza)@np.linalg.inv(baza)
    if not np.isfinite(krance).all() or np.max(np.abs(krance))>2**40:
        raise ValueError('Współrzędne poza zakresem.')
    lo=tuple(map(floor,krance.min(0))); hi=tuple(map(ceil,krance.max(0)))
    liczba=(hi[0]-lo[0]+1)*(hi[1]-lo[1]+1)
    if liczba>limit: raise LimitStruktury('Przekroczono limit kandydatów.')
    wynik=[]
    for i in range(lo[0],hi[0]+1):
        for j in range(lo[1],hi[1]+1):
            u,v=np.array([i,j])@baza+faza
            q=translate(pol,u,v)
            if q.intersection(domena).area>SIATKA_MM**2:
                wynik.append((i,j,kolor(p,i,j),q,not domena.covers(q)))
    return wynik,liczba


def generuj_strukture(p,domena=None,*,atlas=None,kat=0.,faza=(0.,0.),dol=0.,
                       cale=False,limit_komorek=2000,limit_trojkatow=400000):
    """Płaski płat lub atlas P07/P08; zwraca nazwane, kolorowe szczelne siatki."""
    if ((domena is None)==(atlas is None) or not isfinite(dol)
            or type(limit_komorek) is not int or limit_komorek<1
            or type(limit_trojkatow) is not int or limit_trojkatow<1):
        raise ValueError('Wybierz dokładnie jedną domenę lub atlas oraz poprawne limity.')
    domeny={'plaska':domena} if atlas is None else {
        w:unary_union([g for s,g in atlas.domeny.items() if atlas.atlas.wyspy[s]==w])
        for w in sorted(set(atlas.atlas.wyspy.values()))}
    wynik=[]; kandydaci=trojkaty=0
    for w,g in domeny.items():
        if kandydaci>=limit_komorek: raise LimitStruktury('Przekroczono limit kandydatów.')
        plan,n=rozmiesc_profile(p,g,kat=kat,faza=faza,limit=limit_komorek-kandydaci)
        kandydaci+=n
        for i,j,k,q,uciety in plan:
            if cale and uciety: continue
            if atlas is None:
                siatki=[wyciagnij_profil(f,dol,dol+p.grubosc) for f in poligony(set_precision(q.intersection(g), SIATKA_MM))]
            else:
                siatki=odwzoruj(atlas,w,q,dol,dol+p.grubosc)
            for nr,m in enumerate(siatki):
                trojkaty+=len(m.faces)
                if trojkaty>limit_trojkatow: raise LimitStruktury('Przekroczono limit trójkątów.')
                if not m.is_volume: raise ValueError('Nieszczelna struktura.')
                wynik.append((f'{p.rodzaj} {w} {i},{j}/{nr}',k,m))
    if not wynik: raise ValueError('Nie znaleziono elementów w domenie.')
    return tuple(wynik)
