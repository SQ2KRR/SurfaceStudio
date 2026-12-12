# SPDX-License-Identifier: MIT
"""Dwukierunkowa siatka połączonych ogniw, jednostki mm."""
from math import isfinite, pi
import numpy as np
from prototyp_p02 import rura
from koszyk_weryfikacja import dolny_odstep


def kolczuga(promien=4., kolumny=3, wiersze=3, wlokno=.55, luz=.3, limit=400000):
    """Poziome okręgi na siatce kwadratowej, pionowe łączniki na krawędziach.

    Każdy łącznik przebija dysk obu sąsiednich okręgów dokładnie raz.
    Dodatnia granica odstępu kapsuł wyklucza przecięcia różnych siatek.
    Nie jest to klasyczny splot europejski 4 w 1 ani symulacja ruchu.
    """
    if (not all(isfinite(x) and x>0 for x in (promien,wlokno,luz)) or wlokno>promien/6
            or any(type(n) is not int or not 2<=n<=6 for n in (kolumny,wiersze))
            or type(limit) is not int or limit<1):
        raise ValueError('Nieprawidłowe parametry kolczugi.')
    liczba=kolumny*wiersze+(kolumny-1)*wiersze+kolumny*(wiersze-1)
    probki=96; boki=12
    if liczba*probki*boki*2>limit:
        raise ValueError('Przekroczono limit trójkątów kolczugi.')
    t=np.arange(probki)*2*pi/probki; c=promien*np.cos(t); s=promien*np.sin(t)
    z=np.zeros_like(t); osie=[]; wynik=[]; polaczenia=[]; ids={}
    krok=2.8*promien
    def dodaj(i,j,k):
        x=(i-(kolumny-1)/2)*krok; y=(j-(wiersze-1)/2)*krok
        p=np.column_stack((x+c,y+s,z) if k==0 else (x+c,y+z,s) if k==1 else (x+z,y+c,s))
        n=np.tile(np.eye(3)[(2,1,0)[k]],(probki,1)); m=rura(p,n,wlokno,boki)
        if not m.is_volume or m.euler_number!=0 or np.max(np.linalg.norm(m.vertices.reshape(probki,boki,3)-p[:,None,:],axis=2))>wlokno+1e-8:
            raise ValueError('Nieprawidłowa siatka ogniwa kolczugi.')
        nr=len(wynik); osie.append(p); wynik.append((f'Ogniwo {nr+1}',k,m)); return nr
    for i in range(kolumny):
        for j in range(wiersze): ids[i,j]=dodaj(i,j,0)
    for i in range(kolumny):
        for j in range(wiersze):
            if i+1<kolumny:
                nr=dodaj(i+.5,j,1); polaczenia.extend(((ids[i,j],nr),(ids[i+1,j],nr)))
            if j+1<wiersze:
                nr=dodaj(i,j+.5,2); polaczenia.extend(((ids[i,j],nr),(ids[i,j+1],nr)))
    granica=dolny_odstep(osie)-2*wlokno
    if granica<luz: raise ValueError('Nie potwierdzono wymaganego luzu kolczugi.')
    return tuple(wynik),{'dolna_granica_luzu_mm':float(granica),'polaczenia':polaczenia,'kolumny':kolumny,'wiersze':wiersze}
