# SPDX-License-Identifier: MIT
"""Trzy rodziny pasm: cyklicznie nad jedną i pod drugą. Wymiary w mm."""
from math import sqrt, ceil, isfinite
import numpy as np
import trimesh


def splot(szerokosc=30., wysokosc=24., podzialka=6., pasmo=1.2,
          grubosc=.6, luz=.3, limit=400000):
    if (not all(isfinite(x) and x>0 for x in (szerokosc,wysokosc,podzialka,pasmo,grubosc,luz))
            or not pasmo<=podzialka/4 or min(szerokosc,wysokosc)<=pasmo
            or type(limit) is not int or limit<1):
        raise ValueError('Nieprawidłowe wymiary lub limit splotu.')
    pol=np.array([szerokosc,wysokosc])/2-pasmo/2
    zasieg=int(ceil(np.linalg.norm(pol)/podzialka))+2
    if zasieg>100 or 3*(2*zasieg+1)**2*24>8*limit:
        raise ValueError('Przekroczono limit kandydatów splotu.')
    u=np.array([[1.,0.],[.5,sqrt(3)/2],[-.5,sqrt(3)/2]])
    n=np.column_stack((-u[:,1],u[:,0])); fazy=(0.,0.,.5)
    plateau=pasmo*sqrt(3)/2+1e-8
    h=(grubosc+luz)/2
    wynik=[]; trojkaty=0
    for a in range(3):
        for i in range(-zasieg,zasieg+1):
            p=(i+fazy[a])*podzialka*n[a]
            lo,hi=-np.inf,np.inf
            for k in range(2):
                if abs(u[a,k])<1e-12:
                    if abs(p[k])>pol[k]: lo,hi=1.,0.
                else:
                    l,r=sorted(((-pol[k]-p[k])/u[a,k],(pol[k]-p[k])/u[a,k]))
                    lo,hi=max(lo,l),min(hi,r)
            if hi-lo<1e-7: continue
            wezly=[]
            for b in range(3):
                if a==b: continue
                for j in range(-zasieg-2,zasieg+3):
                    t=((j+fazy[b])*podzialka-p@n[b])/(u[a]@n[b])
                    z=h if (b-a)%3==1 else -h
                    wezly.extend(((t-plateau,z),(t+plateau,z)))
            wezly.sort(); t,z=np.array(wezly).T
            if np.min(np.diff(t))<=0: raise ValueError('Brak miejsca na przeplot.')
            s=np.r_[lo,t[(t>lo)&(t<hi)],hi]; z=np.interp(s,t,z)
            xy=p+s[:,None]*u[a]
            w=np.array([np.r_[q+v*n[a],zz+dz] for q,zz in zip(xy,z)
                        for v,dz in ((-pasmo/2,-grubosc/2),(pasmo/2,-grubosc/2),
                                     (pasmo/2,grubosc/2),(-pasmo/2,grubosc/2))])
            f=[(0,2,1),(0,3,2)]
            for k in range(len(s)-1):
                for j in range(4):
                    x=4*k+j; y=4*k+(j+1)%4
                    f.extend(((x,y,y+4),(x,y+4,x+4)))
            k=4*(len(s)-1); f.extend(((k,k+1,k+2),(k,k+2,k+3)))
            m=trimesh.Trimesh(w,f,process=False)
            if m.volume<0: m.invert()
            if not m.is_volume or not np.isclose(m.volume,(hi-lo)*pasmo*grubosc):
                raise ValueError('Nieprawidłowa siatka pasma.')
            trojkaty+=len(f)
            if trojkaty>limit: raise ValueError('Przekroczono limit trójkątów splotu.')
            wynik.append((f'Pasmo {a+1}/{i}',a,m))
    if not wynik: raise ValueError('Brak pasm.')
    return tuple(wynik)
