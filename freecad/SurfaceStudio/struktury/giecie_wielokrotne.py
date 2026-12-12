# SPDX-License-Identifier: MIT
"""Wielokrotne gięcie płata wzdłuż równoległych osi, jednostki mm i radiany."""
from dataclasses import dataclass
from math import sin, cos, pi, isfinite, ceil, acos
import numpy as np
import trimesh

@dataclass(frozen=True)
class Zgiecie:
    poczatek: float
    promien: float
    kat: float
    def __post_init__(self):
        if not all(map(isfinite,(self.poczatek,self.promien,self.kat))) or self.promien<=0 or not 0<abs(self.kat)<=pi:
            raise ValueError('Nieprawidłowe zgięcie.')
    @property
    def koniec(self): return self.poczatek+self.promien*abs(self.kat)

class Profil:
    def __init__(self,zgiecia):
        self.zgiecia=tuple(sorted(zgiecia,key=lambda z:z.poczatek))
        if any(a.koniec>b.poczatek+1e-10 for a,b in zip(self.zgiecia,self.zgiecia[1:])):
            raise ValueError('Strefy zgięć nakładają się.')
    def neutralna(self,s):
        """Położenie i kąt stycznej powierzchni neutralnej."""
        s=np.asarray(s,float); x=s.copy(); z=np.zeros_like(s); theta=np.zeros_like(s)
        for g in self.zgiecia:
            dl=g.koniec-g.poczatek; u=np.clip(s-g.poczatek,0,dl)
            k=np.sign(g.kat)/g.promien; t=theta+k*u
            # Zamiana fragmentu poprzedniej prostej na łuk i obróconą prostą.
            dalej=np.maximum(s-g.koniec,0)
            x+=(np.sin(t)-np.sin(theta))/k-u*np.cos(theta)+dalej*(np.cos(t)-np.cos(theta))
            z+=(np.cos(theta)-np.cos(t))/k-u*np.sin(theta)+dalej*(np.sin(t)-np.sin(theta))
            theta=t
        return x,z,theta
    def mapuj(self,w):
        w=np.asarray(w,float)
        if w.ndim!=2 or w.shape[1]!=3 or not np.isfinite(w).all(): raise ValueError('Nieprawidłowe wierzchołki.')
        s,y,h=w.T
        for g in self.zgiecia:
            # Ostrożna globalna granica odległości od powierzchni neutralnej.
            if np.max(np.sign(g.kat)*h)>=g.promien: raise ValueError('Promień za mały w stosunku do wysokości wzoru.')
        x,z,t=self.neutralna(s)
        return np.column_stack((x-h*np.sin(t),y,z+h*np.cos(t)))
    def ciecia(self,odchylka=.025,wysokosc=0.):
        if not isfinite(odchylka) or odchylka<=0 or not isfinite(wysokosc) or wysokosc<0: raise ValueError('Nieprawidłowa tolerancja.')
        wezly=[]
        for g in self.zgiecia:
            # Zewnętrzny promień daje najbardziej zachowawczy krok kątowy.
            r=g.promien+wysokosc
            krok=2*acos(max(-1.,1-min(odchylka/r,1.)))
            n=max(1,ceil(abs(g.kat)/krok))
            if n>10000: raise ValueError('Za drobna tolerancja gięcia.')
            wezly.extend(np.linspace(g.poczatek,g.koniec,n+1))
        return np.unique(np.round(wezly,10))


from podzial_spojny import podziel_siatke


def zegnij_plat(obiekty,profil,kierunek=0.,odchylka=.025):
    if not isfinite(kierunek): raise ValueError('Nieprawidłowy kierunek.')
    c,s=cos(kierunek),sin(kierunek)
    obrot=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
    h=max(abs(m.vertices[:,2]).max() for _,_,m in obiekty)
    ciecia=profil.ciecia(odchylka,h); wynik=[]
    for nazwa,k,m in obiekty:
        m=m.copy(); m.vertices=m.vertices@obrot
        m=podziel_siatke(m,ciecia)
        m.vertices=profil.mapuj(m.vertices)@obrot.T
        if not m.is_volume: raise ValueError('Gięcie uszkodziło siatkę.')
        wynik.append((nazwa,k,m))
    return wynik


def profil_u(szerokosc,wysokosc,promien,od=0.):
    """Szerokość i wysokość neutralna profilu U, bez grubości dekoracji."""
    if not all(map(isfinite,(szerokosc,wysokosc,promien,od))) or not 0<promien<min(szerokosc/2,wysokosc): raise ValueError('Promień nie mieści się w profilu U.')
    noga=wysokosc-promien; d=pi*promien/2; dno=szerokosc-2*promien
    return Profil([Zgiecie(od+noga,promien,pi/2),Zgiecie(od+noga+d+dno,promien,pi/2)]),2*noga+2*d+dno


def dopasuj_dlugosc(obiekty,dlugosc,od=0.,maks_zmiana=.15):
    """Jednorodne skalowanie XY, zachowana wysokość i grubość elementów."""
    if not all(map(isfinite,(dlugosc,od,maks_zmiana))) or dlugosc<=0 or not 0<=maks_zmiana<1: raise ValueError('Nieprawidłowe dopasowanie.')
    lo=min(m.bounds[0,0] for _,_,m in obiekty); hi=max(m.bounds[1,0] for _,_,m in obiekty)
    if hi<=lo: raise ValueError('Płat bez długości.')
    skala=dlugosc/(hi-lo)
    if abs(skala-1)>maks_zmiana: raise ValueError(f'Zmiana podziałki {100*(skala-1):.1f}% przekracza limit.')
    wynik=[]
    for n,k,m in obiekty:
        m=m.copy(); v=m.vertices.copy(); v[:,0]=(v[:,0]-lo)*skala+od; v[:,1]*=skala; m.vertices=v; wynik.append((n,k,m))
    return wynik,skala
