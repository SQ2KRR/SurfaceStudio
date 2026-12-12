# SPDX-License-Identifier: MIT
"""P08d: okresowy wzór Y na stożku ściętym; kontrolowane odkształcenie.

Układ prostokątny (u, v) ma promień odniesienia w połowie tworzącej.
To nie jest izometryczne rozwinięcie sektorowe. Jednostki: mm, radiany.
"""
from dataclasses import dataclass, replace
from math import pi, sqrt, hypot, isfinite, ceil, floor
import numpy as np
from shapely import set_precision
from shapely.geometry import box
from shapely.affinity import translate
from atlas_brylowy import poligony, SIATKA_MM
from atlas_walca import dopasuj_obwod, wyciagnij_profil, Obwod
from teselacja_y import ParametryTeselacji, kontur
from podzial_spojny import podziel_siatke


@dataclass(frozen=True)
class DopasowanieStozka:
    obwod: Obwod
    tworzaca_mm: float
    promien_odniesienia_mm: float
    skala_obwodowa_min: float
    skala_obwodowa_max: float
    skala_wzoru_min: float
    skala_wzoru_max: float


def dopasuj_stozek(r0, r1, wysokosc, podzialka, *, dol=0., grubosc=1.,
                   maks_zmiana=.1, maks_odksztalcenie=.25):
    """Granice skali względem zadanej podziałki, także na grubości warstwy."""
    if (not all(map(isfinite,(r0,r1,wysokosc,podzialka,dol,grubosc,maks_odksztalcenie)))
            or min(r0,r1,wysokosc,podzialka,grubosc)<=0
            or not 0<=maks_odksztalcenie<1):
        raise ValueError('Nieprawidłowe wymiary stożka lub limit odkształcenia.')
    l=hypot(wysokosc,r1-r0); c=wysokosc/l; r=(r0+r1)/2
    a=(min(r0,r1)+dol*c)/r; b=(max(r0,r1)+(dol+grubosc)*c)/r
    if a*r<=1e-6:
        raise ValueError('Warstwa przecina oś stożka.')
    o=dopasuj_obwod(r,podzialka,maks_zmiana)
    k=o.podzialka/podzialka
    minimum=k*min(a,1.); maksimum=k*max(b,1.)
    if max(abs(minimum-1),abs(maksimum-1))>maks_odksztalcenie+1e-12:
        raise ValueError('Odkształcenie wzoru przekracza ustalony limit.')
    return DopasowanieStozka(o,l,r,a,b,minimum,maksimum)


def stozek_y(r0,r1,wysokosc,p=ParametryTeselacji(),*,dol=0.,maks_zmiana=.1,
             maks_odksztalcenie=.25,odchylka=.04,faza=(0.,0.),
             limit_komorek=2000,limit_trojkatow=400000):
    """Pełny obwód bez rozcinania komórek na szwie; stała grubość normalna.

    Granica błędu interpolacji trójkąta: Rmax*dtheta²/8 + dR*dtheta/4.
    Wynika z reszty Taylora wektora jednostkowego i ograniczenia kowariancji
    promienia z kątem. Nie zastępuje testu kolizji siatek ani prób druku.
    """
    if (len(faza)!=2 or not all(map(isfinite,(*faza,odchylka))) or odchylka<=0 or p.luz<=0
            or type(limit_komorek) is not int or limit_komorek<1
            or type(limit_trojkatow) is not int or limit_trojkatow<1):
        raise ValueError('Nieprawidłowe parametry wzoru stożka.')
    d=dopasuj_stozek(r0,r1,wysokosc,p.podzialka,dol=dol,grubosc=p.grubosc,
                    maks_zmiana=maks_zmiana,maks_odksztalcenie=maks_odksztalcenie)
    l,r=d.tworzaca_mm,d.promien_odniesienia_mm; s=(r1-r0)/l; c=wysokosc/l
    k=d.obwod.podzialka/p.podzialka
    q=replace(p,podzialka=d.obwod.podzialka,zab=p.zab*k,luz=p.luz*k)
    wzor=kontur(q); xmin,ymin,xmax,ymax=wzor.bounds; obwod=2*pi*r
    if xmax-xmin>=obwod/2 or 2*d.obwod.okresy>limit_komorek:
        raise ValueError('Komórka lub liczba okresów poza zakresem.')
    rmax=max(r0,r1)+(dol+q.grubosc)*c
    dr=abs(s)*min(l,ymax-ymin)+c*q.grubosc
    tol=min(odchylka,q.luz*min(1.,d.skala_obwodowa_min)/8)
    delta=min(sqrt(4*tol/rmax),2*tol/dr)
    n=max(12,ceil(2*pi/delta)); krok=obwod/n
    if n>10000:
        raise ValueError('Przekroczono limit próbkowania stożka.')
    faza=(faza[0]%obwod,faza[1]%(3*q.podzialka))
    wynik=[]; kandydaci=trojkaty=0; pole=objetosc=blad=0.
    for i in range(2*d.obwod.okresy):
        x=i*sqrt(3)/2*q.podzialka+faza[0]; y0=i*q.podzialka/2+faza[1]
        lo=ceil((-ymax-y0)/q.podzialka); hi=floor((l-ymin-y0)/q.podzialka)
        kandydaci+=max(0,hi-lo+1)
        if kandydaci>limit_komorek: raise ValueError('Przekroczono limit komórek stożka.')
        for j in range(lo,hi+1):
            pol=translate(wzor,x,y0+j*q.podzialka).intersection(box(x+xmin-1,0,x+xmax+1,l))
            for nr,czesc in enumerate(poligony(set_precision(pol,SIATKA_MM))):
                m=wyciagnij_profil(czesc,dol,dol+q.grubosc)
                a,b=m.bounds[:,0]; ciecia=np.arange(floor(a/krok)+1,ceil(b/krok))*krok
                if len(m.faces)*(len(ciecia)+1)>limit_trojkatow:
                    raise ValueError('Przekroczono limit przewidywanego podziału stożka.')
                m=podziel_siatke(m,ciecia,kanoniczne=True)
                trojkaty+=len(m.faces)
                if trojkaty>limit_trojkatow: raise ValueError('Przekroczono limit trójkątów stożka.')
                u,v,h=m.vertices.T; t=u/r; R=r0+s*v+c*h
                katy=t[m.faces]; rr=R[m.faces]
                dt=np.ptp(katy,axis=1); dR=np.ptp(rr,axis=1)
                granica=float(np.max(rr.max(axis=1)*dt**2/8+dR*dt/4))
                if granica>tol+1e-8: raise ValueError('Przekroczono tolerancję interpolacji stożka.')
                blad=max(blad,granica)
                m.vertices=np.column_stack((R*np.cos(t),R*np.sin(t),c*v-s*h))
                if not m.is_volume or m.euler_number!=2:
                    raise ValueError('Odwzorowanie stożka uszkodziło siatkę.')
                pole+=czesc.area*(r0+s*czesc.centroid.y)/r
                objetosc+=czesc.area*q.grubosc*(r0+s*czesc.centroid.y+c*(dol+q.grubosc/2))/r
                wynik.append((f'Y stożek {i},{j}/{nr}',(i+2*j)%3,m))
    if not wynik: raise ValueError('Brak elementów na stożku.')
    raport={'pasy':n,'pokrycie':pole/(obwod*l),'granica_bledu_mm':blad,
            'objetosc_analityczna_mm3':objetosc,'trojkaty':trojkaty}
    return tuple(wynik),d,raport
