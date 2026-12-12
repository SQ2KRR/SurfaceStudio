# SPDX-License-Identifier: MIT
"""Wkładki kolorowe w kieszeniach podłoża, jednostki mm.

Podział materiałów bez nakładających się objętości w rozwinięciu.
Kontakt dna kieszeni z wkładką jest zamierzony.
"""
from dataclasses import dataclass
from math import isfinite
import numpy as np
import trimesh
from shapely import constrained_delaunay_triangles
from shapely.geometry import box, Polygon, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from teselacja_y import ParametryTeselacji, kontury
from giecie_wielokrotne import podziel_siatke

@dataclass(frozen=True)
class ParametryPodloza:
    grubosc: float = 2.4
    glebokosc: float = .8
    wystawanie: float = .5
    luz_kieszeni: float = 0.
    margines: float = 2.
    min_mostek: float = .1
    def __post_init__(self):
        if not all(isfinite(x) for x in vars(self).values()):
            raise ValueError('Wymiary muszą być skończone.')
        if not (0 < self.glebokosc < self.grubosc and self.wystawanie >= 0 and self.luz_kieszeni >= 0 and self.margines > self.luz_kieszeni and self.min_mostek >= 0):
            raise ValueError('Nieprawidłowe wymiary podłoża lub kieszeni.')

class Budowniczy:
    def __init__(self):
        self.w=[]; self.f=[]; self.indeks={}
    def numer(self,p):
        k=tuple(round(float(x),9) for x in p)
        if k not in self.indeks: self.indeks[k]=len(self.w); self.w.append(k)
        return self.indeks[k]
    def trojkat(self,a,b,c):
        self.f.append(tuple(self.numer(p) for p in (a,b,c)))
    def poziom(self,pol,z,gora):
        for p in constrained_delaunay_triangles(orient(pol,1)).geoms:
            t=list(orient(p,sign=1 if gora else -1).exterior.coords)[:3]
            self.trojkat(*[(*xy,z) for xy in t])
    def boki(self,pierscien,dol,gora):
        # Kontur CCW oznacza materiał po lewej stronie. Ściana ma normalną w prawo.
        for a,b in zip(pierscien.coords, list(pierscien.coords)[1:]):
            # Ta sama przekątna dla przeciwnie zorientowanych powierzchni styku.
            if a<b:
                self.trojkat((*a,dol),(*b,dol),(*b,gora))
                self.trojkat((*a,dol),(*b,gora),(*a,gora))
            else:
                self.trojkat((*a,dol),(*b,dol),(*a,gora))
                self.trojkat((*b,dol),(*b,gora),(*a,gora))
    def wynik(self):
        m=trimesh.Trimesh(self.w,self.f,process=False)
        if not m.is_volume or len(m.split(only_watertight=False))!=1:
            raise ValueError('Nie udało się utworzyć jednej szczelnej bryły.')
        return m

def wyciagniecie(pol,dol,gora):
    b=Budowniczy(); pol=orient(pol,1)
    b.poziom(pol,dol,False); b.poziom(pol,gora,True)
    poziomy=[dol,0.,gora] if dol<0<gora else [dol,gora]
    for a,c in zip(poziomy,poziomy[1:]):
        b.boki(pol.exterior,a,c)
        for r in pol.interiors: b.boki(r,a,c)
    return b.wynik()

def przygotuj(kontury_elementow,p=ParametryPodloza()):
    """Zwraca siatki, obrys i kieszenie; podłoże ma indeks materiału 3."""
    if not kontury_elementow: raise ValueError('Brak elementów.')
    kieszenie=[]
    for n,k,pol in kontury_elementow:
        if not isinstance(pol,Polygon) or not pol.is_valid or pol.is_empty or pol.interiors:
            raise ValueError('Wymagany prosty kontur elementu bez otworów.')
        if type(k) is not int or not 0<=k<3: raise ValueError('Nieprawidłowy indeks koloru.')
        q=pol.buffer(p.luz_kieszeni,join_style=2) if p.luz_kieszeni else pol
        if not isinstance(q,Polygon) or q.interiors: raise ValueError('Nieprawidłowa kieszeń.')
        for r in kieszenie:
            if q.intersects(r) or q.distance(r)<p.min_mostek-1e-8:
                raise ValueError('Kieszenie kolidują lub mostek jest za cienki.')
        kieszenie.append(q)
    suma=unary_union(kieszenie)
    x0,y0,x1,y1=suma.bounds
    obrys=box(x0-p.margines,y0-p.margines,x1+p.margines,y1+p.margines)
    gora=obrys.difference(suma)
    if gora.geom_type!='Polygon': raise ValueError('Podłoże jest rozdzielone.')
    b=Budowniczy(); gora=orient(gora,1)
    b.poziom(obrys,-p.grubosc,False); b.poziom(gora,0,True)
    b.boki(gora.exterior,-p.grubosc,0)
    for r in gora.interiors:
        b.boki(r,-p.glebokosc,0)
        b.poziom(Polygon(r),-p.glebokosc,True)
    pod=b.wynik()
    ob=[('Podłoże',3,pod)]+[(n,k,wyciagniecie(pol,-p.glebokosc,p.wystawanie)) for n,k,pol in kontury_elementow]
    return ob,obrys,kieszenie

def panel(t=ParametryTeselacji(),p=ParametryPodloza()):
    return przygotuj(kontury(t),p)

def zegnij_zespol(ob,profil,odchylka=.025):
    """Wspólne płaszczyzny cięcia, identyczna triangulacja powierzchni styku.

    Każda powierzchnia styku w generatorach paneli P05 ma już identyczne
    trójkąty po obu stronach. Dodatkowe cięcia w każdym wierzchołku całego
    modelu nie są potrzebne. Warunek zgodności styków sprawdzamy jawnie.
    """
    if not ob:
        raise ValueError('Brak elementów do zagięcia.')
    h=max(abs(m.vertices[:,2]).max() for _,_,m in ob)
    ciecia=profil.ciecia(odchylka,h)
    plaskie=[(n,k,podziel_siatke(m,ciecia,kanoniczne=True)) for n,k,m in ob]
    wynik=[]
    for n,k,m in plaskie:
        z=m.copy(); z.vertices=profil.mapuj(m.vertices)
        if not z.is_volume: raise ValueError('Gięcie uszkodziło bryłę.')
        wynik.append((n,k,z))
    # Wspólny interfejs podłoża i wkładek musi przejść mapowanie bez
    # utraty żadnego trójkąta. To kontrola styków, nie test kolizji objętości.
    for i in range(1,len(ob)):
        styk=wspolne_trojkaty(ob[0][2],ob[i][2])
        if not styk:
            continue
        przed=wspolne_trojkaty(plaskie[0][2],plaskie[i][2])
        pole0=sum(ob[i][2].area_faces[j] for _,j in styk)
        pole1=sum(plaskie[i][2].area_faces[j] for _,j in przed)
        if not np.isclose(pole0,pole1,rtol=1e-7,atol=1e-8):
            raise ValueError('Podział zmienił powierzchnię styku.')
        po=wspolne_trojkaty(wynik[0][2],wynik[i][2])
        if len(po)!=len(przed):
            raise ValueError('Gięcie rozdzieliło powierzchnię styku.')
    return wynik,ciecia


def panel_przeplatany(p=None,grubosc=2.4,odstep=.35,margines=2.):
    """P03 na wspólnej płycie z integralnymi podporami pod rdzeniami Y.

    Podpory wykorzystują ten sam obrys i wachlarz trójkątów co płaski
    spód rdzenia. Ramiona zachowują geometrię P03 bez wypełnienia przeplotu.
    """
    from prototyp_p03 import ParametryY,plat
    p=ParametryY() if p is None else p
    if not all(isfinite(x) and x>0 for x in (grubosc,odstep,margines)):
        raise ValueError('Nieprawidłowe wymiary podparcia.')
    ob=plat(p); rdzenie=[]; styk=-p.grubosc/2
    # Budowniczy używa siatki 1e-9 mm. Rdzeń i podpora muszą otrzymać
    # dokładnie te same współrzędne jeszcze przed tworzeniem powierzchni.
    for _,_,m in ob:
        m.vertices=np.array([[round(float(x),9) for x in v] for v in m.vertices])
        if not m.is_volume: raise ValueError('Kwantyzacja uszkodziła rdzeń Y.')
    for n,k,m in ob:
        liczba=len(m.vertices)//2
        w=m.vertices[liczba:liczba+7]
        if len(w)!=7 or not np.allclose(w[:,2],styk): raise ValueError('Niezgodny rdzeń P03.')
        pol=orient(Polygon(w[:6,:2]),1)
        if not pol.is_valid or not pol.contains(Point(w[6,:2])): raise ValueError('Nieprawidłowy rdzeń.')
        rdzenie.append((pol,w[6,:2]))
    # Żaden obcy element nie może zachodzić w rzucie na podporę.
    for i,(_,_,m) in enumerate(ob):
        rzuty=[Polygon(t[:,:2]) for t in m.triangles]
        rzut=unary_union([q for q in rzuty if q.area>1e-10])
        if any(rzut.intersection(q).area>1e-8 for j,(q,_) in enumerate(rdzenie) if i!=j):
            raise ValueError('Ramię zachodzi na podporę sąsiedniego elementu.')
    dolny_poziom=min(m.bounds[0,2] for _,_,m in ob)-odstep
    x0,y0=np.min([m.bounds[0,:2] for _,_,m in ob],axis=0)
    x1,y1=np.max([m.bounds[1,:2] for _,_,m in ob],axis=0)
    obrys=box(x0-margines,y0-margines,x1+margines,y1+margines)
    poziom=orient(obrys.difference(unary_union([r for r,_ in rdzenie])),1)
    if poziom.geom_type!='Polygon' or len(poziom.interiors)!=len(rdzenie): raise ValueError('Podpory kolidują.')
    b=Budowniczy(); b.poziom(obrys,dolny_poziom-grubosc,False); b.poziom(poziom,dolny_poziom,True)
    b.boki(poziom.exterior,dolny_poziom-grubosc,dolny_poziom)
    for r,srodek in rdzenie:
        b.boki(r.exterior,dolny_poziom,styk)
        for a,c in zip(r.exterior.coords,list(r.exterior.coords)[1:]):
            b.trojkat((*srodek,styk),(*a,styk),(*c,styk))
    return [('Podłoże z podporami',3,b.wynik())]+ob,obrys,rdzenie


def wspolne_trojkaty(a,b,cyfry=7):
    """Indeksy identycznych powierzchni o przeciwnych normalnych.

    Tolerancja porównania przez zaokrąglenie współrzędnych, mm.
    Nie zastępuje testu nakładania objętości.
    """
    def klucz(t): return tuple(sorted(map(tuple,np.round(t,cyfry))))
    indeks={klucz(t):i for i,t in enumerate(a.triangles)}
    wynik=[]
    for j,t in enumerate(b.triangles):
        i=indeks.get(klucz(t))
        if i is not None and np.dot(a.face_normals[i],b.face_normals[j]) < -1+1e-6:
            wynik.append((i,j))
    return wynik
