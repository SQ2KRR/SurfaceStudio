# SPDX-License-Identifier: MIT
"""Migawka płaskiej ściany CAD, bez zależności NumPy, Qt i FreeCAD.
Współrzędne globalne, mm; proste, łuki kołowe i jawne otwory.
"""
from math import sqrt, isfinite
import re

TOL = 1e-6
ODCHYLKA_LUKU_MM = .02


def wektor(v):
    p = tuple(float(x) for x in v)
    if len(p) != 3 or not all(isfinite(x) and abs(x) <= 1e6 for x in p):
        raise ValueError('Invalid source coordinates.')
    return p


def iloczyn(a, b): return sum(x*y for x,y in zip(a,b))
def roznica(a, b): return tuple(x-y for x,y in zip(a,b))
def krzyz(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def jednostkowy(v):
    n=sqrt(iloczyn(v,v))
    if n<TOL: raise ValueError('Degenerate source direction.')
    return tuple(x/n for x in v)


def migawka(nazwa, sciana, pierscienie, normalna):
    """Pierwszy pierścień zewnętrzny; następne to otwory. Rama prawoskrętna."""
    if not isinstance(nazwa,str) or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',nazwa) or not isinstance(sciana,str) or not re.fullmatch(r'Face[1-9][0-9]*',sciana):
        raise ValueError('Invalid source reference.')
    p=[list(map(wektor,r)) for r in pierscienie]
    if not p or sum(map(len,p))>512 or any(len(r)<3 or len(set(r))!=len(r) for r in p):
        raise ValueError('Invalid source contours.')
    n=jednostkowy(wektor(normalna)); o=p[0][0]
    # Wybieramy oś globalną najmniej równoległą do normalnej.
    os=min(range(3),key=lambda i:(abs(n[i]),i)); a=tuple(float(i==os) for i in range(3))
    u=jednostkowy(roznica(a,tuple(iloczyn(a,n)*x for x in n))); v=krzyz(n,u)
    uv=[]
    for r in p:
        q=[roznica(x,o) for x in r]
        if any(abs(iloczyn(x,n))>TOL for x in q): raise ValueError('Source is not planar.')
        uv.append([[iloczyn(x,u),iloczyn(x,v)] for x in q])
    lo=[min(x[i] for x in uv[0]) for i in (0,1)]; hi=[max(x[i] for x in uv[0]) for i in (0,1)]
    w=[hi[i]-lo[i] for i in (0,1)]
    if any(not 2<=x<=300 for x in w): raise ValueError('Source extent must be 2–300 mm.')
    c=[(a+b)/2 for a,b in zip(lo,hi)]
    o=[o[i]+c[0]*u[i]+c[1]*v[i] for i in range(3)]
    return dict(nazwa=nazwa,sciana=sciana,poczatek=o,u=list(u),v=list(v),
                kontury=[[[x-c[0],y-c[1]] for x,y in r] for r in uv])


def pole(r):
    return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(r,r[1:]+r[:1])))/2


def pobierz(doc, nazwa, sciana):
    """Odczyt ściany z kopii globalnej, według mechanizmu istniejącej bazy."""
    ob=doc.getObject(nazwa)
    if ob is None or not hasattr(ob,'Shape') or not re.fullmatch(r'Face[1-9][0-9]*',sciana):
        raise ValueError('Source face is unavailable.')
    s=ob.Shape.copy()
    if hasattr(ob,'getGlobalPlacement') and hasattr(ob,'Placement'):
        s.Placement=ob.getGlobalPlacement().multiply(ob.Placement.inverse()).multiply(s.Placement)
    i=int(sciana[4:])-1
    if i>=len(s.Faces): raise ValueError('Source face is unavailable.')
    f=s.Faces[i]
    if type(f.Surface).__name__ in ('Cylinder','Cone'):
        if __package__:
            from .zrodlo_obrotowe import pobierz_obrotowa
        else:
            from zrodlo_obrotowe import pobierz_obrotowa
        return pobierz_obrotowa(f,nazwa,sciana)
    if type(f.Surface).__name__!='Plane' or not f.isValid(): raise ValueError('Select a valid planar face.')
    zew=f.OuterWire; druty=[zew]+[w for w in f.Wires if not w.isSame(zew)]
    pierscienie=[]; krzywe=False; obwod=0.
    for w in druty:
        typy={type(e.Curve).__name__ for e in w.Edges}
        if not w.isClosed() or typy-{'Line','LineSegment','Circle'}:
            raise ValueError('Only closed straight-edged or circular contours are supported.')
        if 'Circle' in typy:
            krzywe=True
            punkty=[wektor(v) for v in w.discretize(Deflection=ODCHYLKA_LUKU_MM)]
            if len(punkty)>513: raise ValueError('Source contour exceeds sampling limit.')
            if len(punkty)>1 and sqrt(iloczyn(roznica(punkty[0],punkty[-1]),roznica(punkty[0],punkty[-1])))<=TOL:
                punkty.pop()
            pierscienie.append(punkty)
        else:
            pierscienie.append([tuple(x.Point) for x in w.OrderedVertexes])
    a,b,c,d=f.ParameterRange
    m=migawka(nazwa,sciana,pierscienie,tuple(f.normalAt((a+b)/2,(c+d)/2)))
    r=m['kontury']; powierzchnia=pole(r[0])-sum(pole(x) for x in r[1:])
    if krzywe:
        obwod=sum(float(w.Length) for w in druty)
        if not isfinite(obwod) or obwod<=0 or abs(powierzchnia-f.Area)>ODCHYLKA_LUKU_MM*obwod:
            raise ValueError('Source contour area mismatch.')
        m['odchylka_mm']=ODCHYLKA_LUKU_MM
    elif abs(powierzchnia-f.Area)>max(TOL, f.Area*1e-8): raise ValueError('Source contour area mismatch.')
    return m


# FCStd i OpenCASCADE mogą odtworzyć położenie z różnicą kilku ULP.
# Tolerancja bezwzględna, o dwa rzędy mniejsza od tolerancji płaskości.
# Bez tolerancji względnej: duża współrzędna nie uzasadnia większego przesunięcia.
TOL_MIGAWKI_MM = 1e-8
TOL_KIERUNKU = 1e-10


def roznice_migawek(a, b):
    """Zwróć największą odchyłkę i pierwszą istotną niezgodność.

    Zachowaj dokładną strukturę, identyfikatory, kolejność i liczbę punktów.
    Nie zmieniaj zapisanych parametrów ani podpisu części.
    """
    wynik = {'maks_mm': 0., 'maks_kierunek': 0., 'niezgodnosc': None}
    def blad(sciezka):
        if wynik['niezgodnosc'] is None:
            wynik['niezgodnosc'] = sciezka
    def porownaj(x, y, sciezka, klucz):
        if isinstance(x, dict) and isinstance(y, dict):
            if x.keys() != y.keys():
                blad(sciezka); return
            for k in sorted(x):
                porownaj(x[k], y[k], sciezka+'.'+k, k)
        elif isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                blad(sciezka); return
            for i, (p, q) in enumerate(zip(x,y)):
                porownaj(p, q, sciezka+'['+str(i)+']', klucz)
        elif type(x) in (float,int) and type(y) in (float,int):
            if not isfinite(x) or not isfinite(y):
                blad(sciezka); return
            kierunek = klucz in ('u','v','os')
            if not kierunek and klucz not in ('poczatek','kontury','wymiary','odchylka_mm'):
                if x != y: blad(sciezka)
                return
            d = abs(x-y)
            nazwa = 'maks_kierunek' if kierunek else 'maks_mm'
            wynik[nazwa] = max(wynik[nazwa], d)
            if d > (TOL_KIERUNKU if kierunek else TOL_MIGAWKI_MM):
                blad(sciezka)
        elif type(x) is not type(y) or x != y:
            blad(sciezka)
    porownaj(a, b, 'zrodlo', '')
    return wynik


def zgodne_migawki(a, b):
    return roznice_migawek(a,b)['niezgodnosc'] is None


def sprawdz_zrodlo(doc, m):
    teraz = pobierz(doc,m['nazwa'],m['sciana'])
    if not zgodne_migawki(teraz,m):
        raise ValueError('Source face changed. Select it again and create a new structure.')
    return doc.getObject(m['nazwa'])


def minimalny_promien_trojkata(trojkat):
    """Odległość środka okręgu od całego rzutu trójkąta, także jego wnętrza."""
    p = tuple(tuple(float(x) for x in v) for v in trojkat)
    if len(p) != 3 or any(len(v) != 2 or not all(isfinite(x) for x in v) for v in p):
        raise ValueError('Nieprawidłowy rzut trójkąta.')
    def krzyz2(a, b):
        return a[0]*b[1] - a[1]*b[0]
    k = [krzyz2(a, b) for a, b in zip(p, p[1:]+p[:1])]
    pole2 = sum(k)
    if pole2 != 0 and (all(x >= 0 for x in k) or all(x <= 0 for x in k)):
        return 0.
    wynik = float('inf')
    for a, b in zip(p, p[1:]+p[:1]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        d2 = dx*dx+dy*dy
        t = min(1., max(0., -(a[0]*dx+a[1]*dy)/d2)) if d2 else 0.
        wynik = min(wynik, (a[0]+t*dx)**2+(a[1]+t*dy)**2)
    return sqrt(wynik)
