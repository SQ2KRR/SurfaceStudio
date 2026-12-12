# SPDX-License-Identifier: MIT
"""Rozpoznanie pełnej zewnętrznej powierzchni walca lub stożka ściętego.

Bez Qt i bibliotek numerycznych. Odrzuca częściowy obwód, otwory,
wewnętrzną normalną i powierzchnie spoza zadeklarowanego zakresu.
"""
from math import pi, sqrt, cos, sin, isfinite, hypot
import re
if __package__:
    from .zrodlo_struktur import wektor, roznica, iloczyn, krzyz, jednostkowy
else:
    from zrodlo_struktur import wektor, roznica, iloczyn, krzyz, jednostkowy

TOL=1e-5


def norma(v): return sqrt(iloczyn(v,v))
def dodaj(a,b): return tuple(x+y for x,y in zip(a,b))
def skala(a,k): return tuple(x*k for x in a)


def sprawdz_migawke(m):
    if (not isinstance(m,dict) or set(m)!={'nazwa','sciana','rodzaj','wymiary','poczatek','u','v','os'}
            or not isinstance(m['nazwa'],str) or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',m['nazwa'])
            or not isinstance(m['sciana'],str) or not re.fullmatch(r'Face[1-9][0-9]*',m['sciana'])
            or m['rodzaj'] not in ('walec','stozek')):
        raise ValueError('Invalid rotational source.')
    w=m['wymiary']; r=m['rodzaj']
    if (not isinstance(w,list) or len(w)!=(2 if r=='walec' else 3)
            or not all(type(x) in (float,int) and isfinite(x) for x in w)
            or not all(.1<=x<=150 for x in w[:-1]) or not 2<=w[-1]<=300
            or (r=='stozek' and abs(w[0]-w[1])<=TOL)):
        raise ValueError('Rotational source dimensions outside supported range.')
    o,u,v,a=map(wektor,(m['poczatek'],m['u'],m['v'],m['os']))
    if (max(abs(iloczyn(x,x)-1) for x in (u,v,a))>1e-9
            or max(abs(iloczyn(x,y)) for x,y in ((u,v),(u,a),(v,a)))>1e-9
            or norma(roznica(krzyz(u,v),a))>1e-9):
        raise ValueError('Invalid rotational source frame.')
    return o,(u,v,a)


def pobierz_obrotowa(f,nazwa,sciana):
    s=f.Surface; typ=type(s).__name__
    if typ not in ('Cylinder','Cone') or not f.isValid(): raise ValueError('Select a full external cylinder or truncated cone.')
    u0,u1,v0,v1=map(float,f.ParameterRange)
    if not all(map(isfinite,(u0,u1,v0,v1))) or abs(u1-u0-2*pi)>1e-7 or v1<=v0:
        raise ValueError('Only a full rotational face is supported.')
    def punkt(t,h): return wektor(s.value(u0+t,v0+(v1-v0)*h))
    def srodek(h):
        return skala(dodaj(punkt(0,h),punkt(pi,h)),.5)
    o=srodek(0); koniec=srodek(1); H=norma(roznica(koniec,o)); a=jednostkowy(roznica(koniec,o))
    r0=norma(roznica(punkt(0,0),o)); r1=norma(roznica(punkt(0,1),koniec))
    u=jednostkowy(roznica(punkt(0,0),o)); v=krzyz(a,u)
    L=hypot(H,r1-r0); c=H/L; q=(r1-r0)/L
    # Parametryzacja może mieć przeciwny zwrot U względem osi.
    znak=1 if iloczyn(roznica(punkt(pi/2,0),o),v)>0 else -1
    tol=max(TOL,max(H,r0,r1)*1e-8)
    for h in (0.,.5,1.):
        for i in range(8):
            t=i*pi/4; radial=dodaj(skala(u,cos(t)),skala(v,znak*sin(t)))
            p=dodaj(dodaj(o,skala(a,H*h)),skala(radial,r0+(r1-r0)*h))
            if norma(roznica(p,punkt(t,h)))>tol: raise ValueError('Unsupported rotational parametrization.')
            n=jednostkowy(wektor(f.normalAt(u0+t,v0+(v1-v0)*h)))
            if iloczyn(n,dodaj(skala(radial,c),skala(a,-q)))<1-1e-7:
                raise ValueError('Only external rotational faces are supported.')
    ocz=pi*(r0+r1)*L
    # Pole pełnego prostokąta parametrycznego wyklucza otwory i przycięcia.
    # Wąskie ubytki poniżej tolerancji pola nie są tu certyfikowane.
    if not isfinite(f.Area) or abs(f.Area-ocz)>max(1e-7,ocz*1e-9):
        raise ValueError('Trimmed or perforated rotational faces are not supported.')
    if typ=='Cylinder' and abs(r0-r1)>tol: raise ValueError('Cylinder radius mismatch.')
    m=dict(nazwa=nazwa,sciana=sciana,rodzaj='walec' if typ=='Cylinder' else 'stozek',
           wymiary=[r0,H] if typ=='Cylinder' else [r0,r1,H],poczatek=list(o),u=list(u),v=list(v),os=list(a))
    sprawdz_migawke(m)
    return m
