# SPDX-License-Identifier: MIT
"""Dodatkowa diagnostyka prototypu. Nie zastępuje walidatora CAD."""
import numpy as np
from itertools import combinations
from prototyp_p03 import przeciecia_trojkatow
from obwiednie import drzewo, pary


def samoprzeciecia(m,tol=1e-8):
    """Kontakty trójkątów bez wspólnego wierzchołka; nie bada par incydentnych."""
    t=m.triangles; lo=t.min(1); hi=t.max(1); d=drzewo(lo,hi)
    wynik=[]; sprawdzone=0
    for a,b in pary(d,d,lo,hi,lo,hi,tol,wlasne=True):
        maska=~np.any(m.faces[a,:,None]==m.faces[b,None,:],axis=(1,2))
        a,b=a[maska],b[maska]; sprawdzone+=len(a)
        if len(a):
            kontakt=przeciecia_trojkatow(t[a],t[b],tol)
            wynik.extend(zip(a[kontakt].tolist(),b[kontakt].tolist()))
    return sorted(wynik),sprawdzone


def kolizje(obiekty,tol=1e-8):
    dane=[]
    for nazwa,_,m in obiekty:
        t=m.triangles; lo=t.min(1); hi=t.max(1)
        dane.append((nazwa,t,lo,hi,drzewo(lo,hi)))
    wynik=[]; licznik=0
    for (na,ta,la,ha,da),(nb,tb,lb,hb,db) in combinations(dane,2):
        kontakt=False
        for a,b in pary(da,db,la,ha,lb,hb,tol):
            licznik+=len(a)
            kontakt=bool(przeciecia_trojkatow(ta[a],tb[b],tol).any()) or kontakt
        if kontakt: wynik.append((na,nb))
    return wynik,licznik


def wewnatrz(p,m):
    """Suma zorientowanych kątów bryłowych; punkt nie może leżeć na powierzchni."""
    a,b,c=np.moveaxis(m.triangles-np.asarray(p),1,0)
    la,lb,lc=(np.linalg.norm(x,axis=1) for x in (a,b,c))
    licz=np.einsum('ij,ij->i',a,np.cross(b,c))
    mian=la*lb*lc+np.einsum('ij,ij->i',a,b)*lc+np.einsum('ij,ij->i',b,c)*la+np.einsum('ij,ij->i',c,a)*lb
    return abs(np.sum(2*np.arctan2(licz,mian)))>2*np.pi


def zawieranie(obiekty):
    """Dodatkowa próba zawierania dla pojedynczych spójnych zamkniętych siatek.
    Warunek AABB jest konieczny przy całkowitym zawieraniu. Najpierw należy
    sprawdzić przecięcia powierzchni. Nie klasyfikuje styku jako wnętrza.
    """
    wyniki=[]
    for (na,_,a),(nb,_,b) in combinations(obiekty,2):
        for n,m,N,M in [(na,a,nb,b),(nb,b,na,a)]:
            if np.all(m.bounds[0]>=M.bounds[0]) and np.all(m.bounds[1]<=M.bounds[1]):
                if wewnatrz(m.vertices[0],M): wyniki.append((n,N))
    return wyniki


def sprawdz(obiekty):
    if not all(m.is_volume and len(m.split(only_watertight=False))==1 for _,_,m in obiekty): raise ValueError('Niespójna lub otwarta siatka.')
    pary,sat=kolizje(obiekty); zaw=zawieranie(obiekty)
    sam=[]; liczba=0
    for n,_,m in obiekty:
        p,l=samoprzeciecia(m); liczba+=l
        if p: sam.append((n,len(p)))
    return dict(kolizje=pary,zawieranie=zaw,samoprzeciecia_nieincydentne=sam,pary_sat=sat,pary_sat_wlasne=liczba)
