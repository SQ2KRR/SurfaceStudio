# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Molet dokładny na płaskiej i walcowej ścianie istniejącej bryły.

Siatka próbkująca (krok ≤ podziałka/8) zaokrągla krawędzie zębów i daje setki tysięcy
trójkątów. Tutaj każdy trójkąt teselacji ściany jest rozwijany na płaszczyznę (x wzdłuż
obwodu lub osi e1, z wzdłuż osi walca lub e2, w mm) i cięty liniami załamań profilu
(moletowanie.Rodzina) oraz granicami obwiedni rodzin (moletowanie.podziel_komorke).
W każdym kawałku wysokość jest liniowa, więc wartości w wierzchołkach odtwarzają
profil dokładnie. Nowe wierzchołki wracają na ścianę przez współrzędne barycentryczne
i rzut na powierzchnię. Złącza T z sąsiednimi trójkątami (także niewybranych ścian)
naprawia napraw_t, więc siatka pozostaje szczelna.

Wybieg przy brzegu ściany: min(profil, h · odległość / margines) — jak faza wybiegu
moletu toczonego. Odległość od brzegu jest liczona euklidesowo dla każdego wierzchołka
(siatka.odleglosci_dokladne), ale w kawałku między wierzchołkami faza jest liniowa,
więc w pasie wybiegu profil jest dokładny tylko w przybliżeniu.
"""
import math as m
from collections import defaultdict

try:
    from . import moletowanie as mol
except ImportError:
    import moletowanie as mol

EPS_SCALANIA = 2e-6   # mm; jak moletowanie.Indeks
KROK_BAZOWY = 4       # krok trójkątów bazowych w podziałkach; pomiar: 1,5 → 81 tys., 3 → 61 tys., 6 → 51 tys. trójkątów (RGE Ø30×20)


def obslugiwany(p, rodzaj):
    """Czy dla tej ściany i parametrów można zbudować molet dokładny."""
    return (p.get('wzor') in mol.TYPY and not p.get('wzor2') and rodzaj in ('Plane', 'Cylinder')
            and p.get('molet_dokladny', True) and p.get('maska') is None and p.get('maska_szkic') is None
            and not p.get('strefy'))


class Rozwiniecie:
    """Ściana → płaszczyzna (x, z) w mm i z powrotem (punkt rozwinięcia → kierunek osiowy)."""

    def __init__(self, r, p, q0, n0):
        self.walec = r['rodzaj'] == 'Cylinder'
        skos = m.radians(float(p.get('skos', 0)))
        self.cos, self.sin = m.cos(skos), m.sin(skos)
        if self.walec:
            self.os = _jedn(r['os'])
            self.srodek = tuple(r['srodek'])
            self.R = float(r['promien'])
            rad = self._radialny(q0)
            self.e1 = _jedn(rad)
            self.e2 = _cross(self.os, self.e1)
            self.obwod = m.tau * self.R
        else:
            baza = (1., 0., 0.) if abs(n0[0]) < .9 else (0., 1., 0.)
            self.e1 = _jedn(_ode(baza, _razy(n0, _dot(baza, n0))))
            self.e2 = _cross(n0, self.e1)
            self.q0 = q0
            self.obwod = 0.

    def _radialny(self, q):
        w = _ode(q, self.srodek)
        return _ode(w, _razy(self.os, _dot(w, self.os)))

    def xz(self, q):
        if self.walec:
            w = self._radialny(q)
            x = self.R * m.atan2(_dot(w, self.e2), _dot(w, self.e1))
            return x, _dot(_ode(q, self.srodek), self.os)
        w = _ode(q, self.q0)
        x, z = _dot(w, self.e1), _dot(w, self.e2)
        # Skos płaszczyzny: obrót układu (na walcu liczba zębów musi zostać całkowita, więc bez skosu).
        return self.cos * x + self.sin * z, -self.sin * x + self.cos * z


def pole_moletu(p, rozw, z_min, z_max):
    """moletowanie.Pole bez wybiegu bocznego; strefa wzdłuż z, wybieg robi odległość od brzegu."""
    dl = max(z_max - z_min, 1e-6)
    szer = rozw.obwod if rozw.walec else 1e6
    rodziny, laczenie, opis, h = mol.rodziny_typu(p['wzor'], p, szer, rozw.walec)
    wklesly = p['kierunek'] == 'wklesly'
    gotowe = [mol.Rodzina(ax, az, mol.odwroc_profil(prof, h) if wklesly else prof) for ax, az, prof in rodziny]
    if wklesly and laczenie != 'jeden':
        laczenie = 'max' if laczenie == 'min' else 'min'
    wezly_z = mol.rampa(dl, h, 0., p.get('strefa_od', 0.), p.get('strefa_do', 1.), p.get('strefa_pas', .05))
    return mol.Pole(gotowe, laczenie, wezly_z, None), opis, h


def potnij_trojkat(wielokat, pole):
    """Wielokąt (trójkąt w rozwinięciu) → kawałki z liniową wysokością."""
    kawalki = [wielokat]
    for r in pole.rodziny:
        nowe = []
        for w in kawalki:
            lo, hi = mol.zakres(w, r.ax, r.az)
            nowe.extend(mol.potnij(w, r.ax, r.az, r.wartosci_linii(lo + mol.EPS, hi - mol.EPS)))
        kawalki = nowe
    wezly = [t for t, _ in pole.wezly_z[1:-1]]
    if wezly:
        kawalki = mol.potnij_wszystkie(kawalki, 0., 1., wezly)
    wynik = []
    for w in kawalki:
        wynik.extend(c for c, _ in mol.podziel_komorke(w, pole))
    return wynik


class Scalanie:
    """Indeks punktów 3D łączący punkty bliższe niż EPS_SCALANIA."""

    def __init__(self, punkty):
        self.punkty = list(punkty)
        self.kosze = defaultdict(list)
        for i, q in enumerate(self.punkty):
            self.kosze[self._kosz(q)].append(i)

    def _kosz(self, q):
        return tuple(round(c / (10 * EPS_SCALANIA)) for c in q)

    def id(self, q):
        k = self._kosz(q)
        for d in ((0, 0, 0),) + tuple((i, j, l) for i in (-1, 0, 1) for j in (-1, 0, 1) for l in (-1, 0, 1) if (i, j, l) != (0, 0, 0)):
            for n in self.kosze.get((k[0] + d[0], k[1] + d[1], k[2] + d[2]), ()):
                if max(abs(a - b) for a, b in zip(self.punkty[n], q)) <= EPS_SCALANIA:
                    return n
        self.punkty.append(tuple(q))
        self.kosze[k].append(len(self.punkty) - 1)
        return len(self.punkty) - 1


def zastap_region(pts, t, w, r, p, odl, rzut, n0, odl_max):
    """Trójkąty regionu w → trójkąty wyrównane do zębów. Zwraca (punkty, trójkąty, wysokości, opis).

    wysokosci: {indeks punktu: (h, odległość od brzegu)} dla punktów regionu."""
    reg = [tr for tr in t if tr[3] == w]
    q0 = pts[reg[0][0]]
    wlasne = {e for tr in reg for e in _kraw(tr[:3])}
    rozw = Rozwiniecie(r, p, q0, n0)
    xz = {i: rozw.xz(pts[i]) for tr in reg for i in tr[:3]}
    zs = [v[1] for v in xz.values()]
    pole, opis, h = pole_moletu(p, rozw, min(zs), max(zs))
    z0 = min(zs)
    indeks = Scalanie(pts)
    nowe_t, wysokosci = [], {}
    for a, b, c, _ in reg:
        rog = [xz[a], xz[b], xz[c]]
        if rozw.walec:
            # Trójkąt przecinający szew kąta: x pozostałych wierzchołków blisko pierwszego.
            rog = [(x - rozw.obwod * round((x - rog[0][0]) / rozw.obwod), z) for x, z in rog]
        wiel = [(x, z - z0) for x, z in rog]
        if mol.pole_wielokata(wiel) < 0:
            wiel = wiel[::-1]
            odwrocony = True
        else:
            odwrocony = False
        d = [odl.get(i, odl_max) for i in (a, b, c)]   # poza obliczonym pasem: daleko od brzegu
        # Punkty na krawędzi z inną ścianą zostają na cięciwie — inaczej sąsiad (z jego prostą
        # krawędzią) nie rozpoznałby ich w napraw_t i siatka nie byłaby szczelna.
        brzegowe = [(y, x) not in wlasne for x, y in ((b, c), (c, a), (a, b))]   # naprzeciw a, b, c
        def punkt(x, z):
            l = _barycentryczne(wiel, (x, z))
            if odwrocony:
                l = l[::-1]
            q = _kombinacja([pts[a], pts[b], pts[c]], l)
            na_brzegu = any(br and abs(li) < 1e-9 for br, li in zip(brzegowe, l))
            i = indeks.id(rzut(q) if rzut and not na_brzegu else q)
            wysokosci[i] = (pole(x, z), sum(li * di for li, di in zip(l, d)))
            return i
        for kawalek in potnij_trojkat(wiel, pole):
            idx = mol.oczysc_petle([punkt(x, z) for x, z in kawalek])
            if len(idx) < 3:
                continue
            for tr in wachlarz(kawalek, idx, punkt):
                nowe_t.append((*(tr[::-1] if odwrocony else tr), w))
    reszta = [tr for tr in t if tr[3] != w]
    return indeks.punkty, reszta + nowe_t, wysokosci, dict(opis, glebokosc=round(h, 4))


def wachlarz(kawalek, idx, punkt):
    """Trójkąty wielokąta wypukłego. Gdy wierzchołek wachlarza leży na prostej innego boku
    (punkty cięcia współliniowe), trójkąt byłby zerowy i zostawiłby dziurę — wtedy wachlarz
    od środka wielokąta (wysokość w środku jest dokładna, bo kawałek jest liniowy)."""
    if len(kawalek) == len(idx) and all(abs(mol.pole_wielokata([kawalek[0], kawalek[k], kawalek[k + 1]])) > 1e-12
                                        for k in range(1, len(kawalek) - 1)):
        return [(idx[0], idx[k], idx[k + 1]) for k in range(1, len(idx) - 1)]
    sx = sum(x for x, _ in kawalek) / len(kawalek)
    sz = sum(z for _, z in kawalek) / len(kawalek)
    s = punkt(sx, sz)
    return [(s, idx[k], idx[(k + 1) % len(idx)]) for k in range(len(idx)) if len({s, idx[k], idx[(k + 1) % len(idx)]}) == 3]


def napraw_t(pts, t, srodki=None):
    """Wstawia wierzchołki leżące na krawędzi sąsiada (złącza T), aż każda krawędź ma parę.

    pts jest uzupełniane o środki trójkątów podzielonych na więcej niż jednej krawędzi;
    srodki (słownik) dostaje {nowy indeks: (a, b, c)} — do interpolacji wysokości."""
    srodki = {} if srodki is None else srodki
    for _ in range(4):
        skierowane = {(a, b) for tr in t for a, b in _kraw(tr[:3])}
        osamotnione = [(a, b) for a, b in skierowane if (b, a) not in skierowane]
        if not osamotnione:
            return t
        kandydaci = {i for e in osamotnione for i in e}
        siatka = defaultdict(list)
        krok = max(max(_dl(pts[a], pts[b]) for a, b in osamotnione), 1e-6)
        for i in kandydaci:
            siatka[tuple(m.floor(c / krok) for c in pts[i])].append(i)
        na_krawedzi = {}
        for a, b in osamotnione:
            punkty = []
            pa, pb = pts[a], pts[b]
            dl = _dl(pa, pb)
            ka, kb = (tuple(m.floor(c / krok) for c in q) for q in (pa, pb))
            for kx in range(min(ka[0], kb[0]) - 1, max(ka[0], kb[0]) + 2):
                for ky in range(min(ka[1], kb[1]) - 1, max(ka[1], kb[1]) + 2):
                    for kz in range(min(ka[2], kb[2]) - 1, max(ka[2], kb[2]) + 2):
                        for i in siatka.get((kx, ky, kz), ()):
                            if i in (a, b):
                                continue
                            s = _dot(_ode(pts[i], pa), _ode(pb, pa)) / (dl * dl)
                            if 1e-9 < s < 1 - 1e-9 and _dl(pts[i], _kombinacja([pa, pb], (1 - s, s))) < 5e-6:
                                punkty.append((s, i))
            if punkty:
                na_krawedzi[(a, b)] = [i for _, i in sorted(punkty)]
        if not na_krawedzi:
            return t
        nowe = []
        for tr in t:
            a, b, c, w = tr
            petla = []
            for x, y in ((a, b), (b, c), (c, a)):
                petla.append(x)
                petla.extend(na_krawedzi.get((x, y), ()))
            if len(petla) == 3:
                nowe.append(tr)
                continue
            podzielone = sum((x, y) in na_krawedzi for x, y in ((a, b), (b, c), (c, a)))
            if podzielone == 1:
                # Wachlarz od wierzchołka naprzeciw jedynej podzielonej krawędzi.
                start = next(k for k, x in enumerate(petla) if x in (a, b, c)
                             and petla[k - 1] in (a, b, c) and petla[(k + 1) % len(petla)] in (a, b, c))
                petla = petla[start:] + petla[:start]
                nowe.extend((petla[0], petla[k], petla[k + 1], w) for k in range(1, len(petla) - 1))
                continue
            # Kilka podzielonych krawędzi: wachlarz od środka (z wierzchołka byłyby trójkąty zerowe).
            pts.append(_kombinacja([pts[a], pts[b], pts[c]], (1 / 3, 1 / 3, 1 / 3)))
            s = len(pts) - 1
            srodki[s] = (a, b, c)
            nowe.extend((s, petla[k], petla[(k + 1) % len(petla)], w) for k in range(len(petla)))
        t = nowe
    return t


# ---------------------------------------------------------------- pomocnicze

def _ode(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _razy(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _dl(a, b): return m.dist(a, b)
def _kraw(t): return ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))


def _jedn(a):
    n = m.hypot(*a)
    return (a[0] / n, a[1] / n, a[2] / n)


def _kombinacja(punkty, wagi):
    return tuple(sum(w * q[k] for w, q in zip(wagi, punkty)) for k in range(3))


def _barycentryczne(tr, q):
    (x1, z1), (x2, z2), (x3, z3) = tr
    det = (z2 - z3) * (x1 - x3) + (x3 - x2) * (z1 - z3)
    l1 = ((z2 - z3) * (q[0] - x3) + (x3 - x2) * (q[1] - z3)) / det
    l2 = ((z3 - z1) * (q[0] - x3) + (x1 - x3) * (q[1] - z3)) / det
    return (l1, l2, 1 - l1 - l2)
