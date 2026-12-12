# SPDX-License-Identifier: MIT
"""Trzy ciągłe sieci rozgałęzione Y, cykliczny przeplot i zamknięte brzegi.

Każdy kolor jest jedną bryłą o grafie oczkowym. Model nie jest kopią
konstrukcji z forum. Wymiary w mm, kąty w radianach.
"""
from itertools import combinations
from math import sqrt, pi, isfinite, atan2
import numpy as np
import shapely as S
import trimesh
from giecie_wielokrotne import Profil, Zgiecie
from podzial_spojny import podziel_siatke

# Przesunięcia w jednostkach podziałki; trzy siatki sześciokątne nie mają
# współliniowych nakładających się odcinków ani potrójnych skrzyżowań.
FAZY = np.array([[0., 0.], [.405, -.19], [.11, -.42]])


def graf(kolumny, wiersze):
    """Obwody sąsiadujących komórek, wspólne wierzchołki i krawędzie."""
    punkty=[]; indeks={}; krawedzie=set()
    kat=np.arange(6)*pi/3
    narozniki=np.column_stack((np.cos(kat),np.sin(kat)))/sqrt(3)
    for i in range(kolumny):
        for j in range(wiersze):
            v=narozniki+[i*sqrt(3)/2,j+i/2]; ids=[]
            for p in v:
                klucz=tuple(np.round(p,9))
                if klucz not in indeks:
                    indeks[klucz]=len(punkty); punkty.append(p)
                ids.append(indeks[klucz])
            krawedzie.update(tuple(sorted((a,b))) for a,b in zip(ids,ids[1:]+ids[:1]))
    p=np.asarray(punkty); p-=(p.min(0)+p.max(0))/2
    return p,np.array(sorted(krawedzie))


def skrzyzowania(p,e,w):
    """Wyznacz wszystkie przecięcia osi i wymagane płaskie strefy przeplotu."""
    odcinki=p[e]; d=odcinki[:,1]-odcinki[:,0]
    L=np.linalg.norm(d,axis=1); u=d/L[:,None]
    wydarzenia=[[[] for _ in e] for _ in range(3)]; licznik=[0,0,0]
    for nr,(a,b) in enumerate(combinations(range(3),2)):
        x=odcinki+FAZY[a]; y=odcinki+FAZY[b]
        odleglosci=S.distance(S.linestrings(x)[:,None],S.linestrings(y)[None,:])
        traf=odleglosci<=1e-9
        if np.any(odleglosci[~traf]<=2*w):
            raise ValueError('Za szerokie pasma przy sąsiednich węzłach Y.')
        for i,j in zip(*np.nonzero(traf)):
            mat=np.column_stack((u[i],-u[j]))
            if abs(np.linalg.det(mat))<.5:
                raise ValueError('Niejednoznaczne skrzyżowanie osi Y.')
            t,s=np.linalg.solve(mat,y[j,0]-x[i,0]); znak=1 if (b-a)%3==1 else -1
            wydarzenia[a][i].append((float(t),znak)); wydarzenia[b][j].append((float(s),-znak)); licznik[nr]+=1
    plateau=1.1*w; odciecie=sqrt(3)*w/2
    for grupa in wydarzenia:
        for i,q in enumerate(grupa):
            q.sort()
            t=[odciecie,*[v for s,z in q for v in (s-plateau,s+plateau)],L[i]-odciecie]
            if min(np.diff(t))<=1e-8:
                raise ValueError('Za szerokie pasma: brak miejsca na przeplot Y.')
    if not all(licznik): raise ValueError('Brak przeplotu wszystkich trzech sieci.')
    return wydarzenia,licznik


def siatka(p,e,wydarzenia,w,g,h):
    """Wspólna środkowa siatka: węzły sześciokątne i pasma bez nakładania."""
    sasiedzi=[[] for _ in p]
    for a,b in e: sasiedzi[a].append(b); sasiedzi[b].append(a)
    punkty=[]; indeks={}; troj=[]
    def dodaj(x,z):
        klucz=tuple(np.round([*x,z],10))
        if klucz not in indeks: indeks[klucz]=len(punkty); punkty.append(klucz)
        return indeks[klucz]
    for i,s in enumerate(sasiedzi):
        if len(s) not in (2,3): raise ValueError('Sieć Y ma wolny koniec.')
        d=p[s[0]]-p[i]; kat=atan2(d[1],d[0])-pi/6+np.arange(6)*pi/3
        ids=[dodaj(p[i]+w*np.array([np.cos(a),np.sin(a)]),0.) for a in kat]
        c=dodaj(p[i],0.); troj.extend((c,a,b) for a,b in zip(ids,ids[1:]+ids[:1]))
    a0=sqrt(3)*w/2; plateau=1.1*w
    for (a,b),zd in zip(e,wydarzenia):
        d=p[b]-p[a]; dl=np.linalg.norm(d); u=d/dl; n=np.array([-u[1],u[0]])
        wezly=[(a0,0.),*[(t,z*h) for s,z in zd for t in (s-plateau,s+plateau)],(dl-a0,0.)]
        sekcje=[(dodaj(p[a]+t*u-w/2*n,z),dodaj(p[a]+t*u+w/2*n,z)) for t,z in wezly]
        for (l,r),(L,R) in zip(sekcje,sekcje[1:]): troj.extend(((l,L,R),(l,R,r)))
    mid=np.array(punkty); n=len(mid); f=list(troj)+[(c+n,b+n,a+n) for a,b,c in troj]
    brzegi={}
    for a,b,c in troj:
        for x,y in ((a,b),(b,c),(c,a)):
            k=tuple(sorted((x,y)))
            if k in brzegi:
                if brzegi[k]!=(y,x): raise ValueError('Niezgodne połączenie pasma Y.')
                brzegi[k]=None
            else: brzegi[k]=(x,y)
    for para in brzegi.values():
        if para is not None:
            x,y=para; f.extend(((x,x+n,y+n),(x,y+n,y)))
    m=trimesh.Trimesh(np.vstack((mid+[0,0,g/2],mid-[0,0,g/2])),f,process=False)
    if not m.is_volume or len(m.split(only_watertight=False))!=1:
        raise ValueError('Sieć Y nie jest jedną szczelną bryłą.')
    return m


def siec_y(kolumny=4,wiersze=4,podzialka=16.,szerokosc=.64,grubosc=.6,luz=.3,limit=400000,*,giecie=None):
    """Trzy spójne sieci; luz pionowy na skrzyżowaniach w płaskim modelu.

    Nie deklaruje minimalnej odległości wszystkich powierzchni po gięciu.
    Proces roboczy dodatkowo sprawdza kolizje i samoprzecięcia.
    """
    if (any(type(x) is not int or not 2<=x<=8 for x in (kolumny,wiersze))
            or not all(isfinite(x) and x>0 for x in (podzialka,szerokosc,grubosc,luz))
            or not .02<=szerokosc/podzialka<=.05 or grubosc+luz>.15*podzialka
            or type(limit) is not int or not 1<=limit<=400000):
        raise ValueError('Nieprawidłowe proporcje lub limit ciągłego Y.')
    p,e=graf(kolumny,wiersze); w=szerokosc/podzialka
    zd,licznik=skrzyzowania(p,e,w); h=(grubosc+luz)/2/podzialka
    ob=[]; wezly_y=int(np.count_nonzero(np.bincount(e.ravel())==3)); trojkaty=0
    for k in range(3):
        m=siatka(p+FAZY[k]-FAZY.mean(0),e,zd[k],w,grubosc/podzialka,h)
        m.apply_scale(podzialka)
        if m.euler_number!=2-2*kolumny*wiersze:
            raise ValueError('Niezgodna topologia oczek Y.')
        trojkaty+=len(m.faces)
        if trojkaty>limit: raise ValueError('Przekroczono limit trójkątów sieci Y.')
        ob.append((f'Sieć Y {k+1}',k,m))
    raport={'wezly_y_na_siec':wezly_y,'oczek_na_siec':kolumny*wiersze,'wolne_konce':0,
            'skrzyzowania_par_sieci':licznik,'luz_pionowy_plaski_mm':luz,'zgiecia':[]}
    if giecie is not None:
        r,kat,kat2,od=giecie
        if (not all(map(isfinite,giecie)) or r<.5*podzialka or not 0<abs(kat)<=pi/2
                or abs(kat2)>pi/2 or od<0 or (kat2==0 and od!=0)):
            raise ValueError('Nieprawidłowe gięcie ciągłego Y.')
        lo=min(m.bounds[0,0] for _,_,m in ob); hi=max(m.bounds[1,0] for _,_,m in ob)
        dl=r*(abs(kat)+abs(kat2))+od
        if dl>hi-lo: raise ValueError('Łuki nie mieszczą się na sieci Y.')
        z=[Zgiecie((lo+hi-dl)/2,r,kat)]
        if kat2: z.append(Zgiecie(z[0].koniec+od,r,kat2))
        profil=Profil(z); ciecia=profil.ciecia(.025,max(abs(m.vertices[:,2]).max() for _,_,m in ob))
        wynik=[]; n=0
        for nazwa,k,m in ob:
            if len(m.faces)*(len(ciecia)+1)>limit: raise ValueError('Przekroczono przewidywany limit podziału Y.')
            m=podziel_siatke(m,ciecia,kanoniczne=True); n+=len(m.faces)
            if n>limit: raise ValueError('Przekroczono limit trójkątów gięcia Y.')
            m.vertices=profil.mapuj(m.vertices)
            if not m.is_volume or len(m.split(only_watertight=False))!=1 or m.euler_number!=2-2*kolumny*wiersze:
                raise ValueError('Gięcie zmieniło topologię sieci Y.')
            wynik.append((nazwa,k,m))
        ob=wynik; raport['zgiecia']=[{'promien_mm':a.promien,'kat_rad':a.kat,'poczatek_mm':a.poczatek} for a in z]
        raport['tolerancja_strzalki_mm']=.025
    return tuple(ob),raport
