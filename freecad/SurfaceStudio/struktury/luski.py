# SPDX-License-Identifier: MIT
"""Zachodzące na siebie łuski na płacie, wymiary w mm."""
from math import isfinite, sqrt, pi, floor
import numpy as np
from shapely.geometry import Polygon
from atlas_walca import wyciagnij_profil


def luski(szerokosc=30., wysokosc=24., dlugosc=8., szerokosc_luski=6.,
          grubosc=.6, luz=.3, limit=400000):
    """Pełne łuski, stałe 35% zakładki wzdłuż długości, bez podłoża.

    Każdy rząd leży w równoległej warstwie. Grubość i luz mierzone
    normalnie do płaszczyzn łusek, nie pionowo. Sąsiednie kolumny
    mają gwarantowany odstęp X. Nachylenie wynika z zadanej geometrii.
    """
    if (not all(isfinite(x) and x>0 for x in (szerokosc,wysokosc,dlugosc,szerokosc_luski,grubosc,luz))
            or type(limit) is not int or limit<1 or szerokosc<szerokosc_luski or wysokosc<dlugosc):
        raise ValueError('Nieprawidłowe wymiary lub limit łusek.')
    krok=.65*dlugosc; odstep=grubosc+luz
    if odstep>=krok or odstep/krok>.7:
        raise ValueError('Nadmierne nachylenie łusek dla zadanej grubości i luzu.')
    m=odstep/sqrt(krok*krok-odstep*odstep)
    t=grubosc*sqrt(1+m*m)
    # Półelipsa na końcu i prosty odcinek mocowania.
    w=szerokosc_luski/2; l=dlugosc/2
    profil=Polygon([(-w,-l),(w,-l),*[(w*np.cos(a),l*np.sin(a)) for a in np.linspace(0,pi,17)]])
    baza=wyciagnij_profil(profil,0,t)
    wiersze=floor((wysokosc-dlugosc)/krok+1e-10)+1
    skok_x=szerokosc_luski+luz
    kolumny=floor((szerokosc+luz)/skok_x+1e-10)
    if wiersze*kolumny>2000 or wiersze*kolumny*len(baza.faces)>limit:
        raise ValueError('Przekroczono limit łusek lub trójkątów.')
    wynik=[]
    for i in range(wiersze):
        n=max(1,kolumny-(i%2))
        y=(i-(wiersze-1)/2)*krok
        for j in range(n):
            x=(j-(n-1)/2)*skok_x
            siatka=baza.copy(); v=siatka.vertices.copy()
            v[:,2]+=m*(v[:,1]+l); v[:,0]+=x; v[:,1]+=y
            siatka.vertices=v
            if not siatka.is_volume:
                raise ValueError('Nieszczelna łuska.')
            wynik.append((f'Łuska {i+1}/{j+1}',(i+j)%3,siatka))
    return tuple(wynik), {'zakladka':.35,'kat_rad':float(np.arctan(m)),
                           'dolna_granica_luzu_mm':float(min(luz,(m*krok-t)/sqrt(1+m*m)))}
