# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Kontrola samoprzecięć, dno płytki, podcięcia siatek proceduralnych, ostrzeżenia, protokół workera."""
import sys
import json
import random
import tempfile
import unittest
import subprocess
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import walidacja
import domkniecia
import drukowalnosc
import silnik
import siatka
from test_rozszerzenia import param, bryla
from polski import po_polsku


def szescian(o, k=1.):
    p = [(o[0] + x * k, o[1] + y * k, o[2] + z * k) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    t = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return p, t


def suma(*siatki):
    punkty, trojkaty = [], []
    for p, t in siatki:
        o = len(punkty)
        punkty += p
        trojkaty += [(a + o, b + o, c + o) for a, b, c in t]
    return punkty, trojkaty


def indeksuj(trojkaty_wsp):
    indeks, punkty, trojkaty = {}, [], []
    for t in trojkaty_wsp:
        trojkaty.append(tuple(indeks.setdefault(tuple(round(c, 9) for c in q), len(indeks)) for q in t))
        if len(indeks) > len(punkty):
            punkty.extend(q for q in t if len(punkty) < len(indeks))
    punkty = [None] * len(indeks)
    for t in trojkaty_wsp:
        for q in t:
            punkty[indeks[tuple(round(c, 9) for c in q)]] = q
    return punkty, trojkaty


class TestSamoprzeciecia(unittest.TestCase):
    def przypadki(self):
        return [(suma(szescian((0, 0, 0)), szescian((.5, .5, .5))), True),
                (suma(szescian((0, 0, 0)), szescian((1.5, 0, 0))), False),
                (suma(szescian((0, 0, 0)), szescian((.2, .2, .2), .5)), False),   # wewnątrz, bez przecięcia ścian
                (suma(szescian((0, 0, 0)), szescian((.25, .25, -.5), .5)), True)]

    def test_obie_sciezki(self):
        for (punkty, tr), oczekiwane in self.przypadki():
            with self.subTest(oczekiwane=oczekiwane):
                self.assertEqual(bool(walidacja.samoprzeciecia(punkty, tr)), oczekiwane)
                with mock.patch.object(walidacja, '_kandydaci_numpy', lambda *a, **k: None):
                    self.assertEqual(bool(walidacja.samoprzeciecia(punkty, tr)), oczekiwane)

    def test_trojkaty(self):
        t = [(0, 0, 0), (1, 0, 0), (0, 1, 0)]
        self.assertTrue(walidacja.przecinaja_sie(t, [(.2, .2, -1), (.2, .2, 1), (.6, .1, 0.5)]))
        self.assertFalse(walidacja.przecinaja_sie(t, [(2, 2, -1), (2, 2, 1), (3, 2, 0)]))
        self.assertTrue(walidacja.przecinaja_sie(t, [(.1, .1, 0), (.8, .1, 0), (.1, .8, 0)]), 'współpłaszczyznowe nakładające się')
        self.assertFalse(walidacja.przecinaja_sie(t, [(1, 1, 0), (2, 1, 0), (1, 2, 0)]), 'współpłaszczyznowe rozłączne')

    def test_wyniki_generatorow_bez_przeciec(self):
        for zm in (dict(wzor='voronoi', pochylenie=50), dict(wzor='fale', ksztalt='kula', pochylenie=35),
                   dict(wzor='molet_rge', ksztalt='plytka', pochylenie=-30), dict(wzor='hilbert', ksztalt='stozek', podzialka=6)):
            with self.subTest(**zm):
                punkty, tr = indeksuj(list(silnik.generuj(param(**zm))))
                walidacja.sprawdz_topologie(punkty, tr)
                self.assertEqual(walidacja.samoprzeciecia(punkty, tr), [])

    def test_podciecie_sciany_plaskiej(self):
        p = param(tryb='powierzchnia', sciany=bryla(), rodzaj_sciany='Plane', wzor='molet_raa', amplituda=.3, pochylenie=45)
        punkty, tr = indeksuj(list(siatka.generuj(p)))
        walidacja.sprawdz_topologie(punkty, tr)
        self.assertEqual(walidacja.samoprzeciecia(punkty, tr), [])
        self.assertGreater(max(q[2] for q in punkty), 4.1)


class TestDnoPlytki(unittest.TestCase):
    def test_pole_i_orientacja(self):
        los = random.Random(5)
        for _ in range(30):
            szer, dl = los.uniform(1, 50), los.uniform(1, 50)
            brzeg = [(0., 0.), (szer, 0.), (szer, dl), (0., dl)]
            for _ in range(los.randint(0, 40)):
                bok = los.randrange(4)
                t = los.random()
                brzeg.append([(t * szer, 0.), (szer, t * dl), (t * szer, dl), (0., t * dl)][bok])
            tr = domkniecia.dno_prostokata(brzeg, szer, dl)
            pola = [((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2 for a, b, c in tr]
            self.assertTrue(all(p < 0 for p in pola), 'normalna dna musi być skierowana w dół')
            self.assertAlmostEqual(-sum(pola), szer * dl, places=6)
            self.assertEqual(len(tr), len(set(brzeg)) - 2)


class TestDrukowalnosc(unittest.TestCase):
    def test_ostrzezenia(self):
        profil = 'fdm_04_020'   # kod profilu (nazwa wyświetlana jest tłumaczona)
        self.assertEqual(drukowalnosc.ostrzezenia(dict(wzor='molet_rge', podzialka=1.2, amplituda=.5, ksztalt='walec'), profil), [])
        teksty = ' '.join(map(po_polsku, drukowalnosc.ostrzezenia(dict(wzor='molet_rge', podzialka=.5, amplituda=.1, ksztalt='walec', pochylenie=30), profil)))
        for fragment in ('warstwy', 'Podziałka', 'Podcięcie'):
            self.assertIn(fragment, teksty)
        teksty = ' '.join(map(po_polsku, drukowalnosc.ostrzezenia(dict(wzor='molet_raa', podzialka=.7, amplituda=.35, ksztalt='walec'), profil)))
        self.assertIn('Ząb w połowie wysokości', teksty)
        teksty = ' '.join(map(po_polsku, drukowalnosc.ostrzezenia(dict(wzor='romby', podzialka=2, amplituda=.5, ksztalt='plytka', kierunek='wklesly', szerokosc=20, grubosc=1.1), profil)))
        self.assertIn('Pod rowkami', teksty)
        self.assertEqual(drukowalnosc.ostrzezenia(dict(wzor='romby', podzialka=.1, amplituda=.01), 'brak'), [])


class TestWorker(unittest.TestCase):
    def test_postep_opis_i_kontrola(self):
        with tempfile.TemporaryDirectory() as k:
            k = Path(k)
            p = param(wzor='molet_rbr', podzialka=1, kontrola_przeciec=True)
            (k / 'p.json').write_text(json.dumps(p), encoding='utf-8')
            wynik = subprocess.run([sys.executable, str(Path(silnik.__file__)), str(k / 'p.json'), str(k / 'w.stl')], capture_output=True, check=True, text=True)
            linie = [json.loads(x) for x in wynik.stdout.splitlines()]
            self.assertTrue(any(po_polsku(x.get('etap', '')) == 'kontrola samoprzecięć' for x in linie[:-1]))
            self.assertIn('liczba_zebow', linie[-1])
            self.assertEqual((k / 'w.stl').stat().st_size, 84 + 50 * linie[-1]['trojkaty'])

    def test_blad_w_workerze(self):
        with tempfile.TemporaryDirectory() as k:
            k = Path(k)
            (k / 'p.json').write_text(json.dumps(param(wzor='molet_zapadka', kat_zeba=150, asymetria=.5)), encoding='utf-8')
            wynik = subprocess.run([sys.executable, str(Path(silnik.__file__)), str(k / 'p.json'), str(k / 'w.stl')], capture_output=True, text=True)
            self.assertEqual(wynik.returncode, 1)
            self.assertIn('Bok zęba', po_polsku(wynik.stderr.strip().splitlines()[-1]))   # ostatni wiersz: JSON z szablonem
            self.assertFalse((k / 'w.stl').exists())


if __name__ == '__main__':
    unittest.main()
