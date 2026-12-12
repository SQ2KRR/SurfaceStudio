# SPDX-License-Identifier: MIT
"""P10a: niezależny proces roboczy struktur; protokół JSON 1, bez FreeCAD/Qt.
Nie zmienia starego silnika STL. Wynik 3MF publikowany atomowo po walidacji.
"""
from dataclasses import fields, replace, asdict
from pathlib import Path
from math import isfinite
import json
import os
import re
import sys
import tempfile
import numpy as np
import trimesh
from shapely.geometry import box
from katalog_struktur import ParametryStruktury, generuj_strukture, LimitStruktury
from atlas_prostopadloscianu import przygotuj_prostopadloscian
from kontrola_p04 import sprawdz
from prototyp_p02 import zapisz_3mf

SCHEMAT = 1
SCIANY = {'dol':[3,2,1,0], 'gora':[4,5,6,7], 'przod':[0,1,5,4],
          'prawo':[1,2,6,5], 'tyl':[2,3,7,6], 'lewo':[3,0,4,7]}


def wykonaj(dane, cel, postep=lambda e,p:None, *, powierzchnia=None):
    """Przyjmuje jawny schemat; nie wykonuje dowolnego kodu ani ścieżek z JSON."""
    klucze={'schemat','rodzaj','wymiary_mm','wzor','kat_rad','faza_mm','cale','dol_mm','limit_trojkatow','paleta','maks_skala'}
    if (not isinstance(dane,dict) or set(dane)-klucze or type(dane.get('schemat')) is not int
            or dane['schemat']!=SCHEMAT):
        raise ValueError('Nieobsługiwany schemat zadania.')
    rodzaj=dane.get('rodzaj'); w=dane.get('wymiary_mm',[])
    if (rodzaj not in ('plytka','prostopadloscian') or not isinstance(w,list)
            or len(w)!=(2 if rodzaj=='plytka' else 3)
            or not all(type(x) in (float,int) and isfinite(x) and 2<=x<=300 for x in w)):
        raise ValueError('Nieprawidłowe wymiary lub rodzaj powierzchni.')
    wzor=dane.get('wzor',{})
    if (not isinstance(wzor,dict) or set(wzor)-{f.name for f in fields(ParametryStruktury)}
            or any(type(v) not in (float,int) for k,v in wzor.items() if k!='rodzaj')):
        raise ValueError('Nieprawidłowe parametry wzoru.')
    p=ParametryStruktury(**wzor)
    kat=dane.get('kat_rad',0.); faza=dane.get('faza_mm',[0.,0.]); dol=dane.get('dol_mm',0.)
    cale=dane.get('cale',False); limit=dane.get('limit_trojkatow',400000)
    if (not isinstance(faza,list) or len(faza)!=2 or not all(type(x) in (float,int) and isfinite(x) for x in (kat,dol,*faza))
            or type(cale) is not bool or type(limit) is not int or not 1<=limit<=400000):
        raise ValueError('Nieprawidłowe ustawienia zadania.')
    paleta=dane.get('paleta',['#E52B29','#70CB23','#1688E8'])
    if not isinstance(paleta,list) or len(paleta)!=3 or not all(isinstance(x,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',x) for x in paleta):
        raise ValueError('Nieprawidłowa paleta.')
    maks_skala=dane.get('maks_skala',1.)
    if type(maks_skala) not in (int,float) or not isfinite(maks_skala) or not 1<=maks_skala<=2:
        raise ValueError('Nieprawidłowy limit skalowania wzoru.')
    cel=Path(cel)
    if cel.suffix.lower()!='.3mf': raise ValueError('Wynik musi mieć rozszerzenie 3MF.')
    postep('generowanie',10)
    kw=dict(kat=kat,faza=faza,dol=dol,cale=cale,limit_trojkatow=limit)
    pol=None; atlas=None; rama=None
    if powierzchnia is not None:
        if rodzaj!='plytka' or dol!=0.: raise ValueError('Źródło wymaga płaskiej dekoracji zewnętrznej.')
        from geometria_zrodla import przygotuj
        pol,o,rama=przygotuj(powierzchnia)
    elif rodzaj=='plytka':
        pol=box(-w[0]/2,-w[1]/2,w[0]/2,w[1]/2)
    else:
        xyz=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])*w
        atlas=przygotuj_prostopadloscian(xyz,SCIANY)
    # Skończone przeszukiwanie. Nie ukrywamy błędów geometrii przez ponawianie.
    skale=sorted({1.,maks_skala,*[1+i*.125 for i in range(1,8) if 1+i*.125<maks_skala]})
    blad=None; proby=0; ob=None
    for skala in skale:
        q=replace(p,podzialka=p.podzialka*skala,szerokosc=p.szerokosc*skala,luz=p.luz*skala)
        if maks_skala>1 and (q.podzialka>100 or q.szerokosc>30 or q.luz>30): break
        proby+=1
        try:
            ob=generuj_strukture(q,pol,atlas=atlas,**kw)
            break
        except LimitStruktury as e:
            blad=e
    else:
        raise blad if blad is not None else ValueError('Brak dopuszczalnej podziałki.')
    if ob is None:
        raise blad if blad is not None else ValueError('Brak dopuszczalnej podziałki.')
    kontrola_warstwy=None
    if atlas is not None:
        from geometria_zrodla import sprawdz_warstwe_prostopadloscianu
        kontrola_warstwy=sprawdz_warstwe_prostopadloscianu(ob,w,dol,dol+q.grubosc)
    if rama is not None:
        for _,_,m in ob: m.vertices=o+m.vertices@rama
    postep('walidacja',65)
    k=sprawdz(ob)
    if any(k[x] for x in ('kolizje','zawieranie','samoprzeciecia_nieincydentne')):
        raise ValueError('Wynik nie przeszedł kontroli geometrii.')
    postep('eksport',90)
    with tempfile.TemporaryDirectory(dir=cel.parent) as tmp:
        plik=Path(tmp)/'wynik.3mf'; zapisz_3mf(plik,ob,list(zip(('A','B','C'),paleta)) if 'paleta' in dane else None,zespol=True)
        s=trimesh.load_scene(plik)
        if len(s.geometry)!=len(ob) or not all(m.is_volume for m in s.geometry.values()):
            raise ValueError('Wynik nie przeszedł ponownego odczytu.')
        os.replace(plik,cel)
    raport={'schemat':SCHEMAT,'trojkaty':sum(len(m.faces) for _,_,m in ob),
            'elementy':len(ob),'kolory':sorted({k for _,k,_ in ob}),'kontrola':k}
    if kontrola_warstwy is not None:
        raport['kontrola_warstwy']=kontrola_warstwy
    if maks_skala>1:
        raport['dopasowanie_limitu']={'skala':skala,'proby':proby,'wzor_zadany':asdict(p),'wzor_uzyty':asdict(q)}
    return raport


def main(argv):
    try:
        if len(argv)!=2: raise ValueError('Użycie: zadanie_struktur.py parametry.json wynik.3mf')
        p=Path(argv[0])
        if p.stat().st_size>65536: raise ValueError('Za duże zadanie JSON.')
        if p.resolve()==Path(argv[1]).resolve(): raise ValueError('Wejście i wynik muszą być osobne.')
        def postep(e,p): print(json.dumps({'etap':e,'postep':p}),flush=True)
        wynik=wykonaj(json.loads(p.read_text(encoding='utf-8')),argv[1],postep)
        print(json.dumps(wynik,ensure_ascii=False),flush=True)
        return 0
    except Exception as e:
        print(str(e),file=sys.stderr,flush=True)
        return 1

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
