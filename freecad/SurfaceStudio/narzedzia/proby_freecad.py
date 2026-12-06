# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Automatyczne próby Surface Studio w prawdziwym FreeCAD (bez klikania).

Uruchomienie: w FreeCAD menu Makro → Makra… → Proby_SurfaceStudio.FCMacro, albo w konsoli
Pythona FreeCAD:
    from freecad.SurfaceStudio.narzedzia import proby_freecad; proby_freecad.uruchom()
albo bez GUI:  FreeCADCmd -c "from freecad.SurfaceStudio.narzedzia import proby_freecad as p; p.uruchom()"

Każda próba tworzy własne dokumenty w katalogu tymczasowym i zamyka je na końcu; dokumenty
użytkownika nie są dotykane. Wynik: SurfaceStudio-proby.json w katalogu użytkownika FreeCAD
(nic nie jest wysyłane) i podsumowanie w konsoli.
"""
import json
import time
import tempfile
import traceback
from pathlib import Path

import FreeCAD as App
import Part

from .. import obiekt, zadanie

WSPOLNE = dict(kontrola_przeciec=True, eksport_3mf=False)
SCIANA = dict(wzor='romby', kierunek='wypukly', podzialka=2., amplituda=.4, margines=.6, krok=.4)


def nowy_dokument(nazwa):
    doc = App.newDocument(nazwa)
    try:
        doc.UndoMode = 1   # FreeCADCmd: cofanie domyślnie może być wyłączone
    except Exception:
        pass
    return doc


def pad(doc, szer=30., gl=20., wys=10.):
    """Body → szkic prostokąta (bez dołączenia, płaszczyzna XY) → Pad."""
    import Sketcher
    body = doc.addObject('PartDesign::Body', 'Body')
    szkic = body.newObject('Sketcher::SketchObject', 'Sketch')
    rogi = [App.Vector(0, 0, 0), App.Vector(szer, 0, 0), App.Vector(szer, gl, 0), App.Vector(0, gl, 0)]
    for i in range(4):
        szkic.addGeometry(Part.LineSegment(rogi[i], rogi[(i + 1) % 4]))
    for i in range(4):
        szkic.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % 4, 1))
    bryla = body.newObject('PartDesign::Pad', 'Pad')
    bryla.Profile = szkic
    bryla.Length = wys
    doc.recompute()
    return body, szkic, bryla


def gorna_sciana(obj):
    sciany = obj.Shape.Faces
    k = max(range(len(sciany)), key=lambda i: sciany[i].CenterOfMass.z if 'Plane' in type(sciany[i].Surface).__name__ else -1e9)
    return 'Face%d' % (k + 1)


def wpis(obj, nazwa, **zm):
    return {nazwa: dict(parametry=dict(SCIANA, **zm), podpis=obiekt.podpis_sciany(obj.Shape.Faces[int(nazwa[4:]) - 1], obj.Shape, nazwa))}


def zmax(relief):
    return relief.Mesh.BoundBox.ZMax


def sprawdz(warunek, opis):
    if not warunek:
        raise AssertionError(opis)


# ---------------------------------------------------------------- próby

def proba_relief_i_wysokosc(k):
    doc = nowy_dokument('SSProba1')
    _, _, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    sprawdz(obiekt.jest_parametryczny(relief), 'relief nie jest obiektem parametrycznym')
    sprawdz(10.2 < zmax(relief) <= 10.4 + 1e-6, f'wysokość reliefu {zmax(relief):.3f} zamiast ~10,4')
    sprawdz(relief.Mesh.isSolid(), 'siatka nie jest zamknięta')
    return dict(trojkaty=relief.Mesh.CountFacets, zmax=round(zmax(relief), 4)), doc


def proba_zmiana_bryly_i_aktualizacja(k):
    doc = nowy_dokument('SSProba2')
    _, _, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    p.Length = 15
    doc.recompute()
    sprawdz(relief.Nieaktualny, 'po zmianie Pad relief nie jest oznaczony jako nieaktualny')
    relief = zadanie.aktualizuj_sync(relief, WSPOLNE)
    sprawdz(15.2 < zmax(relief) <= 15.4 + 1e-6, f'po aktualizacji zmax {zmax(relief):.3f} zamiast ~15,4')
    sprawdz(not relief.Nieaktualny, 'po aktualizacji relief nadal nieaktualny')
    return dict(zmax_po=round(zmax(relief), 4)), doc


def proba_cofanie(k):
    doc = nowy_dokument('SSProba3')
    _, _, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    przed = relief.Mesh.CountFacets
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p), podzialka=4.), WSPOLNE, relief)
    po = relief.Mesh.CountFacets
    doc.undo()
    sprawdz(relief.Mesh.CountFacets == przed, f'cofnięcie nie przywróciło siatki ({relief.Mesh.CountFacets} ≠ {przed})')
    doc.redo()
    sprawdz(relief.Mesh.CountFacets == po, 'ponowienie nie przywróciło nowej siatki')
    return dict(trojkaty_przed=przed, trojkaty_po=po), doc


def proba_zapis_odczyt(k):
    doc = nowy_dokument('SSProba4')
    _, _, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    relief.AutoAktualizacja = True
    stan = (relief.ScianyJSON, relief.PodpisZrodla, relief.Mesh.CountFacets, relief.Name, relief.Label)
    plik = str(Path(k) / 'proba.FCStd')
    doc.saveAs(plik)
    App.closeDocument(doc.Name)
    doc = App.openDocument(plik)
    r = doc.getObject(stan[3])
    sprawdz(r is not None and obiekt.jest_parametryczny(r), 'po otwarciu relief nie ma proxy Surface Studio')
    sprawdz((r.ScianyJSON, r.PodpisZrodla, r.Mesh.CountFacets, r.Label) == (stan[0], stan[1], stan[2], stan[4]), 'właściwości po otwarciu różne')
    sprawdz(r.AutoAktualizacja and r.Zrodlo is not None, 'utracono AutoAktualizacja lub łącze do bryły')
    r.Proxy.execute(r)
    sprawdz(not r.Nieaktualny, 'relief po otwarciu fałszywie nieaktualny')
    return dict(plik_kb=round(Path(plik).stat().st_size / 1024)), doc


def proba_kopia_i_usuniecie_bryly(k):
    doc = nowy_dokument('SSProba5')
    body, _, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    kopia = doc.copyObject(relief, False)
    sprawdz(obiekt.jest_parametryczny(kopia), 'kopia reliefu bez proxy')
    relief.Label = 'Zmieniona nazwa'
    p.Label = 'Inna bryła'
    sprawdz(obiekt.znajdz_relief(p) is not None, 'zmiana etykiet zerwała powiązanie')
    # Body usuwamy razem z zawartością (samo Body zostawiłoby Pad bez rodzica).
    for nazwa in [o.Name for o in body.Group] + [body.Name]:
        if doc.getObject(nazwa) is not None:
            doc.removeObject(nazwa)
    doc.recompute()
    relief.Proxy.execute(relief)
    sprawdz(relief.Nieaktualny, 'po usunięciu bryły relief nie jest nieaktualny')
    sprawdz(relief.Mesh.CountFacets > 0, 'po usunięciu bryły relief stracił siatkę')
    return dict(), doc


def proba_dwa_dokumenty(k):
    d1, d2 = nowy_dokument('SSProba6a'), nowy_dokument('SSProba6b')
    _, _, p1 = pad(d1)
    _, _, p2 = pad(d2, wys=6)
    r1 = zadanie.naloz_relief(p1, wpis(p1, gorna_sciana(p1)), WSPOLNE)
    r2 = zadanie.naloz_relief(p2, wpis(p2, gorna_sciana(p2), wzor='bydleca'), WSPOLNE)
    sprawdz(r1.Document is d1 and r2.Document is d2 and zmax(r2) < 7, 'relief trafił do złego dokumentu')
    App.closeDocument(d2.Name)
    return dict(), d1


def proba_topologia(k):
    """Szkic zmieniony na trójkąt: numeracja ścian inna, górna ściana nadal jednoznaczna."""
    doc = nowy_dokument('SSProba7')
    _, szkic, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    szkic.deleteAllGeometry()
    rogi = [App.Vector(0, 0, 0), App.Vector(30, 0, 0), App.Vector(15, 25, 0)]
    for i in range(3):
        szkic.addGeometry(Part.LineSegment(rogi[i], rogi[(i + 1) % 3]))
    doc.recompute()
    relief = zadanie.aktualizuj_sync(relief, WSPOLNE)
    sprawdz(zmax(relief) > 10.2, 'po zmianie topologii relief nie leży na górnej ścianie')
    return dict(scian=len(p.Shape.Faces)), doc


def proba_niejednoznacznosc(k):
    """Górna ściana usunięta (Pocket przez całą wysokość nie wchodzi w grę) — symulujemy podpisem."""
    doc = nowy_dokument('SSProba8')
    _, _, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    wpisy = json.loads(relief.ScianyJSON)
    nazwa = next(iter(wpisy))
    wpisy[nazwa]['podpis']['typ'] = 'Cylinder'   # żadna ściana bryły tego nie spełnia
    relief.ScianyJSON = json.dumps(wpisy)
    siatka_przed = relief.Mesh.CountFacets
    try:
        zadanie.aktualizuj_sync(relief, WSPOLNE)
    except obiekt.BladOdnajdywania:
        sprawdz(relief.Mesh.CountFacets == siatka_przed, 'odmowa zmieniła relief')
        return dict(odmowa=True), doc
    raise AssertionError('aktualizacja przypisała wzór do przypadkowej ściany')


def proba_walec_molet_dokladny(k):
    doc = nowy_dokument('SSProba9')
    walec = doc.addObject('Part::Cylinder', 'Walec')
    walec.Radius, walec.Height = 12, 15
    doc.recompute()
    boczna = next('Face%d' % (i + 1) for i, f in enumerate(walec.Shape.Faces) if 'Cylinder' in type(f.Surface).__name__)
    relief = zadanie.naloz_relief(walec, wpis(walec, boczna, wzor='molet_rge', podzialka=1., amplituda=.5, margines=.5), WSPOLNE)
    bb = relief.Mesh.BoundBox
    sprawdz(12.3 < bb.XMax < 12.6, f'promień z zębami {bb.XMax:.3f} poza zakresem')
    sprawdz(relief.Mesh.isSolid(), 'siatka moletu nie jest zamknięta')
    return dict(trojkaty=relief.Mesh.CountFacets, r_max=round(bb.XMax, 4)), doc


def proba_jezyk_niezaleznosc(k):
    """Dane zapisane w dokumencie nie zależą od języka: klucze i kody wzorów, nie nazwy."""
    doc = nowy_dokument('SSProba10')
    _, _, p = pad(doc)
    relief = zadanie.naloz_relief(p, wpis(p, gorna_sciana(p)), WSPOLNE)
    wpisy = json.loads(relief.ScianyJSON)
    w = next(iter(wpisy.values()))['parametry']
    sprawdz(w['wzor'] == 'romby' and w['kierunek'] == 'wypukly', 'parametry zapisane nazwą zależną od języka')
    return dict(), doc


PROBY = [proba_relief_i_wysokosc, proba_zmiana_bryly_i_aktualizacja, proba_cofanie, proba_zapis_odczyt,
         proba_kopia_i_usuniecie_bryly, proba_dwa_dokumenty, proba_topologia, proba_niejednoznacznosc,
         proba_walec_molet_dokladny, proba_jezyk_niezaleznosc]


def uruchom(wybrane=None):
    wyniki = dict(freecad='.'.join(App.Version()[:3]), czas=time.strftime('%Y-%m-%d %H:%M:%S'), surface_studio=zadanie.WERSJA, proby={})
    with tempfile.TemporaryDirectory(prefix='surface_studio_proby_') as k:
        for proba in PROBY:
            if wybrane and proba.__name__ not in wybrane:
                continue
            t, doc = time.perf_counter(), None
            try:
                opis, doc = proba(k)
                wynik = dict(ok=True, czas_s=round(time.perf_counter() - t, 2), **opis)
            except Exception as e:
                wynik = dict(ok=False, czas_s=round(time.perf_counter() - t, 2), blad=f'{type(e).__name__}: {e}',
                             slad=traceback.format_exc().splitlines()[-6:])
            finally:
                for nazwa in [n for n in App.listDocuments() if n.startswith('SSProba')]:
                    App.closeDocument(nazwa)
            wyniki['proby'][proba.__name__] = wynik
            App.Console.PrintMessage(f"Surface Studio próba {proba.__name__}: {'OK' if wynik['ok'] else 'BŁĄD — ' + wynik['blad']}\n")
    ok = sum(w['ok'] for w in wyniki['proby'].values())
    wyniki['podsumowanie'] = dict(zaliczone=ok, wszystkie=len(wyniki['proby']))
    cel = Path(App.getUserAppDataDir()) / 'SurfaceStudio-proby.json'
    cel.write_text(json.dumps(wyniki, ensure_ascii=False, indent=1), encoding='utf-8')
    App.Console.PrintMessage(f'Surface Studio: próby zaliczone {ok}/{len(wyniki["proby"])}. Wynik: {cel}\n')
    return wyniki

