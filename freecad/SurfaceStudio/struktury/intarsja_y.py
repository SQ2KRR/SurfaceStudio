# SPDX-License-Identifier: MIT
"""Wielomateriałowy płat Y z podłożem, płaski lub gięty równolegle."""
from math import isfinite, pi
import numpy as np
from teselacja_y import ParametryTeselacji
from podloze import ParametryPodloza, panel, panel_przeplatany, zegnij_zespol
from prototyp_p03 import ParametryY
from giecie_wielokrotne import Profil, Zgiecie
from kontrola_stykow import sprawdz_styki


def intarsja(wymiary,wzor,limit=400000,*,giety=False):
    p=ParametryPodloza(grubosc=wzor.get('grubosc_podloza',2.4),glebokosc=wzor.get('glebokosc',.8),
                       wystawanie=wzor.get('wystawanie',0.),margines=wzor.get('margines',2.))
    t=ParametryTeselacji(wzor.get('podzialka',10.),wzor.get('zab',1.65),wzor.get('luz',.25),
                        p.glebokosc+p.wystawanie,*wymiary[:2])
    if type(limit) is not int or not 1<=limit<=400000 or t.kolumny>8 or t.wiersze>8:
        raise ValueError('Nieprawidłowy limit zespołu.')
    ob,obrys,kieszenie=panel(t,p)
    kontrola=sprawdz_objetosc_intarsji(ob,obrys,kieszenie,p)
    wynik,raport=zakoncz_zespol(ob,obrys,wymiary,limit,giety=giety)
    raport['kontrola_podloza']=kontrola
    return wynik,raport


def przeplot_podparty(wymiary,wzor,limit=400000,*,giety=False):
    p=ParametryY(podzialka=wzor.get('podzialka',10.),szerokosc=wzor.get('szerokosc',1.6),
                 grubosc=wzor.get('grubosc',.9),wysokosc=wzor.get('wysokosc',.85),
                 kolumny=wymiary[0],wiersze=wymiary[1],krok=.028*wzor.get('podzialka',10.))
    if type(limit) is not int or not 1<=limit<=400000 or p.kolumny>8 or p.wiersze>8:
        raise ValueError('Nieprawidłowy limit przeplotu z podporami.')
    ob,obrys,_=panel_przeplatany(p,wzor.get('grubosc_podloza',2.4),
                                 wzor.get('odstep_podloza',.35),wzor.get('margines',2.))
    return zakoncz_zespol(ob,obrys,wymiary,limit,giety=giety)


def zakoncz_zespol(ob,obrys,wymiary,limit,*,giety):
    """Wspólne płaszczyzny cięcia i kontrola całego zespołu materiałowego."""
    wysokosc=max(abs(m.vertices[:,2]).max() for _,_,m in ob)
    if sum(len(m.faces) for _,_,m in ob)>limit: raise ValueError('Przekroczono limit zespołu.')
    raport={'zgiecia':[]}
    if giety:
        r,a,b,od=wymiary[2:]
        if (not all(map(isfinite,(r,a,b,od))) or r<=wysokosc
                or not 0<abs(a)<=pi/2 or abs(b)>pi/2 or od<0 or (b==0 and od!=0)):
            raise ValueError('Nieprawidłowe gięcie zespołu.')
        lo,_,hi,_=obrys.bounds; dl=r*(abs(a)+abs(b))+od
        if dl>hi-lo: raise ValueError('Łuki nie mieszczą się na zespole.')
        z=[Zgiecie((lo+hi-dl)/2,r,a)]
        if b: z.append(Zgiecie(z[0].koniec+od,r,b))
        profil=Profil(z); ciecia=profil.ciecia(.025,wysokosc)
        if oszacuj_podzial(ob,ciecia)>limit:
            raise ValueError('Przekroczono przewidywany limit podziału zespołu.')
        ob,_=zegnij_zespol(ob,profil)
        raport['zgiecia']=[{'promien_mm':g.promien,'kat_rad':g.kat,'poczatek_mm':g.poczatek} for g in z]
    if sum(len(m.faces) for _,_,m in ob)>limit: raise ValueError('Przekroczono limit zespołu.')
    raport['styki']=sprawdz_styki(ob)
    return ob,raport


def oszacuj_podzial(ob,ciecia):
    """Zachowawczy budżet na trójkąt, nie iloczyn całego modelu i cięć.

    Każdy przecięty pas ma najwyżej pięć wierzchołków (trójkąt i dwie
    równoległe płaszczyzny). Nawet triangulacja z dodatkowym środkiem
    nie może przekroczyć pięciu trójkątów na pas.
    """
    c=np.unique(np.round(ciecia,9)); suma=0
    for _,_,m in ob:
        x=np.round(m.triangles[:,:,0],9)
        n=np.maximum(0,np.searchsorted(c,x.max(1),'left')-np.searchsorted(c,x.min(1),'right'))
        suma+=int(np.sum(np.where(n>0,5*(n+1),1)))
    return suma


def sprawdz_objetosc_intarsji(ob,obrys,kieszenie,p):
    """Niezależny bilans rozwinięcia: prostopadła ekstruzja kieszeni i wkładek.

    Dotyczy intarsji z zerowym luzem kieszeni (nie ogólnego zespołu CAD).
    Nie utożsamia objętości po gięciu z objętością rozwinięcia.
    """
    if p.luz_kieszeni != 0. or len(ob) != len(kieszenie)+1 or not kieszenie:
        raise ValueError('Nieprawidłowy zespół do bilansu intarsji.')
    pola=np.array([q.area for q in kieszenie])
    ocz_pod=float(obrys.area*p.grubosc-pola.sum()*p.glebokosc)
    ocz_wkladki=pola*(p.glebokosc+p.wystawanie)
    obj=np.array([m.volume for _,_,m in ob])
    ocz=np.r_[ocz_pod,ocz_wkladki]
    if (not np.isfinite(ocz).all() or not np.isfinite(obj).all()
            or np.any(ocz<=0.) or not np.allclose(obj,ocz,rtol=1e-7,atol=1e-7)):
        raise ValueError('Niezgodny bilans objętości intarsji w rozwinięciu.')
    return {'grubosc_pod_kieszenia_mm': float(p.grubosc-p.glebokosc),
            'podloze_mm3': float(obj[0]), 'wkladki_mm3': float(obj[1:].sum()),
            'pole_kieszeni_mm2': float(pola.sum()),
            'maks_blad_czesci_mm3': float(np.abs(obj-ocz).max()),
            'zakres': 'rozwiniecie_plaskie'}
