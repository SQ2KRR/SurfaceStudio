# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Panel Qt poza FreeCAD: PySide6 w trybie offscreen i atrapy modułów FreeCAD.

Sprawdza przepływ pracy na ścianach (wskazywanie kliknięciem, dołączanie ścian,
wczytanie, usuwanie, proces roboczy, postęp, limit czasu, anulowanie). NIE zastępuje próby w prawdziwym FreeCAD:
atrapy nie odtwarzają API dokumentu, Part, Mesh ani rysowania Coin3D.
"""
import os
import sys
import json
import time
import types
import struct
import tempfile
import unittest
from pathlib import Path

try:
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    QtWidgets = None

PROJEKT = Path(__file__).resolve().parents[1]


class Widok:
    def __init__(self):
        self.Visibility = True

    def hide(self):
        self.Visibility = False

    def show(self):
        self.Visibility = True


class Obiekt:
    def __init__(self, dok, nazwa):
        self.Document, self.Name, self.Label, self.Mesh = dok, nazwa, nazwa, None
        self.ViewObject = Widok()

    def addProperty(self, typ, nazwa, grupa='', opis=''):
        setattr(self, nazwa, None)

    def setEditorMode(self, nazwa, tryb):
        pass


class Dokument:
    def __init__(self, nazwa):
        self.Name, self.Objects, self.transakcje = nazwa, [], []

    def addObject(self, typ, nazwa):
        obj = Obiekt(self, nazwa + str(len(self.Objects)))
        self.Objects.append(obj)
        return obj

    def getObject(self, nazwa):
        return next((o for o in self.Objects if o.Name == nazwa), None)

    def removeObject(self, nazwa):
        self.Objects = [o for o in self.Objects if o.Name != nazwa]

    def openTransaction(self, nazwa):
        self.transakcje.append(nazwa)

    def commitTransaction(self):
        pass

    def abortTransaction(self):
        pass

    def recompute(self):
        pass


class SiatkaAtrapa:
    def __init__(self, sciezka):
        with open(sciezka, 'rb') as f:
            f.read(80)
            self.CountFacets = struct.unpack('<I', f.read(4))[0]


class Plane:
    def __init__(self, normalna=(0, 0, 1)):
        self.Axis = types.SimpleNamespace(**dict(zip('xyz', normalna)))


class Sciana:
    """Ściana prostopadłościanu 10×10×4: zakres (min, max) w każdej osi."""
    def __init__(self, lo, hi):
        # Normalna zewnętrzna: oś, w której ściana jest płaska; zwrot od środka prostopadłościanu.
        os = next(i for i in range(3) if lo[i] == hi[i])
        self.lo, self.hi = lo, hi
        self.Surface = Plane(tuple((-1 if lo[i] == 0 else 1) if i == os else 0 for i in range(3)))
        boki = [h - l for l, h in zip(lo, hi) if h > l]
        self.Area = boki[0] * boki[1]
        self.CenterOfMass = types.SimpleNamespace(**dict(zip('xyz', ((l + h) / 2 for l, h in zip(lo, hi)))))

    def distToShape(self, punkt):
        d = [max(l - q, 0, q - h) for l, h, q in zip(self.lo, self.hi, punkt)]
        return (sum(x * x for x in d) ** .5,)


class Bryla:
    # Kolejność ścian jak w atrapie Part procesu roboczego (test_worker_freecad).
    def __init__(self):
        self.Faces = [Sciana((0, 0, 0), (0, 10, 4)), Sciana((10, 0, 0), (10, 10, 4)), Sciana((0, 0, 0), (10, 0, 4)),
                      Sciana((0, 10, 0), (10, 10, 4)), Sciana((0, 0, 0), (10, 10, 0)), Sciana((0, 0, 4), (10, 10, 4))]
        self.Placement = None

    def copy(self):
        return self

    def exportBrep(self, sciezka):
        Path(sciezka).write_text('atrapa', encoding='utf-8')


class Widok3D:
    """Widok 3D: rejestr wywołań zwrotnych myszy i zadane trafienia pod kursorem."""
    def __init__(self):
        self.wywolania, self.trafienia = {}, []

    def addEventCallback(self, typ, funkcja):
        self.wywolania[id(funkcja)] = funkcja
        return id(funkcja)

    def removeEventCallback(self, typ, uchwyt):
        self.wywolania.pop(uchwyt, None)

    def getObjectsInfo(self, pozycja):
        return self.trafienia

    def klik(self, obj, punkt, skladnik='', ctrl=False):
        self.trafienia = [dict(Document='Test', Object=obj.Name, Component=skladnik, x=punkt[0], y=punkt[1], z=punkt[2])]
        for funkcja in list(self.wywolania.values()):
            funkcja(dict(Type='SoMouseButtonEvent', State='DOWN', Button='BUTTON1', Position=(100, 100), CtrlDown=ctrl))


def zainstaluj_atrapy(katalog_uzytkownika):
    dok = Dokument('Test')
    app = types.ModuleType('FreeCAD')
    app.komunikaty = []
    app.getHomePath = lambda: str(Path(sys.executable).parent)
    app.getUserAppDataDir = lambda: str(katalog_uzytkownika)
    app.listDocuments = lambda: {dok.Name: dok}
    app.getDocument = lambda n: dok
    app.ActiveDocument = dok
    app.newDocument = lambda n: dok
    app.Console = types.SimpleNamespace(PrintMessage=app.komunikaty.append, PrintError=app.komunikaty.append)
    gui = types.ModuleType('FreeCADGui')
    gui.getMainWindow = lambda: None
    gui.zaznaczone = []
    gui.zaznaczone_ex = []
    gui.Selection = types.SimpleNamespace(getSelection=lambda: list(gui.zaznaczone), getSelectionEx=lambda: list(gui.zaznaczone_ex))
    gui.activeDocument = lambda: None
    gui.ActiveDocument = types.SimpleNamespace(ActiveView=Widok3D())
    mesh = types.ModuleType('Mesh')
    mesh.Mesh = SiatkaAtrapa
    pyside = types.ModuleType('PySide')
    pyside.QtCore, pyside.QtGui, pyside.QtWidgets = QtCore, QtGui, QtWidgets
    part = types.ModuleType('Part')
    part.Vertex = lambda punkt: tuple(punkt)
    # Proces roboczy ładuje atrapy FreeCAD/Part z plików (jak prawdziwy FreeCAD z katalogu bin).
    atrapy_cad = Path(katalog_uzytkownika) / 'cad'
    atrapy_cad.mkdir()
    from test_worker_freecad import ATRAPA_FREECAD, ATRAPA_PART
    (atrapy_cad / 'FreeCAD.py').write_text(ATRAPA_FREECAD, encoding='utf-8')
    (atrapy_cad / 'Part.py').write_text(ATRAPA_PART, encoding='utf-8')
    sys.path.append(str(atrapy_cad))
    sys.modules.update({'FreeCAD': app, 'FreeCADGui': gui, 'Mesh': mesh, 'PySide': pyside, 'Part': part})
    return app, gui, dok


def czekaj(warunek, limit=120):
    koniec = time.monotonic() + limit
    while not warunek() and time.monotonic() < koniec:
        QtWidgets.QApplication.processEvents(QtCore.QEventLoop.ProcessEventsFlag.AllEvents, 50)
        time.sleep(.01)
    return warunek()


@unittest.skipIf(QtWidgets is None, 'PySide6 niedostępne')
class TestPanelQt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.aplikacja = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        cls.katalog = tempfile.TemporaryDirectory()
        cls.app, cls.gui, cls.dok = zainstaluj_atrapy(cls.katalog.name)
        cls.widok = cls.gui.ActiveDocument.ActiveView
        sys.path.insert(0, str(PROJEKT))
        sys.path.insert(0, str(PROJEKT / 'tests'))
        from freecad.SurfaceStudio import surface_panel, jezyki
        cls.modul = surface_panel
        # Panel po polsku przez prawdziwy plik QM — asercje na polskich tekstach sprawdzają też tłumaczenie.
        cls.tlumacz = QtCore.QTranslator()
        assert cls.tlumacz.load(str(jezyki.TLUMACZENIA / 'SurfaceStudio_pl.qm'))
        jezyki.ustaw_tlumacza(cls.tlumacz)

    @classmethod
    def tearDownClass(cls):
        cls.katalog.cleanup()

    def setUp(self):
        self.dok.Objects[:] = []
        self.zrodlo = Obiekt(self.dok, 'Pad')
        self.zrodlo.Shape = Bryla()
        self.dok.Objects.append(self.zrodlo)
        self.panel = self.modul.Panel()
        self.modul.PANEL = self.panel   # automatyczna aktualizacja korzysta z panelu globalnego
        self.panel.show()
        self.assertTrue(czekaj(lambda: self.panel.pre_proces is None and not self.panel.timer.isActive(), 30))
        self.panel.pola['amplituda'].setValue(.3)

    def tearDown(self):
        self.modul.PANEL = None
        self.panel.timer.stop()
        self.panel.close()
        self.panel.deleteLater()

    def generuj_i_czekaj(self):
        widziane = []
        self.panel.postep.valueChanged.connect(widziane.append)
        self.panel.generuj()
        self.assertTrue(czekaj(lambda: self.panel.proces is None), 'proces nie zakończył się')
        self.assertTrue(czekaj(lambda: not self.panel.monitor.timer.isActive(), 10))
        return widziane

    def relief(self):
        return self.modul.znajdz_relief(self.zrodlo)

    def test_wskazywanie_wlaczone_po_otwarciu(self):
        self.assertTrue(self.panel.wskazuj.isChecked())
        self.assertEqual(len(self.widok.wywolania), 1)
        self.panel.hide()
        self.assertEqual(len(self.widok.wywolania), 0, 'ukryty panel nie przechwytuje kliknięć')

    def test_kolejne_sciany_klikane_w_relief(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        self.assertIn('Face6', p.wybrane.text())
        p.wybierz('skora')
        postep = self.generuj_i_czekaj()
        self.assertIn('Gotowe', p.status.text(), p.status.text())
        relief = self.relief()
        self.assertFalse(self.zrodlo.ViewObject.Visibility, 'bryła ukryta — widać tylko relief')
        liczba = len(self.dok.Objects)
        # Kolejna ściana: kliknięcie trafia w relief (bryła ukryta), punkt na ścianie x=10.
        self.widok.klik(relief, (10.2, 5, 2))
        self.assertIn('Face2', p.wybrane.text())
        self.assertNotIn('Face6', p.wybrane.text(), 'zwykłe kliknięcie zastępuje wybór')
        p.wybierz('molet_rge')
        self.generuj_i_czekaj()
        sciany = json.loads(relief.ScianyJSON)
        self.assertEqual((sciany['Face6']['parametry']['wzor'], sciany['Face2']['parametry']['wzor']), ('skora', 'molet_rge'))
        self.assertEqual(len(self.dok.Objects), liczba, 'kolejna ściana nie tworzy nowego obiektu')
        self.assertIn('Face2, Face6', p.status.text())
        pomiar = json.loads((Path(self.katalog.name) / 'SurfaceStudio-pomiary.jsonl').read_text(encoding='utf-8').splitlines()[-1])
        print('\n  pomiar panelu (offscreen, atrapy):', pomiar, '; postęp:', sorted(set(postep))[:6])

    def test_ctrl_dodaje_i_usuwa_sciany(self):
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        self.widok.klik(self.zrodlo, (10, 5, 2), 'Face2', ctrl=True)
        self.widok.klik(self.zrodlo, (5, 10, 2), 'Face4', ctrl=True)
        self.assertEqual(self.panel.wskazywanie.nazwy, ['Face6', 'Face2', 'Face4'])
        self.widok.klik(self.zrodlo, (10, 5, 2), 'Face2', ctrl=True)
        self.assertEqual(self.panel.wskazywanie.nazwy, ['Face6', 'Face4'])
        self.panel.wybierz('romby')
        self.generuj_i_czekaj()
        self.assertEqual(sorted(json.loads(self.relief().ScianyJSON)), ['Face4', 'Face6'])
        self.panel.wyczysc_przycisk.click()
        self.assertIn('Brak wybranych ścian', self.panel.wybrane.text())

    def test_wczytanie_i_usuwanie(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        self.widok.klik(self.zrodlo, (10, 5, 2), 'Face2', ctrl=True)
        p.wybierz('kolczuga')
        self.generuj_i_czekaj()
        relief = self.relief()
        p.wybierz('romby')
        self.widok.klik(relief, (5, 5, 4.2))
        p.wczytaj_przycisk.click()
        self.assertEqual(p.kod_wzoru(), 'kolczuga')
        p.usun_przycisk.click()
        self.assertTrue(czekaj(lambda: p.proces is None))
        self.assertTrue(czekaj(lambda: not p.monitor.timer.isActive(), 10))
        self.assertEqual(list(json.loads(relief.ScianyJSON)), ['Face2'])
        self.widok.klik(relief, (10.1, 5, 2))
        p.usun_przycisk.click()
        self.assertIsNone(self.relief())
        self.assertTrue(self.zrodlo.ViewObject.Visibility)

    def test_relief_parametryczny_i_aktualizacja(self):
        p, obiekt = self.panel, self.modul.obiekt
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('molet_rge')
        self.generuj_i_czekaj()
        relief = self.relief()
        self.assertTrue(obiekt.jest_parametryczny(relief), 'nowy relief to obiekt parametryczny')
        self.assertFalse(relief.Nieaktualny)
        relief.Proxy.execute(relief)
        self.assertFalse(relief.Nieaktualny, 'podpis bryły zapisany przy generowaniu')
        # Edycja bryły zmienia numerację ścian: góra staje się Face1.
        self.zrodlo.Shape.Faces.reverse()
        relief.Proxy.execute(relief)
        self.assertTrue(relief.Nieaktualny)
        self.assertTrue(p.aktualizuj_relief(relief))
        self.assertTrue(czekaj(lambda: p.proces is None))
        self.assertIn('Gotowe', p.status.text(), p.status.text())
        self.assertEqual(list(json.loads(relief.ScianyJSON)), ['Face1'])
        self.assertEqual(json.loads(relief.ScianyJSON)['Face1']['parametry']['wzor'], 'molet_rge')
        self.assertFalse(relief.Nieaktualny)
        self.assertIs(self.relief(), relief, 'aktualizacja nie tworzy nowego obiektu')

    def test_automatyczna_aktualizacja(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('skora')
        self.generuj_i_czekaj()
        relief = self.relief()
        relief.AutoAktualizacja = True
        self.zrodlo.Shape.Faces.reverse()
        relief.Proxy.execute(relief)   # FreeCAD wywołuje execute przy przeliczaniu dokumentu
        self.assertIsNone(p.proces, 'generowanie nie startuje wewnątrz przeliczania')
        self.assertTrue(czekaj(lambda: p.proces is not None, 5), 'aktualizacja zaplanowana po przeliczeniu')
        self.assertTrue(czekaj(lambda: p.proces is None))
        self.assertFalse(relief.Nieaktualny, p.status.text())

    def test_niejednoznacznosc_nie_nadpisuje_reliefu(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('skora')
        self.generuj_i_czekaj()
        relief = self.relief()
        przed = relief.ScianyJSON
        del self.zrodlo.Shape.Faces[5]   # górnej ściany nie ma — żadnego zgadywania
        self.assertFalse(p.aktualizuj_relief(relief))
        self.assertIsNone(p.proces)
        self.assertIn('ponownie', p.status.text())
        self.assertIn('ponownie', relief.Status)
        self.assertEqual(relief.ScianyJSON, przed)

    def test_migracja_reliefu_z_07(self):
        p, obiekt = self.panel, self.modul.obiekt
        stary = self.dok.addObject('Mesh::Feature', 'SurfaceStudioRelief')
        stary.Label, stary.Zrodlo, stary.ParametryJSON = 'Relief — Pad', self.zrodlo, '{}'
        podpis = obiekt.podpis_sciany(self.zrodlo.Shape.Faces[5])
        stary.ScianyJSON = json.dumps({'Face6': dict(parametry=dict(wzor='skora', amplituda=.3), podpis=podpis)})
        self.widok.klik(self.zrodlo, (10, 5, 2), 'Face2')
        p.wybierz('romby')
        self.generuj_i_czekaj()
        relief = self.relief()
        self.assertIsNot(relief, stary)
        self.assertNotIn(stary, self.dok.Objects)
        self.assertTrue(obiekt.jest_parametryczny(relief))
        self.assertEqual(relief.Label, 'Relief — Pad')
        self.assertEqual(sorted(json.loads(relief.ScianyJSON)), ['Face2', 'Face6'])

    def test_edycja_reliefu_z_drzewa(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        self.widok.klik(self.zrodlo, (10, 5, 2), 'Face2', ctrl=True)
        p.wybierz('kolczuga')
        self.generuj_i_czekaj()
        p.wybierz('romby')
        p.wskazywanie.wyczysc()
        p.edytuj_relief(self.relief())
        self.assertEqual(p.wskazywanie.nazwy, ['Face2', 'Face6'])
        self.assertEqual(p.kod_wzoru(), 'kolczuga')

    def test_generator_bryl(self):
        p = self.panel
        p.tryb_bryla()
        self.assertFalse(p.sekcja_scian.isVisibleTo(p))
        self.assertTrue(p.sekcja_bryly.isVisibleTo(p))
        self.assertFalse(p.wskazuj.isChecked(), 'w trybie bryły kliknięcia w widoku nie wybierają ścian')
        p.ksztalt.setCurrentIndex(p.ksztalt.findData('tuleja'))
        uklad = p.sekcja_bryly.layout()
        self.assertTrue(uklad.isRowVisible(p.wymiary['otwor']))
        self.assertFalse(uklad.isRowVisible(p.wymiary['gorna_srednica']))
        p.wymiary['szerokosc'].setValue(20)
        p.wymiary['wysokosc'].setValue(10)
        p.wymiary['otwor'].setValue(8)
        p.wybierz('molet_rge')
        przed = len(self.dok.Objects)
        self.generuj_i_czekaj()
        self.assertIn('Gotowe', p.status.text(), p.status.text())
        nowy = self.dok.Objects[-1]
        self.assertEqual(len(self.dok.Objects), przed + 1)
        self.assertTrue(nowy.Label.startswith('Tuleja'), nowy.Label)
        self.assertTrue(self.zrodlo.ViewObject.Visibility, 'bryła z dokumentu nietknięta')
        self.assertEqual(json.loads(nowy.ParametryJSON)['otwor'], 8)
        self.assertIn('Zębów na obwodzie', p.status.text())
        p.tryb_scian()
        self.assertTrue(p.sekcja_scian.isVisibleTo(p))
        self.assertTrue(p.wskazuj.isChecked())

    def test_bryla_kula_ignoruje_otwor(self):
        p = self.panel
        p.tryb_bryla()
        p.ksztalt.setCurrentIndex(p.ksztalt.findData('kula'))
        w = p.ustawienia()
        self.assertEqual((w['ksztalt'], w['otwor'], w['wysokosc']), ('kula', 0, w['szerokosc']))
        self.modul.silnik.parametry(w)

    def test_zmiana_bryly_w_trakcie_odrzuca_wynik(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('skora')
        self.generuj_i_czekaj()
        relief = self.relief()
        przed = (relief.ScianyJSON, relief.Mesh)
        p.wybierz('romby')
        p.generuj()
        self.assertIsNotNone(p.proces)
        self.zrodlo.Shape.Faces.reverse()   # użytkownik edytuje bryłę, gdy proces liczy
        self.assertTrue(czekaj(lambda: p.proces is None))
        self.assertIn('odrzucono', p.status.text())
        self.assertEqual((relief.ScianyJSON, relief.Mesh), przed, 'ostatni poprawny relief zachowany')
        self.assertTrue(relief.Nieaktualny)

    def test_usuniecie_bryly_w_trakcie(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('skora')
        przed = len(self.dok.Objects)
        p.generuj()
        self.dok.removeObject(self.zrodlo.Name)
        self.assertTrue(czekaj(lambda: p.proces is None))
        self.assertIn('usunięta', p.status.text())
        self.assertEqual(len(self.dok.Objects), przed - 1, 'nie powstał relief bez bryły')

    def test_automatyczna_aktualizacja_w_kolejce(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('skora')
        self.generuj_i_czekaj()
        relief = self.relief()
        relief.AutoAktualizacja = True
        p.wybierz('voronoi')
        p.generuj()   # trwa inne obliczenie
        self.zrodlo.Shape.Faces.reverse()
        relief.Nieaktualny = True
        p.aktualizuj_relief(relief, automatycznie=True)
        self.assertEqual(len(p.oczekujace), 1, 'aktualizacja czeka na zakończenie bieżącego procesu')
        self.assertTrue(czekaj(lambda: p.proces is None and not p.oczekujace))
        self.assertTrue(czekaj(lambda: p.proces is None))
        self.assertFalse(relief.Nieaktualny, p.status.text())

    def test_aktualizacja_bez_bryly(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('skora')
        self.generuj_i_czekaj()
        relief = self.relief()
        relief.Zrodlo = None
        self.assertFalse(p.aktualizuj_relief(relief))
        self.assertIn('bryły źródłowej', p.status.text())

    def test_podglad_na_modelu(self):
        p = self.panel
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('skora')
        przed, transakcje = len(self.dok.Objects), len(self.dok.transakcje)
        p.podglad_na_modelu()
        self.assertTrue(czekaj(lambda: p.proces is None))
        self.assertIn('Podgląd', p.status.text(), p.status.text())
        podglad = self.dok.getObject(p.podglad_obiekt[1])
        self.assertIsNotNone(podglad)
        self.assertIsNone(self.relief(), 'podgląd nie tworzy reliefu')
        self.assertFalse(self.zrodlo.ViewObject.Visibility)
        self.assertEqual(len(self.dok.transakcje), transakcje, 'podgląd nie jest operacją dokumentu do cofania')
        self.generuj_i_czekaj()
        self.assertIsNone(self.dok.getObject(podglad.Name), 'podgląd znika po nałożeniu wzoru')
        self.assertEqual(len(self.dok.Objects), przed + 1)

    def test_strefy_i_maska_z_obrazu(self):
        p = self.panel
        p.dodaj_strefe(dict(u0=0, u1=.4, v0=0, v1=1, wzor='proste', amplituda=.3))
        p.dodaj_strefe(dict(u0=.6, u1=1, v0=.2, v1=.8))
        obraz = Path(self.katalog.name) / 'maska.png'
        img = QtGui.QImage(8, 8, QtGui.QImage.Format.Format_RGB32)
        img.fill(QtGui.QColor('white'))
        img.save(str(obraz))
        p.wczytaj_maske_obrazu(str(obraz))
        u = p.ustawienia()
        self.assertEqual(len(u['strefy']), 2)
        self.assertEqual(u['strefy'][0]['wzor'], 'proste')
        self.assertEqual(u['maska'][0], 128)   # obraz skalowany do 128 px
        p.usun_maske()
        p.strefy_tabela.setRowCount(0)
        p.zastosuj(u)
        self.assertEqual(p.strefy_tabela.rowCount(), 2)
        self.assertIsNotNone(p.maska)
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('romby')
        self.generuj_i_czekaj()
        self.assertIn('Gotowe', p.status.text(), p.status.text())

    def test_przywroc_domyslne_i_jezyk(self):
        p = self.panel
        p.pola['podzialka'].setValue(7)
        p.wybierz('skora')
        p.przywroc_domyslne()
        self.assertEqual((p.pola['podzialka'].value(), p.kod_wzoru()), (1, 'molet_rge'))
        p.odswiez_menu_opcji()
        jezyk = p.opcje.menu().actions()[0].menu()
        self.assertEqual(len(jezyk.actions()), 17, 'jak w FreeCAD + 16 języków')
        p.ustaw_jezyk('de')
        self.assertEqual(self.modul.ustawienie('jezyk', ''), 'de')
        p.ustaw_jezyk('')

    def test_zly_zestaw_odrzucony(self):
        p = self.panel
        plik = p.plik_zestawow()
        plik.write_text(json.dumps(dict(format='SurfaceStudio-zestawy', wersja=1, zestawy={
            'zły': dict(wzor='romby', podzialka=1e9), 'równanie': dict(wzor='rownanie', rownanie='__import__("os")')})), encoding='utf-8')
        przed = p.pola['podzialka'].value()
        p.zastosuj_zestaw('zły')
        self.assertIn('Błąd zestawu', p.status.text())
        self.assertEqual(p.pola['podzialka'].value(), przed)
        p.zastosuj_zestaw('równanie')
        self.assertIn('Błąd zestawu', p.status.text())
        plik.write_text('{uszkodzony', encoding='utf-8')
        p.odswiez_menu_zestawow()
        self.assertIn('Błąd biblioteki zestawów', p.status.text())
        plik.unlink()

    def test_uklad_w_innych_jezykach(self):
        """Panel po niemiecku i japońsku: formularz mieści się bez przewijania w bok; zrzuty do dokumentacji."""
        from freecad.SurfaceStudio import jezyki
        for kod in ('de', 'ja'):
            t = QtCore.QTranslator()
            self.assertTrue(t.load(str(jezyki.TLUMACZENIA / f'SurfaceStudio_{kod}.qm')))
            jezyki.ustaw_tlumacza(t)
            try:
                panel = self.modul.Panel()
                panel.resize(1000, 760)
                panel.show()
                czekaj(lambda: panel.pre_proces is None and not panel.timer.isActive(), 10)
                przew = panel.findChildren(QtWidgets.QScrollArea)[0]
                self.assertLessEqual(przew.widget().minimumSizeHint().width(), przew.viewport().width() + 2, kod)
                self.assertNotEqual(panel.start.text(), 'Nałóż wzór na wybrane ściany')
                panel.grab().save(str(Path(self.katalog.name) / f'panel_{kod}.png'))
                panel.close()
                panel.deleteLater()
            finally:
                jezyki.ustaw_tlumacza(self.tlumacz)

    def test_przycisk_glowny_pierwszy_wiekszy_zielony(self):
        """Zgłoszenie z FreeCAD 26.3: „Nałóż wzór” ma być pierwszy, większy i wyróżniony na zielono."""
        wiersz = next(u for u in self.panel.findChildren(QtWidgets.QHBoxLayout)
                      if any(u.itemAt(i).widget() is self.panel.start for i in range(u.count())))
        self.assertIs(wiersz.itemAt(0).widget(), self.panel.start)
        self.assertEqual(self.panel.start.objectName(), 'SurfaceStudioGlowny')
        self.assertIn('#2e7d32', self.panel.start.styleSheet())
        self.assertGreater(self.panel.start.minimumHeight(), self.panel.podglad3d.sizeHint().height())
        obraz = self.panel.start.grab().toImage()
        kolor = obraz.pixelColor(obraz.width() // 2, 3)   # tło nad tekstem
        self.assertGreater(kolor.green(), kolor.red() + 40)
        self.assertGreater(kolor.green(), kolor.blue() + 40)

    def test_podpis_podgladu_2d_z_rozmiarem(self):
        """Podgląd 2D mówi, jak duże pole pokazuje — drobne wzory są powiększone."""
        self.panel.wybierz('perlage')
        self.panel.pola['podzialka'].setValue(2.)
        self.panel.uruchom_podglad()
        self.assertTrue(czekaj(lambda: self.panel.pre_proces is None, 30))
        self.assertRegex(self.panel.pre_opis.text(), r'2[.,]0 × 2[.,]0 mm')

    def test_podzialka_idzie_za_wzorem_dopoki_nie_zmieniona(self):
        """Zgłoszenie z FreeCAD 26.3: przy niezmienionej podziałce wzór z drobnym szczegółem dostaje bezpieczną."""
        pod = self.panel.pola['podzialka']
        self.panel.profil.setCurrentIndex(self.panel.profil.findData('fdm_04_020'))
        self.panel.wybierz('perlage')
        self.assertAlmostEqual(pod.value(), 16.)
        self.assertIn('16', self.panel.status.text())
        self.panel.profil.setCurrentIndex(self.panel.profil.findData('msla_005'))
        self.assertAlmostEqual(pod.value(), 2.)
        self.panel.wybierz('romby')
        self.assertAlmostEqual(pod.value(), 1.)
        pod.setValue(3.)   # zmiana użytkownika — od teraz wzór jej nie rusza
        self.panel.wybierz('perlage')
        self.assertAlmostEqual(pod.value(), 3.)
        self.panel.przywroc_domyslne()
        self.panel.wybierz('perlage')
        self.assertAlmostEqual(pod.value(), 2.)

    def test_komunikat_dopasowania(self):
        tekst = self.modul.opis_dopasowania([['Face6', 'podzialka', 1., 7.5], ['', 'krok', .25, .4]])
        self.assertIn('Face6: podziałka', tekst)
        self.assertRegex(tekst, r'7[.,]50')
        self.assertIn('krok siatki', tekst)

    def test_bez_wybranej_sciany(self):
        self.panel.generuj()
        self.assertIsNone(self.panel.proces)
        self.assertIn('Zaznacz ścianę', self.panel.status.text())

    def ciezkie_zadanie(self):
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        self.panel.wybierz('voronoi')
        self.panel.pola['podzialka'].setValue(2)
        self.panel.pola['krok'].setValue(.05)

    def test_anulowanie_nie_zmienia_dokumentu(self):
        self.ciezkie_zadanie()
        przed = len(self.dok.Objects)
        self.panel.generuj()
        self.assertIsNotNone(self.panel.proces)
        QtCore.QTimer.singleShot(300, self.panel.anuluj)
        self.assertTrue(czekaj(lambda: self.panel.proces is None))
        self.assertIn('Anulowano', self.panel.status.text())
        self.assertEqual(len(self.dok.Objects), przed)

    def test_limit_czasu(self):
        self.ciezkie_zadanie()
        przed = len(self.dok.Objects)
        self.panel.generuj()
        self.panel.straznik.start(200)   # zamiast minimalnych 10 s z pola limitu
        self.assertTrue(czekaj(lambda: self.panel.proces is None))
        self.assertIn('limit czasu', self.panel.status.text())
        self.assertEqual(len(self.dok.Objects), przed)

    def test_bledne_parametry_zglaszane_od_razu(self):
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        self.panel.wybierz('molet_zapadka')
        self.panel.kat_zeba.setValue(150)
        self.panel.asymetria.setValue(50)
        self.panel.generuj()
        self.assertIsNone(self.panel.proces)
        self.assertIn('Bok zęba', self.panel.status.text())

    def test_blad_procesu_w_oknie_i_pliku(self):
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        self.panel.wybierz('romby')
        self.panel.generuj()
        (Path(self.panel.tmp.name) / 'parametry.json').write_text('{', encoding='utf-8')   # uszkodzony JSON
        self.assertTrue(czekaj(lambda: self.panel.proces is None))
        self.assertIn('szczegóły w osobnym oknie', self.panel.status.text())
        self.assertIn('Traceback', self.panel.okno_bledu.findChild(QtWidgets.QPlainTextEdit).toPlainText())
        self.assertTrue((Path(self.katalog.name) / 'SurfaceStudio-bledy.log').is_file())

    def test_podpowiedzi_przelacznik(self):
        p = self.panel
        p.podpowiedzi.setChecked(True)
        self.assertIn('powtórzenia wzoru', p.pola['podzialka'].toolTip())
        self.assertIn('powtórzenia wzoru', p.formularz.labelForField(p.pola['podzialka']).toolTip())
        self.assertIn('Wgłębny', p.kierunek.grupa.button(1).toolTip())
        p.kategoria.setCurrentIndex(p.kategoria.findData('Masonry and paving'))   # identyfikator kategorii (niezależny od języka)
        self.assertIn('wiązanie', p.lista.item(1).toolTip().lower())
        p.podpowiedzi.setChecked(False)
        self.assertEqual(p.pola['podzialka'].toolTip(), '')
        self.assertIn('Klikaj ściany', p.wskazuj.toolTip(), 'krótka podpowiedź wraca po wyłączeniu')
        p.podpowiedzi.setChecked(True)

    def test_faktura_z_rysunku(self):
        p = self.panel
        p.mapa_surowa = [4, 2, [0, .2, .4, .6, .8, 1, .5, .5]]
        p.przelicz_mape()
        self.assertEqual(p.mapa[2][0], 0.)
        p.mapa_odwroc.setChecked(True)
        self.assertEqual(p.mapa[2][0], 1.)
        p.mapa_wygladzanie.setValue(1)
        self.assertLess(max(p.mapa[2]) - min(p.mapa[2]), 1.0001)
        self.widok.klik(self.zrodlo, (5, 5, 4), 'Face6')
        p.wybierz('mapa')
        self.generuj_i_czekaj()
        self.assertIn('Gotowe', p.status.text(), p.status.text())
        # Oryginał mapy i ustawienia obróbki zapisane z reliefem: inny kontrast bez ponownego wczytania pliku.
        zapis = json.loads(self.relief().ScianyJSON)['Face6']['parametry']
        self.assertEqual(zapis['mapa_zrodlo']['surowa'], [4, 2, [0, .2, .4, .6, .8, 1, .5, .5]])
        self.assertTrue(zapis['mapa_zrodlo']['odwroc'])
        p.mapa_surowa, p.mapa = None, None
        p.mapa_odwroc.setChecked(False)
        p.zastosuj(zapis)
        self.assertTrue(p.mapa_odwroc.isChecked())
        self.assertEqual(p.mapa, zapis['mapa'])
        p.mapa_kontrast.setValue(2)
        self.assertNotEqual(p.mapa, zapis['mapa'], 'obróbka liczona od oryginału')

    def test_zestawy_uzytkownika(self):
        p = self.panel
        plik = Path(self.katalog.name) / 'SurfaceStudio-zestawy.json'
        if plik.exists():
            plik.unlink()
        p.wybierz('cegla_polska')
        p.pola['podzialka'].setValue(7)
        p.zapisz_zestaw('Mur do makiety')
        p.wybierz('skora')
        p.pola['podzialka'].setValue(2)
        p.odswiez_menu_zestawow()
        akcje = [a.text() for a in p.zestawy_przycisk.menu().actions()]
        self.assertIn('Mur do makiety', akcje)
        p.zastosuj_zestaw('Mur do makiety')
        self.assertEqual((p.kod_wzoru(), p.pola['podzialka'].value()), ('cegla_polska', 7))
        eksport = Path(self.katalog.name) / 'eksport.json'
        p.eksportuj_zestawy(str(eksport))
        p.usun_zestaw('Mur do makiety')
        self.assertNotIn('Mur do makiety', self.modul.zestawy.wczytaj(plik))
        p.importuj_zestawy(str(eksport))
        self.assertIn('1 nowych', p.status.text())
        self.assertIn('Mur do makiety', self.modul.zestawy.wczytaj(plik))

    def test_ostrzezenia_drukowalnosci(self):
        self.panel.wybierz('molet_rge')
        self.panel.pola['podzialka'].setValue(.6)
        self.panel.pola['amplituda'].setValue(.1)
        self.panel.odswiez_ostrzezenia()
        tekst = self.panel.ostrzezenia.text()
        self.assertIn('warstwy', tekst)
        self.assertIn('Podziałka', tekst)
        self.assertIn('Głębokość ostrego zęba', self.panel.info_molet.text())


if __name__ == '__main__':
    unittest.main()
