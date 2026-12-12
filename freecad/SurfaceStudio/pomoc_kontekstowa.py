# SPDX-License-Identifier: MIT
"""Pomoc kontekstowa: pole „Co robi to ustawienie?”, dymki, przeszukiwalny pełny opis (offline).

Teksty kontrolek: pomoc.TEKSTY (tłumaczenia Qt) uzupełnione parami PL/EN dla kontrolek P12.
Każda widoczna kontrolka panelu ma opis — pilnuje tego test (test_p12_panel).
"""
from html import escape

from PySide import QtCore as C, QtWidgets as Q

from .precision_ui import tlumacz
from .jezyki import tr
from . import pomoc
from .opisy import TEKSTY_P12, OPISY, POLA, KONSTRUKCJE, STRUKTURY_STALE


def teksty_panelu():
    """{klucz widżetu: opis w języku panelu} — pomoc.TEKSTY z tłumaczeniem Qt oraz opisy P12."""
    wynik = {k: tr(v) for k, v in pomoc.TEKSTY.items()}
    wynik.update({k: tlumacz(*v) for k, v in TEKSTY_P12.items()})
    return wynik


def opis_wzoru(kod):
    """Krótki opis wzoru w języku panelu (tłumaczenie Qt albo para PL/EN)."""
    if kod in pomoc.OPISY_WZOROW:
        return tr(pomoc.OPISY_WZOROW[kod])
    if kod in OPISY:
        return tlumacz(*OPISY[kod])
    return ''


# ---------------------------------------------------------------- pole objaśnień

class Przewodnik(C.QObject):
    """Pole „Co robi to ustawienie?”: opis kontrolki pod kursorem lub z fokusem; pełny opis do przeszukania."""

    def __init__(self, rodzic, start):
        super().__init__(rodzic)
        self.rodzic = rodzic
        self.opisy = {}
        self.ramka = Q.QFrame(rodzic)
        self.ramka.setObjectName('SurfaceStudioPomoc')
        v = Q.QVBoxLayout(self.ramka)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(2)
        r = Q.QHBoxLayout()
        v.addLayout(r)
        tytul = Q.QLabel(tlumacz('Co robi to ustawienie?', 'What does this setting do?'))
        tytul.setProperty('studio_role', 'section')
        r.addWidget(tytul, 1)
        self.pelny = Q.QToolButton()
        self.pelny.setText(tlumacz('Pełny opis…', 'Full guide…'))
        self.pelny.clicked.connect(self.pokaz_pelny)
        r.addWidget(self.pelny)
        self.pole = Q.QTextBrowser(self.ramka)
        self.pole.setOpenExternalLinks(False)
        self.pole.setFocusPolicy(C.Qt.FocusPolicy.NoFocus)
        self.pole.setFixedHeight(60)
        self.pole.setAccessibleName('Surface Studio — pomoc / help')
        self.pole.setPlainText(start)
        v.addWidget(self.pole)
        self.podlacz(self.pelny, tlumacz('Otwiera przeszukiwalny opis wszystkich ustawień i wzorów (offline).',
                                         'Opens a searchable description of all settings and patterns (offline).'))

    def ustaw_palete(self, p):
        self.pole.setStyleSheet(f'QTextBrowser {{ background: {p["raised"]}; border: 1px solid {p["line"]}; border-radius: 4px; }}')

    def podlacz(self, w, tekst, nazwa=None):
        """Pole, jego suwak i etykieta przekazują ten sam opis (dymek dostępności i pole objaśnień)."""
        if w is None or not tekst:
            return
        widzety = [w, *w.findChildren(Q.QAbstractButton)]
        suwak = getattr(w, '_precision_suwak', None)
        if suwak is not None:
            widzety.append(suwak)
        etykieta = self.rodzic.etykieta(w) if hasattr(self.rodzic, 'etykieta') else None
        if etykieta is not None:
            widzety.append(etykieta)
        if nazwa is None:
            nazwa = w.accessibleName() or (etykieta.text() if etykieta is not None else '')
            if not nazwa and isinstance(w, Q.QAbstractButton):
                nazwa = w.text()
            if not nazwa and isinstance(w, Q.QGroupBox):
                nazwa = w.title()
        if nazwa:
            self.opisy[nazwa.replace('&', '')] = tekst
        for x in widzety:
            x.setProperty('surface_pomoc', tekst)
            x.setAccessibleDescription(tekst)
            x.installEventFilter(self)

    def eventFilter(self, w, e):
        if e.type() in (C.QEvent.Type.Enter, C.QEvent.Type.FocusIn):
            tekst = w.property('surface_pomoc')
            if tekst and self.pole.isVisible():
                self.pole.setPlainText(tekst)
        return False

    def pokaz(self, tekst):
        self.pole.setPlainText(tekst)

    def pokaz_pelny(self, *_):
        d = Q.QDialog(self.rodzic)
        d.setAttribute(C.Qt.WidgetAttribute.WA_DeleteOnClose)
        d.setWindowTitle(tlumacz('Surface Studio — przewodnik po ustawieniach', 'Surface Studio — settings guide'))
        d.resize(620, 650)
        v = Q.QVBoxLayout(d)
        szukaj = Q.QLineEdit()
        szukaj.setPlaceholderText(tlumacz('Szukaj nazwy lub opisu…', 'Search name or description…'))
        szukaj.setClearButtonEnabled(True)
        v.addWidget(szukaj)
        tekst = Q.QTextBrowser()
        tekst.setOpenExternalLinks(False)
        v.addWidget(tekst, 1)
        wzory_opisy = self._opisy_wzorow()

        def odswiez(*_):
            from .precision_ui import klucz
            slowa = klucz(szukaj.text()).split()
            czesci = []
            for tytul, wpisy in ((tlumacz('Ustawienia', 'Settings'), self.opisy), (tlumacz('Wzory', 'Patterns'), wzory_opisy)):
                pasujace = [f'<h4>{escape(k)}</h4><p>{escape(t)}</p>' for k, t in sorted(wpisy.items(), key=lambda x: klucz(x[0]))
                            if all(s in klucz(k + ' ' + t) for s in slowa)]
                if pasujace:
                    czesci.append(f'<h3>{escape(tytul)}</h3>' + ''.join(pasujace))
            tekst.setHtml(''.join(czesci) or escape(tlumacz('Brak wyników.', 'No results.')))
        szukaj.textChanged.connect(odswiez)
        odswiez()
        zamknij = Q.QPushButton(tlumacz('Zamknij', 'Close'))
        zamknij.clicked.connect(d.close)
        v.addWidget(zamknij)
        d.show()
        return d

    @staticmethod
    def _opisy_wzorow():
        from . import wzory
        wynik = {}
        for grupa, pozycje in wzory.KATALOG.items():
            for kod, nazwa in pozycje:
                opis = opis_wzoru(kod)
                if opis:
                    wynik[f'{tr(nazwa)} — {tr(grupa)}'] = opis
        return wynik


def podlacz_panel(panel):
    """Opisy dla wszystkich kontrolek panelu reliefów (po zbudowaniu panelu)."""
    h = panel.przewodnik
    for klucz, tekst in teksty_panelu().items():
        if klucz.startswith('precision.'):
            w = getattr(panel.precision, klucz.split('.', 1)[1], None)
        else:
            w = panel._widzet(klucz)
        h.podlacz(w, tekst)
    for b in (panel.dodaj_strefe_przycisk, panel.usun_strefe_przycisk, panel.maska_usun_przycisk):
        b.setProperty('surface_dymek', b.toolTip())

    def wybrany(*_):
        kod = panel.kod_wzoru()
        item = panel.lista.currentItem()
        if item is not None and h.pole.isVisible():
            h.pokaz(item.text() + '\n' + (opis_wzoru(kod) or ''))
    panel.lista.currentItemChanged.connect(wybrany)


def podlacz_struktury(h, p):
    """Opisy pól formularza struktur; po zmianie konstrukcji pola powstają od nowa, więc podłączamy ponownie."""
    from .struktury.formularz_struktur import WYMIARY, pola_wzoru, NAZWY
    for r, t in KONSTRUKCJE.items():
        h.opisy[tr(NAZWY[r])] = tlumacz(*t)

    def pola(*_):
        r = p.rodzaj.currentData()
        for schemat, widzety in ((WYMIARY[r], p.ew), (pola_wzoru(r), p.ep)):
            for d in schemat:
                if d.etykieta in POLA:
                    h.podlacz(widzety[d.klucz], tlumacz(*POLA[d.etykieta]), tr(d.etykieta))
        tekst = tlumacz(*KONSTRUKCJE.get(r, ('', '')))
        if tekst:
            h.pokaz(tr(NAZWY[r]) + '\n' + tekst)
    p.rodzaj.currentIndexChanged.connect(pola)
    pola()
    for nazwa, t in STRUKTURY_STALE.items():
        h.podlacz(getattr(p, nazwa, None), tlumacz(*t))
    for e, os in zip(p.faza, 'UV'):
        h.podlacz(e, tlumacz('Przesunięcie początku wzoru w kierunku ' + os + '.', 'Pattern origin offset along ' + os + '.'))
    for i, b in enumerate(p.przyciski):
        h.podlacz(b, tlumacz('Kolor podłoża' if i == 3 else 'Kolor grupy elementów ' + str(i + 1),
                             'Base colour' if i == 3 else 'Element group colour ' + str(i + 1)))
    kon = getattr(p, 'konfiguracja_silnika', None)
    if kon is not None:
        h.podlacz(kon.przycisk, tlumacz('Sprawdź Python i biblioteki 3MF, wskaż interpreter albo skopiuj polecenia i raport. '
                                         'Niczego nie instaluje.',
                                         'Check Python and the 3MF libraries, choose an interpreter, or copy setup commands and the report. '
                                         'Installs nothing.'))
