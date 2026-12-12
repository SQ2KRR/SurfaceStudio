# SPDX-License-Identifier: MIT
"""Zamknięte, topologicznie połączone ogniwa o naprzemiennych płaszczyznach."""
from math import isfinite, pi
import numpy as np
from prototyp_p02 import rura
from koszyk_weryfikacja import dolny_odstep


def lancuch(promien=4., liczba=5, wlokno=.55, luz=.3, limit=400000):
    """Promień osi i włókna w mm; odstęp kontrolowany na całych odcinkach.

    Rozstaw osi 1,4 R: sąsiednie okręgi przebijają wnętrze dysku drugiego
    raz, a niesąsiednie okręgi są rozłączne. Nie modeluje podpór druku.
    """
    if (not all(isfinite(x) and x>0 for x in (promien,wlokno,luz))
            or type(liczba) is not int or not 2<=liczba<=20
            or wlokno>promien/6 or type(limit) is not int or limit<1):
        raise ValueError('Nieprawidłowe parametry łańcucha.')
    probki=120; boki=12
    if liczba*probki*boki*2>limit:
        raise ValueError('Przekroczono limit trójkątów łańcucha.')
    t=np.arange(probki)*2*pi/probki; osie=[]; wynik=[]
    for i in range(liczba):
        x=promien*(np.cos(t)+1.4*(i-(liczba-1)/2))
        y=promien*np.sin(t); z=np.zeros_like(t)
        p=np.column_stack((x,y,z) if i%2==0 else (x,z,y))
        n=np.tile([0.,0.,1.] if i%2==0 else [0.,1.,0.],(probki,1))
        m=rura(p,n,wlokno,boki)
        if not m.is_volume or m.euler_number!=0:
            raise ValueError('Nieprawidłowa siatka ogniwa.')
        osie.append(p); wynik.append((f'Ogniwo {i+1}',i%3,m))
    granica=dolny_odstep(osie)-2*wlokno
    if granica<luz:
        raise ValueError('Nie potwierdzono wymaganego luzu ogniw.')
    return tuple(wynik),float(granica)
