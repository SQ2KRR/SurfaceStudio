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
from .precision_ui import tlumacz, suwak_pola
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
        b.setProperty('studio_role', 'opcja')   # przycisk wyboru z ramką (styl Kaliber), nie płaska ikona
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


WSZYSTKIE = '*'   # identyfikator „wszystkie rodziny wzorów” (nie zależy od języka)


def naglowek(formularz, tekst):
    """Podtytuł grupy ustawień w formularzu."""
    w = QtWidgets.QLabel(tekst)
    w.setProperty('studio_role', 'section')
    w.setWordWrap(True)
    formularz.addRow(w)
    return w


def pokaz_wiersz(formularz, pole, widoczny):
    """Pokazuje albo ukrywa cały wiersz formularza (także pole osadzone obok suwaka)."""
    w = pole
    while w is not None and formularz.getWidgetPosition(w)[0] < 0:
        w = w.parentWidget()
    if w is None:
        return
    for x in (w, getattr(pole, '_precision_suwak', None)):
        if x is None:
            continue
        if hasattr(formularz, 'setRowVisible'):
            formularz.setRowVisible(x, widoczny)
            continue
        x.setVisible(widoczny)   # Qt < 6.4
        etykieta = formularz.labelForField(x)
        if etykieta is not None:
            etykieta.setVisible(widoczny)


def zawin_pole_wyboru(w, szerokosc=220):
    """QCheckBox nie zawija tekstu: długą etykietę dzielimy na wiersze, by wąski dok nie przewijał się w bok."""
    tekst = w.text().replace('\n', ' ')
    if w.fontMetrics().horizontalAdvance(tekst) <= szerokosc:
        return
    w.setAccessibleName(tekst)
    wiersze, biezacy = [], ''
    for slowo in tekst.split():
        proba = (biezacy + ' ' + slowo).strip()
        if biezacy and w.fontMetrics().horizontalAdvance(proba) > szerokosc:
            wiersze.append(biezacy)
            biezacy = slowo
        else:
            biezacy = proba
    wiersze.append(biezacy)
    w.setText('\n'.join(wiersze))


def dopasuj_formularz(formularz):
    """Wąski dok (~335 px): etykiety zawijane, pola bez minimalnej szerokości wynikającej z treści,
    pełna nazwa wybranej pozycji listy w dymku i opisie dostępności."""
    formularz.setRowWrapPolicy(QtWidgets.QFormLayout.RowWrapPolicy.WrapAllRows if formularz.property('surface_wszystkie_wiersze')
                               else QtWidgets.QFormLayout.RowWrapPolicy.WrapLongRows)
    formularz.setFieldGrowthPolicy(QtWidgets.QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
    for i in range(formularz.rowCount()):
        element = formularz.itemAt(i, QtWidgets.QFormLayout.ItemRole.LabelRole)
        if element is not None and isinstance(element.widget(), QtWidgets.QLabel):
            element.widget().setWordWrap(True)
    rodzic = formularz.parentWidget()
    if rodzic is None:
        return
    for w in rodzic.findChildren(QtWidgets.QComboBox):
        if w.property('surface_dopasowana'):
            continue
        w.setProperty('surface_dopasowana', True)
        w.setSizeAdjustPolicy(QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        w.setMinimumContentsLength(10)
        w.setSizePolicy(QtWidgets.QSizePolicy.Policy.Ignored, QtWidgets.QSizePolicy.Policy.Fixed)
        w.setMinimumWidth(140)
        w.view().setTextElideMode(QtCore.Qt.TextElideMode.ElideNone)

        def opis_wyboru(tekst, widzet=w):
            widzet.setAccessibleDescription(tekst)
            dymek = widzet.property('surface_dymek') or ''
            widzet.setToolTip((dymek + '\n\n' if dymek else '') + tekst)
        opis_wyboru(w.currentText())
        w.currentTextChanged.connect(opis_wyboru)
    for w in rodzic.findChildren(QtWidgets.QAbstractSpinBox):
        w.setSizePolicy(QtWidgets.QSizePolicy.Policy.Ignored, QtWidgets.QSizePolicy.Policy.Fixed)
        w.setMinimumWidth(92)
    for w in rodzic.findChildren(QtWidgets.QLabel):
        if w.pixmap() is None or w.pixmap().isNull():
            w.setMinimumWidth(0)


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


class Panel(QtWidgets.QWidget):
    """Treść doku Surface Studio: nagłówek Precision, tryby, biblioteka wzorów, parametry wybranego wzoru.

    Panel jest zwykłym widżetem (dok go osadza); w testach działa też samodzielnie. Silniki,
    procesy robocze i zapis w dokumencie są niezależne od układu kontrolek.
    """
    TRYB_SCIANY, TRYB_BRYLA, TRYB_STRUKTURY = 0, 1, 2

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Surface Studio ' + WERSJA)
        self.proces = None
        self.tmp = None
        self.anulowano = self.przekroczono = False
        self.dokument = self.zrodlo = self.mapa = None
        self.pre_proces = self.pre_tmp = None
        self.pre_ponow = False
        self.exe, self.args = interpreter()
        self.ostatni = None
        self.ostatni_cel = None
        self.cel = None
        self.tryb_bryly = self.tryb_podgladu = False
        self.podglad_obiekt, self.ukryte_dla_podgladu = None, []
        self.oczekujace = []   # (dokument, obiekt) reliefów czekających na automatyczną aktualizację
        self.wskazywanie = WskazywanieScian(self.odswiez_wybor)
        self.bufor = ''
        self.info = {}
        self.strona_struktur_obj = None
        self.monitor = MonitorPetli(self)
        self.straznik = QtCore.QTimer(self)
        self.straznik.setSingleShot(True)
        self.straznik.timeout.connect(self.przekroczono_czas)
        self.podzialka_reczna, self._dobieram = False, False   # podziałka idzie za wzorem, dopóki użytkownik jej nie zmieni
        self._buduj()
        self.odswiez_liste('')
        self.wybierz('molet_rge')
        self.domyslne = parametry_do_zapisu(self.ustawienia())
        # Wspólny nagłówek i styl rodziny STUDIO — Precision 01 (ten sam kod co TechDraw Studio).
        from .precision_ui import Precision, PreferencjeQt
        self.precision = Precision(self, self.uklad, PreferencjeQt('Precision'), 'surface',
                                   tlumacz('Faktury i reliefy do druku 3D', 'Textures and reliefs for 3D printing'),
                                   self.start, self.status)
        self.precision.motyw.currentIndexChanged.connect(self._po_motywie)
        self.precision.gestosc.currentIndexChanged.connect(self._po_motywie)
        self._po_motywie()
        from .pomoc_kontekstowa import podlacz_panel
        podlacz_panel(self)
        self.setAcceptDrops(True)

    # ---------------------------------------------------------- budowa interfejsu

    def _buduj(self):
        zewn = QtWidgets.QVBoxLayout(self)
        zewn.setContentsMargins(0, 0, 0, 0)
        zewn.setSpacing(0)
        self.przewijanie = QtWidgets.QScrollArea()
        self.przewijanie.setWidgetResizable(True)
        self.przewijanie.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.przewijanie.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tresc = QtWidgets.QWidget()
        tresc.setObjectName('SurfaceStudioTresc')
        self.uklad = QtWidgets.QVBoxLayout(tresc)
        self.przewijanie.setWidget(tresc)
        zewn.addWidget(self.przewijanie, 1)
        self.tryby = QtWidgets.QTabBar()
        self.tryby.setExpanding(True)
        self.tryby.setDrawBase(False)
        for pl, en in (('Na ścianach', 'On faces'), ('Nowa bryła', 'New solid'), ('Struktury 3MF', '3MF structures')):
            self.tryby.addTab(tlumacz(pl, en))
        self.uklad.addWidget(self.tryby)
        self.strona_relief = QtWidgets.QWidget()
        r = QtWidgets.QVBoxLayout(self.strona_relief)
        r.setContentsMargins(0, 0, 0, 0)
        for budowa in (self._buduj_galerie, self._buduj_parametry, self._buduj_sciany, self._buduj_bryle, self._buduj_wiecej):
            r.addWidget(budowa())
        self.uklad.addWidget(self.strona_relief)
        self.strona_struktur = QtWidgets.QWidget()
        self.uklad_struktur = QtWidgets.QVBoxLayout(self.strona_struktur)
        self.uklad_struktur.setContentsMargins(0, 0, 0, 0)
        self.strona_struktur.hide()
        self.uklad.addWidget(self.strona_struktur)
        self.uklad.addStretch(1)
        self.dol = QtWidgets.QWidget()
        self.dol.setObjectName('SurfaceStudioDol')
        zewn.addWidget(self.dol)
        self._buduj_dol()
        self._polacz_sygnaly()
        self.odswiez_wybor()
        self.krotkie_podpowiedzi = {}
        self.podpowiedzi.toggled.connect(self.ustaw_podpowiedzi)
        self.podpowiedzi.setChecked(ustawienie('podpowiedzi', True))
        self.tryby.currentChanged.connect(self.zmien_tryb_panelu)
        for formularz in self.findChildren(QtWidgets.QFormLayout):
            dopasuj_formularz(formularz)
        for pole in self.findChildren(QtWidgets.QCheckBox):
            zawin_pole_wyboru(pole)

    @staticmethod
    def _grupa(tytul, uklad=None):
        g = QtWidgets.QGroupBox(tytul)
        u = uklad if uklad is not None else QtWidgets.QVBoxLayout()
        g.setLayout(u)
        return g, u

    def _buduj_galerie(self):
        g, v = self._grupa(tlumacz('Biblioteka wzorów', 'Pattern library'))
        self.grupa_biblioteki = g
        self.kategoria = QtWidgets.QComboBox()
        self.kategoria.addItem(tlumacz('Wszystkie wzory ({0})', 'All patterns ({0})').format(len(wzory.WZORY)), WSZYSTKIE)
        for k, pozycje in wzory.KATALOG.items():
            self.kategoria.addItem(f'{tr(k)} ({len(pozycje)})', k)
        self.kategoria.setAccessibleName(tlumacz('Rodzina wzorów', 'Pattern family'))
        v.addWidget(self.kategoria)
        self.szukaj = QtWidgets.QLineEdit()
        self.szukaj.setPlaceholderText(translate('SurfaceStudio', 'Search patterns…'))
        self.szukaj.setClearButtonEnabled(True)
        v.addWidget(self.szukaj)
        self.lista = QtWidgets.QListWidget()
        self.lista.setViewMode(QtWidgets.QListView.ViewMode.IconMode)
        self.lista.setResizeMode(QtWidgets.QListView.ResizeMode.Adjust)
        self.lista.setMovement(QtWidgets.QListView.Movement.Static)
        self.lista.setIconSize(QtCore.QSize(56, 56))
        self.lista.setGridSize(QtCore.QSize(84, 100))
        self.lista.setWordWrap(True)
        self.lista.setTextElideMode(QtCore.Qt.TextElideMode.ElideRight)
        self.lista.setFixedHeight(100 * 2 + 40)   # dwa pełne rzędy i zapowiedź trzeciego
        self.lista.setAccessibleName(tlumacz('Galeria wzorów', 'Pattern gallery'))
        v.addWidget(self.lista)
        karta = QtWidgets.QHBoxLayout()
        self.podglad = QtWidgets.QLabel()
        self.podglad.setFixedSize(92, 92)
        self.podglad.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.podglad.setAccessibleName(tlumacz('Podgląd 2D', '2D preview'))
        karta.addWidget(self.podglad, 0, QtCore.Qt.AlignmentFlag.AlignTop)
        opis = QtWidgets.QVBoxLayout()
        self.nazwa_wzoru = QtWidgets.QLabel()
        self.nazwa_wzoru.setWordWrap(True)
        self.nazwa_wzoru.setProperty('studio_role', 'section')
        self.opis_krotki = QtWidgets.QLabel()
        self.opis_krotki.setWordWrap(True)
        self.opis_krotki.setProperty('studio_role', 'muted')
        self.pre_opis = QtWidgets.QLabel(translate('SurfaceStudio', '2D preview of the pattern.'))
        self.pre_opis.setWordWrap(True)
        self.pre_opis.setProperty('studio_role', 'muted')
        for w in (self.nazwa_wzoru, self.opis_krotki, self.pre_opis):
            opis.addWidget(w)
        opis.addStretch(1)
        karta.addLayout(opis, 1)
        v.addLayout(karta)
        return g

    def _pole_mm(self, f, kod, opis, minimum, maksimum, wartosc, sufiks=' mm', krok=.1, miejsca=2, suwak=None):
        """Pole liczbowe w wierszu formularza; suwak (lin/log) obok pola, jak w TechDraw Studio."""
        pole = QtWidgets.QDoubleSpinBox()
        pole.setDecimals(miejsca)
        pole.setRange(minimum, maksimum)
        pole.setValue(wartosc)
        pole.setSuffix(sufiks)
        pole.setSingleStep(krok)
        pole.setAccessibleName(opis)
        f.addRow(opis, pole)
        if suwak:
            suwak_pola(f, pole, opis)   # wspólny suwak rodziny STUDIO: wiersz pod polem, pole jest źródłem wartości
        return pole

    def _buduj_parametry(self):
        g, f = self._grupa(tlumacz('Parametry wzoru', 'Pattern settings'), QtWidgets.QFormLayout())
        self.grupa_parametrow = g
        self.formularz = f
        self.kierunek = WyborIkon([('wypukly', translate('SurfaceStudio', 'Raised'), IKONY / 'kierunek_wypukly.svg'),
                                   ('wklesly', translate('SurfaceStudio', 'Inward'), IKONY / 'kierunek_wklesly.svg')], 2, 20, obok=True)
        for b in self.kierunek.grupa.buttons():
            b.setMinimumWidth(b.sizeHint().width())   # pełna nazwa; wąski dok przenosi przyciski pod etykietę
        f.addRow(translate('SurfaceStudio', 'Relief'), self.kierunek)
        self.pola = {}
        self.pola['podzialka'] = self._pole_mm(f, 'podzialka', translate('SurfaceStudio', 'Pitch'), .2, 30, 1, suwak='log')
        self.pola['amplituda'] = self._pole_mm(f, 'amplituda', tlumacz('Wysokość', 'Height'), .01, 10, .5, suwak='log')
        self.pola['dopuszczalne_wglebienie'] = self._pole_mm(f, 'dopuszczalne_wglebienie', tlumacz('Dopuszczalna głębokość', 'Allowed depth'), 0, 10, 0)
        self.skos = self._pole_mm(f, 'skos', tlumacz('Obrót wzoru', 'Pattern rotation'), -60, 60, 0, '°', 1, 1, suwak='lin')
        self.pola['margines'] = self._pole_mm(f, 'margines', translate('SurfaceStudio', 'Edge fade / run-out'), 0, 149, .5)
        # Molet dokładny — tylko dla wzorów z rodziny „Moletowanie dokładne”.
        self.kat_zeba = self._pole_mm(f, 'kat_zeba', translate('SurfaceStudio', 'Tooth angle'), 30, 150, 90, '°', 5, 1, suwak='lin')
        self.kat_pochylenia = self._pole_mm(f, 'kat_pochylenia', translate('SurfaceStudio', 'Groove helix angle'), 1, 60, 30, '°', 5, 1)
        self.asymetria = QtWidgets.QSpinBox()
        self.asymetria.setRange(ASYMETRIA_DOMYSLNA, 95)
        self.asymetria.setSpecialValueText(translate('SurfaceStudio', 'default for the type'))
        self.asymetria.setValue(ASYMETRIA_DOMYSLNA)
        self.asymetria.setSuffix(' %')
        f.addRow(translate('SurfaceStudio', 'Tooth asymmetry'), self.asymetria)
        self.molet_dokladny = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Exact knurl on flat and cylindrical faces'))
        self.molet_dokladny.setChecked(True)
        f.addRow(self.molet_dokladny)
        self.info_molet = QtWidgets.QLabel('')
        self.info_molet.setWordWrap(True)
        self.info_molet.setProperty('studio_role', 'muted')
        f.addRow(self.info_molet)
        self.ziarno = QtWidgets.QSpinBox()
        self.ziarno.setRange(0, 999999)
        self.ziarno.setValue(42)
        f.addRow(translate('SurfaceStudio', 'Random seed'), self.ziarno)
        # Obraz jako źródło wzoru: kafel powtarzany albo jeden obraz na całej ścianie.
        self.mapa_przycisk = QtWidgets.QPushButton(tlumacz('Wybierz obraz…', 'Choose image…'))
        f.addRow(tlumacz('Obraz', 'Image'), self.mapa_przycisk)
        self.obraz_wypelnienie = self._pole_mm(f, 'obraz_wypelnienie', tlumacz('Wypełnienie ściany', 'Face fill'), 5, 100, 90, ' %', 5, 0)
        self.obraz_obrot = QtWidgets.QComboBox()
        for kat in (0, 90, 180, 270):
            self.obraz_obrot.addItem(f'{kat}°', kat)
        f.addRow(tlumacz('Obrót obrazu', 'Image rotation'), self.obraz_obrot)
        self.obraz_lustro = QtWidgets.QCheckBox(tlumacz('Odbicie lustrzane', 'Mirror image'))
        f.addRow(self.obraz_lustro)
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
        self.rownanie = QtWidgets.QLineEdit('0.5+0.5*sin(tau*u)*cos(tau*v)')
        f.addRow(translate('SurfaceStudio', 'Equation (u, v)'), self.rownanie)
        return g

    def _buduj_sciany(self):
        g, v = self._grupa(tlumacz('Ściany', 'Faces'))
        self.sekcja_scian = g
        siatka = QtWidgets.QGridLayout()
        self.wskazuj = QtWidgets.QPushButton(translate('SurfaceStudio', 'Pick faces'))
        self.wskazuj.setCheckable(True)
        self.wskazuj.setToolTip(translate('SurfaceStudio', 'Click faces in the 3D view (Ctrl — more faces). Also works on the relief.'))
        self.wskazuj.toggled.connect(self.przelacz_wskazywanie)
        self.wyczysc_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Clear selection'))
        self.wyczysc_przycisk.setToolTip(translate('SurfaceStudio', 'Deselect all selected faces'))
        self.wyczysc_przycisk.clicked.connect(lambda: self.wskazywanie.wyczysc())
        siatka.addWidget(self.wskazuj, 0, 0)
        siatka.addWidget(self.wyczysc_przycisk, 0, 1)
        v.addLayout(siatka)
        self.wybrane = QtWidgets.QLabel('')
        self.wybrane.setWordWrap(True)
        v.addWidget(self.wybrane)
        self.dolaczaj = QtWidgets.QCheckBox(tlumacz('Zachowaj wcześniejsze ściany reliefu', 'Keep earlier relief faces'))
        self.dolaczaj.setChecked(True)
        v.addWidget(self.dolaczaj)
        dostep = QtWidgets.QPushButton(tlumacz('Udostępnij ściany bryły', 'Enable solid face selection'))
        dostep.clicked.connect(self.udostepnij_sciany)
        v.addWidget(dostep)
        siatka = QtWidgets.QGridLayout()
        self.wczytaj_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Load settings'))
        self.wczytaj_przycisk.setToolTip(translate('SurfaceStudio', 'Show the pattern and parameters of the selected textured face to change them'))
        self.wczytaj_przycisk.clicked.connect(self.wczytaj_z_obiektu)
        self.usun_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Remove relief'))
        self.usun_przycisk.setToolTip(translate('SurfaceStudio', 'Remove the relief from the selected faces (Ctrl+Z undoes)'))
        self.usun_przycisk.clicked.connect(self.usun_sciany)
        self.eksport_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Export STL/3MF'))
        self.eksport_przycisk.setToolTip(translate('SurfaceStudio', 'Save the relief to a file for printing'))
        self.eksport_przycisk.clicked.connect(self.eksportuj_zaznaczony)
        siatka.addWidget(self.wczytaj_przycisk, 0, 0)
        siatka.addWidget(self.usun_przycisk, 0, 1)
        siatka.addWidget(self.eksport_przycisk, 1, 0, 1, 2)
        v.addLayout(siatka)
        return g

    def _buduj_bryle(self):
        """Kształt i wymiary samodzielnej bryły — tylko w trybie „Nowa bryła”."""
        g, f = self._grupa(tlumacz('Kształt i wymiary bryły', 'Solid shape and size'), QtWidgets.QFormLayout())
        self.sekcja_bryly = g
        self.ksztalt = WyborIkon([(kod, tr(opis), IKONY / f'ksztalt_{ikona}.svg') for kod, opis, ikona in KSZTALTY_BRYL], 3, 24)
        f.addRow(self.ksztalt)
        self.wymiary = {}
        for kod, opis, mi, ma, w in WYMIARY_BRYL:
            self.wymiary[kod] = self._pole_mm(f, kod, tr(opis), mi, ma, w)
        self.ksztalt.currentIndexChanged.connect(self.odswiez_wymiary)
        g.hide()
        return g

    def _buduj_wiecej(self):
        """Rzadziej używane ustawienia: wszystkie dostępne, zwinięte w jednej grupie (stan zapamiętany)."""
        g, v = self._grupa(tlumacz('Więcej ustawień', 'More settings'))
        self.grupa_wiecej = g
        g.setCheckable(True)
        tresc = QtWidgets.QWidget()
        v.addWidget(tresc)
        f = QtWidgets.QFormLayout(tresc)
        f.setContentsMargins(0, 0, 0, 0)
        f.setProperty('surface_wszystkie_wiersze', True)   # etykiety nad polami: wiele długich nazw
        self.formularz_wiecej = f
        naglowek(f, tlumacz('Łączenie wzorów', 'Pattern blending'))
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
        suwak_pola(f, self.mieszanie, translate('SurfaceStudio', 'Share of the second'))
        self.gradient = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Smooth transition along the length'))
        f.addRow(self.gradient)
        naglowek(f, tlumacz('Zakres na ścianie', 'Extent on the face'))
        self.strefy = {}
        for kod, opis, mi, ma, w in [('strefa_od', translate('SurfaceStudio', 'Band start'), 0, 99, 0),
                                     ('strefa_do', translate('SurfaceStudio', 'Band end'), 1, 100, 100),
                                     ('strefa_pas', translate('SurfaceStudio', 'Band fade'), 1, 50, 5)]:
            self.strefy[kod] = self._pole_mm(f, kod, opis, mi, ma, w, ' %', 1, 1)
        self.pola['margines_otworow'] = self._pole_mm(f, 'margines_otworow', translate('SurfaceStudio', 'Smooth band around holes'), 0, 100, 0)
        self.strefy_tabela = QtWidgets.QTableWidget(0, 6)
        self.strefy_tabela.setHorizontalHeaderLabels([translate('SurfaceStudio', 'U from %'), translate('SurfaceStudio', 'U to %'),
                                                    translate('SurfaceStudio', 'V from %'), translate('SurfaceStudio', 'V to %'),
                                                    translate('SurfaceStudio', 'Pattern'), translate('SurfaceStudio', 'Height')])
        self.strefy_tabela.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.strefy_tabela.setMinimumHeight(90)
        f.addRow(translate('SurfaceStudio', 'Zones on the face'), QtWidgets.QWidget())
        f.addRow(self.strefy_tabela)
        rzad = QtWidgets.QHBoxLayout()
        self.dodaj_strefe_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Add zone'))
        self.dodaj_strefe_przycisk.clicked.connect(lambda: self.dodaj_strefe())
        self.usun_strefe_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Remove zone'))
        self.usun_strefe_przycisk.clicked.connect(self.usun_strefe)
        rzad.addWidget(self.dodaj_strefe_przycisk)
        rzad.addWidget(self.usun_strefe_przycisk)
        f.addRow(rzad)
        rzad = QtWidgets.QGridLayout()
        self.maska_obraz_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'From image…'))
        self.maska_szkic_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'From sketch'))
        self.maska_usun_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Remove mask'))
        for i, (b, akcja) in enumerate(((self.maska_obraz_przycisk, lambda: self.wczytaj_maske_obrazu()),
                                        (self.maska_szkic_przycisk, lambda: self.maska_ze_szkicu()), (self.maska_usun_przycisk, self.usun_maske))):
            b.clicked.connect(akcja)
            rzad.addWidget(b, i // 2, i % 2)
        f.addRow(translate('SurfaceStudio', 'Pattern mask'), QtWidgets.QWidget())
        f.addRow(rzad)
        self.maska_opis = QtWidgets.QLabel(translate('SurfaceStudio', 'No mask — pattern on the whole face.'))
        self.maska_opis.setWordWrap(True)
        self.maska_opis.setProperty('studio_role', 'muted')
        f.addRow(self.maska_opis)
        self.maska_odwroc = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Invert mask'))
        f.addRow(self.maska_odwroc)
        self.pola['maska_przejscie'] = self._pole_mm(f, 'maska_przejscie', translate('SurfaceStudio', 'Mask transition width'), 0, 50, 1)
        self.maska = self.maska_szkic = None
        naglowek(f, tlumacz('Kształt reliefu', 'Relief shape'))
        self.pochylenie = self._pole_mm(f, 'pochylenie', tlumacz('Pochylenie (podcięcie)', 'Lean (undercut)'), -60, 60, 0, '°', 5, 1)
        naglowek(f, tlumacz('Siatka, druk i obliczenia', 'Mesh, printing and computation'))
        self.pola['krok'] = self._pole_mm(f, 'krok', translate('SurfaceStudio', 'Maximum mesh step'), .05, 2, .25)
        self.profil = QtWidgets.QComboBox()
        for nazwa in drukowalnosc.PROFILE:
            self.profil.addItem(tr(drukowalnosc.NAZWY_PROFILI[nazwa]), nazwa)
        self.profil.setCurrentIndex(1)
        f.addRow(translate('SurfaceStudio', 'Printer profile'), self.profil)
        self.kontrola = QtWidgets.QCheckBox(tlumacz('Kontrola samoprzecięć', 'Self-intersection check'))
        self.kontrola.setChecked(True)
        f.addRow(self.kontrola)
        self.limit = QtWidgets.QSpinBox()
        self.limit.setRange(10, 3600)
        self.limit.setValue(600)
        self.limit.setSuffix(' s')
        f.addRow(translate('SurfaceStudio', 'Computation time limit'), self.limit)
        self.eksport = QtWidgets.QCheckBox(translate('SurfaceStudio', 'Also prepare a 3MF file'))
        f.addRow(self.eksport)
        self.ukryj = QtWidgets.QCheckBox(tlumacz('Ukryj bryłę po nałożeniu wzoru', 'Hide the solid after applying'))
        self.ukryj.setChecked(False)
        f.addRow(self.ukryj)
        self.zgodnosc = QtWidgets.QCheckBox(tlumacz('Tryb zgodności (teselacja w GUI)', 'Compatibility mode (tessellation in GUI)'))
        f.addRow(self.zgodnosc)
        self.interpreter_przycisk = QtWidgets.QPushButton(translate('SurfaceStudio', 'Choose Python interpreter…'))
        f.addRow(self.interpreter_przycisk)
        otwarta = ustawienie('wiecej', False)
        g.setChecked(otwarta)
        tresc.setVisible(otwarta)
        g.toggled.connect(tresc.setVisible)
        g.toggled.connect(lambda wl: zapisz_ustawienie('wiecej', wl))
        return g

    def _buduj_dol(self):
        """Stały dół doku: objaśnienia, komunikaty i przyciski wykonania są zawsze widoczne."""
        d = QtWidgets.QVBoxLayout(self.dol)
        from .pomoc_kontekstowa import Przewodnik
        self.przewodnik = Przewodnik(self, tlumacz(
            'Wybierz wzór z biblioteki, ustaw podziałkę i wysokość, kliknij ścianę bryły, potem Podgląd na modelu albo Nałóż wzór. '
            'Najedź na pole, aby przeczytać, co robi.',
            'Pick a pattern, set pitch and height, click a face of the solid, then Preview on model or Apply. Hover a control to see what it does.'))
        d.addWidget(self.przewodnik.ramka)
        self.ostrzezenia = QtWidgets.QLabel('')
        self.ostrzezenia.setWordWrap(True)
        self.ostrzezenia.setStyleSheet('color: ' + kolor_ostrzezen(self))
        d.addWidget(self.ostrzezenia)
        self.status = QtWidgets.QLabel(translate('SurfaceStudio', 'Ready. The result will be a separate mesh object.'))
        self.status.setWordWrap(True)
        d.addWidget(self.status)
        self.postep = QtWidgets.QProgressBar()
        self.postep.hide()
        d.addWidget(self.postep)
        self.akcje_relief = QtWidgets.QWidget()
        a = QtWidgets.QVBoxLayout(self.akcje_relief)
        a.setContentsMargins(0, 0, 0, 0)
        rzad = QtWidgets.QHBoxLayout()
        self.start = QtWidgets.QPushButton(translate('SurfaceStudio', 'Apply pattern to selected faces'))
        wyroznij_glowny(self.start)
        self.start.clicked.connect(self.generuj)
        rzad.addWidget(self.start)
        a.addLayout(rzad)
        rzad = QtWidgets.QHBoxLayout()
        self.podglad3d = QtWidgets.QPushButton(translate('SurfaceStudio', 'Preview on model'))
        self.podglad3d.setToolTip(translate('SurfaceStudio', 'Quick, simplified relief in the 3D view (temporary object, the relief is not changed)'))
        self.podglad3d.clicked.connect(self.podglad_na_modelu)
        self.stop = QtWidgets.QPushButton(translate('SurfaceStudio', 'Cancel'))
        self.stop.setEnabled(False)
        self.stop.clicked.connect(self.anuluj)
        rzad.addWidget(self.podglad3d)
        rzad.addWidget(self.stop)
        a.addLayout(rzad)
        d.addWidget(self.akcje_relief)
        self.akcje_struktur = QtWidgets.QWidget()
        self.uklad_akcji_struktur = QtWidgets.QVBoxLayout(self.akcje_struktur)
        self.uklad_akcji_struktur.setContentsMargins(0, 0, 0, 0)
        self.akcje_struktur.hide()
        d.addWidget(self.akcje_struktur)
        rzad = QtWidgets.QHBoxLayout()
        self.podpowiedzi = QtWidgets.QCheckBox(tlumacz('Objaśnienia', 'Explanations'))
        rzad.addWidget(self.podpowiedzi)
        rzad.addStretch(1)
        self.zestawy_przycisk = self._przycisk_menu(translate('SurfaceStudio', 'Presets'),
            translate('SurfaceStudio', 'Saved setting presets: apply, save current, import or export the library'), self.odswiez_menu_zestawow)
        self.opcje = self._przycisk_menu(translate('SurfaceStudio', 'Options'),
            translate('SurfaceStudio', 'Interface language, restore defaults, diagnostic report'), self.odswiez_menu_opcji)
        rzad.addWidget(self.zestawy_przycisk)
        rzad.addWidget(self.opcje)
        d.addLayout(rzad)

    def _po_motywie(self, *_):
        """Uzupełnienie wspólnego stylu Precision o role używane tylko w tym panelu."""
        from .precision_ui import paleta, DANE
        p = paleta(self.precision.motyw.currentData())
        gestosc = self.precision.gestosc.currentData()
        # Arkusz budujemy od bazy przy każdej zmianie motywu — dawniej dopisywanie
        # do bieżącego arkusza wydłużało go z każdym przełączeniem.
        self.setStyleSheet(self.precision.qss + '''
QWidget[studio_root="true"] QTabBar::tab { min-width: 60px; }
''')
        # Przycisk główny wyraźnie wyższy od pomocniczych (zgłoszenie z FreeCAD 26.3), także po zmianie gęstości.
        self.podglad3d.ensurePolished()
        self.start.ensurePolished()
        self.start.setMinimumHeight(max(round(self.start.fontMetrics().height() * 2.2), self.podglad3d.sizeHint().height() + 8))
        m = DANE['density'][gestosc]['space'] - 4
        self.dol.layout().setContentsMargins(m, m // 2 + 2, m, m)
        self.dol.layout().setSpacing(4 if gestosc == 'compact' else 6)
        self.przewodnik.ustaw_palete(p)

    # ---------------------------------------------------------- tryby panelu

    def zmien_tryb_panelu(self, indeks):
        """Na ścianach / Nowa bryła / Struktury 3MF — ta sama biblioteka, inne miejsce użycia wzoru."""
        struktury = indeks == self.TRYB_STRUKTURY
        self.strona_relief.setVisible(not struktury)
        self.akcje_relief.setVisible(not struktury)
        self.strona_struktur.setVisible(struktury)
        self.akcje_struktur.setVisible(struktury)
        # Komunikaty reliefu nie dotyczą struktur (te mają własny stan nad przyciskami).
        self.status.setVisible(not struktury)
        self.ostrzezenia.setVisible(not struktury)
        if struktury:
            self.wskazywanie.wylacz()
            self.pokaz_struktury()
            return
        self.ustaw_tryb(indeks == self.TRYB_BRYLA)
        if hasattr(self, 'przewodnik'):
            from .pomoc_kontekstowa import opis_wzoru
            self.przewodnik.pokaz(self.nazwa_wzoru.text() + '\n' + opis_wzoru(self.kod_wzoru()))
        if indeks == self.TRYB_SCIANY and self.isVisible():
            self.wskazuj.setChecked(True)
            self.wskazywanie.wlacz()
            self.odswiez_wybor()

    def pokaz_struktury(self, zaznaczenie=False):
        from .strona_struktur import StronaStruktur
        if self.strona_struktur_obj is None:
            self.strona_struktur_obj = StronaStruktur(self)
        if self.tryby.currentIndex() != self.TRYB_STRUKTURY:
            self.tryby.setCurrentIndex(self.TRYB_STRUKTURY)
        if zaznaczenie:
            self.strona_struktur_obj.wczytaj(False)
        elif self.strona_struktur_obj.panel is None:
            self.strona_struktur_obj.wczytaj(True)

    def odswiez_wymiary(self, *_):
        """Pokazuje tylko wymiary, które dany kształt naprawdę używa."""
        uzywane = WYMIARY_KSZTALTOW[self.ksztalt.currentData()]
        for kod, pole in self.wymiary.items():
            pokaz_wiersz(self.sekcja_bryly.layout(), pole, kod in uzywane)

    def ustaw_tryb(self, bryla):
        """Tryb ścian (domyślny) albo samodzielnej bryły; przełącza widoczne sekcje panelu."""
        self.tryb_bryly = bryla
        self.sekcja_bryly.setVisible(bryla)
        self.sekcja_scian.setVisible(not bryla)
        self.start.setText(translate('SurfaceStudio', 'Create solid') if bryla else translate('SurfaceStudio', 'Apply pattern to selected faces'))
        self.podglad3d.setEnabled(not bryla)
        if bryla:
            self.wskazuj.setChecked(False)
            self.odswiez_wymiary()
        indeks = self.TRYB_BRYLA if bryla else self.TRYB_SCIANY
        if self.tryby.currentIndex() != indeks:
            poprzednie = self.tryby.blockSignals(True)
            self.tryby.setCurrentIndex(indeks)
            self.tryby.blockSignals(poprzednie)
            self.strona_relief.show()
            self.akcje_relief.show()
            self.strona_struktur.hide()
            self.akcje_struktur.hide()
            self.status.show()
            self.ostrzezenia.show()

    def tryb_bryla(self):
        self.ustaw_tryb(True)

    def tryb_scian(self):
        self.ustaw_tryb(False)
        self.wskazuj.setChecked(True)

    def odswiez_widocznosc(self, *_):
        """Formularz pokazuje tylko ustawienia, które działają dla wybranego wzoru (wszystkie zostają zapisane)."""
        kod = self.kod_wzoru()
        f = self.formularz
        molet = kod in moletowanie.TYPY
        skosny = molet and any('b' in r for r in moletowanie.TYPY[kod][1])
        obraz = kod in ('mapa', wzory.wzory_p12.OBRAZ_SCIANA)
        cala_sciana = kod == wzory.wzory_p12.OBRAZ_SCIANA
        for pole, widoczne in ((self.pola['podzialka'], not cala_sciana), (self.skos, not cala_sciana),
                               (self.pola['dopuszczalne_wglebienie'], self.kierunek.currentData() == 'wklesly'),
                               (self.kat_zeba, molet), (self.kat_pochylenia, skosny), (self.asymetria, molet),
                               (self.molet_dokladny, molet), (self.info_molet, molet),
                               (self.ziarno, kod in wzory.LOSOWE), (self.mapa_przycisk, obraz),
                               (self.obraz_wypelnienie, cala_sciana), (self.obraz_obrot, cala_sciana),
                               (self.obraz_lustro, cala_sciana), (self.mapa_odwroc, obraz),
                               (self.mapa_kontrast, obraz), (self.mapa_wygladzanie, obraz),
                               (self.rownanie, kod == 'rownanie')):
            pokaz_wiersz(f, pole, widoczne)
        self.mapa_przycisk.setText(self.mapa_przycisk.property('plik') or tlumacz('Wybierz obraz…', 'Choose image…'))

    # ---------------------------------------------------------- przeciągnij i upuść obraz

    ROZSZERZENIA_OBRAZU = ('.png', '.jpg', '.jpeg', '.bmp', '.svg')

    def _plik_obrazu(self, zdarzenie):
        dane = zdarzenie.mimeData()
        if not dane.hasUrls():
            return None
        for url in dane.urls():
            sciezka = url.toLocalFile()
            if sciezka and Path(sciezka).suffix.lower() in self.ROZSZERZENIA_OBRAZU:
                return sciezka
        return None

    def dragEnterEvent(self, zdarzenie):
        if self.tryby.currentIndex() != self.TRYB_STRUKTURY and self._plik_obrazu(zdarzenie):
            zdarzenie.acceptProposedAction()

    def dropEvent(self, zdarzenie):
        sciezka = self._plik_obrazu(zdarzenie)
        if sciezka:
            zdarzenie.acceptProposedAction()
            self.wczytaj_mape(sciezka)

    # ---------------------------------------------------------- strefy i maski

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

    def _widzet(self, klucz):
        if '.' in klucz:
            slownik, nazwa = klucz.split('.')
            return getattr(self, slownik).get(nazwa)
        return getattr(self, klucz, None)

    def etykieta(self, widzet):
        """Etykieta wiersza formularza dla pola (także pola osadzonego obok suwaka)."""
        for f in self.findChildren(QtWidgets.QFormLayout):
            w = widzet
            while w is not None and w is not self:
                if f.getWidgetPosition(w)[0] >= 0:
                    return f.labelForField(w)
                w = w.parentWidget()
        return None

    def ustaw_podpowiedzi(self, wlaczone):
        """Dymki objaśniające (pomoc.TEKSTY) albo krótkie podpowiedzi domyślne; pole objaśnień w dole doku."""
        from .pomoc_kontekstowa import teksty_panelu
        for klucz, tekst in teksty_panelu().items():
            widzet = self._widzet(klucz) if not klucz.startswith('precision.') else None
            if widzet is None:
                continue
            self.krotkie_podpowiedzi.setdefault(klucz, widzet.toolTip())
            # Tekst sformatowany jako HTML, aby Qt zawijał długi dymek.
            dymek = f'<qt>{tekst}</qt>' if wlaczone else self.krotkie_podpowiedzi[klucz]
            for w in [widzet, *widzet.findChildren(QtWidgets.QAbstractButton)]:
                w.setToolTip(dymek)
            suwak = getattr(widzet, '_precision_suwak', None)
            if suwak is not None:
                suwak.setToolTip(dymek)
            etykieta = self.etykieta(widzet)
            if etykieta is not None:
                etykieta.setToolTip(dymek)
        if hasattr(self, 'przewodnik'):
            self.przewodnik.ramka.setVisible(wlaczone)
        zapisz_ustawienie('podpowiedzi', wlaczone)
        self.odswiez_liste()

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
        if self.tryby.currentIndex() != self.TRYB_SCIANY:
            return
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

    def _przycisk_menu(self, tekst, dymek, przed_pokazaniem):
        przycisk = QtWidgets.QToolButton()
        przycisk.setText(tekst)
        przycisk.setToolTip(dymek)
        przycisk.setPopupMode(QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup)
        przycisk._menu_surface = QtWidgets.QMenu(przycisk)
        przycisk.setMenu(przycisk._menu_surface)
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
                    self.kat_zeba, self.kat_pochylenia, self.asymetria, self.obraz_wypelnienie]
        for w in liczbowe:
            w.valueChanged.connect(self.zaplanuj_podglad)
        for w in (self.kierunek, self.drugi, self.profil, self.obraz_obrot):
            w.currentIndexChanged.connect(self.zaplanuj_podglad)
        self.gradient.toggled.connect(self.zaplanuj_podglad)
        self.obraz_lustro.toggled.connect(self.zaplanuj_podglad)
        self.lista.currentItemChanged.connect(self.odswiez_widocznosc)
        self.lista.currentItemChanged.connect(self.pokaz_karte)
        self.kierunek.currentIndexChanged.connect(self.odswiez_widocznosc)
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
        from .precision_ui import klucz
        slowa = klucz(self.szukaj.text()).split()
        for grupa, pozycje in wzory.KATALOG.items():
            if kat != WSZYSTKIE and grupa != kat:
                continue
            for k, ang in pozycje:
                opis = tr(ang)
                # Szukanie bez ogonków, po nazwie w języku panelu, nazwie angielskiej, rodzinie i kodzie.
                if not all(s in klucz(' '.join((opis, ang, tr(grupa), k))) for s in slowa):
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

    def pokaz_karte(self, *_):
        """Nazwa i krótki opis wybranego wzoru obok podglądu 2D."""
        from .pomoc_kontekstowa import opis_wzoru
        item = self.lista.currentItem()
        kod = self.kod_wzoru()
        self.nazwa_wzoru.setText(item.text() if item is not None else '')
        self.opis_krotki.setText(opis_wzoru(kod) if kod else '')

    def kod_wzoru(self):
        item = self.lista.currentItem()
        return item.data(QtCore.Qt.ItemDataRole.UserRole) if item else ''

    def wybierz_interpreter(self):
        exe, _ = QtWidgets.QFileDialog.getOpenFileName(self, translate('SurfaceStudio', 'Select the Python interpreter shipped with FreeCAD'))
        if exe:
            self.exe, self.args = exe, []
            self.status.setText(translate('SurfaceStudio', 'Interpreter: {0}').format(exe))
            self.zaplanuj_podglad()

    def wczytaj_mape(self, nazwa=None):
        """Obraz jako źródło wzoru: jasność = wysokość. Bez wybranego wzoru obrazowego — obraz na całą ścianę."""
        if not nazwa:
            nazwa, _ = QtWidgets.QFileDialog.getOpenFileName(self, tlumacz('Obraz jako wzór', 'Image as pattern'), '', translate('SurfaceStudio', 'Images (*.png *.svg *.jpg *.bmp)'))
        if not nazwa:
            return
        try:
            self.mapa_surowa = wczytaj_obraz(nazwa)
        except ValueError as e:
            self.status.setText(tekst_bledu(e))
            return
        self.mapa_zrodlo = opis_oryginalu(nazwa)
        self.przelicz_mape()
        self.mapa_przycisk.setProperty('plik', Path(nazwa).name)
        kod = self.kod_wzoru() if self.kod_wzoru() in ('mapa', wzory.wzory_p12.OBRAZ_SCIANA) else wzory.wzory_p12.OBRAZ_SCIANA
        self.kategoria.setCurrentIndex(0)
        self.szukaj.clear()
        self.wybierz(kod)
        self.odswiez_widocznosc()
        self.status.setText(tlumacz('Obraz „{0}” wczytany. Jasne miejsca będą wyżej (odwrócenie w ustawieniach obrazu).',
                                    'Image “{0}” loaded. Light areas become higher (invert in the image settings).').format(Path(nazwa).name))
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
        self.mapa_przycisk.setProperty('plik', zrodlo.get('plik') or translate('SurfaceStudio', 'Loaded image'))
        self.przelicz_mape()
        self.odswiez_widocznosc()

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
        obraz = wzory.wzory_p12.OBRAZ_SCIANA
        if obraz in (p['wzor'], p['wzor2']):
            p.update(obraz_wypelnienie=self.obraz_wypelnienie.value(), obraz_obrot=self.obraz_obrot.currentData(),
                     obraz_lustro=self.obraz_lustro.isChecked())
        if self.mapa_surowa is not None and ('mapa' in (p['wzor'], p['wzor2']) or obraz in (p['wzor'], p['wzor2'])):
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
        self.obraz_wypelnienie.setValue(float(p.get('obraz_wypelnienie', 90)))
        self.obraz_obrot.setCurrentIndex(max(0, self.obraz_obrot.findData(int(p.get('obraz_obrot', 0)))))
        self.obraz_lustro.setChecked(bool(p.get('obraz_lustro', False)))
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
            self.podglad.setPixmap(img.scaled(92, 92, QtCore.Qt.AspectRatioMode.KeepAspectRatio, QtCore.Qt.TransformationMode.SmoothTransformation))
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

    def udostepnij_sciany(self, *_):
        from .dostep import przelacz
        if self.proces is not None:
            self.status.setText(tlumacz('Poczekaj na zakończenie obliczeń.', 'Finish the calculation first.'))
            return
        self.usun_podglad()
        doc = App.ActiveDocument
        wybor = Gui.Selection.getSelection()
        kandydaci = [r for r in (doc.Objects if doc else []) if jest_reliefem(r)
                     and obiekt.jest_parametryczny(r)
                     and (not wybor or r in wybor or r.Zrodlo in wybor)]
        if len(kandydaci) != 1:
            self.status.setText(tlumacz('Zaznacz jeden relief Surface Studio w drzewie projektu.', 'Select one Surface Studio relief in the document tree.'))
            return
        relief = kandydaci[0]
        przelacz(relief, True)
        self.ukryj.setChecked(False)
        if relief in wybor:
            Gui.Selection.removeSelection(relief)
        self.wskazywanie.wyczysc()
        from .dostep import problem_eksportu
        self.status.setText(problem_eksportu(relief) or tlumacz('Wybieraj ściany bryły. Wzór zmienisz dwuklikiem reliefu w drzewie.', 'Select solid faces. Double-click the relief in the tree to change its pattern.'))

    def przenies_na_koniec(self, relief):
        from .dostep import koniec_bryly
        try:
            if relief.Zrodlo is None or self.proces is not None:
                raise ValueError(tlumacz('Sprawdź źródło i zakończ bieżące obliczenia.', 'Check the source and finish the current calculation.'))
            cel = koniec_bryly(relief.Zrodlo)
            if cel.Name == relief.Zrodlo.Name:
                raise ValueError(tlumacz('Relief jest już powiązany z bieżącą operacją.', 'The relief is already linked to the current operation.'))
            if znajdz_relief(cel) is not None:
                raise ValueError(tlumacz('Na końcowej operacji istnieje już osobny relief.', 'A separate relief already exists on the final operation.'))
            stare = wpisy_reliefu(relief)
            if not stare or any(not w.get('podpis') for w in stare.values()):
                raise ValueError(tlumacz('Brak podpisów ścian. Wskaż ściany ręcznie.', 'Face signatures are missing. Select faces manually.'))
            wpisy = dopasuj_wpisy(cel, stare)
            self.wskazywanie.wyczysc()
            self.generuj(gotowe=(cel, relief, wpisy))
        except ValueError as blad:
            self.status.setText(str(blad))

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
        if gotowe and hasattr(self.cel, 'DostepDoScian'):
            self.ukryj_zrodlo = not self.cel.DostepDoScian
        (k / 'parametry.json').write_text(json.dumps(p), encoding='utf-8')
        self.wynik = k / 'wynik.stl'

    def _zadanie_scian(self, p, katalog, gotowe):
        """Ściany do przeliczenia: dotychczasowe z reliefu bryły + nowo zaznaczone."""
        if gotowe:
            zrodlo, relief, wpisy = gotowe
        else:
            zrodlo, nazwy = self.sciany_do_pracy()
            relief = znajdz_relief(zrodlo) if self.dolaczaj.isChecked() else None
            if relief is None and self.dolaczaj.isChecked():
                from .dostep import koniec_bryly
                for stary in zrodlo.Document.Objects:
                    if (jest_reliefem(stary) and getattr(stary, 'Zrodlo', None) is not None
                            and koniec_bryly(stary.Zrodlo).Name == zrodlo.Name):
                        raise ValueError(tlumacz('Na wcześniejszej operacji istnieje relief. W jego menu wybierz „Przelicz na końcu Body”, aby zachować wzór.', 'A relief exists on an earlier operation. Choose “Rebuild on Body tip” in its menu to retain the pattern.'))
            wpisy = dopasuj_wpisy(zrodlo, wpisy_reliefu(relief))
            for n in nazwy:
                wpisy[n] = dict(parametry=parametry_do_zapisu(p),
                                podpis=podpis_sciany(zrodlo.Shape.Faces[int(n[4:]) - 1], zrodlo.Shape, n))
        from .dostep import koniec_bryly
        if koniec_bryly(zrodlo).Name != zrodlo.Name:
            raise ValueError(tlumacz('Źródło jest wcześniejszą operacją. Wybierz „Przelicz na końcu Body”.', 'The source is an earlier operation. Choose “Rebuild on Body tip”.'))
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
        """W trybie edycji podgląd przepuszcza kliknięcia do widocznej bryły."""
        self.usun_podglad()
        obj = doc.addObject('Mesh::Feature', 'SurfaceStudioPodglad')
        obj.Label = translate('SurfaceStudio', 'Surface Studio preview (temporary)')
        obj.Mesh = siatka
        self.podglad_obiekt = (doc.Name, obj.Name)
        zrodlo = doc.getObject(self.zrodlo[0]) if self.zrodlo else None
        if zrodlo is not None and not self.ukryj_zrodlo and zrodlo.ViewObject.Visibility:
            from .dostep import przepusc
            try:
                przepusc(obj.ViewObject, True)
                zrodlo = None
            except Exception as blad:
                App.Console.PrintWarning('Surface Studio — podgląd bez filtra. '+str(blad)+'\n')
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
        if not hasattr(self, '_menu_jezyka'):
            self._menu_jezyka = QtWidgets.QMenu(translate('SurfaceStudio', 'Interface language'), self.opcje)
        jezyk = self._menu_jezyka
        jezyk.clear()
        menu.addMenu(jezyk)
        from . import jezyki
        biezacy = ustawienie('jezyk', '')
        for kod, nazwa in [('', translate('SurfaceStudio', 'Same as FreeCAD'))] + jezyki.dostepne_jezyki():
            akcja = jezyk.addAction(nazwa)
            akcja.setCheckable(True)
            akcja.setChecked(kod == biezacy)
            akcja.triggered.connect(lambda _=False, k=kod: self.ustaw_jezyk(k))
        menu.addAction(translate('SurfaceStudio', 'Restore default settings')).triggered.connect(lambda: self.przywroc_domyslne())
        menu.addAction(translate('SurfaceStudio', 'Diagnostic report…')).triggered.connect(lambda: self.raport_diagnostyczny())
        menu.addSeparator()
        menu.addAction(tlumacz('Pełny opis ustawień…', 'Full settings guide…')).triggered.connect(self.przewodnik.pokaz_pelny)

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
            from .dostep import koniec_bryly
            if koniec_bryly(zrodlo).Name != zrodlo.Name:
                return tlumacz('Zmieniono końcową operację bryły podczas obliczeń. Ponów przeliczenie.', 'The Body tip changed during computation. Rebuild the relief.')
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
            if self.zrodlo:
                obj.DostepDoScian = not self.ukryj_zrodlo
                obiekt.zastosuj_aktywnosc(obj)
            doc.recompute()
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
        if self.pusty and App.ActiveDocument == doc:
            try:
                Gui.activeDocument().activeView().fitAll()
            except Exception:
                pass
        if self.ostatni:
            self.ostatni.cleanup()
        self.ostatni, self.tmp = self.tmp, None
        self.ostatni_cel = (doc.Name, obj.Name, getattr(obj, 'PodpisZrodla', ''), getattr(obj, 'ScianyJSON', '')) if self.zrodlo else None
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
        zapisz_wlasciwosci(obj, self.parametry, zrodlo, self.wpisy, getattr(self, 'podpis_zrodla', ''), self.info)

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
        if self.ostatni_cel:
            from .dostep import problem_eksportu
            nazwa_doc, nazwa_obj, podpis, sciany = self.ostatni_cel
            doc = App.listDocuments().get(nazwa_doc)
            cel = doc.getObject(nazwa_obj) if doc else None
            if cel is None or podpis != getattr(cel, 'PodpisZrodla', '') or sciany != getattr(cel, 'ScianyJSON', ''):
                self.status.setText(tlumacz('Ostatni wynik nie odpowiada dokumentowi. Wybierz bieżący relief w drzewie.', 'The last result no longer matches the document. Select the current relief in the tree.'))
                return
            blad = problem_eksportu(cel)
            if blad:
                self.status.setText(blad)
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
        if self.strona_struktur_obj is not None:
            self.strona_struktur_obj.zamknij()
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
        from .dostep import problem_eksportu
        blad = problem_eksportu(reliefy[0])
        if blad:
            self.status.setText(blad)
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


class Dok(QtWidgets.QDockWidget):
    """Natywny dok FreeCAD: przypinany po prawej, odpinany, przesuwany, ukrywany przy zmianie środowiska."""

    def __init__(self, panel):
        super().__init__('Surface Studio', Gui.getMainWindow())
        self.setObjectName('SurfaceStudioPrecisionDock')   # nazwa jak w P11i: FreeCAD odtworzy położenie doku
        self.setAllowedAreas(QtCore.Qt.DockWidgetArea.LeftDockWidgetArea | QtCore.Qt.DockWidgetArea.RightDockWidgetArea)
        self.setFeatures(QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetClosable
                         | QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetMovable
                         | QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        self.setWidget(panel)

    def closeEvent(self, zdarzenie):
        # Zamknięcie doku przerywa obliczenia tak jak zamknięcie panelu (wynik nie trafi do dokumentu).
        if self.widget() is not None:
            self.widget().close()
        super().closeEvent(zdarzenie)


def pokaz_panel():
    """Panel w doku głównego okna (jeden na sesję); w testach bez okna głównego — samodzielny."""
    global PANEL
    if PANEL is None:
        PANEL = Panel()
        okno = Gui.getMainWindow()
        if okno is not None:
            PANEL.dok = Dok(PANEL)
            okno.addDockWidget(QtCore.Qt.DockWidgetArea.RightDockWidgetArea, PANEL.dok)
            PANEL.dok.setFloating(False)
            okno.resizeDocks([PANEL.dok], [380], QtCore.Qt.Orientation.Horizontal)
    dok = getattr(PANEL, 'dok', None)
    if dok is not None:
        dok.show()
        PANEL.show()
        dok.raise_()
    else:
        PANEL.show()
        PANEL.raise_()
    return PANEL


def ukryj_panel():
    """Zmiana środowiska pracy: dok znika, obliczenia i ustawienia zostają."""
    if PANEL is None:
        return
    dok = getattr(PANEL, 'dok', None)
    (dok or PANEL).hide()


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
            if self.akcja not in ('tryb_bryla', 'tryb_scian') and panel.tryby.currentIndex() == panel.TRYB_STRUKTURY:
                panel.tryby.setCurrentIndex(panel.TRYB_SCIANY)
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
