# SPDX-License-Identifier: MIT
"""Wspólny punkt wejścia generatorów obrotowych. Bez zależności od Qt/FreeCAD."""
from dataclasses import dataclass
from math import isfinite, pi, cos
import numpy as np
import trimesh
from atlas_walca import walec_y
from atlas_stozka import stozek_y
from atlas_zaokraglenia import ProfilObrotowy, wzor_zaokraglony
from teselacja_y import ParametryTeselacji


@dataclass(frozen=True)
class UstawieniaWarstwy:
    dol_mm: float = 0.
    maks_zmiana: float = .1
    maks_odksztalcenie: float = .25
    odchylka_mm: float = .04
    limit_komorek: int = 2000
    limit_trojkatow: int = 400000

    def __post_init__(self):
        if (not all(map(isfinite,(self.dol_mm,self.maks_zmiana,self.maks_odksztalcenie,self.odchylka_mm)))
                or not 0<=self.maks_zmiana<1 or not 0<=self.maks_odksztalcenie<1
                or self.odchylka_mm<=0 or type(self.limit_komorek) is not int or self.limit_komorek<1
                or type(self.limit_trojkatow) is not int or self.limit_trojkatow<1):
            raise ValueError('Nieprawidłowe ustawienia warstwy.')


@dataclass(frozen=True)
class WynikPowierzchni:
    obiekty: tuple[tuple[str,int,trimesh.Trimesh], ...]
    podzialka_mm: float
    okresy: int
    skala_min: float
    skala_max: float
    pokrycie: float
    rodzaj_pokrycia: str
    odchylka_mm: float
    trojkaty: int


def generuj_obrotowa(rodzaj, wymiary, wzor=ParametryTeselacji(), ustawienia=UstawieniaWarstwy()):
    """Wymiary: walec (r,H), stożek ścięty (r0,r1,H), łuk (r,H,R,kąt).

    Pokrycie walca i stożka dotyczy pola neutralnego, łuku układu UV.
    Wynik sprawdza zamknięcie siatek, nie pełne kolizje; brak eksportu i GUI.
    Nie przyjmuje dodatkowych argumentów, których generator nie obsługuje.
    """
    u=ustawienia
    liczby={'walec':2,'stozek':3,'zaokraglenie':4}
    if rodzaj not in liczby or len(wymiary)!=liczby[rodzaj] or not all(map(isfinite,wymiary)):
        raise ValueError('Nieprawidłowy rodzaj lub wymiary powierzchni.')
    kw=dict(dol=u.dol_mm,maks_zmiana=u.maks_zmiana,odchylka=u.odchylka_mm,
            limit_komorek=u.limit_komorek,limit_trojkatow=u.limit_trojkatow)
    if rodzaj=='walec':
        from atlas_walca import dopasuj_obwod
        r,H=wymiary
        d=dopasuj_obwod(r,wzor.podzialka,u.maks_zmiana)
        k=d.podzialka/wzor.podzialka
        lo=k*min(1.,1+u.dol_mm/r); hi=k*max(1.,1+(u.dol_mm+wzor.grubosc)/r)
        if max(abs(lo-1),abs(hi-1))>u.maks_odksztalcenie+1e-12:
            raise ValueError('Odkształcenie wzoru przekracza limit.')
        ob,d,pole,n=walec_y(r,H,wzor,**kw)
        podzialka,okresy,blad=d.podzialka,d.okresy,(r+u.dol_mm+wzor.grubosc)*(1-cos(pi/n))
    elif rodzaj=='stozek':
        ob,d,r=stozek_y(*wymiary,wzor,maks_odksztalcenie=u.maks_odksztalcenie,**kw)
        lo,hi=d.skala_wzoru_min,d.skala_wzoru_max
        podzialka,okresy,blad=d.obwod.podzialka,d.obwod.okresy,r['granica_bledu_mm']
        pole=r['pokrycie']
    else:
        ob,r=wzor_zaokraglony(ProfilObrotowy(*wymiary),wzor,maks_odksztalcenie=u.maks_odksztalcenie,**kw)
        lo,hi=r['skale']; podzialka,okresy,blad=r['podzialka_mm'],r['okresy'],r['granica_bledu_mm']
        pole=r['pokrycie_uv']
    n=sum(len(m.faces) for _,_,m in ob)
    if (not ob or n>u.limit_trojkatow or not all(m.is_volume for _,_,m in ob)
            or not np.isfinite([lo,hi,pole,blad,podzialka]).all() or blad>u.odchylka_mm+1e-8):
        raise ValueError('Wynik generatora nie przeszedł kontroli podstawowej.')
    return WynikPowierzchni(tuple(ob),podzialka,okresy,lo,hi,pole,
                            'UV' if rodzaj=='zaokraglenie' else 'neutralne',blad,n)
