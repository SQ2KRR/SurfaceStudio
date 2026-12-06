# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Biblioteka zestawów ustawień (zestawy.py): zapis, odczyt, import, eksport, błędne pliki."""
import sys
import json
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'))
import zestawy  # noqa: E402


class TestZestawy(unittest.TestCase):
    def setUp(self):
        self.katalog = tempfile.TemporaryDirectory()
        self.plik = Path(self.katalog.name) / 'biblioteka.json'

    def tearDown(self):
        self.katalog.cleanup()

    def test_brak_pliku_to_pusta_biblioteka(self):
        self.assertEqual(zestawy.wczytaj(self.plik), {})

    def test_dodaj_usun(self):
        zestawy.dodaj(self.plik, '  Pokrętło  ', dict(wzor='molet_rge', podzialka=1.2))
        self.assertEqual(zestawy.wczytaj(self.plik), {'Pokrętło': dict(wzor='molet_rge', podzialka=1.2)})
        zestawy.usun(self.plik, 'Pokrętło')
        self.assertEqual(zestawy.wczytaj(self.plik), {})

    def test_pusta_nazwa(self):
        with self.assertRaises(ValueError):
            zestawy.dodaj(self.plik, ' ', dict(wzor='x'))

    def test_import_nie_nadpisuje(self):
        zestawy.dodaj(self.plik, 'A', dict(wzor='skora'))
        obcy = Path(self.katalog.name) / 'obcy.json'
        zestawy.zapisz(obcy, {'A': dict(wzor='romby'), 'B': dict(wzor='dzins')})
        self.assertEqual(zestawy.importuj(self.plik, obcy), 2)
        wynik = zestawy.wczytaj(self.plik)
        self.assertEqual(wynik['A'], dict(wzor='skora'))
        self.assertEqual(wynik['A (import)'], dict(wzor='romby'))
        self.assertEqual(zestawy.importuj(self.plik, obcy), 0, 'ponowny import tych samych zestawów niczego nie dubluje')

    def test_obcy_plik_odrzucony(self):
        zly = Path(self.katalog.name) / 'zly.json'
        zly.write_text(json.dumps({'a': 1}), encoding='utf-8')
        with self.assertRaises(ValueError):
            zestawy.wczytaj(zly)
        zly.write_text(json.dumps(dict(format=zestawy.FORMAT, wersja=99, zestawy={})), encoding='utf-8')
        with self.assertRaises(ValueError):
            zestawy.wczytaj(zly)

    def test_uszkodzona_biblioteka_odlozona(self):
        """Zepsuty plik nie blokuje zapisu, a jego treść zostaje obok do ręcznego odzyskania."""
        self.plik.write_text('{"format": "SurfaceStudio-zestawy", "zest', encoding='utf-8')
        with self.assertRaises(zestawy.UszkodzonaBiblioteka):
            zestawy.wczytaj(self.plik)
        zestawy.dodaj(self.plik, 'Nowy', dict(wzor='skora'))
        self.assertEqual(zestawy.wczytaj(self.plik), {'Nowy': dict(wzor='skora')})
        kopia = self.plik.with_name(self.plik.stem + '.uszkodzony.json')
        self.assertTrue(kopia.read_text(encoding='utf-8').endswith('"zest'))

    def test_biblioteka_z_nowszej_wersji_nie_jest_nadpisywana(self):
        tresc = json.dumps(dict(format=zestawy.FORMAT, wersja=99, zestawy={'X': dict(wzor='a')}))
        self.plik.write_text(tresc, encoding='utf-8')
        with self.assertRaises(ValueError):
            zestawy.dodaj(self.plik, 'Nowy', dict(wzor='skora'))
        self.assertEqual(self.plik.read_text(encoding='utf-8'), tresc)

    def test_eksport(self):
        zestawy.dodaj(self.plik, 'A', dict(wzor='skora'))
        cel = Path(self.katalog.name) / 'eksport' / 'zestawy.json'
        zestawy.eksportuj(self.plik, cel)
        self.assertEqual(zestawy.wczytaj(cel), {'A': dict(wzor='skora')})


if __name__ == '__main__':
    unittest.main()
