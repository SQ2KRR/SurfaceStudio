# SPDX-License-Identifier: MIT
"""Hierarchia AABB trójkątów. Faza wstępna nie odrzuca styków w tolerancji."""
from dataclasses import dataclass
import numpy as np


@dataclass
class Wezel:
    minimum: np.ndarray
    maksimum: np.ndarray
    indeksy: object = None
    dzieci: tuple = ()


def drzewo(minima, maksima, lisc=16):
    srodki=(minima+maksima)/2
    def buduj(ids):
        a=minima[ids].min(0); b=maksima[ids].max(0)
        if len(ids)<=lisc:
            return Wezel(a,b,ids)
        os=int(np.argmax(np.ptp(srodki[ids],axis=0)))
        k=len(ids)//2
        ids=ids[np.argpartition(srodki[ids,os],k)]
        return Wezel(a,b,dzieci=(buduj(ids[:k]),buduj(ids[k:])))
    if len(minima)==0: raise ValueError('Pusta siatka.')
    return buduj(np.arange(len(minima)))


def pary(a,b,mina,maxa,minb,maxb,tol=1e-8,*,wlasne=False):
    """Wszystkie pary nakładających się AABB, bez duplikatów dla jednego drzewa."""
    stos=[(a,b)]; buf_a=[]; buf_b=[]; liczba=0
    while stos:
        x,y=stos.pop()
        if np.any(x.minimum>y.maksimum+tol) or np.any(y.minimum>x.maksimum+tol): continue
        if x is y and x.dzieci:
            l,r=x.dzieci; stos.extend(((l,l),(l,r),(r,r))); continue
        if x.dzieci and (not y.dzieci or np.sum(x.maksimum-x.minimum)>=np.sum(y.maksimum-y.minimum)):
            stos.extend((k,y) for k in x.dzieci); continue
        if y.dzieci:
            stos.extend((x,k) for k in y.dzieci); continue
        i,j=x.indeksy,y.indeksy
        maska=np.all((mina[i,None]<=maxb[j]+tol)&(minb[j]<=maxa[i,None]+tol),axis=2)
        if x is y: maska &= i[:,None]<j
        p,q=np.nonzero(maska); p,q=i[p],j[q]
        if wlasne: p,q=np.minimum(p,q),np.maximum(p,q)
        if len(p):
            buf_a.append(p); buf_b.append(q); liczba+=len(p)
        if liczba>=4096:
            yield np.concatenate(buf_a),np.concatenate(buf_b)
            buf_a=[]; buf_b=[]; liczba=0
    if liczba: yield np.concatenate(buf_a),np.concatenate(buf_b)
