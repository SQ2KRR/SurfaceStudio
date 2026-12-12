# SPDX-License-Identifier: MIT
"""Próby geometryczne P02: koszyk na kostce i zagięta teselacja Y.

Jednostki: mm. Nie jest to jeszcze dodatek FreeCAD.
"""
from math import sin, cos, pi, sqrt, isfinite
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
import re
import numpy as np
import trimesh
from scipy.spatial import cKDTree
from shapely.geometry import LineString, box
from shapely.ops import unary_union, triangulate
from przeploty import Obwod

KOLORY = ['#E52B29', '#70CB23', '#1688E8']
NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ET.register_namespace('', NS)

def lagodnie(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3-2*t)

def rura(punkty, normalne, promien, boki=12):
    """Zamknięty przekrój kołowy prowadzony po zamkniętej osi."""
    t = np.roll(punkty,-1,axis=0)-np.roll(punkty,1,axis=0)
    t /= np.linalg.norm(t,axis=1)[:,None]
    a = normalne-(normalne*t).sum(axis=1)[:,None]*t
    a /= np.linalg.norm(a,axis=1)[:,None]
    b = np.cross(t,a)
    kat = np.arange(boki)*2*pi/boki
    w = (punkty[:,None,:]+promien*(a[:,None,:]*np.cos(kat)[None,:,None]+b[:,None,:]*np.sin(kat)[None,:,None])).reshape(-1,3)
    i = np.arange(len(punkty))[:,None]; j = np.arange(boki)[None,:]
    aa=i*boki+j; bb=i*boki+(j+1)%boki
    cc=((i+1)%len(punkty))*boki+(j+1)%boki; dd=((i+1)%len(punkty))*boki+j
    f=np.concatenate([np.stack([aa,bb,cc],axis=-1).reshape(-1,3),np.stack([aa,cc,dd],axis=-1).reshape(-1,3)])
    m=trimesh.Trimesh(w,f,process=False)
    if m.volume<0: m.invert()
    return m

def kostka(bok=20., promien_rogu=2.5, promien_wlokna=.55, probki=480):
    """Trzy rodziny pętli, po dwie wiązki czterech włókien na oś."""
    if not all(isfinite(x) and x>0 for x in (bok,promien_rogu,promien_wlokna)) or not isinstance(probki,int) or probki<240:
        raise ValueError('Nieprawidłowe wymiary lub próbkowanie.')
    # Proporcje prototypu; nie pozwalamy na parametry bez zachowania luzów.
    if not np.isclose(bok,20) or not np.isclose(promien_rogu,2.5) or promien_wlokna>.55:
        raise ValueError('P02: zweryfikowany układ 20 mm, R2,5 mm, włókno do R0,55 mm.')
    obwod=Obwod(bok,bok,promien_rogu)
    pn=[obwod.punkt(i/probki) for i in range(probki)]
    q=np.array([p[:2] for p,n in pn]); n=np.array([n[:2] for p,n in pn])
    wyniki=[]; osie=[]
    for os in range(3):
        pozostale=[i for i in range(3) if i!=os]
        for grupa in range(2):
            for k, przesuniecie in enumerate((-2.1,-.7,.7,2.1)):
                wysokosc=np.full(probki,1.6)
                for d in range(2):
                    # Na prostym odcinku normalna ma dokładnie jeden niezerowy składnik.
                    druga_os=pozostale[1-d]
                    for znak in (-1,1):
                        # Łagodne zejście do wspólnej wysokości na narożniku.
                        waga=lagodnie((np.abs(n[:,d])-.72)/.28)*(n[:,d]*znak>0)
                        pozycja=q[:,1-d]
                        faza=lagodnie((pozycja+1.25)/2.5)
                        nad0=((grupa%2==0)==(os<druga_os))
                        dol,gora=(.8,2.4)
                        h0=gora if nad0 else dol; h1=dol if nad0 else gora
                        wysokosc+=waga*(h0+(h1-h0)*faza-1.6)
                p=np.zeros((probki,3)); nor=np.zeros_like(p)
                p[:,os]=(-4. if grupa==0 else 4.)+przesuniecie
                p[:,pozostale]=q+wysokosc[:,None]*n; nor[:,pozostale]=n
                nazwa=f'Rodzina {os+1}, wiazka {grupa+1}, wlokno {k+1}'
                wyniki.append((nazwa,os,rura(p,nor,promien_wlokna))); osie.append(p)
    return wyniki, osie

def zegnij(w, promien=9., kat=pi/2):
    """Zagięcie neutralnej płaszczyzny z=0, bez przerwania geometrii.

    Oś gięcia jest równoległa do Y; proste końce są styczne do łuku.
    """
    if not isfinite(promien) or not isfinite(kat) or promien<=0 or not 0<=kat<=pi:
        raise ValueError('Nieprawidłowy promień lub kąt.')
    w=np.asarray(w,float); x,y,z=w.T; l=promien*kat
    if np.max(z)>=promien: raise ValueError('Promień za mały w stosunku do grubości.')
    t=np.clip(x/promien,0,kat); s=x-np.clip(x,0,l)
    return np.column_stack(((promien-z)*np.sin(t)+s*np.cos(t),y,promien-(promien-z)*np.cos(t)+s*np.sin(t)))

def wyciagnij(poligon, grubosc, promien=None, kat=pi/2):
    """Triangulacja w pasach (próbkowanie łuku) i szczelne zamknięcie brzegu."""
    xmin,ymin,xmax,ymax=poligon.bounds
    granice=[xmin,xmax]
    if promien is not None:
        granice+= [float(x) for x in np.linspace(0,promien*kat,max(2,int(promien*kat/.5)+1)) if xmin<x<xmax]
    granice=sorted(set(granice)); punkty=[]; indeks={}; trojkaty=[]
    def numer(p):
        p=tuple(round(float(x),9) for x in p)
        if p not in indeks: indeks[p]=len(punkty); punkty.append(p)
        return indeks[p]
    for a,b in zip(granice,granice[1:]):
        czesc=poligon.intersection(box(a,ymin-1,b,ymax+1))
        for t in triangulate(czesc):
            if not czesc.covers(t): continue
            xy=list(t.exterior.coords)[:3]
            if (xy[1][0]-xy[0][0])*(xy[2][1]-xy[0][1])-(xy[1][1]-xy[0][1])*(xy[2][0]-xy[0][0])<0: xy.reverse()
            ids=tuple(numer(p) for p in xy)
            if len(set(ids))==3: trojkaty.append(ids)
    k=len(punkty); xy=np.array(punkty)
    w=np.vstack([np.column_stack([xy,np.full(k,-grubosc/2)]),np.column_stack([xy,np.full(k,grubosc/2)])])
    f=[]; krawedzie={}
    for a,b,c in trojkaty:
        f.extend([(c,b,a),(a+k,b+k,c+k)])
        for u,v in [(a,b),(b,c),(c,a)]:
            klucz=tuple(sorted((u,v)))
            if klucz in krawedzie: krawedzie[klucz]=None
            else: krawedzie[klucz]=(u,v)
    for uv in krawedzie.values():
        if uv is not None:
            u,v=uv; f.extend([(u,v,v+k),(u,v+k,u+k)])
    if promien is not None: w=zegnij(w,promien,kat)
    m=trimesh.Trimesh(w,f,process=False)
    return m

def gwiazdy(promien=None, kat=pi/2, liczba=4):
    """Trójramienne elementy Y na siatce trójkątnej; nie przeplatają się."""
    dl=5.; ramie=3.9; szer=1.7; grubosc=1.5
    wzor=unary_union([LineString([(0,0),(ramie*cos(a),ramie*sin(a))]).buffer(szer/2,quad_segs=5) for a in [pi,pi/3,-pi/3]])
    from shapely.affinity import translate
    wyniki=[]; plaskie=[]
    for i in range(liczba):
        for j in range(liczba):
            x=1.5*dl*i-7.; y=sqrt(3)*dl*(j+(i%2)/2)-12.
            p=translate(wzor,x,y); plaskie.append(p)
            wyniki.append((f'Gwiazda {i+1}-{j+1}',(i+2*(j-i//2))%3,wyciagnij(p,grubosc,promien,kat)))
    return wyniki,plaskie

def zapisz_3mf(sciezka, obiekty, paleta=None, zespol=False):
    """3MF Core: odrębne obiekty z materiałem bazowym i przypisanym kolorem."""
    obiekty=list(obiekty)
    if paleta is None: paleta=list(zip(['Czerwony','Zielony','Niebieski'],KOLORY))
    if not obiekty or not paleta or any(not re.fullmatch(r"#[0-9a-fA-F]{6}",kolor) for _,kolor in paleta):
        raise ValueError('Nieprawidłowa paleta lub brak obiektów.')
    if any(type(k) is not int or not 0<=k<len(paleta) for _,k,_ in obiekty):
        raise ValueError('Nieprawidłowy indeks materiału.')
    tag=lambda n:f'{{{NS}}}{n}'
    korzen=ET.Element(tag('model'),{'unit':'millimeter','{http://www.w3.org/XML/1998/namespace}lang':'pl-PL'})
    zasoby=ET.SubElement(korzen,tag('resources')); budowa=ET.SubElement(korzen,tag('build'))
    mat=ET.SubElement(zasoby,tag('basematerials'),{'id':'1'})
    for nazwa,kolor in paleta: ET.SubElement(mat,tag('base'),{'name':nazwa,'displaycolor':kolor+'FF'})
    for i,(nazwa,kolor,m) in enumerate(obiekty,2):
        o=ET.SubElement(zasoby,tag('object'),{'id':str(i),'type':'model','name':nazwa,'pid':'1','pindex':str(kolor)})
        siatka=ET.SubElement(o,tag('mesh')); w=ET.SubElement(siatka,tag('vertices')); f=ET.SubElement(siatka,tag('triangles'))
        for x,y,z in m.vertices: ET.SubElement(w,tag('vertex'),dict(zip('xyz',(f'{v:.8f}' for v in (x,y,z)))))
        for a,b,c in m.faces: ET.SubElement(f,tag('triangle'),{'v1':str(a),'v2':str(b),'v3':str(c)})
        if not zespol: ET.SubElement(budowa,tag('item'),{'objectid':str(i)})
    if zespol:
        identyfikator=str(len(obiekty)+2)
        o=ET.SubElement(zasoby,tag('object'),{'id':identyfikator,'type':'model','name':'Surface Studio — zespół'})
        czesci=ET.SubElement(o,tag('components'))
        for i in range(2,len(obiekty)+2): ET.SubElement(czesci,tag('component'),{'objectid':str(i)})
        ET.SubElement(budowa,tag('item'),{'objectid':identyfikator})
    with ZipFile(sciezka,'w',ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(korzen,encoding='utf-8',xml_declaration=True))

def generuj(katalog):
    for nazwa,obiekty in [('kostka_koszykowa',kostka()[0]),('gwiazdy_plaskie',gwiazdy()[0]),('gwiazdy_zagiete_90',gwiazdy(9.)[0])]:
        zapisz_3mf(Path(katalog)/f'{nazwa}.3mf',obiekty)
        for kolor in range(3):
            m=trimesh.util.concatenate([m for _,k,m in obiekty if k==kolor]); m.export(Path(katalog)/f'{nazwa}_{kolor+1}.stl')
        print(nazwa,len(obiekty),sum(len(m.faces) for _,_,m in obiekty),all(m.is_watertight and m.is_winding_consistent and m.volume>0 for _,_,m in obiekty))

if __name__=='__main__': generuj(Path(__file__).parent)
