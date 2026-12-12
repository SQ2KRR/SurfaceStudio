# SPDX-License-Identifier: MIT
"""P08b: atlas prostopadłościanu z rzeczywistą grubością normalną (mm)."""
from dataclasses import dataclass
from math import ceil, isfinite
from fractions import Fraction
import numpy as np
import trimesh
from atlas_brylowy import domeny_atlasu, TOL_MM, SIATKA_MM
from szwy_atlasu import rozwin_bez_nakladania


@dataclass(frozen=True)
class AtlasProstopadloscianu:
    atlas: object
    srodek: np.ndarray
    osie: np.ndarray
    polowy: np.ndarray
    domeny: dict
    os_sciany: dict
    odchylka: float

    @property
    def promien(self):
        """Granica bezpiecznej głębokości, nie promień wpisany."""
        return float(min(self.polowy))

    def zbuduj_warstwe(self, p, trojkaty, brzegi, pola_scian, dol, gora):
        lokalne = (p-self.srodek) @ self.osie.T
        kierunki = lokalne/self.polowy
        k = len(p)
        zew = [uv for uv in brzegi.values() if uv is not None]
        d = kierunki@self.osie
        spod = p+dol*d; wierzch = p+gora*d
        # Każdy brzeg otrzymuje własny podział. Wspólny zbiór poziomów
        # na końcach gwarantuje zgodność sąsiednich pasów bez węzłów T.
        poziomy = {i:{Fraction(0),Fraction(1)} for i in range(k)}
        podzialy = []
        for u,v in zew:
            roznica = np.linalg.norm(d[u]-d[v])
            n = max(1, ceil(roznica*(gora-dol)/(4*self.odchylka)))
            # Czworokąt współpłaszczyznowy jest dokładny geometrycznie
            # bez podziału, niezależnie od parametryzacji biliniowej.
            normalna = np.cross(spod[v]-spod[u],wierzch[u]-spod[u])
            norma = np.linalg.norm(normalna)
            if norma>1e-15 and abs((wierzch[v]-spod[u])@normalna)/norma<=min(1e-10,self.odchylka/100):
                n=1
            if n>128:
                raise ValueError('Przekroczono limit podziału warstwy.')
            poziom = tuple(Fraction(j,n) for j in range(n+1))
            poziomy[u].update(poziom); poziomy[v].update(poziom)
            podzialy.append((u,v,poziom))
        if sum(map(len,poziomy.values()))+sum(len(q)-1 for _,_,q in podzialy)>200000:
            raise ValueError('Przekroczono limit podziału warstwy.')
        w=list(np.vstack((spod,wierzch))); indeks={}
        for i,poziom in poziomy.items():
            indeks[i,Fraction(0)]=i; indeks[i,Fraction(1)]=i+k
            for h in sorted(poziom-{Fraction(0),Fraction(1)}):
                indeks[i,h]=len(w); w.append(spod[i]+float(h)*(wierzch[i]-spod[i]))
        f=[]
        for u,v,z in trojkaty:
            f.extend([(z,v,u),(u+k,v+k,z+k)])
        for u,v,poziom in podzialy:
            for a,b in zip(poziom,poziom[1:]):
                # Dodatkowe punkty na pionowych krawędziach są współliniowe.
                # Symetryczny środek czterech narożników zachowuje objętość.
                prawa=sorted(h for h in poziomy[v] if a<=h<=b)
                lewa=sorted((h for h in poziomy[u] if a<=h<=b),reverse=True)
                ids=[indeks[u,a],*[indeks[v,h] for h in prawa],*[indeks[u,h] for h in lewa[:-1]]]
                narozniki=(indeks[u,a],indeks[v,a],indeks[v,b],indeks[u,b])
                i=len(w); w.append(np.mean([w[q] for q in narozniki],axis=0))
                f.extend((q,r,i) for q,r in zip(ids,ids[1:]+ids[:1]))
        m=trimesh.Trimesh(w,f,process=False)
        m.remove_unreferenced_vertices()
        oczekiwana=0.
        for s,pole in pola_scian.items():
            x,y=[q for i,q in enumerate(self.polowy) if i!=self.os_sciany[s]]
            oczekiwana += pole*((gora-dol)+(1/x+1/y)*(gora**2-dol**2)/2+(gora**3-dol**3)/(3*x*y))
        # Kontrolujemy błąd względem objętości ciągłego odwzorowania.
        if not m.is_volume or not np.isclose(m.volume,oczekiwana,rtol=1e-7,atol=1e-8):
            raise ValueError(f'Nieszczelna warstwa lub nadmierny błąd objętości: {m.is_volume}, {m.volume}, {oczekiwana}.')
        return m


def przygotuj_prostopadloscian(xyz, sciany, *, szczelina=.2, priorytety=None, szwy=(), odchylka=.01):
    """Obsługuje obrócony prostopadłościan: 8 wierzchołków, 6 czworokątów."""
    xyz=np.asarray(xyz,dtype=float)
    if (xyz.shape!=(8,3) or not np.isfinite(xyz).all() or len(sciany)!=6
            or any(len(ids)!=4 for ids in sciany.values())
            or not isfinite(szczelina) or szczelina<=2*SIATKA_MM
            or not isfinite(odchylka) or odchylka<=0):
        raise ValueError('Nieprawidłowy prostopadłościan lub tolerancja.')
    a=rozwin_bez_nakladania(xyz,sciany,priorytety=priorytety,szwy=szwy)
    if a.brzegi:
        raise ValueError('Prostopadłościan nie jest zamknięty.')
    nazwy=sorted(sciany)
    n=np.array([a.ramy[s].normalna for s in nazwy])
    osie=[]
    for v in n:
        if not any(abs(v@u)>1-1e-9 for u in osie): osie.append(v)
    osie=np.array(osie)
    if osie.shape!=(3,3) or not np.allclose(osie@osie.T,np.eye(3),atol=1e-9):
        raise ValueError('Ściany nie są prostopadłe parami.')
    c=xyz.mean(axis=0); lokalne=(xyz-c)@osie.T
    polowy=np.max(np.abs(lokalne),axis=0)
    if (min(polowy)<=TOL_MM or not np.allclose(np.abs(lokalne),polowy,rtol=0,atol=TOL_MM)
            or len(set(map(tuple,np.sign(lokalne))))!=8):
        raise ValueError('Wierzchołki nie tworzą prostopadłościanu.')
    d=np.array([a.ramy[s].normalna@xyz[sciany[s][0]] for s in nazwy])
    if np.max(xyz@n.T-d)>TOL_MM or np.min(d-n@c)<=TOL_MM:
        raise ValueError('Normalne nie są skierowane na zewnątrz.')
    os_sciany={s:int(np.argmax(np.abs(n[i]@osie.T))) for i,s in enumerate(nazwy)}
    if sorted(os_sciany.values())!=[0,0,1,1,2,2]:
        raise ValueError('Brak par przeciwległych ścian.')
    domeny=domeny_atlasu(xyz,sciany,a,n,d,szczelina)
    return AtlasProstopadloscianu(a,c,osie,polowy,domeny,os_sciany,odchylka)
