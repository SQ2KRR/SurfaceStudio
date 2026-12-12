# SPDX-License-Identifier: MIT
"""Gęsta teselacja z trzema zazębiającymi się ramionami, wariant odrębny od splotu."""
from dataclasses import dataclass
from math import cos,sin,pi,sqrt,isfinite
from pathlib import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.affinity import translate
from prototyp_p02 import wyciagnij,zapisz_3mf
from prototyp_p03 import kolizje

@dataclass(frozen=True)
class ParametryTeselacji:
    podzialka: float=10.
    zab: float=1.65
    luz: float=.18
    grubosc: float=1.5
    kolumny: int=5
    wiersze: int=5
    def __post_init__(self):
        if not all(isfinite(x) for x in (self.podzialka,self.zab,self.luz,self.grubosc)) or self.podzialka<=0 or self.grubosc<=0:
            raise ValueError('Nieprawidłowe wymiary.')
        if not (0<self.zab<=.18*self.podzialka and 0<=self.luz<=.05*self.podzialka):
            raise ValueError('Ząb lub luz poza zakresem prototypu.')
        if not (type(self.kolumny) is int and type(self.wiersze) is int and 1<=self.kolumny<=12 and 1<=self.wiersze<=12):
            raise ValueError('Nieprawidłowa liczba elementów.')


def kontur(p):
    """Przeciwległe krawędzie komórki są wzajemnie dopełniającymi się profilami."""
    bok=p.podzialka/sqrt(3); punkty=[]
    for i in range(6):
        kat=pi/6+i*pi/3; n=np.array([cos(kat),sin(kat)]); t=np.array([-n[1],n[0]])
        znak=1 if i%2==0 else -1
        # Wspólny profil pary sąsiadów: przesunięcie środka krawędzi i dwa skosy.
        for u,h in [(-.5,0),(-.38,0),(-.23,1),(.23,1),(.38,0)]:
            punkty.append(p.podzialka/2*n+u*bok*t+znak*h*p.zab*n)
    pol=Polygon(punkty)
    if not pol.is_valid: raise ValueError('Samoprzecinający się kontur.')
    if p.luz: pol=pol.buffer(-p.luz/2,join_style=2)
    if pol.geom_type!='Polygon' or pol.is_empty: raise ValueError('Luz usuwa element.')
    return pol


def kontury(p=ParametryTeselacji()):
    pol=kontur(p); b=p.podzialka*np.array([[sqrt(3)/2,.5],[0.,1.]])
    ob=[]
    for i in range(p.kolumny):
        for j in range(p.wiersze):
            x,y=(np.array([i,j])-np.array([(p.kolumny-1)/2,(p.wiersze-1)/2]))@b
            ob.append((f'Teselacja Y {i+1}-{j+1}',(i+2*j)%3,translate(pol,x,y)))
    return ob


def plat_gesty(p=ParametryTeselacji(),promien=None,kat=pi/2,poczatek=-7.):
    if promien is not None and promien<=p.grubosc/2: raise ValueError('Za mały promień.')
    ob=[]
    for nazwa,k,pol in kontury(p):
        # P02 dzieli kontur na pasy w strefie gięcia przed utworzeniem siatki.
        m=wyciagnij(translate(pol,-poczatek,0),p.grubosc,promien,kat)
        m.apply_translation([poczatek,0,0]); ob.append((nazwa,k,m))
    return ob


if __name__=='__main__':
    for nazwa,ob in [('Y_gesta_plaska',plat_gesty()),('Y_gesta_90',plat_gesty(promien=9.))]:
        assert all(m.is_volume for _,_,m in ob),nazwa
        pary,liczba=kolizje(ob); assert not pary,pary
        katalog=Path(__file__).parent
        zapisz_3mf(katalog/f'{nazwa}.3mf',ob)
        for k in range(3): trimesh.util.concatenate([m for _,i,m in ob if i==k]).export(katalog/f'{nazwa}_{k+1}.stl')
        print(nazwa,len(ob),sum(len(m.faces) for _,_,m in ob),liczba,len(pary))
