# SPDX-License-Identifier: MIT
"""Próby atlasu W3 na rzeczywistym silniku W2/W3, bez GUI FreeCAD."""
import math, os, random, subprocess, sys, tempfile, time, unittest
from pathlib import Path
import wzory, wzory_p12_w3 as w, silnik, walidacja, opisy


def indeksuj(siatka):
    p=[]; t=[]; mapa={}
    for tri in siatka:
        ind=[]
        for v in tri:
            k=tuple(round(x,10) for x in v)
            if k not in mapa: mapa[k]=len(p); p.append(v)
            ind.append(mapa[k])
        t.append(tuple(ind))
    return p,t


def proba(k,ksztalt='plytka',kierunek='wypukly'):
    d=dict(wzor=k,ksztalt=ksztalt,szerokosc=14. if ksztalt=='plytka' else 6.,wysokosc=14. if ksztalt=='plytka' else 4.,grubosc=3.,otwor=0.,podzialka=7. if ksztalt=='plytka' else 6.,amplituda=.5,krok=.25,margines=.5,kierunek=kierunek)
    info={}; poczatek=time.perf_counter(); p,t=indeksuj(silnik.generuj(d,info)); generacja=time.perf_counter()-poczatek
    objetosc=walidacja.sprawdz_topologie(p,t)
    start=time.perf_counter(); przec=walidacja.samoprzeciecia(p,t); kontrola=time.perf_counter()-start
    assert not przec,(k,przec); assert not info.get('dopasowanie'),info
    assert objetosc>0 and len(t)<silnik.LIMIT
    print(k,ksztalt,kierunek,len(t),round(generacja,3),round(kontrola,3),flush=True)
    return len(t)


class TestW3(unittest.TestCase):
    def test_katalog(self):
        self.assertEqual(len(wzory.WZORY),182)
        self.assertEqual(len(set(wzory.WZORY)),182)
        self.assertEqual(len(w.RODZINY),7)
        for en,pl,wpisy in w.RODZINY:
            self.assertEqual(len(wpisy),3); self.assertEqual(w.TLUMACZENIA[en],pl)
            self.assertEqual(len(wzory.KATALOG[en]),3)
            for k,n,p,*_ in wpisy:
                self.assertIn(k,wzory.WZORY); self.assertEqual(w.TLUMACZENIA[n],p)
                self.assertIn(k,opisy.OPISY)
                self.assertEqual(len(w.mapa(k)),w.ROZMIAR**2)
                self.assertTrue((Path(w.__file__).parent/'miniatury'/(k+'.png')).is_file())
    def test_okres_i_zakres(self):
        r=random.Random(42)
        for k,f in w.FUNKCJE.items():
            wartosci=[]
            for i in range(500):
                x,y=r.uniform(-3,3),r.uniform(-3,3); z=f(x,y,{},0); wartosci.append(z)
                self.assertTrue(math.isfinite(z) and 0<=z<=1,k)
                self.assertAlmostEqual(z,f(x+1,y,{},0),places=9,msg=k)
                self.assertAlmostEqual(z,f(x,y+1,{},0),places=9,msg=k)
            self.assertGreater(max(wartosci)-min(wartosci),.5,k)
    def test_probkowanie(self):
        r=random.Random(12)
        for k,f in w.FUNKCJE.items():
            n=w.PROBKI[k]; bledy=[]
            for i in range(3000):
                x,y=r.uniform(-1,2),r.uniform(-1,2); a,b=math.floor(x*n),math.floor(y*n); s,t=x*n-a,y*n-b
                z=sum(g*f(i/n,j/n,{},0) for i,j,g in ((a,b,(1-s)*(1-t)),(a+1,b,s*(1-t)),(a,b+1,(1-s)*t),(a+1,b+1,s*t)))
                bledy.append(abs(z-f(x,y,{},0)))
            bledy.sort()
            self.assertLess(bledy[int(.95*len(bledy))],.23,k)
            self.assertLess(bledy[int(.99*len(bledy))],.40,k)
    def test_plytki(self):
        for k in w.FUNKCJE:
            with self.subTest(k=k): proba(k)
    def test_walce(self):
        for _,_,wpisy in w.RODZINY:
            with self.subTest(k=wpisy[0][0]): proba(wpisy[0][0],'walec','wklesly')
    def test_import_pakietu_i_metadane(self):
        baza=Path(w.__file__).parents[2]
        kod='''import sys, types
# Tylko adapter importu; nazwy i kontrola zasobów nie wywołują CAD.
sys.modules['FreeCAD']=types.ModuleType('FreeCAD')
sys.path.insert(0,sys.argv[1])
from freecad.SurfaceStudio import wzory,zadanie,kontrola_instalacji
kontrola_instalacji.sprawdz()
for en,pl,wpisy in wzory.wzory_p12_w3.RODZINY:
 for k,n,p,*_ in wpisy:
  assert zadanie._nazwy_wzoru(k)==(n,p,en,pl),k
assert zadanie._nazwy_wzoru('warstwice')[1]=='Warstwice topograficzne'
'''
        p=subprocess.run([sys.executable,'-I','-c',kod,str(baza)],capture_output=True,text=True,timeout=30)
        self.assertEqual(p.returncode,0,p.stderr)
if __name__=='__main__': unittest.main()
