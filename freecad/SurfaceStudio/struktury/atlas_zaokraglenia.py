# SPDX-License-Identifier: MIT
"""P08f: okresowa warstwa na walcu zakończonym łukiem tworzącej (mm)."""
from dataclasses import dataclass, replace
from math import pi, sqrt, sin, cos, isfinite, ceil, floor
import numpy as np
from shapely import set_precision
from shapely.geometry import box
from shapely.affinity import translate
from atlas_brylowy import poligony, SIATKA_MM
from atlas_walca import dopasuj_obwod, wyciagnij_profil
from teselacja_y import ParametryTeselacji, kontur
from podzial_spojny import podziel_siatke


@dataclass(frozen=True)
class ProfilObrotowy:
    promien: float
    prosty: float
    zaokraglenie: float
    kat: float = pi/4

    def __post_init__(self):
        if (not all(map(isfinite,(self.promien,self.prosty,self.zaokraglenie,self.kat)))
                or min(self.promien,self.zaokraglenie)<=0 or self.prosty<0
                or not 0<self.kat<=pi/2 or self.r_min<=0):
            raise ValueError('Nieprawidłowy profil obrotowy.')

    @property
    def dlugosc(self):
        return self.prosty+self.zaokraglenie*self.kat

    @property
    def r_min(self):
        return self.promien-self.zaokraglenie*(1-cos(self.kat))

    def mapuj(self, uvh):
        """U: długość obwodowa na walcu, V: długość tworzącej, H: odsunięcie normalne."""
        w=np.asarray(uvh,dtype=float)
        if w.ndim!=2 or w.shape[1]!=3 or not np.isfinite(w).all():
            raise ValueError('Nieprawidłowe współrzędne UVH.')
        u,v,h=w.T
        if np.any(v< -1e-8) or np.any(v>self.dlugosc+1e-8):
            raise ValueError('Punkt poza tworzącą.')
        t=np.maximum(v-self.prosty,0)/self.zaokraglenie
        r=self.promien-self.zaokraglenie*(1-np.cos(t))+h*np.cos(t)
        z=np.minimum(v,self.prosty)+(self.zaokraglenie+h)*np.sin(t)
        if np.any(r<=0) or np.any(h<=-self.zaokraglenie):
            raise ValueError('Warstwa poza zakresem regularnego odwzorowania.')
        return np.column_stack((r*np.cos(u/self.promien),r*np.sin(u/self.promien),z))

    def skale(self,dol,gora,skala=1.):
        if (not all(map(isfinite,(dol,gora,skala))) or dol>=gora or skala<=0
                or dol<=-self.zaokraglenie or self.r_min+min(0.,dol)<=0):
            raise ValueError('Nieprawidłowa głębokość warstwy.')
        # Konserwatywne granice dwóch wartości osobliwych mapy stycznej.
        a=(self.r_min+min(0.,dol))/self.promien
        b=(self.promien+max(0.,gora))/self.promien
        return skala*min(a,1.,1+dol/self.zaokraglenie), skala*max(b,1.,1+gora/self.zaokraglenie)


def blad_interpolacji(profil,w,faces):
    """Górna granica błędu liniowej interpolacji, z zakresów UVH trójkąta.

    Mieszane pochodne ograniczono przez normy wektorów. Współczynnik 1/8
    dla wariancji i 1/4 dla kowariancji (nierówność Popoviciu).
    """
    t=w[faces]; du,dv,dh=np.ptp(t,axis=1).T
    R=profil.promien; a=profil.zaokraglenie
    h=np.max(np.abs(t[:,:,2]),axis=1); r=R+h
    b=1+h/a
    # Krzywizna tworzącej poza odcinkiem prostym; norma Hessianu
    # ograniczona również na styku o ciągłej pierwszej pochodnej po UV
    # (dla h != 0 dzielimy dokładnie na granicy łuku).
    return float(np.max(r/R**2*du**2/8+b/a*dv**2/8+
                        b/R*du*dv/4+du*dh/(4*R)+dv*dh/(4*a)))


def wzor_zaokraglony(profil,p=ParametryTeselacji(),*,dol=0.,maks_zmiana=.1,
                     maks_odksztalcenie=.25,odchylka=.04,limit_trojkatow=400000,
                     limit_komorek=2000):
    if (not all(map(isfinite,(dol,maks_odksztalcenie,odchylka))) or not 0<=maks_odksztalcenie<1
            or odchylka<=0 or p.luz<=0 or type(limit_komorek) is not int or limit_komorek<1
            or type(limit_trojkatow) is not int or limit_trojkatow<1):
        raise ValueError('Nieprawidłowe parametry wzoru.')
    R=profil.promien; L=profil.dlugosc; C=2*pi*R
    d=dopasuj_obwod(R,p.podzialka,maks_zmiana); k=d.podzialka/p.podzialka
    skale=profil.skale(dol,dol+p.grubosc,k)
    if max(abs(x-1) for x in skale)>maks_odksztalcenie:
        raise ValueError('Odkształcenie przekracza limit.')
    q=replace(p,podzialka=d.podzialka,zab=p.zab*k,luz=p.luz*k)
    wzor=kontur(q); xmin,ymin,xmax,ymax=wzor.bounds
    if xmax-xmin>=C/2 or 2*d.okresy>limit_komorek:
        raise ValueError('Przekroczono limit komórek lub szerokości.')
    tol=min(odchylka,p.luz*skale[0]/8)
    # Dobieramy krok z pełnego oszacowania, nie tylko strzałki łuku.
    a=profil.zaokraglenie; h=max(abs(dol),abs(dol+p.grubosc)); b=1+h/a
    A=(R+h)/R**2/8+b/a/8+b/R/4
    B=p.grubosc*(1/R+1/a)/4
    krok=2*tol/(B+sqrt(B*B+4*A*tol))
    nu=max(12,ceil(C/krok)); nv=max(1,ceil(L/krok))
    if max(nu,nv)>10000: raise ValueError('Przekroczono limit próbkowania.')
    dv=L/nv; du=C/nu
    wynik=[]; kandydaci=trojkaty=0; blad=pole=0.
    # Obrót o 90° zachowuje orientację siatki przy cięciu wzdłuż V.
    rot=np.array([[0.,-1.,0.],[1.,0.,0.],[0.,0.,1.]])
    for i in range(2*d.okresy):
        x=i*sqrt(3)/2*q.podzialka; y=i*q.podzialka/2
        lo=ceil((-ymax-y)/q.podzialka); hi=floor((L-ymin-y)/q.podzialka)
        kandydaci+=max(0,hi-lo+1)
        if kandydaci>limit_komorek: raise ValueError('Przekroczono limit komórek.')
        for j in range(lo,hi+1):
            pol=translate(wzor,x,y+j*q.podzialka).intersection(box(x+xmin-1,0,x+xmax+1,L))
            for nr,czesc in enumerate(poligony(set_precision(pol,SIATKA_MM))):
                m=wyciagnij_profil(czesc,dol,dol+q.grubosc)
                for os,step in ((0,du),(1,dv)):
                    if os: m.vertices=m.vertices@rot
                    l,r=m.bounds[:,0]; ciecia=np.arange(floor(l/step)+1,ceil(r/step))*step
                    if os and l<profil.prosty<r: ciecia=np.append(ciecia,profil.prosty)
                    if len(m.faces)*(len(ciecia)+1)>limit_trojkatow:
                        raise ValueError('Przekroczono limit przewidywanego podziału.')
                    m=podziel_siatke(m,ciecia,kanoniczne=True)
                    if os: m.vertices=m.vertices@rot.T
                blad=max(blad,blad_interpolacji(profil,m.vertices,m.faces))
                trojkaty+=len(m.faces)
                if trojkaty>limit_trojkatow or blad>tol+1e-8:
                    raise ValueError('Przekroczono limit siatki lub dokładności.')
                m.vertices=profil.mapuj(m.vertices)
                if not m.is_volume or m.euler_number!=2:
                    raise ValueError('Odwzorowanie uszkodziło siatkę.')
                wynik.append((f'Y profil {i},{j}/{nr}',(i+2*j)%3,m)); pole+=czesc.area
    if not wynik: raise ValueError('Brak elementów.')
    return tuple(wynik), {'okresy':d.okresy,'podzialka_mm':d.podzialka,'skale':skale,
                         'granica_bledu_mm':blad,'pokrycie_uv':pole/(C*L),'trojkaty':trojkaty}
