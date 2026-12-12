# SPDX-License-Identifier: MIT
"""Gęsty wierzch Y, połączony od spodu w trzy niezależne bryły.

Mostki zmieniają kolejność wysokości między strefami skrzyżowań.
Przy potrójnym skrzyżowaniu obowiązuje porządek lokalny, nie cykl. Wymiary w mm.
"""
from itertools import combinations, permutations
from math import isfinite, sqrt, pi
import numpy as np
from shapely import set_precision, constrained_delaunay_triangles
from shapely.geometry import box, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from teselacja_y import ParametryTeselacji, kontury
from podloze import Budowniczy
from giecie_wielokrotne import Profil, Zgiecie
from podzial_spojny import podziel_siatke

SIATKA=1e-8


def ksztalt(pol):
    p=set_precision(pol,SIATKA)
    if p.geom_type!='Polygon' or not p.is_valid or p.is_empty:
        raise ValueError('Niespójny profil gęstej sieci Y.')
    return orient(p,1.)


def poziom(b,pol,z,gora):
    if not pol.is_empty:
        for p in ([pol] if pol.geom_type=='Polygon' else pol.geoms):
            b.poziom(p,z,gora)


def sciany(b,pol,dol,gora):
    for r in (pol.exterior,*pol.interiors): b.boki(r,dol,gora)


def poligony(pol):
    if pol.is_empty: return []
    if pol.geom_type=='Polygon': return [pol]
    return [p for g in pol.geoms for p in poligony(g)] if hasattr(pol,'geoms') else []


def strefy_przeplotu(plany,luz):
    # Rozszerzenie stref zawiera wszystkie pary rzutów oddalone o mniej niż luz.
    # Dodatkowy 1% kompensuje wielokątową aproksymację koła w buffer().
    szer=luz*1.01
    z=set_precision(unary_union([a.buffer(szer/2).intersection(b.buffer(szer/2))
                                for a,b in combinations(plany,2)]).buffer(szer,join_style=2),SIATKA)
    return sorted(poligony(z),key=lambda p:(round(p.centroid.x,7),round(p.centroid.y,7)))


def mostki_siatka(grupa,profil,strefy,rangi,k,grubosc,luz):
    """Wspólna siatka góry i dołu mostków, z otworami na integralne słupki."""
    otwory=unary_union([s for _,s,_ in grupa]); domena=set_precision(profil.difference(otwory),SIATKA)
    bazowa=-luz-(grubosc+luz); h={}; troj=[]; brzegi={}
    def klucz(p): return tuple(round(float(x),9) for x in p)
    def trianguluj(pol,z=None):
        for p in poligony(pol):
            for t in constrained_delaunay_triangles(p).geoms:
                q=tuple(klucz(x) for x in orient(t,1).exterior.coords[:3]); troj.append(q)
                if z is not None:
                    for x in q:
                        if x in h and h[x]!=z: raise ValueError('Niejednoznaczna wysokość skrzyżowania.')
                        h[x]=z
    for i,strefa in enumerate(strefy):
        q=set_precision(domena.intersection(strefa),SIATKA)
        trianguluj(q,-luz-rangi[i][k]*(grubosc+luz))
    reszta=set_precision(domena.difference(unary_union(strefy)),SIATKA)
    trianguluj(reszta)
    b=Budowniczy()
    def xyz(p,dz=0.): return (*p,h.get(p,bazowa)+dz)
    for t in troj:
        b.trojkat(*(xyz(p) for p in t)); b.trojkat(*(xyz(p,-grubosc) for p in reversed(t)))
        for x,y in zip(t,t[1:]+t[:1]):
            kl=tuple(sorted((x,y)))
            if kl in brzegi:
                if brzegi[kl]!=(y,x): raise ValueError('Niezgodne szwy mostków Y.')
                brzegi[kl]=None
            else: brzegi[kl]=(x,y)
    otw=[]
    for pol,s,_ in grupa:
        if any(z.distance(s)<SIATKA*10 for z in strefy): raise ValueError('Strefa przeplotu dotyka słupka.')
        q=tuple(klucz(x) for x in s.exterior.coords[:-1])
        otw.extend(tuple(sorted((x,y))) for x,y in zip(q,q[1:]+q[:1]))
        b.poziom(s,bazowa-grubosc,False); sciany(b,s,bazowa,0.)
        poziom(b,pol.difference(s),0.,False); b.poziom(pol,grubosc,True)
        sciany(b,pol,0.,grubosc)
    for kl,para in brzegi.items():
        if para is None or kl in otw: continue
        x,y=para
        b.trojkat(xyz(x,-grubosc),xyz(y,-grubosc),xyz(y))
        b.trojkat(xyz(x,-grubosc),xyz(y),xyz(x))
    ocz=profil.area*grubosc+sum(s.area*(-bazowa)+pol.area*grubosc for pol,s,_ in grupa)
    m=b.wynik(); blad=abs(m.volume-ocz)
    if not np.isclose(m.volume,ocz,rtol=1e-7,atol=1e-8): raise ValueError('Niezgodna objętość gęstej sieci Y.')
    return m,float(blad)


def zegnij(ob,giecie,podzialka,limit):
    r,kat,kat2,od=giecie
    if (not all(map(isfinite,giecie)) or r<.5*podzialka or not 0<abs(kat)<=pi/2
            or abs(kat2)>pi/2 or od<0 or (kat2==0 and od!=0)):
        raise ValueError('Nieprawidłowe gięcie gęstej sieci Y.')
    lo=min(m.bounds[0,0] for _,_,m in ob); hi=max(m.bounds[1,0] for _,_,m in ob)
    dl=r*(abs(kat)+abs(kat2))+od
    if dl>hi-lo: raise ValueError('Łuki nie mieszczą się na gęstej sieci Y.')
    z=[Zgiecie((lo+hi-dl)/2,r,kat)]
    if kat2: z.append(Zgiecie(z[0].koniec+od,r,kat2))
    profil=Profil(z); ciecia=profil.ciecia(.025,max(abs(m.vertices[:,2]).max() for _,_,m in ob))
    wynik=[]; n=0
    for nazwa,k,m in ob:
        a,b=m.bounds[:,0]; lokalne=ciecia[(ciecia>a+1e-10)&(ciecia<b-1e-10)]
        if len(m.faces)*(len(lokalne)+1)>limit: raise ValueError('Przekroczono przewidywany limit podziału.')
        euler=m.euler_number; m=podziel_siatke(m,lokalne,kanoniczne=True); n+=len(m.faces)
        if n>limit: raise ValueError('Przekroczono limit trójkątów gięcia.')
        m.vertices=profil.mapuj(m.vertices)
        if not m.is_volume or len(m.split(only_watertight=False))!=1 or m.euler_number!=euler:
            raise ValueError('Gięcie zmieniło topologię gęstej sieci Y.')
        wynik.append((nazwa,k,m))
    return wynik,[{'promien_mm':a.promien,'kat_rad':a.kat,'poczatek_mm':a.poczatek} for a in z]


def gesty_ciagly_y(kolumny=4,wiersze=4,podzialka=10.,zab=1.65,luz=.25,
                   grubosc=.8,mostek=1.,limit=400000,*,giecie=None):
    """Kafelki Y z integralnymi słupkami i siatką mostków pod spodem.

    Każdy materiał jest jedną szczelną bryłą, nie zbiorem dotykających się
    siatek. Odstępy w płaszczyźnie i na strefach skrzyżowań są sprawdzane
    w rozwinięciu, nie po gięciu. Bez podpór druku.
    """
    if (any(type(n) is not int or not 2<=n<=8 for n in (kolumny,wiersze))
            or not all(isfinite(x) and x>0 for x in (podzialka,zab,luz,grubosc,mostek))
            or not .03*podzialka<=mostek<=.18*podzialka
            or type(limit) is not int or not 1<=limit<=400000):
        raise ValueError('Nieprawidłowe parametry gęstej sieci Y.')
    p=ParametryTeselacji(podzialka,zab,luz,grubosc,kolumny,wiersze)
    grupy=[[] for _ in range(3)]
    for _,k,pol in kontury(p):
        pol=ksztalt(pol); x,y=pol.centroid.coords[0]; a=mostek*.28
        slup=ksztalt(box(x-a,y-a,x+a,y+a))
        if not pol.contains(slup) or pol.boundary.distance(slup)<luz:
            raise ValueError('Za mało miejsca na słupek Y.')
        grupy[k].append((pol,slup,np.array([x,y])))
    plany=[]; liczby=[]
    for grupa in grupy:
        if not grupa: raise ValueError('Brak materiału Y.')
        odcinki=[]; pary=[]
        for i,j in combinations(range(len(grupa)),2):
            a,b=grupa[i][2],grupa[j][2]
            if np.linalg.norm(a-b)<=sqrt(3)*podzialka+SIATKA*10:
                odcinki.append(LineString([a,b]).buffer(mostek/2,cap_style=2,join_style=2)); pary.append((i,j))
        # Stopka otacza słupek, dzięki czemu otwór w górze mostka ma pełny obwód.
        profil=ksztalt(unary_union([s.buffer(mostek*.24,join_style=2) for _,s,_ in grupa]+odcinki))
        plany.append(profil); liczby.append(len(pary))
    for k,j in combinations(range(3),2):
        for a,s,_ in grupy[k]:
            for b,t,_ in grupy[j]:
                if a.distance(b)<luz-1e-7 or s.distance(t)<luz-1e-7:
                    raise ValueError('Za mały odstęp kafelków lub słupków Y.')
            if s.distance(plany[j])<luz-1e-7:
                raise ValueError('Słupek przecina obcy mostek Y.')
        for _,s,_ in grupy[j]:
            if s.distance(plany[k])<luz-1e-7:
                raise ValueError('Słupek przecina obcy mostek Y.')
    strefy=strefy_przeplotu(plany,luz)
    suma_stref=unary_union(strefy)
    # Poza strefą mostki mogą zmieniać wysokość. Ich rzuty muszą być
    # rozdzielone o pełen luz; różne strefy również nie mogą się zbliżać.
    for a,b in combinations(range(3),2):
        for p,q in ((plany[a],plany[b]),(plany[b],plany[a])):
            reszta=p.difference(suma_stref)
            if not reszta.is_empty and reszta.distance(q)<luz-1e-7:
                raise ValueError('Za mały odstęp poza strefą przeplotu.')
    if any(a.distance(b)<luz-1e-7 for a,b in combinations(strefy,2)):
        raise ValueError('Strefy przeplotu są zbyt blisko siebie.')
    porzadki={f'{a}-{b}':[0,0] for a,b in combinations(range(3),2)}; rangi=[]
    for i,z in enumerate(strefy):
        pary=[(a,b) for a,b in combinations(range(3),2)
              if z.intersection(plany[a]).intersection(plany[b]).area>SIATKA**2]
        # Najpierw uzupełnij brakujące kierunki nad/pod, potem wyrównaj
        # liczbę skrzyżowań. Każda lokalna permutacja ma porządek liniowy.
        def koszt(r):
            lic=[porzadki[f'{a}-{b}'][int(r[a]>r[b])] for a,b in pary]
            return (sum(x!=0 for x in lic),sum(lic),sum(r[k]!=(k-i)%3 for k in range(3)),r)
        rank=min(permutations(range(3)),key=koszt); rangi.append(rank)
        for a,b in pary: porzadki[f'{a}-{b}'][int(rank[a]>rank[b])]+=1
    ob=[]; suma=0; blad_obj=0.
    for k,(grupa,profil) in enumerate(zip(grupy,plany)):
        m,blad=mostki_siatka(grupa,profil,strefy,rangi,k,grubosc,luz)
        blad_obj=max(blad_obj,blad); suma+=len(m.faces)
        if suma>limit: raise ValueError('Przekroczono limit trójkątów gęstej sieci Y.')
        ob.append((f'Gęsta sieć Y {k+1}',k,m))
    rzut=unary_union([pol for g in grupy for pol,_,_ in g])
    raport={'kafelki':kolumny*wiersze,'kafelki_na_kolor':[len(g) for g in grupy],
            'mostki_na_kolor':liczby,'pokrycie_wierzchu':rzut.area/rzut.convex_hull.area,
            'luz_mm':luz,'maks_blad_objetosci_mm3':blad_obj,
            'topologia':'przeplatane_mostki','strefy_przeplotu':len(strefy),'porzadki_par':porzadki,
            'obustronny_przeplot':all(min(x)>0 for x in porzadki.values()),'zgiecia':[]}
    if giecie is not None:
        ob,raport['zgiecia']=zegnij(ob,giecie,podzialka,limit)
        raport['tolerancja_strzalki_mm']=.025
    return tuple(ob),raport
