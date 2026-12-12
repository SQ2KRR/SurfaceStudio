# SPDX-License-Identifier: MIT
"""Sekwencyjne gięcie w jawnych układach przestrzennych, mm i radiany.

Nie jest izometrycznym rozwijaniem dowolnej powierzchni. Kolejny łuk
odkształca już wygiętą geometrię. Każdy etap podlega kontroli topologii.
"""
from dataclasses import dataclass
from math import isfinite, pi
import numpy as np
from giecie_wielokrotne import Zgiecie, Profil
from podzial_spojny import podziel_siatke
from kontrola_p04 import sprawdz


@dataclass(frozen=True)
class Luk:
    poczatek: tuple
    kierunek: tuple
    normalna: tuple
    promien: float
    kat: float

    def rama(self):
        o,u,n=(np.asarray(x,dtype=float) for x in (self.poczatek,self.kierunek,self.normalna))
        if any(a.shape!=(3,) or not np.isfinite(a).all() for a in (o,u,n)):
            raise ValueError('Nieprawidłowy układ gięcia.')
        if (max(abs(u@u-1),abs(n@n-1),abs(u@n))>1e-9
                or not isfinite(self.promien) or self.promien<=0
                or not isfinite(self.kat) or not 0<abs(self.kat)<=pi/2):
            raise ValueError('Nieprawidłowa rama lub parametry łuku.')
        return o,np.array([u,np.cross(n,u),n])


def oszacuj(m,ciecia):
    x=np.round(m.triangles[:,:,0],9); c=np.unique(np.round(ciecia,9))
    n=np.searchsorted(c,x.max(1),'left')-np.searchsorted(c,x.min(1),'right')
    return int(np.sum(np.where(n>0,5*(n+1),1)))


def zegnij_wieloosiowo(obiekty,luki,limit=400000,odchylka=.025):
    """Do trzech kolejnych łuków, z niezależnym kierunkiem i normalną.

    Kopiuje wejście; nie modyfikuje źródeł nawet po błędzie. Nie obsługuje
    wspólnych powierzchni materiałowych podłoża (wymagają kontroli styków).
    """
    luki=tuple(luki); obiekty=tuple(obiekty)
    if (not obiekty or not 1<=len(luki)<=3 or type(limit) is not int or not 1<=limit<=400000
            or not isfinite(odchylka) or not 0<odchylka<=.1):
        raise ValueError('Nieprawidłowy zakres gięcia lub budżet.')
    wynik=tuple((n,k,m.copy()) for n,k,m in obiekty); raport=[]
    for etap,luk in enumerate(luki,1):
        o,r=luk.rama(); profil=Profil([Zgiecie(0.,luk.promien,luk.kat)])
        lokalne=[]; wysokosc=0.; lo=np.inf; hi=-np.inf
        for nazwa,k,m in wynik:
            m.vertices=(m.vertices-o)@r.T
            wysokosc=max(wysokosc,float(np.abs(m.vertices[:,2]).max()))
            lo=min(lo,m.bounds[0,0]); hi=max(hi,m.bounds[1,0]); lokalne.append((nazwa,k,m))
        if wysokosc>=luk.promien: raise ValueError('Promień nie zapewnia dodatniej skali lokalnej.')
        if lo>1e-8 or hi<profil.zgiecia[0].koniec-1e-8:
            raise ValueError('Łuk nie mieści się w bieżącym rzucie konstrukcji.')
        ciecia=profil.ciecia(odchylka,wysokosc)
        if sum(oszacuj(m,ciecia) for _,_,m in lokalne)>limit:
            raise ValueError('Przekroczono przewidywany budżet gięcia wieloosiowego.')
        nowe=[]; liczba=0
        for nazwa,k,m in lokalne:
            e=m.euler_number
            q=podziel_siatke(m,ciecia,kanoniczne=True)
            q.vertices=profil.mapuj(q.vertices)@r+o
            if not q.is_volume or q.euler_number!=e or len(q.split(only_watertight=False))!=1:
                raise ValueError('Gięcie zmieniło topologię części.')
            liczba+=len(q.faces); nowe.append((nazwa,k,q))
        if liczba>limit: raise ValueError('Przekroczono budżet gięcia wieloosiowego.')
        kontrola=sprawdz(nowe)
        if any(kontrola[k] for k in ('kolizje','zawieranie','samoprzeciecia_nieincydentne')):
            raise ValueError('Gięcie wieloosiowe powoduje kolizję.')
        wynik=tuple(nowe)
        raport.append({'etap':etap,'poczatek_mm':list(luk.poczatek),'kierunek':list(luk.kierunek),
                       'normalna':list(luk.normalna),'promien_mm':luk.promien,'kat_rad':luk.kat,
                       'trojkaty':liczba,'dolna_granica_skali_lokalnej':1-wysokosc/luk.promien,
                       'kontrola':kontrola})
    return wynik,{'zgiecia_przestrzenne':raport,'tolerancja_strzalki_mm':odchylka}


def generuj_y_wieloosiowy(wymiary,wzor,limit=400000):
    """Dwa wycentrowane łuki w prostopadłych kierunkach globalnych X/Y."""
    from gesty_ciagly_y import gesty_ciagly_y
    from odstep_siatek import zmierz
    if len(wymiary)!=6: raise ValueError('Oczekiwano dwóch promieni i dwóch kątów.')
    nx,ny,r1,a1,r2,a2=wymiary
    if not all(map(isfinite,(r1,a1,r2,a2))) or min(r1,r2)<=0 or not all(0<abs(a)<=pi/2 for a in (a1,a2)):
        raise ValueError('Nieprawidłowe parametry dwóch łuków.')
    luz=wzor.get('luz',.25)
    ob,raport=gesty_ciagly_y(nx,ny,wzor.get('podzialka',10.),wzor.get('zab',1.65),luz,
                             wzor.get('grubosc',.8),wzor.get('mostek',1.),limit)
    lo=np.min([m.bounds[0] for _,_,m in ob],axis=0); hi=np.max([m.bounds[1] for _,_,m in ob],axis=0)
    x=float((lo[0]+hi[0]-r1*abs(a1))/2); y=float((lo[1]+hi[1]-r2*abs(a2))/2)
    luki=(Luk((x,0.,0.),(1.,0.,0.),(0.,0.,1.),r1,a1),
          Luk((0.,y,0.),(0.,1.,0.),(0.,0.,1.),r2,a2))
    ob,wynik=zegnij_wieloosiowo(ob,luki,limit)
    pomiar=zmierz(ob,luz); pomiar['spelniony']=pomiar['minimum_do_progu_mm']>=luz-1e-7
    return ob,dict(raport,**wynik,pomiar_odstepu=pomiar)
