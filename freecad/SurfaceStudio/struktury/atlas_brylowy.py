# SPDX-License-Identifier: MIT
"""P07d: warstwy na wypukłej bryle opisanej na kuli (np. kostce).

Radialne odwzorowanie zachowuje normalną grubość, fazę UV i styki na
nieprzeciętych krawędziach. Nie aproksymuje zaokrągleń CAD. Jednostki: mm.
"""
from dataclasses import dataclass
from math import isfinite
import numpy as np
import trimesh
from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from szwy_atlasu import rozwin_bez_nakladania

SIATKA_MM = 1e-8
TOL_MM = 1e-6


def poligony(g):
    if g.is_empty:
        return
    if g.geom_type == 'Polygon':
        if g.area > SIATKA_MM**2:
            yield g
    elif hasattr(g, 'geoms'):
        for czesc in g.geoms:
            yield from poligony(czesc)


@dataclass(frozen=True)
class AtlasBrylowy:
    atlas: object
    srodek: np.ndarray
    promien: float
    domeny: dict


def przygotuj_atlas(xyz, sciany, *, szczelina=0.2, priorytety=None, szwy=()):
    """Szczelina: szerokość przerwy na szwie, mierzona na rozwinięciu.

    Każda strona szwu jest odsunięta o połowę szczeliny. Wymaga pełnej,
    wypukłej, zamkniętej bryły o wspólnym promieniu wpisanym.
    """
    if not isfinite(szczelina) or szczelina <= 2*SIATKA_MM:
        raise ValueError('Wymagana dodatnia szczelina szwu.')
    xyz = np.asarray(xyz, dtype=float)
    a = rozwin_bez_nakladania(xyz, sciany, priorytety=priorytety, szwy=szwy)
    if a.brzegi or len(sciany) < 4:
        raise ValueError('Wymagana zamknięta bryła.')
    n = np.array([a.ramy[s].normalna for s in sorted(sciany)])
    if any(np.linalg.norm(n[i]-n[j]) < 1e-9 for i in range(len(n)) for j in range(i)):
        raise ValueError('Wymagana jedna ściana na każdej płaszczyźnie.')
    d = np.array([a.ramy[s].normalna @ xyz[sciany[s][0]] for s in sorted(sciany)])
    macierz = np.column_stack((n, np.ones(len(n))))
    wynik, _, rzad, _ = np.linalg.lstsq(macierz, d, rcond=None)
    c, r = wynik[:3], float(wynik[3])
    if rzad != 4 or r <= TOL_MM or np.max(np.abs(macierz @ wynik-d)) > TOL_MM:
        raise ValueError('Bryła nie ma wspólnego dodatniego promienia wpisanego.')
    if np.max(xyz @ n.T-d) > TOL_MM:
        raise ValueError('Bryła nie jest wypukła lub normalne są odwrócone.')
    return AtlasBrylowy(a, c, r, domeny_atlasu(xyz, sciany, a, n, d, szczelina))


def domeny_atlasu(xyz, sciany, a, n, d, szczelina):
    """Wspólne domeny ścian dla atlasów wypukłych."""
    domeny = {}
    for i, s in enumerate(sorted(sciany)):
        rama = a.ramy[s]
        if set(np.flatnonzero(np.abs(xyz @ n[i]-d[i]) <= TOL_MM)) != set(sciany[s]):
            raise ValueError('Ściana nie obejmuje wszystkich swoich wierzchołków.')
        p = set_precision(Polygon(rama.lokalne(xyz[list(sciany[s])])[:, :2]), SIATKA_MM)
        if not p.is_valid or p.area <= SIATKA_MM**2 or p.convex_hull.area-p.area > TOL_MM**2:
            raise ValueError('Wymagany wypukły kontur ściany.')
        for lacze in a.polaczenia:
            if s in lacze.sciany and lacze.stan != 'ciagle':
                linia = LineString(rama.lokalne(xyz[list(lacze.krawedz)])[:, :2])
                p = set_precision(p.difference(linia.buffer(szczelina/2)), SIATKA_MM)
        if p.is_empty:
            raise ValueError('Szczelina usuwa całą ścianę.')
        domeny[s] = p
    return domeny


def odwzoruj(geometria, wyspa, profil, dol, gora):
    """Przycina profil do wyspy, zwraca zamknięte spójne siatki.

    Triangulacja oddzielna na ścianach, wspólne indeksy UV na zgięciach.
    Brak ścian wewnętrznych na ciągłych krawędziach. Wysokości względem
    neutralnej powierzchni. Wewnętrzna warstwa musi omijać środek bryły.
    """
    if not (isfinite(dol) and isfinite(gora) and -geometria.promien+TOL_MM < dol < gora):
        raise ValueError('Nieprawidłowa grubość lub położenie warstwy.')
    if not profil.is_valid or profil.is_empty or profil.geom_type not in ('Polygon','MultiPolygon'):
        raise ValueError('Nieprawidłowy profil wzoru.')
    sciany = [s for s in sorted(geometria.domeny) if geometria.atlas.wyspy[s] == wyspa]
    if not sciany:
        raise ValueError('Nieznana wyspa atlasu.')
    obszar = unary_union([geometria.domeny[s] for s in sciany])
    wycinek = set_precision(profil, SIATKA_MM).intersection(obszar)
    wynik = []
    for fragment in poligony(wycinek):
        punkty, mapa, trojkaty, brzegi = [], {}, [], {}
        pole = 0.
        pola_scian = {}
        def indeks(uv, rama):
            klucz = tuple(int(round(x/SIATKA_MM)) for x in uv)
            baza = rama.przestrzenne([klucz[0]*SIATKA_MM, klucz[1]*SIATKA_MM, 0.])
            if klucz in mapa:
                i = mapa[klucz]
                if np.linalg.norm(punkty[i]-baza) > TOL_MM:
                    raise ValueError('Niejednoznaczny wspólny wierzchołek rozwinięcia.')
                return i
            i = len(punkty); mapa[klucz] = i; punkty.append(baza)
            return i
        for s in sciany:
            czesc = fragment.intersection(geometria.domeny[s])
            rama = geometria.atlas.ramy[s]
            for p in poligony(czesc):
                for t in constrained_delaunay_triangles(p).geoms:
                    ids = tuple(indeks(uv,rama) for uv in list(orient(t,1.).exterior.coords)[:3])
                    if len(set(ids)) != 3:
                        raise ValueError('Zdegenerowany trójkąt atlasu.')
                    pole += t.area
                    pola_scian[s] = pola_scian.get(s, 0.) + t.area
                    trojkaty.append(ids)
                    for u,v in zip(ids,ids[1:]+ids[:1]):
                        k = tuple(sorted((u,v)))
                        if k not in brzegi:
                            brzegi[k] = (u,v)
                        elif brzegi[k] == (v,u):
                            brzegi[k] = None
                        else:
                            raise ValueError('Niezgodny styk trójkątów atlasu.')
        if not np.isclose(pole,fragment.area,rtol=1e-8,atol=TOL_MM**2):
            raise ValueError('Triangulacja nie zachowała pola profilu.')
        p = np.asarray(punkty)
        if hasattr(geometria, "zbuduj_warstwe"):
            wynik.append(geometria.zbuduj_warstwe(p, trojkaty, brzegi, pola_scian, dol, gora))
            continue
        c = geometria.srodek; r = geometria.promien; k = len(p)
        w = np.vstack([c+(p-c)*(1+dol/r), c+(p-c)*(1+gora/r)])
        f = []
        for u,v,z in trojkaty:
            f.extend([(z,v,u),(u+k,v+k,z+k)])
        for uv in brzegi.values():
            if uv is not None:
                u,v = uv; f.extend([(u,v,v+k),(u,v+k,u+k)])
        m = trimesh.Trimesh(w,f,process=False)
        objetosc = pole*((r+gora)**3-(r+dol)**3)/(3*r*r)
        if not m.is_volume or not np.isclose(m.volume,objetosc,rtol=1e-7,atol=1e-8):
            raise ValueError('Siatka atlasu nie jest szczelna lub ma błędną objętość.')
        wynik.append(m)
    return wynik
