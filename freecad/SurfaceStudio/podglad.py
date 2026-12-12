# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Podgląd 2D faktycznej funkcji wysokości, generowany poza GUI."""
import json,sys,math,os
from pathlib import Path
# Proces podglądu: własny katalog pierwszy na sys.path (jak w silnik.py); import w GUI niczego nie zmienia.
if not __package__:
    _KATALOG=os.path.dirname(os.path.abspath(__file__))
    if sys.path[:1]!=[_KATALOG]: sys.path.insert(0,_KATALOG)
import wzory

def obraz(p,sciezka,n=96):
    p=dict(p); p['strefa_od'],p['strefa_do'],p['strefa_pas']=wzory.parametry_strefy(p)
    k=wzory.OKRESY_PODGLADU.get(p.get('wzor'),4)
    z=[[wzory.relief(k*x/(n-1),k*y/(n-1),p,0,y/(n-1)) for x in range(n)] for y in range(n)]
    amp=float(p.get('amplituda',.5)); pod=float(p.get('podzialka',2)); znak=-1 if p.get('kierunek')=='wklesly' else 1
    dane=bytearray()
    for y in range(n):
        for x in range(n):
            dx=(z[y][min(n-1,x+1)]-z[y][max(0,x-1)])*amp/pod*n/8*znak
            dy=(z[min(n-1,y+1)][x]-z[max(0,y-1)][x])*amp/pod*n/8*znak
            swiatlo=(.65+dx*.5+dy*.5)/math.sqrt(1+dx*dx+dy*dy)
            val=int(255*wzory.ogranicz(.16+.75*swiatlo)); dane.extend((int(val*.93),val,min(255,int(val*1.07))))
    Path(sciezka).write_bytes(f'P6\n{n} {n}\n255\n'.encode()+dane)
if __name__=='__main__':
    try: obraz(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')),sys.argv[2])
    except Exception as e: print(str(e),file=sys.stderr); sys.exit(1)
