# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Zadanie dla procesu roboczego i zapis wyniku w dokumencie — bez Qt i bez GUI.

Używane przez panel (asynchronicznie, QProcess) oraz przez skrypty i próby automatyczne
w FreeCAD (synchronicznie, uruchom_sync / naloz_relief). Dzięki temu oba tory tworzą
relief tym samym kodem.
"""
import os
import sys
import json
import shutil
import tempfile
import subprocess
from pathlib import Path

import FreeCAD as App

from . import obiekt
from .komunikaty import QT_TRANSLATE_NOOP
from .jezyki import translate

WERSJA = '1.2.0-rc.1'
KATALOG = Path(__file__).resolve().parent
ROBOCZE = ('sciany', 'brep', 'sciezki_cad', 'wersja_python', 'sciany_wybrane', 'regiony', 'tryb', 'numer_sciany')


def interpreter():
    """Python zgodny z FreeCAD (proces roboczy importuje FreeCAD/Part do teselacji BREP)."""
    exe = 'python.exe' if os.name == 'nt' else 'python3'
    home = Path(App.getHomePath())
    for f in (Path(sys.executable).parent / exe, home / 'bin' / exe, home / exe, Path(sys.prefix) / exe, Path(sys.prefix) / 'bin' / exe):
        if f.is_file():
            return str(f), []
    for nazwa in (('python.exe', 'py.exe') if os.name == 'nt' else ('python3', 'python')):
        f = shutil.which(nazwa)
        if f:
            return f, ['-3'] if nazwa == 'py.exe' else []
    return '', []


def parametry_do_zapisu(p):
    """Ustawienia wzoru bez danych roboczych procesu (siatki, ścieżek, BREP)."""
    return {k: v for k, v in p.items() if k not in ROBOCZE}


def przygotuj_sciane(obj, nazwa, p, katalog, zgodnosc=False):
    """nazwa: 'FaceN' (jedna ściana) albo słownik {'FaceN': parametry} (wiele ścian)."""
    from . import geometria_cad
    s = obiekt.ksztalt_globalny(obj)
    if isinstance(nazwa, dict):
        numer = {int(n[4:]) - 1: u for n, u in nazwa.items()}
        p['sciany_wybrane'] = {str(k): v for k, v in numer.items()}
    else:
        numer = int(nazwa[4:]) - 1
        p['numer_sciany'] = numer
    p['tryb'] = 'powierzchnia'
    if zgodnosc:
        geometria_cad.przygotuj(s, numer, p)
        return
    plik = Path(katalog) / 'zrodlo.brep'
    s.exportBrep(str(plik))
    home = Path(App.getHomePath())
    sciezki = [str(home), str(home / 'bin'), str(home / 'lib'), str(home / 'Mod' / 'Part'), str(home / 'Library' / 'bin'),
               str(Path(sys.executable).parent), *sys.path]
    p.update(brep=str(plik), wersja_python=list(sys.version_info[:2]), sciezki_cad=list(dict.fromkeys(str(x) for x in sciezki if x)))


SCHEMAT_OPISU = 1
UWAGA_OPISU = ('Wartości zadane w Surface Studio; wysokość nie jest pomiarem chropowatości Ra/Rz ani gwarantowaną głębokością. '
               'Nie przypisano normy (DIN/ISO) — oznaczenie na rysunku wymaga decyzji konstruktora.')


_TLUMACZ_PL = []


def _po_polsku(tekst):
    """Polska nazwa niezależnie od języka panelu: plik QM (pl), słowniki ornamentów, a w braku — angielska."""
    from .wzory_ornamenty import TLUMACZENIA as t1
    from .wzory_p11m import TLUMACZENIA as t2
    from .wzory_p12 import TLUMACZENIA as t3
    from .wzory_p12_w2 import TLUMACZENIA as t4
    from .wzory_p12_w3 import TLUMACZENIA as t5
    for slownik in (t5, t4, t3, t2, t1):
        if tekst in slownik:
            return slownik[tekst]
    try:
        from PySide import QtCore
        if not _TLUMACZ_PL:
            tl = QtCore.QTranslator()
            from .jezyki import TLUMACZENIA
            _TLUMACZ_PL.append(tl if tl.load(str(TLUMACZENIA / 'SurfaceStudio_pl.qm')) else None)
        tl = _TLUMACZ_PL[0]
        return (tl.translate('SurfaceStudio', tekst) or tekst) if tl is not None else tekst
    except Exception:
        return tekst


def _nazwy_wzoru(kod):
    """(nazwa EN, nazwa PL, rodzina EN, rodzina PL) — dane niezależne od języka panelu."""
    from . import wzory
    for grupa, pozycje in wzory.KATALOG.items():
        for k, en in pozycje:
            if k == kod:
                return en, _po_polsku(en), grupa, _po_polsku(grupa)
    return kod, kod, '', ''


def opis_powierzchni(wpisy, info=None, zrodlo=None):
    """Metadane powierzchni dla rysunku (TechDraw Studio): co, gdzie, wartości zadane i zastosowane.

    Wersjonowane (schemat), czytelne bez Surface Studio. Zastosowane = po dopasowaniu do limitu siatki
    (info['dopasowanie'] z procesu roboczego). Brak danych jest jawny (None), bez domysłów."""
    from . import wzory, moletowanie
    info = info or {}
    zmiany = {}
    for nazwa, klucz, przed, po in info.get('dopasowanie') or ():
        zmiany.setdefault(nazwa or '*', {})[klucz] = po
    sciany = []
    for nazwa in sorted(wpisy or {}, key=lambda n: int(n[4:]) if n[4:].isdigit() else 0):
        p = dict(wpisy[nazwa].get('parametry') or {})
        kod = p.get('wzor', '')
        en, pl, rodzina_en, rodzina_pl = _nazwy_wzoru(kod)
        zadane = {k: (float(p[k]) if isinstance(p.get(k), (int, float)) else None)
                  for k in ('podzialka', 'amplituda', 'krok', 'margines', 'skos', 'pochylenie')}
        zm = {**zmiany.get('*', {}), **zmiany.get(nazwa, {})}
        pod = float(zm.get('podzialka', zadane['podzialka'] or 0)) or None
        krok_user = float(zm.get('krok', zadane['krok'] or 0)) or None
        krok = (min(krok_user, pod / wzory.probki(p)) if pod and krok_user else None)
        wpis = dict(sciana=nazwa, wzor=kod, nazwa=dict(pl=pl, en=en), rodzina=dict(kod=rodzina_en, pl=rodzina_pl, en=rodzina_en),
                    kierunek=p.get('kierunek'), moletowanie=kod in moletowanie.TYPY,
                    zadane=dict(podzialka_mm=zadane['podzialka'], wysokosc_mm=zadane['amplituda'], krok_siatki_mm=zadane['krok'],
                                wybieg_mm=zadane['margines'], obrot_deg=zadane['skos'], pochylenie_deg=zadane['pochylenie']),
                    zastosowane=dict(podzialka_mm=round(pod, 4) if pod else None, krok_siatki_mm=round(krok, 4) if krok else None,
                                     dopasowano=bool(zm)),
                    zakres=dict(pas_od=p.get('strefa_od', 0), pas_do=p.get('strefa_do', 1), strefy=len(p.get('strefy') or ()),
                                maska=bool(p.get('maska') or p.get('maska_szkic')), drugi_wzor=p.get('wzor2') or None))
        molet = (info.get('molet_scian') or {}).get(nazwa)
        if molet:
            wpis['zastosowane'].update(liczba_zebow=molet.get('liczba_zebow'), podzialka_rzeczywista_mm=molet.get('podzialka_rzeczywista'),
                                       glebokosc_zeba_mm=molet.get('glebokosc'))
        if kod in ('mapa', wzory.wzory_p12.OBRAZ_SCIANA):
            wpis['obraz'] = dict(plik=(p.get('mapa_zrodlo') or {}).get('plik'), cala_sciana=kod == wzory.wzory_p12.OBRAZ_SCIANA)
        podpis = wpisy[nazwa].get('podpis') or {}
        wpis['geometria'] = dict(typ=podpis.get('typ'), pole_mm2=podpis.get('pole'), topo=podpis.get('topo'))
        sciany.append(wpis)
    wynik = dict(schemat=SCHEMAT_OPISU, wersja_surface=WERSJA, jednostki='mm', sciany=sciany,
                 trojkaty=info.get('trojkaty'), rozciagniecie_maks=info.get('rozciagniecie'), uwaga=UWAGA_OPISU)
    if zrodlo is not None:
        wynik['zrodlo'] = dict(nazwa=zrodlo.Name, etykieta=zrodlo.Label)
    return wynik


def zapisz_wlasciwosci(obj, parametry, zrodlo=None, wpisy=None, podpis='', info=None):
    """Właściwości wyniku: parametry, wersja; dla reliefu — źródło, ściany, podpis bryły i opis powierzchni."""
    for nazwa, typ in (('ParametryJSON', 'App::PropertyString'), ('WersjaSurfaceStudio', 'App::PropertyString')):
        if not hasattr(obj, nazwa):
            obj.addProperty(typ, nazwa, 'Surface Studio')
            obj.setEditorMode(nazwa, 1)
    obj.ParametryJSON = json.dumps(parametry, ensure_ascii=False)
    obj.WersjaSurfaceStudio = WERSJA
    if not hasattr(obj, 'OpisPowierzchniJSON'):
        obj.addProperty('App::PropertyString', 'OpisPowierzchniJSON', 'Surface Studio')
    obj.setEditorMode('OpisPowierzchniJSON', 1)
    sciany = wpisy if wpisy else {'Face0': dict(parametry=parametry)}   # bryła samodzielna: jeden wpis bez ściany źródła
    obj.OpisPowierzchniJSON = json.dumps(opis_powierzchni(sciany, info, zrodlo), ensure_ascii=False)
    if zrodlo is None:
        return
    for nazwa, typ in (('Zrodlo', 'App::PropertyLink'), ('ScianyJSON', 'App::PropertyString')):
        if not hasattr(obj, nazwa):
            obj.addProperty(typ, nazwa, 'Surface Studio')
    obj.setEditorMode('ScianyJSON', 1)
    obj.Zrodlo = zrodlo
    obj.ScianyJSON = json.dumps(wpisy, ensure_ascii=False)
    if hasattr(obj, 'ScianaZrodlowa'):
        obj.ScianaZrodlowa = ''   # relief z 0.4 przeszedł na zapis wielu ścian
    if obiekt.jest_parametryczny(obj):
        obj.PodpisZrodla = podpis
        obj.Nieaktualny, obj.Status = False, translate('SurfaceStudio', 'Up to date')


def uruchom_sync(p, katalog, limit=600):
    """Proces roboczy synchronicznie (skrypty, próby): ścieżka wyniku STL i opis z ostatniego wiersza."""
    katalog = Path(katalog)
    (katalog / 'parametry.json').write_text(json.dumps(p), encoding='utf-8')
    wynik = katalog / 'wynik.stl'
    exe, argumenty = interpreter()
    proces = subprocess.run([exe, *argumenty, str(KATALOG / 'silnik.py'), str(katalog / 'parametry.json'), str(wynik)],
                            capture_output=True, text=True, timeout=limit)
    if proces.returncode != 0 or not wynik.is_file():
        raise RuntimeError((proces.stderr.strip().splitlines() or [QT_TRANSLATE_NOOP('SurfaceStudio', 'The worker process did not create a file.')])[-1])
    linie = [w for w in proces.stdout.splitlines() if w.startswith('{') and '"trojkaty"' in w]
    return wynik, (json.loads(linie[-1]) if linie else {})


def naloz_relief(zrodlo, wpisy, wspolne, relief=None, limit=600):
    """Relief na ścianach wpisy = {FaceN: {'parametry': {...}, 'podpis': {...}}} — synchronicznie.

    wspolne: ustawienia nienależące do ściany (kontrola_przeciec, eksport_3mf…). Zwraca relief."""
    import Mesh
    doc = zrodlo.Document
    p = dict(wspolne)
    p.setdefault('wzor', next(iter(wpisy.values()))['parametry']['wzor'])
    p.setdefault('kierunek', 'wypukly')
    podpis = obiekt.podpis_zrodla(obiekt.ksztalt_globalny(zrodlo))
    with tempfile.TemporaryDirectory(prefix='surface_studio_') as katalog:
        przygotuj_sciane(zrodlo, {n: w['parametry'] for n, w in wpisy.items()}, p, katalog)
        stl, info = uruchom_sync(p, katalog, limit)
        siatka = Mesh.Mesh(str(stl))
    doc.openTransaction('Surface Studio — relief')
    try:
        nowy = relief is None
        if nowy:
            relief = obiekt.utworz_relief(doc)
            relief.Label = 'Relief — ' + zrodlo.Label   # etykieta jak w panelu przed tłumaczeniem (skrypty)
        elif not obiekt.jest_parametryczny(relief):
            relief = obiekt.przenies_relief(doc, relief)
        relief.Mesh = siatka
        zapisz_wlasciwosci(relief, parametry_do_zapisu(p), zrodlo, wpisy, podpis, info)
        if nowy:
            relief.DostepDoScian = True
        obiekt.zastosuj_aktywnosc(relief)
        doc.recompute()
        doc.commitTransaction()
    except Exception:
        doc.abortTransaction()
        raise
    return relief


def aktualizuj_sync(relief, wspolne=None, limit=600):
    """Aktualizacja reliefu po zmianie bryły (skrypty, próby) — jak polecenie Aktualizuj relief."""
    wpisy = obiekt.dopasuj_wpisy(relief.Zrodlo, obiekt.wpisy_reliefu(relief))
    return naloz_relief(relief.Zrodlo, wpisy, wspolne or json.loads(relief.ParametryJSON or '{}'), relief, limit)
