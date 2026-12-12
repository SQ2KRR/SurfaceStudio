# SPDX-License-Identifier: MIT
"""Rozszerzenie procesu 3MF: powierzchnie obrotowe i splot. Schemat 1 bez zmian."""
from pathlib import Path
from dataclasses import fields
from math import isfinite
import json
import os
import re
import sys
import tempfile
import trimesh
import numpy as np
from zadanie_struktur import wykonaj as wykonaj_v1
from generator_powierzchni import generuj_obrotowa, UstawieniaWarstwy
from teselacja_y import ParametryTeselacji
from splot_trojkierunkowy import splot
from petle_przeplatane import petle
from lancuch import lancuch
from luski import luski
from kolczuga import kolczuga
from wzory_przestrzenne import koszyk, przeplot_y
from siec_y import siec_y
from gesty_ciagly_y import gesty_ciagly_y
from kompensacja_luzu import generuj_z_kompensacja
from giecie_wieloosiowe import generuj_y_wieloosiowy
from kontrola_p04 import sprawdz
from intarsja_y import intarsja, przeplot_podparty
from odstep_siatek import zmierz
from formularz_struktur import INTARSJE, PODPARTE, ZESPOLY, paleta_domyslna
from prototyp_p02 import zapisz_3mf


def wykonaj(d, cel, postep=lambda e,p:None, *, zrodlo_obrotowe=None):
    if not isinstance(d,dict): raise ValueError('Zadanie musi być obiektem JSON.')
    if d.get('schemat')==1: return wykonaj_v1(d,cel,postep)
    if type(d.get('schemat')) is int and d['schemat']==3:
        if set(d)!={'schemat','zadanie','zrodlo'} or d['zrodlo'] is None:
            raise ValueError('Nieprawidłowe zadanie ze źródłem CAD.')
        z=d['zrodlo']
        if isinstance(z,dict) and 'rodzaj' in z:
            from zrodlo_obrotowe import sprawdz_migawke
            sprawdz_migawke(z)
            q=d['zadanie']
            if not isinstance(q,dict) or q.get('schemat')!=2 or q.get('rodzaj')!=z['rodzaj'] or q.get('wymiary')!=z['wymiary'] or q.get('ustawienia',{}).get('dol_mm',0.)!=0.:
                raise ValueError('Niezgodne zadanie powierzchni obrotowej CAD.')
            wynik=wykonaj(q,cel,postep,zrodlo_obrotowe=z)
        else:
            wynik=wykonaj_v1(d['zadanie'],cel,postep,powierzchnia=z)
        return dict(wynik,schemat=3)
    if type(d.get('schemat')) is not int or d['schemat']!=2 or set(d)-{'schemat','rodzaj','wymiary','wzor','ustawienia','paleta'}:
        raise ValueError('Nieobsługiwany schemat zadania.')
    r=d.get('rodzaj'); w=d.get('wymiary'); p=d.get('wzor',{}); u=d.get('ustawienia',{})
    if (r not in ('walec','stozek','zaokraglenie','splot_trojkierunkowy','petle','lancuch','luski','kolczuga','koszyk','przeplot_y','przeplot_y_giety','siec_y','siec_y_gieta','gesty_ciagly_y','gesty_ciagly_y_giety','gesty_ciagly_y_wieloosiowy',*ZESPOLY) or not isinstance(w,list)
            or len(w)!={'walec':2,'stozek':3,'zaokraglenie':4,'splot_trojkierunkowy':2,'petle':1,'lancuch':2,'luski':2,'kolczuga':3,'koszyk':1,'przeplot_y':2,'przeplot_y_giety':6,'siec_y':2,'siec_y_gieta':6,'gesty_ciagly_y':2,'gesty_ciagly_y_giety':6,'gesty_ciagly_y_wieloosiowy':6,'intarsja_y':2,'intarsja_y_gieta':6,'przeplot_y_podparty':2,'przeplot_y_podparty_giety':6}[r]
            or not all(type(x) in (float,int) and isfinite(x) and -300<=x<=300 for x in w)
            or not isinstance(p,dict) or not isinstance(u,dict)
            or not all(type(x) in (float,int) and isfinite(x) for x in (*p.values(),*u.values()))
            or set(p)-({'podzialka','szerokosc','grubosc','wysokosc'} if r in ('przeplot_y','przeplot_y_giety') else {'podzialka','zab','grubosc','luz','mostek',*(['rezerwa_luzu'] if r=='gesty_ciagly_y_giety' else [])} if r in ('gesty_ciagly_y','gesty_ciagly_y_giety','gesty_ciagly_y_wieloosiowy') else {'podzialka','zab','luz','grubosc_podloza','glebokosc','wystawanie','margines'} if r in INTARSJE else {'podzialka','szerokosc','grubosc','wysokosc','grubosc_podloza','odstep_podloza','margines'} if r in PODPARTE else {'podzialka','szerokosc','luz','grubosc'})
            or set(u)-{f.name for f in fields(UstawieniaWarstwy)}):
        raise ValueError('Nieprawidłowe parametry zadania.')
    if r not in ('przeplot_y_giety','siec_y_gieta','gesty_ciagly_y_giety','gesty_ciagly_y_wieloosiowy','intarsja_y_gieta','przeplot_y_podparty_giety') and any(x<=0 for x in w): raise ValueError('Wymiary muszą być dodatnie.')
    u=UstawieniaWarstwy(**u)
    if u.limit_trojkatow>400000 or u.limit_komorek>2000: raise ValueError('Przekroczono limit zasobów.')
    paleta=d.get('paleta',list(paleta_domyslna(r)))
    if not isinstance(paleta,list) or len(paleta)!=len(paleta_domyslna(r)) or not all(isinstance(x,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',x) for x in paleta):
        raise ValueError('Nieprawidłowa paleta.')
    cel=Path(cel)
    if cel.suffix.lower()!='.3mf': raise ValueError('Wynik musi mieć rozszerzenie 3MF.')
    postep('generowanie',10)
    if r in PODPARTE:
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Przeplot podparty nie obsługuje podanych ustawień powierzchni.')
        ob,raport=przeplot_podparty(w,p,u.limit_trojkatow,giety=r=='przeplot_y_podparty_giety')
    elif r in INTARSJE:
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Intarsja nie obsługuje podanych ustawień powierzchni.')
        ob,raport=intarsja(w,p,u.limit_trojkatow,giety=r=='intarsja_y_gieta')
    elif r=='gesty_ciagly_y_wieloosiowy':
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Gięcie wieloosiowe nie obsługuje podanych ustawień powierzchni.')
        ob,raport=generuj_y_wieloosiowy(w,p,u.limit_trojkatow)
    elif r=='gesty_ciagly_y_giety' and 'rezerwa_luzu' in p:
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Kompensacja nie obsługuje podanych ustawień powierzchni.')
        ob,raport=generuj_z_kompensacja(w,p,u.limit_trojkatow)
    elif r in ('gesty_ciagly_y','gesty_ciagly_y_giety'):
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Gęsta sieć Y nie obsługuje podanych ustawień powierzchni.')
        ob,raport=gesty_ciagly_y(*w[:2],p.get('podzialka',10.),p.get('zab',1.65),p.get('luz',.25),
                                p.get('grubosc',.8),p.get('mostek',1.),u.limit_trojkatow,
                                giecie=w[2:] if r=='gesty_ciagly_y_giety' else None)
    elif r in ('siec_y','siec_y_gieta'):
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Sieć Y nie obsługuje podanych ustawień powierzchni.')
        ob,raport=siec_y(*w[:2],p.get('podzialka',16.),p.get('szerokosc',.64),p.get('grubosc',.6),
                         p.get('luz',.3),u.limit_trojkatow,giecie=w[2:] if r=='siec_y_gieta' else None)
    elif r=='koszyk':
        if p or set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Koszyk ma ustalone proporcje.')
        ob,raport=koszyk(w[0],u.limit_trojkatow)
    elif r in ('przeplot_y','przeplot_y_giety'):
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Splot Y nie obsługuje podanych ustawień powierzchni.')
        ob,raport=przeplot_y(w,p,u.limit_trojkatow,giety=r=='przeplot_y_giety')
    elif r=='splot_trojkierunkowy':
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Splot nie obsługuje podanych ustawień powierzchni.')
        ob=splot(*w,p.get('podzialka',6.),p.get('szerokosc',1.2),p.get('grubosc',.6),p.get('luz',.3),u.limit_trojkatow)
        raport={}
    elif r=='luski':
        if set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Łuski nie obsługują podanych ustawień powierzchni.')
        ob,raport=luski(*w,p.get('podzialka',8.),p.get('szerokosc',6.),p.get('grubosc',.6),p.get('luz',.3),u.limit_trojkatow)
    elif r=='kolczuga':
        if set(p)-{'szerokosc','luz'} or set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Kolczuga nie obsługuje podanych parametrów.')
        ob,raport=kolczuga(*w,p.get('szerokosc',.55),p.get('luz',.3),u.limit_trojkatow)
    elif r=='lancuch':
        if set(p)-{'szerokosc','luz'} or set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Łańcuch nie obsługuje podanych parametrów.')
        ob,granica=lancuch(w[0],w[1],p.get('szerokosc',.55),p.get('luz',.3),u.limit_trojkatow)
        raport={'dolna_granica_luzu_mm':granica}
    elif r=='petle':
        if set(p)-{'szerokosc','luz'} or set(d.get('ustawienia',{}))-{'limit_trojkatow'}:
            raise ValueError('Pętle nie obsługują podanych parametrów.')
        ob,granica=petle(w[0],p.get('szerokosc',.55),p.get('luz',.3))
        if sum(len(m.faces) for _,_,m in ob)>u.limit_trojkatow: raise ValueError('Przekroczono limit trójkątów.')
        raport={'dolna_granica_luzu_mm':granica}
    else:
        q=ParametryTeselacji(p.get('podzialka',8.),p.get('szerokosc',1.2),p.get('luz',.3),p.get('grubosc',.4))
        a=generuj_obrotowa(r,w,q,u); ob=a.obiekty
        raport={f.name:getattr(a,f.name) for f in fields(a) if f.name!='obiekty'}
    if zrodlo_obrotowe is not None:
        from zrodlo_obrotowe import sprawdz_migawke
        o,rama=sprawdz_migawke(zrodlo_obrotowe)
        # Dolna granica odległości od nieskończonej powierzchni analitycznej.
        # Nie jest to kontrola kolizji z pozostałą geometrią bryły.
        from geometria_zrodla import granica_obrotowa
        granica=granica_obrotowa(ob,r,w)
        if granica < -u.odchylka_mm-1e-8:
            raise ValueError('Przekroczono dopuszczalną penetrację cięciw powierzchni.')
        raport['dolna_granica_odleglosci_mm']=granica
        for _,_,m in ob: m.vertices=np.asarray(o)+m.vertices@np.asarray(rama)
    postep('walidacja',65); k=raport['styki']['kontrola_wkladek'] if r in ZESPOLY else sprawdz(ob)
    if any(k[x] for x in ('kolizje','zawieranie','samoprzeciecia_nieincydentne')):
        raise ValueError('Wynik nie przeszedł kontroli geometrii.')
    if r in ('gesty_ciagly_y','gesty_ciagly_y_giety') and 'pomiar_odstepu' not in raport:
        odst=zmierz(ob,p.get('luz',.25))
        odst['spelniony']=odst['minimum_do_progu_mm']>=odst['prog_mm']-1e-7
        raport['pomiar_odstepu']=odst
    postep('eksport',90)
    with tempfile.TemporaryDirectory(dir=cel.parent) as tmp:
        plik=Path(tmp)/'wynik.3mf'; zapisz_3mf(plik,ob,list(zip(('A','B','C','Podłoże'),paleta)),zespol=True)
        s=trimesh.load_scene(plik)
        if len(s.geometry)!=len(ob) or not all(m.is_volume for m in s.geometry.values()):
            raise ValueError('Wynik nie przeszedł ponownego odczytu.')
        os.replace(plik,cel)
    return dict(raport,schemat=2,trojkaty=sum(len(m.faces) for _,_,m in ob),elementy=len(ob),
                kolory=sorted({k for _,k,_ in ob}),kontrola=k)


def main(argv):
    try:
        if len(argv)!=2: raise ValueError('Oczekiwano dwóch ścieżek.')
        p=Path(argv[0])
        if p.stat().st_size>65536 or p.resolve()==Path(argv[1]).resolve(): raise ValueError('Nieprawidłowe wejście.')
        def postep(e,p): print(json.dumps({'etap':e,'postep':p}),flush=True)
        print(json.dumps(wykonaj(json.loads(p.read_text(encoding='utf-8')),argv[1],postep),ensure_ascii=False),flush=True)
        return 0
    except Exception as e:
        print(str(e),file=sys.stderr,flush=True); return 1

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
