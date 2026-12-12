# SPDX-License-Identifier: MIT
"""Walidacja i odwzorowanie płaskiej migawki w procesie obliczeniowym."""
import numpy as np
from shapely.geometry import Polygon
from zrodlo_struktur import TOL, migawka, ODCHYLKA_LUKU_MM


def przygotuj(m):
    if not isinstance(m,dict) or set(m)-{'odchylka_mm'}!={'nazwa','sciana','poczatek','u','v','kontury'}:
        raise ValueError('Nieprawidłowy opis powierzchni źródłowej.')
    o,u,v=(np.asarray(m[k],dtype=float) for k in ('poczatek','u','v'))
    if any(a.shape!=(3,) or not np.isfinite(a).all() for a in (o,u,v)) or np.max(np.abs(o))>1e6:
        raise ValueError('Nieprawidłowa rama źródła.')
    if max(abs(u@u-1),abs(v@v-1),abs(u@v))>1e-9: raise ValueError('Rama źródła nie jest ortonormalna.')
    r=m['kontury']
    if not isinstance(r,list) or not r or sum(map(len,r))>512: raise ValueError('Limit konturów źródła.')
    for q in r:
        a=np.asarray(q,dtype=float)
        if a.ndim!=2 or a.shape[1]!=2 or len(a)<3 or not np.isfinite(a).all() or np.max(np.abs(a))>300:
            raise ValueError('Nieprawidłowy kontur UV.')
    pol=Polygon(r[0],r[1:])
    if not pol.is_valid or pol.area<=TOL or any(not 2<=b-a<=300+TOL for a,b in zip(pol.bounds[:2],pol.bounds[2:])):
        raise ValueError('Nieprawidłowa domena źródła.')
    rama=np.array([u,v,np.cross(u,v)])
    # Niezależnie kontrolujemy identyfikatory oraz zgodność geometrii.
    migawka(m['nazwa'],m['sciana'],[o+np.column_stack((q,np.zeros(len(q))))@rama for q in r],rama[2])
    if 'odchylka_mm' in m:
        if type(m['odchylka_mm']) not in (int,float) or m['odchylka_mm']!=ODCHYLKA_LUKU_MM:
            raise ValueError('Nieobsługiwana dokładność konturu.')
        # Margines kompensuje odchyłkę cięciwy także przy otworach i łukach wklęsłych.
        pol=pol.buffer(-(ODCHYLKA_LUKU_MM+TOL*10),join_style=2)
        if pol.is_empty or not pol.is_valid: raise ValueError('Brak domeny po uwzględnieniu marginesu.')
    return pol,o,rama


def granica_obrotowa(obiekty,rodzaj,wymiary):
    """Dolna granica podpisanej odległości do walca/stożka na trójkątach.

    Promień punktu jest nie mniejszy niż rzut na dowolny jednostkowy
    wektor radialny. Minimum liniowego rzutu na trójkącie jest w wierzchołku.
    Kierunek wybieramy w połowie najmniejszego przedziału kątowego.
    """
    if (rodzaj not in ('walec','stozek') or len(wymiary)!=(2 if rodzaj=='walec' else 3)
            or not all(np.isfinite(x) and x>0 for x in wymiary)):
        raise ValueError('Nieprawidłowe wymiary powierzchni obrotowej.')
    r0=wymiary[0]; H=wymiary[-1]; dr=0. if rodzaj=='walec' else wymiary[1]-r0
    L=np.hypot(H,dr); c=H/L; s=dr/L
    wynik=np.inf
    for _,_,m in obiekty:
        t=np.asarray(m.triangles,dtype=float)
        if t.ndim!=3 or t.shape[1:]!=(3,3) or not len(t) or not np.isfinite(t).all():
            raise ValueError('Nieprawidłowe trójkąty powierzchni obrotowej.')
        xy=t[:,:,:2]; r=np.linalg.norm(xy,axis=2)
        if np.any(r<=0): raise ValueError('Trójkąt w osi powierzchni.')
        ref=xy[:,0]/r[:,0,None]
        prostopadly=np.column_stack((-ref[:,1],ref[:,0]))
        katy=np.arctan2(np.einsum('nvd,nd->nv',xy,prostopadly),np.einsum('nvd,nd->nv',xy,ref))
        if np.any(np.ptp(katy,axis=1)>=np.pi): raise ValueError('Niejednoznaczny trójkąt obrotowy.')
        kat=(katy.min(1)+katy.max(1))/2
        n=ref*np.cos(kat)[:,None]+prostopadly*np.sin(kat)[:,None]
        d=c*(np.einsum('nvd,nd->nv',xy,n)-r0)-s*t[:,:,2]
        wynik=min(wynik,float(d.min()))
    if not np.isfinite(wynik):
        raise ValueError('Brak skończonej granicy penetracji.')
    return float(wynik)


def _przecina_prostopadloscian(trojkat, dolne, gorne):
    """Przycięcie wielokąta 3D sześcioma półprzestrzeniami (Sutherland–Hodgman)."""
    p = list(trojkat)
    for os in range(3):
        for granica, znak in ((dolne[os], 1.), (gorne[os], -1.)):
            if not p:
                return False
            nowy = []
            a = p[-1]
            da = znak*(a[os]-granica)
            for b in p:
                db = znak*(b[os]-granica)
                if (da >= 0.) != (db >= 0.):
                    c = a + da/(da-db)*(b-a)
                    c[os] = granica
                    nowy.append(c)
                if db >= 0.:
                    nowy.append(b)
                a, da = b, db
            p = nowy
    return bool(p)


def sprawdz_warstwe_prostopadloscianu(obiekty, wymiary, dol, gora, *, tol_mm=1e-6):
    """Sprawdza wszystkie trójkąty zewnętrznej warstwy nominalnej bryły [0,w].

    Warstwa mitrowa: pomiędzy prostopadłościanami odsuniętymi o dol i gora.
    Zewnętrzna obwiednia jest wypukła; wystarczy kontrola wierzchołków.
    Wewnętrzna jest wyłączona: w przypadkach niejednoznacznych badamy cały
    trójkąt, nie tylko wierzchołki. Tolerancja bezwzględna w mm.
    Nie jest to ogólny test kolizji z dowolną bryłą CAD.
    """
    w = np.asarray(wymiary, dtype=float)
    if (w.shape != (3,) or not np.isfinite(w).all() or np.any(w <= 0)
            or not all(np.isfinite(x) for x in (dol,gora,tol_mm))
            or not 0 < tol_mm <= 1e-4 or not -w.min()/2+tol_mm < dol < gora):
        raise ValueError('Nieprawidłowa obwiednia warstwy prostopadłościanu.')
    lo = np.full(3, -dol+tol_mm)
    hi = w+dol-tol_mm
    liczba = dokladne = 0
    for _, _, m in obiekty:
        t = np.asarray(m.triangles, dtype=float)
        if t.ndim != 3 or t.shape[1:] != (3,3) or not len(t) or not np.isfinite(t).all():
            raise ValueError('Nieprawidłowe trójkąty warstwy prostopadłościanu.')
        if np.any(t < -gora-tol_mm) or np.any(t > w+gora+tol_mm):
            raise ValueError('Warstwa poza zewnętrzną obwiednią prostopadłościanu.')
        liczba += len(t)
        # Szybka eliminacja: cały trójkąt na zewnątrz jednej płaszczyzny.
        kandydaci = t[~np.any((t.max(axis=1) <= lo) | (t.min(axis=1) >= hi), axis=1)]
        dokladne += len(kandydaci)
        for q in kandydaci:
            if _przecina_prostopadloscian(q, lo, hi):
                raise ValueError('Penetracja wewnętrznej obwiedni prostopadłościanu.')
    if not liczba:
        raise ValueError('Brak trójkątów warstwy prostopadłościanu.')
    return {'trojkaty': liczba, 'dokladne_przeciecia': dokladne,
            'dol_mm': float(dol), 'gora_mm': float(gora), 'tolerancja_mm': float(tol_mm)}
