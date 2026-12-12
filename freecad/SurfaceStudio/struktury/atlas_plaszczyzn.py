# SPDX-License-Identifier: MIT
"""P07a: rozwijanie sąsiednich płaszczyzn przez wspólną prostą krawędź.

Jednostki: mm. Ramy prawoskrętne. Nie zastępuje walidacji topologii CAD
ani mapowania łuków, narożników o krzywiźnie podwójnej i zamkniętych atlasów.
"""
from dataclasses import dataclass
import numpy as np

TOL_KAT = 1e-9
TOL_MM = 1e-7


def _wektor(w):
    w = np.array(w, dtype=float, copy=True)
    if w.shape != (3,) or not np.isfinite(w).all():
        raise ValueError('Oczekiwano skończonego wektora XYZ.')
    return w


def _jednostkowy(w):
    w = _wektor(w)
    dl = np.linalg.norm(w)
    if not np.isfinite(dl) or dl <= TOL_KAT:
        raise ValueError('Wektor ma niedopuszczalną długość.')
    return w / dl


@dataclass(frozen=True, eq=False)
class Rama:
    poczatek: np.ndarray
    u: np.ndarray
    v: np.ndarray

    def __post_init__(self):
        p, u, v = _wektor(self.poczatek), _jednostkowy(self.u), _jednostkowy(self.v)
        if abs(u @ v) > TOL_KAT:
            raise ValueError('Osie ramy nie są prostopadłe.')
        v = _jednostkowy(v - (u @ v) * u)
        for nazwa, w in (('poczatek', p), ('u', u), ('v', v)):
            w.setflags(write=False)
            object.__setattr__(self, nazwa, w)

    @property
    def normalna(self):
        return np.cross(self.u, self.v)

    def lokalne(self, xyz):
        xyz = np.asarray(xyz, dtype=float)
        if xyz.ndim == 0 or xyz.shape[-1] != 3 or not np.isfinite(xyz).all():
            raise ValueError('Nieprawidłowe współrzędne XYZ.')
        return (xyz - self.poczatek) @ np.column_stack((self.u, self.v, self.normalna))

    def przestrzenne(self, uvh):
        uvh = np.asarray(uvh, dtype=float)
        if uvh.ndim == 0 or uvh.shape[-1] != 3 or not np.isfinite(uvh).all():
            raise ValueError('Nieprawidłowe współrzędne UVH.')
        return self.poczatek + uvh @ np.stack((self.u, self.v, self.normalna))


def przez_krawedz(rama, a, b, normalna_docelowa):
    """Przenosi fazę UV przez prostą krawędź dwóch płaszczyzn.

    Obrót zachowuje metrykę i współrzędne UV na krawędzi. Normalne muszą
    mieć uzgodnioną orientację. Obrót o 180 stopni jest odrzucany:
    płaszczyzny leżą wtedy na sobie, a wybór strony jest niejednoznaczny.
    """
    a, b = _wektor(a), _wektor(b)
    e, n0, n1 = _jednostkowy(b-a), rama.normalna, _jednostkowy(normalna_docelowa)
    if np.max(np.abs(rama.lokalne([a, b])[:, 2])) > TOL_MM:
        raise ValueError('Krawędź nie leży na płaszczyźnie źródłowej.')
    if abs(e @ n0) > TOL_KAT or abs(e @ n1) > TOL_KAT:
        raise ValueError('Normalna nie jest prostopadła do krawędzi.')
    n1 = _jednostkowy(n1 - (e @ n1)*e)
    c = float(np.clip(n0 @ n1, -1., 1.))
    s = float(e @ np.cross(n0, n1))
    if c < 0 and abs(s) <= TOL_KAT:
        raise ValueError('Niejednoznaczne przejście o 180 stopni.')
    # Normalizacja pary sin/cos ogranicza dryf numeryczny.
    norma = np.hypot(c, s)
    c, s = c/norma, s/norma
    def obroc(w):
        return c*w + s*np.cross(e, w) + (1-c)*(e @ w)*e
    return Rama(a + obroc(rama.poczatek-a), obroc(rama.u), obroc(rama.v))


def rozbieznosc_ram(a, b):
    """Diagnostyka domknięcia atlasu: przesunięcie [mm] i różnica osi [rad]."""
    katy = [np.arctan2(np.linalg.norm(np.cross(x, y)), x @ y)
            for x, y in ((a.u, b.u), (a.v, b.v), (a.normalna, b.normalna))]
    return float(np.linalg.norm(a.poczatek-b.poczatek)), float(max(katy))
