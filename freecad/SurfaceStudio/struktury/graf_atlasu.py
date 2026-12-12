# SPDX-License-Identifier: MIT
"""Atlas płaskich wielokątów o jawnej topologii i orientacji, w mm.

Nie scala wierzchołków według odległości. Nie rozpoznaje łuków ani otworów.
Priorytet krawędzi decyduje o kolejności budowania maksymalnego lasu;
nie jest optymalizacją wyglądu całego rozwinięcia.
"""
from dataclasses import dataclass
from collections import defaultdict, deque
from math import isfinite
import numpy as np
from atlas_plaszczyzn import Rama, przez_krawedz, rozbieznosc_ram, TOL_MM, TOL_KAT


@dataclass(frozen=True)
class Polaczenie:
    krawedz: tuple[int, int]
    sciany: tuple[str, str]
    stan: str
    przesuniecie_mm: float = 0.0
    kat_rad: float = 0.0


@dataclass
class Atlas:
    ramy: dict[str, Rama]
    wyspy: dict[str, str]
    polaczenia: tuple[Polaczenie, ...]
    brzegi: tuple[tuple[int, int], ...]


def buduj_atlas(wierzcholki, sciany, *, priorytety=None, szwy=()):
    """Ściany: mapa trwałych identyfikatorów na cykle indeksów CCW.

    Priorytety (większy = ważniejszy) i szwy: klucze (min, max) indeksów.
    Normalne wynikają z uzgodnionego obiegu. Odwróconych ścian nie zgadujemy.
    Wynik determinuje kolejność identyfikatorów, nie kolejność wejścia.
    """
    xyz = np.asarray(wierzcholki, dtype=float)
    if xyz.ndim != 2 or xyz.shape[1] != 3 or not np.isfinite(xyz).all() or not sciany:
        raise ValueError('Nieprawidłowa lub pusta topologia.')
    if any(not isinstance(s, str) or not s for s in sciany):
        raise ValueError('Identyfikatory ścian muszą być niepustymi napisami.')
    bazowe, obiegi = {}, defaultdict(list)
    for s, indeksy in sorted(sciany.items()):
        ids = tuple(indeksy)
        if (len(ids) < 3 or any(type(i) is not int or not 0 <= i < len(xyz) for i in ids)
                or len(set(ids)) != len(ids)):
            raise ValueError(f'Nieprawidłowy obieg ściany {s}.')
        start = ids.index(min(ids))
        ids = ids[start:] + ids[:start]
        p = xyz[list(ids)]
        rel = p - p[0]
        n = np.cross(rel, np.roll(rel, -1, axis=0)).sum(axis=0)
        if np.linalg.norm(n) <= TOL_MM**2:
            raise ValueError(f'Zerowe pole ściany {s}.')
        n /= np.linalg.norm(n)
        if np.max(np.abs(rel @ n)) > TOL_MM:
            raise ValueError(f'Ściana {s} nie jest płaska.')
        u = p[1] - p[0]
        u -= n * (u @ n)
        if np.linalg.norm(u) <= TOL_MM:
            raise ValueError(f'Zerowa krawędź ściany {s}.')
        u /= np.linalg.norm(u)
        bazowe[s] = Rama(p[0], u, np.cross(n, u))
        for a,b in zip(ids, ids[1:] + ids[:1]):
            if np.linalg.norm(xyz[b]-xyz[a]) <= TOL_MM:
                raise ValueError(f'Zerowa krawędź ściany {s}.')
            obiegi[tuple(sorted((a,b)))].append((s,a,b))
    lacza, brzegi = {}, []
    for k, wpisy in sorted(obiegi.items()):
        if len(wpisy) == 1:
            brzegi.append(k)
        elif len(wpisy) != 2:
            raise ValueError(f'Krawędź {k} ma więcej niż dwie ściany.')
        else:
            (s,a,b),(t,c,d) = wpisy
            if (a,b) != (d,c):
                raise ValueError(f'Niezgodna orientacja ścian {s}, {t}.')
            # Walidujemy również krawędzie wybrane przez użytkownika na szwy.
            przez_krawedz(bazowe[s], *xyz[list(k)], bazowe[t].normalna)
            lacza[k] = (s,t)
    priorytety = dict(priorytety or {})
    szwy = set(szwy)
    if (set(priorytety) | szwy) - set(lacza):
        raise ValueError('Wskazano nieistniejące połączenie wewnętrzne.')
    if any(not isfinite(p) for p in priorytety.values()):
        raise ValueError('Priorytet musi być skończony.')
    rodzic = {s:s for s in bazowe}
    def korzen(s):
        while rodzic[s] != s:
            rodzic[s] = rodzic[rodzic[s]]
            s = rodzic[s]
        return s
    drzewo, sasiedzi = set(), defaultdict(list)
    for k in sorted(lacza, key=lambda k: (-priorytety.get(k, 0), k)):
        if k in szwy:
            continue
        s,t = lacza[k]
        a,b = korzen(s),korzen(t)
        if a != b:
            rodzic[max(a,b)] = min(a,b)
            drzewo.add(k)
            sasiedzi[s].append((t,k))
            sasiedzi[t].append((s,k))
    ramy, wyspy = {}, {}
    for s in sorted(bazowe):
        if s in ramy:
            continue
        ramy[s], wyspy[s] = bazowe[s], s
        kolejka = deque([s])
        while kolejka:
            a = kolejka.popleft()
            for b,k in sorted(sasiedzi[a]):
                if b not in ramy:
                    ramy[b] = przez_krawedz(ramy[a], *xyz[list(k)], bazowe[b].normalna)
                    wyspy[b] = s
                    kolejka.append(b)
    wynik = []
    for k,(s,t) in sorted(lacza.items()):
        if k in szwy:
            wynik.append(Polaczenie(k,(s,t),'szew_reczny'))
            continue
        przewidywana = przez_krawedz(ramy[s], *xyz[list(k)], bazowe[t].normalna)
        d,kat = rozbieznosc_ram(przewidywana,ramy[t])
        stan = 'ciagle' if d <= TOL_MM and kat <= TOL_KAT else 'szew_auto'
        if k in drzewo and stan != 'ciagle':
            raise ValueError('Błąd przenoszenia ramy w drzewie atlasu.')
        wynik.append(Polaczenie(k,(s,t),stan,d,kat))
    return Atlas(ramy,wyspy,tuple(wynik),tuple(brzegi))


def nakladanie_rozwiniecia(atlas, wierzcholki, sciany):
    """Pary nakładających się ścian jednej wyspy i pole wspólne [mm²].

    Styk po krawędzi nie jest nakładaniem. Osobne wyspy mają niezależne UV.
    Odrzuca nieprawidłowe kontury, nie wybiera alternatywnego lasu.
    """
    from shapely import set_precision
    from shapely.geometry import Polygon
    from itertools import combinations
    xyz = np.asarray(wierzcholki, dtype=float)
    kontury = {}
    for s in sorted(sciany):
        p = Polygon(atlas.ramy[s].lokalne(xyz[list(sciany[s])])[:, :2])
        if not p.is_valid or p.area <= TOL_MM**2:
            raise ValueError(f'Nieprawidłowy kontur rozwinięcia ściany {s}.')
        # Uzgodnienie UV usuwa fałszywe nakładanie na wspólnej krawędzi
        # po sztywnym obrocie bryły, zgodnie z siatką atlasu bryłowego.
        kontury[s] = set_precision(p, 1e-8)
    wynik = []
    for a,b in combinations(kontury,2):
        if atlas.wyspy[a] == atlas.wyspy[b]:
            pole = kontury[a].intersection(kontury[b]).area
            if pole > TOL_MM**2:
                wynik.append((a,b,float(pole)))
    return tuple(wynik)
