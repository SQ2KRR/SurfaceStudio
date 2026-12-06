# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Molet dokładny na ścianach istniejącej bryły (molet_sciany.py), bez FreeCAD.

Sprawdza: dokładność profilu (żaden trójkąt nie przecina krawędzi zęba — wysokość w środku
trójkąta równa analitycznej), całkowitą liczbę zębów, głębokość, szczelność, liczbę
trójkątów względem siatki próbkującej, ścianę płaską, relief wgłębny, podcięcie i ścianę
z otworem (złącza T z sąsiednimi ścianami).
"""
import sys
import math
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import siatka  # noqa: E402
import walidacja  # noqa: E402
import moletowanie  # noqa: E402
from test_rozszerzenia import walec, bryla  # noqa: E402


def indeksuj(trojkaty):
    idx, t = {}, []
    for tr in trojkaty:
        t.append(tuple(idx.setdefault(q, len(idx)) for q in tr))
    pk = [None] * len(idx)
    for q, i in idx.items():
        pk[i] = q
    return pk, t


def generuj(sciany, **zm):
    p = dict(tryb='powierzchnia', sciany=sciany, kierunek='wypukly', podzialka=1., amplituda=.5, margines=.5, krok=.25)
    p.update(zm)
    info = {}
    pk, t = indeksuj(list(siatka.generuj(p, info)))
    walidacja.sprawdz_topologie(pk, t)
    return pk, t, info


def walec_zm(**zm):
    return dict(sciany=walec(n=96, r=15, h=20), rodzaj_sciany='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0], promien=15, **zm)


class TestMoletSciany(unittest.TestCase):
    def test_profil_RAA_dokladny(self):
        pk, t, info = generuj(**walec_zm(wzor='molet_raa'))
        n = info['liczba_zebow']
        self.assertEqual(n, round(math.tau * 15 / 1.))
        tc = math.tau * 15 / n
        profil, _ = moletowanie.zbuduj_profil(tc, info['glebokosc'], 90, 0.)
        s_szczyt = max(profil, key=lambda q: q[1])[0]
        szczyt = max((q for q in pk if 3 < q[2] < 17), key=lambda q: math.hypot(q[0], q[1]))
        kat0 = math.atan2(szczyt[1], szczyt[0])

        def F(q):
            s = (15 * (math.atan2(q[1], q[0]) - kat0)) / tc + s_szczyt
            return moletowanie.wartosc_profilu(profil, s - math.floor(s))
        bledy = []
        for tr in t:
            q = [pk[i] for i in tr]
            if not all(3 < v[2] < 17 for v in q):
                continue
            c = tuple(sum(v[k] for v in q) / 3 for k in range(3))
            # Promień środka trójkąta: średnia promieni wierzchołków (cięciwa ~0,002 mm).
            r = sum(math.hypot(v[0], v[1]) for v in q) / 3
            bledy.append(abs(r - 15 - F(c)))
        self.assertLess(max(bledy), .01, 'trójkąt przecina krawędź zęba')

    def test_RGE_glebokosc_i_liczba_trojkatow(self):
        pk, t, info = generuj(**walec_zm(wzor='molet_rge'))
        r = [math.hypot(q[0], q[1]) for q in pk if 2 < q[2] < 18]
        self.assertAlmostEqual(max(r) - 15, info['glebokosc'], places=3)   # opis: głębokość zaokrąglona do 0,1 µm
        self.assertGreaterEqual(min(r), 15 - 1e-6)
        # Siatka próbkująca (krok podziałka/8) przekracza dla tej ściany limit 400 tys. trójkątów.
        self.assertLess(len(t), 90000)
        self.assertEqual(info['liczba_zebow'], 82)

    def test_wglebny_i_podciecie(self):
        pk, t, info = generuj(**walec_zm(wzor='molet_rbr', kierunek='wklesly', dopuszczalne_wglebienie=1., pochylenie=20))
        r = [math.hypot(q[0], q[1]) for q in pk if 2 < q[2] < 18]
        self.assertLess(min(r), 15 - .3)
        self.assertLessEqual(max(r), 15 + 1e-6)

    def test_sciana_plaska(self):
        pk, t, info = generuj(sciany=bryla(10), rodzaj_sciany='Plane', wzor='molet_rke', podzialka=1.2)
        gora = [q[2] for q in pk if 1 < q[0] < 9 and 1 < q[1] < 9 and q[2] > 5]
        self.assertAlmostEqual(max(gora) - 10, info['glebokosc'], places=3)
        self.assertEqual(min(q[2] for q in pk), 0)

    def test_wylaczony_dokladny_uzywa_probkowania(self):
        pk, t, info = generuj(sciany=bryla(4), rodzaj_sciany='Plane', wzor='molet_rge', molet_dokladny=False)
        self.assertNotIn('liczba_zebow', info)

    def test_sciana_z_otworem(self):
        # Płyta 20 × 20 z otworem Ø8: górna ściana z pętlą wewnętrzną, ściany otworu niewybrane.
        pk, t, info = generuj(sciany=plyta_z_otworem(), rodzaj_sciany='Plane', wzor='molet_rge', podzialka=1.5)
        przy_otworze = [q for q in pk if q[2] > 3 + 1e-9 and max(abs(q[0] - 10), abs(q[1] - 10)) < 4 + 1e-6]
        self.assertEqual(przy_otworze, [], 'brzeg otworu pozostaje na wysokości ściany')


def plyta_z_otworem(a=20., g=3., r=4.):
    """Płyta a × a × g z kwadratowym otworem przelotowym 2r × 2r w środku; górna ściana wybrana."""
    zew = [(0, 0), (a, 0), (a, a), (0, a)]
    wew = [(a / 2 - r, a / 2 - r), (a / 2 + r, a / 2 - r), (a / 2 + r, a / 2 + r), (a / 2 - r, a / 2 + r)]
    pk = [(x, y, z) for z in (0, g) for x, y in zew + wew]
    o = 8   # przesunięcie warstwy górnej
    gora, dol, boki, otwor = [], [], [], []
    for i in range(4):
        j = (i + 1) % 4
        gora += [(o + i, o + j, o + 4 + j), (o + i, o + 4 + j, o + 4 + i)]
        dol += [(i, 4 + j, j), (i, 4 + i, 4 + j)]
        boki += [(i, j, o + j), (i, o + j, o + i)]
        otwor += [(4 + i, o + 4 + j, 4 + j), (4 + i, o + 4 + i, o + 4 + j)]
    return [dict(punkty=pk, trojkaty=gora, region=1), dict(punkty=pk, trojkaty=dol, region=0),
            dict(punkty=pk, trojkaty=boki, region=0), dict(punkty=pk, trojkaty=otwor, region=0)]


if __name__ == '__main__':
    unittest.main()
