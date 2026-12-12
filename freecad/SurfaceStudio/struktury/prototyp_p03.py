# SPDX-License-Identifier: MIT
"""Przeplatane elementy Y, prototyp bez integracji z FreeCAD. Jednostki: mm."""
from dataclasses import dataclass
from math import cos, sin, pi, sqrt, isfinite
from pathlib import Path
from itertools import combinations
import numpy as np
import trimesh
from scipy.spatial import cKDTree
from prototyp_p02 import zegnij, zapisz_3mf

@dataclass(frozen=True)
class ParametryY:
    podzialka: float = 10.
    szerokosc: float = 1.6
    grubosc: float = .9
    wysokosc: float = .85
    kolumny: int = 4
    wiersze: int = 4
    krok: float = .28
    def __post_init__(self):
        if not all(isfinite(x) and x>0 for x in (self.podzialka,self.szerokosc,self.grubosc,self.wysokosc,self.krok)):
            raise ValueError('Wymiary muszą być dodatnie i skończone.')
        if not (type(self.kolumny) is int and type(self.wiersze) is int and 1<=self.kolumny<=12 and 1<=self.wiersze<=12):
            raise ValueError('Zakres prototypu: od 1 do 12 elementów w każdej osi.')
        # Ograniczony, jawny zakres konstrukcji; parametry nie gwarantują braku kolizji.
        if not (.08<=self.szerokosc/self.podzialka<=.16 and .04<=self.grubosc/self.podzialka<=.090000001 and .084999999<=self.wysokosc/self.podzialka<=.12 and .01<=self.krok/self.podzialka<=.035):
            raise ValueError('Proporcje poza zakresem eksperymentalnym P03.')

    @property
    def kierunki(self):
        a=pi/15+np.arange(3)*2*pi/3
        return np.column_stack((np.cos(a),np.sin(a)))

    @property
    def baza(self):
        return self.podzialka*np.array([[sqrt(3)/2,.5],[0.,1.]])

    @property
    def skrzyzowania(self):
        u=self.kierunki; b=self.baza
        s,_=np.linalg.solve(np.column_stack((u[0],-u[1])),b[0]-b[1])
        t,_=np.linalg.solve(np.column_stack((u[0],-u[2])),b[0])
        return float(s),float(t)


def wysokosc_ramienia(s,p):
    a,b=p.skrzyzowania
    # Płaskie strefy wokół rzeczywistych punktów przecięcia osi.
    margines=p.szerokosc*sqrt(3)/2+.05*p.podzialka
    # Dla dwóch przecinających się pasów o kącie 120° pełen zakres osi
    # wspólnego rzutu wynosi +/- szerokość*sqrt(3)/2.
    start=p.szerokosc*sqrt(3)/2
    wezly=[start,a-margines,a+margines,b-margines,b+margines,.98*p.podzialka]
    h=[0.,-p.wysokosc,-p.wysokosc,p.wysokosc,p.wysokosc,p.wysokosc]
    if np.any(np.diff(wezly)<=0): raise ValueError('Brak miejsca na strefy przeplotu.')
    i=np.clip(np.searchsorted(wezly,s,side='right')-1,0,len(wezly)-2)
    t=np.clip((s-wezly[i])/(wezly[i+1]-wezly[i]),0,1)
    return h[i]+(h[i+1]-h[i])*t*t*(3-2*t)


def element(p):
    """Jedna szczelna bryła Y: wspólny rdzeń, trzy ramiona, bez nakładanych brył."""
    w=p.szerokosc; a=w*sqrt(3)/2; u=p.kierunki
    kat=pi/15-pi/6+np.arange(6)*pi/3
    xy=np.column_stack((np.cos(kat),np.sin(kat)))*w
    punkty=[(*v,0.) for v in xy]+[(0.,0.,0.)]
    troj=[(6,i,(i+1)%6) for i in range(6)]
    dl=.98*p.podzialka
    # Węzły profilu wysokości muszą wystąpić dokładnie w siatce.
    c,d=p.skrzyzowania; m=w*sqrt(3)/2+.05*p.podzialka
    ss=np.unique(np.r_[np.linspace(a,dl,max(2,int(np.ceil((dl-a)/p.krok))+1)),c-m,c+m,d-m,d+m,dl-w/2])
    for i,k in enumerate(u):
        n=np.array([-k[1],k[0]]); lo,hi=2*i,2*i+1
        for s in ss[1:-1]:
            # Zaokrąglenie końca ramienia w rzucie, bez zerowego przekroju.
            pol=w/2 if s<=dl-w/2 else sqrt(max(0.,(w/2)**2-(s-(dl-w/2))**2))
            z=wysokosc_ramienia(s,p)
            l=len(punkty); r=l+1
            punkty.extend([(*(s*k-pol*n),z),(*(s*k+pol*n),z)])
            troj.extend([(lo,l,r),(lo,r,hi)]); lo,hi=l,r
        tip=len(punkty); punkty.append((*(dl*k),wysokosc_ramienia(dl,p)))
        troj.append((lo,tip,hi))
    mid=np.array(punkty); n=len(mid)
    wierz=np.vstack((mid+[0,0,p.grubosc/2],mid-[0,0,p.grubosc/2]))
    sciany=list(troj)+[(c+n,b+n,a+n) for a,b,c in troj]
    brzegi={}
    for a,b,c in troj:
        for x,y in [(a,b),(b,c),(c,a)]:
            klucz=tuple(sorted((x,y)))
            if klucz in brzegi: brzegi[klucz]=None
            else: brzegi[klucz]=(x,y)
    for para in brzegi.values():
        if para:
            x,y=para; sciany.extend([(x,x+n,y+n),(x,y+n,y)])
    wynik=trimesh.Trimesh(wierz,sciany,process=False)
    if not wynik.is_volume: raise ValueError('Nieprawidłowa siatka elementu.')
    return wynik


def zegnij_w_dowolnej_osi(w, promien, kat, kierunek=0., poczatek=0.):
    if not all(isfinite(x) for x in (promien,kat,kierunek,poczatek)) or promien<=0 or not 0<=kat<=pi:
        raise ValueError('Nieprawidłowe zagięcie.')
    w=np.asarray(w,float); c,s=cos(kierunek),sin(kierunek)
    # Wektor prostopadły do osi gięcia; obrót układu współrzędnych.
    lokalne=w@np.array([[c,-s,0],[s,c,0],[0,0,1.]])
    lokalne[:,0]-=poczatek
    wynik=zegnij(lokalne,promien,kat); wynik[:,0]+=poczatek
    return wynik@np.array([[c,s,0],[-s,c,0],[0,0,1.]])


def plat(p=ParametryY(), giecie=None):
    baza=element(p)
    # Podział wszystkich trójkątów przed nieliniowym gięciem zapewnia zgodność krawędzi.
    if giecie is not None:
        if giecie[0]<.5*p.podzialka: raise ValueError('Promień gięcia poza zakresem P03.')
        v,f=trimesh.remesh.subdivide(baza.vertices,baza.faces)
        baza=trimesh.Trimesh(v,f,process=False)
    wyniki=[]
    for i in range(p.kolumny):
        for j in range(p.wiersze):
            m=baza.copy(); przesuniecie=np.array([i,j])@p.baza
            # Środek płata w początku układu, niezależnie od liczby powtórzeń.
            przesuniecie-=np.array([(p.kolumny-1)/2,(p.wiersze-1)/2])@p.baza
            m.apply_translation([*przesuniecie,0.])
            if giecie is not None: m.vertices=zegnij_w_dowolnej_osi(m.vertices,*giecie)
            wyniki.append((f'Element Y {i+1}-{j+1}',(i+2*j)%3,m))
    return wyniki


def przeciecia_trojkatow(a,b,tol=1e-8):
    """Test SAT par trójkątów; obejmuje także przypadki współpłaszczyznowe.
    Zwraca maskę kontaktów, w granicach tolerancji numerycznej.
    """
    ea=np.roll(a,-1,axis=1)-a; eb=np.roll(b,-1,axis=1)-b
    na=np.cross(ea[:,0],ea[:,1]); nb=np.cross(eb[:,0],eb[:,1])
    osie=np.concatenate((na[:,None],nb[:,None],np.cross(ea[:,:,None,:],eb[:,None,:,:]).reshape(-1,9,3),np.cross(na[:,None,:],ea),np.cross(nb[:,None,:],eb)),axis=1)
    dl=np.linalg.norm(osie,axis=2); osie/=np.where(dl>1e-14,dl,1.)[:,:,None]
    pa=np.einsum('nvd,nkd->nkv',a,osie); pb=np.einsum('nvd,nkd->nkv',b,osie)
    rozdzielone=((pa.max(2)<pb.min(2)-tol)|(pb.max(2)<pa.min(2)-tol))&(dl>1e-14)
    return ~rozdzielone.any(axis=1)


def kolizje(obiekty):
    """Kontrola wszystkich par różnych elementów, nie próbkowanie osi.
    Nie bada samoprzecięć pojedynczego elementu ani zawierania brył bez kontaktu.
    """
    dane=[]
    for nazwa,_,m in obiekty:
        t=m.triangles; c=t.mean(1); r=np.linalg.norm(t-c[:,None],axis=2).max(1)
        dane.append((nazwa,m.bounds,t,c,r,cKDTree(c)))
    wyniki=[]; licznik=0
    for a,b in combinations(dane,2):
        na,ba,ta,ca,ra,drzewo=a; nb,bb,tb,cb,rb,_=b
        if np.any(ba[1]<bb[0]-1e-8) or np.any(bb[1]<ba[0]-1e-8): continue
        kand=drzewo.query_ball_point(cb,ra.max()+rb+1e-8)
        ib=np.repeat(np.arange(len(tb)),[len(x) for x in kand]); ia=np.array([i for lista in kand for i in lista],dtype=int)
        if not len(ia): continue
        maska=np.linalg.norm(ca[ia]-cb[ib],axis=1)<=ra[ia]+rb[ib]+1e-8
        ia,ib=ia[maska],ib[maska]
        if not len(ia): continue
        A,B=ta[ia],tb[ib]
        maska=np.all((A.max(1)>=B.min(1)-1e-8)&(B.max(1)>=A.min(1)-1e-8),axis=1)
        A,B=A[maska],B[maska]; licznik+=len(A)
        if len(A) and przeciecia_trojkatow(A,B).any(): wyniki.append((na,nb))
    return wyniki,licznik


def generuj(katalog):
    p=ParametryY()
    for nazwa,g in [('Y_przeplot_plaski',None),('Y_przeplot_90',(9.,pi/2,0.,-7.)),('Y_przeplot_60_ukos',(12.,pi/3,pi/6,-6.))]:
        ob=plat(p,g); pary,liczba=kolizje(ob)
        if pary: raise RuntimeError(f'Kolizje {nazwa}: {pary}')
        if not all(m.is_volume for _,_,m in ob): raise RuntimeError('Uszkodzona geometria.')
        zapisz_3mf(katalog/f'{nazwa}.3mf',ob)
        for kolor in range(3):
            trimesh.util.concatenate([m for _,k,m in ob if k==kolor]).export(katalog/f'{nazwa}_{kolor+1}.stl')
        print(nazwa, 'elementy:',len(ob),'trójkąty:',sum(len(m.faces) for _,_,m in ob),'pary trójkątów SAT:',liczba,'kolizje:',len(pary),flush=True)

if __name__=='__main__': generuj(Path(__file__).parent)
