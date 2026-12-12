# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Podział siatki ściany w numpy: ten sam algorytm co siatka.podziel, operacje na całych tablicach.

Pomiar 0.8.0: 66–80% czasu reliefu zajmował podział w czystym Pythonie (miliony wywołań
funkcji wektorowych na krotkach). Tu każda runda to kilkanaście operacji tablicowych.

Różnica względem wersji czystej: zamiany przekątnych są wykonywane partiami (w jednym
przebiegu każdy trójkąt bierze udział w co najwyżej jednej zamianie), więc triangulacja
może się nieznacznie różnić od sekwencyjnej. Niezmienniki są te same: szczelność, wspólne
krawędzie z sąsiednimi ścianami, krok ≤ zadany, brak odwróconych trójkątów (testy).
"""
import numpy as np

if __package__:
    from .komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP
else:
    from komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP

ROG = np.cos(np.radians(12))   # zamiany tylko w prawie płaskich parach (jak w siatka.odwracaj)
KRAWEDZIE = ((0, 1), (1, 2), (2, 0))


def klucze(a, b, n):
    """Klucz krawędzi niezależny od kierunku."""
    return np.minimum(a, b).astype(np.int64) * n + np.maximum(a, b)


def najdluzsze(P, T):
    """Indeks lokalny (0, 1, 2) najdłuższej krawędzi; remis rozstrzyga klucz, jak w wersji czystej."""
    n = len(P)
    dl = np.stack([np.linalg.norm(P[T[:, i]] - P[T[:, j]], axis=1) for i, j in KRAWEDZIE], 1)
    kl = np.stack([klucze(T[:, i], T[:, j], n) for i, j in KRAWEDZIE], 1)
    # Długość liczona z tych samych dwóch punktów jest identyczna w obu sąsiednich trójkątach,
    # więc remis rozstrzygnięty kluczem daje ten sam wybór po obu stronach krawędzi.
    kandydat = dl == dl.max(1, keepdims=True)
    return np.where(kandydat, kl, -1).argmax(1), dl, kl


def domknij(T, lokalna, kl, dziel):
    """Domknięcie najdłuższej krawędzi wyłącznie w wybranych regionach."""
    najdl = kl[np.arange(len(T)), lokalna]
    while True:
        dotknieta = (T[:, 3] > 0) & np.isin(kl, dziel).any(1)
        nowe = np.setdiff1d(najdl[dotknieta], dziel)
        if not len(nowe):
            return dziel
        dziel = np.union1d(dziel, nowe)


def nowe_punkty(P, T, kl, dziel, rzuty):
    """Środki zaznaczonych krawędzi; rzut na powierzchnię regionu, do którego krawędź należy."""
    n = len(P)
    a, b = dziel // n, dziel % n
    srodki = (P[a] + P[b]) * .5
    if rzuty:
        wybrane = T[:, 3] > 0
        kl_w, reg = kl[wybrane].ravel(), np.repeat(T[wybrane, 3], 3)
        kl_u, pierwszy = np.unique(kl_w, return_index=True)
        poz = np.searchsorted(kl_u, dziel)
        poz = np.minimum(poz, len(kl_u) - 1)
        region = np.where(kl_u[poz] == dziel, reg[pierwszy][poz], 0)
        for w, rzut in rzuty.items():
            for i in np.nonzero(region == w)[0]:
                srodki[i] = rzut(tuple(srodki[i]))
    return srodki


def ctg(P, a, b, c):
    """Cotangens kąta przy a w trójkątach (a, b, c)."""
    u, v = P[b] - P[a], P[c] - P[a]
    return (u * v).sum(1) / np.maximum(np.linalg.norm(np.cross(u, v), axis=1), 1e-300)


def odwracaj(P, T, przebiegi=40):
    """Zamiany przekątnych wg warunku Delaunaya, partiami bez konfliktów, tylko w obrębie regionu."""
    n = len(P)
    for _ in range(przebiegi):
        R = np.nonzero(T[:, 3] > 0)[0]
        if not len(R):
            return T
        u = np.concatenate([T[R, i] for i, _ in KRAWEDZIE])
        v = np.concatenate([T[R, j] for _, j in KRAWEDZIE])
        przec = np.concatenate([T[R, (j + 1) % 3] for _, j in KRAWEDZIE])
        tr = np.tile(R, 3)
        skier = u.astype(np.int64) * n + v
        odwr = v.astype(np.int64) * n + u
        rzad = np.argsort(skier)
        poz = np.searchsorted(skier[rzad], odwr)
        poz = np.minimum(poz, len(rzad) - 1)
        para = rzad[poz]
        ok = (skier[para] == odwr) & (u < v)   # każda wewnętrzna krawędź raz
        i, j = np.nonzero(ok)[0], para[ok]
        ok = T[tr[i], 3] == T[tr[j], 3]
        i, j = i[ok], j[ok]
        a, b, c, d = u[i], v[i], przec[i], przec[j]
        wynik = ctg(P, c, a, b) + ctg(P, d, a, b)
        n1 = np.cross(P[b] - P[a], P[c] - P[a])
        n2 = np.cross(P[a] - P[b], P[d] - P[b])
        m1 = np.cross(P[a] - P[c], P[d] - P[c])
        m2 = np.cross(P[b] - P[d], P[c] - P[d])
        dl = lambda x: np.linalg.norm(x, axis=1)   # noqa: E731
        dobre = ((wynik < -1e-12) & (c != d)
                 & (np.minimum.reduce([dl(n1), dl(n2), dl(m1), dl(m2)]) > 1e-18)
                 & ((n1 * n2).sum(1) >= ROG * dl(n1) * dl(n2))
                 & ((m1 * n1).sum(1) > 0) & ((m2 * n1).sum(1) > 0))
        istniejace = np.unique(klucze(u, v, n))
        dobre &= ~np.isin(klucze(c, d, n), istniejace)
        k = np.nonzero(dobre)[0]
        if not len(k):
            return T
        ti, tj = tr[i[k]], tr[j[k]]
        # Skojarzenie: zamiana przyjęta, gdy jest najlepsza dla obu swoich trójkątów. Porównujemy
        # rangi (wynik, numer kandydata), nie same wyniki: przy równych wynikach (siatki regularne)
        # dwie zamiany dzieliłyby trójkąt i nadpisały go dwukrotnie — siatka traciła szczelność.
        ranga = np.empty(len(k), np.int64)
        ranga[np.lexsort((np.arange(len(k)), wynik[k]))] = np.arange(len(k))
        najlepsza = np.full(len(T), np.iinfo(np.int64).max)
        np.minimum.at(najlepsza, ti, ranga)
        np.minimum.at(najlepsza, tj, ranga)
        przyjete = (najlepsza[ti] == ranga) & (najlepsza[tj] == ranga)
        kl_nowe = klucze(c[k], d[k], n)[przyjete]
        _, jedyne = np.unique(kl_nowe, return_index=True)
        wybor = np.nonzero(przyjete)[0][np.sort(jedyne)]
        ti, tj, kk = tr[i[k[wybor]]], tr[j[k[wybor]]], k[wybor]
        if not len(kk):
            return T
        w = T[ti, 3]
        A, B, C, Dd = a[kk], b[kk], c[kk], d[kk]
        T = T.copy()
        T[ti] = np.stack([C, A, Dd, w], 1)
        T[tj] = np.stack([Dd, B, C, w], 1)
    return T


def podziel(punkty, trojkaty, kroki, rzuty, limit):
    """Interfejs jak siatka.podziel: listy krotek na wejściu i wyjściu."""
    P = np.asarray(punkty, dtype=float)
    T = np.asarray(trojkaty, dtype=np.int64).reshape(-1, 4)
    krok_reg = np.zeros(int(T[:, 3].max()) + 1 if len(T) else 1)
    for w in range(1, len(krok_reg)):
        krok_reg[w] = kroki[w]
    for _ in range(96):
        lokalna, dl, kl = najdluzsze(P, T)
        idx = np.arange(len(T))
        wybrane = T[:, 3] > 0
        za_dlugie = wybrane & (dl[idx, lokalna] > krok_reg[T[:, 3]] * 1.000001)
        if not za_dlugie.any():
            return [tuple(q) for q in P.tolist()], [tuple(t) for t in T.tolist()]
        dziel = domknij(T, lokalna, kl, np.unique(kl[idx, lokalna][za_dlugie]))
        if len(T) + 2 * len(dziel) > limit:
            raise PrzekroczonyLimit(QT_TRANSLATE_NOOP('SurfaceStudio', 'The limit of {0:,} triangles was exceeded; reduce the area or increase the pitch.'), limit)
        n = len(P)
        srodki = nowe_punkty(P, T, kl, dziel, rzuty)
        P = np.concatenate([P, srodki])

        def srodek(x, y):
            # Indeks nowego punktu w środku krawędzi (x, y) albo −1, gdy krawędź nie jest dzielona.
            k = np.minimum(x, y).astype(np.int64) * n + np.maximum(x, y)
            poz = np.minimum(np.searchsorted(dziel, k), len(dziel) - 1)
            return np.where(dziel[poz] == k, n + poz, -1)
        T = bisekcja_z(T, lokalna, kl, dziel, srodek)
        T = odwracaj(P, T)
    raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The required resolution was not reached.'))


def bisekcja_z(T, lokalna, kl, dziel, srodek):
    """bisekcja z funkcją srodek(x, y) → indeks nowego punktu albo −1."""
    zaznaczone = np.isin(kl, dziel)
    dzielone = zaznaczone.any(1)
    # W sąsiedniej niewybranej ścianie nie dzielimy jej najdłuższej
    # krawędzi, jeśli nie jest współdzielona z zagęszczanym regionem.
    lokalna = np.where(zaznaczone[np.arange(len(T)), lokalna],
                       lokalna, zaznaczone.argmax(1))
    zostaja = T[~dzielone]
    D, lok = T[dzielone], lokalna[dzielone]
    rot = np.stack([D[np.arange(len(D)), (lok + k) % 3] for k in range(3)], 1)
    a, b, c, w = rot[:, 0], rot[:, 1], rot[:, 2], D[:, 3]
    m, ca, bc = srodek(a, b), srodek(c, a), srodek(b, c)
    czesci = []
    for warunek, trojkaty in ((ca < 0, [(a, m, c)]), (ca >= 0, [(a, m, ca), (m, c, ca)]),
                              (bc < 0, [(m, b, c)]), (bc >= 0, [(m, b, bc), (m, bc, c)])):
        for x, y, z in trojkaty:
            czesci.append(np.stack([x[warunek], y[warunek], z[warunek], w[warunek]], 1))
    return np.concatenate([zostaja] + czesci)
