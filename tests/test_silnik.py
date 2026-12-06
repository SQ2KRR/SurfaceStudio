# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
import sys, tempfile, unittest
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'freecad'/'SurfaceStudio'))
import silnik

class TestSiatki(unittest.TestCase):
    def parametry(self, **zmiany):
        p=dict(ksztalt='walec',wzor='romby',kierunek='wypukly',szerokosc=12,wysokosc=8,grubosc=2,otwor=4,podzialka=2,amplituda=.4,margines=.8,krok=.25)
        p.update(gorna_srednica=8,rownanie='0.5+0.5*sin(tau*u)*cos(tau*v)',mapa=[2,2,[0,1,1,0]]); p.update(zmiany); return p
    def sprawdz(self,p):
        krawedzie=Counter(); orientacja=Counter(); objetosc=0
        for a,b,c in silnik.generuj(p):
            for x,y in ((a,b),(b,c),(c,a)):
                klucz=tuple(sorted((x,y))); krawedzie[klucz]+=1; orientacja[klucz]+=1 if x<y else -1
            objetosc+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
        self.assertTrue(krawedzie); self.assertTrue(all(v==2 for v in krawedzie.values())); self.assertTrue(all(v==0 for v in orientacja.values())); self.assertGreater(objetosc,0)
    def test_wszystkie_wzory(self):
        # Od 0.9.1 wzory z drobnym szczegółem wymagają gęstszej siatki (wzory.PROBKI); podziałka rośnie
        # w tej samej proporcji, więc siatka ma tyle trójkątów co dawniej, a test sprawdza to samo.
        for w in silnik.WZORY:
            podzialka=2*silnik.wzory.probki(dict(wzor=w))/silnik.wzory.PROBKI_DOMYSLNE
            for k,o in [('plytka',0),('walec',0),('walec',4),('stozek',0),('kula',0)]:
                for r in ('wypukly','wklesly'):
                    with self.subTest(wzor=w,ksztalt=k,otwor=o,relief=r): self.sprawdz(self.parametry(wzor=w,ksztalt=k,otwor=o,kierunek=r,podzialka=podzialka))
    def test_limit(self):
        # Od 0.9.2 limit nie przerywa pracy (prośba autora): silnik powiększa wzór lub zgrubia siatkę,
        # zapisuje to w info['dopasowanie'], a wynik nigdy nie przekracza limitu.
        info={}
        trojkaty=sum(1 for _ in silnik.generuj(self.parametry(szerokosc=300,wysokosc=300,podzialka=.2),info))
        self.assertLessEqual(trojkaty,silnik.LIMIT); self.assertTrue(info['dopasowanie'])
    def test_scianka(self):
        with self.assertRaises(ValueError): next(silnik.generuj(self.parametry(otwor=11.8,kierunek='wklesly')))
    def test_stl(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'model.stl'; n=silnik.zapis_stl(self.parametry(),f); self.assertEqual(f.stat().st_size,84+50*n)
if __name__=='__main__': unittest.main()
