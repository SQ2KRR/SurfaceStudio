# SPDX-License-Identifier: MIT
"""Dane formularza P11a, niezależne od Qt i bibliotek geometrycznych."""
from dataclasses import dataclass, asdict
from math import isfinite, radians
import re

@dataclass(frozen=True)
class Pole:
    klucz: str
    etykieta: str
    domyslne: float
    minimum: float
    maksimum: float
    jednostka: str = 'mm'

WYMIARY={
    'plytka':(Pole('x','Width',30,2,300),Pole('y','Height',24,2,300)),
    'prostopadloscian':(Pole('x','Width',30,2,300),Pole('y','Depth',20,2,300),Pole('z','Height',12,2,300)),
    'walec':(Pole('r','Radius',12,.1,150),Pole('h','Height',18,2,300)),
    'stozek':(Pole('r0','Bottom radius',12,.1,150),Pole('r1','Top radius',14,.1,150),Pole('h','Height',12,2,300)),
    'zaokraglenie':(Pole('r','Radius',12,.1,150),Pole('h','Straight length',7,.1,300),Pole('a','Fillet radius',8,.1,150),Pole('kat','Fillet angle',20.05,.1,90,'deg')),
    'splot_trojkierunkowy':(Pole('x','Width',30,2,300),Pole('y','Height',24,2,300)),
    'petle':(Pole('r','Loop radius',6,.1,150),),
    'luski':(Pole('x','Width',30,2,300),Pole('y','Height',24,2,300)),
    'kolczuga':(Pole('r','Loop radius',4,.1,150),Pole('nx','Columns',3,2,6,'count'),Pole('ny','Rows',3,2,6,'count')),
    'koszyk':(Pole('bok','Neutral cube side',20,1,300),),
    'przeplot_y':(Pole('nx','Columns',4,1,12,'count'),Pole('ny','Rows',4,1,12,'count')),
    'przeplot_y_giety':(Pole('nx','Columns',4,1,12,'count'),Pole('ny','Rows',4,1,12,'count'),
        Pole('r','Bend radius',8,.1,150),Pole('kat1','First bend angle',90,-90,90,'deg'),
        Pole('kat2','Second bend angle',-90,-90,90,'deg'),Pole('odstep','Distance between bends',4,0,100)),
    'siec_y':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count')),
    'siec_y_gieta':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count'),
        Pole('r','Bend radius',12,.1,150),Pole('kat1','First bend angle',90,-90,90,'deg'),
        Pole('kat2','Second bend angle',-90,-90,90,'deg'),Pole('odstep','Distance between bends',4,0,100)),
    'gesty_ciagly_y':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count')),
    'gesty_ciagly_y_giety':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count'),
        Pole('r','Bend radius',8,.1,150),Pole('kat1','First bend angle',90,-90,90,'deg'),
        Pole('kat2','Second bend angle',-90,-90,90,'deg'),Pole('odstep','Distance between bends',4,0,100)),
    'gesty_ciagly_y_wieloosiowy':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count'),
        Pole('r1','First bend radius',20,.1,150),Pole('kat1','First bend angle',30,-90,90,'deg'),
        Pole('r2','Second bend radius',20,.1,150),Pole('kat2','Second bend angle',-25,-90,90,'deg')),
    'intarsja_y':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count')),
    'intarsja_y_gieta':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count'),
        Pole('r','Bend radius',8,.1,150),Pole('kat1','First bend angle',90,-90,90,'deg'),
        Pole('kat2','Second bend angle',-90,-90,90,'deg'),Pole('odstep','Distance between bends',4,0,100)),
    'przeplot_y_podparty':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count')),
    'przeplot_y_podparty_giety':(Pole('nx','Columns',4,2,8,'count'),Pole('ny','Rows',4,2,8,'count'),
        Pole('r','Bend radius',8,.1,150),Pole('kat1','First bend angle',90,-90,90,'deg'),
        Pole('kat2','Second bend angle',-90,-90,90,'deg'),Pole('odstep','Distance between bends',4,0,100)),
    'lancuch':(Pole('r','Loop radius',4,.1,150),Pole('n','Links',5,2,20,'count')),
}
NAZWY={'plytka':'Flat panel','prostopadloscian':'Cuboid','walec':'Cylinder','stozek':'Truncated cone',
       'zaokraglenie':'Rounded profile','splot_trojkierunkowy':'Triaxial weave','petle':'Interlaced loops','lancuch':'Chain','luski':'Overlapping scales','kolczuga':'Linked ring mesh','koszyk':'Closed cube basket','przeplot_y':'Interwoven Y','przeplot_y_giety':'Bent interwoven Y','siec_y':'Continuous Y networks','siec_y_gieta':'Bent continuous Y networks','gesty_ciagly_y':'Dense linked Y','gesty_ciagly_y_giety':'Bent dense linked Y','gesty_ciagly_y_wieloosiowy':'Multi-axis dense linked Y','intarsja_y':'Y inlay with base','intarsja_y_gieta':'Bent Y inlay with base','przeplot_y_podparty':'Supported interwoven Y','przeplot_y_podparty_giety':'Bent supported interwoven Y'}
WZORY={'y':'Interlocking Y','plaster_miodu':'Honeycomb','inkaski_schodkowy':'Stepped ornament'}
PALETA=('#E52B29','#70CB23','#1688E8')
PLASKIE=('plytka','prostopadloscian')
INTARSJE=('intarsja_y','intarsja_y_gieta')
PODPARTE=('przeplot_y_podparty','przeplot_y_podparty_giety')
ZESPOLY=INTARSJE+PODPARTE
KOLOR_PODLOZA='#62666B'

def paleta_domyslna(rodzaj):
    return (*PALETA,KOLOR_PODLOZA) if rodzaj in ZESPOLY else PALETA


def pola_wzoru(rodzaj):
    if rodzaj not in WYMIARY: raise ValueError('Unknown surface.')
    if rodzaj=='koszyk': return ()
    if rodzaj in PODPARTE:
        return (Pole('podzialka','Pitch',10,.1,100),Pole('szerokosc','Band width',1.6,.01,30),
                Pole('grubosc','Thickness',.9,.05,30),Pole('wysokosc','Weave amplitude',.85,.01,30),
                Pole('grubosc_podloza','Base thickness',2.4,.1,30),Pole('odstep_podloza','Clearance above base',.35,.01,30),
                Pole('margines','Base margin',2,.1,30))
    if rodzaj in INTARSJE:
        return (Pole('podzialka','Pitch',10,.1,100),Pole('zab','Tooth depth',1.65,.01,18),
                Pole('luz','Tile separation',.25,.1,5),Pole('grubosc_podloza','Base thickness',2.4,.1,30),
                Pole('glebokosc','Pocket depth',.8,.05,30),Pole('wystawanie','Raised height',0,0,30),
                Pole('margines','Base margin',2,.1,30))
    if rodzaj in ('gesty_ciagly_y','gesty_ciagly_y_giety','gesty_ciagly_y_wieloosiowy'):
        pola=(Pole('podzialka','Pitch',10,.1,100),Pole('zab','Tooth depth',1.65,.01,18),
                Pole('grubosc','Thickness',.8,.05,30),Pole('luz','Clearance before bending',.25,.01,5),
                Pole('mostek','Bridge width',1,.01,18))
        if rodzaj=='gesty_ciagly_y_giety':
            pola+= (Pole('rezerwa_luzu','Extra clearance allowance (0 = off)',0,0,1),)
        return pola
    if rodzaj in ('siec_y','siec_y_gieta'):
        return (Pole('podzialka','Pitch',16,.1,100),Pole('szerokosc','Band width',.64,.01,30),
                Pole('grubosc','Thickness',.6,.05,30),Pole('luz','Vertical crossing clearance',.3,.01,30))
    if rodzaj in ('przeplot_y','przeplot_y_giety'):
        return (Pole('podzialka','Pitch',10,.1,100),Pole('szerokosc','Band width',1.6,.01,30),
                Pole('grubosc','Thickness',.9,.05,30),Pole('wysokosc','Weave amplitude',.85,.01,30))
    if rodzaj in ('petle','lancuch','kolczuga'): return (Pole('szerokosc','Strand radius',.55,.05,30),Pole('luz','Clearance',.3,.01,30))
    if rodzaj=='luski':
        return (Pole('podzialka','Scale length',8,.1,100),Pole('szerokosc','Scale width',6,.1,100),
                Pole('luz','Clearance',.3,.01,30),Pole('grubosc','Thickness',.6,.05,30))
    s=rodzaj=='splot_trojkierunkowy'
    plaska=rodzaj in PLASKIE
    return (Pole('podzialka','Pitch',6 if s else 8,.1,100),
            Pole('szerokosc','Band width' if s else 'Feature width',1.2,.01,30),
            Pole('luz','Clearance',.25 if plaska else .3,.01,30),
            Pole('grubosc','Thickness',.6 if s else .8 if plaska else .4,.05,30))


def zadanie(rodzaj,wymiary,wzor,*,profil='y',paleta=PALETA,kat=0.,faza=(0.,0.),cale=False,limit=400000,maks_skala=1.):
    if rodzaj not in WYMIARY: raise ValueError('Unknown surface.')
    def sprawdz(pola,dane):
        if set(dane)!={p.klucz for p in pola}: raise ValueError('Missing or unknown field.')
        wynik=[]
        for p in pola:
            x=dane[p.klucz]
            if type(x) not in (int,float) or not isfinite(x) or not p.minimum<=x<=p.maksimum:
                raise ValueError('Parameter outside range: '+p.klucz)
            if p.jednostka=='count':
                if int(x)!=x: raise ValueError('Expected an integer: '+p.klucz)
                x=int(x)
            wynik.append(radians(x) if p.jednostka=='deg' else x)
        return wynik
    wzor=dict(wzor)
    if rodzaj=='gesty_ciagly_y_giety': wzor.setdefault('rezerwa_luzu',0.)
    w=sprawdz(WYMIARY[rodzaj],wymiary); sprawdz(pola_wzoru(rodzaj),wzor)
    if rodzaj=='gesty_ciagly_y_giety' and wzor['rezerwa_luzu']==0: wzor.pop('rezerwa_luzu')
    if type(limit) is not int or not 1<=limit<=400000: raise ValueError('Invalid triangle limit.')
    if type(maks_skala) not in (int,float) or not isfinite(maks_skala) or not 1<=maks_skala<=2:
        raise ValueError('Invalid pattern scale limit.')
    if rodzaj in ZESPOLY and tuple(paleta)==PALETA: paleta=paleta_domyslna(rodzaj)
    if len(paleta)!=len(paleta_domyslna(rodzaj)) or not all(isinstance(x,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',x) for x in paleta):
        raise ValueError('Invalid palette.')
    if rodzaj in PLASKIE:
        if profil not in WZORY or type(cale) is not bool or len(faza)!=2 or not all(isfinite(x) for x in (kat,*faza)):
            raise ValueError('Unsupported planar options.')
        wynik=dict(schemat=1,rodzaj=rodzaj,wymiary_mm=w,wzor=dict(wzor,rodzaj=profil),kat_rad=radians(kat),faza_mm=list(faza),cale=cale,limit_trojkatow=limit)
        if maks_skala>1: wynik['maks_skala']=maks_skala
        if tuple(paleta)!=PALETA: wynik['paleta']=list(paleta)
        return wynik
    if maks_skala!=1 or profil!='y' or kat!=0 or tuple(faza)!=(0.,0.) or cale: raise ValueError('Unsupported surface options.')
    return dict(schemat=2,rodzaj=rodzaj,wymiary=w,wzor=dict(wzor),paleta=list(paleta),ustawienia={'limit_trojkatow':limit})


def opis_formularza(rodzaj):
    """Wersjonowany opis dla warstwy widoku, bez Qt i obliczeń geometrii.

    Etykiety są kluczami tłumaczeń, nie identyfikatorami ustawień.
    Opcje nieobsługiwane przez dany generator nie są oferowane.
    """
    if rodzaj not in WYMIARY:
        raise ValueError('Unknown surface.')
    plaska=rodzaj in PLASKIE
    return {'wersja':1,'rodzaj':rodzaj,'etykieta':NAZWY[rodzaj],
            'grupy':{'wymiary':[asdict(p) for p in WYMIARY[rodzaj]],
                     'wzor':[asdict(p) for p in pola_wzoru(rodzaj)]},
            'opcje':{'profil':dict(WZORY) if plaska else {},
                     'obrot':plaska,'faza':plaska,'cale_elementy':plaska,
                     'paleta':list(paleta_domyslna(rodzaj)),'maks_skala':{'minimum':1,'maksimum':2,'domyslne':1} if plaska else None,'limit_trojkatow':{'minimum':1,'maksimum':400000,'domyslne':400000}}}
