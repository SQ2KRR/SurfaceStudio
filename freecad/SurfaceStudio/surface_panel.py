# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Niemodalny panel FreeCAD. Kosztowny relief i podgląd obliczane poza GUI.

Zasada: w wątku GUI wykonujemy tylko szybkie czynności (odczyt parametrów,
zapis BREP, import gotowego pliku). Generowanie, kontrola i eksport działają
w osobnym procesie (QProcess); panel czyta jego postęp asynchronicznie.
"""
import sys
import json
import shutil
import tempfile
import time
from pathlib import Path
import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets
import Mesh
from . import wzory, moletowanie, drukowalnosc, silnik, pomoc, obiekt, zestawy
from .zadanie import WERSJA, interpreter, przygotuj_sciane, parametry_do_zapisu, zapisz_wlasciwosci
from .jezyki import translate, tr, tekst_bledu, tekst_procesu
from .komunikaty import QT_TRANSLATE_NOOP
from .obiekt import (ksztalt_globalny, jest_reliefem, podpis_sciany, wektor,
                     znajdz_relief, wpisy_reliefu, dopasuj_wpisy)

KATALOG = Path(__file__).resolve().parent
IKONY = KATALOG / 'ikony'
PANEL = None
ASYMETRIA_DOMYSLNA = -96   # wartość specjalna pola: asymetria wynikająca z typu moletu
MAKS_ORYGINAL_MAPY = 1024 * 1024   # większy obraz zapisujemy tylko jako mapę 128 px, by nie rozdmuchać FCStd


# ---------------------------------------------------------------- ściany źródłowe

def najblizsza_sciana(obj, punkt):
    """Ściana bryły najbliższa punktowi kliknięcia na reliefie (relief leży na bryle)."""
    import Part
    wierzcholek = Part.Vertex(punkt)
    odleglosci = [f.distToShape(wierzcholek)[0] for f in ksztalt_globalny(obj).Faces]
    return 'Face%d' % (min(range(len(odleglosci)), key=odleglosci.__getitem__) + 1)


def pobierz_sciany():
    """Bryła źródłowa i lista jej ścian z zaznaczenia.

    Siatka reliefu leży na bryle, więc kliknięcie zwykle trafia w relief, a nie
    w ścianę. Wtedy punkt kliknięcia wskazuje najbliższą ścianę bryły źródłowej.
    """
    zrodlo, nazwy = None, []
    for w in Gui.Selection.getSelectionEx():
        if jest_reliefem(w.Object):
            obj, nowe = w.Object.Zrodlo, [najblizsza_sciana(w.Object.Zrodlo, q) for q in w.PickedPoints]
        else:
            obj, nowe = w.Object, [n for n in w.SubElementNames if n.startswith('Face') and n[4:].isdigit()]
        if not nowe or not hasattr(obj, 'Shape'):
            continue
        if zrodlo is not None and zrodlo is not obj:
            raise ValueError(translate('SurfaceStudio', 'Select faces of a single solid.'))
        zrodlo = obj
        nazwy += [n for n in nowe if n not in nazwy]
    if zrodlo is None:
        raise ValueError(translate('SurfaceStudio', 'Select a face of a solid (Ctrl — several faces). You can also click an existing relief.'))
    return zrodlo, nazwy


def sciana_z_trafien(trafienia):
    """(bryła, 'FaceN') z listy trafień promienia pod kursorem (od najbliższego).

    Trafienie w ścianę bryły daje ją wprost. Trafienie w relief Surface Studio
    (siatka bez ścian) wskazuje najbliższą ścianę jego bryły źródłowej.
    """
    for t in trafienia or ():
        try:
            obj = App.getDocument(t['Document']).getObject(t['Object'])
        except Exception:
            continue
        if obj is None:
            continue
        punkt = (float(t['x']), float(t['y']), float(t['z']))
        if jest_reliefem(obj):
            return obj.Zrodlo, najblizsza_sciana(obj.Zrodlo, punkt)
        if not hasattr(obj, 'Shape') or not obj.Shape.Faces:
            continue
        skladnik = str(t.get('Component', ''))
        if skladnik.startswith('Face') and skladnik[4:].isdigit():
            return obj, skladnik
        return obj, najblizsza_sciana(obj, punkt)   # kliknięta krawędź lub wierzchołek
    return None


class WskazywanieScian:
    """Wybór ścian kliknięciem w widoku 3D, niezależny od zaznaczania FreeCAD.

    Kliknięcie zastępuje wybór, Ctrl+kliknięcie dodaje lub usuwa ścianę.
    Działa także, gdy bryła jest ukryta, a widoczny jest tylko jej relief.
    """

    def __init__(self, po_zmianie):
        self.po_zmianie = po_zmianie
        self.widok = self.uchwyt = None
        self.zrodlo, self.nazwy = None, []

    def wlacz(self):
        self.wylacz()
        try:
            self.widok = Gui.ActiveDocument.ActiveView
            self.uchwyt = self.widok.addEventCallback('SoMouseButtonEvent', self.klik)
        except Exception:
            self.widok = self.uchwyt = None
        return self.uchwyt is not None

    def wylacz(self):
        if self.uchwyt is not None:
            try:
                self.widok.removeEventCallback('SoMouseButtonEvent', self.uchwyt)
            except Exception:
                pass   # widok mógł zostać zamknięty razem z dokumentem
        self.widok = self.uchwyt = None

    def klik(self, info):
        if info.get('State') != 'DOWN' or info.get('Button') != 'BUTTON1':
            return
        try:
            wynik = sciana_z_trafien(self.widok.getObjectsInfo(tuple(info['Position'])))
        except Exception:
            return
        if wynik is not None:
            self.dodaj(*wynik, dolacz=bool(info.get('CtrlDown')))

    def dodaj(self, obj, nazwa, dolacz=False):
        if not dolacz or obj is not self.zrodlo:
            self.zrodlo, self.nazwy = obj, [nazwa]
        elif nazwa in self.nazwy:
            self.nazwy.remove(nazwa)
        else:
            self.nazwy.append(nazwa)
        self.po_zmianie()

    def wyczysc(self):
        self.zrodlo, self.nazwy = None, []
        self.po_zmianie()

    def opis(self):
        if not self.nazwy:
            return translate('SurfaceStudio', 'No faces selected. Click a face of a solid or its relief in the 3D view (Ctrl — more faces).')
        return translate('SurfaceStudio', 'Selected: {0} — {1}').format(self.zrodlo.Label, ', '.join(sorted(self.nazwy, key=lambda n: int(n[4:]))))


def pobierz_sciane():
    """Zgodność z 0.4: dokładnie jedna ściana."""
    obj, nazwy = pobierz_sciany()
    if len(nazwy) != 1:
        raise ValueError(translate('SurfaceStudio', 'Select exactly one face of an existing solid.'))
    return obj, nazwy[0]


# ---------------------------------------------------------------- wybór ikonami

class WyborIkon(QtWidgets.QWidget):
    """Wybór jednej opcji przyciskami z ikonami, z interfejsem jak QComboBox.

    Użytkownik widzi wszystkie możliwości od razu, bez rozwijania listy.
    """
    currentIndexChanged = QtCore.Signal(int)

    def __init__(self, pozycje, kolumny, rozmiar=30, rodzic=None, obok=False):
        super().__init__(rodzic)
        self.obok = obok
        self.kody = [k for k, _, _ in pozycje]
        self.teksty = [t for _, t, _ in pozycje]
        self.grupa = QtWidgets.QButtonGroup(self)
        self.grupa.setExclusive(True)
        uklad = QtWidgets.QGridLayout(self)
        uklad.setContentsMargins(0, 0, 0, 0)
        uklad.setSpacing(3)
        for i, (kod, tekst, ikona) in enumerate(pozycje):
            uklad.addWidget(self._przycisk(tekst, ikona, rozmiar, i), i // kolumny, i % kolumny)
        self._indeks = 0
        self.grupa.button(0).setChecked(True)
        self.grupa.idToggled.connect(self._zmiana)

    def _przycisk(self, tekst, ikona, rozmiar, i):
        b = QtWidgets.QToolButton()
        b.setText(tekst)
        b.setToolTip(tekst)
        b.setCheckable(True)
        b.setIcon(QtGui.QIcon(str(ikona)))
        b.setIconSize(QtCore.QSize(rozmiar, rozmiar))
        styl = QtCore.Qt.ToolButtonStyle
        b.setToolButtonStyle(styl.ToolButtonTextBesideIcon if self.obok else styl.ToolButtonTextUnderIcon)
        b.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Preferred)
        b.setMinimumWidth(10)   # przyciski dzielą szerokość; tekst skraca się zamiast rozpychać panel
        self.grupa.addButton(b, i)
        return b

    def _zmiana(self, i, wlaczony):
        if wlaczony and i != self._indeks:
            self._indeks = i
            self.currentIndexChanged.emit(i)

    def currentIndex(self):
        return self._indeks

    def setCurrentIndex(self, i):
        if 0 <= i < len(self.kody):
            self.grupa.button(i).setChecked(True)

    def currentData(self):
        return self.kody[self._indeks]

    def currentText(self):
        return self.teksty[self._indeks]

    def findData(self, kod):
        return self.kody.index(kod) if kod in self.kody else -1

    def count(self):
        return len(self.kody)


# Miniatura reprezentująca kategorię w pasku kategorii.
IKONY_KATEGORII = {'Exact knurling': 'molet_rge', 'Classic': 'romby', '3D printing only': 'kolczuga', 'Custom': 'mapa'}
WSZYSTKIE = '*'   # identyfikator „wszystkie kategorie” (nie zależy od języka)


def ikona_kategorii(nazwa):
    if nazwa == WSZYSTKIE:
        return IKONY / 'wszystkie.svg'
    kod = IKONY_KATEGORII.get(nazwa, wzory.KATALOG[nazwa][0][0])
    return KATALOG / 'miniatury' / (kod + '.png')


def wczytaj_obraz(nazwa, bok=128):
    """Obraz → [szer, wys, jasności 0–1] w rozdzielczości do bok × bok (proporcje zachowane).

    Rozmiar pliku i wymiary sprawdzamy przed dekodowaniem — zabezpieczenie przed obrazami
    o ogromnej rozdzielczości. Qt nie pobiera zasobów zewnętrznych z SVG."""
    if Path(nazwa).stat().st_size > 10 * 1024 * 1024:
        raise ValueError(translate('SurfaceStudio', 'Image file limit: 10 MB.'))
    czytnik = QtGui.QImageReader(nazwa)
    rozmiar = czytnik.size()
    if rozmiar.isValid() and (rozmiar.width() > 16384 or rozmiar.height() > 16384):
        raise ValueError(translate('SurfaceStudio', 'Image dimensions too large.'))
    if rozmiar.isValid():
        czytnik.setScaledSize(rozmiar.scaled(bok, bok, QtCore.Qt.AspectRatioMode.KeepAspectRatio))
    img = czytnik.read()
    if img.isNull():
        raise ValueError(translate('SurfaceStudio', 'Qt could not read the image. Try PNG.'))
    img = img.scaled(bok, bok, QtCore.Qt.AspectRatioMode.KeepAspectRatio, QtCore.Qt.TransformationMode.SmoothTransformation)
    w, h = img.width(), img.height()
    if min(w, h) < 2:
        raise ValueError(translate('SurfaceStudio', 'The image is too narrow.'))
    jasnosc = lambda c: (.2126 * c.red() + .7152 * c.green() + .0722 * c.blue()) / 255   # noqa: E731
    return [w, h, [round(jasnosc(img.pixelColor(x, y)), 4) for y in range(h) for x in range(w)]]


def maska_ze_szkicu(obj, przejscie=1.):
    """Zamknięte kontury szkicu (globalnie) → opis maski dla maski.maska_szkicu."""
    ksztalt = ksztalt_globalny(obj)
    pl = obj.getGlobalPlacement() if hasattr(obj, 'getGlobalPlacement') else obj.Placement
    odwr = pl.inverse()
    wielokaty = []
    for drut in ksztalt.Wires:
        if not drut.isClosed():
            continue
        punkty = [odwr.multVec(v) for v in drut.discretize(Deflection=.02)]
        wielokaty.append([[round(q.x, 6), round(q.y, 6)] for q in punkty[:-1]])
    if not wielokaty:
        raise ValueError(translate('SurfaceStudio', 'The sketch contains no closed contours.'))
    os_x = pl.Rotation.multVec(App.Vector(1, 0, 0))
    os_y = pl.Rotation.multVec(App.Vector(0, 1, 0))
    return dict(baza=wektor(pl.Base), ex=wektor(os_x), ey=wektor(os_y), wielokaty=wielokaty,
                przejscie=przejscie, nazwa=obj.Label)


def opis_oryginalu(sciezka):
    """Nazwa pliku i — dla niewielkich plików — sam oryginał (base64), zapisywane razem z reliefem."""
    import base64
    sciezka = Path(sciezka)
    opis = dict(plik=sciezka.name)
    if sciezka.stat().st_size <= MAKS_ORYGINAL_MAPY:
        opis['obraz'] = base64.b64encode(sciezka.read_bytes()).decode('ascii')
    return opis


def ustawienie(klucz, domyslne):
    wartosc = QtCore.QSettings('SurfaceStudio', 'Panel').value(klucz, domyslne)
    return wartosc in (True, 'true', '1', 1) if isinstance(domyslne, bool) else wartosc


def zapisz_ustawienie(klucz, wartosc):
    QtCore.QSettings('SurfaceStudio', 'Panel').setValue(klucz, wartosc)


# ---------------------------------------------------------------- pomiar responsywności

class MonitorPetli(QtCore.QObject):
    """Mierzy przerwy pętli zdarzeń Qt.

    Timer co 50 ms; jeśli kolejny takt przychodzi później, GUI było w tym
    czasie zablokowane. Przerwy przypisujemy etapom (worker, import, ...).
    """
    INTERWAL = 50

    def __init__(self, rodzic):
        super().__init__(rodzic)
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(self.INTERWAL)
        self.timer.timeout.connect(self._takt)
        self.zegar = QtCore.QElapsedTimer()
        self.przerwy, self.czasy = [], {}
        self.etap_biezacy, self.ostatni, self.poczatek_etapu = '', 0, 0

    def start(self, etap):
        self.przerwy, self.czasy = [], {}
        self.zegar.start()
        self.ostatni = self.poczatek_etapu = 0
        self.etap_biezacy = etap
        self.timer.start()

    def etap(self, nazwa):
        self._takt()
        teraz = self.zegar.elapsed()
        self.czasy[self.etap_biezacy] = self.czasy.get(self.etap_biezacy, 0) + teraz - self.poczatek_etapu
        self.etap_biezacy, self.poczatek_etapu = nazwa, teraz

    def _takt(self):
        teraz = self.zegar.elapsed()
        self.przerwy.append((self.etap_biezacy, teraz - self.ostatni))
        self.ostatni = teraz

    def stop(self):
        self.etap('koniec')
        self.timer.stop()
        return self.raport()

    def raport(self):
        wszystkie = sorted(p for _, p in self.przerwy) or [0]
        worker = sorted(p for e, p in self.przerwy if e == 'worker') or [0]
        return dict(
            czasy_ms={k: int(v) for k, v in self.czasy.items() if k != 'koniec'},
            maks_przerwa_ms=int(wszystkie[-1]),
            maks_przerwa_worker_ms=int(worker[-1]),
            p95_worker_ms=int(worker[min(len(worker) - 1, int(.95 * len(worker)))]),
            takty=len(self.przerwy))


def zapisz_pomiar(pomiar):
    """Pomiar do Raportu FreeCAD i do pliku JSONL w katalogu użytkownika."""
    czasy = ', '.join(f'{k} {v / 1000:.2f} s' for k, v in pomiar['czasy_ms'].items())
    App.Console.PrintMessage(
        f"Surface Studio {WERSJA} — {czasy}; max GUI pause {pomiar['maks_przerwa_ms']} ms "
        f"(during computation {pomiar['maks_przerwa_worker_ms']} ms, p95 {pomiar['p95_worker_ms']} ms)\n")
    try:
        from . import diagnostyka
        diagnostyka.dopisz_log(Path(App.getUserAppDataDir()) / 'SurfaceStudio-pomiary.jsonl',
                               json.dumps(dict(pomiar, wersja=WERSJA, czas=time.strftime('%Y-%m-%d %H:%M:%S')), ensure_ascii=False) + '\n')
    except OSError:
        pass   # pomiar jest pomocniczy; brak zapisu nie może przerwać pracy


# ---------------------------------------------------------------- panel

KSZTALTY_BRYL = (('walec', QT_TRANSLATE_NOOP('SurfaceStudio', 'Cylinder / knob'), 'walec'), ('tuleja', QT_TRANSLATE_NOOP('SurfaceStudio', 'Sleeve'), 'tuleja'), ('plytka', QT_TRANSLATE_NOOP('SurfaceStudio', 'Plate'), 'plytka'),
                 ('stozek', QT_TRANSLATE_NOOP('SurfaceStudio', 'Truncated cone'), 'stozek'), ('kula', QT_TRANSLATE_NOOP('SurfaceStudio', 'Sphere'), 'kula'))
WYMIARY_BRYL = (('szerokosc', QT_TRANSLATE_NOOP('SurfaceStudio', 'Diameter / width'), 2, 300, 30), ('wysokosc', QT_TRANSLATE_NOOP('SurfaceStudio', 'Height / length'), 2, 300, 20),
                ('otwor', QT_TRANSLATE_NOOP('SurfaceStudio', 'Hole diameter'), 0, 298, 12), ('grubosc', QT_TRANSLATE_NOOP('SurfaceStudio', 'Plate thickness'), .4, 100, 3),
                ('gorna_srednica', QT_TRANSLATE_NOOP('SurfaceStudio', 'Top cone diameter'), .8, 300, 20))
WYMIARY_KSZTALTOW = dict(walec=('szerokosc', 'wysokosc'), tuleja=('szerokosc', 'wysokosc', 'otwor'),
                         plytka=('szerokosc', 'wysokosc', 'grubosc'), stozek=('szerokosc', 'wysokosc', 'gorna_srednica'),
                         kula=('szerokosc',))


# Kolory zielonego przycisku głównego: biały tekst ma kontrast ≥ 4,5:1 na każdym odcieniu, więc
# przycisk jest czytelny w jasnym i ciemnym motywie FreeCAD bez sprawdzania palety.
STYL_GLOWNEGO = """
QPushButton#SurfaceStudioGlowny { background-color: #2e7d32; color: white; border: 1px solid #1b5e20;
    border-radius: 4px; padding: 4px 16px; font-weight: bold; }
QPushButton#SurfaceStudioGlowny:hover { background-color: #388e3c; }
QPushButton#SurfaceStudioGlowny:pressed { background-color: #1b5e20; }
QPushButton#SurfaceStudioGlowny:disabled { background-color: #9e9e9e; color: #eeeeee; border-color: #8a8a8a; }
"""


def opis_dopasowania(zmiany):
    """Zdanie o ustawieniach, które silnik zmienił, by siatka zmieściła się w limicie (info['dopasowanie'])."""
    def liczba(x):
        return QtCore.QLocale().toString(float(x), 'f', 2)
    czesci = []
    for nazwa, klucz, stara, nowa in zmiany:
        szablon = (translate('SurfaceStudio', 'pitch {0} → {1} mm') if klucz == 'podzialka'
                   else translate('SurfaceStudio', 'mesh step {0} → {1} mm'))
        czesci.append(((nazwa + ': ') if nazwa else '') + szablon.format(liczba(stara), liczba(nowa)))
    return translate('SurfaceStudio', 'To stay within {0:,} triangles the settings were adapted: {1}. Your settings are kept; for the exact values texture a smaller area.').format(
        silnik.LIMIT, '; '.join(czesci))


def kolor_ostrzezen(widget):
    """Ciemny pomarańcz na jasnym tle, jasny na ciemnym — jeden stały kolor był nieczytelny w ciemnym motywie."""
    tlo = widget.palette().color(QtGui.QPalette.ColorRole.Window)
    return '#ffb74d' if tlo.lightness() < 128 else '#9a5b00'


def wyroznij_glowny(przycisk):
    """Większy (wysokość z metryki czcionki, więc skaluje się z DPI) i zielony przycisk akcji głównej."""
    przycisk.setObjectName('SurfaceStudioGlowny')
    przycisk.setStyleSheet(STYL_GLOWNEGO)
    czcionka = przycisk.font()
    czcionka.setPointSizeF(czcionka.pointSizeF() * 1.1 if czcionka.pointSizeF() > 0 else 10)
    przycisk.setFont(czcionka)
    przycisk.setMinimumHeight(int(przycisk.fontMetrics().height() * 2.2))


class Panel(QtWidgets.QDialog):
    def __init__(self):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(translate('SurfaceStudio', 'Surface Studio {0} — knurling and face textures').format(WERSJA))
        self.resize(900, 720)
        self.proces = None
        self.tmp = None
        self.anulowano = self.przekroczono = False
        self.dokument = self.zrodlo = self.mapa = None
        self.pre_proces = self.pre_tmp = None
        self.pre_ponow = False
        self.exe, self.args = interpreter()
        self.ostatni = None
        self.cel = None
        self.tryb_bryly = self.tryb_podgladu = False
        self.podglad_obiekt, self.ukryte_dla_podgladu = None, []
        self.oczekujace = []   # (dokument, obiekt) reliefów czekających na automatyczną aktualizację
        self.wskazywanie = WskazywanieScian(self.odswiez_wybor)
        self.bufor = ''
        self.info = {}
        self.monitor = MonitorPetli(self)
        self.straznik = QtCore.QTimer(self)
        self.straznik.setSingleShot(True)
        self.straznik.timeout.connect(self.przekroczono_czas)
        self.podzialka_reczna, self._dobieram = False, False   # podziałka idzie za wzorem, dopóki użytkownik jej nie zmieni
        self._buduj()
        self.odswiez_liste('')
        self.wybierz('molet_rge')
        self.domyslne = parametry_do_zapisu(self.ustawienia())

    # ---------------------------------------------------------- budowa interfejsu

    def _buduj(self):
        uklad = QtWidgets.QVBoxLayout(self)
        kolumny = QtWidgets.QHBoxLayout()
        uklad.addLayout(kolumny)
        kolumny.addLayout(self._buduj_galerie(), 2)
        prawa = QtWidgets.QVBoxLayout()
        kolumny.addLayout(prawa, 2)
        self.podglad = QtWidgets.QLabel(translate('SurfaceStudio', 'Height preview'))
        self.podglad.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.podglad.setMinimumHeight(145)
        prawa.addWidget(self.podglad)
        self.pre_opis = QtWidgets.QLabel(translate('SurfaceStudio', '2D preview of the pattern.'))
        self.pre_opis.setWordWrap(True)
        prawa.addWidget(self.pre_opis)
        # Sekcja ścian znika w trybie samodzielnej bryły — tam nie ma czego wskazywać.
        self.sekcja_scian = QtWidgets.QWidget()
        sciany = QtWidgets.QVBoxLayout(self.sekcja_scian)
        sciany.setContentsMargins(0, 0, 0, 0)
        sciany.addWidget(QtWidgets.QLabel(translate('SurfaceStudio', 'FACES')))
        sciany.addLayout(self._buduj_operacje())
        self.wybrane = QtWidgets.QLabel('')
        self.wybrane.setWordWrap(True)
        self.wybrane.setStyleSheet('font-weight: bold')
        sciany.addWidget(self.wybrane)
        prawa.addWidget(self.sekcja_scian)
        przewijanie = QtWidgets.QScrollArea()
        przewijanie.setWidgetResizable(True)
        prawa.addWidget(przewijanie, 1)
        zawartosc = QtWidgets.QWidget()
        przewijanie.setWidget(zawartosc)
        f = QtWidgets.QFormLayout(zawartosc)
        # Długie wiersze schodzą pod etykietę zamiast wypychać pola poza widok (przewijanie w bok).
        f.setRowWrapPolicy(QtWidgets.QFormLayout.RowWrapPolicy.WrapLongRows)
        przewijanie.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.formularz = f
        self._buduj_bryle(f)
        self._buduj_ksztalt(f)
        self._buduj_molet(f)
        self._buduj_mieszanie(f)
        self._buduj_obszary(f)
        self._buduj_druk(f)
        self.ostrzezenia = QtWidgets.QLabel('')
        self.ostrzezenia.setWordWrap(True)
        self.ostrzezenia.setStyleSheet('color: ' + kolor_ostrzezen(self))
        uklad.addWidget(self.ostrzezenia)
        self.status = QtWidgets.QLabel(translate('SurfaceStudio', 'Ready. The result will be a separate mesh object.'))
        self.status.setWordWrap(True)
        uklad.addWidget(self.status)
        self.postep = QtWidgets.QProgressBar()
        self.postep.hide()
        uklad.addWidget(self.postep)
        uklad.addLayout(self._buduj_przyciski())
        self._polacz_sygnaly()
        self.odswiez_wybor()
        self.krotkie_podpowiedzi = {}
        self.podpowiedzi.toggled.connect(self.ustaw_podpowiedzi)
        self.podpowiedzi.setChecked(ustawienie('podpowiedzi', True))

    def _buduj_galerie(self):
        lewa = QtWidgets.QVBoxLayout()
        lewa.addWidget(QtWidgets.QLabel(translate('SurfaceStudio', 'PATTERN LIBRARY')))
        self.kategoria = WyborIkon([(WSZYSTKIE, translate('SurfaceStudio', 'All'), ikona_kategorii(WSZYSTKIE))]
                                  + [(k, tr(k), ikona_kategorii(k)) for k in wzory.KATALOG], 4, 34)
        lewa.addWidget(self.kategoria)
        self.szukaj = QtWidgets.QLineEdit()
        self.szukaj.setPlaceholderText(translate('SurfaceStudio', 'Search patterns…'))
        lewa.addWidget(self.szukaj)
        self.lista = QtWidgets.QListWidget()
        self.lista.setViewMode(QtWidgets.QListView.ViewMode.IconMode)
        self.lista.setResizeMode(QtWidgets.QListView.ResizeMode.Adjust)
        self.lista.setMovement(QtWidgets.QListView.Movement.Static)
        self.lista.setIconSize(QtCore.QSize(76, 76))
        self.lista.setGridSize(QtCore.QSize(124, 110))
        self.lista.setWordWrap(True)
        lewa.addWidget(self.lista, 1)
        return lewa

    def _pole_mm(self, f, kod, opis, minimum, maksimum, wartosc, sufiks=' mm', krok=.1, miejsca=2):
        pole = QtWidgets.QDoubleSpinBox()
        pole.setDecimals(miejsca)
        pole.setRange(minimum, maksimum)
        pole.setValue(wartosc)
        pole.setSuffix(sufiks)
        pole.setSingleStep(krok)
        f.addRow(opis, pole)
        return pole

    def _buduj_bryle(self, f):
        """Wymiary samodzielnej bryły (pokrętło, tuleja, płytka, stożek, kula) — tylko w trybie bryły."""
        self.sekcja_bryly = QtWidgets.QWidget()
        g = QtWidgets.QFormLayout(self.sekcja_bryly)
        g.setRowWrapPolicy(QtWidgets.QFormLayout.RowWrapPolicy.WrapLongRows)
        g.setContentsMargins(0, 0, 0, 0)
        naglowek = QtWidgets.QLabel(translate('SurfaceStudio', '<b>Standalone textured solid</b>'))
        g.addRow(naglowek)
        self.ksztalt = WyborIkon([(kod, tr(opis), IKONY / f'ksztalt_{ikona}.svg') for kod, opis, ikona in KSZTALTY_BRYL], 3, 26)
        g.addRow(self.ksztalt)
        self.wymiary = {}
        for kod, opis, mi, ma, w in WYMIARY_BRYL:
            self.wymiary[kod] = self._pole_mm(g, kod, tr(opis), mi, ma, w)
        f.addRow(self.sekcja_bryly)
        self.ksztalt.currentIndexChanged.connect(self.odswiez_wymiary)
        self.sekcja_bryly.hide()

    def odswiez_wymiary(self, *_):
        """Pokazuje tylko wymiary, które dany kształt naprawdę używa."""
        uzywane = WYMIARY_KSZTALTOW[self.ksztalt.currentData()]
        uklad = self.sekcja_bryly.layout()
        for kod, pole in self.wymiary.items():
            uklad.setRowVisible(pole, kod in uzywane)

    def ustaw_tryb(self, bryla):
        """Tryb ścian (domyślny) albo samodzielnej bryły; przełącza widoczne sekcje panelu."""
        self.tryb_bryly = bryla
        self.sekcja_bryly.setVisible(bryla)
        self.sekcja_scian.setVisible(not bryla)
        self.dolaczaj.setVisible(not bryla)
        self.setWindowTitle((translate('SurfaceStudio', 'Surface Studio {0} — textured solid') if bryla else
                             translate('SurfaceStudio', 'Surface Studio {0} — knurling and face textures')).format(WERSJA))
        self.start.setText(translate('SurfaceStudio', 'Create solid') if bryla else translate('SurfaceStudio', 'Apply pattern to selected faces'))
        if bryla:
            self.wskazuj.setChecked(False)
            self.odswiez_wymiary()

    def tryb_bryla(self):
        self.ustaw_tryb(True)

    def tryb_scian(self):
        self.ustaw_tryb(False)
        self.wskazuj.setChecked(True)

    def _buduj_ksztalt(self, f):
        self.dolaczaj = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Add faces to the relief of this solid'))
        self.dolaczaj.setChecked(True)
        f.addRow(self.dolaczaj)
        self.kierunek = WyborIkon([('wypukly', translate('SurfaceStudio', 'Raised'), IKONY / 'kierunek_wypukly.svg'),
                                   ('wklesly', translate('SurfaceStudio', 'Inward'), IKONY / 'kierunek_wklesly.svg')], 2, 22, obok=True)
        f.addRow(translate('SurfaceStudio', 'Relief'), self.kierunek)
        self.pola = {}
        for kod, opis, mi, ma, w in [('podzialka', translate('SurfaceStudio', 'Pitch'), .2, 30, 1),
                                     ('amplituda', translate('SurfaceStudio', 'Relief height / tooth depth'), .01, 10, .5),
                                     ('margines', translate('SurfaceStudio', 'Edge fade / run-out'), 0, 149, .5),
                                     ('krok', translate('SurfaceStudio', 'Maximum mesh step'), .05, 2, .25), ('dopuszczalne_wglebienie', translate('SurfaceStudio', 'Allowed depth¹'), 0, 10, 0)]:
            self.pola[kod] = self._pole_mm(f, kod, opis, mi, ma, w)
        self.uwaga = QtWidgets.QLabel(translate('SurfaceStudio', '¹ The wall thickness is unknown — a depth greater than this value is rejected.'))
        self.uwaga.setWordWrap(True)
        f.addRow(self.uwaga)
        self.skos = self._pole_mm(f, 'skos', translate('SurfaceStudio', 'Additional skew'), -60, 60, 0, '°', 1, 1)
        self.pochylenie = self._pole_mm(f, 'pochylenie', translate('SurfaceStudio', 'Lean (undercut)²'), -60, 60, 0, '°', 5, 1)
        opis = QtWidgets.QLabel(translate('SurfaceStudio', '² Tangential shift proportional to height: leaning teeth, also with an undercut — geometry possible only with 3D printing. No self-intersections by design.'))
        opis.setWordWrap(True)
        f.addRow(opis)
        self.ziarno = QtWidgets.QSpinBox()
        self.ziarno.setRange(0, 999999)
        self.ziarno.setValue(42)
        f.addRow(translate('SurfaceStudio', 'Random seed'), self.ziarno)
        self.strefy = {}
        for kod, opis, mi, ma, w in [('strefa_od', translate('SurfaceStudio', 'Band start'), 0, 99, 0), ('strefa_do', translate('SurfaceStudio', 'Band end'), 1, 100, 100), ('strefa_pas', translate('SurfaceStudio', 'Band fade'), 1, 50, 5)]:
            self.strefy[kod] = self._pole_mm(f, kod, opis, mi, ma, w, ' %', 1, 1)
        opis_strefy = QtWidgets.QLabel(translate('SurfaceStudio', 'Band along the face (for a cylindrical face — along the axis).'))
        opis_strefy.setWordWrap(True)
        f.addRow(opis_strefy)

    def _buduj_molet(self, f):
        naglowek = QtWidgets.QLabel(translate('SurfaceStudio', '<b>Knurl tooth parameters</b>'))
        naglowek.setWordWrap(True)
        f.addRow(naglowek)
        self.kat_zeba = self._pole_mm(f, 'kat_zeba', translate('SurfaceStudio', 'Tooth angle'), 30, 150, 90, '°', 5, 1)
        self.kat_pochylenia = self._pole_mm(f, 'kat_pochylenia', translate('SurfaceStudio', 'Groove helix angle'), 1, 60, 30, '°', 5, 1)
        self.asymetria = QtWidgets.QSpinBox()
        self.asymetria.setRange(ASYMETRIA_DOMYSLNA, 95)
        self.asymetria.setSpecialValueText(translate('SurfaceStudio', 'default for the type'))
        self.asymetria.setValue(ASYMETRIA_DOMYSLNA)
        self.asymetria.setSuffix(' %')
        f.addRow(translate('SurfaceStudio', 'Tooth asymmetry'), self.asymetria)
        self.info_molet = QtWidgets.QLabel('')
        self.info_molet.setWordWrap(True)
        f.addRow(self.info_molet)

    def _buduj_mieszanie(self, f):
        self.drugi = QtWidgets.QComboBox()
        self.drugi.addItem(translate('SurfaceStudio', 'None'), '')
        for grupa in wzory.KATALOG.values():
            for k, opis in grupa:
                self.drugi.addItem(QtGui.QIcon(str(KATALOG / 'miniatury' / (k + '.png'))), tr(opis), k)
        f.addRow(translate('SurfaceStudio', 'Second pattern'), self.drugi)
        self.mieszanie = QtWidgets.QSpinBox()
        self.mieszanie.setRange(0, 100)
        self.mieszanie.setValue(50)
        self.mieszanie.setSuffix(' %')
        f.addRow(translate('SurfaceStudio', 'Share of the second'), self.mieszanie)
        self.gradient = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Smooth transition along the length'))
        f.addRow(self.gradient)
        self.rownanie = QtWidgets.QLineEdit('0.5+0.5*sin(tau*u)*cos(tau*v)')
        f.addRow(translate('SurfaceStudio', 'Equation (u, v)'), self.rownanie)
        self.mapa_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Load a PNG / JPG / SVG image…'))
        f.addRow(translate('SurfaceStudio', 'Texture from image'), self.mapa_przycisk)
        self.mapa_odwroc = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Invert (light = recessed)'))
        f.addRow(self.mapa_odwroc)
        self.mapa_kontrast = self._pole_mm(f, 'mapa_kontrast', translate('SurfaceStudio', 'Image brightness curve'), .3, 3, 1, '', .1, 2)
        self.mapa_wygladzanie = QtWidgets.QSpinBox()
        self.mapa_wygladzanie.setRange(0, 4)
        self.mapa_wygladzanie.setSuffix(' px')
        f.addRow(translate('SurfaceStudio', 'Image smoothing'), self.mapa_wygladzanie)
        self.mapa_surowa = self.mapa_zrodlo = None
        self.mapa_odwroc.toggled.connect(self.przelicz_mape)
        self.mapa_kontrast.valueChanged.connect(self.przelicz_mape)
        self.mapa_wygladzanie.valueChanged.connect(self.przelicz_mape)

    def _buduj_obszary(self, f):
        """Molet dokładny, gładki pas przy otworach, strefy z własnymi wzorami, maski."""
        f.addRow(QtWidgets.QLabel(translate('SurfaceStudio', '<b>Pattern areas</b>')))
        self.molet_dokladny = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Exact knurl on flat and cylindrical faces'))
        self.molet_dokladny.setChecked(True)
        f.addRow(self.molet_dokladny)
        self.pola['margines_otworow'] = self._pole_mm(f, 'margines_otworow', translate('SurfaceStudio', 'Smooth band around holes'), 0, 100, 0)
        self.strefy_tabela = QtWidgets.QTableWidget(0, 6)
        self.strefy_tabela.setHorizontalHeaderLabels([translate('SurfaceStudio', 'U from %'), translate('SurfaceStudio', 'U to %'),
                                                    translate('SurfaceStudio', 'V from %'), translate('SurfaceStudio', 'V to %'),
                                                    translate('SurfaceStudio', 'Pattern'), translate('SurfaceStudio', 'Height')])
        self.strefy_tabela.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.strefy_tabela.setMinimumHeight(90)
        f.addRow(self.strefy_tabela)
        przyciski = QtWidgets.QHBoxLayout()
        for tekst, akcja in ((translate('SurfaceStudio', 'Add zone'), lambda: self.dodaj_strefe()), (translate('SurfaceStudio', 'Remove zone'), self.usun_strefe)):
            b = QtWidgets.QPushButton(tekst)
            b.clicked.connect(akcja)
            przyciski.addWidget(b)
        f.addRow(translate('SurfaceStudio', 'Zones on the face'), przyciski)
        rzad = QtWidgets.QHBoxLayout()
        self.maska_obraz_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'From image…'))
        self.maska_szkic_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'From sketch'))
        self.maska_usun_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Remove mask'))
        for b, akcja in ((self.maska_obraz_przycisk, lambda: self.wczytaj_maske_obrazu()),
                         (self.maska_szkic_przycisk, lambda: self.maska_ze_szkicu()), (self.maska_usun_przycisk, self.usun_maske)):
            b.clicked.connect(akcja)
            rzad.addWidget(b)
        f.addRow(translate('SurfaceStudio', 'Pattern mask'), rzad)
        self.maska_opis = QtWidgets.QLabel(translate('SurfaceStudio', 'No mask — pattern on the whole face.'))
        self.maska_opis.setWordWrap(True)
        f.addRow(self.maska_opis)
        self.maska_odwroc = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Invert mask'))
        f.addRow(self.maska_odwroc)
        self.pola['maska_przejscie'] = self._pole_mm(f, 'maska_przejscie', translate('SurfaceStudio', 'Mask transition width'), 0, 50, 1)
        self.maska = self.maska_szkic = None

    def dodaj_strefe(self, s=None):
        """Wiersz strefy: zakresy w % rozwinięcia ściany, wzór (pusty = główny) i wysokość."""
        s = s or dict(u0=0, u1=1, v0=0, v1=1)
        w = self.strefy_tabela.rowCount()
        self.strefy_tabela.insertRow(w)
        for k, klucz in enumerate(('u0', 'u1', 'v0', 'v1')):
            pole = QtWidgets.QSpinBox()
            pole.setRange(0, 100)
            pole.setValue(round(float(s.get(klucz, k % 2)) * 100))
            self.strefy_tabela.setCellWidget(w, k, pole)
        wybor = QtWidgets.QComboBox()
        wybor.addItem(translate('SurfaceStudio', '(main)'), '')
        for grupa in wzory.KATALOG.values():
            for kod, nazwa in grupa:
                wybor.addItem(tr(nazwa), kod)
        wybor.setCurrentIndex(max(0, wybor.findData(s.get('wzor', ''))))
        self.strefy_tabela.setCellWidget(w, 4, wybor)
        wys = QtWidgets.QDoubleSpinBox()
        wys.setRange(0, 10)
        wys.setDecimals(2)
        wys.setSuffix(' mm')
        wys.setValue(float(s.get('amplituda', self.pola['amplituda'].value())))
        self.strefy_tabela.setCellWidget(w, 5, wys)

    def usun_strefe(self):
        wiersz = self.strefy_tabela.currentRow()
        self.strefy_tabela.removeRow(wiersz if wiersz >= 0 else self.strefy_tabela.rowCount() - 1)

    def lista_stref(self):
        wynik = []
        for w in range(self.strefy_tabela.rowCount()):
            u0, u1, v0, v1 = (self.strefy_tabela.cellWidget(w, k).value() / 100 for k in range(4))
            s = dict(u0=u0, u1=u1, v0=v0, v1=v1, pas=.05, amplituda=self.strefy_tabela.cellWidget(w, 5).value())
            if self.strefy_tabela.cellWidget(w, 4).currentData():
                s['wzor'] = self.strefy_tabela.cellWidget(w, 4).currentData()
            wynik.append(s)
        return wynik

    def wczytaj_maske_obrazu(self, nazwa=None):
        nazwa = nazwa or QtWidgets.QFileDialog.getOpenFileName(self, translate('SurfaceStudio', 'Pattern mask'), '', translate('SurfaceStudio', 'Images (*.png *.svg *.jpg *.bmp)'))[0]
        if not nazwa:
            return
        try:
            self.maska = wczytaj_obraz(nazwa)
        except ValueError as e:
            self.status.setText(tekst_bledu(e))
            return
        self.maska_opis.setText(translate('SurfaceStudio', 'Image mask: {0} (white — pattern, black — smooth or second pattern).').format(Path(nazwa).name))

    def maska_ze_szkicu(self, obj=None):
        szkice = [o for o in Gui.Selection.getSelection() if hasattr(o, 'Shape') and getattr(o.Shape, 'Wires', None)]
        obj = obj or (szkice[0] if szkice else None)
        if obj is None:
            self.status.setText(translate('SurfaceStudio', 'Select a sketch with a closed contour in the tree, then click “From sketch”.'))
            return
        try:
            self.maska_szkic = maska_ze_szkicu(obj, self.pola['maska_przejscie'].value())
        except Exception as e:
            self.status.setText(translate('SurfaceStudio', 'Sketch mask error: {0}').format(tekst_bledu(e)))
            return
        self.maska_opis.setText(translate('SurfaceStudio', 'Sketch mask: {0} (contours: {1}). Pattern inside the contours, projected along the sketch normal.')
                                .format(obj.Label, len(self.maska_szkic['wielokaty'])))

    def usun_maske(self):
        self.maska = self.maska_szkic = None
        self.maska_opis.setText(translate('SurfaceStudio', 'No mask — pattern on the whole face.'))

    def _buduj_druk(self, f):
        self.profil = QtWidgets.QComboBox()
        for nazwa in drukowalnosc.PROFILE:
            self.profil.addItem(tr(drukowalnosc.NAZWY_PROFILI[nazwa]), nazwa)
        self.profil.setCurrentIndex(1)
        f.addRow(translate('SurfaceStudio', 'Printer profile'), self.profil)
        self.kontrola = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Global self-intersection check (in the computation process)'))
        self.kontrola.setChecked(True)
        f.addRow(self.kontrola)
        self.limit = QtWidgets.QSpinBox()
        self.limit.setRange(10, 3600)
        self.limit.setValue(600)
        self.limit.setSuffix(' s')
        f.addRow(translate('SurfaceStudio', 'Computation time limit'), self.limit)
        self.eksport = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Also prepare a 3MF file'))
        f.addRow(self.eksport)
        self.zgodnosc = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Compatibility mode: triangulation in the GUI (may block)'))
        f.addRow(self.zgodnosc)
        self.interpreter_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Choose Python interpreter…'))
        f.addRow(self.interpreter_przycisk)
        self.ukryj = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Hide the source solid after success (without deleting it)'))
        self.ukryj.setChecked(True)
        f.addRow(self.ukryj)

    def _widzet(self, klucz):
        if '.' in klucz:
            slownik, nazwa = klucz.split('.')
            return getattr(self, slownik).get(nazwa)
        return getattr(self, klucz, None)

    def ustaw_podpowiedzi(self, wlaczone):
        """Dymki objaśniające (pomoc.TEKSTY) albo krótkie podpowiedzi domyślne."""
        for klucz, tekst in pomoc.TEKSTY.items():
            widzet = self._widzet(klucz)
            if widzet is None:
                continue
            self.krotkie_podpowiedzi.setdefault(klucz, widzet.toolTip())
            # Tekst sformatowany jako HTML, aby Qt zawijał długi dymek.
            dymek = f'<qt>{tr(tekst)}</qt>' if wlaczone else self.krotkie_podpowiedzi[klucz]
            for w in [widzet, *widzet.findChildren(QtWidgets.QAbstractButton)]:
                w.setToolTip(dymek)
            uklad = widzet.parentWidget().layout() if widzet.parentWidget() else None
            etykieta = uklad.labelForField(widzet) if isinstance(uklad, QtWidgets.QFormLayout) else None
            if etykieta is not None:
                etykieta.setToolTip(dymek)
        zapisz_ustawienie('podpowiedzi', wlaczone)
        self.odswiez_liste()

    def _przycisk_operacji(self, tekst, ikona, opis, akcja, przelacznik=False):
        b = QtWidgets.QToolButton()
        b.setText(tekst)
        b.setToolTip(opis)
        b.setIcon(QtGui.QIcon(str(IKONY / ikona)))
        b.setIconSize(QtCore.QSize(28, 28))
        b.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        b.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Preferred)
        b.setMinimumWidth(10)
        b.setCheckable(przelacznik)
        (b.toggled if przelacznik else b.clicked).connect(akcja)
        return b

    def _buduj_operacje(self):
        uklad = QtWidgets.QHBoxLayout()
        uklad.setSpacing(3)
        self.wskazuj = self._przycisk_operacji(translate('SurfaceStudio', 'Pick faces'), 'ksztalt_sciana.svg',
                                               translate('SurfaceStudio', 'Click faces in the 3D view (Ctrl — more faces). Also works on the relief.'),
                                               self.przelacz_wskazywanie, True)
        self.wyczysc_przycisk = self._przycisk_operacji(translate('SurfaceStudio', 'Clear selection'), 'wyczysc.svg', translate('SurfaceStudio', 'Deselect all selected faces'),
                                                        lambda: self.wskazywanie.wyczysc())
        self.wczytaj_przycisk = self._przycisk_operacji(translate('SurfaceStudio', 'Load settings'), 'pol_edytuj.svg',
                                                        translate('SurfaceStudio', 'Show the pattern and parameters of the selected textured face to change them'),
                                                        self.wczytaj_z_obiektu)
        self.usun_przycisk = self._przycisk_operacji(translate('SurfaceStudio', 'Remove relief'), 'pol_usun.svg', translate('SurfaceStudio', 'Remove the relief from the selected faces (Ctrl+Z undoes)'),
                                                     self.usun_sciany)
        self.eksport_przycisk = self._przycisk_operacji(translate('SurfaceStudio', 'Export STL/3MF'), 'pol_eksport.svg', translate('SurfaceStudio', 'Save the relief to a file for printing'),
                                                        self.eksportuj_zaznaczony)
        for b in (self.wskazuj, self.wyczysc_przycisk, self.wczytaj_przycisk, self.usun_przycisk, self.eksport_przycisk):
            uklad.addWidget(b)
        return uklad

    def przelacz_wskazywanie(self, wlaczone):
        if wlaczone and not self.wskazywanie.wlacz():
            self.status.setText(translate('SurfaceStudio', 'No open 3D view — open a document with a solid.'))
        if not wlaczone:
            self.wskazywanie.wylacz()
        self.odswiez_wybor()

    def odswiez_wybor(self):
        self.wybrane.setText(self.wskazywanie.opis())

    def showEvent(self, zdarzenie):
        super().showEvent(zdarzenie)
        if self.wskazuj.isChecked():
            self.wskazywanie.wlacz()   # widok 3D mógł się zmienić od ostatniego otwarcia
        else:
            self.wskazuj.setChecked(True)

    def hideEvent(self, zdarzenie):
        self.wskazywanie.wylacz()
        super().hideEvent(zdarzenie)

    def sciany_do_pracy(self):
        """Ściany wskazane w panelu, a gdy brak — zaznaczenie FreeCAD."""
        if self.wskazywanie.nazwy:
            obj = self.wskazywanie.zrodlo
            if obj is None or obj.Document.getObject(obj.Name) is None:
                self.wskazywanie.wyczysc()
                raise ValueError(translate('SurfaceStudio', 'The selected solid no longer exists. Select the faces again.'))
            return obj, list(self.wskazywanie.nazwy)
        return pobierz_sciany()

    def _buduj_przyciski(self):
        """Główna akcja (nałożenie wzoru) stoi pierwsza, jest większa i zielona — nie da się jej przeoczyć
        wśród przycisków pomocniczych; Podpowiedzi, Zestawy, Opcje i Zamknij są odsunięte w prawo."""
        przyciski = QtWidgets.QHBoxLayout()
        self.start = QtWidgets.QPushButton(translate('SurfaceStudio', 'Apply pattern to selected faces'))
        wyroznij_glowny(self.start)
        self.podglad3d = QtWidgets.QPushButton(translate('SurfaceStudio', 'Preview on model'))
        self.podglad3d.setToolTip(translate('SurfaceStudio', 'Quick, simplified relief in the 3D view (temporary object, the relief is not changed)'))
        self.stop = QtWidgets.QPushButton(translate('SurfaceStudio', 'Cancel'))
        self.stop.setEnabled(False)
        for w, akcja in ((self.start, self.generuj), (self.podglad3d, self.podglad_na_modelu), (self.stop, self.anuluj)):
            w.clicked.connect(akcja)
            przyciski.addWidget(w)
        przyciski.addStretch(1)
        self.podpowiedzi = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Tooltips'))
        self.podpowiedzi.setToolTip(translate('SurfaceStudio', 'Show tooltips explaining how each setting changes the result'))
        przyciski.addWidget(self.podpowiedzi)
        self.zestawy_przycisk = self._przycisk_menu(translate('SurfaceStudio', 'Presets'),
            translate('SurfaceStudio', 'Saved setting presets: apply, save current, import or export the library'), self.odswiez_menu_zestawow)
        self.opcje = self._przycisk_menu(translate('SurfaceStudio', 'Options'),
            translate('SurfaceStudio', 'Interface language, restore defaults, diagnostic report'), self.odswiez_menu_opcji)
        zamknij = QtWidgets.QPushButton(translate('SurfaceStudio', 'Close'))
        zamknij.clicked.connect(self.close)
        for w in (self.zestawy_przycisk, self.opcje, zamknij):
            przyciski.addWidget(w)
        return przyciski

    def _przycisk_menu(self, tekst, dymek, przed_pokazaniem):
        przycisk = QtWidgets.QToolButton()
        przycisk.setText(tekst)
        przycisk.setToolTip(dymek)
        przycisk.setPopupMode(QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup)
        przycisk.setMenu(QtWidgets.QMenu(przycisk))
        przycisk.menu().aboutToShow.connect(przed_pokazaniem)
        return przycisk

    # ---------------------------------------------------------- zestawy użytkownika

    def plik_zestawow(self):
        return Path(App.getUserAppDataDir()) / 'SurfaceStudio-zestawy.json'

    def odswiez_menu_zestawow(self):
        menu = self.zestawy_przycisk.menu()
        menu.clear()
        try:
            biblioteka = zestawy.wczytaj(self.plik_zestawow())
        except (ValueError, OSError) as e:
            biblioteka = {}
            self.status.setText(translate('SurfaceStudio', 'Preset library error: {0}').format(tekst_bledu(e)))
        for nazwa in sorted(biblioteka, key=str.lower):
            menu.addAction(nazwa).triggered.connect(lambda _=False, n=nazwa: self.zastosuj_zestaw(n))
        if biblioteka:
            menu.addSeparator()
        menu.addAction(translate('SurfaceStudio', 'Save current settings as a preset…')).triggered.connect(lambda: self.zapisz_zestaw())
        usun = menu.addMenu(translate('SurfaceStudio', 'Delete preset'))
        usun.setEnabled(bool(biblioteka))
        for nazwa in sorted(biblioteka, key=str.lower):
            usun.addAction(nazwa).triggered.connect(lambda _=False, n=nazwa: self.usun_zestaw(n))
        menu.addAction(translate('SurfaceStudio', 'Import presets from file…')).triggered.connect(lambda: self.importuj_zestawy())
        menu.addAction(translate('SurfaceStudio', 'Export library to file…')).triggered.connect(lambda: self.eksportuj_zestawy())

    def zapisz_zestaw(self, nazwa=None):
        if nazwa is None:
            nazwa, ok = QtWidgets.QInputDialog.getText(self, translate('SurfaceStudio', 'Save preset'), translate('SurfaceStudio', 'Preset name:'))
            if not ok:
                return
        p = parametry_do_zapisu(self.ustawienia())
        for k in ('ksztalt', 'eksport_3mf'):
            p.pop(k, None)   # zestaw opisuje wzór, nie miejsce jego użycia
        try:
            zestawy.dodaj(self.plik_zestawow(), nazwa, p)
        except (ValueError, OSError) as e:
            self.status.setText(translate('SurfaceStudio', 'Error: {0}').format(tekst_bledu(e)))
            return
        self.status.setText(translate('SurfaceStudio', 'Preset “{0}” saved.').format(nazwa.strip()))

    def zastosuj_zestaw(self, nazwa):
        try:
            p = zestawy.wczytaj(self.plik_zestawow())[nazwa]
            # Zestaw mógł przyjść z importu: sprawdzamy go tą samą walidacją co parametry z panelu.
            silnik.parametry({**self.domyslne, **p, 'ksztalt': 'plytka', 'szerokosc': 300, 'wysokosc': 300, 'grubosc': 100, 'otwor': 0})
            self.zastosuj(p)
        except (KeyError, ValueError, TypeError, OSError) as e:
            self.status.setText(translate('SurfaceStudio', 'Preset error: {0}').format(tekst_bledu(e)))
            return
        self.status.setText(translate('SurfaceStudio', 'Preset “{0}” applied.').format(nazwa))

    def usun_zestaw(self, nazwa):
        zestawy.usun(self.plik_zestawow(), nazwa)
        self.status.setText(translate('SurfaceStudio', 'Preset “{0}” deleted.').format(nazwa))

    def importuj_zestawy(self, plik=None):
        plik = plik or QtWidgets.QFileDialog.getOpenFileName(self, translate('SurfaceStudio', 'Import presets'), '', translate('SurfaceStudio', 'Surface Studio presets (*.json)'))[0]
        if not plik:
            return
        try:
            nowe = zestawy.importuj(self.plik_zestawow(), plik)
        except (ValueError, OSError) as e:
            self.status.setText(translate('SurfaceStudio', 'Import error: {0}').format(tekst_bledu(e)))
            return
        self.status.setText(translate('SurfaceStudio', 'Presets imported: {0} new.').format(nowe))

    def eksportuj_zestawy(self, plik=None):
        plik = plik or QtWidgets.QFileDialog.getSaveFileName(self, translate('SurfaceStudio', 'Export presets'), 'SurfaceStudio-zestawy.json',
                                                             translate('SurfaceStudio', 'Surface Studio presets (*.json)'))[0]
        if not plik:
            return
        try:
            zestawy.eksportuj(self.plik_zestawow(), plik)
        except (ValueError, OSError) as e:
            self.status.setText(translate('SurfaceStudio', 'Export error: {0}').format(tekst_bledu(e)))
            return
        self.status.setText(translate('SurfaceStudio', 'Preset library exported: {0}').format(plik))

    def _polacz_sygnaly(self):
        self.kategoria.currentIndexChanged.connect(self.odswiez_liste)
        self.szukaj.textChanged.connect(self.odswiez_liste)
        self.mapa_przycisk.clicked.connect(self.wczytaj_mape)
        self.interpreter_przycisk.clicked.connect(self.wybierz_interpreter)
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.uruchom_podglad)
        liczbowe = [*self.pola.values(), *self.strefy.values(), self.skos, self.pochylenie, self.ziarno, self.mieszanie,
                    self.kat_zeba, self.kat_pochylenia, self.asymetria]
        for w in liczbowe:
            w.valueChanged.connect(self.zaplanuj_podglad)
        for w in (self.kierunek, self.drugi, self.profil):
            w.currentIndexChanged.connect(self.zaplanuj_podglad)
        self.gradient.toggled.connect(self.zaplanuj_podglad)
        self.rownanie.textChanged.connect(self.zaplanuj_podglad)
        self.lista.currentItemChanged.connect(self.zaplanuj_podglad)
        self.pola['podzialka'].valueChanged.connect(self._podzialka_zmieniona)
        for sygnal in (self.lista.currentItemChanged, self.profil.currentIndexChanged, self.drugi.currentIndexChanged):
            sygnal.connect(self.dobierz_podzialke)

    def _podzialka_zmieniona(self, *_):
        if not self._dobieram:
            self.podzialka_reczna = True

    def dobierz_podzialke(self, *_):
        """Podziałka, której użytkownik nie zmieniał, idzie za wzorem: wzory z drobnym szczegółem dostają
        taką, przy której rowki nie są węższe niż dysza (zgłoszenie z FreeCAD 26.3: szlif perłowy przy 1 mm)."""
        if self.podzialka_reczna or not self.kod_wzoru() or not hasattr(self, 'domyslne'):
            return
        p = dict(wzor=self.kod_wzoru(), wzor2=self.drugi.currentData() or '')
        zalecana = drukowalnosc.zalecana_podzialka(p, self.profil.currentData(), float(self.domyslne['podzialka']))
        pole = self.pola['podzialka']
        if abs(pole.value() - zalecana) < 1e-9:
            return
        self._dobieram = True
        try:
            pole.setValue(zalecana)
        finally:
            self._dobieram = False
        if zalecana > float(self.domyslne['podzialka']):
            self.status.setText(translate('SurfaceStudio', 'Pitch set to {0} mm for this pattern, so that its finest grooves are not narrower than the nozzle. You can change it.').format(
                QtCore.QLocale().toString(float(zalecana), 'f', 1)))

    # ---------------------------------------------------------- galeria i ustawienia

    def odswiez_liste(self, *_):
        kod = self.kod_wzoru()
        self.lista.blockSignals(True)
        self.lista.clear()
        kat = self.kategoria.currentData()
        filtr = self.szukaj.text().casefold()
        for grupa, pozycje in wzory.KATALOG.items():
            if kat != WSZYSTKIE and grupa != kat:
                continue
            for k, opis in pozycje:
                opis = tr(opis)
                if filtr not in opis.casefold():
                    continue
                item = QtWidgets.QListWidgetItem(QtGui.QIcon(str(KATALOG / 'miniatury' / (k + '.png'))), opis)
                item.setData(QtCore.Qt.ItemDataRole.UserRole, k)
                item.setToolTip(self.opis_wzoru(k, tr(grupa), opis))
                self.lista.addItem(item)
        self.lista.blockSignals(False)
        self.wybierz(kod)

    def opis_wzoru(self, kod, grupa, nazwa):
        tekst = f'{grupa} — {nazwa}'
        if not getattr(self, 'podpowiedzi', None) or not self.podpowiedzi.isChecked():
            return tekst
        opis = tr(pomoc.OPISY_WZOROW[kod]) if kod in pomoc.OPISY_WZOROW else ''
        return f'<qt><b>{nazwa}</b><br>{opis}</qt>' if opis else tekst

    def wybierz(self, kod):
        for i in range(self.lista.count()):
            if self.lista.item(i).data(QtCore.Qt.ItemDataRole.UserRole) == kod:
                self.lista.setCurrentRow(i)
                return
        if self.lista.count():
            self.lista.setCurrentRow(0)
        else:
            self.podglad.clear()
            self.pre_opis.setText(translate('SurfaceStudio', 'No matching patterns.'))

    def kod_wzoru(self):
        item = self.lista.currentItem()
        return item.data(QtCore.Qt.ItemDataRole.UserRole) if item else ''

    def wybierz_interpreter(self):
        exe, _ = QtWidgets.QFileDialog.getOpenFileName(self, translate('SurfaceStudio', 'Select the Python interpreter shipped with FreeCAD'))
        if exe:
            self.exe, self.args = exe, []
            self.status.setText(translate('SurfaceStudio', 'Interpreter: {0}').format(exe))
            self.zaplanuj_podglad()

    def wczytaj_mape(self):
        nazwa, _ = QtWidgets.QFileDialog.getOpenFileName(self, translate('SurfaceStudio', 'Height map'), '', translate('SurfaceStudio', 'Images (*.png *.svg *.jpg *.bmp)'))
        if not nazwa:
            return
        try:
            self.mapa_surowa = wczytaj_obraz(nazwa)
        except ValueError as e:
            self.status.setText(tekst_bledu(e))
            return
        self.mapa_zrodlo = opis_oryginalu(nazwa)
        self.przelicz_mape()
        self.mapa_przycisk.setText(Path(nazwa).name)
        self.kategoria.setCurrentIndex(0)
        self.szukaj.clear()
        self.wybierz('mapa')
        self.zaplanuj_podglad()

    def przywroc_mape(self, zrodlo):
        """Oryginał mapy z zapisanych parametrów; obróbkę liczymy od nowa z zapisanymi ustawieniami."""
        self.mapa_surowa, self.mapa_zrodlo = zrodlo['surowa'], {k: zrodlo[k] for k in ('plik', 'obraz') if k in zrodlo}
        for w, ustaw, wartosc in ((self.mapa_odwroc, 'setChecked', bool(zrodlo.get('odwroc'))),
                                  (self.mapa_kontrast, 'setValue', float(zrodlo.get('kontrast', 1))),
                                  (self.mapa_wygladzanie, 'setValue', int(zrodlo.get('wygladzanie', 0)))):
            w.blockSignals(True)
            getattr(w, ustaw)(wartosc)
            w.blockSignals(False)
        self.mapa_przycisk.setText(zrodlo.get('plik') or translate('SurfaceStudio', 'Loaded image'))
        self.przelicz_mape()

    def przelicz_mape(self, *_):
        if self.mapa_surowa is None:
            return
        w, h, dane = self.mapa_surowa
        self.mapa = wzory.przetworz_mape(w, h, dane, self.mapa_odwroc.isChecked(), self.mapa_kontrast.value(),
                                         self.mapa_wygladzanie.value())
        self.zaplanuj_podglad()

    def ustawienia(self):
        p = {k: w.value() for k, w in self.pola.items()}
        p.update(ksztalt='powierzchnia', wzor=self.kod_wzoru(), kierunek=self.kierunek.currentData(),
                 wzor2=self.drugi.currentData(), skos=self.skos.value(), ziarno=self.ziarno.value(),
                 mieszanie=self.mieszanie.value() / 100, gradient=self.gradient.isChecked(), rownanie=self.rownanie.text(),
                 eksport_3mf=self.eksport.isChecked(), pochylenie=self.pochylenie.value(), kat_zeba=self.kat_zeba.value(),
                 kat_pochylenia=self.kat_pochylenia.value(), kontrola_przeciec=self.kontrola.isChecked())
        if self.asymetria.value() != ASYMETRIA_DOMYSLNA:
            p['asymetria'] = self.asymetria.value() / 100
        p.update({k: w.value() / 100 for k, w in self.strefy.items()})
        if self.mapa is not None:
            p['mapa'] = self.mapa
        if self.mapa_surowa is not None and 'mapa' in (p['wzor'], p['wzor2']):
            # Oryginał i ustawienia obróbki: po ponownym otwarciu można zmienić kontrast bez wczytywania pliku.
            p['mapa_zrodlo'] = dict(self.mapa_zrodlo or {}, surowa=self.mapa_surowa, odwroc=self.mapa_odwroc.isChecked(),
                                    kontrast=self.mapa_kontrast.value(), wygladzanie=self.mapa_wygladzanie.value())
        p['molet_dokladny'] = self.molet_dokladny.isChecked()
        if self.strefy_tabela.rowCount():
            p['strefy'] = self.lista_stref()
        if self.maska is not None:
            p['maska'], p['maska_odwroc'] = self.maska, self.maska_odwroc.isChecked()
        if self.maska_szkic is not None:
            p['maska_szkic'] = dict(self.maska_szkic, odwroc=self.maska_odwroc.isChecked())
        if self.tryb_bryly:
            p.update(self.wymiary_bryly())
        return p

    def wymiary_bryly(self):
        """Parametry silnika dla samodzielnej bryły; tuleja to walec z otworem."""
        kod = self.ksztalt.currentData()
        w = {k: pole.value() for k, pole in self.wymiary.items()}
        if kod != 'tuleja':
            w['otwor'] = 0
        if kod != 'plytka':
            w['grubosc'] = max(w['grubosc'], .4)
        if kod == 'kula':
            w['wysokosc'] = w['szerokosc']
        return dict(w, ksztalt='walec' if kod == 'tuleja' else kod)

    def zastosuj(self, p):
        """Ustawia pola panelu według zapisanych parametrów (edycja wyniku)."""
        self.podzialka_reczna = True   # wczytane ustawienia są świadomym wyborem — wzór ich nie nadpisuje
        for k, w in self.pola.items():
            if k in p:
                w.setValue(float(p[k]))
        for w, k in ((self.kierunek, 'kierunek'), (self.drugi, 'wzor2')):
            i = w.findData(p.get(k, ''))
            if i >= 0:
                w.setCurrentIndex(i)
        for w, k, skala in ((self.skos, 'skos', 1), (self.pochylenie, 'pochylenie', 1), (self.ziarno, 'ziarno', 1),
                            (self.mieszanie, 'mieszanie', 100), (self.kat_zeba, 'kat_zeba', 1), (self.kat_pochylenia, 'kat_pochylenia', 1)):
            if k in p:
                w.setValue(type(w.value())(float(p[k]) * skala))
        self.asymetria.setValue(round(float(p['asymetria']) * 100) if 'asymetria' in p else ASYMETRIA_DOMYSLNA)
        for k, w in self.strefy.items():
            if k in p:
                w.setValue(float(p[k]) * 100)
        self.gradient.setChecked(bool(p.get('gradient', False)))
        self.rownanie.setText(p.get('rownanie', self.rownanie.text()))
        self.kontrola.setChecked(bool(p.get('kontrola_przeciec', True)))
        if p.get('mapa_zrodlo', {}).get('surowa'):
            self.przywroc_mape(p['mapa_zrodlo'])
        elif p.get('mapa'):
            self.mapa, self.mapa_surowa = p['mapa'], None   # wynik z 0.7: zapisana mapa jest już przetworzona
        self.molet_dokladny.setChecked(bool(p.get('molet_dokladny', True)))
        self.strefy_tabela.setRowCount(0)
        for s in p.get('strefy') or []:
            self.dodaj_strefe(s)
        self.usun_maske()
        self.maska, self.maska_szkic = p.get('maska'), p.get('maska_szkic')
        self.maska_odwroc.setChecked(bool(p.get('maska_odwroc') or (self.maska_szkic or {}).get('odwroc')))
        if self.maska is not None or self.maska_szkic is not None:
            self.maska_opis.setText(translate('SurfaceStudio', 'Mask loaded from saved settings.'))
        self.kategoria.setCurrentIndex(0)
        self.szukaj.clear()
        self.wybierz(p.get('wzor', ''))

    # ---------------------------------------------------------- ostrzeżenia i podgląd

    def odswiez_ostrzezenia(self):
        p = self.ustawienia()
        teksty = drukowalnosc.ostrzezenia(p, self.profil.currentData())
        self.ostrzezenia.setText('\n'.join('⚠ ' + tekst_bledu(t) for t in teksty))
        self.info_molet.setText(self._opis_moletu(p))

    def _opis_moletu(self, p):
        if p['wzor'] not in moletowanie.TYPY:
            return translate('SurfaceStudio', 'Tooth parameters apply to patterns in the “Exact knurling” category.')
        try:
            _, teoretyczna = moletowanie.zbuduj_profil(p['podzialka'], p['amplituda'], p['kat_zeba'],
                                                       float(p.get('asymetria', moletowanie.TYPY[p['wzor']][3])))
        except ValueError as e:
            return translate('SurfaceStudio', 'Tooth parameter error: {0}').format(tekst_bledu(e))
        uzyta = min(teoretyczna, p['amplituda'])
        return translate('SurfaceStudio', 'Sharp tooth depth {0:.3f} mm, used {1:.3f} mm. On flat and cylindrical faces the knurl is built exactly; on other faces it is sampled by the mesh (reduce “Maximum mesh step” for sharper edges).').format(teoretyczna, uzyta)

    def zaplanuj_podglad(self, *_):
        self.odswiez_ostrzezenia()
        if self.proces is None:
            self.timer.start(250)

    def uruchom_podglad(self):
        if not self.exe or not self.kod_wzoru() or self.proces is not None:
            return
        if self.pre_proces is not None:
            self.pre_ponow = True
            return
        p = self.ustawienia()
        self.pre_tmp = tempfile.TemporaryDirectory(prefix='ss_preview_')
        k = Path(self.pre_tmp.name)
        (k / 'p.json').write_text(json.dumps(p), encoding='utf-8')
        self.pre_wynik = k / 'p.ppm'
        self.pre_proces = QtCore.QProcess(self)
        self.pre_proces.finished.connect(self.koniec_podgladu)
        self.pre_proces.errorOccurred.connect(self.blad_podgladu)
        self.pre_proces.start(self.exe, self.args + [str(KATALOG / 'podglad.py'), str(k / 'p.json'), str(self.pre_wynik)])

    def blad_podgladu(self, blad):
        if blad == QtCore.QProcess.ProcessError.FailedToStart:
            self.koniec_podgladu(1, None)

    def koniec_podgladu(self, kod, _stan):
        if self.pre_proces is None:
            return
        if kod == 0 and self.pre_wynik.is_file():
            img = QtGui.QPixmap(str(self.pre_wynik))
            self.podglad.setPixmap(img.scaled(145, 145, QtCore.Qt.AspectRatioMode.KeepAspectRatio, QtCore.Qt.TransformationMode.SmoothTransformation))
            # Rzeczywisty rozmiar pokazanego pola: drobne wzory są powiększone (mniej okresów), a bez
            # skali podgląd sugerował szczegóły, których siatka i drukarka przy tej podziałce nie oddadzą.
            bok = wzory.OKRESY_PODGLADU.get(self.kod_wzoru(), 4) * self.pola['podzialka'].value()
            self.pre_opis.setText(translate('SurfaceStudio', '2D preview of a {0} × {0} mm area (not the final geometry).').format(
                QtCore.QLocale().toString(float(bok), 'f', 1)))   # przecinek dziesiętny jak w polach panelu
        else:
            self.pre_opis.setText(translate('SurfaceStudio', 'Preview unavailable: check the map, equation or tooth parameters.'))
        self.pre_proces.deleteLater()
        self.pre_proces = None
        self.pre_tmp.cleanup()
        self.pre_tmp = None
        if self.pre_ponow:
            self.pre_ponow = False
            self.zaplanuj_podglad()

    # ---------------------------------------------------------- edycja wcześniejszego wyniku

    def wczytaj_z_obiektu(self):
        """Wzór i parametry wybranej ściany z reliefem."""
        try:
            zrodlo, nazwy = self.sciany_do_pracy()
            wpisy = dopasuj_wpisy(zrodlo, wpisy_reliefu(znajdz_relief(zrodlo)))
        except ValueError as e:
            self.status.setText(translate('SurfaceStudio', 'Error: {0}').format(tekst_bledu(e)))
            return
        nazwa = next((n for n in nazwy if n in wpisy), None)
        if nazwa is None:
            self.status.setText(translate('SurfaceStudio', 'The selected face has no relief yet.'))
            return
        self.zastosuj(wpisy[nazwa]['parametry'])
        self.status.setText(translate('SurfaceStudio', 'Settings of face {0} loaded. Change them and apply the pattern again — the face will be replaced.').format(nazwa))

    def edytuj_relief(self, relief):
        """Dwuklik w drzewie: ściany reliefu stają się wyborem, panel pokazuje ustawienia pierwszej z nich."""
        try:
            wpisy = dopasuj_wpisy(relief.Zrodlo, wpisy_reliefu(relief))
        except ValueError as e:
            self.status.setText(translate('SurfaceStudio', 'Error: {0}').format(tekst_bledu(e)))
            return
        self.wskazywanie.zrodlo = relief.Zrodlo
        self.wskazywanie.nazwy = sorted(wpisy, key=lambda n: int(n[4:]))
        self.odswiez_wybor()
        if wpisy:
            self.zastosuj(wpisy[self.wskazywanie.nazwy[0]]['parametry'])
        self.status.setText(translate('SurfaceStudio', 'Editing the relief: change the settings and apply the pattern to replace the selected faces.'))

    def aktualizuj_relief(self, relief, automatycznie=False):
        """Przelicza relief po zmianie bryły z zachowaniem wzorów i parametrów każdej ściany."""
        if self.proces is not None:
            if automatycznie:
                self.zaplanuj_ponownie(relief)
            else:
                self.status.setText(translate('SurfaceStudio', 'A computation is running — start the update after it finishes.'))
            return False
        if getattr(relief, 'Zrodlo', None) is None:
            self.status.setText(translate('SurfaceStudio', 'The relief has no source solid (deleted?) — it cannot be updated.'))
            return False
        try:
            wpisy = dopasuj_wpisy(relief.Zrodlo, wpisy_reliefu(relief))
        except ValueError as e:
            if obiekt.jest_parametryczny(relief):
                relief.Status = tekst_bledu(e)
            self.status.setText(translate('SurfaceStudio', 'Error: {0}').format(tekst_bledu(e)))
            return False
        if not wpisy:
            self.status.setText(translate('SurfaceStudio', 'The relief has no saved faces — apply the pattern again.'))
            return False
        self.generuj(gotowe=(relief.Zrodlo, relief, wpisy))
        return True

    def aktualizuj_zaznaczone(self):
        """Polecenie paska: aktualizuje zaznaczone reliefy albo wszystkie nieaktualne w dokumencie."""
        reliefy = [o for o in Gui.Selection.getSelection() if jest_reliefem(o)]
        if not reliefy and App.ActiveDocument is not None:
            reliefy = [o for o in App.ActiveDocument.Objects if jest_reliefem(o) and getattr(o, 'Nieaktualny', False)]
        if not reliefy:
            self.status.setText(translate('SurfaceStudio', 'No out-of-date reliefs. Select a relief in the tree to recompute it anyway.'))
            return
        # Jeden proces naraz: pozostałe reliefy zostaną przeliczone kolejnymi wywołaniami.
        self.aktualizuj_relief(reliefy[0])

    def przelacz_zaznaczone(self):
        """Polecenie paska: przełącza widok bryła ↔ relief (cofalne)."""
        reliefy = [o for o in Gui.Selection.getSelection() if obiekt.jest_parametryczny(o)]
        if not reliefy and self.wskazywanie.zrodlo is not None:
            reliefy = [r for r in (znajdz_relief(self.wskazywanie.zrodlo),) if r is not None and obiekt.jest_parametryczny(r)]
        if not reliefy:
            self.status.setText(translate('SurfaceStudio', 'Select a relief in the tree to toggle it with the source solid.'))
            return
        for r in reliefy:
            obiekt.przelacz_aktywny(r)
        self.status.setText(translate('SurfaceStudio', 'The source solid is shown — you can edit it.') if not reliefy[0].Aktywny else translate('SurfaceStudio', 'The relief is shown.'))

    def usun_sciany(self):
        """Usuwa relief z zaznaczonych ścian: przelicza pozostałe albo usuwa cały relief."""
        if self.proces is not None:
            return
        try:
            zrodlo, nazwy = self.sciany_do_pracy()
            relief = znajdz_relief(zrodlo)
            wpisy = dopasuj_wpisy(zrodlo, wpisy_reliefu(relief))
        except ValueError as e:
            self.status.setText(translate('SurfaceStudio', 'Error: {0}').format(tekst_bledu(e)))
            return
        zostaja = {n: w for n, w in wpisy.items() if n not in nazwy}
        if len(zostaja) == len(wpisy):
            self.status.setText(translate('SurfaceStudio', 'The selected faces have no relief.'))
            return
        if zostaja:
            self.generuj(gotowe=(zrodlo, relief, zostaja))
            return
        doc = zrodlo.Document
        doc.openTransaction(translate('SurfaceStudio', 'Surface Studio — remove relief'))
        doc.removeObject(relief.Name)
        doc.commitTransaction()
        try:
            zrodlo.ViewObject.show()
        except Exception:
            pass
        self.status.setText(translate('SurfaceStudio', 'Relief removed (Ctrl+Z undoes). The source solid is visible again.'))

    # ---------------------------------------------------------- generowanie

    def podglad_na_modelu(self, *_):
        """Ten sam proces co „Nałóż”, ale rzadsza siatka, bez kontroli i 3MF; wynik jako obiekt tymczasowy."""
        if self.proces is not None or self.tryb_bryly:
            return
        self.tryb_podgladu = True
        self.generuj(podglad=True)

    def generuj(self, *_, gotowe=None, podglad=False):
        """gotowe: (bryła, relief, wpisy) — przeliczenie bez bieżących ustawień (usuwanie ściany)."""
        if self.proces is not None:
            return
        self.tryb_podgladu = podglad
        if not podglad:
            self.usun_podglad()
        if not self.exe:
            self.exe, _ = QtWidgets.QFileDialog.getOpenFileName(self, translate('SurfaceStudio', 'Select a Python 3.9 or newer interpreter'))
            if not self.exe:
                return
        self.monitor.start('przygotowanie')
        self.zrodlo = self.wpisy = None
        try:
            self._przygotuj_zadanie(gotowe)
        except Exception as e:
            self.status.setText(translate('SurfaceStudio', 'Error: {0}').format(tekst_bledu(e)))
            self.monitor.stop()
            self.sprzataj()
            return
        self._uruchom_proces()

    def _przygotuj_zadanie(self, gotowe=None):
        p = self.ustawienia()
        self.tmp = tempfile.TemporaryDirectory(prefix='surface_studio_')
        k = Path(self.tmp.name)
        if not p['wzor']:
            raise ValueError(translate('SurfaceStudio', 'Choose a pattern.'))
        if self.tryb_podgladu:
            # Podgląd: krok siatki ~podziałka/3 — kształt wzoru czytelny, liczenie kilka razy krótsze.
            p.update(krok=max(p['krok'], min(2., p['podzialka'] / 3)), kontrola_przeciec=False, eksport_3mf=False)
        # Szybka walidacja w GUI: błąd od razu, a nie dopiero po starcie procesu.
        if self.tryb_bryly and not gotowe:
            silnik.parametry(p)
            doc = self._zadanie_bryly()
        else:
            silnik.parametry({**p, 'ksztalt': 'plytka', 'szerokosc': 300, 'wysokosc': 300, 'grubosc': 100, 'otwor': 0})
            doc = self._zadanie_scian(p, k, gotowe)
        self.dokument = doc.Name
        self.pusty = not bool(doc.Objects)
        self.parametry = parametry_do_zapisu(p)
        self.ukryj_zrodlo = self.ukryj.isChecked()
        (k / 'parametry.json').write_text(json.dumps(p), encoding='utf-8')
        self.wynik = k / 'wynik.stl'

    def _zadanie_scian(self, p, katalog, gotowe):
        """Ściany do przeliczenia: dotychczasowe z reliefu bryły + nowo zaznaczone."""
        if gotowe:
            zrodlo, relief, wpisy = gotowe
        else:
            zrodlo, nazwy = self.sciany_do_pracy()
            relief = znajdz_relief(zrodlo) if self.dolaczaj.isChecked() else None
            wpisy = dopasuj_wpisy(zrodlo, wpisy_reliefu(relief))
            for n in nazwy:
                wpisy[n] = dict(parametry=parametry_do_zapisu(p),
                                podpis=podpis_sciany(zrodlo.Shape.Faces[int(n[4:]) - 1], zrodlo.Shape, n))
        self.cel, self.wpisy = relief, wpisy
        self.zrodlo = (zrodlo.Name, zrodlo.Label)
        # Podpis z chwili startu: jeśli bryła zmieni się w trakcie liczenia, relief od razu będzie nieaktualny.
        self.podpis_zrodla = obiekt.podpis_zrodla(ksztalt_globalny(zrodlo))
        przygotuj_sciane(zrodlo, {n: w['parametry'] for n, w in wpisy.items()}, p, katalog, self.zgodnosc.isChecked())
        return zrodlo.Document

    def _zadanie_bryly(self):
        """Samodzielna bryła trafia do aktywnego dokumentu (albo nowego) jako zwykła siatka."""
        self.cel, self.wpisy, self.zrodlo = None, None, None
        return App.ActiveDocument or App.newDocument('SurfaceStudio')

    def _uruchom_proces(self):
        self.anulowano = self.przekroczono = False
        self.bufor, self.info = '', {}
        self.proces = QtCore.QProcess(self)
        self.proces.readyReadStandardOutput.connect(self.odczyt_wyjscia)
        self.proces.finished.connect(self.zakonczono)
        self.proces.errorOccurred.connect(self.blad_procesu)
        self.start.setEnabled(False)
        self.stop.setEnabled(True)
        self.postep.setRange(0, 100)
        self.postep.setValue(0)
        self.postep.show()
        self.status.setText(translate('SurfaceStudio', 'Computing in a separate process. You can keep working in FreeCAD.'))
        self.monitor.etap('worker')
        self.straznik.start(self.limit.value() * 1000)
        self.proces.start(self.exe, self.args + [str(KATALOG / 'silnik.py'), str(Path(self.tmp.name) / 'parametry.json'), str(self.wynik)])

    def odczyt_wyjscia(self):
        if self.proces is None:
            return
        self.bufor += bytes(self.proces.readAllStandardOutput()).decode('utf-8', errors='replace')
        *linie, self.bufor = self.bufor.split('\n')
        for linia in linie:
            self.obsluz_wiersz(linia)

    def obsluz_wiersz(self, linia):
        try:
            d = json.loads(linia)
        except ValueError:
            return
        if not isinstance(d, dict):
            return
        if 'etap' in d:
            ulamek = d.get('postep')
            if ulamek is not None:
                self.postep.setValue(int(100 * ulamek))
            self.status.setText(translate('SurfaceStudio', 'Computing in a separate process: {0}. You can keep working.').format(tr(d['etap'])))
        elif 'trojkaty' in d:
            self.info = d

    def anuluj(self):
        if self.proces is not None:
            self.anulowano = True
            self.proces.kill()
            self.status.setText(translate('SurfaceStudio', 'Cancelling…'))

    def przekroczono_czas(self):
        if self.proces is not None:
            self.przekroczono = True
            self.proces.kill()

    def blad_procesu(self, blad):
        if self.proces is not None and blad == QtCore.QProcess.ProcessError.FailedToStart:
            self.status.setText(translate('SurfaceStudio', 'Python could not be started: {0}').format(self.proces.errorString()))
            self.monitor.stop()
            self.sprzataj()

    def zakonczono(self, kod, stan):
        if self.proces is None:
            return
        self.straznik.stop()
        self.odczyt_wyjscia()
        self.obsluz_wiersz(self.bufor)
        stderr = bytes(self.proces.readAllStandardError()).decode('utf-8', errors='replace')
        self.monitor.etap('import')
        try:
            if self.anulowano or self.przekroczono:
                self.status.setText(translate('SurfaceStudio', 'Time limit exceeded; the model was not changed.') if self.przekroczono
                                    else translate('SurfaceStudio', 'Cancelled. The model was not changed.'))
                return
            if kod != 0 or not self.wynik.is_file():
                self.pokaz_szczegoly(stderr)
                raise RuntimeError(translate('SurfaceStudio', '{0} (details in a separate window)').format(
                    tekst_procesu((stderr.strip().splitlines() or ['The process did not create a file.'])[-1])))
            if self.dokument not in App.listDocuments():
                raise RuntimeError(translate('SurfaceStudio', 'The target document was closed.'))
            self._wstaw_wynik(App.getDocument(self.dokument))
        except Exception as e:
            self.status.setText(translate('SurfaceStudio', 'Error: {0}').format(tekst_bledu(e)))
        finally:
            self.sprzataj()
            # Pomiar kończymy po następnym obiegu pętli — obejmuje wtedy rysowanie wyniku.
            QtCore.QTimer.singleShot(0, self.zakoncz_pomiar)
            QtCore.QTimer.singleShot(0, self.uruchom_oczekujace)

    def pokaz_szczegoly(self, stderr):
        """Pełny tekst błędu: okno do skopiowania, Raport i plik SurfaceStudio-bledy.log."""
        tekst = (f'Surface Studio {WERSJA}, Python {sys.version.split()[0]}, interpreter: {self.exe}\n'
                 f'exit code: {self.proces.exitCode() if self.proces else "?"}\n\n' + (stderr or '(no error output)'))
        App.Console.PrintError('Surface Studio — computation process error:\n' + tekst + '\n')
        try:
            from . import diagnostyka   # dziennik ograniczony do 512 kB, ścieżki domowe skracane do ~
            diagnostyka.dopisz_log(Path(App.getUserAppDataDir()) / 'SurfaceStudio-bledy.log',
                                   time.strftime('--- %Y-%m-%d %H:%M:%S\n') + tekst + '\n')
        except OSError:
            pass
        okno = QtWidgets.QDialog(self)
        okno.setWindowTitle(translate('SurfaceStudio', 'Surface Studio — error details'))
        okno.resize(760, 420)
        uklad = QtWidgets.QVBoxLayout(okno)
        pole = QtWidgets.QPlainTextEdit(tekst)
        pole.setReadOnly(True)
        uklad.addWidget(pole)
        kopiuj = QtWidgets.QPushButton(translate('SurfaceStudio', 'Copy to clipboard'))
        kopiuj.clicked.connect(lambda: QtWidgets.QApplication.clipboard().setText(tekst))
        uklad.addWidget(kopiuj)
        self.okno_bledu = okno
        okno.show()

    def zakoncz_pomiar(self):
        if self.monitor.timer.isActive():
            self.monitor.etap('rysowanie')
            zapisz_pomiar(self.monitor.stop())

    def _wstaw_podglad(self, doc, siatka):
        """Obiekt tymczasowy poza transakcją; relief i bryła ukryte do czasu usunięcia podglądu."""
        self.usun_podglad()
        obj = doc.addObject('Mesh::Feature', 'SurfaceStudioPodglad')
        obj.Label = translate('SurfaceStudio', 'Surface Studio preview (temporary)')
        obj.Mesh = siatka
        self.podglad_obiekt = (doc.Name, obj.Name)
        zrodlo = doc.getObject(self.zrodlo[0]) if self.zrodlo else None
        for o in (zrodlo, self.cel):
            widok = getattr(o, 'ViewObject', None)
            if widok is not None and widok.Visibility:
                self.ukryte_dla_podgladu.append((doc.Name, o.Name))
                widok.Visibility = False
        self.status.setText(translate('SurfaceStudio', 'Preview: {0:,} triangles (simplified). “Apply pattern” creates the real relief; the preview will disappear.').format(siatka.CountFacets))

    def usun_podglad(self):
        """Usuwa obiekt podglądu i przywraca widoczność ukrytych obiektów."""
        dok_nazwa, nazwa = getattr(self, 'podglad_obiekt', None) or (None, None)
        doc = App.listDocuments().get(dok_nazwa) if dok_nazwa else None
        if doc is not None and doc.getObject(nazwa) is not None:
            doc.removeObject(nazwa)
        for dn, n in self.ukryte_dla_podgladu:
            d = App.listDocuments().get(dn)
            o = d.getObject(n) if d is not None else None
            if o is not None and getattr(o, 'ViewObject', None) is not None:
                o.ViewObject.Visibility = True
        self.podglad_obiekt, self.ukryte_dla_podgladu = None, []

    def odswiez_menu_opcji(self):
        menu = self.opcje.menu()
        menu.clear()
        jezyk = menu.addMenu(translate('SurfaceStudio', 'Interface language'))
        from . import jezyki
        biezacy = ustawienie('jezyk', '')
        for kod, nazwa in [('', translate('SurfaceStudio', 'Same as FreeCAD'))] + jezyki.dostepne_jezyki():
            akcja = jezyk.addAction(nazwa)
            akcja.setCheckable(True)
            akcja.setChecked(kod == biezacy)
            akcja.triggered.connect(lambda _=False, k=kod: self.ustaw_jezyk(k))
        menu.addAction(translate('SurfaceStudio', 'Restore default settings')).triggered.connect(lambda: self.przywroc_domyslne())
        menu.addAction(translate('SurfaceStudio', 'Diagnostic report…')).triggered.connect(lambda: self.raport_diagnostyczny())

    def ustaw_jezyk(self, kod):
        zapisz_ustawienie('jezyk', kod)
        self.status.setText(translate('SurfaceStudio', 'The language will change after FreeCAD is restarted.'))

    def przywroc_domyslne(self):
        self.zastosuj(self.domyslne)
        self.podzialka_reczna = False
        self.status.setText(translate('SurfaceStudio', 'Default settings restored.'))
        self.dobierz_podzialke()

    def raport_diagnostyczny(self):
        from . import diagnostyka
        try:
            sciezka = diagnostyka.zapisz_raport()
        except Exception as e:
            self.status.setText(translate('SurfaceStudio', 'Diagnostic report error: {0}').format(tekst_bledu(e)))
            return
        self.status.setText(translate('SurfaceStudio', 'Report saved locally (nothing is sent): {0}').format(sciezka))

    def powod_odrzucenia(self, doc):
        """Dlaczego wyniku nie wolno wstawić (bryła usunięta lub zmieniona w trakcie liczenia), albo None.

        Wynik policzony ze starszej geometrii nie może zastąpić reliefu — zostaje ostatni poprawny."""
        if not self.zrodlo:
            return None
        zrodlo = doc.getObject(self.zrodlo[0])
        if zrodlo is None or not hasattr(zrodlo, 'Shape'):
            return translate('SurfaceStudio', 'The source solid was deleted during the computation — the result was discarded.')
        try:
            teraz = obiekt.podpis_zrodla(ksztalt_globalny(zrodlo))
        except Exception:
            return translate('SurfaceStudio', 'The source solid cannot be read — the result was discarded.')
        if teraz != self.podpis_zrodla:
            return translate('SurfaceStudio', 'The solid changed during the computation — the result was discarded, the relief is unchanged.')
        return None

    def _odrzuc_wynik(self, doc, powod):
        self.status.setText(powod)
        cel = self.cel if self.cel is not None and self.cel.Document.getObject(self.cel.Name) is not None else None
        if cel is not None and obiekt.jest_parametryczny(cel):
            cel.Nieaktualny, cel.Status = True, powod
            if cel.AutoAktualizacja:
                self.zaplanuj_ponownie(cel)

    def zaplanuj_ponownie(self, relief):
        """Relief do przeliczenia po zakończeniu bieżącego procesu (jeden proces naraz)."""
        klucz = (relief.Document.Name, relief.Name)
        if klucz not in self.oczekujace:
            self.oczekujace.append(klucz)

    def uruchom_oczekujace(self):
        while self.oczekujace and self.proces is None:
            nazwa_dok, nazwa = self.oczekujace.pop(0)
            doc = App.listDocuments().get(nazwa_dok)
            obj = doc.getObject(nazwa) if doc is not None else None
            if obj is not None and getattr(obj, 'Nieaktualny', False):
                self.aktualizuj_relief(obj, automatycznie=True)

    def _wstaw_wynik(self, doc):
        powod = self.powod_odrzucenia(doc)
        if powod:
            self._odrzuc_wynik(doc, powod)
            return
        siatka = Mesh.Mesh(str(self.wynik))
        if self.tryb_podgladu:
            self._wstaw_podglad(doc, siatka)
            return
        self.monitor.etap('dokument')
        nazwa_wzoru = next((tr(n) for g in wzory.KATALOG.values() for k, n in g if k == self.parametry['wzor']), self.parametry['wzor'])
        etykieta = (translate('SurfaceStudio', 'Relief — {0}').format(self.zrodlo[1]) if self.zrodlo
                    else f'{self.ksztalt.currentText()} — {nazwa_wzoru}')
        doc.openTransaction(translate('SurfaceStudio', 'Surface Studio — relief'))
        try:
            obj = self._cel_reliefu(doc, etykieta)
            obj.Mesh = siatka
            self._zapisz_wlasciwosci(doc, obj)
            doc.recompute()
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
        if self.zrodlo and self.ukryj_zrodlo and doc.getObject(self.zrodlo[0]):
            doc.getObject(self.zrodlo[0]).ViewObject.hide()
        if self.pusty and App.ActiveDocument == doc:
            try:
                Gui.activeDocument().activeView().fitAll()
            except Exception:
                pass
        if self.ostatni:
            self.ostatni.cleanup()
        self.ostatni, self.tmp = self.tmp, None
        self.status.setText(self._komunikat_sukcesu(siatka))

    def _cel_reliefu(self, doc, etykieta):
        """Relief do nadpisania: istniejący (stary Mesh::Feature przenoszony na parametryczny) albo nowy."""
        if self.cel is not None and obiekt.jest_parametryczny(self.cel):
            return self.cel
        if self.cel is not None:
            return obiekt.przenies_relief(doc, self.cel)
        if not self.zrodlo:
            obj = doc.addObject('Mesh::Feature', 'SurfaceStudioBryla')   # samodzielna bryła nie ma źródła
        else:
            obj = obiekt.utworz_relief(doc)
        obj.Label = etykieta
        return obj

    def _zapisz_wlasciwosci(self, doc, obj):
        zrodlo = doc.getObject(self.zrodlo[0]) if self.zrodlo else None
        zapisz_wlasciwosci(obj, self.parametry, zrodlo, self.wpisy, getattr(self, 'podpis_zrodla', ''))

    def _komunikat_sukcesu(self, siatka):
        tekst = translate('SurfaceStudio', 'Done: {0:,} triangles. The source was not changed.').format(siatka.CountFacets)
        if self.wpisy:
            tekst += ' ' + translate('SurfaceStudio', 'Faces with relief: {0}.').format(', '.join(sorted(self.wpisy, key=lambda n: int(n[4:]))))
        if 'liczba_zebow' in self.info:
            tekst += ' ' + translate('SurfaceStudio', 'Teeth around the circumference: {0}, pitch {1} mm.').format(self.info['liczba_zebow'], self.info.get('podzialka_rzeczywista'))
        if self.parametry.get('kontrola_przeciec'):
            tekst += ' ' + translate('SurfaceStudio', 'Self-intersection check: none found.')
        if self.info.get('dopasowanie'):
            tekst += ' ' + opis_dopasowania(self.info['dopasowanie'])
        if self.info.get('rozciagniecie', 1) > 1.15:
            tekst += ' ' + translate('SurfaceStudio', 'Note: on this face the pattern changes scale up to ×{0:.2f} (cone, sphere, torus or uneven surface) — check the preview on the model.').format(self.info['rozciagniecie'])
        return tekst

    def zapisz(self):
        if not self.ostatni:
            return
        k = Path(self.ostatni.name)
        filtry = 'STL (*.stl)' + (';;3MF (*.3mf)' if (k / 'wynik.3mf').is_file() else '')
        nazwa, filtr = QtWidgets.QFileDialog.getSaveFileName(self, translate('SurfaceStudio', 'Save result'), 'SurfaceStudio', filtry)
        if not nazwa:
            return
        ext = '.3mf' if filtr.startswith('3MF') else '.stl'
        cel = Path(nazwa)
        if cel.suffix.lower() != ext:
            cel = cel.with_suffix(ext)
        try:
            shutil.copyfile(k / ('wynik' + ext), cel)
            self.status.setText(translate('SurfaceStudio', 'Saved {0}').format(cel))
        except OSError as e:
            self.status.setText(translate('SurfaceStudio', 'Save error: {0}').format(tekst_bledu(e)))

    def sprzataj(self):
        self.straznik.stop()
        p = self.proces
        self.proces = None
        if p is not None:
            p.deleteLater()
        if self.tmp is not None:
            self.tmp.cleanup()
            self.tmp = None
        self.start.setEnabled(True)
        self.stop.setEnabled(False)
        self.postep.hide()

    def closeEvent(self, zdarzenie):
        self.timer.stop()
        self.wskazywanie.wylacz()
        self.usun_podglad()
        if self.proces is not None:
            self.anuluj()
            self.hide()
            zdarzenie.ignore()
        else:
            super().closeEvent(zdarzenie)


    # ---------------------------------------------------------- tryby wywoływane z paska narzędzi

    def eksportuj_zaznaczony(self):
        """Zapis zaznaczonego reliefu (dowolnego, także z wcześniejszej sesji) do STL lub 3MF."""
        reliefy = [o for o in Gui.Selection.getSelection() if hasattr(o, 'Mesh') and hasattr(o, 'ParametryJSON')]
        if not reliefy and self.wskazywanie.zrodlo is not None:
            reliefy = [r for r in (znajdz_relief(self.wskazywanie.zrodlo),) if r is not None]
        if not reliefy:
            self.status.setText(translate('SurfaceStudio', 'Pick a textured face or select a relief in the tree to export it.'))
            return
        nazwa, filtr = QtWidgets.QFileDialog.getSaveFileName(self, translate('SurfaceStudio', 'Export relief'), reliefy[0].Label, 'STL (*.stl);;3MF (*.3mf)')
        if not nazwa:
            return
        cel = Path(nazwa)
        if cel.suffix.lower() not in ('.stl', '.3mf'):
            cel = cel.with_suffix('.3mf' if filtr.startswith('3MF') else '.stl')
        try:
            reliefy[0].Mesh.write(str(cel))
            self.status.setText(translate('SurfaceStudio', 'Saved {0}').format(cel))
        except Exception as e:
            self.status.setText(translate('SurfaceStudio', 'Save error: {0}').format(tekst_bledu(e)))


def zaplanuj_aktualizacje(relief):
    """Wywoływane z execute reliefu: generowanie uruchamiamy po zakończeniu przeliczania dokumentu."""
    nazwa_dok, nazwa = relief.Document.Name, relief.Name

    def uruchom():
        doc = App.listDocuments().get(nazwa_dok)
        obj = doc.getObject(nazwa) if doc is not None else None
        if obj is not None and getattr(obj, 'Nieaktualny', False):
            pokaz_panel().aktualizuj_relief(obj, automatycznie=True)
    QtCore.QTimer.singleShot(0, uruchom)


obiekt._planista = zaplanuj_aktualizacje


def pokaz_panel():
    global PANEL
    if PANEL is None:
        PANEL = Panel()
    PANEL.show()
    PANEL.raise_()
    PANEL.activateWindow()
    return PANEL


class Polecenie:
    """Polecenie FreeCAD otwierające panel i — opcjonalnie — wywołujące jego metodę."""

    def __init__(self, ikona='', tekst=QT_TRANSLATE_NOOP('SurfaceStudio', 'Texture generator'),
                 opis=QT_TRANSLATE_NOOP('SurfaceStudio', 'Generate a solid, knurl or relief of the selected face for 3D printing'), akcja=None):
        self.ikona = str(IKONY / ikona) if ikona else str(KATALOG / 'ikona.svg')
        self.tekst, self.opis, self.akcja = tekst, opis, akcja

    def GetResources(self):
        # Tłumaczymy sami (jezyki.tr), aby działał też ręczny wybór języka w Opcjach.
        return {'Pixmap': self.ikona, 'MenuText': tr(self.tekst), 'ToolTip': tr(self.opis)}

    def Activated(self):
        panel = pokaz_panel()
        if self.akcja:
            getattr(panel, self.akcja)()

    def IsActive(self):
        return True


POLECENIA = {
    'SurfaceStudio_Sciana': Polecenie('pol_sciana.svg', QT_TRANSLATE_NOOP('SurfaceStudio', 'Texture faces'),
                                      QT_TRANSLATE_NOOP('SurfaceStudio', 'Open the panel: click faces of the solid, choose a pattern, apply. Further faces join the relief.'),
                                      'tryb_scian'),
    'SurfaceStudio_Edytuj': Polecenie('pol_edytuj.svg', QT_TRANSLATE_NOOP('SurfaceStudio', 'Face settings'),
                                      QT_TRANSLATE_NOOP('SurfaceStudio', 'Load the pattern and parameters of the selected textured face to change them'), 'wczytaj_z_obiektu'),
    'SurfaceStudio_Usun': Polecenie('pol_usun.svg', QT_TRANSLATE_NOOP('SurfaceStudio', 'Remove relief'), QT_TRANSLATE_NOOP('SurfaceStudio', 'Remove the relief from the selected faces (Ctrl+Z undoes)'), 'usun_sciany'),
    'SurfaceStudio_Aktualizuj': Polecenie('pol_aktualizuj.svg', QT_TRANSLATE_NOOP('SurfaceStudio', 'Update relief'),
                                          QT_TRANSLATE_NOOP('SurfaceStudio', 'Recompute the relief after the solid changed — patterns and face parameters are kept'),
                                          'aktualizuj_zaznaczone'),
    'SurfaceStudio_Przelacz': Polecenie('pol_przelacz.svg', QT_TRANSLATE_NOOP('SurfaceStudio', 'Solid ↔ relief'),
                                        QT_TRANSLATE_NOOP('SurfaceStudio', 'Show the source solid for further editing, or the relief again (Ctrl+Z undoes)'),
                                        'przelacz_zaznaczone'),
    'SurfaceStudio_Bryla': Polecenie('pol_bryla.svg', QT_TRANSLATE_NOOP('SurfaceStudio', 'Textured solid'),
                                     QT_TRANSLATE_NOOP('SurfaceStudio', 'New standalone solid with a pattern: cylinder/knob, sleeve, plate, cone, sphere'),
                                     'tryb_bryla'),
    'SurfaceStudio_Eksport': Polecenie('pol_eksport.svg', QT_TRANSLATE_NOOP('SurfaceStudio', 'Export STL/3MF'), QT_TRANSLATE_NOOP('SurfaceStudio', 'Save the relief to a file for printing'), 'eksportuj_zaznaczony'),
}
