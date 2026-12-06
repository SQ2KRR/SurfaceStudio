# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Tłumaczenia: kompletność polskiego, zgodność pól {0}, pliki QM, działanie translate, niezależność danych od języka."""
import os
import re
import sys
import json
import shutil
import tempfile
import unittest
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]
MODUL = PROJEKT / 'freecad' / 'SurfaceStudio'
TL = MODUL / 'resources' / 'translations'
sys.path.insert(0, str(PROJEKT))
sys.path.insert(0, str(MODUL))
POLE = re.compile(r'\{\d+(?::[^}]*)?\}')

try:
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PySide6 import QtCore
except ImportError:
    QtCore = None


def wiadomosci(plik):
    for m in ET.parse(plik).getroot().iter('message'):
        t = m.find('translation')
        gotowe = t is not None and (t.text or '').strip() and t.get('type') not in ('unfinished', 'obsolete', 'vanished')
        yield m.find('source').text, (t.text if gotowe else None)


class TestPliki(unittest.TestCase):
    def test_wszystkie_jezyki_maja_ts_i_qm(self):
        from freecad.SurfaceStudio import jezyki
        for kod in jezyki.JEZYKI:
            if kod == 'en':
                continue   # angielski to język źródłowy
            with self.subTest(kod=kod):
                self.assertTrue((TL / f'SurfaceStudio_{kod}.ts').is_file())
                self.assertTrue((TL / f'SurfaceStudio_{kod}.qm').is_file())

    def test_nowy_jezyk_bez_zmian_w_kodzie(self):
        """Sam plik QM wystarcza, by język pojawił się w Opcje → Język interfejsu."""
        from freecad.SurfaceStudio import jezyki
        kody = [kod for kod, _ in jezyki.dostepne_jezyki()]
        self.assertEqual(kody[0], 'en')
        self.assertEqual(set(kody[1:]), {k for k in jezyki.JEZYKI if k != 'en'})
        with tempfile.TemporaryDirectory() as k:
            shutil.copy(TL / 'SurfaceStudio_de.qm', Path(k) / 'SurfaceStudio_sv-SE.qm')
            dawny, jezyki.TLUMACZENIA = jezyki.TLUMACZENIA, Path(k)
            try:
                self.assertIn('sv-SE', [kod for kod, _ in jezyki.dostepne_jezyki()])
            finally:
                jezyki.TLUMACZENIA = dawny

    def test_polski_kompletny(self):
        brak = [s for s, t in wiadomosci(TL / 'SurfaceStudio_pl.ts') if t is None]
        self.assertEqual(brak, [], 'polski musi być kompletny')

    def test_pola_formatowania_zgodne(self):
        for ts in TL.glob('SurfaceStudio_*.ts'):
            for zrodlo, t in wiadomosci(ts):
                if t is not None:
                    with self.subTest(plik=ts.name, tekst=zrodlo[:40]):
                        self.assertEqual(sorted(POLE.findall(zrodlo)), sorted(POLE.findall(t)))
                        t.format(*range(5)) if not POLE.findall(t) else None

    def test_kazdy_jezyk_ma_rdzen_interfejsu(self):
        rdzen = ['Apply pattern to selected faces', 'Update relief', 'Solid ↔ relief', 'Exact knurling', 'Brick — Flemish (Polish) bond']
        for ts in TL.glob('SurfaceStudio_*.ts'):
            gotowe = dict(wiadomosci(ts))
            with self.subTest(plik=ts.name):
                self.assertTrue(all(gotowe.get(s) for s in rdzen))

    @unittest.skipIf(not shutil.which('pyside6-lupdate'), 'brak pyside6-lupdate')
    def test_szablon_aktualny_wzgledem_kodu(self):
        """Każdy napis oznaczony w kodzie jest w szablonie TS (nikt nie zapomniał uruchomić lupdate)."""
        with tempfile.TemporaryDirectory() as k:
            nowy = Path(k) / 'SurfaceStudio.ts'
            subprocess.run(['pyside6-lupdate', *map(str, sorted(MODUL.rglob('*.py'))), '-ts', str(nowy)], check=True, capture_output=True)
            w_kodzie = {s for s, _ in wiadomosci(nowy)}
        w_szablonie = {s for s, _ in wiadomosci(TL / 'SurfaceStudio.ts')}
        self.assertEqual(w_kodzie - w_szablonie, set())


@unittest.skipIf(QtCore is None, 'brak PySide6')
class TestTranslate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.modules.setdefault('PySide', type(sys)('PySide'))
        sys.modules['PySide'].QtCore = QtCore
        cls.app = QtCore.QCoreApplication.instance() or QtCore.QCoreApplication([])
        from freecad.SurfaceStudio import jezyki
        cls.j = jezyki

    def tearDown(self):
        self.j.ustaw_tlumacza(None)

    def tlumacz(self, kod):
        t = QtCore.QTranslator()
        self.assertTrue(t.load(str(TL / f'SurfaceStudio_{kod}.qm')))
        self.j.ustaw_tlumacza(t)

    def test_niemiecki_i_rezerwa_angielska(self):
        self.tlumacz('de')
        self.assertEqual(self.j.translate('SurfaceStudio', 'Update relief'), 'Relief aktualisieren')
        self.assertEqual(self.j.translate('SurfaceStudio', 'Nie ma takiego tekstu'), 'Nie ma takiego tekstu')

    def test_azjatyckie_znaki(self):
        for kod, oczekiwany in (('ja', 'レリーフを更新'), ('zh-CN', '更新浮雕'), ('ko', '양각 업데이트')):
            self.tlumacz(kod)
            self.assertEqual(self.j.translate('SurfaceStudio', 'Update relief'), oczekiwany)

    def test_komunikat_silnika_z_parametrami(self):
        from freecad.SurfaceStudio.komunikaty import Blad
        self.tlumacz('pl')
        e = Blad('The limit of {0:,} triangles was exceeded; reduce the area or increase the pitch.', 400000)
        self.assertEqual(self.j.tekst_bledu(e), 'Przekroczono limit 400,000 trójkątów; zmniejsz obszar lub zwiększ podziałkę.')
        wiersz = json.dumps(e.jako_slownik())
        self.assertEqual(self.j.tekst_procesu(wiersz), self.j.tekst_bledu(e))
        self.assertEqual(self.j.tekst_procesu('zwykły tekst'), 'zwykły tekst')

    def test_wybrany_angielski_omija_tlumacza(self):
        self.j.ustaw_tlumacza(QtCore.QTranslator())   # „English” w Opcjach: pusty tłumacz
        self.assertEqual(self.j.translate('SurfaceStudio', 'Update relief'), 'Update relief')


class TestNiezaleznoscDanych(unittest.TestCase):
    def test_identyfikatory_nie_zaleza_od_jezyka(self):
        import wzory
        import drukowalnosc
        self.assertTrue(all(re.fullmatch(r'[a-z0-9_]+', k) for k in wzory.WZORY))
        self.assertIn('Exact knurling', wzory.KATALOG)   # identyfikator kategorii = tekst źródłowy (stały)
        self.assertTrue(all(re.fullmatch(r'[a-z0-9_]+', k) for k in drukowalnosc.PROFILE))

    def test_zestaw_z_nazwami_unicode(self):
        import zestawy
        with tempfile.TemporaryDirectory() as k:
            plik = Path(k) / 'z.json'
            for nazwa in ('Pokrętło żółte', 'Rändel fein', '滚花', 'ローレット', '널링'):
                zestawy.dodaj(plik, nazwa, dict(wzor='molet_rge'))
            self.assertEqual(len(zestawy.wczytaj(plik)), 5)


if __name__ == '__main__':
    unittest.main()
