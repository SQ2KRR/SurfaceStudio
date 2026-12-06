# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Instalacja i metadane: makro instalatora (z atrapami FreeCAD/Qt), package.xml, licencje, SPDX."""
import re
import sys
import types
import zipfile
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]
DODATEK = PROJEKT   # od 1.0 katalog główny repozytorium jest dodatkiem (package.xml w korzeniu)
NS = {'p': 'https://wiki.freecad.org/Package_Metadata'}


def spakuj(cel, zly=False, folder='SurfaceStudio/'):
    with zipfile.ZipFile(cel, 'w') as z:
        for f in DODATEK.rglob('*'):
            if f.is_file() and '__pycache__' not in f.parts and '.git' not in f.parts:
                z.write(f, folder + f.relative_to(DODATEK).as_posix())
        if zly:
            z.writestr('SurfaceStudio/../poza.txt', 'x')


def uruchom_makro(katalog, zip_sciezka, jezyk='pl'):
    komunikaty = []
    app = types.SimpleNamespace(getUserAppDataDir=lambda: str(katalog))
    gui = types.SimpleNamespace(getLocale=lambda: jezyk)
    qtw = types.SimpleNamespace(
        QFileDialog=types.SimpleNamespace(getOpenFileName=lambda *a: (str(zip_sciezka), '')),
        QMessageBox=types.SimpleNamespace(information=lambda r, t, tekst: komunikaty.append(('info', tekst)),
                                          critical=lambda r, t, tekst: komunikaty.append(('blad', t, tekst))))
    stare = {k: sys.modules.get(k) for k in ('FreeCAD', 'FreeCADGui', 'PySide')}
    sys.modules.update(FreeCAD=app, FreeCADGui=gui, PySide=types.SimpleNamespace(QtWidgets=qtw))
    try:
        exec(compile((PROJEKT / 'Zainstaluj_SurfaceStudio.FCMacro').read_text(encoding='utf-8'), 'makro', 'exec'), {})
    finally:
        for k, v in stare.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    return komunikaty


class TestInstalator(unittest.TestCase):
    def test_instalacja_aktualizacja_i_zly_pakiet(self):
        with tempfile.TemporaryDirectory() as k:
            k = Path(k)
            spakuj(k / 'ss.zip')
            wynik = uruchom_makro(k, k / 'ss.zip')
            self.assertEqual(wynik[0][0], 'info', wynik)
            self.assertIn('Zainstalowano w', wynik[0][1])
            self.assertTrue((k / 'Mod' / 'SurfaceStudio' / 'freecad' / 'SurfaceStudio' / 'init_gui.py').is_file())
            wynik = uruchom_makro(k, k / 'ss.zip', 'de')   # aktualizacja: kopia poprzedniej wersji
            self.assertIn('Kopie der vorherigen Version', wynik[0][1])
            self.assertEqual(len(list((k / 'SurfaceStudio-kopie').iterdir())), 1)
            spakuj(k / 'zly.zip', zly=True)
            wynik = uruchom_makro(k, k / 'zly.zip', 'xx')
            self.assertEqual(wynik[0][0], 'blad')
            self.assertIn('Forbidden path', wynik[0][2])
            self.assertTrue((k / 'Mod' / 'SurfaceStudio' / 'package.xml').is_file(), 'nieudana instalacja nie niszczy poprzedniej')


    def test_zip_z_githuba(self):
        """„Download ZIP” z GitHuba ma folder „SurfaceStudio-main/” — instalacja i tak trafia do Mod/SurfaceStudio."""
        with tempfile.TemporaryDirectory() as k:
            k = Path(k)
            spakuj(k / 'gh.zip', folder='SurfaceStudio-main/')
            wynik = uruchom_makro(k, k / 'gh.zip')
            self.assertEqual(wynik[0][0], 'info', wynik)
            self.assertTrue((k / 'Mod' / 'SurfaceStudio' / 'package.xml').is_file())
            self.assertFalse((k / 'Mod' / 'SurfaceStudio-main').exists())

    def test_archiwum_bez_package_xml_odrzucone(self):
        with tempfile.TemporaryDirectory() as k:
            k = Path(k)
            with zipfile.ZipFile(k / 'obce.zip', 'w') as z:
                z.writestr('Inny/plik.py', 'x = 1')
            wynik = uruchom_makro(k, k / 'obce.zip')
            self.assertEqual(wynik[0][0], 'blad')
            self.assertFalse((k / 'Mod' / 'SurfaceStudio').exists())


class TestMetadane(unittest.TestCase):
    def test_package_xml(self):
        r = ET.parse(DODATEK / 'package.xml').getroot()
        for tag in ('name', 'version', 'date', 'description', 'maintainer', 'license', 'icon', 'content'):
            self.assertIsNotNone(r.find(f'p:{tag}', NS), tag)
        self.assertEqual(r.find('p:license', NS).text, 'MIT')
        self.assertTrue((DODATEK / r.find('p:license', NS).get('file')).is_file())
        self.assertTrue((DODATEK / r.find('p:icon', NS).text).is_file())
        self.assertRegex(r.find('p:version', NS).text, r'^\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?$')
        wb = r.find('p:content/p:workbench', NS)
        klasa = wb.find('p:classname', NS).text
        katalog = DODATEK / wb.find('p:subdirectory', NS).text
        self.assertIn(f'class {klasa}(', (katalog / 'init_gui.py').read_text(encoding='utf-8'))
        self.assertTrue((katalog / wb.find('p:icon', NS).text).is_file())
        wersja = re.search(r"WERSJA = '([^']+)'", (katalog / 'zadanie.py').read_text(encoding='utf-8')).group(1)
        self.assertEqual(wersja, r.find('p:version', NS).text, 'wersja w kodzie = wersja w manifeście')

    def test_dane_publikacji(self):
        """Narzędzie wpisuje e-mail i adresy repozytorium; manifest zostaje poprawnym XML i daje się powtórzyć."""
        sys.path.insert(0, str(PROJEKT / 'narzedzia'))
        import dane_publikacji
        tekst = (DODATEK / 'package.xml').read_text(encoding='utf-8')
        self.assertIn('@example.invalid', tekst, 'paczka wydania ma czekać na dane autora')
        for _ in range(2):
            tekst = dane_publikacji.uzupelnij(tekst, 'autor@przyklad.pl', 'https://github.com/autor/SurfaceStudio/', 'release')
        r = ET.fromstring(tekst)
        self.assertEqual(r.find('p:maintainer', NS).get('email'), 'autor@przyklad.pl')
        adresy = {u.get('type'): u.text for u in r.findall('p:url', NS)}
        self.assertEqual(adresy['repository'], 'https://github.com/autor/SurfaceStudio')
        self.assertEqual(r.find("p:url[@type='repository']", NS).get('branch'), 'release')
        self.assertEqual(len(r.findall('p:url', NS)), 3)
        for zly in (('a@b.invalid', 'https://github.com/a/b'), ('autor@przyklad.pl', 'http://example.com/x')):
            with self.assertRaises(ValueError):
                dane_publikacji.uzupelnij(tekst, *zly, 'release')

    def test_licencja_i_spdx(self):
        self.assertIn('MIT License', (DODATEK / 'LICENSE').read_text(encoding='utf-8'))
        bez = [str(f) for f in DODATEK.rglob('*.py') if 'SPDX-License-Identifier: MIT' not in f.read_text(encoding='utf-8')]
        self.assertEqual(bez, [])

    def test_brak_sieci_i_modyfikacji_sys_path_w_dodatku(self):
        """Dodatek nie łączy się z siecią; sys.path zmienia tylko w osobnych procesach (silnik, narzędzia)."""
        for f in (DODATEK / 'freecad' / 'SurfaceStudio').glob('*.py'):
            tekst = f.read_text(encoding='utf-8')
            with self.subTest(plik=f.name):
                self.assertIsNone(re.search(r'\b(urllib|requests|http\.client|socket)\b', tekst))
                if f.name not in ('geometria_cad.py',):   # geometria_cad działa tylko w procesie roboczym
                    self.assertNotIn('sys.path.append', tekst)
                    self.assertNotIn('sys.path.insert', tekst)


sys.path.insert(0, str(DODATEK))

if __name__ == '__main__':
    unittest.main()
