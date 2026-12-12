# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Kontrola poprawności siatki: topologia, orientacja, objętość, samoprzecięcia.

Moduł nie zależy od FreeCAD. Wszystkie funkcje przyjmują siatkę indeksowaną:
lista punktów (x, y, z) oraz lista trójkątów (a, b, c) lub (a, b, c, znacznik).
"""
import math as m
from collections import defaultdict

if __package__:
    from .komunikaty import Blad, QT_TRANSLATE_NOOP
else:
    from komunikaty import Blad, QT_TRANSLATE_NOOP

BLAD_TOPOLOGII = QT_TRANSLATE_NOOP('SurfaceStudio', 'The source or resulting mesh is not closed and consistently oriented. Operation stopped; the source was kept.')


def _ode(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def sprawdz_topologie(punkty, trojkaty):
    """Zwraca objętość; zgłasza ValueError przy nieszczelnej lub źle zorientowanej siatce.

    Każda krawędź musi wystąpić dokładnie dwa razy, raz w każdym kierunku —
    to jednocześnie warunek szczelności i spójnej orientacji.
    """
    krawedzie = {}
    objetosc = 0.
    for t in trojkaty:
        a, b, c = t[0], t[1], t[2]
        x, y, z = punkty[a], punkty[b], punkty[c]
        if m.hypot(*_cross(_ode(y, x), _ode(z, x))) < 1e-12:
            raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Degenerate mesh triangle.'))
        objetosc += _dot(x, _cross(y, z)) / 6
        for i, j in ((a, b), (b, c), (c, a)):
            klucz = (i, j) if i < j else (j, i)
            n, s = krawedzie.get(klucz, (0, 0))
            krawedzie[klucz] = (n + 1, s + (1 if i < j else -1))
    if not krawedzie or any(n != 2 or s != 0 for n, s in krawedzie.values()):
        raise Blad(BLAD_TOPOLOGII)
    if objetosc <= 1e-10:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The mesh does not have a positive volume.'))
    return objetosc


# ---------------------------------------------------------------- samoprzecięcia

def samoprzeciecia(punkty, trojkaty, limit=20, raport=None):
    """Lista par trójkątów, które się przecinają (najwyżej `limit` par).

    Pary sąsiadujące (wspólny wierzchołek) pomijamy: zagięcia lokalne wykrywa
    kontrola orientacji przy generowaniu. Każdą parę testujemy raz — w komórce
    siatki przestrzennej zawierającej róg wspólnej części ich prostopadłościanów.
    """
    if not trojkaty:
        return []
    pary = _kandydaci_numpy(punkty, trojkaty, raport)
    if pary is not None:
        wynik = []
        for licznik, (a, b) in enumerate(pary):
            if raport and licznik % 20000 == 0:
                raport(.5 + .5 * licznik / max(1, len(pary)))
            if przecinaja_sie([punkty[i] for i in trojkaty[a][:3]], [punkty[i] for i in trojkaty[b][:3]]):
                wynik.append((a, b))
                if len(wynik) >= limit:
                    break
        return wynik
    pudla = [_pudlo(punkty, t) for t in trojkaty]
    bok = _bok_komorki(punkty, trojkaty)
    komorki = defaultdict(list)
    for n, (lo, hi) in enumerate(pudla):
        for k in _komorki_pudla(lo, hi, bok):
            komorki[k].append(n)
    wynik = []
    for licznik, (k, lista) in enumerate(komorki.items()):
        if raport and licznik % 2000 == 0:
            raport(licznik / len(komorki))
        _testuj_komorke(k, lista, punkty, trojkaty, pudla, bok, wynik, limit)
        if len(wynik) >= limit:
            break
    return wynik


def _kandydaci_numpy(punkty, trojkaty, raport=None, blok=4000):
    """Pary do dokładnego testu: wspólne prostopadłościany, bez wspólnych
    wierzchołków, trójkąty leżące po obu stronach swoich płaszczyzn.

    numpy jest częścią FreeCAD; tu służy tylko do odsiania par. Decyzję
    podejmuje ta sama funkcja przecinaja_sie co w ścieżce bez numpy.
    """
    try:
        import numpy as np
    except ImportError:
        return None
    P = np.asarray(punkty, dtype=float)
    T = np.asarray([t[:3] for t in trojkaty], dtype=np.int64)
    V = P[T]                                    # (n, 3 wierzchołki, 3 współrzędne)
    lo, hi = V.min(axis=1), V.max(axis=1)
    N = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-300)[:, None]
    D = np.einsum('ij,ij->i', N, V[:, 0])
    bok = _bok_komorki(punkty, trojkaty)
    klucze, tr = _rozklad_na_komorki(np, lo, hi, bok)
    kolej = np.argsort(klucze, kind='stable')
    klucze, tr = klucze[kolej], tr[kolej]
    koniec_grupy = np.searchsorted(klucze, klucze, side='right')
    wynik = []
    for start in range(0, len(klucze), blok * 8):
        if raport:
            raport(.5 * start / len(klucze))
        I, J, K = _pary_w_komorkach(np, klucze, tr, koniec_grupy, start, min(start + blok * 8, len(klucze)))
        maska = np.all((lo[I] <= hi[J]) & (lo[J] <= hi[I]), axis=1)
        # Każdą parę testujemy raz: w komórce rogu wspólnej części prostopadłościanów.
        maska &= _klucz(np, np.floor(np.maximum(lo[I], lo[J]) / bok).astype(np.int64)) == K
        I, J = I[maska], J[maska]
        wspolne = (T[I][:, :, None] == T[J][:, None, :]).any(axis=(1, 2))
        I, J = I[~wspolne], J[~wspolne]
        maska = _po_obu_stronach(np, V, N, D, I, J) & _po_obu_stronach(np, V, N, D, J, I)
        I, J = I[maska], J[maska]
        # Dalsze odrzucanie par wyłącznie na podstawie rozłącznych rzutów.
        # Dokładny test oraz jego tolerancje pozostają bez zmian.
        maska = _nakladaja_sie_rzuty(np, V, N, I, J)
        wynik.extend(zip(I[maska].tolist(), J[maska].tolist()))
    return wynik


def _nakladaja_sie_rzuty(np, V, N, I, J):
    """Konserwatywny filtr: rozłączne rzuty dowodzą braku przecięcia.

    Osie leżą w płaszczyznach trójkątów, prostopadle do ich krawędzi.
    Obliczenia w układzie lokalnym i zapas numeryczny chronią pary bliskie styku.
    Nie zastępuje testu dokładnego; nie zmienia siatki ani limitu.
    """
    wynik = np.ones(len(I), dtype=bool)
    for start in range(0, len(I), 16384):
        koniec = min(start + 16384, len(I))
        a, b = I[start:koniec], J[start:koniec]
        poczatek = V[a, :1, :]
        A, B = V[a] - poczatek, V[b] - poczatek
        # Zapas skalowany także przez współrzędne globalne (utrata cyfr przy odejmowaniu).
        tol = 1e-10 * np.maximum(1., np.maximum(np.abs(V[a]).max(axis=(1, 2)),
                                               np.abs(V[b]).max(axis=(1, 2))))
        aktywne = np.arange(len(a))
        for K, n in ((A, N[a]), (B, N[b])):
            for i in range(3):
                if not len(aktywne): break
                os = np.cross(n[aktywne], K[aktywne, (i+1)%3] - K[aktywne, i])
                dl = np.linalg.norm(os, axis=1)
                ra = np.einsum('kvj,kj->kv', A[aktywne], os)
                rb = np.einsum('kvj,kj->kv', B[aktywne], os)
                prog = tol[aktywne] * dl
                rozlaczne = (ra.max(axis=1) + prog < rb.min(axis=1)) | (rb.max(axis=1) + prog < ra.min(axis=1))
                # Zerowa lub nieoznaczona oś nie stanowi dowodu rozłączności.
                rozlaczne &= (dl > 1e-15) & np.isfinite(dl)
                wynik[start + aktywne[rozlaczne]] = False
                aktywne = aktywne[~rozlaczne]
    return wynik


def _klucz(np, c):
    """Jedna liczba całkowita z indeksów komórki (zakres ±2^20 na oś)."""
    c = c + (1 << 20)
    return (c[:, 0] << 42) | (c[:, 1] << 21) | c[:, 2]


def _rozklad_na_komorki(np, lo, hi, bok):
    """Para (klucz komórki, trójkąt) dla każdej komórki nakrytej prostopadłościanem."""
    c0 = np.floor(lo / bok).astype(np.int64)
    ile = np.floor(hi / bok).astype(np.int64) - c0 + 1
    liczba = ile.prod(axis=1)
    tr = np.repeat(np.arange(len(lo)), liczba)
    lokalny = np.arange(liczba.sum()) - np.repeat(np.cumsum(liczba) - liczba, liczba)
    nz, ny = ile[tr, 2], ile[tr, 1]
    przes = np.stack([lokalny // (ny * nz), (lokalny // nz) % ny, lokalny % nz], axis=1)
    return _klucz(np, c0[tr] + przes), tr


def _pary_w_komorkach(np, klucze, tr, koniec_grupy, start, koniec):
    """Wszystkie pary w obrębie tej samej komórki dla pozycji start..koniec-1."""
    poz = np.arange(start, koniec)
    ile = koniec_grupy[poz] - poz - 1
    I_poz = np.repeat(poz, ile)
    przes = np.arange(ile.sum()) - np.repeat(np.cumsum(ile) - ile, ile)
    return tr[I_poz], tr[I_poz + 1 + przes], klucze[I_poz]


def _po_obu_stronach(np, V, N, D, I, J, eps=1e-12):
    """Czy wierzchołki trójkątów J nie leżą wszystkie ściśle po jednej stronie płaszczyzny I."""
    s = np.einsum('kvj,kj->kv', V[J], N[I]) - D[I][:, None]
    return ~((s > eps).all(axis=1) | (s < -eps).all(axis=1))


def _pudlo(punkty, t):
    a, b, c = punkty[t[0]], punkty[t[1]], punkty[t[2]]
    return (tuple(min(a[i], b[i], c[i]) for i in range(3)), tuple(max(a[i], b[i], c[i]) for i in range(3)))


def _bok_komorki(punkty, trojkaty):
    """Bok komórki ≈ 2 × mediana krawędzi — mało trójkątów na komórkę, mało komórek na trójkąt."""
    probka = trojkaty[::max(1, len(trojkaty) // 2000)]
    dlugosci = sorted(m.dist(punkty[t[0]], punkty[t[1]]) for t in probka)
    return max(2 * dlugosci[len(dlugosci) // 2], 1e-6)


def _komorki_pudla(lo, hi, bok):
    zakresy = [range(m.floor(lo[i] / bok), m.floor(hi[i] / bok) + 1) for i in range(3)]
    return ((i, j, k) for i in zakresy[0] for j in zakresy[1] for k in zakresy[2])


def _testuj_komorke(k, lista, punkty, trojkaty, pudla, bok, wynik, limit):
    for x in range(len(lista)):
        a = lista[x]
        ta, (alo, ahi) = trojkaty[a], pudla[a]
        for y in range(x + 1, len(lista)):
            b = lista[y]
            tb, (blo, bhi) = trojkaty[b], pudla[b]
            if any(alo[i] > bhi[i] or blo[i] > ahi[i] for i in range(3)):
                continue
            rog = tuple(m.floor(max(alo[i], blo[i]) / bok) for i in range(3))
            if rog != k or set(ta[:3]) & set(tb[:3]):
                continue
            if przecinaja_sie([punkty[i] for i in ta[:3]], [punkty[i] for i in tb[:3]]):
                wynik.append((a, b))
                if len(wynik) >= limit:
                    return


def przecinaja_sie(t1, t2, eps=1e-12):
    """Test przecięcia dwóch trójkątów (Möller 1997, z przypadkiem współpłaszczyznowym)."""
    d2 = _odleglosci(t1, t2)
    if d2 is None:
        return False
    d1 = _odleglosci(t2, t1)
    if d1 is None:
        return False
    if all(abs(d) <= eps for d in d1):
        return _wspolplaszczyznowe(t1, t2)
    n1 = _normalna(t1)
    n2 = _normalna(t2)
    kier = _cross(n1, n2)
    os = max(range(3), key=lambda i: abs(kier[i]))
    przedzial1 = _przedzial([p[os] for p in t1], d1)
    przedzial2 = _przedzial([p[os] for p in t2], d2)
    return przedzial1[0] <= przedzial2[1] and przedzial2[0] <= przedzial1[1]


def _normalna(t):
    return _cross(_ode(t[1], t[0]), _ode(t[2], t[0]))


def _odleglosci(t_plaszczyzna, t):
    """Odległości wierzchołków t od płaszczyzny; None, gdy wszystkie po jednej stronie."""
    n = _normalna(t_plaszczyzna)
    dl = m.sqrt(_dot(n, n))
    if dl < 1e-300:
        return None
    d = [_dot(n, _ode(p, t_plaszczyzna[0])) / dl for p in t]
    d = [0. if abs(x) < 1e-12 else x for x in d]
    if all(x > 0 for x in d) or all(x < 0 for x in d):
        return None
    return d


def _przedzial(rzuty, d):
    """Odcinek przecięcia trójkąta z płaszczyzną drugiego, rzutowany na oś prostej przecięcia."""
    punkty = []
    for i in range(3):
        j = (i + 1) % 3
        if d[i] == 0:
            punkty.append(rzuty[i])
        if d[i] * d[j] < 0:
            punkty.append(rzuty[i] + (rzuty[j] - rzuty[i]) * d[i] / (d[i] - d[j]))
    return min(punkty), max(punkty)


def _wspolplaszczyznowe(t1, t2):
    """Trójkąty w jednej płaszczyźnie: test w rzucie na płaszczyznę główną."""
    n = _normalna(t1)
    os = max(range(3), key=lambda i: abs(n[i]))
    a, b = [i for i in range(3) if i != os]
    p = [(q[a], q[b]) for q in t1]
    r = [(q[a], q[b]) for q in t2]
    for i in range(3):
        for j in range(3):
            if _odcinki_2d(p[i], p[(i + 1) % 3], r[j], r[(j + 1) % 3]):
                return True
    return _w_trojkacie_2d(p[0], r) or _w_trojkacie_2d(r[0], p)


def _orient_2d(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _odcinki_2d(p1, p2, q1, q2):
    d1, d2 = _orient_2d(q1, q2, p1), _orient_2d(q1, q2, p2)
    d3, d4 = _orient_2d(p1, p2, q1), _orient_2d(p1, p2, q2)
    return d1 * d2 < 0 and d3 * d4 < 0


def _w_trojkacie_2d(p, t):
    s = [_orient_2d(t[i], t[(i + 1) % 3], p) for i in range(3)]
    return all(x > 0 for x in s) or all(x < 0 for x in s)
