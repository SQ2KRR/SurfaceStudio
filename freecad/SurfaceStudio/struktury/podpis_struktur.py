# SPDX-License-Identifier: MIT
"""Podpis stanu siatki FreeCAD bez zależności od bibliotek geometrycznych."""
from hashlib import sha256
from math import isfinite
from struct import pack


def podpis_czesci(ob):
    """Topologia, współrzędne i położenie. Zmiana kolejności też blokuje zapis.

    Brak tolerancji jest celowy: wolimy odmowę niż utratę ręcznych zmian.
    Stabilność podpisu po zapisie i odczycie FCStd wymaga próby w FreeCAD.
    """
    w,t=ob.Mesh.Topology
    if not 0<len(t)<=400000 or not 0<len(w)<=3*len(t):
        raise ValueError('Invalid structure mesh size.')
    h=sha256(b'SurfaceStudioMeshV1')
    h.update(pack('<II',len(w),len(t)))
    def liczby(dane,n):
        dane=tuple(map(float,dane))
        if len(dane)!=n or not all(map(isfinite,dane)):
            raise ValueError('Invalid structure coordinates.')
        h.update(pack('<'+'d'*n,*(0. if x==0. else x for x in dane)))
    for p in w:
        liczby(p,3)
    for f in t:
        if len(f)!=3 or any(type(i) is not int or not 0<=i<len(w) for i in f):
            raise ValueError('Invalid structure triangle.')
        h.update(pack('<III',*f))
    liczby(ob.Placement.toMatrix().A,16)
    if hasattr(ob,'getGlobalPlacement'):
        liczby(ob.getGlobalPlacement().toMatrix().A,16)
    return h.hexdigest()
