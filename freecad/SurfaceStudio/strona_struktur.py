# SPDX-License-Identifier: MIT
"""Tryb „Struktury 3MF” w doku: biblioteka konstrukcji na górze, pełny formularz pod nią.

Silnik struktur i jego panel (struktury/panel_struktur.py) zostają bez zmian; tu tylko osadzamy
formularz w tym samym doku i stylu co reliefy (bez zagnieżdżonego przewijania i bez drugiego nagłówka).
"""
from PySide import QtCore as C, QtWidgets as Q

from .precision_ui import tlumacz, klucz


class BezEscape(C.QObject):
    """Panel struktur to QDialog — w doku klawisz Esc nie może go zamknąć (pusty dok)."""

    def eventFilter(self, obiekt, zdarzenie):
        return zdarzenie.type() == C.QEvent.Type.KeyPress and zdarzenie.key() == C.Qt.Key.Key_Escape


class StronaStruktur:
    def __init__(self, panel):
        self.relief = panel
        self.panel = None
        self.filtr_esc = BezEscape(panel)
        u = panel.uklad_struktur
        g = Q.QGroupBox(tlumacz('Biblioteka konstrukcji', 'Construction library'))
        v = Q.QVBoxLayout(g)
        self.szukaj = Q.QLineEdit()
        self.szukaj.setPlaceholderText(tlumacz('Szukaj konstrukcji…', 'Search constructions…'))
        self.szukaj.setClearButtonEnabled(True)
        v.addWidget(self.szukaj)
        self.lista = Q.QListWidget()
        self.lista.setWordWrap(True)
        self.lista.setFixedHeight(150)
        self.lista.setAccessibleName(tlumacz('Konstrukcje przestrzenne', 'Spatial constructions'))
        v.addWidget(self.lista)
        r = Q.QHBoxLayout()
        self.nowa = Q.QPushButton(tlumacz('Nowa konstrukcja', 'New construction'))
        self.zaznaczenie = Q.QPushButton(tlumacz('Na zaznaczonej ścianie', 'On selected face'))
        r.addWidget(self.nowa)
        r.addWidget(self.zaznaczenie)
        v.addLayout(r)
        self.opis = Q.QLabel()
        self.opis.setWordWrap(True)
        self.opis.setProperty('studio_role', 'muted')
        v.addWidget(self.opis)
        u.addWidget(g)
        self.grupa = g
        self.miejsce = Q.QVBoxLayout()
        u.addLayout(self.miejsce)
        self.nowa.clicked.connect(lambda: self.wczytaj(True))
        self.zaznaczenie.clicked.connect(lambda: self.wczytaj(False))
        self.szukaj.textChanged.connect(self.odswiez_katalog)
        self.lista.currentItemChanged.connect(self.wybrano)
        panel.precision.motyw.currentIndexChanged.connect(self.synchronizuj)
        panel.precision.gestosc.currentIndexChanged.connect(self.synchronizuj)
        h = panel.przewodnik
        h.podlacz(self.szukaj, tlumacz('Filtruje konstrukcje po nazwie i identyfikatorze.', 'Filters constructions by name and identifier.'),
                  tlumacz('Szukaj konstrukcji', 'Search constructions'))
        h.podlacz(self.lista, tlumacz('Wybierz rodzaj konstrukcji; formularz poniżej pokazuje jej wymiary i wzór.',
                                      'Pick a construction; the form below shows its dimensions and pattern.'))
        h.podlacz(self.nowa, tlumacz('Nowa niezależna konstrukcja, bez powiązania ze ścianą.', 'New independent construction, not linked to a face.'))
        h.podlacz(self.zaznaczenie, tlumacz('Użyj zaznaczonej obsługiwanej ściany albo istniejącej grupy struktur (zaznacz w drzewie lub widoku).',
                                            'Use the selected supported face or an existing structure group (select in the tree or view).'))

    # ---------------------------------------------------------- panel silnika struktur

    def wczytaj(self, samodzielne):
        stary = self.panel
        if stary is not None:
            if stary.proces is not None:
                self.relief.status.setText(tlumacz('Najpierw zakończ lub anuluj obliczenia.', 'Finish or cancel the calculation first.'))
                return False
            if stary.gotowy is not None:
                decyzja = Q.QMessageBox.question(self.relief, 'Surface Studio',
                    tlumacz('Zastąpić aktualny formularz? Niewstawiony wynik zostanie utracony.',
                            'Replace the current form? A result not inserted will be lost.'))
                if decyzja != Q.QMessageBox.StandardButton.Yes:
                    return False
        from .struktury.polecenie_struktur import PolecenieStruktur
        nowy = PolecenieStruktur().utworz_panel(self.relief.strona_struktur, samodzielne=samodzielne)
        if nowy is None:
            return False
        if stary is not None:
            self.usun()
        self.panel = nowy
        self._osadz(nowy)
        self.opis.setText(nowy.windowTitle() if nowy.powiazany_ze_zrodlem else tlumacz(
            'Konstrukcja niezależna. Aby powiązać ją ze ścianą, zaznacz ścianę i kliknij „Na zaznaczonej ścianie”.',
            'Independent construction. To link it to a face, select the face and click “On selected face”.'))
        self.szukaj.clear()
        self.odswiez_katalog()
        return True

    def _osadz(self, p):
        p.setWindowFlags(C.Qt.WindowType.Widget)
        p.setObjectName('SurfaceStudioPanelStruktur')
        p.installEventFilter(self.filtr_esc)
        p.precision.ramka.hide()   # nagłówek ma już dok
        p.rodzaj.hide()            # rodzaj wybiera się w bibliotece konstrukcji powyżej (ta sama lista)
        u = p.layout()
        # Formularz bez wewnętrznego przewijania: przewija się cały dok, jak w trybie reliefów.
        for i in range(u.count()):
            w = u.itemAt(i).widget()
            if isinstance(w, Q.QScrollArea) and w.widget() is p.formularz:
                w.takeWidget()
                p.formularz.setAutoFillBackground(False)   # tło jak reszta doku, bez „karty w karcie”
                u.insertWidget(i, p.formularz)
                u.removeWidget(w)
                w.hide()   # do czasu usunięcia nie może zasłaniać formularza
                w.deleteLater()
                break
        # Przyciski, stan i postęp — w stałym dole doku, tak samo jak przy reliefach.
        a = self.relief.uklad_akcji_struktur
        while a.count():
            element = a.takeAt(0)
            if element.widget() is not None:
                element.widget().deleteLater()
            elif element.layout() is not None:
                element.layout().deleteLater()
        for w in (getattr(p.precision, 'zgodnosc', None), p.info, p.pasek):
            if w is not None:
                u.removeWidget(w)
                a.addWidget(w)
        p.generuj.setProperty('studio_role', 'primary')
        rzad = Q.QHBoxLayout()
        for b in (p.generuj, p.anuluj):
            rzad.addWidget(b)
        a.addLayout(rzad)
        rzad = Q.QHBoxLayout()
        for b in (p.wstaw, p.eksport):
            rzad.addWidget(b)
        a.addLayout(rzad)
        self.miejsce.addWidget(p)
        p.rodzaj.currentIndexChanged.connect(self.odswiez_katalog)
        for sygnal in (p.generuj.clicked, p.anuluj.clicked, p.timer.timeout):
            sygnal.connect(self.stan_katalogu)
        from .pomoc_kontekstowa import podlacz_struktury
        podlacz_struktury(self.relief.przewodnik, p)
        from .surface_panel import dopasuj_formularz
        for f in p.findChildren(Q.QFormLayout):
            dopasuj_formularz(f)
        self.synchronizuj()
        p.show()

    def synchronizuj(self, *_):
        p = self.panel
        if p is None:
            return
        for nazwa in ('motyw', 'gestosc'):
            a, b = getattr(self.relief.precision, nazwa), getattr(p.precision, nazwa)
            poprzednie = b.blockSignals(True)
            b.setCurrentIndex(b.findData(a.currentData()))
            b.blockSignals(poprzednie)
        p.precision.odswiez()
        p.precision.ramka.hide()
        # Przeniesione przyciski dostają styl panelu reliefów (ten sam motyw).
        self.relief.setStyleSheet(self.relief.styleSheet())

    def odswiez_katalog(self, *_):
        p = self.panel
        poprzednie = self.lista.blockSignals(True)
        try:
            self.lista.clear()
            if p is None:
                return
            slowa = klucz(self.szukaj.text()).split()
            for i in range(p.rodzaj.count()):
                nazwa, kod = p.rodzaj.itemText(i), p.rodzaj.itemData(i)
                if all(s in klucz(nazwa + ' ' + kod) for s in slowa):
                    e = Q.QListWidgetItem(nazwa)
                    e.setData(C.Qt.ItemDataRole.UserRole, kod)
                    self.lista.addItem(e)
                    if kod == p.rodzaj.currentData():
                        self.lista.setCurrentItem(e)
        finally:
            self.lista.blockSignals(poprzednie)
        self.stan_katalogu()

    def stan_katalogu(self, *_):
        p = self.panel
        aktywny = p is not None and p.proces is None and p.rodzaj.isEnabled()
        self.lista.setEnabled(aktywny)
        self.szukaj.setEnabled(aktywny)

    def wybrano(self, item, *_):
        p = self.panel
        if item is None or p is None or p.proces is not None or not p.rodzaj.isEnabled():
            return
        i = p.rodzaj.findData(item.data(C.Qt.ItemDataRole.UserRole))
        if i >= 0 and i != p.rodzaj.currentIndex():
            p.rodzaj.setCurrentIndex(i)

    def usun(self):
        p, self.panel = self.panel, None
        if p is not None:
            self.miejsce.removeWidget(p)
            p.done(Q.QDialog.DialogCode.Rejected)
            p.deleteLater()

    def zamknij(self):
        self.usun()
        self.lista.clear()
