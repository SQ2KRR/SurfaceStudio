# SPDX-License-Identifier: MIT
"""Uruchomienie silnika, diagnostyka środowiska i podgląd poza GUI."""
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


def diagnostyka():
    """Sprawdza rzeczywiste importy i wymaganą funkcję GEOS, bez sieci."""
    wynik={'python':sys.version.split()[0], 'biblioteki':{}, 'bledy':[], 'podglad':False}
    for nazwa in ('numpy','scipy','shapely','trimesh','networkx','lxml','matplotlib'):
        try:
            m=importlib.import_module(nazwa)
            if nazwa=='shapely' and not callable(getattr(m,'constrained_delaunay_triangles',None)):
                raise RuntimeError('Brak constrained_delaunay_triangles (Shapely >= 2.1 / GEOS >= 3.10).')
            wynik['biblioteki'][nazwa]=getattr(m,'__version__','?')
            if nazwa=='matplotlib': wynik['podglad']=True
        except Exception as e:
            wynik['bledy'].append({'biblioteka':nazwa,'opis':str(e),'wymagana':nazwa!='matplotlib'})
    # Sam import trimesh nie potwierdza dostępności opcjonalnych
    # zależności czytnika 3MF. Próbujemy rzeczywistego zapisu i odczytu.
    wynik['proba_3mf']=False
    if not any(e['wymagana'] for e in wynik['bledy']):
        try:
            import trimesh
            from prototyp_p02 import zapisz_3mf
            with TemporaryDirectory() as t:
                plik=Path(t)/'proba.3mf'
                zapisz_3mf(plik,[('Proba',0,trimesh.creation.box())],zespol=True)
                scena=trimesh.load_scene(plik)
                if len(scena.geometry)!=1 or not all(m.is_volume for m in scena.geometry.values()):
                    raise RuntimeError('Niepoprawny odczyt próbnego 3MF.')
            wynik['proba_3mf']=True
        except Exception as e:
            wynik['bledy'].append({'biblioteka':'3MF','opis':str(e),'wymagana':True})
    wynik['gotowy']=not any(e['wymagana'] for e in wynik['bledy'])
    return wynik


def renderuj(plik, obraz, limit=100000):
    """Rzut siatki po odczycie 3MF. Pełne trójkąty albo jawny brak podglądu."""
    import numpy as np
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.collections import PolyCollection
    from odczyt_struktur import odczytaj
    czesci=odczytaj(plik)
    if sum(len(c.trojkaty) for c in czesci)>limit:
        return False
    t=np.concatenate([np.asarray(c.wierzcholki)[np.asarray(c.trojkaty)] for c in czesci])
    k=np.concatenate([np.tile(c.kolor,(len(c.trojkaty),1)) for c in czesci])
    n=np.array([1.,-1.,1.4]); n/=np.linalg.norm(n)
    x=np.cross([0.,0.,1.],n); x/=np.linalg.norm(x); y=np.cross(n,x)
    norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); dl=np.linalg.norm(norm,axis=1)
    maska=(norm@n>0)&(dl>0)
    t,k,norm=t[maska],k[maska],norm[maska]/dl[maska,None]
    if not len(t): return False
    swiatlo=n+.35*y-.25*x; swiatlo/=np.linalg.norm(swiatlo)
    k=k*(.48+.52*np.maximum(0,norm@swiatlo))[:,None]
    kolej=np.argsort(t.mean(1)@n,kind='stable'); xy=np.stack([t@x,t@y],axis=2)
    fig=Figure(figsize=(6,3),dpi=110,facecolor='#242a30'); canvas=FigureCanvasAgg(fig)
    ax=fig.add_axes([.03,.03,.94,.94]); ax.set_facecolor('#242a30')
    ax.add_collection(PolyCollection(xy[kolej],facecolors=k[kolej],edgecolors=k[kolej],linewidths=.1))
    ax.autoscale(); ax.set_aspect('equal'); ax.axis('off'); canvas.print_png(str(obraz))
    return True


def main(argv):
    try:
        d=diagnostyka()
        if argv==['--diagnostyka']:
            print(json.dumps(d,ensure_ascii=True),flush=True); return 0 if d['gotowy'] else 2
        if len(argv)!=2: raise ValueError('Oczekiwano dwóch ścieżek.')
        if not d['gotowy']:
            raise RuntimeError('Brak wymaganych zależności: '+ '; '.join(e['biblioteka']+': '+e['opis'] for e in d['bledy'] if e['wymagana']))
        from zadanie_struktur_v2 import wykonaj
        p,cel=map(Path,argv)
        if p.stat().st_size>65536 or p.resolve()==cel.resolve(): raise ValueError('Nieprawidłowe wejście.')
        def postep(e,p): print(json.dumps({'etap':e,'postep':p}),flush=True)
        wynik=wykonaj(json.loads(p.read_text(encoding='utf-8')),cel,postep)
        postep('podglad',95)
        try:
            wynik['podglad']=d['podglad'] and renderuj(cel,cel.with_suffix('.png'))
        except Exception as e:
            wynik['podglad']=False; wynik['blad_podgladu']=str(e)
        print(json.dumps(wynik,ensure_ascii=True),flush=True); return 0
    except Exception as e:
        print(str(e),file=sys.stderr,flush=True); return 1

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
