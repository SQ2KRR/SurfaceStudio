# SPDX-License-Identifier: MIT
"""Autorskie reliefy inspirowane ornamentami Majów i Celtów.
Nie są tłumaczeniami znaków pisma ani rekonstrukcjami zabytków.
Współrzędne w podziałkach; wynik 0..1, kafel okresowy w obu osiach.
"""
from functools import partial, lru_cache
from math import sin, cos, hypot, pi, tau, floor, sqrt

KATEGORIE = {
    'Maya-inspired glyph reliefs': (
        ('majowie_waz_pierzasty','Maya-inspired feathered serpent','Pierzasty wąż',64),
        ('majowie_waz_podwojny','Maya-inspired double serpent','Dwa węże',64),
        ('majowie_waz_kanciasty','Maya-inspired angular serpent','Wąż schodkowy',64),
        ('majowie_jaguar','Maya-inspired jaguar mask','Maska jaguara',48),
        ('majowie_mozaika','Maya-inspired stone mosaic','Mozaika kamienna',48),
        ('majowie_krzyz','Maya-inspired stepped cross','Krzyż schodkowy',48),
        ('majowie_oko','Maya-inspired stone eye','Kamienne oko',48),
        ('majowie_ptak','Maya-inspired bird','Ptak ceremonialny',64),
    ),
    'Celtic-inspired ornaments': (
        ('celtycki_dwa','Celtic two-strand braid','Plecionka dwupasmowa',48),
        ('celtycki_trzy','Celtic three-strand braid','Plecionka trzypasmowa',64),
        ('celtycki_cztery','Celtic four-strand braid','Plecionka czteropasmowa',64),
        ('celtycki_wezel','Celtic endless knot','Węzeł nieskończony',64),
        ('celtycki_pierscienie','Celtic linked rings','Splecione pierścienie',64),
        ('celtycki_trojlistny','Celtic three-loop knot','Węzeł trójlistny',64),
        ('celtycki_triskele','Celtic triple spiral','Triskelion spiralny',64),
        ('celtycki_romb','Celtic diamond weave','Przeplot rombowy',64),
    ),
}
TLUMACZENIA = {'Celtic-inspired ornaments':'Ornamenty celtyckie',
               'Maya-inspired geometric frieze':'Fryz geometryczny'}
NAZWY = {}
PROBKI = {}
for grupa in KATEGORIE.values():
    for kod,en,pl,probki in grupa:
        NAZWY[kod]=en; TLUMACZENIA[en]=pl; PROBKI[kod]=probki


def ogranicz(x):
    return max(0.,min(1.,x))


def glad(x):
    x=ogranicz(x); return x*x*(3-2*x)


def krawedz(d, faza=.023):
    return glad(d/faza)


def blok(x,y,cx,cy,sx,sy,faza=.025):
    return krawedz(min(sx-abs(x-cx),sy-abs(y-cy)),faza)


def elipsa(x,y,cx,cy,rx,ry):
    return krawedz((1-hypot((x-cx)/rx,(y-cy)/ry))*min(rx,ry),.019)


def odl_odcinka(x,y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=ogranicz(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy))
    return hypot(x-a[0]-dx*t,y-a[1]-dy*t),t


def linia(x,y,punkty,szer=.055):
    return max(krawedz(szer-odl_odcinka(x,y,a,b)[0],.022)
               for a,b in zip(punkty,punkty[1:]))


def waz(x,y,kanciasty=False):
    # Wyraźny łeb, oko w górnym tarasie, pysk, zwężający się ogon i pióra.
    p=((.12,.19),(.40,.19),(.40,.43),(.23,.43),(.23,.66),(.69,.66)) if kanciasty else (
        (.12,.21),(.28,.14),(.49,.19),(.55,.34),(.44,.45),(.26,.47),(.20,.60),(.32,.70),(.53,.69),(.70,.65))
    h=0.
    for i,(a,b) in enumerate(zip(p,p[1:])):
        d,t=odl_odcinka(x,y,a,b)
        szer=.025+.061*(i+t)/(len(p)-1)
        h=max(h,.72*krawedz(szer-d))
    glowa=max(elipsa(x,y,.76,.65,.15,.11),blok(x,y,.83,.60,.09,.04))
    h=max(h,glowa,.66*elipsa(x,y,.68,.77,.065,.09))
    oko=elipsa(x,y,.79,.69,.038,.038)
    pysk=blok(x,y,.84,.605,.085,.014,.009)
    h*=1-.76*max(oko,pysk)
    if not kanciasty:
        for a,b in (((.34,.73),(.30,.87)),((.45,.74),(.43,.88)),((.56,.74),(.58,.87))):
            h=max(h,.58*linia(x,y,(a,b),.047))
    return h


def majowie(kod,x,y):
    if kod=='majowie_waz_pierzasty': return waz(x,y)
    if kod=='majowie_waz_kanciasty': return waz(x,y,True)
    if kod=='majowie_waz_podwojny':
        return max(waz(x,2*y) if y<.5 else 0., waz(1-x,2*(1-y)) if y>.5 else 0.)
    a,b=abs(x-.5),abs(y-.5)
    if kod=='majowie_jaguar':
        h=max(.33*blok(x,y,.5,.5,.40,.39),.72*blok(x,y,.5,.52,.33,.31),
              .88*elipsa(x,y,.23,.78,.12,.12),.88*elipsa(x,y,.77,.78,.12,.12),
              blok(x,y,.5,.34,.22,.11))
        oczy=max(blok(x,y,.34,.61,.09,.05),blok(x,y,.66,.61,.09,.05))
        pysk=blok(x,y,.5,.30,.15,.035)
        h*=1-.82*max(oczy,pysk)
        return max(h,.95*blok(x,y,.5,.48,.075,.09))
    if kod=='majowie_mozaika':
        # Cztery obrócone narożniki ze schodkową płytą centralną.
        s=blok(x,y,.5,.5,.39,.39)
        h=.25*s
        h=max(h,.63*blok(a,b,.25,.25,.13,.13),.95*blok(a,b,.12,.12,.075,.075))
        return max(h,.82*blok(x,y,.5,.5,.09,.09))
    if kod=='majowie_krzyz':
        return max(.34*blok(a,b,0,0,.43,.43),.67*blok(a,b,0,0,.32,.32),
                   blok(a,b,0,0,.15,.39),blok(a,b,0,0,.39,.15))
    if kod=='majowie_oko':
        h=.6*elipsa(x,y,.5,.5,.43,.30)
        h=max(h,elipsa(x,y,.5,.5,.21,.21))
        return h*(1-.82*elipsa(x,y,.5,.5,.10,.10))
    if kod=='majowie_ptak':
        h=max(.85*elipsa(x,y,.5,.50,.13,.30),elipsa(x,y,.55,.78,.11,.10),
              blok(x,y,.67,.77,.075,.035))
        for j in range(3):
            for znak in (-1,1):
                h=max(h,(.85-.15*j)*linia(x,y,((.5,.57-j*.075),(.5+znak*(.32-.04*j),.70-j*.13)),.05))
        return h
    raise KeyError(kod)


def pasmo(d,szer,h=1.):
    # Płaskie lico w środku, łagodne skarpy przy krawędziach.
    return h*krawedz(szer-d,szer*.42)


def pasmo_plecionki(x,y,n,i):
    a=tau*x+tau*i/n
    return pasmo(abs(y-.5-.32*sin(a)),.17/n,.68+.32*cos(a))


def plecionka(x,y,n):
    # W miejscu przecięcia wyżej biegnie pasmo o dodatnim nachyleniu.
    # Dwa sinusoidalne pasma przecinają się dwukrotnie i zamieniają kolejność.
    return max(pasmo_plecionki(x,y,n,i) for i in range(n))


def pierscienie(x,y):
    return max(pasmo(abs(hypot(x-c,y-.5)-.24),.055,
                     .67+.33*znak*ogranicz((y-.5)*8+.5)*2-.33*znak)
               for c,znak in ((.35,1),(.65,-1)))


def wezel(x,y,romb=False):
    # Dwie okresowe rodziny ukośnych pasm. Kolejność na przecięciach zmienia się naprzemiennie.
    a,b=(x+y)%1,(x-y)%1
    def d(t): return min(abs(t-.25),abs(t-.75))
    if romb:
        znak=sin(tau*a)*sin(tau*b)
        return max(pasmo(d(a)/sqrt(2),.057,.72+.28*znak),pasmo(d(b)/sqrt(2),.057,.72-.28*znak))
    # Faliste, zamknięte na szwie pasma w dwóch kierunkach.
    a=(x+.09*sin(2*tau*y))%1; b=(y+.09*sin(2*tau*x))%1
    znak=sin(tau*a)*sin(tau*b)
    return max(pasmo(d(a),.068,.72+.28*znak),pasmo(d(b),.068,.72-.28*znak))


@lru_cache(maxsize=1)
def spirale():
    return tuple(tuple((.5+r*cos(a+tau*j/3),.5+r*sin(a+tau*j/3))
                       for i in range(31) for a,r in ((i*pi/20,.34-.30*i/30),)) for j in range(3))


def celtycki(kod,x,y):
    if kod in ('celtycki_dwa','celtycki_trzy','celtycki_cztery'):
        return plecionka(x,y,{'celtycki_dwa':2,'celtycki_trzy':3,'celtycki_cztery':4}[kod])
    if kod=='celtycki_pierscienie': return pierscienie(x,y)
    if kod=='celtycki_wezel': return wezel(x,y)
    if kod=='celtycki_romb': return wezel(x,y,True)
    if kod=='celtycki_trojlistny':
        h=0.
        for i in range(3):
            a=tau*i/3; cx=.5+.16*cos(a); cy=.5+.16*sin(a)
            h=max(h,pasmo(abs(hypot(x-cx,y-cy)-.23),.052,
                          .73+.27*cos(a)*sin(tau*y)+.0))
        return h
    if kod=='celtycki_triskele': return max(linia(x,y,p,.048) for p in spirale())
    raise KeyError(kod)


@lru_cache(maxsize=16)
def siatka(kod):
    # Próbkowanie raz na wzór; dalsze próby w silniku są tanie i okresowe.
    n=128
    f=majowie if kod.startswith('majowie_') else celtycki
    return tuple(tuple(ogranicz(f(kod,(i+.5)/n,(j+.5)/n)) for i in range(n)) for j in range(n))


def wysokosc(kod,u,v,p=None,okres=0):
    s=siatka(kod); n=len(s)
    x,y=(u%1)*n-.5,(v%1)*n-.5
    i,j=floor(x),floor(y); a,b=x-i,y-j
    return ogranicz((1-b)*((1-a)*s[j%n][i%n]+a*s[j%n][(i+1)%n])+b*((1-a)*s[(j+1)%n][i%n]+a*s[(j+1)%n][(i+1)%n]))


FUNKCJE = {k:partial(wysokosc,k) for k in NAZWY}
