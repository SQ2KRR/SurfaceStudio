# SPDX-License-Identifier: MIT
"""Odtwórz W3 z oryginalnego ZIP W2. Wymaga NumPy/SciPy/Pillow tylko do budowy."""
import hashlib, sys, tempfile, zipfile
from pathlib import Path
from integruj_w3 import integruj
from generuj_atlas_w3 import generuj

BAZA='c9c45861fc7d5fba79e9f61189e2ae47c8e443178dac3894e3a85cb9341b53fd'

def miniatury(mod):
    sys.path.insert(0,str(mod))
    import wzory_p12_w3 as w, podglad, generuj_miniatury as g
    with tempfile.TemporaryDirectory() as k:
        p=Path(k)/'podglad.ppm'
        for kod in w.NAZWY:
            podglad.obraz(dict(wzor=kod,amplituda=.8,podzialka=4.,ziarno=42),p,64)
            g.png(p,mod/'miniatury'/(kod+'.png'))

def buduj(wejscie,wyjscie):
    wejscie=Path(wejscie); wyjscie=Path(wyjscie)
    if hashlib.sha256(wejscie.read_bytes()).hexdigest()!=BAZA: raise ValueError('Niezgodna baza W2.')
    if wyjscie.exists(): raise FileExistsError(wyjscie)
    with tempfile.TemporaryDirectory() as k:
        k=Path(k)
        with zipfile.ZipFile(wejscie) as z: z.extractall(k)
        mod=k/'SurfaceStudio/freecad/SurfaceStudio'
        integruj(mod,Path(__file__).parent); generuj(mod/'ornamenty_p12_w3'); miniatury(mod)
        with zipfile.ZipFile(wyjscie,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for p in sorted(k.rglob('*')):
                if p.is_file() and '__pycache__' not in p.parts: z.write(p,p.relative_to(k))
if __name__=='__main__': buduj(*sys.argv[1:])
