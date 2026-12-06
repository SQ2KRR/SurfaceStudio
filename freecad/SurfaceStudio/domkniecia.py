# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Domykanie brył: płaskie dno płytki o dowolnie gęstym brzegu.

Wachlarz z jednego punktu daje setki długich trójkątów przez całą płytkę.
Takie trójkąty są złe dla slicera i spowalniają kontrolę samoprzecięć,
bo każdy nakrywa tysiące komórek siatki przestrzennej. „Zamek” łączy
punkty dolnego i górnego boku prostokąta wąskimi trójkątami.
"""

# Wierzchołki brzegu mogą być scalone z punktem odległym o ~2e-6 mm (moletowanie.Indeks).
EPS = 1e-5


def dno_prostokata(punkty, szer, dl):
    """Trójkąty dna [0, szer] × [0, dl] z normalną -z.

    punkty: współrzędne (x, y) leżące na obwodzie; muszą zawierać narożniki.
    """
    dol = sorted({p for p in punkty if abs(p[1]) < EPS})
    gora = sorted({p for p in punkty if abs(p[1] - dl) < EPS})
    lewa = sorted({p for p in punkty if abs(p[0]) < EPS and EPS < p[1] < dl - EPS}, key=lambda p: p[1])
    prawa = sorted({p for p in punkty if abs(p[0] - szer) < EPS and EPS < p[1] < dl - EPS}, key=lambda p: p[1])
    trojkaty = _wachlarz([dol[0]] + lewa + [gora[0]], dol[1])
    trojkaty += _zamek(dol, gora)
    trojkaty += _wachlarz([dol[-1]] + prawa + [gora[-1]], gora[-2])
    return [_w_dol(t) for t in trojkaty]


def _wachlarz(bok, wierzcholek):
    """Trójkąty między punktami jednego boku a punktem spoza tego boku."""
    return [(bok[k], bok[k + 1], wierzcholek) for k in range(len(bok) - 1)]


def _zamek(dol, gora):
    """Od szczebla (dol[1], gora[0]) do szczebla (dol[-1], gora[-2]).

    Przesuwamy ten łańcuch, którego następny punkt leży bliżej w osi x —
    dla prostokąta każda taka kolejność daje nieprzecinające się przekątne.
    """
    wynik, i, j = [], 1, 0
    while i < len(dol) - 1 or j < len(gora) - 2:
        moze_dol = i < len(dol) - 1
        moze_gora = j < len(gora) - 2
        if moze_dol and (not moze_gora or dol[i + 1][0] <= gora[j + 1][0]):
            wynik.append((dol[i], dol[i + 1], gora[j]))
            i += 1
        else:
            wynik.append((gora[j], gora[j + 1], dol[i]))
            j += 1
    return wynik


def _w_dol(t):
    a, b, c = t
    pole = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return t if pole < 0 else (a, c, b)
