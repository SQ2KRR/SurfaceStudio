# SPDX-License-Identifier: MIT
"""Jawna regeneracja samodzielnych struktur; bez zmiany modelu źródłowego."""
from dataclasses import dataclass
import json
from hashlib import sha256
from math import degrees
if __package__:
    from .formularz_struktur import WYMIARY, PALETA, zadanie
    from .podpis_struktur import podpis_czesci
    from .zrodlo_struktur import sprawdz_zrodlo
else:
    from formularz_struktur import WYMIARY, PALETA, zadanie
    from podpis_struktur import podpis_czesci
    from zrodlo_struktur import sprawdz_zrodlo

ZNACZNIK = 'SurfaceStudioStructureV1'
WERSJA_PODPISU = 'v1:'


def odtworz_formularz(d):
    """Odtwarza dokładnie obsługiwane zadanie, nie pomija nieznanych ustawień."""
    if d.get('schemat')==3:
        if set(d)!={'schemat','zadanie','zrodlo'} or not isinstance(d['zrodlo'],dict) or not isinstance(d['zadanie'],dict):
            raise ValueError('Invalid linked structure.')
        z=d['zrodlo']; q=d['zadanie']
        if 'rodzaj' in z:
            if __package__:
                from .zrodlo_obrotowe import sprawdz_migawke
            else:
                from zrodlo_obrotowe import sprawdz_migawke
            sprawdz_migawke(z)
            if q.get('schemat')!=2 or q.get('rodzaj')!=z['rodzaj'] or q.get('wymiary')!=z['wymiary']:
                raise ValueError('Invalid linked rotational structure.')
        elif q.get('rodzaj')!='plytka' or q.get('schemat')!=1:
            raise ValueError('Invalid linked planar structure.')
        return odtworz_formularz(q)
    r=d['rodzaj']; s=d['schemat']; p=dict(d['wzor'])
    w=d['wymiary_mm' if s==1 else 'wymiary']
    if len(w)!=len(WYMIARY[r]): raise ValueError('Invalid dimensions.')
    wym={f.klucz:degrees(v) if f.jednostka=='deg' else v for f,v in zip(WYMIARY[r],w)}
    profil=p.pop('rodzaj','y')
    opcje=dict(profil=profil,paleta=tuple(d.get('paleta',PALETA)),kat=degrees(d.get('kat_rad',0.)),
               faza=tuple(d.get('faza_mm',[0.,0.])),cale=d.get('cale',False),
               limit=d.get('limit_trojkatow',d.get('ustawienia',{}).get('limit_trojkatow',400000)))
    if 'maks_skala' in d: opcje['maks_skala']=d['maks_skala']
    now=zadanie(r,wym,p,**opcje)
    # Kąt w stopniach może dać śladową różnicę po powrocie do radianów.
    if s==1 and abs(now['kat_rad']-d.get('kat_rad',0.))<1e-12: now['kat_rad']=d.get('kat_rad',0.)
    if now!=d: raise ValueError('Unsupported saved parameters.')
    return r,wym,p,opcje


@dataclass(frozen=True)
class Stan:
    nazwa: str
    parametry: str
    czesci: tuple
    podpisy: tuple


def stan(grupa):
    if getattr(grupa,'TypStruktury','')!=ZNACZNIK: raise ValueError('Not a managed structure.')
    return Stan(grupa.Name,grupa.ParametryJSON,tuple(o.Name for o in grupa.Group),
                tuple(podpis_czesci(o) for o in grupa.Group))


def podpis_grupy(grupa):
    """Manifest zapisany w dokumencie: parametry, członkostwo i geometria."""
    s=stan(grupa)
    dane=json.dumps([s.parametry,list(zip(s.czesci,s.podpisy))],ensure_ascii=True,separators=(',',':'))
    return WERSJA_PODPISU+sha256(dane.encode('utf-8')).hexdigest()


def sprawdz_trwaly(grupa):
    """Brak manifestu nie oznacza zgody na nadpisanie starszej struktury."""
    zapisany=getattr(grupa,'PodpisStruktury',None)
    if not isinstance(zapisany,str) or not zapisany.startswith(WERSJA_PODPISU):
        raise ValueError('Structure has no supported saved signature. Create a new copy.')
    if zapisany!=podpis_grupy(grupa):
        raise ValueError('Structure changed since generation. Create a new copy.')


def zapisz_podpis(grupa):
    if 'PodpisStruktury' not in grupa.PropertiesList:
        grupa.addProperty('App::PropertyString','PodpisStruktury','Surface Studio')
        grupa.setEditorMode('PodpisStruktury',1)
    grupa.PodpisStruktury=podpis_grupy(grupa)


def sprawdz_wiazanie(grupa, stare, nowe, *, aktualizuj=False):
    """Zmiana migawki wymaga jawnego wyboru ściany tego samego obiektu."""
    if stare is None or nowe is None:
        if stare!=nowe: raise ValueError('Source binding cannot be replaced.')
        return
    link=getattr(grupa,'ZrodloStruktury',None)
    if not link or link[0] is None or link[0].Name!=stare['nazwa'] or tuple(link[1])!=(stare['sciana'],):
        raise ValueError('Source link changed.')
    if stare!=nowe and (not aktualizuj or stare['nazwa']!=nowe['nazwa'] or stare.get('rodzaj')!=nowe.get('rodzaj')):
        raise ValueError('Source binding cannot be replaced.')


def zapisz(doc, czesci, parametry, fabryka, poprzedni=None, *, aktualizuj_zrodlo=False, raport=None):
    """Atomowe wstawienie lub wymiana własnych części; odmowa przy obcych odwołaniach."""
    odtworz_formularz(parametry)
    if not czesci: raise ValueError('Empty result.')
    dane=json.dumps(parametry,ensure_ascii=False,allow_nan=False,sort_keys=True)
    grupa=None; stare=[]
    zrodlo=parametry.get('zrodlo') if parametry.get('schemat')==3 else None
    ob_zrodla=sprawdz_zrodlo(doc,zrodlo) if zrodlo is not None else None
    if poprzedni is not None:
        grupa=doc.getObject(poprzedni.nazwa)
        if grupa is None or stan(grupa)!=poprzedni: raise ValueError('Structure changed during calculation.')
        sprawdz_trwaly(grupa)
        stare_parametry=json.loads(grupa.ParametryJSON)
        sprawdz_wiazanie(grupa,stare_parametry.get('zrodlo'),zrodlo,aktualizuj=aktualizuj_zrodlo)
        stare=list(grupa.Group)
        for ob in stare:
            if (getattr(ob,'TypStruktury','')!=ZNACZNIK or ob.TypeId!='Mesh::Feature'
                    or any(x.Name!=grupa.Name for x in ob.InList)):
                raise ValueError('A structure part has external references or is not managed.')
    # Konstruuj siatki przed transakcją, aby błąd nie dotykał dokumentu.
    siatki=[fabryka([tuple(c.wierzcholki[i] for i in t) for t in c.trojkaty]) for c in czesci]
    doc.openTransaction('Surface Studio — structures')
    try:
        if grupa is None:
            grupa=doc.addObject('App::DocumentObjectGroup','SurfaceStructure')
            grupa.addProperty('App::PropertyString','TypStruktury','Surface Studio'); grupa.TypStruktury=ZNACZNIK
            grupa.addProperty('App::PropertyString','ParametryJSON','Surface Studio')
            grupa.setEditorMode('TypStruktury',1); grupa.setEditorMode('ParametryJSON',1)
        if ob_zrodla is not None and poprzedni is None:
            grupa.addProperty('App::PropertyLinkSub','ZrodloStruktury','Surface Studio')
            grupa.ZrodloStruktury=(ob_zrodla,[zrodlo['sciana']])
            grupa.setEditorMode('ZrodloStruktury',1)
        if ob_zrodla is not None and poprzedni is not None and aktualizuj_zrodlo:
            grupa.ZrodloStruktury=(ob_zrodla,[zrodlo['sciana']])
        for c,m in zip(czesci,siatki):
            ob=doc.addObject('Mesh::Feature','StructurePart')
            ob.addProperty('App::PropertyString','TypStruktury','Surface Studio'); ob.TypStruktury=ZNACZNIK
            ob.setEditorMode('TypStruktury',1); ob.Label=c.nazwa; ob.Mesh=m; ob.ViewObject.ShapeColor=c.kolor
            grupa.addObject(ob)
        for ob in stare:
            grupa.removeObject(ob); doc.removeObject(ob.Name)
        grupa.ParametryJSON=dane
        if raport is not None:
            if 'RaportWynikuJSON' not in grupa.PropertiesList:
                grupa.addProperty('App::PropertyString','RaportWynikuJSON','Surface Studio')
                grupa.setEditorMode('RaportWynikuJSON',1)
            grupa.RaportWynikuJSON=json.dumps({k:raport[k] for k in ('elementy','trojkaty','dopasowanie_limitu','dolna_granica_odleglosci_mm','pomiar_odstepu','styki','kompensacja_luzu','zgiecia_przestrzenne','kontrola_warstwy','kontrola_podloza') if k in raport},ensure_ascii=False,allow_nan=False,sort_keys=True)
        doc.recompute()
        zapisz_podpis(grupa)
        doc.commitTransaction()
        return grupa
    except Exception:
        doc.abortTransaction(); raise
