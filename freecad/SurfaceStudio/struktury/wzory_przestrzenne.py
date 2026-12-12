# SPDX-License-Identifier: MIT
"""Integracja zweryfikowanych konstrukcji P02–P04 z procesem struktur."""
from math import isfinite, pi
from koszyk_weryfikacja import koszyk_skala
from prototyp_p03 import ParametryY, plat
from giecie_wielokrotne import Zgiecie, Profil
from podzial_spojny import podziel_siatke


def koszyk(bok,limit=400000):
    """Ustalony układ 24 włókien, skala jednorodna; bez rdzenia CAD."""
    probki=480
    if not isfinite(bok) or not 1<=bok<=300 or 24*probki*24>limit:
        raise ValueError('Nieprawidłowy wymiar lub limit trójkątów koszyka.')
    ob,_,luz=koszyk_skala(bok,probki)
    return ob,{'dolna_granica_luzu_mm':float(luz),'liczba_wlokien':24,
               'bok_neutralny_mm':bok,'promien_wlokna_mm':.55*bok/20}


def przeplot_y(wymiary,wzor,limit=400000,*,giety=False):
    """Rzeczywisty splot Y, opcjonalnie jedno lub dwa równoległe zgięcia.

    Strefy łuków umieszczone symetrycznie na rozwinięciu; nie zmieniamy
    podziałki. Dopuszczalność końcowej geometrii sprawdza wspólny walidator.
    """
    p=ParametryY(podzialka=wzor.get('podzialka',10.),szerokosc=wzor.get('szerokosc',1.6),
                 grubosc=wzor.get('grubosc',.9),wysokosc=wzor.get('wysokosc',.85),
                 kolumny=wymiary[0],wiersze=wymiary[1],krok=.028*wzor.get('podzialka',10.))
    ob=plat(p); n=sum(len(m.faces) for _,_,m in ob)
    if n>limit: raise ValueError('Przekroczono limit trójkątów splotu Y.')
    raport={'liczba_elementow_y':len(ob),'podzialka_mm':p.podzialka,'wysokosc_przeplotu_mm':p.wysokosc,'zgiecia':[]}
    if not giety: return ob,raport
    r,kat,kat2,odstep=wymiary[2:]
    if (not all(map(isfinite,(r,kat,kat2,odstep))) or r<.5*p.podzialka or not 0<abs(kat)<=pi/2
            or abs(kat2)>pi/2 or odstep<0 or (kat2==0 and odstep!=0)):
        raise ValueError('Nieprawidłowe parametry gięcia splotu Y.')
    lo=min(m.bounds[0,0] for _,_,m in ob); hi=max(m.bounds[1,0] for _,_,m in ob)
    dl=r*(abs(kat)+abs(kat2))+odstep
    if dl>hi-lo: raise ValueError('Strefy gięcia nie mieszczą się na płacie.')
    start=(lo+hi-dl)/2; z=[Zgiecie(start,r,kat)]
    if kat2: z.append(Zgiecie(z[0].koniec+odstep,r,kat2))
    profil=Profil(z); h=max(abs(m.vertices[:,2]).max() for _,_,m in ob)
    ciecia=profil.ciecia(.025,h); wynik=[]; n=0
    for nazwa,k,m in ob:
        a,b=m.bounds[:,0]; lokalne=ciecia[(ciecia>a+1e-10)&(ciecia<b-1e-10)]
        if len(m.faces)*(len(lokalne)+1)>limit: raise ValueError('Przekroczono limit przewidywanego podziału.')
        m=podziel_siatke(m,lokalne,kanoniczne=True); n+=len(m.faces)
        if n>limit: raise ValueError('Przekroczono limit trójkątów gięcia.')
        m.vertices=profil.mapuj(m.vertices)
        if not m.is_volume: raise ValueError('Gięcie uszkodziło siatkę Y.')
        wynik.append((nazwa,k,m))
    raport['zgiecia']=[{'poczatek_mm':g.poczatek,'promien_mm':g.promien,'kat_rad':g.kat} for g in z]
    raport['tolerancja_strzalki_mm']=.025
    return wynik,raport
