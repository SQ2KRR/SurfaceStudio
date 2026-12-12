# SPDX-License-Identifier: MIT
"""P08c: okresowa teselacja Y na bocznej powierzchni walca (mm)."""
from dataclasses import dataclass, replace
from math import pi, sqrt, isfinite, ceil, floor, acos
import numpy as np
import trimesh
from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry import box
from shapely.geometry.polygon import orient
from shapely.affinity import translate
from atlas_brylowy import poligony, SIATKA_MM
from teselacja_y import ParametryTeselacji, kontur
from podzial_spojny import podziel_siatke


@dataclass(frozen=True)
class Obwod:
    okresy: int
    podzialka: float
    zmiana: float


def dopasuj_obwod(promien, podzialka, maks_zmiana=.1):
    """Okres poziomy Y = sqrt(3)*podziałka; zachowuje także trzy kolory."""
    if (not all(map(isfinite,(promien,podzialka,maks_zmiana))) or min(promien,podzialka)<=0
            or not 0<=maks_zmiana<1):
        raise ValueError('Nieprawidłowe wymiary lub limit dopasowania.')
    q=2*pi*promien/(sqrt(3)*podzialka)
    if not isfinite(q) or q>1000000:
        raise ValueError('Liczba okresów poza zakresem.')
    n=min((max(1,floor(q)),max(1,ceil(q))),key=lambda k:(abs(q/k-1),k))
    p=2*pi*promien/(sqrt(3)*n)
    zmiana=p/podzialka-1
    if abs(zmiana)>maks_zmiana+1e-12:
        raise ValueError('Domknięcie wzoru przekracza limit zmiany podziałki.')
    return Obwod(n,p,zmiana)


def wyciagnij_profil(pol,dol,gora):
    """Triangulacja wymuszona, również dla konturów wklęsłych i z otworami."""
    if not (isfinite(dol) and isfinite(gora) and dol<gora and pol.is_valid
            and pol.geom_type=='Polygon' and not pol.is_empty):
        raise ValueError('Nieprawidłowy profil lub grubość.')
    w=[]; f=[]; mapa={}
    for t in constrained_delaunay_triangles(pol).geoms:
        ids=[]
        for p in list(orient(t,1.).exterior.coords)[:3]:
            if p not in mapa: mapa[p]=len(w); w.append(p)
            ids.append(mapa[p])
        f.append(ids)
    m=trimesh.creation.extrude_triangulation(np.array(w),np.array(f),gora-dol)
    m.apply_translation([0,0,dol])
    if not m.is_volume or not np.isclose(m.volume,pol.area*(gora-dol),rtol=1e-8,atol=1e-8):
        raise ValueError('Nieprawidłowa siatka płaskiego profilu.')
    return m


def walec_y(promien,wysokosc,p=ParametryTeselacji(),*,dol=0.,maks_zmiana=.1,
            odchylka=.02,faza=(0.,0.),limit_komorek=2000,limit_trojkatow=400000):
    """Domknięty wzór Y bez cięcia na szwie obwodu; przycięcie na końcach.

    Każda komórka generowana raz w okresowym układzie. Ułamkowe przesunięcie
    fazy w mm; podziałka dopasowana jednorodnie w UV. Ząb i luz skalują się
    z podziałką, grubość pozostaje stała. Tolerancja to granica strzałki
    łuku na najbardziej zewnętrznej warstwie, nie pełna walidacja kolizji.
    """
    if (len(faza)!=2 or not all(map(isfinite,(wysokosc,dol,odchylka,*faza)))
            or wysokosc<=0 or odchylka<=0 or p.luz<=0
            or type(limit_komorek) is not int or limit_komorek<1
            or type(limit_trojkatow) is not int or limit_trojkatow<1):
        raise ValueError('Nieprawidłowe parametry walca.')
    d=dopasuj_obwod(promien,p.podzialka,maks_zmiana)
    if promien+dol<=1e-6:
        raise ValueError('Warstwa przecina oś walca.')
    skala=d.podzialka/p.podzialka
    q=replace(p,podzialka=d.podzialka,zab=p.zab*skala,luz=p.luz*skala)
    c=2*pi*promien; rmax=promien+dol+q.grubosc
    # Wspólny krok wszystkich komórek, również po obu stronach szwu.
    tol=min(odchylka,q.luz*min(1.,(promien+dol)/promien)/8)
    krok=2*acos(max(-1.,1-min(tol/rmax,1.)))
    if krok<=0: raise ValueError('Tolerancja poniżej rozdzielczości numerycznej.')
    n=max(12,ceil(2*pi/krok))
    if n>10000 or 2*d.okresy>limit_komorek:
        raise ValueError('Przekroczono limit próbkowania lub komórek.')
    faza=(faza[0]%c,faza[1]%(3*q.podzialka))
    wzor=kontur(q); xmin,ymin,xmax,ymax=wzor.bounds
    if xmax-xmin>=c/2:
        raise ValueError('Komórka jest zbyt szeroka względem obwodu.')
    wynik=[]; kandydaci=0; pole=0.; trojkaty=0
    for i in range(2*d.okresy):
        x=i*sqrt(3)/2*q.podzialka+faza[0]
        y0=i*q.podzialka/2+faza[1]
        lo=ceil((-ymax-y0)/q.podzialka); hi=floor((wysokosc-ymin-y0)/q.podzialka)
        kandydaci+=max(0,hi-lo+1)
        if kandydaci>limit_komorek: raise ValueError('Przekroczono limit komórek walca.')
        for j in range(lo,hi+1):
            y=y0+j*q.podzialka
            pol=translate(wzor,x,y).intersection(box(x+xmin-1,0,x+xmax+1,wysokosc))
            for k,czesc in enumerate(poligony(set_precision(pol, SIATKA_MM))):
                m=wyciagnij_profil(czesc,dol,dol+q.grubosc)
                a,b=m.bounds[:,0]; step=c/n
                ciecia=np.arange(floor(a/step)+1,ceil(b/step))*step
                # Zachowawczy limit pamięci przed cięciem pojedynczej siatki.
                if 4*len(m.faces)*(len(ciecia)+1)>4*limit_trojkatow:
                    raise ValueError('Przekroczono limit przewidywanego podziału walca.')
                m=podziel_siatke(m,ciecia,kanoniczne=True)
                trojkaty+=len(m.faces)
                if trojkaty>limit_trojkatow:
                    raise ValueError('Przekroczono limit trójkątów walca.')
                u,v,h=m.vertices.T; t=u/promien; r=promien+h
                m.vertices=np.column_stack((r*np.cos(t),r*np.sin(t),v))
                if not m.is_volume or m.euler_number!=2:
                    raise ValueError('Odwzorowanie walca uszkodziło siatkę.')
                wynik.append((f'Y walec {i},{j}/{k}',(i+2*j)%3,m)); pole+=czesc.area
    if not wynik: raise ValueError('Brak elementów na walcu.')
    return tuple(wynik),d,pole/(c*wysokosc),n
