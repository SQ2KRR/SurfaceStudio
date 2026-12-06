# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
import sys,unittest,tempfile,zipfile,xml.etree.ElementTree as ET,math,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'freecad'/'SurfaceStudio'))
import silnik,siatka,wzory,podglad

def bryla(k=4):
    p=[(0,0,0),(k,0,0),(k,k,0),(0,k,0),(0,0,k),(k,0,k),(k,k,k),(0,k,k)]
    sciany=[[(0,2,1),(0,3,2)],[(4,5,6),(4,6,7)],[(0,1,5),(0,5,4)],[(1,2,6),(1,6,5)],[(2,3,7),(2,7,6)],[(3,0,4),(3,4,7)]]
    return [dict(punkty=p,trojkaty=t,wybrana=i==1) for i,t in enumerate(sciany)]

def walec(n=24,r=3,h=4):
    p=[(r*math.cos(math.tau*i/n),r*math.sin(math.tau*i/n),z) for z in (0,h) for i in range(n)]+[(0,0,0),(0,0,h)]
    bok=[]; dol=[]; gora=[]
    for i in range(n):
        j=(i+1)%n; bok.extend([(i,j,j+n),(i,j+n,i+n)]); dol.append((2*n,j,i)); gora.append((2*n+1,i+n,j+n))
    return [dict(punkty=p,trojkaty=t,wybrana=i==0) for i,t in enumerate([bok,dol,gora])]

def param(**zm):
    p=dict(ksztalt='walec',wzor='romby',kierunek='wypukly',szerokosc=12,wysokosc=8,grubosc=2,otwor=4,podzialka=2,amplituda=.4,margines=.8,krok=.25,rownanie='0.5+0.5*sin(tau*u)*cos(tau*v)',mapa=[2,2,[0,1,1,0]])
    p.update(zm); return p

class TestRozszerzenia(unittest.TestCase):
    def test_pola(self):
        p=param()
        for w in wzory.WZORY:
            with self.subTest(w=w):
                for v in (0,.12,.87,2.4):
                    for u in (-.03,.15,.5,1.3,4.9):
                        h=wzory.pole(w,u,v,p,6); self.assertTrue(math.isfinite(h) and 0<=h<=1)
                    self.assertAlmostEqual(wzory.pole(w,0,v,p,6),wzory.pole(w,6,v,p,6),places=9)
                    self.assertAlmostEqual(wzory.pole(w,0,v,p,6),wzory.pole(w,6-1e-8,v,p,6),places=5)
    def test_rownanie(self):
        for z in ['__import__("os")','u.__class__','[u][0]','2**100000','(lambda: 1)()','open(1)','True']:
            with self.subTest(z=z), self.assertRaises((ValueError,SyntaxError)): wzory.kompiluj(z)
        self.assertAlmostEqual(wzory.wysokosc('rownanie',.25,0,param()),1)
    def test_mieszanie(self):
        p=param(wzor='proste',wzor2='fale',gradient=True)
        self.assertEqual(wzory.relief(.4,.1,p,0,0),wzory.pole('proste',.4,.1,p))
        self.assertEqual(wzory.relief(.4,.1,p,0,1),wzory.pole('fale',.4,.1,p))
    def test_sciana_plaska(self):
        p=param(tryb='powierzchnia',sciany=bryla(),rodzaj_sciany='Plane')
        t=list(siatka.generuj(p)); self.assertGreater(len(t),12); self.assertGreater(max(q[2] for tr in t for q in tr),4.1); self.assertEqual(min(q[2] for tr in t for q in tr),0)
        p.update(kierunek='wklesly',dopuszczalne_wglebienie=.5); t=list(siatka.generuj(p)); self.assertLess(min(q[2] for tr in t for q in tr if 0<q[0]<4 and 0<q[1]<4 and q[2]>0),4)
    def test_sciana_walcowa(self):
        p=param(tryb='powierzchnia',sciany=walec(),rodzaj_sciany='Cylinder',os=[0,0,1],srodek=[0,0,0],promien=3,wzor='voronoi',amplituda=.25)
        t=list(siatka.generuj(p)); self.assertGreater(max(math.hypot(*q[:2]) for tr in t for q in tr),3.1)
    def test_zla_siatka(self):
        p=param(tryb='powierzchnia',sciany=bryla()[:-1],rodzaj_sciany='Plane')
        with self.assertRaises(ValueError): list(siatka.generuj(p))
    def test_3mf_i_worker(self):
        with tempfile.TemporaryDirectory() as k:
            k=Path(k); (k/'p.json').write_text(json.dumps(param(eksport_3mf=True)))
            wynik=subprocess.run([sys.executable,str(Path(silnik.__file__)),str(k/'p.json'),str(k/'w.stl')],capture_output=True,check=True)
            n=json.loads(wynik.stdout.splitlines()[-1])['trojkaty']  # 0.4: wcześniejsze wiersze to postęp; self.assertEqual((k/'w.stl').stat().st_size,84+50*n)
            with zipfile.ZipFile(k/'w.3mf') as z:
                self.assertIsNone(z.testzip()); root=ET.fromstring(z.read('3D/3dmodel.model')); ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
                self.assertEqual(root.attrib['unit'],'millimeter'); self.assertEqual(len(root.findall('.//m:triangle',ns)),n)
                nv=len(root.findall('.//m:vertex',ns)); self.assertTrue(all(0<=int(x.attrib[a])<nv for x in root.findall('.//m:triangle',ns) for a in ('v1','v2','v3')))
    def test_podglad(self):
        with tempfile.TemporaryDirectory() as k:
            f=Path(k)/'p.ppm'; podglad.obraz(param(wzor='mapa'),f,32); self.assertEqual(len(f.read_bytes()),len(b'P6\n32 32\n255\n')+32*32*3)
if __name__=='__main__': unittest.main()
