# SPDX-License-Identifier: MIT
"""Odczyt własnego podzbioru 3MF bez NumPy, Shapely i FreeCAD.
Nie jest uniwersalnym importerem 3MF. Obce transformacje są odrzucane.
"""
from dataclasses import dataclass
from math import isfinite
from zipfile import ZipFile
import re
import xml.etree.ElementTree as ET

NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'

def tag(n): return '{'+NS+'}'+n

@dataclass(frozen=True)
class Czesc:
    nazwa: str
    kolor: tuple
    wierzcholki: tuple
    trojkaty: tuple


def odczytaj(plik, limit=400000):
    if type(limit) is not int or not 1<=limit<=400000: raise ValueError('Nieprawidłowy limit.')
    with ZipFile(plik) as z:
        info=z.getinfo('3D/3dmodel.model')
        if info.file_size>100_000_000: raise ValueError('Za duży model 3MF.')
        xml=z.read(info)
    if b'<!' in xml: raise ValueError('Niedozwolona deklaracja XML.')
    root=ET.fromstring(xml)
    if root.tag!=tag('model') or root.get('unit')!='millimeter': raise ValueError('Nieobsługiwany model.')
    zas=root.find(tag('resources')); bud=root.find(tag('build'))
    if zas is None or bud is None: raise ValueError('Brak zasobów lub budowy.')
    zasoby={}
    for x in zas:
        i=x.get('id')
        if not i or i in zasoby: raise ValueError('Niejednoznaczny identyfikator zasobu.')
        zasoby[i]=x
    wynik=[]; suma=0; odwiedzone=set()
    def czytaj(i,glebokosc=0):
        nonlocal suma
        if glebokosc>1 or i in odwiedzone or i not in zasoby: raise ValueError('Nieobsługiwana hierarchia 3MF.')
        odwiedzone.add(i); o=zasoby[i]
        if o.tag!=tag('object') or o.get('type')!='model': raise ValueError('Nieprawidłowy obiekt.')
        m=o.find(tag('mesh')); c=o.find(tag('components'))
        if (m is None)==(c is None): raise ValueError('Nieprawidłowa zawartość obiektu.')
        if c is not None:
            for x in c:
                if x.tag!=tag('component') or set(x.attrib)!={'objectid'}: raise ValueError('Nieobsługiwany komponent.')
                czytaj(x.get('objectid'),glebokosc+1)
            return
        mat=zasoby.get(o.get('pid'))
        if mat is None or mat.tag!=tag('basematerials'): raise ValueError('Brak materiału.')
        k=int(o.get('pindex','-1'))
        if not 0<=k<len(mat): raise ValueError('Nieprawidłowy materiał.')
        kolor=mat[k].get('displaycolor','')
        if not re.fullmatch(r'#[0-9a-fA-F]{6}FF',kolor): raise ValueError('Nieprawidłowy kolor.')
        v=m.find(tag('vertices')); f=m.find(tag('triangles'))
        if v is None or f is None or not len(f) or suma+len(f)>limit or len(v)>3*len(f):
            raise ValueError('Nieprawidłowy rozmiar siatki.')
        w=tuple(tuple(float(x.get(k)) for k in 'xyz') for x in v)
        t=tuple(tuple(int(x.get(k)) for k in ('v1','v2','v3')) for x in f)
        if any(set(x.attrib)!={'v1','v2','v3'} for x in f) or not all(isfinite(x) for p in w for x in p) or any(len(set(p))!=3 or min(p)<0 or max(p)>=len(w) for p in t):
            raise ValueError('Nieprawidłowe dane trójkąta.')
        suma+=len(t)
        wynik.append(Czesc(o.get('name','Surface Studio'),tuple(int(kolor[i:i+2],16)/255 for i in (1,3,5)),w,t))
    for x in bud:
        if x.tag!=tag('item') or set(x.attrib)!={'objectid'}: raise ValueError('Nieobsługiwany element budowy.')
        czytaj(x.get('objectid'))
    if not wynik: raise ValueError('Brak części.')
    return tuple(wynik)


def wstaw_do_dokumentu(doc, czesci, parametry, fabryka_siatki):
    """Adapter FreeCAD: transakcja, osobne kolorowe Mesh::Feature, bez zmiany źródła.
    fabryka_siatki to Mesh.Mesh; w testach zastępuje ją atrapa.
    """
    dane=json_danych(parametry)
    doc.openTransaction('Surface Studio — structures')
    try:
        grupa=doc.addObject('App::DocumentObjectGroup','SurfaceStructure')
        grupa.addProperty('App::PropertyString','ParametryJSON','Surface Studio')
        grupa.ParametryJSON=dane
        for cz in czesci:
            ob=doc.addObject('Mesh::Feature','StructurePart')
            ob.Label=cz.nazwa
            ob.Mesh=fabryka_siatki([tuple(cz.wierzcholki[i] for i in t) for t in cz.trojkaty])
            ob.ViewObject.ShapeColor=cz.kolor
            grupa.addObject(ob)
        doc.recompute(); doc.commitTransaction()
        return grupa
    except Exception:
        doc.abortTransaction(); raise


def json_danych(p):
    import json
    return json.dumps(p,ensure_ascii=False,allow_nan=False)
