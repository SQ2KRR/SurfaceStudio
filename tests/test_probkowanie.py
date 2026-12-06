# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Gęstość siatki zależna od szczegółu wzoru (wzory.PROBKI) i wzory przy ujemnych współrzędnych, bez FreeCAD.

Regresja zgłoszona w FreeCAD 26.3 (0.9.0): „szlif perłowy” na płaskiej ścianie wychodził jako
ziarno, bo rowki (0,05 podziałki) były drobniejsze niż krok siatki p/8 — aliasing — a połowa
ściany była gładka, bo przy v < 0 wzór zwracał stałą.
"""
import math
import sys
import unittest
from pathlib import Path

KATALOG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KATALOG / 'freecad' / 'SurfaceStudio'))
sys.path.insert(0, str(KATALOG / 'narzedzia'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import drukowalnosc  # noqa: E402
import siatka  # noqa: E402
import silnik  # noqa: E402
import wzory  # noqa: E402
from test_rozszerzenia import bryla  # noqa: E402
from test_molet_sciany import generuj  # noqa: E402


def maksima(wartosci):
    return sum(1 for a, b, c in zip(wartosci, wartosci[1:], wartosci[2:]) if b > a and b >= c)


class TestRegula(unittest.TestCase):
    def test_krok_wzoru(self):
        self.assertAlmostEqual(wzory.krok_wzoru(dict(wzor='romby', podzialka=2., krok=.25)), .25)
        self.assertAlmostEqual(wzory.krok_wzoru(dict(wzor='romby', podzialka=1., krok=.25)), 1 / 8)
        self.assertAlmostEqual(wzory.krok_wzoru(dict(wzor='perlage', podzialka=1., krok=.25)), 1 / 80)
        self.assertAlmostEqual(wzory.krok_wzoru(dict(wzor='perlage', podzialka=40., krok=.25)), .25)

    def test_najdrobniejszy_wzor_sciany_decyduje(self):
        """Drugi wzór i wzory stref też muszą się zmieścić w siatce."""
        self.assertEqual(wzory.probki(dict(wzor='romby', wzor2='perlage')), 80)
        self.assertEqual(wzory.probki(dict(wzor='romby', strefy=[dict(wzor='hilbert'), dict(wzor='')])), 32)
        self.assertEqual(wzory.probki(dict(wzor='romby', strefy=[])), wzory.PROBKI_DOMYSLNE)

    def test_rowki_perlage_rozdzielone(self):
        """Wzdłuż promienia koła (0,4 podziałki) jest 8 rowków; krok p/8 widzi najwyżej 3 próbki."""
        krok = wzory.krok_wzoru(dict(wzor='perlage', podzialka=1., krok=1.))
        srodek = (.25, .25)   # środek koła (siatka środków co pół podziałki)

        def profil(k):
            return [wzory.pole('perlage', srodek[0] + i * k, srodek[1], dict(wzor='perlage', podzialka=1.), 0) for i in range(int(.39 / k) + 1)]
        self.assertGreaterEqual(maksima(profil(krok)), 7)
        self.assertLessEqual(len(profil(1 / 8)), 4)

    def test_tabela_zgodna_z_narzedziem(self):
        """Wpisy tabeli dla wzorów reprezentatywnych odpowiadają wynikowi narzędzia analizy."""
        import probkowanie_wzorow as narzedzie
        for kod in ('perlage', 'hilbert', 'cegla_polska', 'romby'):
            with self.subTest(kod=kod):
                _, bledy = narzedzie.bledy(kod)
                oczekiwane = next((k for k in narzedzie.KANDYDACI if bledy[k] < .3), narzedzie.KANDYDACI[-1])
                self.assertEqual(wzory.PROBKI.get(kod, wzory.PROBKI_DOMYSLNE), oczekiwane)


class TestWspolrzedneUjemne(unittest.TestCase):
    def test_wzor_taki_sam_przy_ujemnych_u_i_v(self):
        """Początek układu ściany bywa w jej środku — wzór nie może zmieniać charakteru w ćwiartkach ujemnych."""
        xs = [.07 + .2 * i for i in range(20)]

        def statystyka(kod, du, dv):
            p = dict(wzor=kod, podzialka=1.)
            w = [wzory.pole(kod, x + du, y + dv, p, 0) for x in xs for y in xs]
            sr = sum(w) / len(w)
            return sr, math.sqrt(sum((a - sr) ** 2 for a in w) / len(w))
        for kod in wzory.WZORY:
            if kod in ('mapa', 'rownanie'):
                continue
            sr, odch = statystyka(kod, 0, 0)
            for du, dv in ((-8, -8), (0, -8), (-8, 0)):
                with self.subTest(kod=kod, du=du, dv=dv):
                    sr2, odch2 = statystyka(kod, du, dv)
                    self.assertLess(abs(sr2 - sr) + abs(odch2 - odch), .15)


class TestLimit(unittest.TestCase):
    """Zgłoszenie z FreeCAD 26.3 (0.9.1): odmowa z propozycją podziałki to nadal błąd — program ma pracować.
    Gdy siatka nie mieści się w limicie, silnik sam dopasowuje ustawienia i mówi, co zmienił."""

    def test_scenariusz_zgloszenia_bez_bledu(self):
        """Ściana 20 × 20 mm, szlif perłowy, podziałka 1 mm: wynik powstaje, wzór powiększony, limit zachowany."""
        pk, t, info = generuj(bryla(20), rodzaj_sciany='Plane', wzor='perlage', podzialka=1., amplituda=.5)
        self.assertLessEqual(len(t), silnik.LIMIT)
        [(nazwa, klucz, stara, nowa)] = info['dopasowanie']
        self.assertEqual((klucz, stara), ('podzialka', 1.))
        self.assertTrue(5 < nowa < 12, nowa)
        # Wzór jest na całej ścianie: wysokości w obu połowach (v < 0 i v > 0 w układzie ściany).
        gora = [q for q in pk if q[2] > 20.01]
        self.assertTrue(any(q[1] < 8 for q in gora) and any(q[1] > 12 for q in gora))

    def test_dopasowanie_powieksza_wzor_gdy_krok_wyznacza_szczegol(self):
        punkty, trojkaty = siatka.wczytaj(dict(sciany=bryla(40)))
        par = [dict(wzor='perlage', podzialka=1., krok=.25)]
        siatka.dopasuj_do_limitu(punkty, trojkaty, par, set())
        self.assertAlmostEqual(par[0]['krok'], .25)
        self.assertGreater(par[0]['podzialka'], 10)
        self.assertLessEqual(siatka.GESTOSC_PODZIALU[1] * 1600 / wzory.krok_wzoru(par[0]) ** 2, silnik.LIMIT)

    def test_dopasowanie_zgrubia_siatke_gdy_krok_ustawiony_recznie(self):
        """Duża ściana ze zwykłym wzorem i bardzo małym krokiem: rośnie krok, podziałka zostaje."""
        punkty, trojkaty = siatka.wczytaj(dict(sciany=bryla(100)))
        par = [dict(wzor='romby', podzialka=10., krok=.05)]
        siatka.dopasuj_do_limitu(punkty, trojkaty, par, set())
        self.assertAlmostEqual(par[0]['podzialka'], 10.)
        self.assertGreater(par[0]['krok'], .3)

    def test_dopasowanie_nie_rusza_ustawien_ktore_sie_mieszcza(self):
        punkty, trojkaty = siatka.wczytaj(dict(sciany=bryla(10)))
        par = [dict(wzor='perlage', podzialka=8., krok=.25)]
        siatka.dopasuj_do_limitu(punkty, trojkaty, par, set())
        self.assertEqual(par[0], dict(wzor='perlage', podzialka=8., krok=.25))

    def test_szacunek_obejmuje_rzeczywista_liczbe(self):
        """Szacunek (4–8 trójkątów na krok²) obejmuje wynik prawdziwego podziału dla kilku kroków."""
        punkty, trojkaty = siatka.wczytaj(dict(sciany=bryla(10)))
        for krok in (.5, .25, .2):
            _, po = siatka.podziel(punkty, trojkaty, {1: krok})
            nowe = len(po) - len(trojkaty)
            with self.subTest(krok=krok):
                self.assertTrue(siatka.GESTOSC_PODZIALU[0] * 100 / krok ** 2 <= nowe <= siatka.GESTOSC_PODZIALU[1] * 100 / krok ** 2, nowe)

    def test_bryla_dopasowana(self):
        p = dict(ksztalt='walec', wzor='perlage', kierunek='wypukly', szerokosc=30, wysokosc=20, grubosc=2, otwor=0,
                 podzialka=1., amplituda=.4, margines=.8, krok=.25)
        info = {}
        trojkaty = sum(1 for _ in silnik.generuj(p, info))
        self.assertLessEqual(trojkaty, silnik.LIMIT)
        self.assertEqual([k for _, k, *_ in info['dopasowanie']], ['podzialka'])

    def test_bryla_uklad_zgrubiony_recznym_krokiem(self):
        """Płytka 300 × 300 mm z krokiem 0,05 mm: bez generowania sprawdzamy, że układ siatki mieści się po dopasowaniu."""
        p = silnik.parametry(dict(ksztalt='plytka', wzor='romby', kierunek='wypukly', szerokosc=300, wysokosc=300, grubosc=2,
                                  otwor=0, podzialka=10., amplituda=.4, margines=.8, krok=.05))
        silnik.dopasuj_bryle(p, lambda q: silnik.uklad_walca_plytki(q)[-1])
        self.assertLessEqual(silnik.uklad_walca_plytki(p)[-1], silnik.LIMIT)
        self.assertAlmostEqual(p['podzialka'], 10.)

    def test_molet_dokladny_bryly_bez_bledu(self):
        """Skrajnie mała podziałka moletu: szacunek przed budową (bez gigabajtów pamięci) i większa podziałka."""
        p = dict(ksztalt='walec', wzor='molet_rge', kierunek='wypukly', szerokosc=200, wysokosc=200, grubosc=2, otwor=0,
                 podzialka=.3, amplituda=.2, margines=.5, krok=.25)
        info = {}
        trojkaty = sum(1 for _ in silnik.generuj(p, info))
        self.assertLessEqual(trojkaty, silnik.LIMIT)
        self.assertEqual(info['dopasowanie'][0][1], 'podzialka')


class TestDrukowalnosc(unittest.TestCase):
    def teksty(self, **zm):
        p = dict(wzor='perlage', podzialka=1., amplituda=.5)
        p.update(zm)
        return [k.szablon for k in drukowalnosc.ostrzezenia(p, 'fdm_04_020')]

    def test_drobny_szczegol_ostrzega_z_podzialka(self):
        komunikaty = [k for k in drukowalnosc.ostrzezenia(dict(wzor='perlage', podzialka=1., amplituda=.5), 'fdm_04_020')
                      if 'finest details' in k.szablon]
        self.assertEqual(len(komunikaty), 1)
        szczegol, dysza, minimalna = komunikaty[0].argumenty
        self.assertAlmostEqual(szczegol, 2 / 80)
        self.assertAlmostEqual(minimalna, .4 * 80 / 2)
        self.assertFalse(any('finest details' in t for t in self.teksty(podzialka=minimalna)))

    def test_zwykly_wzor_bez_ostrzezenia_o_szczegole(self):
        self.assertFalse(any('finest details' in t for t in self.teksty(wzor='romby', podzialka=1.)))

    def test_zywica_dopuszcza_mniejsza_podzialke(self):
        p = dict(wzor='perlage', podzialka=2., amplituda=.5)
        self.assertTrue(any('finest details' in k.szablon for k in drukowalnosc.ostrzezenia(p, 'fdm_04_020')))
        self.assertFalse(any('finest details' in k.szablon for k in drukowalnosc.ostrzezenia(p, 'msla_005')))


if __name__ == '__main__':
    unittest.main()
