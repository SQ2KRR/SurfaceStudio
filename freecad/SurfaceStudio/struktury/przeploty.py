# SPDX-License-Identifier: MIT
"""Eksperymentalny rdzeń zamkniętego przeplotu, bez zależności od FreeCAD."""
from dataclasses import dataclass
from math import sin, cos, pi, sqrt, isfinite
from pathlib import Path
import struct


def dodaj(a, b): return tuple(x+y for x,y in zip(a,b))
def odejmij(a,b): return tuple(x-y for x,y in zip(a,b))
def skala(a,s): return tuple(x*s for x in a)
def iloczyn(a,b): return sum(x*y for x,y in zip(a,b))
def wektorowy(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norma(a): return sqrt(iloczyn(a,a))
def jednostkowy(a): return skala(a,1/norma(a))

@dataclass(frozen=True)
class Obwod:
    """Przekrój o czterech zaokrąglonych narożach; kwadrat o R=bok/2 to koło."""
    szerokosc: float = 40.
    glebokosc: float = 40.
    promien: float = 20.

    def __post_init__(self):
        if not all(isfinite(x) and x>0 for x in (self.szerokosc,self.glebokosc,self.promien)) or 2*self.promien>min(self.szerokosc,self.glebokosc):
            raise ValueError('Nieprawidłowy przekrój.')

    @property
    def dlugosc(self):
        return 2*(self.szerokosc+self.glebokosc-4*self.promien)+2*pi*self.promien

    def punkt(self, u):
        """Punkt i normalna zewnętrzna w funkcji ułamka długości obwodu."""
        a=self.szerokosc/2-self.promien; b=self.glebokosc/2-self.promien; r=self.promien
        s=(u%1)*self.dlugosc
        # Cztery łuki rozdzielone odcinkami prostymi, orientacja przeciwna do zegara.
        for k, (cx,cy,dl) in enumerate(((a,b,2*a),(-a,b,2*b),(-a,-b,2*a),(a,-b,2*b))):
            luk=pi*r/2; kat=k*pi/2
            if s<luk:
                kat+=s/r; n=(cos(kat),sin(kat),0.)
                return (cx+r*n[0],cy+r*n[1],0.),n
            s-=luk
            if s<dl:
                kat+=pi/2; n=(cos(kat),sin(kat),0.)
                return (cx+r*n[0]-s*n[1],cy+r*n[1]+s*n[0],0.),n
            s-=dl
        return self.punkt(0.)

@dataclass(frozen=True)
class Parametry:
    obwod: Obwod = Obwod()
    okresy: int = 6
    amplituda: float = 3.
    podniesienie: float = 1.2
    odsuniecie: float = 2.2
    promien_wlokna: float = .65
    probki: int = 720
    boki: int = 16

    def __post_init__(self):
        if not all(type(x) is int for x in (self.okresy,self.probki,self.boki)) or not 1<=self.okresy<=40 or not 32*self.okresy<=self.probki<=10000 or not 8<=self.boki<=64:
            raise ValueError('Nieprawidłowa rozdzielczość lub liczba okresów.')
        if not all(isfinite(x) and x>0 for x in (self.amplituda,self.podniesienie,self.odsuniecie,self.promien_wlokna)) or min(self.amplituda,self.podniesienie)<=self.promien_wlokna or self.odsuniecie<self.podniesienie+self.promien_wlokna:
            raise ValueError('Zbyt mały odstęp lub nieprawidłowy wymiar włókna.')


def os_wlokna(p, znak):
    punkty=[]; normalne=[]
    for i in range(p.probki):
        u=i/p.probki; t=2*pi*p.okresy*u; q,n=p.obwod.punkt(u)
        punkty.append(dodaj(dodaj(q,skala(n,p.odsuniecie+znak*p.podniesienie*cos(t))),(0.,0.,znak*p.amplituda*sin(t))))
        normalne.append(n)
    return punkty,normalne


def siatka_wlokna(p,znak):
    os,normalne=os_wlokna(p,znak); w=[]; f=[]; N=p.probki; M=p.boki
    for i,(q,n) in enumerate(zip(os,normalne)):
        t=jednostkowy(odejmij(os[(i+1)%N],os[i-1])); a=jednostkowy(odejmij(n,skala(t,iloczyn(n,t)))); b=wektorowy(t,a)
        for j in range(M):
            kat=2*pi*j/M; w.append(dodaj(q,skala(dodaj(skala(a,cos(kat)),skala(b,sin(kat))),p.promien_wlokna)))
    for i in range(N):
        for j in range(M):
            a=i*M+j; b=i*M+(j+1)%M; c=((i+1)%N)*M+(j+1)%M; d=((i+1)%N)*M+j
            f.extend(((a,b,c),(a,c,d)))
    return w,f


def zapisz_stl(sciezka, siatki):
    """Dwie osobne zamknięte powłoki; nie jest to suma z bryłą bazową."""
    with Path(sciezka).open('wb') as plik:
        plik.write(b'Surface Studio - experimental closed braid'.ljust(80,b'\0')); plik.write(struct.pack('<I',sum(len(f) for _,f in siatki)))
        for w,f in siatki:
            for i,j,k in f:
                a,b,c=w[i],w[j],w[k]; n=jednostkowy(wektorowy(odejmij(b,a),odejmij(c,a)))
                plik.write(struct.pack('<12fH',*n,*a,*b,*c,0))


def generuj(p,sciezka):
    zapisz_stl(sciezka,[siatka_wlokna(p,1),siatka_wlokna(p,-1)])

if __name__=='__main__':
    generuj(Parametry(),'walec.stl')
    generuj(Parametry(obwod=Obwod(50,35,5)),'prostopadloscian_zaokraglony.stl')
