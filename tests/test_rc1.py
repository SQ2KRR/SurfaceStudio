# SPDX-License-Identifier: MIT
"""Odbiór danych i logiki RC1 bez FreeCAD; nie zastępuje natywnego GUI."""
import sys, types, unittest, xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch
from string import Formatter

root = Path(__file__).resolve().parents[1]
mod = root/'freecad/SurfaceStudio'
sys.path.insert(0,str(root))
sys.path.insert(0,str(mod))
import wzory, tlumaczenia_wydania as t
from freecad.SurfaceStudio import jezyki, dostep

class TestRC(unittest.TestCase):
    def test_catalogue(self):
        names={n for r in wzory.KATALOG.values() for _,n in r}|set(wzory.KATALOG)
        self.assertEqual(len(names),204)
        for f in (mod/'resources/translations').glob('SurfaceStudio_*.ts'):
            k=f.stem.split('_',1)[1]
            d={m.findtext('source') for m in ET.parse(f).findall('.//message') if m.find('translation') is not None and m.find('translation').get('type') not in ('unfinished','vanished','obsolete') and m.findtext('translation')}
            if k=='pl':
                for x in ('wzory_ornamenty','wzory_p11m','wzory_p12','wzory_p12_w2','wzory_p12_w3'):
                    d.update(__import__(x).TLUMACZENIA)
            else:
                d.update(t.DANE)
            self.assertEqual(names-d,set(),k)
    def test_format(self):
        def pola(s): return sorted(x[1] for x in Formatter().parse(s) if x[1] is not None)
        for en,trans in t.DANE.items():
            for k,v in trans.items(): self.assertEqual(pola(en),pola(v),(k,en))
    def test_fallback(self):
        with patch.object(jezyki,'_wlasny',types.SimpleNamespace(translate=lambda *_:'')):
            for k in ('de','pt-BR','pt-PT','zh_CN','ja','ko','fr','ru'):
                with patch.object(jezyki,'kod_jezyka',return_value=k):
                    self.assertEqual(jezyki.translate('SurfaceStudio','Compass rose'),t.uzupelnij(k,'Compass rose'))
            with patch.object(jezyki,'kod_jezyka',return_value='en'):
                self.assertEqual(jezyki.translate('SurfaceStudio','Compass rose'),'Compass rose')
            with patch.object(jezyki,'kod_jezyka',return_value='fr'):
                self.assertEqual(jezyki.translate('SurfaceStudio','unknown label'),'unknown label')
    def test_body_tip(self):
        tip=types.SimpleNamespace(Name='Pocket',Shape=True)
        parent=types.SimpleNamespace(Tip=tip,isDerivedFrom=lambda n:n=='PartDesign::Body')
        src=types.SimpleNamespace(Name='Pad',getParentGeoFeatureGroup=lambda:parent)
        self.assertIs(dostep.koniec_bryly(src),tip)
        with patch.object(jezyki,'kod_jezyka',return_value='en'):
            self.assertIn('newer operation',dostep.problem_eksportu(types.SimpleNamespace(Zrodlo=src)))
            self.assertIn('missing',dostep.problem_eksportu(types.SimpleNamespace(Zrodlo=None)))
            self.assertEqual(dostep.problem_eksportu(types.SimpleNamespace(Zrodlo=tip,Nieaktualny=False)),'')
            self.assertIn('changed',dostep.problem_eksportu(types.SimpleNamespace(Zrodlo=tip,Nieaktualny=True)))
    def test_version(self):
        self.assertIn('1.2.0-rc.1',(root/'package.xml').read_text())
        self.assertIn("WERSJA = '1.2.0-rc.1'",(mod/'zadanie.py').read_text())
if __name__=='__main__': unittest.main()
