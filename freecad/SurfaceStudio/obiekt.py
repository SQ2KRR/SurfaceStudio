# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Relief parametryczny: obiekt dokumentu powiązany z bryłą źródłową.

Relief to Mesh::FeaturePython z klasą Relief jako Proxy. Właściwość Zrodlo
(łącze) sprawia, że po zmianie bryły FreeCAD przelicza relief (execute).
Przeliczenie nie liczy reliefu w wątku GUI — tylko porównuje podpis bryły
i oznacza relief jako nieaktualny; samo generowanie odbywa się w procesie
roboczym (na żądanie albo automatycznie, jeśli włączono AutoAktualizacja).

Moduł działa bez GUI; widok w drzewie (WidokReliefu) jest używany tylko,
gdy FreeCAD.GuiUp. Nazwa modułu i klas jest zapisywana w plikach FCStd —
nie wolno ich zmieniać bez migracji.
"""
import json
import hashlib
from pathlib import Path

import FreeCAD as App

from .komunikaty import Blad, QT_TRANSLATE_NOOP
from .jezyki import translate

GRUPA = 'Surface Studio'
IKONY = Path(__file__).resolve().parent / 'ikony'
_planista = None   # funkcja(obj) z GUI, planująca regenerację poza recompute


class BladOdnajdywania(Blad):
    """Ściany nie da się jednoznacznie odnaleźć po zmianie bryły — trzeba ją wskazać ponownie."""

    def __init__(self, nazwa, szablon, *argumenty):
        super().__init__(szablon, *argumenty)
        self.nazwa = nazwa


def wektor(v):
    return [v.x, v.y, v.z]


# ---------------------------------------------------------------- geometria źródła

def ksztalt_globalny(obj):
    """Kopia kształtu w układzie globalnym (także wewnątrz Body)."""
    s = obj.Shape.copy()
    if hasattr(obj, 'getGlobalPlacement') and hasattr(obj, 'Placement'):
        s.Placement = obj.getGlobalPlacement().multiply(obj.Placement.inverse()).multiply(s.Placement)
    return s


def podpis_zrodla(ksztalt):
    """Skrót geometrii bryły: zmienia się przy każdej zmianie kształtu lub położenia."""
    dane = [len(ksztalt.Faces)]
    for f in ksztalt.Faces:
        dane.append((type(f.Surface).__name__, round(f.Area, 6), [round(c, 6) for c in wektor(f.CenterOfMass)]))
    return hashlib.sha1(json.dumps(dane).encode(), usedforsecurity=False).hexdigest()   # skrót zmian, nie zabezpieczenie


def opis_geometrii(powierzchnia):
    """Niezmienniki powierzchni używane przy ponownym odnajdywaniu ściany."""
    typ = type(powierzchnia).__name__
    if typ == 'Plane' and hasattr(powierzchnia, 'Axis'):
        return dict(kierunek=wektor(powierzchnia.Axis))
    if typ in ('Cylinder', 'Cone', 'Toroid', 'SurfaceOfRevolution') and hasattr(powierzchnia, 'Axis'):
        opis = dict(os=wektor(powierzchnia.Axis))
        if hasattr(powierzchnia, 'Radius'):
            opis['promien'] = powierzchnia.Radius
        return opis
    if typ == 'Sphere' and hasattr(powierzchnia, 'Radius'):
        return dict(promien=powierzchnia.Radius)
    return {}


def sciany_lokalne(ksztalt):
    """Kopia z usuniętym sztywnym położeniem; nie zmienia źródła."""
    try:
        kopia = ksztalt.copy()
        kopia.Placement = App.Placement()
        return kopia.Faces
    except Exception:
        return None


def cechy_lokalne(sciana):
    """Cechy geometryczne, nie bajty serializacji BREP.
    Nie są dowodem identyczności dowolnych powierzchni. Używamy ich
    wyłącznie do jednoznacznego odnajdywania ścian w lokalnym układzie.
    """
    s = sciana.Surface
    return dict(typ=type(s).__name__, pole=sciana.Area,
                srodek=wektor(sciana.CenterOfMass),
                geometria=opis_geometrii(s), orientacja=str(sciana.Orientation),
                zakres=list(sciana.ParameterRange),
                wierzcholki=sorted(wektor(v.Point) for v in sciana.Vertexes),
                krawedzie=sorted([e.Length, *wektor(e.CenterOfMass)] for e in sciana.Edges))


def zgodne_cechy_lokalne(a, b):
    """Ścisła kontrola liczb, typów i liczności, bez tolerancji względnej."""
    import math
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys()==b.keys() and all(zgodne_cechy_lokalne(a[k],b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a)==len(b) and all(zgodne_cechy_lokalne(x,y) for x,y in zip(a,b))
    if type(a) in (float,int) and type(b) in (float,int):
        return math.isfinite(a) and math.isfinite(b) and abs(a-b)<=1e-8
    return type(a) is type(b) and a==b


def podpis_sciany(sciana, ksztalt=None, nazwa=None):
    """Cechy ściany: typ, pole, środek masy, niezmienniki powierzchni i (jeśli jest) nazwa topologiczna."""
    podpis = dict(typ=type(sciana.Surface).__name__, pole=sciana.Area, srodek=wektor(sciana.CenterOfMass),
                  geometria=opis_geometrii(sciana.Surface))
    try:
        # FreeCAD 1.0+: stabilna nazwa z mapy elementów (naprawa nazewnictwa topologicznego).
        topo = ksztalt.getElementMappedName(nazwa) if ksztalt is not None and nazwa else None
        if topo:
            podpis['topo'] = topo[0] if isinstance(topo, (tuple, list)) else str(topo)
    except Exception:
        pass
    if ksztalt is not None and nazwa:
        try:
            lokalne = sciany_lokalne(ksztalt)
            if lokalne is not None:
                podpis['cechy_lokalne_v1'] = cechy_lokalne(lokalne[int(nazwa[4:])-1])
        except Exception:
            pass  # starsze API: zachowaj dotychczasowe rozpoznawanie
    return podpis


def _rownolegle(a, b, tol=1e-6):
    """Kierunki równoległe; znak ma znaczenie dla normalnej płaszczyzny (góra ≠ dół)."""
    dl = (sum(x * x for x in a) * sum(x * x for x in b)) ** .5
    return dl > 0 and sum(x * y for x, y in zip(a, b)) / dl > 1 - tol


def zgodna(sciana, podpis):
    """Dokładna zgodność (bryła nie zmieniła się w otoczeniu ściany)."""
    if type(sciana.Surface).__name__ != podpis['typ']:
        return False
    skala = max(1., abs(podpis['pole'])) ** .5
    if abs(sciana.Area - podpis['pole']) > 1e-6 * max(1., abs(podpis['pole'])):
        return False
    return sum((a - b) ** 2 for a, b in zip(wektor(sciana.CenterOfMass), podpis['srodek'])) ** .5 <= 1e-5 * skala


def ocena(sciana, podpis):
    """Odległość ściany od podpisu (mniej = bardziej podobna) albo None, gdy wykluczona.

    Typ powierzchni i kierunek (normalna płaszczyzny, oś walca) muszą się zgadzać;
    pole, położenie i promień mogą się zmienić — tak wygląda typowa edycja wymiaru.
    """
    if type(sciana.Surface).__name__ != podpis['typ']:
        return None
    teraz, bylo = opis_geometrii(sciana.Surface), podpis.get('geometria', {})
    if 'kierunek' in bylo and not _rownolegle(teraz.get('kierunek', (0, 0, 0)), bylo['kierunek']):
        return None
    if 'os' in bylo:
        a, b = teraz.get('os', (0, 0, 0)), bylo['os']
        if not (_rownolegle(a, b) or _rownolegle(a, [-x for x in b])):
            return None
    skala = max(abs(podpis['pole']), 1e-9) ** .5
    wynik = abs(sciana.Area - podpis['pole']) / max(abs(podpis['pole']), 1e-9)
    wynik += sum((a - b) ** 2 for a, b in zip(wektor(sciana.CenterOfMass), podpis['srodek'])) ** .5 / skala
    if 'promien' in bylo and 'promien' in teraz:
        wynik += abs(teraz['promien'] - bylo['promien']) / max(bylo['promien'], 1e-9)
    return wynik


def odnajdz_sciane(obj, nazwa, podpis):
    """Aktualna nazwa ściany opisanej podpisem.

    Kolejność: nazwa topologiczna FreeCAD, dokładna zgodność, jednoznacznie
    najbliższy kandydat. Gdy kandydatów jest kilku podobnych albo żaden —
    BladOdnajdywania: wzoru nie nakładamy na przypadkową ścianę.
    """
    sciany = obj.Shape.Faces
    numer = int(nazwa[4:]) - 1
    if not podpis:
        if numer >= len(sciany):
            raise BladOdnajdywania(nazwa, QT_TRANSLATE_NOOP('SurfaceStudio', 'The source face does not exist: {0}'), nazwa)
        return nazwa
    z_topo = _nazwa_topologiczna(obj.Shape, podpis)
    if z_topo is not None:
        return z_topo
    lokalny = podpis.get('cechy_lokalne_v1')
    if lokalny is not None:
        lokalne = sciany_lokalne(obj.Shape)
        if lokalne is not None:
            try:
                kandydaci = [i for i,f in enumerate(lokalne)
                              if zgodne_cechy_lokalne(cechy_lokalne(f),lokalny)]
            except Exception:
                kandydaci = []
            if len(kandydaci)==1:
                return 'Face%d' % (kandydaci[0]+1)
            if len(kandydaci)>1:
                raise BladOdnajdywania(nazwa, QT_TRANSLATE_NOOP('SurfaceStudio', 'After the solid was changed, face {0} cannot be identified unambiguously ({1} similar). Select this face again and apply the pattern.'), nazwa, len(kandydaci))
    if numer < len(sciany) and zgodna(sciany[numer], podpis):
        return nazwa
    dokladne = [i for i, s in enumerate(sciany) if zgodna(s, podpis)]
    if len(dokladne) == 1:
        return 'Face%d' % (dokladne[0] + 1)
    oceny = sorted((o, i) for i, s in enumerate(sciany) if (o := ocena(s, podpis)) is not None)
    jednoznaczna = oceny and oceny[0][0] < .75 and (len(oceny) == 1 or oceny[1][0] > 2 * oceny[0][0] + .05)
    if not jednoznaczna:
        raise BladOdnajdywania(nazwa, QT_TRANSLATE_NOOP('SurfaceStudio', 'After the solid was changed, face {0} cannot be identified unambiguously ({1} similar). Select this face again and apply the pattern.'), nazwa, len(oceny))
    return 'Face%d' % (oceny[0][1] + 1)


def _nazwa_topologiczna(ksztalt, podpis):
    if 'topo' not in podpis:
        return None
    try:
        nazwa = ksztalt.getElementName(podpis['topo'])
    except Exception:
        return None
    if not (isinstance(nazwa, str) and nazwa.startswith('Face') and nazwa[4:].isdigit()):
        return None
    numer = int(nazwa[4:]) - 1
    if numer >= len(ksztalt.Faces) or type(ksztalt.Faces[numer].Surface).__name__ != podpis['typ']:
        return None
    return nazwa


# ---------------------------------------------------------------- wpisy ścian reliefu

def jest_reliefem(obj):
    return hasattr(obj, 'Mesh') and getattr(obj, 'Zrodlo', None) is not None


def jest_parametryczny(obj):
    return isinstance(getattr(obj, 'Proxy', None), Relief)


def znajdz_relief(zrodlo):
    """Relief Surface Studio utworzony dla tej bryły (jeden na bryłę)."""
    for obj in zrodlo.Document.Objects:
        if jest_reliefem(obj) and obj.Zrodlo is zrodlo:
            return obj
    return None


def wpisy_reliefu(relief):
    """Ściany reliefu: {FaceN: {parametry, podpis}}; relief z 0.4 ma jedną ścianę."""
    if relief is None:
        return {}
    if getattr(relief, 'ScianyJSON', ''):
        return json.loads(relief.ScianyJSON)
    if getattr(relief, 'ScianaZrodlowa', ''):
        return {relief.ScianaZrodlowa: dict(parametry=json.loads(relief.ParametryJSON),
                                            podpis=json.loads(getattr(relief, 'PodpisSciany', '') or 'null'))}
    return {}


def dopasuj_wpisy(zrodlo, wpisy):
    """Odnajduje ściany wpisów po zmianie bryły; podpisy aktualizuje do bieżącej geometrii.

    Dwa wpisy wskazujące tę samą ścianę oznaczają niejednoznaczność — odmowa.
    """
    wynik = {}
    for nazwa, wpis in wpisy.items():
        aktualna = odnajdz_sciane(zrodlo, nazwa, wpis.get('podpis'))
        if aktualna in wynik:
            raise BladOdnajdywania(nazwa, QT_TRANSLATE_NOOP('SurfaceStudio', 'After the change, face {0} and another one point to the same surface {1}. Select the faces again.'), nazwa, aktualna)
        ksztalt = zrodlo.Shape
        wynik[aktualna] = dict(wpis, podpis=podpis_sciany(ksztalt.Faces[int(aktualna[4:]) - 1], ksztalt, aktualna))
    return wynik


# ---------------------------------------------------------------- obiekt dokumentu

WLASCIWOSCI = (
    # nazwa, typ, opis, tylko do odczytu
    # Link globalny: bryła zwykle leży w Body, a relief poza nim — zwykły link w FreeCAD
    # zgłasza wtedy „link poza dozwolonym zakresem”.
    ('Zrodlo', 'App::PropertyLinkGlobal', QT_TRANSLATE_NOOP('App::Property', 'Solid whose faces carry the relief'), False),
    ('ScianyJSON', 'App::PropertyString', QT_TRANSLATE_NOOP('App::Property', 'Pattern and parameters of each face (JSON)'), True),
    ('ParametryJSON', 'App::PropertyString', QT_TRANSLATE_NOOP('App::Property', 'Last used settings (JSON)'), True),
    ('WersjaSurfaceStudio', 'App::PropertyString', QT_TRANSLATE_NOOP('App::Property', 'Add-on version that created the mesh'), True),
    ('PodpisZrodla', 'App::PropertyString', QT_TRANSLATE_NOOP('App::Property', 'Hash of the solid geometry at generation time'), True),
    ('Nieaktualny', 'App::PropertyBool', QT_TRANSLATE_NOOP('App::Property', 'The solid has changed since the last generation'), True),
    ('Status', 'App::PropertyString', QT_TRANSLATE_NOOP('App::Property', 'Last update message'), True),
    ('AutoAktualizacja', 'App::PropertyBool', QT_TRANSLATE_NOOP('App::Property', 'Recompute the relief automatically (in the background) after the solid changes'), False),
    ('DostepDoScian', 'App::PropertyBool', 'Przepuszczaj kliknięcia do ścian bryły pod siatką reliefu', False),
    ('Aktywny', 'App::PropertyBool', QT_TRANSLATE_NOOP('App::Property', 'Show the relief instead of the source solid'), False),
    # P12: opis dla rysunku (TechDraw Studio) — wartości zadane i zastosowane, schemat wersjonowany.
    ('OpisPowierzchniJSON', 'App::PropertyString', QT_TRANSLATE_NOOP('App::Property', 'Surface description for drawings (JSON): requested and applied values'), True),
)


def dodaj_wlasciwosci(obj):
    """Brakujące właściwości (nowy obiekt albo dokument z wcześniejszej wersji)."""
    for nazwa, typ, opis, tylko_odczyt in WLASCIWOSCI:
        if not hasattr(obj, nazwa):
            obj.addProperty(typ, nazwa, GRUPA, opis)
            if nazwa == 'Aktywny':
                obj.Aktywny = True
        if tylko_odczyt:
            obj.setEditorMode(nazwa, 1)


class Relief:
    """Proxy reliefu. Stan trzymamy we właściwościach obiektu, nie w klasie."""

    def __init__(self, obj):
        obj.Proxy = self
        dodaj_wlasciwosci(obj)
        self.reaguj = True   # podczas dodawania właściwości (wyżej) zmiana Aktywny nie przełącza widoczności

    def dumps(self):
        return None

    def loads(self, stan):
        # Odczyt FCStd albo wklejenie kopii: o tym, czy trwa odtwarzanie, decyduje stan obiektu
        # (odtwarzany()), bo przy wklejaniu onDocumentRestored może nie zostać wywołane.
        self.reaguj = True

    __getstate__ = dumps       # FreeCAD < 1.0

    def __setstate__(self, stan):
        self.reaguj = True

    def onDocumentRestored(self, obj):
        dodaj_wlasciwosci(obj)
        self.reaguj = True
        if getattr(App, 'GuiUp', False):
            from .dostep import odtworz_filtr
            odtworz_filtr(obj)

    def execute(self, obj):
        sprawdz_aktualnosc(obj)

    def onChanged(self, obj, wlasciwosc):
        # Widoczność zapisano w pliku osobno — przy odtwarzaniu właściwości jej nie przełączamy.
        if wlasciwosc in ('Aktywny', 'DostepDoScian') and getattr(self, 'reaguj', False) and not odtwarzany(obj):
            zastosuj_aktywnosc(obj)


def odtwarzany(obj):
    """Obiekt w trakcie odczytu z pliku (stan 'Restore' obiektu lub dokumentu)."""
    try:
        return 'Restore' in (obj.State or ()) or bool(getattr(obj.Document, 'Restoring', False))
    except Exception:
        return False


def sprawdz_aktualnosc(obj):
    """Porównuje podpis bryły z zapisanym; przy zmianie oznacza relief i ewentualnie planuje regenerację."""
    zrodlo = getattr(obj, 'Zrodlo', None)
    if zrodlo is None or not hasattr(zrodlo, 'Shape'):
        _ustaw(obj, Nieaktualny=True, Status=translate('SurfaceStudio', 'No source solid'))
        return
    try:
        nieaktualny = podpis_zrodla(ksztalt_globalny(zrodlo)) != obj.PodpisZrodla
    except Exception as e:
        _ustaw(obj, Nieaktualny=True, Status=translate('SurfaceStudio', 'Cannot read the solid: {0}').format(e))
        return
    _ustaw(obj, Nieaktualny=nieaktualny, Status=translate('SurfaceStudio', 'Solid changed — the relief needs an update') if nieaktualny
          else translate('SurfaceStudio', 'Up to date'))
    if nieaktualny and obj.AutoAktualizacja and _planista is not None:
        _planista(obj)
    _odswiez_ikone(obj)


def _ustaw(obj, **wartosci):
    # Zapis tylko przy zmianie: każde przypisanie dotyka obiekt i mogłoby wywołać kolejne przeliczenie.
    for nazwa, wartosc in wartosci.items():
        if getattr(obj, nazwa, None) != wartosc:
            setattr(obj, nazwa, wartosc)


def zastosuj_aktywnosc(obj):
    """Widoczność i wybór są niezależne od siatki eksportowej."""
    if not getattr(App, 'GuiUp', False):
        return
    from .dostep import ustaw_widok
    ustaw_widok(obj)
    _odswiez_ikone(obj)


def _odswiez_ikone(obj):
    widok = getattr(obj, 'ViewObject', None)
    try:
        if widok is not None and hasattr(widok, 'signalChangeIcon'):
            widok.signalChangeIcon()
    except Exception:
        pass


def utworz_relief(doc, nazwa='SurfaceStudioRelief'):
    """Nowy relief parametryczny (z widokiem, gdy działa GUI)."""
    obj = doc.addObject('Mesh::FeaturePython', nazwa)
    Relief(obj)
    if getattr(App, 'GuiUp', False) and getattr(obj, 'ViewObject', None) is not None:
        WidokReliefu(obj.ViewObject)
    return obj


def przenies_relief(doc, stary):
    """Relief z wersji 0.5–0.7 (zwykły Mesh::Feature) -> relief parametryczny; w bieżącej transakcji."""
    nowy, etykieta = utworz_relief(doc), stary.Label
    nowy.Mesh = stary.Mesh
    nowy.Zrodlo = stary.Zrodlo
    nowy.ScianyJSON = json.dumps(wpisy_reliefu(stary), ensure_ascii=False)
    for nazwa in ('ParametryJSON', 'WersjaSurfaceStudio'):
        if hasattr(stary, nazwa):
            setattr(nowy, nazwa, getattr(stary, nazwa))
    doc.removeObject(stary.Name)
    nowy.Label = etykieta   # po usunięciu starego, inaczej FreeCAD dopisałby „001”
    return nowy


# ---------------------------------------------------------------- widok w drzewie

class WidokReliefu:
    """Ikona stanu (aktualny, nieaktualny, wyłączony) i menu kontekstowe reliefu."""

    def __init__(self, vobj):
        vobj.Proxy = self
        self.obj = vobj.Object

    def attach(self, vobj):
        self.obj = vobj.Object

    def updateData(self, obj, nazwa):
        if nazwa in ('DostepDoScian', 'Zrodlo') and not odtwarzany(obj):
            from .dostep import odtworz_filtr
            odtworz_filtr(obj)

    def getIcon(self):
        obj = getattr(self, 'obj', None)
        if obj is not None and not getattr(obj, 'Aktywny', True):
            return str(IKONY / 'relief_wylaczony.svg')
        if obj is not None and getattr(obj, 'Nieaktualny', False):
            return str(IKONY / 'relief_nieaktualny.svg')
        return str(IKONY / 'relief.svg')

    def doubleClicked(self, vobj):
        from . import surface_panel
        surface_panel.pokaz_panel().edytuj_relief(vobj.Object)
        return True

    def setupContextMenu(self, vobj, menu):
        from . import surface_panel
        from .dostep import przelacz
        from .precision_ui import tlumacz
        obj = vobj.Object
        opis = (tlumacz('Pokaż tylko siatkę reliefu', 'Show relief mesh only') if obj.DostepDoScian
                else tlumacz('Udostępnij ściany bryły', 'Enable solid face selection'))
        menu.addAction(opis).triggered.connect(lambda *_: przelacz(obj, not obj.DostepDoScian))
        menu.addAction(tlumacz('Przelicz na końcu Body', 'Rebuild on Body tip')).triggered.connect(
            lambda *_: surface_panel.pokaz_panel().przenies_na_koniec(obj))
        for tekst, akcja in ((translate('SurfaceStudio', 'Edit relief'), lambda: surface_panel.pokaz_panel().edytuj_relief(obj)),
                             (translate('SurfaceStudio', 'Update relief'), lambda: surface_panel.pokaz_panel().aktualizuj_relief(obj)),
                             (translate('SurfaceStudio', 'Show source solid') if obj.Aktywny else translate('SurfaceStudio', 'Show relief'), lambda: przelacz_aktywny(obj))):
            menu.addAction(tekst).triggered.connect(akcja)

    def claimChildren(self):
        return []

    def dumps(self):
        return None

    def loads(self, stan):
        return None

    __getstate__ = dumps

    def __setstate__(self, stan):
        return None


def przelacz_aktywny(obj):
    """Przełączenie bryła ↔ relief jako operacja cofalna."""
    doc = obj.Document
    doc.openTransaction(translate('SurfaceStudio', 'Surface Studio — toggle relief'))
    obj.Aktywny = not obj.Aktywny
    doc.commitTransaction()
