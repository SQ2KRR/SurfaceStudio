# SPDX-License-Identifier: MIT
"""STUDIO Precision 0.2 — nakładka na istniejące panele, bez logiki CAD."""
import json
import unicodedata
try:
    from PySide import QtCore as C, QtGui as G, QtWidgets as Q, QtSvg
except ImportError:
    try:
        from PySide6 import QtCore as C, QtGui as G, QtWidgets as Q, QtSvg
    except ImportError:
        from PySide2 import QtCore as C, QtGui as G, QtWidgets as Q, QtSvg

from . import kaliber as K

DANE = K.TOKENY
WERSJA = '2.0.0'


def tlumacz(pl, en):
    from .jezyki import kod_jezyka, translate
    if kod_jezyka().replace('_','-').split('-')[0] == 'pl':
        return pl
    return translate('SurfaceStudio', en)


class PreferencjeQt:
    def __init__(self, nazwa): self.dane=C.QSettings('SurfaceStudio',nazwa)
    def GetString(self,k,d): return str(self.dane.value(k,d))
    def SetString(self,k,v): self.dane.setValue(k,v)
    def GetInt(self,k,d):
        try: return int(self.dane.value(k,d))
        except (ValueError,TypeError): return d
    def SetInt(self,k,v): self.dane.setValue(k,v)



def klucz(tekst):
    return ''.join(c for c in unicodedata.normalize('NFKD', tekst.casefold().replace('ł', 'l')) if not unicodedata.combining(c))


def ikona(nazwa, kolor, rozmiar=28):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{kolor}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">'
           f'<path d="{DANE["icons"][nazwa]}"/></svg>')
    r = QtSvg.QSvgRenderer(C.QByteArray(svg.encode('utf-8')))
    obraz = G.QPixmap(2*rozmiar, 2*rozmiar)
    obraz.setDevicePixelRatio(2.0)
    obraz.fill(C.Qt.transparent)
    p = G.QPainter(obraz)
    try:
        r.render(p)
    finally:
        p.end()
    return G.QIcon(obraz)


def paleta(motyw):
    return K.paleta(motyw, 'surface')


def styl(p, gestosc):
    """Wspólny arkusz Kaliber, ograniczony do drzewa panelu z `studio_root=true`."""
    return K.arkusz(p.get('nazwa', 'system'), gestosc, 'surface')


class Precision:
    def __init__(self, panel, uklad, pref, modul, podtytul, glowny, status):
        self.panel, self.uklad, self.pref, self.modul = panel, uklad, pref, modul
        self.glowny = glowny
        self.glowny.setProperty('studio_role', 'primary')
        # Tylko poprzedni, lokalny zielony styl głównego przycisku Surface.
        if glowny.objectName() == 'SurfaceStudioGlowny':
            glowny.setStyleSheet('')
        status.setProperty('studio_role', 'status')
        self.ramka = Q.QFrame()
        self.ramka.setProperty('studio_role', 'header')
        w = Q.QHBoxLayout(self.ramka); w.setContentsMargins(10, 8, 6, 8); w.setSpacing(10)
        self.znak = Q.QLabel(); w.addWidget(self.znak)
        tekst = Q.QVBoxLayout(); tekst.setSpacing(0); w.addLayout(tekst, 1)
        nazwa = Q.QLabel(('Surface' if modul == 'surface' else 'TechDraw') + ' Studio')
        nazwa.setProperty('studio_role', 'title'); tekst.addWidget(nazwa)
        opis = Q.QLabel(podtytul); opis.setWordWrap(True); opis.setProperty('studio_role', 'muted'); tekst.addWidget(opis)
        # Motyw i gęstość: listy zostają (inne części panelu słuchają ich sygnałów),
        # ale wybiera się je z menu przycisku ◐ — jak w TechDraw Studio, bez dwóch list w nagłówku.
        self.motyw = Q.QComboBox(self.ramka); self.gestosc = Q.QComboBox(self.ramka)
        self.motyw.hide(); self.gestosc.hide()
        for kod, pl, en in [('system','Jak FreeCAD','Like FreeCAD'),('light','Jasny','Light'),('dark','Ciemny','Dark'),('contrast','Wysoki kontrast','High contrast')]:
            self.motyw.addItem(tlumacz(pl,en),kod)
        for kod,pl,en in [('standard','Standardowy','Standard'),('compact','Zwarty','Compact')]:
            self.gestosc.addItem(tlumacz(pl,en),kod)
        self.motyw.setCurrentIndex(max(0,self.motyw.findData(pref.GetString('PrecisionMotyw','system'))))
        self.gestosc.setCurrentIndex(max(0,self.gestosc.findData(pref.GetString('PrecisionGestosc','standard'))))
        self.przycisk_motywu = Q.QToolButton(); self.przycisk_motywu.setProperty('studio_role', 'ikona')
        opis_motywu = tlumacz('Motyw panelu: jak FreeCAD, jasny, ciemny, wysoki kontrast; układ zwarty', 'Panel theme: like FreeCAD, light, dark, high contrast; compact layout')
        self.przycisk_motywu.setToolTip(opis_motywu); self.przycisk_motywu.setAccessibleName(opis_motywu)
        self.przycisk_motywu.setPopupMode(Q.QToolButton.InstantPopup); self.przycisk_motywu.setIconSize(C.QSize(16, 16))
        self.przycisk_motywu.setMenu(self._menu_motywu()); w.addWidget(self.przycisk_motywu, 0, C.Qt.AlignTop)
        zewn = panel.layout()
        if isinstance(zewn, Q.QBoxLayout) and zewn is not uklad:
            zewn.insertWidget(0, self.ramka)   # nagłówek nad przewijaniem, jak w TechDraw Studio
        else:
            uklad.insertWidget(0, self.ramka)
        panel.setProperty('studio_root', 'true')
        self.znak_stanu = K.ZnakStanu(status)
        self.motyw.currentIndexChanged.connect(self.odswiez)
        self.gestosc.currentIndexChanged.connect(self.odswiez)
        self.odswiez()

    def _menu_motywu(self):
        menu = Q.QMenu(self.ramka); grupa = Q.QActionGroup(menu) if hasattr(Q, 'QActionGroup') else G.QActionGroup(menu)
        for i in range(self.motyw.count()):
            a = menu.addAction(self.motyw.itemText(i)); a.setCheckable(True); grupa.addAction(a)
            a.setChecked(i == self.motyw.currentIndex()); a.triggered.connect(lambda _=False, i=i: self.motyw.setCurrentIndex(i))
        menu.addSeparator()
        zwarty = menu.addAction(tlumacz('Zwarty układ', 'Compact layout')); zwarty.setCheckable(True)
        zwarty.setChecked(self.gestosc.currentData() == 'compact')
        zwarty.toggled.connect(lambda v: self.gestosc.setCurrentIndex(self.gestosc.findData('compact' if v else 'standard')))
        return menu

    def odswiez(self,*_):
        motyw,gestosc = self.motyw.currentData(),self.gestosc.currentData()
        p = paleta(motyw)
        self.pref.SetString('PrecisionMotyw',motyw); self.pref.SetString('PrecisionGestosc',gestosc)
        k = G.QPalette(self.panel.palette())
        for rola,token in [('Window','panel'),('WindowText','ink'),('Base','base'),('AlternateBase','raised'),('Text','ink'),('Button','raised'),('ButtonText','ink'),('Highlight','primary'),('HighlightedText','on'),('ToolTipBase','raised'),('ToolTipText','ink')]:
            k.setColor(getattr(G.QPalette,rola),G.QColor(p[token]))
        self.qss = styl(p, gestosc)
        self.panel.setPalette(k); self.panel.setStyleSheet(self.qss)
        self.uklad.setSpacing(6 if gestosc == 'compact' else 10)
        self.uklad.setContentsMargins(*( (6,6,6,6) if gestosc == 'compact' else (10,10,10,10) ))
        self.znak.setPixmap(K.znak_dodatku('tech' if self.modul == 'tech' else 'surface', 28, motyw))
        self.przycisk_motywu.setIcon(K.ikona_interfejsu('motyw', p['muted']))
        self.glowny.setIcon(ikona('check',p['on'],20))
        if hasattr(self.panel,'ostrzezenia'):
            self.panel.ostrzezenia.setStyleSheet('color: '+p['warn'])


class SynchronizacjaSuwaka(C.QObject):
    """Zachowuje natywne pole jako jedyne źródło wartości i zakresu."""
    def __init__(self, pole, suwak, kroki):
        super().__init__(suwak)
        self.pole, self.suwak, self.kroki = pole, suwak, kroki
        pole.installEventFilter(self)
        suwak.installEventFilter(self)
        pole.valueChanged.connect(self.odczytaj)
        suwak.valueChanged.connect(self.zapisz)
        self.odczytaj()

    def odczytaj(self, *_):
        p, s = self.pole, self.suwak
        a, b = p.minimum(), p.maximum()
        n = max(1, min(self.kroki, int(b-a))) if isinstance(p,Q.QSpinBox) else self.kroki
        poprzednie = s.blockSignals(True)
        try:
            s.setRange(0,n)
            s.setValue(round((p.value()-a)/(b-a)*n) if b>a else 0)
        finally:
            s.blockSignals(poprzednie)
        s.setEnabled(p.isEnabled() and b>a)
        s.setVisible(not p.isHidden())

    def zapisz(self, wartosc):
        p,s = self.pole,self.suwak
        if p.isEnabled() and p.maximum()>p.minimum() and s.maximum()>0:
            v=p.minimum()+(p.maximum()-p.minimum())*wartosc/s.maximum()
            p.setValue(round(v) if isinstance(p,Q.QSpinBox) else v)
        self.odczytaj()

    def eventFilter(self, obiekt, zdarzenie):
        if obiekt is self.pole and zdarzenie.type() in (C.QEvent.EnabledChange,C.QEvent.Show,C.QEvent.Hide):
            self.odczytaj()
        elif obiekt is self.suwak and zdarzenie.type() in (C.QEvent.MouseButtonPress,C.QEvent.KeyPress,C.QEvent.Wheel):
            self.odczytaj()
        return False


def suwak_pola(formularz, pole, nazwa, kroki=1000):
    """Suwak nie zmienia wpisu w polu; przeciąganie zatwierdzane przy zwolnieniu."""
    r,_=formularz.getWidgetPosition(pole)
    if r<0 or pole.minimum()>=pole.maximum() or kroki<1: return None
    if getattr(pole,'_precision_suwak',None) is not None: return pole._precision_suwak
    suwak=K.SuwakSkali(C.Qt.Horizontal); suwak.setTracking(False)
    suwak.setAccessibleName(nazwa); suwak.setToolTip(nazwa)
    formularz.insertRow(r+1,suwak)
    pole._precision_suwak=suwak
    suwak._precision_sync=SynchronizacjaSuwaka(pole,suwak,kroki)
    return suwak

def odczytaj_id(pref, nazwa):
    try: dane=json.loads(pref.GetString(nazwa,'[]'))
    except (ValueError,TypeError): return []
    if not isinstance(dane,list): return []
    return list(dict.fromkeys(x for x in dane if isinstance(x,str) and x))[:30]


def wpisz_id(pref,nazwa,dane):
    pref.SetString(nazwa,json.dumps(list(dict.fromkeys(dane))[:30],ensure_ascii=False))


def pasujace_polecenia(grupy,dostepne,tekst,tryb,ulubione,ostatnie):
    obecne=set(dostepne); szukane=klucz(tekst).split(); wynik={}
    for grupa,pozycje in grupy:
        for ident,nazwa in pozycje:
            if ident in obecne and all(s in klucz(grupa+' '+nazwa+' '+ident) for s in szukane):
                wynik.setdefault(ident,nazwa)
    kolejnosc=ulubione if tryb=='fav' else ostatnie if tryb=='recent' else wynik
    return [(i,wynik[i]) for i in kolejnosc if i in wynik]

def techniczny(panel, pref, grupy, dostepne):
    if hasattr(panel,'precision'): return
    layout=panel.uklad
    # Zapamiętaj istniejące grupy przed dodaniem nagłówka. Nie twórz ponownie kontrolek CAD.
    strony={0:[],1:[],2:[],3:[]}
    for i in range(layout.count()):
        w=layout.itemAt(i).widget()
        if isinstance(w,Q.QGroupBox):
            t=w.title()
            nr=2 if t.startswith('1.') or t.startswith('Wygląd') else 1 if t in ('Wymiarowanie','Gwinty i osie') else 3 if t in ('Dane wykonawcze i kontrola','Eksport') else 0
            strony[nr].append(w)
        elif w is panel.opis_stylu: strony[2].append(w)
        elif w is panel.podglad_ukladu or (isinstance(w,Q.QLabel) and w.text()=='Podgląd rozmieszczenia'):
            strony[0].append(w)
    panel.precision=Precision(panel,layout,pref,'tech','Dokumentacja • rzuty • wymiary',panel.glowny,panel.status)
    # Wyszukiwanie i ulubione: identyfikatory poleceń, nie tekst etykiet.
    szukaj=Q.QLineEdit(); szukaj.setPlaceholderText('Szukaj polecenia…'); szukaj.setAccessibleName('Szukaj polecenia')
    lista=Q.QComboBox(); lista.setAccessibleName('Wyniki wyszukiwania poleceń')
    tryb=Q.QComboBox()
    for kod,nazwa in [('all','Wszystkie'),('fav','Ulubione'),('recent','Ostatnio uruchamiane')]: tryb.addItem(nazwa,kod)
    gwiazda=Q.QToolButton(); gwiazda.setCheckable(True); gwiazda.setText('★'); gwiazda.setAccessibleName('Dodaj lub usuń z ulubionych')
    wykonaj=Q.QPushButton('Uruchom'); w=Q.QHBoxLayout(); w.addWidget(lista,1); w.addWidget(gwiazda); w.addWidget(wykonaj)
    layout.insertWidget(1,szukaj); layout.insertWidget(2,tryb); layout.insertLayout(3,w)
    ulubione=odczytaj_id(pref,'PrecisionUlubione'); ostatnie=odczytaj_id(pref,'PrecisionOstatnie')
    def stan(*_):
        ident=lista.currentData(); aktywny=bool(ident and ident in set(dostepne()))
        wykonaj.setEnabled(aktywny); gwiazda.setEnabled(aktywny)
        gwiazda.setChecked(aktywny and ident in ulubione)
    def filtr(*_):
        ident=lista.currentData(); poprzednie=lista.blockSignals(True)
        try:
            lista.clear()
            for i,n in pasujace_polecenia(grupy,dostepne(),szukaj.text(),tryb.currentData(),ulubione,ostatnie): lista.addItem(n,i)
            if lista.findData(ident)>=0: lista.setCurrentIndex(lista.findData(ident))
        finally: lista.blockSignals(poprzednie)
        stan()
    def ulubione_zmien(*_):
        ident=lista.currentData()
        if ident not in set(dostepne()): filtr(); return
        if ident in ulubione: ulubione.remove(ident)
        else: ulubione.insert(0,ident); del ulubione[30:]
        wpisz_id(pref,'PrecisionUlubione',ulubione); filtr()
    def uruchom(*_):
        ident=lista.currentData()
        if not ident or ident not in set(dostepne()): filtr(); return
        panel.polecenie(ident)
        ostatnie[:]=[ident]+[i for i in ostatnie if i!=ident][:29]
        wpisz_id(pref,'PrecisionOstatnie',ostatnie); filtr()
    szukaj.textChanged.connect(filtr); tryb.currentIndexChanged.connect(filtr)
    lista.currentIndexChanged.connect(stan); gwiazda.clicked.connect(ulubione_zmien)
    wykonaj.clicked.connect(uruchom); szukaj.returnPressed.connect(lista.setFocus); filtr()
    zakladki=Q.QTabBar(); zakladki.setUsesScrollButtons(True); zakladki.setExpanding(False)
    for n in ('Arkusz','Wymiary','Wygląd','Kontrola'): zakladki.addTab(n)
    layout.insertWidget(4,zakladki)
    def wybierz(i):
        for nr,widety in strony.items():
            for w in widety: w.setVisible(nr==i)
        pref.SetInt('PrecisionKarta',i)
    zakladki.currentChanged.connect(wybierz)
    i=max(0,min(3,pref.GetInt('PrecisionKarta',0))); zakladki.setCurrentIndex(i); wybierz(i)
    panel.precision.zakladki=zakladki; panel.precision.szukaj=szukaj; panel.precision.lista=lista; panel.precision.tryb_polecen=tryb; panel.precision.ulubione=gwiazda
    for nazwa in ('rezerwa','odstep','ciecie'):
        pole=getattr(panel,nazwa,None)
        if pole is not None:
            for formularz in panel.findChildren(Q.QFormLayout):
                if formularz.getWidgetPosition(pole)[0]>=0:
                    etykieta=formularz.labelForField(pole)
                    suwak_pola(formularz,pole,etykieta.text() if etykieta is not None else nazwa); break


def struktury(panel,pref,zadanie):
    if hasattr(panel,'precision'): return
    layout=panel.layout(); i=layout.indexOf(panel.formularz)
    layout.removeWidget(panel.formularz); scroll=Q.QScrollArea(); scroll.setWidgetResizable(True); scroll.setWidget(panel.formularz); layout.insertWidget(i,scroll,1)
    panel.precision=Precision(panel,layout,pref,'surface',tlumacz('Struktury przestrzenne • 3MF','Spatial structures • 3MF'),panel.generuj,panel.info)
    def suwaki(*_):
        for kl,pole in panel.ep.items():
            if kl in ('podzialka','szerokosc','luz','grubosc'):
                etykieta=panel.fp.labelForField(pole)
                suwak_pola(panel.fp,pole,etykieta.text() if etykieta is not None else kl)
    # Ostrzegaj przed wstawieniem/eksportem poprzedniej geometrii po edycji parametrów.
    zgodnosc=Q.QLabel(); zgodnosc.setWordWrap(True); zgodnosc.setTextFormat(C.Qt.PlainText)
    layout.insertWidget(layout.indexOf(panel.info),zgodnosc)
    def sprawdz(*_):
        wolny=panel.proces is None
        if panel.gotowy is None:
            zgodnosc.setText(tlumacz('Nie wygenerowano jeszcze wyniku.','No generated result yet.'))
            panel.wstaw.setEnabled(False); panel.eksport.setEnabled(False); return
        try:
            aktualne=panel.aktualne_zadanie()
            zgodny=aktualne==panel.dane_gotowe
        except (ValueError,TypeError,KeyError): zgodny=False
        try: dokument=panel.dokument() is not None
        except Exception: dokument=False
        panel.wstaw.setEnabled(wolny and zgodny and dokument)
        panel.eksport.setEnabled(wolny and zgodny)
        if not zgodny:
            komunikat=tlumacz('Parametry zmieniono. Wygeneruj ponownie, aby wstawić lub wyeksportować.','Settings changed. Generate again before insert or export.')
        elif not dokument:
            komunikat=tlumacz('Wynik aktualny. Dokument zamknięty; dostępny jest tylko eksport.','Result is current. Document closed; only export is available.')
        else:
            komunikat=tlumacz('Wynik odpowiada ustawieniom.','Result matches settings.')
        zgodnosc.setText(komunikat)
    def odtworz(*_):
        suwaki()
        for pole in (*panel.ew.values(),*panel.ep.values()): pole.valueChanged.connect(sprawdz)
        sprawdz()
    odtworz(); panel.rodzaj.currentIndexChanged.connect(odtworz)
    for sygnal in (panel.profil.currentIndexChanged,panel.kat.valueChanged,panel.cale.toggled,panel.limit.valueChanged,panel.maks_skala.valueChanged,
                  *(p.valueChanged for p in panel.faza),*(b.clicked for b in panel.przyciski),
                  panel.generuj.clicked,panel.anuluj.clicked,panel.timer.timeout): sygnal.connect(sprawdz)
    panel.precision.zgodnosc=zgodnosc
    # Kontrola zamknięcia dokumentu również wtedy, gdy proces nie pracuje.
    zegar=C.QTimer(panel); zegar.setInterval(350)
    zegar.timeout.connect(lambda: sprawdz() if panel.isVisible() else None); zegar.start()
    panel.precision.zegar_zgodnosci=zegar
    # Dwa rzędy zamiast czterech przycisków w jednym; oryginalny stan enabled pozostaje.
    akcje=next(layout.itemAt(i).layout() for i in range(layout.count()) if layout.itemAt(i).layout() is not None and layout.itemAt(i).layout().indexOf(panel.generuj)>=0)
    w=Q.QHBoxLayout()
    for b in (panel.wstaw,panel.eksport): akcje.removeWidget(b); w.addWidget(b)
    layout.addLayout(w)
