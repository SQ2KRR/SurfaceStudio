# SPDX-License-Identifier: MIT
"""Odległość między powierzchniami siatek, także po deformacji.
Przeszukiwanie do zadanego progu; wynik ograniczony od góry tym progiem.
Nie jest testem zawierania objętości. Używać razem z walidatorem SAT.
"""
from itertools import combinations
from math import isfinite
import numpy as np
import trimesh
from obwiednie import drzewo, pary
from prototyp_p03 import przeciecia_trojkatow


def punkt_odcinek(p,a,b):
    u=b-a; d=np.einsum('ij,ij->i',u,u)
    t=np.divide(np.einsum('ij,ij->i',p-a,u),d,out=np.zeros_like(d),where=d>0)
    q=p-a-np.clip(t,0,1)[:,None]*u
    return np.einsum('ij,ij->i',q,q)


def odcinki(a,b,c,d):
    # Minimum na brzegu kwadratu parametrów albo w punkcie stacjonarnym.
    wynik=np.minimum.reduce([punkt_odcinek(a,c,d),punkt_odcinek(b,c,d),
                            punkt_odcinek(c,a,b),punkt_odcinek(d,a,b)])
    u=b-a; v=d-c; n=np.cross(u,v); den=np.einsum('ij,ij->i',n,n)
    w=c-a
    s=np.divide(np.einsum('ij,ij->i',np.cross(w,v),n),den,out=np.zeros_like(den),where=den>0)
    t=np.divide(np.einsum('ij,ij->i',np.cross(w,u),n),den,out=np.zeros_like(den),where=den>0)
    ok=(den>0)&(s>=0)&(s<=1)&(t>=0)&(t<=1)
    q=a+s[:,None]*u-c-t[:,None]*v
    return np.minimum(wynik,np.where(ok,np.einsum('ij,ij->i',q,q),np.inf))


def odleglosci(a,b):
    """Odległości odpowiadających sobie par niezdegenerowanych trójkątów."""
    wynik=np.full(len(a),np.inf)
    for x,y in ((a,b),(b,a)):
        for i in range(3):
            v=x[:,i]-trimesh.triangles.closest_point(y,x[:,i])
            wynik=np.minimum(wynik,np.einsum('ij,ij->i',v,v))
    for i in range(3):
        for j in range(3):
            wynik=np.minimum(wynik,odcinki(a[:,i],a[:,(i+1)%3],b[:,j],b[:,(j+1)%3]))
    wynik[przeciecia_trojkatow(a,b,1e-8)]=0.
    if not np.isfinite(wynik).all(): raise ValueError('Nie można obliczyć odstępu trójkątów.')
    return np.sqrt(np.maximum(wynik,0))


def zmierz(obiekty,prog,limit_par=2_000_000):
    """Minimum powierzchni do progu, w mm, z kontrolą budżetu par.

    Każda para bliższa niż próg musi mieć AABB oddalone w każdej osi
    o mniej niż próg. Pozostałe pary nie mogą zmniejszyć wyniku.
    Wynik równy progowi oznacza 'co najmniej próg' w tolerancji numerycznej.
    """
    if not isfinite(prog) or prog<=0 or type(limit_par) is not int or limit_par<1:
        raise ValueError('Nieprawidłowy próg lub budżet pomiaru odstępu.')
    dane=[]; wyniki=[]; licznik=0
    for n,_,m in obiekty:
        t=m.triangles; lo=t.min(1); hi=t.max(1)
        dane.append((n,t,lo,hi,drzewo(lo,hi)))
    for (na,a,la,ha,da),(nb,b,lb,hb,db) in combinations(dane,2):
        odl=prog
        for i,j in pary(da,db,la,ha,lb,hb,prog+1e-8):
            licznik+=len(i)
            if licznik>limit_par: raise ValueError('Przekroczono budżet pomiaru odstępu.')
            odl=min(odl,float(odleglosci(a[i],b[j]).min()))
        wyniki.append({'czesci':[na,nb],'odstep_do_progu_mm':odl})
    return {'prog_mm':prog,'minimum_do_progu_mm':min((x['odstep_do_progu_mm'] for x in wyniki),default=prog),
            'pary_trojkatow':licznik,'odstepy_par':wyniki}
