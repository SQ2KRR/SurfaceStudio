# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Strefy, maski (obraz, szkic) i gładki pas wokół otworów (maski.py, siatka.py), bez FreeCAD."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import maski  # noqa: E402
import silnik  # noqa: E402
from test_rozszerzenia import bryla  # noqa: E402
from test_molet_sciany import generuj, plyta_z_otworem  # noqa: E402


def gora(pk, rozmiar=10):
    """Wierzchołki górnej ściany prostopadłościanu (poza brzegiem): (x, y, wysokość reliefu)."""
    return [(q[0], q[1], q[2] - rozmiar) for q in pk if .5 < q[0] < rozmiar - .5 and .5 < q[1] < rozmiar - .5 and q[2] > rozmiar - .5]


class TestWalidacja(unittest.TestCase):
    def baza(self, **zm):
        p = dict(ksztalt='plytka', wzor='romby', kierunek='wypukly', szerokosc=20, wysokosc=20, grubosc=3, otwor=0,
                 podzialka=2, amplituda=.4, margines=.5, krok=.3)
        p.update(zm)
        return p

    def test_poprawne(self):
        silnik.parametry(self.baza(strefy=[dict(u0=0, u1=.5, v0=0, v1=1, wzor='skora')], maska=[2, 2, [0, 1, 1, 0]],
                                   maska_szkic=dict(baza=[0, 0, 0], ex=[1, 0, 0], ey=[0, 1, 0], wielokaty=[[[0, 0], [1, 0], [0, 1]]]),
                                   margines_otworow=2))

    def test_bledne(self):
        zle = [dict(strefy=[dict(u0=.6, u1=.5)]), dict(strefy=[dict(wzor='nie_ma')]), dict(strefy=[{}] * 17),
               dict(strefy=[dict(pas=2)]), dict(maska=[2, 2, [0, 1, 1]]), dict(maska=[2, 2, [0, 1, 1, 2]]),
               dict(maska='obraz'), dict(maska_szkic=dict(baza=[0, 0], ex=[1, 0, 0], ey=[0, 1, 0], wielokaty=[[[0, 0], [1, 0], [0, 1]]])),
               dict(maska_szkic=dict(baza=[0, 0, 0], ex=[1, 0, 0], ey=[0, 1, 0], wielokaty=[[[0, 0], [1, 0]]])),
               dict(maska_szkic=dict(baza=[0, 0, 0], ex=[1, 0, 0], ey=[0, 1, 0], wielokaty=[[[0, 0], [1, 0], [0, 1]] * 7000])),
               dict(margines_otworow=-1), dict(margines_otworow=float('nan')), dict(strefy=[dict(u0=True)])]
        for zm in zle:
            with self.subTest(zm=str(zm)[:60]), self.assertRaises(ValueError):
                silnik.parametry(self.baza(**zm))


class TestObszary(unittest.TestCase):
    def test_otwory_wykrywane(self):
        sciany = plyta_z_otworem()
        pk = sciany[0]['punkty']
        brzeg = [(8 + i, 8 + (i + 1) % 4) for i in range(4)] + [(12 + i, 12 + (i + 1) % 4) for i in range(4)]
        self.assertEqual(sorted(maski.krawedzie_otworow([], pk, 1, brzeg)), [(12, 13), (13, 14), (14, 15), (15, 12)])

    def test_gladki_pas_wokol_otworu(self):
        pk, _, _ = generuj(sciany=plyta_z_otworem(), rodzaj_sciany='Plane', wzor='romby', podzialka=2, krok=.25,
                           margines=.3, margines_otworow=2.)
        # Pas wzdłuż boków otworu (bez narożników, gdzie odległość euklidesowa jest większa).
        blisko = [q[2] - 3 for q in pk if q[2] > 2.9 and 4 < max(abs(q[0] - 10), abs(q[1] - 10)) < 5.9
                  and min(abs(q[0] - 10), abs(q[1] - 10)) < 3.5]
        daleko = [q[2] - 3 for q in pk if q[2] > 2.9 and 7 < max(abs(q[0] - 10), abs(q[1] - 10)) < 9.5]
        self.assertLess(max(blisko), 1e-9, 'pas 2 mm wokół otworu gładki')
        self.assertGreater(max(daleko), .3)

    def test_dwie_strefy_rozne_wzory(self):
        strefy = [dict(u0=0, u1=.45, v0=0, v1=1, wzor='proste', pas=.01), dict(u0=.55, u1=1, v0=0, v1=1, wzor='punkty', pas=.01)]
        pk, _, _ = generuj(sciany=bryla(10), rodzaj_sciany='Plane', wzor='romby', podzialka=2, krok=.25, strefy=strefy)
        wys = gora(pk)
        # Pas między strefami (u 45–55%) gładki — na górnej ścianie u biegnie wzdłuż x.
        srodek = [h for x, y, h in wys if 4.8 < x < 5.2]
        self.assertLess(max(srodek), 1e-9)
        self.assertGreater(max(h for x, y, h in wys if x < 4), .2)
        self.assertGreater(max(h for x, y, h in wys if x > 6), .2)

    def test_maska_obrazu(self):
        # Lewa połowa obrazu czarna (gładko), prawa biała (wzór).
        pk, _, _ = generuj(sciany=bryla(10), rodzaj_sciany='Plane', wzor='romby', podzialka=2, krok=.25,
                           maska=[4, 2, [0, 0, 1, 1, 0, 0, 1, 1]])
        wys = gora(pk)
        self.assertLess(max(h for x, y, h in wys if x < 3), 1e-9)
        self.assertGreater(max(h for x, y, h in wys if x > 7), .2)

    def test_maska_szkicu_i_drugi_wzor(self):
        szkic = dict(baza=[0, 0, 10], ex=[1, 0, 0], ey=[0, 1, 0], wielokaty=[[[3, 3], [7, 3], [7, 7], [3, 7]]], przejscie=.5)
        pk, _, _ = generuj(sciany=bryla(10), rodzaj_sciany='Plane', wzor='romby', podzialka=2, krok=.25, maska_szkic=szkic)
        wys = gora(pk)
        self.assertLess(max(h for x, y, h in wys if x < 2 or y < 2), 1e-9, 'poza konturem gładko')
        self.assertGreater(max(h for x, y, h in wys if 4 < x < 6 and 4 < y < 6), .2)
        # Z drugim wzorem: poza konturem drugi wzór zamiast gładkiej powierzchni.
        pk, _, _ = generuj(sciany=bryla(10), rodzaj_sciany='Plane', wzor='romby', wzor2='proste', podzialka=2,
                           krok=.25, maska_szkic=szkic)
        self.assertGreater(max(h for x, y, h in gora(pk) if x < 2 or y < 2), .2)

    def test_maska_szkicu_numpy_i_czysty_python(self):
        """Obie ścieżki (z numpy i bez) dają tę samą maskę — także dla konturu z wycięciem i odwrócenia."""
        import random
        los = random.Random(7)
        punkty = [(los.uniform(-2, 12), los.uniform(-2, 12), los.uniform(-1, 1)) for _ in range(400)]
        szkic = dict(baza=[0, 0, 0], ex=[1, 0, 0], ey=[0, 1, 0], przejscie=.8,
                     wielokaty=[[[0, 0], [10, 0], [10, 10], [0, 10]], [[3, 3], [7, 3], [5, 8]]])
        for odwroc in (False, True):
            opis = dict(szkic, odwroc=odwroc)
            for a, b in zip(maski.maska_szkicu(punkty, opis), maski._maska_szkicu_czysta(punkty, opis)):
                self.assertAlmostEqual(a, b, places=9)

    def test_maska_wylacza_molet_dokladny(self):
        szkic = dict(baza=[0, 0, 10], ex=[1, 0, 0], ey=[0, 1, 0], wielokaty=[[[3, 3], [7, 3], [7, 7], [3, 7]]])
        _, _, info = generuj(sciany=bryla(10), rodzaj_sciany='Plane', wzor='molet_rge', podzialka=2, krok=.25, maska_szkic=szkic)
        self.assertNotIn('liczba_zebow', info)


if __name__ == '__main__':
    unittest.main()
