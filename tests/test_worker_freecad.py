# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Proces roboczy ze ścianą BREP przy atrapie FreeCAD, która — jak prawdziwy
FreeCAD 26.3 — usuwa nazwy z przestrzeni __main__ podczas importu.

Regresja błędu „name 'math' is not defined” z FreeCAD 26.3 (0.4.0–0.4.2).
"""
import sys
import json
import tempfile
import textwrap
import unittest
import subprocess
from pathlib import Path

SILNIK = Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio' / 'silnik.py'

ATRAPA_FREECAD = '''
import __main__
for nazwa in ('math', 'json', 'struct', 'sys', 'os', 'Path'):
    __main__.__dict__.pop(nazwa, None)
'''

ATRAPA_PART = textwrap.dedent('''
    class V:
        def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
    class Plane: pass
    class Sciana:
        def __init__(s, punkty, trojkaty): s.p, s.t, s.Surface = punkty, trojkaty, Plane()
        def tessellate(s, tol): return [V(*q) for q in s.p], s.t
    def _scianki():
        P = [(x, y, z) for x in (0, 10) for y in (0, 10) for z in (0, 4)]
        T = [(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
        wynik = []
        for k in range(6):
            t = T[2*k:2*k+2]; idx = sorted({i for tr in t for i in tr})
            wynik.append(Sciana([P[i] for i in idx], [tuple(idx.index(i) for i in tr) for tr in t]))
        return wynik
    class Shape:
        def read(s, sciezka): s.Faces = _scianki(); s.Solids = [1]
        def isValid(s): return True
        def tessellate(s, tol): pass
''')


class TestWorkerFreeCAD(unittest.TestCase):
    def test_sciana_brep_po_imporcie_freecad(self):
        with tempfile.TemporaryDirectory() as k:
            k = Path(k)
            (k / 'FreeCAD.py').write_text(ATRAPA_FREECAD, encoding='utf-8')
            (k / 'Part.py').write_text(ATRAPA_PART, encoding='utf-8')
            (k / 'zrodlo.brep').write_text('atrapa', encoding='utf-8')
            p = dict(tryb='powierzchnia', brep=str(k / 'zrodlo.brep'), numer_sciany=3, wersja_python=list(sys.version_info[:2]),
                     sciezki_cad=[str(k)], wzor='skora', podzialka=1., amplituda=.3, margines=.5, krok=.25, kierunek='wypukly',
                     ziarno=42, kontrola_przeciec=True)
            (k / 'p.json').write_text(json.dumps(p), encoding='utf-8')
            wynik = subprocess.run([sys.executable, str(SILNIK), str(k / 'p.json'), str(k / 'w.stl')], capture_output=True, text=True)
            self.assertEqual(wynik.returncode, 0, wynik.stderr)
            self.assertGreater(json.loads(wynik.stdout.splitlines()[-1])['trojkaty'], 100)

    def test_dwie_sciany_rozne_wzory(self):
        with tempfile.TemporaryDirectory() as k:
            k = Path(k)
            (k / 'FreeCAD.py').write_text(ATRAPA_FREECAD, encoding='utf-8')
            (k / 'Part.py').write_text(ATRAPA_PART, encoding='utf-8')
            (k / 'zrodlo.brep').write_text('atrapa', encoding='utf-8')
            wspolne = dict(podzialka=1., amplituda=.3, margines=.5, krok=.25, kierunek='wypukly', ziarno=42)
            p = dict(wspolne, tryb='powierzchnia', brep=str(k / 'zrodlo.brep'), wersja_python=list(sys.version_info[:2]),
                     sciezki_cad=[str(k)], wzor='romby', kontrola_przeciec=True,
                     sciany_wybrane={'1': dict(wspolne, wzor='skora'), '3': dict(wspolne, wzor='molet_rge', amplituda=.4)})
            (k / 'p.json').write_text(json.dumps(p), encoding='utf-8')
            wynik = subprocess.run([sys.executable, str(SILNIK), str(k / 'p.json'), str(k / 'w.stl')], capture_output=True, text=True)
            self.assertEqual(wynik.returncode, 0, wynik.stderr)
            import struct
            with open(k / 'w.stl', 'rb') as f:
                f.read(80); n = struct.unpack('<I', f.read(4))[0]
                z = [struct.unpack('<12fH', f.read(50))[3:12] for _ in range(n)]
            wierzcholki = [(t[i], t[i + 1], t[i + 2]) for t in z for i in (0, 3, 6)]
            # W atrapie ściana 1 to x=10 (skóra), ściana 3 to y=10 (molet), górna z=4 bez reliefu.
            self.assertGreater(max(q[0] for q in wierzcholki), 10.15)
            self.assertGreater(max(q[1] for q in wierzcholki), 10.15)
            self.assertAlmostEqual(max(q[2] for q in wierzcholki), 4.0, places=6)


if __name__ == '__main__':
    unittest.main()
