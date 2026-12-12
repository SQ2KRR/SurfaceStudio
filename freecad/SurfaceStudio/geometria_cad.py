# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Przygotowanie ścian BREP w procesie obliczeniowym FreeCAD (bez GUI)."""
import importlib,os,sys
from pathlib import Path
if __package__:
    from .komunikaty import Blad, QT_TRANSLATE_NOOP
else:
    from komunikaty import Blad, QT_TRANSLATE_NOOP
_UCHWYTY=[]

def wektor(v): return [v.x,v.y,v.z]

def przypnij_katalog():
    """Katalog dodatku z powrotem na początek sys.path.

    Inicjalizacja FreeCAD wstawia na sys.path[0] katalogi wszystkich dodatków (z package.xml).
    Moduły ładowane później (podzial_np, eksport) oraz procesy potomne obliczeń równoległych
    dziedziczą tę listę — obcy plik o tej samej nazwie nie może zastąpić modułu Surface Studio."""
    katalog = str(Path(__file__).resolve().parent)
    while katalog in sys.path:
        sys.path.remove(katalog)
    sys.path.insert(0, katalog)


def importuj(p):
    if list(sys.version_info[:2])!=p['wersja_python']:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The interpreter must have the same Python version as FreeCAD. Select the interpreter shipped with FreeCAD.'))
    for katalog in p.get('sciezki_cad',[]):
        if katalog and Path(katalog).is_dir():
            if katalog not in sys.path: sys.path.append(katalog)
            if os.name=='nt' and hasattr(os,'add_dll_directory'):
                try: _UCHWYTY.append(os.add_dll_directory(katalog))
                except OSError: pass
    try:
        importlib.import_module('FreeCAD')  # Part wymaga wcześniej załadowanego modułu FreeCAD
        import Part
        przypnij_katalog()
    except Exception as e:
        # Każdy błąd ładowania FreeCAD (nie tylko ImportError) opisujemy wprost — ślad i tak trafia do panelu.
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Cannot load the FreeCAD libraries in the computation process. Select a compatible interpreter or use the explicit compatibility mode in the panel. {0}'), e) from e
    return Part

def opis_powierzchni(f,w_procesie=True):
    """Rodzaj i parametry powierzchni ściany potrzebne do odwzorowania wzoru.

    Płaszczyzna, walec, stożek, kula i torus mają odwzorowanie analityczne; każda inna
    powierzchnia (B-spline, obrotowa, wyciągnięta) idzie przez parametry (u, v) FreeCAD,
    co wymaga obiektu ściany — dostępnego tylko w procesie roboczym.
    """
    s=f.Surface; typ=type(s).__name__
    if typ=='Plane': return dict(rodzaj=typ)
    osiowe=dict(os=wektor(s.Axis),srodek=wektor(s.Center)) if hasattr(s,'Axis') and hasattr(s,'Center') else None
    if typ=='Cylinder': return dict(rodzaj=typ,promien=s.Radius,**osiowe)
    if typ=='Cone': return dict(rodzaj=typ,promien=s.Radius,kat=s.SemiAngle,**osiowe)
    if typ=='Sphere': return dict(rodzaj=typ,promien=s.Radius,**osiowe)
    if typ=='Toroid': return dict(rodzaj=typ,promien=s.MajorRadius,promien_maly=s.MinorRadius,**osiowe)
    opis=dict(rodzaj='UV',typ=typ)
    if w_procesie: opis['_powierzchnia']=Powierzchnia(f)
    return opis

class Powierzchnia:
    """Dowolna ściana: parametry punktu, kierunki i średnia metryka (mm na jednostkę u, v)."""
    SIATKA=7
    def __init__(self,f):
        import FreeCAD
        self.f,self.s,self.V=f,f.Surface,FreeCAD.Vector
        self.zakres=f.ParameterRange
        umin,umax=self.zakres[:2]
        okresowa=hasattr(self.s,'isUPeriodic') and self.s.isUPeriodic()
        self.okres_u=self.s.UPeriod() if okresowa and abs((umax-umin)-self.s.UPeriod())<1e-6 else 0
        self.probki=self._probki()
    def parametry(self,q): return tuple(self.s.parameter(self.V(*q)))
    def rzut(self,q):
        w=self.s.value(*self.parametry(q)); return (w.x,w.y,w.z)
    def _pochodne(self,u,v):
        umin,umax,vmin,vmax=self.zakres; hu=(umax-umin)*1e-4; hv=(vmax-vmin)*1e-4
        su=(self.s.value(u+hu,v)-self.s.value(u-hu,v))*(.5/hu); sv=(self.s.value(u,v+hv)-self.s.value(u,v-hv))*(.5/hv)
        return su,sv
    def _probki(self):
        umin,umax,vmin,vmax=self.zakres; n=self.SIATKA; wynik=[]
        for i in range(n):
            for j in range(n):
                su,sv=self._pochodne(umin+(umax-umin)*(i+.5)/n,vmin+(vmax-vmin)*(j+.5)/n)
                wynik.append((su.Length,sv.Length))
        return wynik
    def metryka(self):
        return tuple(max(sum(p[k] for p in self.probki)/len(self.probki),1e-9) for k in (0,1))
    def rozciagniecie(self):
        return max(max(p[k] for p in self.probki)/max(min(p[k] for p in self.probki),1e-9) for k in (0,1))
    def kierunki(self,u,v):
        n=self.f.normalAt(u,v); su,_=self._pochodne(u,v); dl=max(su.Length,1e-12)
        return (n.x,n.y,n.z),(su.x/dl,su.y/dl,su.z/dl)

def przygotuj(s,numer,p,w_procesie=False):
    """Triangulacja bryły; numer to jedna ściana (format 0.4) albo słownik {numer: ustawienia}."""
    if len(s.Solids)!=1 or not s.isValid(): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The source must be a single valid closed solid.'))
    wybrane=numer if isinstance(numer,dict) else {numer:{}}
    regiony=[]; region_sciany={}
    for k,(nr,ustawienia) in enumerate(sorted(wybrane.items())):
        # nazwa: do komunikatu o dopasowaniu ustawień do limitu siatki (np. „Face6: podziałka 1 → 7,5 mm”).
        regiony.append(dict(opis_powierzchni(s.Faces[nr],w_procesie),ustawienia=ustawienia,nazwa=f'Face{nr+1}')); region_sciany[nr]=k+1
    if not isinstance(numer,dict):
        # Zgodność z 0.4: jedna ściana opisana bezpośrednio w p.
        r=regiony[0]; p['rodzaj_sciany']=r['rodzaj']; p.update({k:r[k] for k in ('os','srodek','promien','promien_maly','kat','_powierzchnia') if k in r})
    else: p['regiony']=regiony
    pod=min([float(u.get('podzialka',p.get('podzialka',1))) for u in wybrane.values()]+[float(p.get('podzialka',1))])
    krok=min([float(u.get('krok',p.get('krok',.25))) for u in wybrane.values()]+[float(p.get('krok',.25))])
    tolerancja=min(.1,pod/12,krok/2); s.tessellate(tolerancja)
    sciany=[]; liczba=0
    for i,sciana in enumerate(s.Faces):
        punkty,trojkaty=sciana.tessellate(tolerancja); liczba+=len(trojkaty)
        if liczba>400_000: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Source mesh too large.'))
        sciany.append(dict(punkty=[wektor(v) for v in punkty],trojkaty=[list(t) for t in trojkaty],region=region_sciany.get(i,0)))
    p['sciany']=sciany; p['tryb']='powierzchnia'; return p

def z_brep(p):
    Part=importuj(p); s=Part.Shape(); s.read(p['brep'])
    if 'sciany_wybrane' in p:
        return przygotuj(s,{int(k):v for k,v in p['sciany_wybrane'].items()},p,True)
    return przygotuj(s,int(p['numer_sciany']),p,True)
