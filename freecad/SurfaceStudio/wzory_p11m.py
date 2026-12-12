# SPDX-License-Identifier: MIT
"""Regularny plaster i autorskie ornamenty. Kafel reliefu, nie osobne włókna."""
from functools import lru_cache, partial
from math import sqrt, floor
from pathlib import Path

PLASTER = 'plaster_miodu_regularny'
MAJOWIE = 'Maya-inspired glyph reliefs'
CELTOWIE = 'Celtic-inspired ornaments'
KATALOG = {
    MAJOWIE: (
        ('majowie_greka','Maya-inspired stepped fret','Greka schodkowa'),
        ('majowie_pasy','Maya-inspired geometric bands','Bordiura geometryczna'),
        ('majowie_romby','Maya-inspired textile diamonds','Romby tkane'),
        ('majowie_rozeta','Maya-inspired radial monument','Monument radialny'),
        ('majowie_glify_pas','Maya-inspired glyph border','Pas glifów'),
        ('majowie_kamien','Maya-inspired stone frieze','Fryz kamienny'),
    ),
    CELTOWIE: (
        ('celtycki_trefl','Celtic trefoil knot','Węzeł trójlistny zamknięty'),
        ('celtycki_pieciolistny','Celtic cinquefoil knot','Węzeł pięciolistny'),
        ('celtycki_rozetowy','Celtic rosette knot','Węzeł rozetowy'),
        ('celtycki_mandel','Celtic linked circles','Medalion spleciony'),
        ('celtycki_bordiura','Celtic braided border','Bordiura przeplatana'),
        ('celtycki_ramka','Celtic linked square frame','Ramka z węzłami'),
    ),
}
TLUMACZENIA = {'Regular honeycomb':'Plaster miodu — regularny',
               'Legacy honeycomb':'Plaster miodu — dawny wariant'}
NAZWY = {k: en for grupa in KATALOG.values() for k,en,pl in grupa}
TLUMACZENIA.update({en:pl for grupa in KATALOG.values() for k,en,pl in grupa})
PROBKI = {PLASTER:48, **{k:96 for k in NAZWY}}
ROZMIAR = 192
PIERWIASTEK = sqrt(3.)


def glad(t):
    t=max(0.,min(1.,t)); return t*t*(3.-2.*t)


def odleglosc_granicy(u,v):
    """Odległość od krawędzi komórki Voronoia regularnej siatki trójkątnej.

    Podziałka to odległość środków sąsiednich komórek. Okres prostokątny
    ma boki 1 i sqrt(3), a nie 1 i 1 (co zniekształca sześciokąty).
    """
    y=v%(PIERWIASTEK); x=u%1.; j=floor(y/(PIERWIASTEK/2.))
    najlepsza=1e9
    for w in (j-1,j,j+1):
        dy=y-w*PIERWIASTEK/2.
        dx=(x-.5*(w%2)+.5)%1.-.5
        d=max(abs(dx),abs(.5*dx+PIERWIASTEK/2.*dy),abs(.5*dx-PIERWIASTEK/2.*dy))
        najlepsza=min(najlepsza,d)
    return max(0.,.5-najlepsza)


def plaster(u,v,p=None,okres=0):
    # Płaskie dna i płaskie grzbiety, szerokość ściany około 0,14 podziałki.
    return 1.-glad((odleglosc_granicy(u,v)-.04)/.035)


@lru_cache(maxsize=16)
def siatka(kod):
    d=(Path(__file__).parent/'ornamenty_p11m'/(kod+'.bin')).read_bytes()
    if len(d)!=ROZMIAR**2: raise ValueError('Nieprawidłowa mapa reliefu: '+kod)
    return d


def ornament(kod,u,v,p=None,okres=0):
    d=siatka(kod); n=ROZMIAR
    x=(u%1.)*n; y=(v%1.)*n; i=int(x); j=int(y); a=x-i; b=y-j
    i1=(i+1)%n; j1=(j+1)%n
    return ((1-b)*((1-a)*d[j*n+i]+a*d[j*n+i1])+b*((1-a)*d[j1*n+i]+a*d[j1*n+i1]))/255.


FUNKCJE = {PLASTER:plaster, **{k:partial(ornament,k) for k in NAZWY}}
