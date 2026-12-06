# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Relief parametryczny (obiekt.py) na atrapach geometrii, bez FreeCAD.

Sprawdza logikę: odnajdywanie ścian po edycji bryły (zmiana wysokości,
promienia, kolejności ścian), odmowę przy niejednoznaczności, wykrywanie
nieaktualnego reliefu, automatyczne planowanie aktualizacji, przełączanie
bryła ↔ relief, migrację reliefu 0.7 i serializację proxy.
Nie sprawdza zachowania prawdziwego dokumentu FreeCAD (recompute, FCStd, cofanie).
"""
import sys
import json
import types
import unittest
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]
if 'FreeCAD' not in sys.modules:
    sys.modules['FreeCAD'] = types.ModuleType('FreeCAD')
sys.path.insert(0, str(PROJEKT))
from freecad.SurfaceStudio import obiekt  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from polski import po_polsku  # noqa: E402


def wek(x, y, z):
    return types.SimpleNamespace(x=x, y=y, z=z)


class Plane:
    def __init__(self, normalna):
        self.Axis = wek(*normalna)


class Cylinder:
    def __init__(self, promien, os=(0, 0, 1)):
        self.Radius, self.Axis = promien, wek(*os)


class Sciana:
    def __init__(self, powierzchnia, pole, srodek):
        self.Surface, self.Area, self.CenterOfMass = powierzchnia, pole, wek(*srodek)


class Ksztalt:
    def __init__(self, sciany, mapa=None):
        self.Faces, self.mapa, self.Placement = sciany, mapa or {}, None

    def copy(self):
        return self

    def getElementMappedName(self, nazwa):
        return next(((k, 0) for k, v in self.mapa.items() if v == nazwa), None)

    def getElementName(self, topo):
        return self.mapa.get(topo, topo)


def prostopadloscian(a, b, h):
    """Ściany jak w Pad: boki, dół (normalna −z), góra (+z)."""
    return Ksztalt([
        Sciana(Plane((-1, 0, 0)), b * h, (0, b / 2, h / 2)), Sciana(Plane((1, 0, 0)), b * h, (a, b / 2, h / 2)),
        Sciana(Plane((0, -1, 0)), a * h, (a / 2, 0, h / 2)), Sciana(Plane((0, 1, 0)), a * h, (a / 2, b, h / 2)),
        Sciana(Plane((0, 0, -1)), a * b, (a / 2, b / 2, 0)), Sciana(Plane((0, 0, 1)), a * b, (a / 2, b / 2, h))])


def walec(r, h):
    import math
    return Ksztalt([Sciana(Cylinder(r), 2 * math.pi * r * h, (0, 0, h / 2)),
                    Sciana(Plane((0, 0, 1)), math.pi * r * r, (0, 0, h)), Sciana(Plane((0, 0, -1)), math.pi * r * r, (0, 0, 0))])


class Widok:
    def __init__(self, obj=None):
        self.Visibility, self.Object = True, obj


class Dokument:
    def __init__(self):
        self.Objects, self.Name, self.transakcje = [], 'Test', []

    def addObject(self, typ, nazwa):
        obj = Obiekt(self, nazwa + str(len(self.Objects)))
        if typ.startswith('Mesh::'):
            obj.Mesh = None
        self.Objects.append(obj)
        return obj

    def removeObject(self, nazwa):
        self.Objects = [o for o in self.Objects if o.Name != nazwa]

    def openTransaction(self, nazwa):
        self.transakcje.append(nazwa)

    def commitTransaction(self):
        pass


class Obiekt:
    """Atrapa DocumentObject: onChanged proxy po każdym przypisaniu właściwości (jak w FreeCAD)."""

    def __init__(self, dok, nazwa):
        object.__setattr__(self, 'wlasciwosci', [])
        self.Document, self.Name, self.Label, self.ViewObject = dok, nazwa, nazwa, Widok(self)

    def addProperty(self, typ, nazwa, grupa='', opis=''):
        self.wlasciwosci.append(nazwa)
        object.__setattr__(self, nazwa, False if typ == 'App::PropertyBool' else (None if typ.startswith('App::PropertyLink') else ''))

    def setEditorMode(self, nazwa, tryb):
        pass

    def __setattr__(self, nazwa, wartosc):
        object.__setattr__(self, nazwa, wartosc)
        proxy = self.__dict__.get('Proxy')
        if proxy is not None and nazwa in self.wlasciwosci:
            proxy.onChanged(self, nazwa)


def podpisy(ksztalt, *nazwy):
    return {n: obiekt.podpis_sciany(ksztalt.Faces[int(n[4:]) - 1], ksztalt, n) for n in nazwy}


class TestOdnajdywanieScian(unittest.TestCase):
    def zrodlo(self, ksztalt):
        return types.SimpleNamespace(Shape=ksztalt)

    def test_bez_zmian_ta_sama_nazwa(self):
        k = prostopadloscian(10, 10, 4)
        self.assertEqual(obiekt.odnajdz_sciane(self.zrodlo(k), 'Face6', podpisy(k, 'Face6')['Face6']), 'Face6')

    def test_zmiana_wysokosci_pad(self):
        # Góra pozostaje jedyną płaszczyzną z normalną +z, choć przesunęła się z z=4 na z=6.
        przed = podpisy(prostopadloscian(10, 10, 4), 'Face6', 'Face2')
        po = self.zrodlo(prostopadloscian(10, 10, 6))
        self.assertEqual(obiekt.odnajdz_sciane(po, 'Face6', przed['Face6']), 'Face6')
        self.assertEqual(obiekt.odnajdz_sciane(po, 'Face2', przed['Face2']), 'Face2')

    def test_zmiana_kolejnosci_scian(self):
        przed = podpisy(prostopadloscian(10, 10, 4), 'Face6')['Face6']
        k = prostopadloscian(10, 12, 4)
        k.Faces.reverse()   # inna numeracja po edycji szkicu
        self.assertEqual(obiekt.odnajdz_sciane(self.zrodlo(k), 'Face6', przed), 'Face1')

    def test_zmiana_promienia_walca(self):
        przed = podpisy(walec(3, 10), 'Face1')['Face1']
        self.assertEqual(obiekt.odnajdz_sciane(self.zrodlo(walec(3.5, 12)), 'Face1', przed), 'Face1')

    def test_znikniecie_sciany_nie_trafia_w_gore(self):
        przed = podpisy(prostopadloscian(10, 10, 4), 'Face5')['Face5']
        k = prostopadloscian(10, 10, 4)
        del k.Faces[4]   # dolna ściana zniknęła (np. zaokrąglenie przerobiło ją na inną)
        with self.assertRaises(obiekt.BladOdnajdywania):
            obiekt.odnajdz_sciane(self.zrodlo(k), 'Face5', przed)

    def test_niejednoznacznosc_odrzucona(self):
        # Dwa jednakowe występy: po zmianie obie górne ściany są równie podobne — nie zgadujemy.
        przed = Ksztalt([Sciana(Plane((0, 0, 1)), 4, (0, 0, 5)), Sciana(Plane((0, 0, 1)), 4, (10, 0, 5))])
        podpis = podpisy(przed, 'Face1')['Face1']
        po = Ksztalt([Sciana(Plane((0, 0, 1)), 6, (5, 0, 7)), Sciana(Plane((0, 0, 1)), 6, (5, 0.1, 7))])
        with self.assertRaises(obiekt.BladOdnajdywania) as blad:
            obiekt.odnajdz_sciane(self.zrodlo(po), 'Face1', podpis)
        self.assertIn('Wskaż tę ścianę ponownie', po_polsku(blad.exception))

    def test_nazwa_topologiczna_ma_pierwszenstwo(self):
        k = prostopadloscian(10, 10, 4)
        k.mapa = {';g1;SKT': 'Face6'}
        podpis = podpisy(k, 'Face6')['Face6']
        self.assertEqual(podpis['topo'], ';g1;SKT')
        po = prostopadloscian(10, 10, 9)
        po.mapa = {';g1;SKT': 'Face6'}
        self.assertEqual(obiekt.odnajdz_sciane(self.zrodlo(po), 'Face6', podpis), 'Face6')

    def test_dwa_wpisy_na_jedna_sciane(self):
        przed = Ksztalt([Sciana(Plane((0, 0, 1)), 4, (0, 0, 5)), Sciana(Plane((0, 0, 1)), 4, (3, 0, 5))])
        wpisy = {n: dict(parametry={}, podpis=p) for n, p in podpisy(przed, 'Face1', 'Face2').items()}
        po = Ksztalt([Sciana(Plane((0, 0, 1)), 4, (1, 0, 5))])
        with self.assertRaises(obiekt.BladOdnajdywania):
            obiekt.dopasuj_wpisy(self.zrodlo(po), wpisy)

    def test_dopasowanie_aktualizuje_podpis(self):
        przed = podpisy(prostopadloscian(10, 10, 4), 'Face6')
        po = self.zrodlo(prostopadloscian(10, 10, 6))
        wynik = obiekt.dopasuj_wpisy(po, {'Face6': dict(parametry={'wzor': 'x'}, podpis=przed['Face6'])})
        self.assertEqual(wynik['Face6']['podpis']['srodek'][2], 6)
        self.assertEqual(wynik['Face6']['parametry'], {'wzor': 'x'})


class TestRelief(unittest.TestCase):
    def setUp(self):
        sys.modules['FreeCAD'].GuiUp = True   # widok w atrapie istnieje; WidokReliefu nie jest tworzony
        self.dok = Dokument()
        self.zrodlo = self.dok.addObject('PartDesign::Body', 'Pad')
        self.zrodlo.Shape = prostopadloscian(10, 10, 4)
        self.planowane = []
        obiekt._planista = self.planowane.append

    def tearDown(self):
        obiekt._planista = None
        sys.modules['FreeCAD'].GuiUp = False

    def relief(self):
        obj = self.dok.addObject('Mesh::FeaturePython', 'Relief')
        obiekt.Relief(obj)
        obj.Zrodlo = self.zrodlo
        obj.PodpisZrodla = obiekt.podpis_zrodla(self.zrodlo.Shape)
        return obj

    def test_wlasciwosci_i_domyslne(self):
        r = self.relief()
        for nazwa, *_ in obiekt.WLASCIWOSCI:
            self.assertTrue(hasattr(r, nazwa), nazwa)
        self.assertTrue(r.Aktywny)
        self.assertFalse(r.AutoAktualizacja)
        self.assertTrue(obiekt.jest_parametryczny(r))
        # Utworzenie reliefu nie zmienia widoczności bryły — o tym decyduje panel (opcja „ukryj”).
        self.assertTrue(self.zrodlo.ViewObject.Visibility)

    def test_wykrywa_zmiane_bryly(self):
        r = self.relief()
        r.Proxy.execute(r)
        self.assertFalse(r.Nieaktualny)
        self.zrodlo.Shape = prostopadloscian(10, 10, 6)
        r.Proxy.execute(r)
        self.assertTrue(r.Nieaktualny)
        self.assertIn('wymaga aktualizacji', po_polsku(r.Status))
        self.assertEqual(self.planowane, [], 'bez AutoAktualizacja nie wolno planować przeliczenia')

    def test_auto_aktualizacja_planuje(self):
        r = self.relief()
        r.AutoAktualizacja = True
        self.zrodlo.Shape = prostopadloscian(12, 10, 4)
        r.Proxy.execute(r)
        self.assertEqual(self.planowane, [r])

    def test_brak_zrodla(self):
        r = self.relief()
        r.Zrodlo = None
        r.Proxy.execute(r)
        self.assertTrue(r.Nieaktualny)

    def test_przelaczanie_bryla_relief(self):
        r = self.relief()
        obiekt.przelacz_aktywny(r)
        self.assertFalse(r.Aktywny)
        self.assertFalse(r.ViewObject.Visibility)
        self.assertTrue(self.zrodlo.ViewObject.Visibility)
        obiekt.przelacz_aktywny(r)
        self.assertTrue(r.ViewObject.Visibility)
        self.assertFalse(self.zrodlo.ViewObject.Visibility)
        self.assertEqual(len(self.dok.transakcje), 2, 'każde przełączenie to osobna operacja do cofnięcia')

    def test_odczyt_dokumentu_nie_przelacza_widocznosci(self):
        r = self.relief()
        r.Proxy.loads(None)
        object.__setattr__(r, 'State', ['Restore'])   # FreeCAD oznacza tak obiekt w trakcie odczytu FCStd
        self.zrodlo.ViewObject.Visibility = True
        r.Aktywny = False
        r.Aktywny = True   # odtwarzanie właściwości z pliku
        self.assertTrue(self.zrodlo.ViewObject.Visibility)
        object.__setattr__(r, 'State', [])
        r.Proxy.onDocumentRestored(r)
        r.Aktywny = False
        self.assertFalse(r.ViewObject.Visibility)

    def test_wklejona_kopia_reaguje_bez_onDocumentRestored(self):
        # Wklejenie (Ctrl+C/V) odtwarza proxy przez loads; onDocumentRestored może nie nastąpić.
        r = self.relief()
        kopia = obiekt.Relief.__new__(obiekt.Relief)
        kopia.loads(None)
        object.__setattr__(r, 'Proxy', kopia)
        r.Aktywny = False
        self.assertFalse(r.ViewObject.Visibility)
        self.assertTrue(self.zrodlo.ViewObject.Visibility)

    def test_usunieta_bryla(self):
        r = self.relief()
        self.dok.removeObject(self.zrodlo.Name)
        r.Zrodlo = None   # FreeCAD zeruje łącze do usuniętego obiektu
        r.Proxy.execute(r)
        self.assertTrue(r.Nieaktualny)
        self.assertIn('Brak bryły', po_polsku(r.Status))

    def test_serializacja_proxy(self):
        r = self.relief()
        json.dumps(r.Proxy.dumps())
        self.assertIsNone(r.Proxy.__getstate__())

    def test_brakujace_wlasciwosci_po_odczycie(self):
        r = self.relief()
        r.wlasciwosci.remove('AutoAktualizacja')
        del r.__dict__['AutoAktualizacja']
        r.Proxy.onDocumentRestored(r)
        self.assertFalse(r.AutoAktualizacja)

    def test_migracja_reliefu_07(self):
        stary = self.dok.addObject('Mesh::Feature', 'SurfaceStudioRelief')
        stary.Label, stary.Mesh = 'Relief — Pad', 'siatka'
        object.__setattr__(stary, 'Zrodlo', self.zrodlo)
        wpisy = {'Face6': dict(parametry={'wzor': 'molet_rge'}, podpis=podpisy(self.zrodlo.Shape, 'Face6')['Face6'])}
        object.__setattr__(stary, 'ScianyJSON', json.dumps(wpisy))
        object.__setattr__(stary, 'ParametryJSON', '{"wzor": "molet_rge"}')
        nowy = obiekt.przenies_relief(self.dok, stary)
        self.assertNotIn(stary, self.dok.Objects)
        self.assertEqual((nowy.Label, nowy.Mesh, nowy.Zrodlo), ('Relief — Pad', 'siatka', self.zrodlo))
        self.assertEqual(obiekt.wpisy_reliefu(nowy), wpisy)
        self.assertTrue(obiekt.jest_parametryczny(nowy))
        self.assertIsInstance(nowy.ViewObject.Proxy, obiekt.WidokReliefu)
        self.assertTrue(nowy.ViewObject.Proxy.getIcon().endswith('relief.svg'))
        nowy.Nieaktualny = True
        self.assertTrue(nowy.ViewObject.Proxy.getIcon().endswith('relief_nieaktualny.svg'))

    def test_znajdz_relief(self):
        r = self.relief()
        self.assertIs(obiekt.znajdz_relief(self.zrodlo), r)


if __name__ == '__main__':
    unittest.main()
