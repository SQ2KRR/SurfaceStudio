# SPDX-License-Identifier: MIT
"""Kontrola zgodnych interfejsów materiałowych zespołu kieszeniowego.
Nie jest uniwersalną operacją boolowską ani dowodem dla obcych siatek.
"""
from collections import defaultdict
import numpy as np
import trimesh
from kontrola_p04 import samoprzeciecia, sprawdz


def sprawdz_styki(obiekty):
    """Wymaga identycznych trójkątów na styku o przeciwnych orientacjach.

    Po usunięciu par powierzchni wewnętrznych zewnętrzna powłoka musi być
    spójną bryłą, a jej objętość musi zgadzać się z sumą objętości części.
    Dodatkowo bada wszystkie nieincydentne przecięcia zespołu z zachowanymi
    pojedynczymi powierzchniami wewnętrznymi. Nie bada par incydentnych.
    """
    if len(obiekty)<2 or not all(m.is_volume and len(m.split(only_watertight=False))==1 for _,_,m in obiekty):
        raise ValueError('Niespójna część zespołu.')
    dekoracje=sprawdz(obiekty[1:])
    if any(dekoracje[x] for x in ('kolizje','zawieranie','samoprzeciecia_nieincydentne')):
        raise ValueError('Kolizja między wkładkami.')
    w,inv=np.unique(np.round(np.concatenate([m.vertices for _,_,m in obiekty]),8),axis=0,return_inverse=True)
    grupy=defaultdict(list); przesuniecie=0
    for nr,(_,_,m) in enumerate(obiekty):
        for f in inv[przesuniecie+m.faces]:
            k=tuple(sorted(map(int,f)))
            if len(set(k))!=3: raise ValueError('Zdegenerowany trójkąt zespołu.')
            grupy[k].append((nr,f))
        przesuniecie+=len(m.vertices)
    zew=[]; wszystkie=[]; styki=[0]*(len(obiekty)-1); pole=0.
    for pary in grupy.values():
        a,f=pary[0]; wszystkie.append(f)
        if len(pary)==1:
            zew.append(f); continue
        if len(pary)!=2: raise ValueError('Wielokrotny interfejs materiałowy.')
        b,g=pary[1]
        if a!=0 or b==0 or not any(np.array_equal(f,np.roll(g[::-1],i)) for i in range(3)):
            raise ValueError('Niezgodna orientacja lub właściciel interfejsu.')
        styki[b-1]+=1
        pole+=np.linalg.norm(np.cross(w[f[1]]-w[f[0]],w[f[2]]-w[f[0]]))/2
    if not all(styki): raise ValueError('Brak pełnego styku wkładki z podłożem.')
    m=trimesh.Trimesh(w,zew,process=False); m.remove_unreferenced_vertices()
    if not m.is_volume or len(m.split(only_watertight=False))!=1:
        raise ValueError('Nieszczelna zewnętrzna powłoka zespołu.')
    blad=abs(m.volume-sum(x.volume for _,_,x in obiekty))
    if not np.isclose(m.volume,sum(x.volume for _,_,x in obiekty),rtol=1e-7,atol=1e-7):
        raise ValueError('Niezgodna objętość zespołu.')
    wszystkie=trimesh.Trimesh(w,wszystkie,process=False)
    p,l=samoprzeciecia(wszystkie)
    if p: raise ValueError('Przecięcia nieincydentnych powierzchni zespołu.')
    return dict(styki_na_wkladke=styki,pole_stykow_mm2=float(pole),
                objetosc_powleki_mm3=float(m.volume),blad_objetosci_mm3=float(blad),
                pary_sat_zespolu=l,trojkaty_powleki=len(m.faces),kontrola_wkladek=dekoracje)
