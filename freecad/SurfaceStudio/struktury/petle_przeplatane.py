# SPDX-License-Identifier: MIT
"""Dwie zamknięte pętle z dwoma naprzemiennymi skrzyżowaniami (mm)."""
from math import isfinite, pi
import numpy as np
from prototyp_p02 import rura
from koszyk_weryfikacja import dolny_odstep


def petle(promien=6., wlokno=.55, luz=.3, probki=240):
    if (not all(isfinite(x) and x>0 for x in (promien,wlokno,luz)) or
            wlokno>promien/8 or luz>promien/5 or type(probki) is not int or not 120<=probki<=1000):
        raise ValueError('Nieprawidłowe wymiary pętli.')
    t=np.arange(probki)*2*pi/probki
    osie=[]; wynik=[]
    for i,znak in enumerate((-1,1)):
        p=np.column_stack((znak*promien/2+promien*np.cos(t),promien*np.sin(t),
                           znak*(2*wlokno+luz)*np.sin(t)))
        m=rura(p,np.tile([0.,0.,1.],(probki,1)),wlokno)
        if not m.is_volume: raise ValueError('Nieszczelna pętla.')
        osie.append(p); wynik.append((f'Pętla {i+1}',i,m))
    granica=dolny_odstep(osie)-2*wlokno
    if granica<luz: raise ValueError('Nie potwierdzono wymaganego luzu pętli.')
    return tuple(wynik),float(granica)
