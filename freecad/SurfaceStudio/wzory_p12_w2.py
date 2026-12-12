# SPDX-License-Identifier: MIT
"""Autorskie, okresowe pola wysokości: geometria i ornamenty W2.

Współrzędne w podziałkach, wysokość 0–1. Brak dodatkowych zależności.
Wszystkie wzory mają okres 1 w osi u, także na rozwinięciu walca.
"""
from math import atan2, cos, sin, sqrt, floor, hypot, pi, tau

KATALOG = {
    'Geometric': (
        ('kagome_siatka', 'Trihexagonal lattice (kagome)', 'Siatka trójkątno-sześciokątna (kagome)', 32, 3),
        ('osmio_kwadraty', 'Octagon and square tiling', 'Ośmiokąty i kwadraty', 32, 3),
        ('kostki_izometryczne', 'Isometric cube relief', 'Kostki izometryczne', 40, 3),
    ),
    'Classic ornaments': (
        ('rozeta_kompasowa', 'Compass rose', 'Rozeta kompasowa', 40, 2),
        ('palmeta_wachlarzowa', 'Fan palmette', 'Palmeta wachlarzowa', 40, 2),
    ),
    'Mathematical': (
        ('warstwice', 'Topographic contour lines', 'Warstwice topograficzne', 40, 2),
    ),
}
TLUMACZENIA = {en: pl for g in KATALOG.values() for _,en,pl,_,_ in g}
PROBKI = {k:n for g in KATALOG.values() for k,_,_,n,_ in g}
OKRESY_PODGLADU = {k:o for g in KATALOG.values() for k,_,_,_,o in g}
S3=sqrt(3.)


def glad(x):
    x=max(0.,min(1.,x)); return x*x*(3.-2.*x)


def grzbiet(d, szer=.045, zbocze=.035):
    return glad((szer-d)/zbocze)


def do_calkowitej(x):
    return abs(x-floor(x+.5))


def kagome(u,v):
    # Trzy przesunięte rodziny prostych; powstają trójkąty i sześciokąty.
    a,b=u+v/S3,u-v/S3
    d=min(do_calkowitej(a),do_calkowitej(b),do_calkowitej(a-b+.5))*S3/2
    return grzbiet(d,.055,.04)


def osmiokaty(u,v):
    # Ścięcie narożnika kwadratu tak, aby bok ukośny i prosty miały tę samą długość.
    x,y=abs(u%1.-.5),abs(v%1.-.5)
    c=1./(2.+sqrt(2.)); a=(1.-c-x-y)/sqrt(2.)
    d=min(a,.5-x,.5-y) if a>=0. else -a
    return grzbiet(d,.052,.04)


def srodek_heks(u,v):
    w=S3/2; j=floor(v/w)
    a=None
    for k in (j,j+1):
        przes=(k%2)*.5
        x=u-przes-floor(u-przes+.5); y=v-k*w
        d=x*x+y*y
        if a is None or d<a[0]: a=(d,x,y)
    return a[1:]


# Trzy odcinki od środka do naprzemiennych wierzchołków sześciokąta.
RAMIONA=((0.,1/S3),(-.5,-.5/S3),(.5,-.5/S3))


def kostki(u,v):
    x,y=srodek_heks(u,v)
    brzeg=.5-max(abs(x),abs(.5*x+S3/2*y),abs(.5*x-S3/2*y))
    d=1.
    for ax,ay in RAMIONA:
        t=max(0.,min(1.,3*(x*ax+y*ay)))
        d=min(d,hypot(x-t*ax,y-t*ay))
    sektor=int(((atan2(y,x)-pi/2)%tau)/(tau/3))
    poziom=(1.,.68,.37)[min(sektor,2)]
    return poziom*glad(brzeg/.065)*glad(d/.065)


def kompas(u,v):
    x,y=u%1.-.5,v%1.-.5; r=hypot(x,y)
    if r>.47: return 0.
    a=atan2(y,x); k=floor(a/(pi/4)+.5); delta=abs(a-k*pi/4)
    # Naprzemienne długie i krótkie ostrza; szerokie zbocza ograniczają aliasing.
    dl=.42 if k%2==0 else .30
    granica=.14+(dl-.14)*max(0.,1.-delta/(pi/8))
    h=glad((granica-r)/.055)*(1.-.35*glad(r/.10)*(1.-glad((pi/8-delta)/.17)))
    return max(h,grzbiet(abs(r-.435),.035,.023)*.7)


# Osie pięciu płatków; środek każdego płatka leży na jego osi.
PLATKI=tuple((cos(a*pi/180),sin(a*pi/180),l) for a,l in ((22,.31),(56,.37),(90,.41),(124,.37),(158,.31)))


def palmeta(u,v):
    x,y=u%1.-.5,.80-v%1.
    h=0.
    for ax,ay,l in PLATKI:
        t=x*ax+y*ay; pop=-x*ay+y*ax
        # Wypukła soczewka, zaokrąglona u nasady i na końcu.
        z=((t-l*.55)/(l*.55))**2+(pop/.078)**2
        h=max(h,glad((1.-z)/.38))
    stopa=glad((1.-(x/.12)**2-((y+.015)/.075)**2)/.4)
    return max(h,stopa*.8)


def warstwice(u,v):
    # Gładki, okresowy model wysokości terenu i poziomice co stały poziom.
    x,y=tau*u,tau*v
    h=cos(x)+.75*cos(y)+.35*cos(x+y)
    return grzbiet(do_calkowitej(1.05*h),.24,.17)


def _przystosuj(f):
    return lambda u,v,p,okres:f(u,v)


FUNKCJE = {k:_przystosuj(f) for k,f in (
    ('kagome_siatka',kagome),('osmio_kwadraty',osmiokaty),('kostki_izometryczne',kostki),
    ('rozeta_kompasowa',kompas),('palmeta_wachlarzowa',palmeta),('warstwice',warstwice))}
