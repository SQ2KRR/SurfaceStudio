# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Regresje stref reliefu. Nie wymagają bibliotek FreeCAD."""
import unittest, math
from test_rozszerzenia import param, bryla, walec
import silnik, siatka, wzory

class TestStrefy(unittest.TestCase):
    def test_maska(self):
        p=dict(strefa_od=.25,strefa_do=.75,strefa_pas=.1)
        for t,h in [(0,0),(.25,0),(.3,.5),(.35,1),(.5,1),(.65,1),(.7,.5),(.75,0),(1,0)]:
            self.assertAlmostEqual(wzory.maska_strefy(t,p),h)
        self.assertEqual(wzory.maska_strefy(0,{}),1)
        self.assertEqual(wzory.maska_strefy(1,{}),1)
        self.assertAlmostEqual(wzory.maska_strefy(.5,dict(strefa_od=.49,strefa_do=.51,strefa_pas=.2)),1)
    def test_walidacja(self):
        for p in [dict(strefa_od=.8,strefa_do=.2),dict(strefa_od=-1),dict(strefa_do=2),dict(strefa_pas=0),dict(strefa_pas=float('nan'))]:
            with self.subTest(p=p), self.assertRaises(ValueError): silnik.parametry(param(**p))
    def test_strefa_wszystkich_bryl(self):
        for k,o in [('plytka',0),('walec',0),('walec',4),('stozek',0),('kula',0)]:
            with self.subTest(k=k,o=o):
                p=param(ksztalt=k,otwor=o,wzor='rownanie',rownanie='1',strefa_od=.25,strefa_do=.75,strefa_pas=.05,gorna_srednica=8)
                bazowe=list(silnik.generuj({**p,'rownanie':'0'})); wynik=list(silnik.generuj(p))
                self.assertEqual(len(bazowe),len(wynik))
                zmienione=0; niezmienione=0
                for a,b in zip(bazowe,wynik):
                    for x,y in zip(a,b):
                        t=(math.asin(max(-1,min(1,(x[2]-6)/6)))/math.pi+.5) if k=='kula' else ((x[1] if k=='plytka' else x[2])/8)
                        if t<.24 or t>.76: self.assertEqual(x,y); niezmienione+=1
                        if math.dist(x,y)>.01: zmienione+=1
                self.assertGreater(zmienione,0); self.assertGreater(niezmienione,0)
    def test_strefa_sciany(self):
        p=param(tryb='powierzchnia',sciany=bryla(),rodzaj_sciany='Plane',wzor='rownanie',rownanie='1',strefa_od=.25,strefa_do=.75,strefa_pas=.05)
        t=list(siatka.generuj(p)); self.assertGreater(max(q[2] for tr in t for q in tr),4.1)
        self.assertTrue(all(q[2]<=4 for tr in t for q in tr if q[1]<.9 or q[1]>3.1))
        p.update(sciany=walec(),rodzaj_sciany='Cylinder',os=[0,0,1],srodek=[0,0,0],promien=3,amplituda=.15)
        t=list(siatka.generuj(p)); self.assertGreater(max(math.hypot(*q[:2]) for tr in t for q in tr),3.05)
        self.assertTrue(all(math.hypot(*q[:2])<=3+1e-9 for tr in t for q in tr if q[2]<.9 or q[2]>3.1))
