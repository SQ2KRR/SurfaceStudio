# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Moletowanie dokładne: topologia, dokładność profilu, liczba zębów, podcięcia."""
import sys
import math
import random
import unittest
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'))
import moletowanie as mo
from polski import po_polsku
import silnik
import walidacja


def param(**zm):
    p = dict(ksztalt='walec', wzor='molet_rge', szerokosc=20, wysokosc=12, grubosc=3, otwor=6, podzialka=1.,
             amplituda=.5, margines=.5, kat_zeba=90., kat_pochylenia=30., kierunek='wypukly', krok=.25)
    p.update(zm)
    return p


def blad_odwzorowania(p, proby=600):
    """Największa różnica między siatką (interpolacja w trójkącie) a polem analitycznym."""
    okr = p['ksztalt'] == 'walec'
    szer = math.pi * p['szerokosc'] if okr else p['szerokosc']
    pole, _ = mo.zbuduj_pole(p['wzor'], p, szer, p['wysokosc'], okr)
    wsp, tr = mo.siatka_powierzchni(szer, p['wysokosc'], pole, okr, p['szerokosc'] / 2 if okr else 0)
    h = [pole(x, z) for x, z in wsp]
    kosze, plaskie = defaultdict(list), []
    for t in tr:
        x0 = wsp[t[0]][0]
        q = [(wsp[i][0] + (szer * round((x0 - wsp[i][0]) / szer) if okr else 0), wsp[i][1]) for i in t]
        plaskie.append(q)
        for i in range(math.floor(min(a for a, _ in q)), math.floor(max(a for a, _ in q)) + 1):
            for j in range(math.floor(min(b for _, b in q)), math.floor(max(b for _, b in q)) + 1):
                kosze[i, j].append(len(plaskie) - 1)
    los, blad = random.Random(3), 0.
    for _ in range(proby):
        x, z = los.uniform(.5, szer - .5), los.uniform(.01, p['wysokosc'] - .01)
        for k in kosze[math.floor(x), math.floor(z)]:
            (ax, az), (bx, bz), (cx, cz) = plaskie[k]
            d = (bx - ax) * (cz - az) - (bz - az) * (cx - ax)
            l1 = ((bx - x) * (cz - z) - (bz - z) * (cx - x)) / d
            l2 = ((cx - x) * (az - z) - (cz - z) * (ax - x)) / d
            if min(l1, l2, 1 - l1 - l2) >= -1e-9:
                a, b, c = tr[k]
                blad = max(blad, abs(l1 * h[a] + l2 * h[b] + (1 - l1 - l2) * h[c] - pole(x, z)))
                break
    return blad


class TestMoletowanie(unittest.TestCase):
    def test_wszystkie_typy_i_bryly(self):
        for typ in mo.TYPY:
            for ks, otw in (('walec', 6), ('walec', 0), ('plytka', 0)):
                for kier in ('wypukly', 'wklesly'):
                    with self.subTest(typ=typ, ks=ks, otw=otw, kier=kier):
                        punkty, tr, opis = mo.generuj(param(wzor=typ, ksztalt=ks, otwor=otw, kierunek=kier))
                        self.assertGreater(opis['objetosc'], 0)
                        r = max(math.hypot(q[0], q[1]) for q in punkty) if ks == 'walec' else max(q[2] for q in punkty)
                        szczyt = (10 if ks == 'walec' else 3) + (opis['glebokosc'] if kier == 'wypukly' else 0)
                        self.assertAlmostEqual(r, szczyt, delta=6e-5)  # opis zaokrągla głębokość do 0,1 µm

    def test_profil_odwzorowany_dokladnie(self):
        for typ in ('molet_raa', 'molet_rbr', 'molet_rge', 'molet_rgv', 'molet_rke', 'molet_zapadka', 'molet_kierunkowe'):
            for ks in ('walec', 'plytka'):
                with self.subTest(typ=typ, ks=ks):
                    p = param(wzor=typ, ksztalt=ks, otwor=0, amplituda=.42, strefa_od=.2, strefa_do=.8, strefa_pas=.1)
                    self.assertLess(blad_odwzorowania(p), 1e-6)

    def test_calkowita_liczba_zebow(self):
        for typ, beta in (('molet_raa', 0), ('molet_rge', 30), ('molet_rbl', 45)):
            p = param(wzor=typ, kat_pochylenia=beta or 30, podzialka=.8)
            _, _, opis = mo.generuj(p)
            n = opis['liczba_zebow']
            kat = math.radians(beta)
            self.assertAlmostEqual(opis['podzialka_rzeczywista'], math.pi * 20 * math.cos(kat) / n, places=3)
            self.assertLess(abs(opis['podzialka_rzeczywista'] - .8), .8 / n * 1.01)

    def test_glebokosc_teoretyczna(self):
        self.assertAlmostEqual(mo.zbuduj_profil(1., 9, 90, 0)[1], .5)
        self.assertAlmostEqual(mo.zbuduj_profil(2., 9, 60, 0)[1], 1 / math.tan(math.radians(30)))
        punkty, _ = mo.zbuduj_profil(1., .25, 90, 0)
        self.assertEqual(len(punkty), 4, 'płytszy ząb ma ścięty wierzchołek')
        with self.assertRaises(ValueError):
            mo.zbuduj_profil(1., .5, 150, .5)

    def test_podciecie_wymaga_wybiegu(self):
        with self.assertRaises(ValueError):
            mo.generuj(param(wzor='molet_zapadka', pochylenie=40, margines=0))

    def test_podciecie_bez_samoprzeciec(self):
        p = param(wzor='molet_zapadka', otwor=0, podzialka=1.5, amplituda=.8, pochylenie=55, margines=.8)
        punkty, tr, _ = mo.generuj(p)
        self.assertEqual(walidacja.samoprzeciecia(punkty, tr), [])
        # Istnieją ściany zwrócone ku osi poniżej wierzchołka zęba — to jest podcięcie.
        podciete = 0
        for a, b, c in tr:
            pa, pb, pc = punkty[a], punkty[b], punkty[c]
            n = walidacja._cross(walidacja._ode(pb, pa), walidacja._ode(pc, pa))
            sr = [(pa[i] + pb[i] + pc[i]) / 3 for i in range(3)]
            r = math.hypot(sr[0], sr[1])
            if 10.05 < r < 10.6 and (n[0] * sr[0] + n[1] * sr[1]) < -1e-9:
                podciete += 1
        self.assertGreater(podciete, 10)

    def test_strefa(self):
        p = param(wzor='molet_rge', otwor=0, strefa_od=.25, strefa_do=.75, strefa_pas=.1)
        punkty, _, _ = mo.generuj(p)
        for q in punkty:
            if (q[2] < 3 - 1e-6 or q[2] > 9 + 1e-6) and math.hypot(q[0], q[1]) > 1:
                self.assertAlmostEqual(math.hypot(q[0], q[1]), 10, delta=1e-9)

    def test_wybieg_jako_faza(self):
        p = param(wzor='molet_raa', otwor=0, amplituda=.5, margines=.5)
        punkty, _, _ = mo.generuj(p)
        for q in punkty:
            r = math.hypot(q[0], q[1])
            if r > 9:
                self.assertLessEqual(r - 10, min(q[2], 12 - q[2]) + 1e-9)

    def test_mniej_trojkatow_niz_siatka_regularna(self):
        dokladny = list(silnik.generuj(param(wzor='molet_rge', krok=.25)))
        regularny = list(silnik.generuj(param(wzor='romby', krok=.25)))
        self.assertLess(len(dokladny) * 2, len(regularny))

    def test_losowe_konfiguracje(self):
        los = random.Random(2026)
        odrzucone = 0
        for _ in range(60):
            ks = los.choice(['walec', 'walec', 'plytka'])
            d = los.uniform(4, 40)
            p = param(wzor=los.choice(list(mo.TYPY)), ksztalt=ks, szerokosc=d, wysokosc=los.uniform(2, 25),
                      otwor=los.choice([0, d * .5]) if ks == 'walec' else 0, podzialka=los.uniform(.5, 3),
                      amplituda=los.uniform(.1, 1.2), margines=los.choice([0, los.uniform(.1, 1.5)]),
                      kat_zeba=los.uniform(60, 110), kat_pochylenia=los.uniform(10, 45),
                      asymetria=los.uniform(-.6, .6), kierunek=los.choice(['wypukly', 'wklesly']))
            if p['margines'] and los.random() < .4:
                p['pochylenie'] = los.uniform(-50, 50)
            try:
                silnik.parametry(p)
                mo.generuj(p)
            except ValueError as e:
                if not any(s in po_polsku(e) for s in ('limit', 'cienka', 'Bok zęba', 'ścianka', 'głęboki', 'zakresem')):
                    raise
                odrzucone += 1
        self.assertLess(odrzucone, 20)


if __name__ == '__main__':
    unittest.main()
