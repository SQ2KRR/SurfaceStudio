# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Relief na ścianach stożkowych, kulistych, toroidalnych i dowolnych (UV), bez FreeCAD.

Siatki są budowane analitycznie w teście (tak jak tessellate FreeCAD: ściany osobno,
wspólne wierzchołki na krawędziach). Sprawdzamy: wysokość reliefu mierzoną wzdłuż
normalnej powierzchni, szczelność i brak odwróconych trójkątów, ciągłość wzoru na
szwie (całkowita liczba powtórzeń), raportowane rozciągnięcie oraz zwrot normalnej.
Tryb UV używa atrapy powierzchni o API jak klasa geometria_cad.Powierzchnia;
prawdziwe wywołania FreeCAD (parameter, normalAt, value) NIE są tu sprawdzane.
"""
import sys
import math
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'))
import siatka  # noqa: E402
import walidacja  # noqa: E402


def param(**zm):
    p = dict(wzor='romby', kierunek='wypukly', podzialka=2., amplituda=.3, margines=.6, krok=.4, tryb='powierzchnia')
    p.update(zm)
    return p


def obrotowa(profil, n=48, zamknij_dol=True, zamknij_gore=True):
    """Bryła obrotowa wokół osi z: profil [(r, z), ...] od dołu do góry; boczna ściana wybrana."""
    pk = [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for r, z in profil for i in range(n)]
    bok = []
    for j in range(len(profil) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            bok += [(a, b, b + n), (a, b + n, a + n)]
    sciany = [dict(punkty=pk, trojkaty=bok, region=1)]
    gora = (len(profil) - 1) * n
    if zamknij_dol:
        sciany.append(dict(punkty=pk + [(0, 0, profil[0][1])], trojkaty=[(len(pk), (i + 1) % n, i) for i in range(n)], region=0))
    if zamknij_gore:
        sciany.append(dict(punkty=pk + [(0, 0, profil[-1][1])],
                           trojkaty=[(len(pk), gora + i, gora + (i + 1) % n) for i in range(n)], region=0))
    return sciany


def generuj(sciany, opis, **zm):
    p = param(sciany=sciany, regiony=[dict(opis, ustawienia={})], **zm)
    info = {}
    trojkaty = list(siatka.generuj(p, info))
    punkty, indeks, t = [], {}, []
    for tr in trojkaty:
        w = []
        for q in tr:
            k = tuple(round(x, 9) for x in q)
            if k not in indeks:
                indeks[k] = len(punkty)
                punkty.append(q)
            w.append(indeks[k])
        t.append(tuple(w))
    walidacja.sprawdz_topologie(punkty, t)
    return punkty, t, info


class TestPodzial(unittest.TestCase):
    """Bisekcja najdłuższej krawędzi + zamiany przekątnych na wąskiej teselacji walca."""

    def test_liczba_i_jakosc_trojkatow(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from test_rozszerzenia import walec
        sciany = walec(n=96, r=10, h=20)   # trójkąty 0,65 × 20 mm, jak z FreeCAD
        punkty, t, _ = generuj([dict(s, region=int(s['wybrana'])) for s in sciany],
                               dict(rodzaj='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0], promien=10), podzialka=3.2, krok=.4)
        # 0.7.0 dzielił wszystkie długie krawędzie naraz: 188 544 trójkątów, krawędzie od 0,005 mm.
        self.assertLess(len(t), 45000)
        boczne = [tr for tr in t if all(0 < punkty[i][2] < 20 for i in tr)]
        krotka = min(math.dist(punkty[a], punkty[b]) for tr in boczne for a, b in ((tr[0], tr[1]), (tr[1], tr[2]), (tr[2], tr[0])))
        self.assertGreater(krotka, .05, 'bez drzazg')
        promienie = [math.hypot(x, y) for x, y, z in punkty if 1 < z < 19]
        self.assertGreaterEqual(min(promienie), 10 - 1e-9, 'nowe wierzchołki leżą na walcu, nie na cięciwach')


class TestStozek(unittest.TestCase):
    PROFIL = [(10, 0), (8, 4), (6, 8)]   # tg α = −0,5 (zwęża się ku górze)

    def opis(self):
        return dict(rodzaj='Cone', os=[0, 0, 1], srodek=[0, 0, 0], promien=10, kat=-math.atan(.5))

    def test_relief_wzdluz_normalnej(self):
        punkty, _, info = generuj(obrotowa(self.PROFIL), self.opis())
        alfa = -math.atan(.5)
        odl = [(math.hypot(x, y) - (10 + z * math.tan(alfa))) * math.cos(alfa) for x, y, z in punkty if 1 < z < 7]
        self.assertGreater(max(odl), .2, 'relief wypukły na zewnątrz stożka')
        self.assertLessEqual(max(odl), .3 + 1e-6)
        # Nowe wierzchołki z podziału są rzutowane na stożek, nie zostają na cięciwach.
        self.assertGreaterEqual(min(odl), -1e-9, 'bez wgłębień przy reliefie wypukłym')
        self.assertAlmostEqual(info['rozciagniecie'], 10 / 6, delta=.05, msg='zagęszczenie wzoru przy mniejszym promieniu')

    def test_okresy_calkowite(self):
        p = param()
        mapa, okres, _ = siatka.mapa_stozka(self.opis(), p, (1, 0, .5), (10, 0, 0), [(10, 0, 0), (6, 0, 8)])
        self.assertEqual(okres, round(math.tau * 8 / 2))
        u1 = mapa((8 * math.cos(3.1), 8 * math.sin(3.1), 4))[0]
        u2 = mapa((8 * math.cos(-3.1), 8 * math.sin(-3.1), 4))[0]
        # Punkty po obu stronach szwu (kąt ±3,1 rad od punktu odniesienia) mają u różniące się
        # prawie o całkowitą liczbę okresów — a wzór okresowy daje na szwie tę samą wysokość.
        self.assertAlmostEqual(abs(u1 - u2), 6.2 / math.tau * okres, places=6)


class TestKula(unittest.TestCase):
    def test_polkula_z_podstawa(self):
        r = 10
        profil = [(r * math.cos(math.radians(k)), r * math.sin(math.radians(k))) for k in range(0, 81, 4)]
        opis = dict(rodzaj='Sphere', os=[0, 0, 1], srodek=[0, 0, 0], promien=r)
        punkty, _, info = generuj(obrotowa(profil, 60), opis, margines=1.)
        odl = [math.dist(q, (0, 0, 0)) - r for q in punkty if .1 < q[2] < 9.8]   # bez płaskiej podstawy u góry
        self.assertGreater(max(odl), .15)
        self.assertLess(max(odl), .3 + 1e-6)
        self.assertGreater(min(odl), -1e-9, 'wierzchołki na sferze — także nowe z podziału')
        self.assertAlmostEqual(info['rozciagniecie'], 1 / math.cos(math.radians(80)), delta=.3)

    def test_zamknieta_sciana_bez_brzegu(self):
        # Pełna kula to jedna ściana bez krawędzi — relief bez wygaszania, siatka nadal szczelna.
        r, n = 8, 40
        profil = [(r * math.cos(math.radians(k)), r * math.sin(math.radians(k))) for k in range(-85, 86, 5)]
        sciany = obrotowa(profil, n)
        # Bieguny leżą na sferze (jak w teselacji FreeCAD), cała powierzchnia to jedna ściana.
        sciany[1]['punkty'][-1], sciany[2]['punkty'][-1] = (0, 0, -r), (0, 0, r)
        for s in sciany[1:]:
            s['region'] = 1
        opis = dict(rodzaj='Sphere', os=[0, 0, 1], srodek=[0, 0, 0], promien=r)
        punkty, _, _ = generuj(sciany, opis, wzor='proste')
        self.assertGreater(max(math.dist(q, (0, 0, 0)) for q in punkty), r + .2)


class TestTorus(unittest.TestCase):
    def torus(self, R=12, rm=3, n=72, k=24):
        pk = [((R + rm * math.cos(math.tau * j / k)) * math.cos(math.tau * i / n),
               (R + rm * math.cos(math.tau * j / k)) * math.sin(math.tau * i / n), rm * math.sin(math.tau * j / k))
              for j in range(k) for i in range(n)]
        t = []
        for j in range(k):
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                c, d = ((j + 1) % k) * n + (i + 1) % n, ((j + 1) % k) * n + i
                t += [(a, b, c), (a, c, d)]
        return [dict(punkty=pk, trojkaty=t, region=1)]

    def test_pelny_torus_bez_szwu(self):
        opis = dict(rodzaj='Toroid', os=[0, 0, 1], srodek=[0, 0, 0], promien=12, promien_maly=3)
        punkty, _, info = generuj(self.torus(), opis, wzor='kratka', podzialka=1.5)
        odl = [math.hypot(math.hypot(x, y) - 12, z) - 3 for x, y, z in punkty]
        self.assertGreater(max(odl), .2)
        self.assertLessEqual(max(odl), .3 + 1e-4)
        self.assertAlmostEqual(info['rozciagniecie'], 15 / 9, delta=.05)

    def test_okres_rury(self):
        opis = dict(rodzaj='Toroid', os=[0, 0, 1], srodek=[0, 0, 0], promien=12, promien_maly=3)
        p = param(podzialka=1.5)
        mapa, okres, _ = siatka.mapa_torusa(opis, p, (1, 0, 0), (15, 0, 0), [(15, 0, 0)])
        self.assertEqual(okres, round(math.tau * 12 / 1.5))
        # Pół obrotu rury to połowa całkowitej liczby powtórzeń wzdłuż v.
        v = mapa((9, 0, 0))[1]
        self.assertAlmostEqual(abs(v), round(math.tau * 3 / 1.5) / 2, places=6)


class TestSzew(unittest.TestCase):
    """Wysokość wzoru tuż przed i tuż za szwem (cięcie gałęzi kąta) musi być ta sama."""

    def test_ciaglosc_wszystkich_wzorow_na_torusie(self):
        import wzory
        opis = dict(rodzaj='Toroid', os=[0, 0, 1], srodek=[0, 0, 0], promien=12, promien_maly=3)
        for wzor in wzory.WZORY:
            with self.subTest(wzor=wzor):
                p = param(wzor=wzor, wzor2='', ziarno=7, rownanie='0.5+0.5*sin(tau*u)', mapa=[2, 2, [0, 1, 1, 0]])
                mapa, okres, _ = siatka.mapa_torusa(opis, p, (1, 0, 0), (15, 0, 0), [(15, 0, 0)])
                h = []
                for kat in (math.pi - 1e-7, -math.pi + 1e-7):
                    u, v, *_ = mapa((15 * math.cos(kat), 15 * math.sin(kat), 0))
                    h.append(wzory.relief(u, v, p, okres, .5))
                self.assertAlmostEqual(h[0], h[1], places=4)


class AtrapaPowierzchni:
    """Paraboloida z = (x² + y²)/40 jako powierzchnia parametryczna u=x, v=y (jak płat B-spline)."""
    okres_u = 0

    def parametry(self, q):
        return q[0], q[1]

    def metryka(self):
        return 1., 1.

    def rozciagniecie(self):
        return 1.25

    def kierunki(self, u, v):
        n = (-u / 20, -v / 20, 1)
        dl = math.sqrt(sum(x * x for x in n))
        su = (1, 0, u / 20)
        ds = math.sqrt(sum(x * x for x in su))
        return tuple(x / dl for x in n), tuple(x / ds for x in su)


class TestUV(unittest.TestCase):
    def plat(self, k=10, a=10):
        z = lambda x, y: (x * x + y * y) / 40  # noqa: E731
        siatka_pkt = [(-a + 2 * a * i / k, -a + 2 * a * j / k) for j in range(k + 1) for i in range(k + 1)]
        gora = [(x, y, z(x, y)) for x, y in siatka_pkt]
        dol = [(x, y, -5) for x, y in siatka_pkt]
        n = k + 1
        tg, td, boki = [], [], []
        for j in range(k):
            for i in range(k):
                a0 = j * n + i
                tg += [(a0, a0 + 1, a0 + n + 1), (a0, a0 + n + 1, a0 + n)]
                td += [(a0, a0 + n + 1, a0 + 1), (a0, a0 + n, a0 + n + 1)]
        obwod = [i for i in range(k)] + [i * n + k for i in range(k)] + [n * n - 1 - i for i in range(k)] + [(k - i) * n for i in range(k)]
        pk = gora + dol
        for s in range(len(obwod)):
            p0, p1 = obwod[s], obwod[(s + 1) % len(obwod)]
            boki += [(p0, p1 + n * n, p1), (p0, p0 + n * n, p1 + n * n)]
        return [dict(punkty=gora, trojkaty=tg, region=1), dict(punkty=dol, trojkaty=td, region=0),
                dict(punkty=pk, trojkaty=boki, region=0)]

    def test_relief_na_placie(self):
        opis = dict(rodzaj='UV', typ='BSplineSurface', _powierzchnia=AtrapaPowierzchni())
        punkty, _, info = generuj(self.plat(), opis)
        wysokosci = [q[2] - (q[0] ** 2 + q[1] ** 2) / 40 for q in punkty if q[2] > -4 and max(abs(q[0]), abs(q[1])) < 8]
        self.assertGreater(max(wysokosci), .2)
        self.assertGreaterEqual(min(wysokosci), -.01)
        self.assertEqual(info['rozciagniecie'], 1.25)

    def test_bez_freecad_jasny_blad(self):
        with self.assertRaises(ValueError) as e:
            generuj(self.plat(), dict(rodzaj='UV', typ='BSplineSurface'))
        self.assertIn('FreeCAD', str(e.exception))

    def test_nieznany_rodzaj(self):
        with self.assertRaises(ValueError):
            generuj(self.plat(), dict(rodzaj='Hiperboloida'))


if __name__ == '__main__':
    unittest.main()


class Wek:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z

    def __sub__(self, o):
        return Wek(self.x - o.x, self.y - o.y, self.z - o.z)

    def __mul__(self, s):
        return Wek(self.x * s, self.y * s, self.z * s)

    @property
    def Length(self):
        return math.sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

    def __iter__(self):
        return iter((self.x, self.y, self.z))


class TestOpisPowierzchni(unittest.TestCase):
    """geometria_cad.opis_powierzchni i Powierzchnia na atrapach obiektów Part (API odwzorowane z dokumentacji)."""

    def setUp(self):
        import types
        self.dawny = sys.modules.get('FreeCAD')
        sys.modules['FreeCAD'] = types.SimpleNamespace(Vector=Wek)
        import geometria_cad
        self.g = geometria_cad

    def tearDown(self):
        if self.dawny is None:
            sys.modules.pop('FreeCAD', None)
        else:
            sys.modules['FreeCAD'] = self.dawny

    def sciana(self, nazwa, **pola):
        import types
        klasa = type(nazwa, (), {})
        s = klasa()
        s.__dict__.update(pola)
        return types.SimpleNamespace(Surface=s)

    def test_analityczne(self):
        os_, sr = Wek(0, 0, 1), Wek(1, 2, 3)
        self.assertEqual(self.g.opis_powierzchni(self.sciana('Cone', Axis=os_, Center=sr, Radius=5, SemiAngle=.2)),
                         dict(rodzaj='Cone', promien=5, kat=.2, os=[0, 0, 1], srodek=[1, 2, 3]))
        self.assertEqual(self.g.opis_powierzchni(self.sciana('Toroid', Axis=os_, Center=sr, MajorRadius=9, MinorRadius=2))['promien_maly'], 2)
        self.assertEqual(self.g.opis_powierzchni(self.sciana('Sphere', Axis=os_, Center=sr, Radius=4))['rodzaj'], 'Sphere')

    def test_dowolna_tylko_w_procesie(self):
        f = self.sciana('BSplineSurface')
        self.assertNotIn('_powierzchnia', self.g.opis_powierzchni(f, w_procesie=False), 'obiekt nie trafia do JSON w trybie zgodności')

    def test_metryka_platu(self):
        import types

        class Plat:   # płat u∈[0,4], v∈[0,2]: x = 3u, y = v, z = 0 — metryka (3, 1)
            def value(self, u, v):
                return Wek(3 * u, v, 0)

            def parameter(self, q):
                return (q.x / 3, q.y)

            def isUPeriodic(self):
                return False
        f = types.SimpleNamespace(Surface=Plat(), ParameterRange=(0, 4, 0, 2), normalAt=lambda u, v: Wek(0, 0, 1))
        pw = self.g.Powierzchnia(f)
        su, sv = pw.metryka()
        self.assertAlmostEqual(su, 3, places=6)
        self.assertAlmostEqual(sv, 1, places=6)
        self.assertAlmostEqual(pw.rozciagniecie(), 1, places=6)
        self.assertEqual(pw.parametry((6, 1, 0)), (2, 1))
        n, t = pw.kierunki(1, 1)
        self.assertEqual(n, (0, 0, 1))
        self.assertAlmostEqual(t[0], 1, places=6)
