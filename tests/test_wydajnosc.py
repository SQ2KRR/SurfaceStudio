# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Podział siatki numpy i czysty Python, obliczenia równoległe, diagnostyka, benchmark (bez FreeCAD)."""
import os
import sys
import json
import math
import tempfile
import unittest
from pathlib import Path

MODUL = Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'
sys.path.insert(0, str(MODUL))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import siatka  # noqa: E402
import walidacja  # noqa: E402
import rownolegle  # noqa: E402
import diagnostyka  # noqa: E402
from test_rozszerzenia import walec  # noqa: E402


def zadanie(**zm):
    d = dict(tryb='powierzchnia', sciany=walec(n=48, r=8, h=10), rodzaj_sciany='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0],
             promien=8, wzor='voronoi', kierunek='wypukly', podzialka=1.6, amplituda=.4, margines=.8, krok=.3)
    d.update(zm)
    return d


class TestPodzial(unittest.TestCase):
    def sprawdz(self, numpy):
        d = zadanie()
        pts, t = siatka.wczytaj(d)
        rzuty = {1: siatka.rzut_regionu(dict(rodzaj='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0], promien=8))}
        p2, t2 = siatka.podziel(pts, t, .2, rzuty, numpy=numpy)
        walidacja.sprawdz_topologie(p2, t2)
        najdl = max(math.dist(p2[a], p2[b]) for a, b, c, w in t2 if w for a, b in ((a, b), (b, c), (c, a)))
        self.assertLessEqual(najdl, .2 * 1.000001)
        r = [math.hypot(q[0], q[1]) for q in p2 if 0 < q[2] < 10]
        self.assertAlmostEqual(min(r), 8, places=9, msg='nowe wierzchołki rzutowane na walec')
        return len(t2)

    def test_numpy_i_czysty_python_te_same_niezmienniki(self):
        n_np, n_py = self.sprawdz(True), self.sprawdz(False)
        self.assertLess(abs(n_np - n_py) / n_py, .05, 'liczba trójkątów zbliżona (różni się tylko kolejność zamian)')


class TestPodzialSzczelnosc(unittest.TestCase):
    """Regresja 0.9: zamiany przekątnych partiami przy równych wynikach (siatki regularne, sąsiednie
    ściany o różnym kroku) nadpisywały trójkąt dwukrotnie — siatka traciła szczelność."""

    def sprawdz(self, sciany, kroki):
        d = dict(tryb='powierzchnia', sciany=sciany)
        pts, t = siatka.wczytaj(d)
        p2, t2 = siatka.podziel(pts, t, kroki, None, numpy=True)
        walidacja.sprawdz_topologie(p2, t2)

    def test_regularna_plytka(self):
        from test_rozszerzenia import bryla
        self.sprawdz(bryla(10), {1: .17})

    def test_sasiednie_sciany_rozny_krok(self):
        from test_powierzchnie import obrotowa
        sciany = obrotowa([(16, 0), (16, 12), (15.5, 14), (14, 15.5), (12, 16)], 96)
        sciany[0]['trojkaty'], gorne = sciany[0]['trojkaty'][:2 * 96], sciany[0]['trojkaty'][2 * 96:]
        sciany.append(dict(punkty=sciany[0]['punkty'], trojkaty=gorne, region=2))
        self.sprawdz(sciany, {1: 6.4, 2: .2})


class TestRownolegle(unittest.TestCase):
    def test_wynik_identyczny_dla_1_i_2_procesow(self):
        p = dict(wzor='voronoi', wzor2='', ziarno=3, skos=0, mieszanie=.5, amplituda=.4)
        punkty = [((i * .37) % 30, (i * .013) % 9, .5, .5, None) for i in range(rownolegle.PROG + 5000)]
        a = rownolegle.wysokosci([(p, 30, punkty)], procesy=1)
        b = rownolegle.wysokosci([(p, 30, punkty)], procesy=2)
        self.assertEqual(a, b)

    def test_relief_identyczny_przy_roznej_liczbie_procesow(self):
        wyniki = []
        for n in ('1', '2'):
            os.environ['SURFACE_STUDIO_PROCESY'] = n
            try:
                wyniki.append(list(siatka.generuj(zadanie())))
            finally:
                del os.environ['SURFACE_STUDIO_PROCESY']
        self.assertEqual(wyniki[0], wyniki[1])


class TestDiagnostyka(unittest.TestCase):
    def test_anonimizacja_i_limit_logu(self):
        with tempfile.TemporaryDirectory() as k:
            log = Path(k) / 'SurfaceStudio-bledy.log'
            for _ in range(3000):
                diagnostyka.dopisz_log(log, f'błąd w {Path.home()}/projekt/plik.FCStd\n')
            tekst = log.read_text(encoding='utf-8')
            self.assertLessEqual(log.stat().st_size, diagnostyka.MAKS_LOG)
            self.assertNotIn(str(Path.home()), tekst)
            self.assertIn('~/projekt', tekst)

    def test_raport_lokalny(self):
        with tempfile.TemporaryDirectory() as k:
            (Path(k) / 'SurfaceStudio-pomiary.jsonl').write_text(json.dumps(dict(czasy_ms=dict(worker=1200), maks_przerwa_ms=60)) + '\nuszkodzony wiersz\n')
            sciezka = diagnostyka.zapisz_raport(k)
            self.assertTrue(sciezka.is_file())
            dane = json.loads(next(Path(k).glob('SurfaceStudio-diagnostyka-*.json')).read_text(encoding='utf-8'))
            self.assertEqual(dane['wersje']['rdzenie'], os.cpu_count())
            self.assertEqual(dane['podsumowanie']['maks_opoznienie_gui_ms'], 60)
            self.assertIn('calkowita_mb', dane['pamiec'])


if __name__ == '__main__':
    unittest.main()
