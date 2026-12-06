# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Odtworzenie wszystkich miniatur PNG bez bibliotek zewnętrznych."""
import struct,zlib
from pathlib import Path
import wzory,podglad

def png(ppm,cel,n=64):
    dane=Path(ppm).read_bytes().split(b'\n',3)[3]
    def blok(nazwa,d): return struct.pack('>I',len(d))+nazwa+d+struct.pack('>I',zlib.crc32(nazwa+d)&0xffffffff)
    rgb=b''.join(b'\0'+dane[i*n*3:(i+1)*n*3] for i in range(n))
    Path(cel).write_bytes(b'\x89PNG\r\n\x1a\n'+blok(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+blok(b'IDAT',zlib.compress(rgb,9))+blok(b'IEND',b''))
if __name__=='__main__':
    katalog=Path(__file__).resolve().parent/'miniatury'; katalog.mkdir(exist_ok=True)
    for kod in wzory.WZORY:
        # Molety z pełną głębokością zęba (ostry wierzchołek), pozostałe wzory jak dotąd.
        p=dict(wzor=kod,amplituda=1. if kod.startswith('molet_') else .5,podzialka=2,ziarno=42,rownanie='0.5+0.5*sin(tau*u)*cos(tau*v)',mapa=[2,2,[0,1,1,0]])
        podglad.obraz(p,katalog/'tmp.ppm',64); png(katalog/'tmp.ppm',katalog/(kod+'.png'))
    (katalog/'tmp.ppm').unlink()
