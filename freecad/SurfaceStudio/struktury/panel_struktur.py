# SPDX-License-Identifier: MIT
"""P11a: osobne okno struktur. Kod Qt do integracji, nie zmienia workbench 1.0.0."""
from pathlib import Path
import os
import shutil
import tempfile
from PySide import QtCore, QtGui, QtWidgets
from .formularz_struktur import WYMIARY, NAZWY, WZORY, PALETA, KOLOR_PODLOZA, ZESPOLY, pola_wzoru, zadanie
from .proces_struktur import ProcesStruktur
from .odczyt_struktur import wstaw_do_dokumentu


if __package__:
    from ..jezyki import tr as _t
else:
    def _t(s): return QtCore.QCoreApplication.translate('SurfaceStudio',s)


class EtykietaStanu(QtWidgets.QLabel):
    """Pusty status nie zabiera miejsca; komunikaty nigdy nie są ukrywane."""
    def setText(self, tekst):
        super().setText(tekst)
        self.setVisible(bool(tekst))


class PanelStruktur(QtWidgets.QDialog):
    def __init__(self, interpreter, dokument, fabryka_siatki, parent=None, wybierz_interpreter=None):
        super().__init__(parent)
        self.interpreter=interpreter; self.dokument=dokument; self.fabryka_siatki=fabryka_siatki
        self.wybierz_interpreter=wybierz_interpreter
        self.proces=None; self.gotowy=None; self.dane=None; self.dane_gotowe=None
        self.setWindowTitle('Surface Studio — '+_t('Structures')); self.resize(600,720)
        layout=QtWidgets.QVBoxLayout(self)
        self.formularz=QtWidgets.QWidget(); layout.addWidget(self.formularz)
        f=QtWidgets.QVBoxLayout(self.formularz)
        self.rodzaj=QtWidgets.QComboBox()
        for k,n in NAZWY.items(): self.rodzaj.addItem(_t(n),k)
        f.addWidget(self.rodzaj)
        self.wymiary=QtWidgets.QGroupBox(_t('Dimensions')); self.fw=QtWidgets.QFormLayout(self.wymiary); f.addWidget(self.wymiary)
        self.wzor=QtWidgets.QGroupBox(_t('Pattern')); self.fp=QtWidgets.QFormLayout(self.wzor); f.addWidget(self.wzor)
        self.profil=QtWidgets.QComboBox()
        for k,n in WZORY.items(): self.profil.addItem(_t(n),k)
        f.addWidget(self.profil)
        self.cale=QtWidgets.QCheckBox(_t('Whole elements only')); f.addWidget(self.cale)
        self.kat=QtWidgets.QDoubleSpinBox(); self.kat.setRange(-180,180); self.kat.setSuffix('°')
        self.ust=QtWidgets.QFormLayout(); self.ust.addRow(_t('Pattern rotation'),self.kat); f.addLayout(self.ust)
        self.faza=[]
        for os in ('U','V'):
            e=QtWidgets.QDoubleSpinBox(); e.setDecimals(3); e.setRange(-1000,1000); e.setSuffix(' mm')
            self.ust.addRow(_t('Pattern phase')+' '+os,e); self.faza.append(e)
        self.limit=QtWidgets.QSpinBox(); self.limit.setRange(1,400000); self.limit.setValue(400000)
        self.ust.addRow(_t('Triangle limit'),self.limit)
        self.maks_skala=QtWidgets.QDoubleSpinBox(); self.maks_skala.setRange(1.,2.); self.maks_skala.setSingleStep(.125); self.maks_skala.setDecimals(3); self.maks_skala.setValue(1.)
        self.ust.addRow(_t('Maximum pattern scale (1 = unchanged)'),self.maks_skala)
        if wybierz_interpreter is not None:
            b=QtWidgets.QPushButton(_t('Change Python interpreter')); f.addWidget(b)
            def zmien_interpreter():
                exe=wybierz_interpreter()
                if exe: self.interpreter=exe; self.info.setText(_t('Interpreter changed.'))
            b.clicked.connect(zmien_interpreter)
        self.kolory=[*PALETA,KOLOR_PODLOZA]; self.przyciski=[]; r=QtWidgets.QHBoxLayout(); f.addLayout(r)
        for i in range(4):
            b=QtWidgets.QPushButton(); b.clicked.connect(lambda checked=False,i=i:self.wybierz_kolor(i)); r.addWidget(b); self.przyciski.append(b)
        self.podglad=QtWidgets.QLabel(_t('Generate to see geometry')); self.podglad.setAlignment(QtCore.Qt.AlignCenter); self.podglad.setMinimumHeight(72); self.podglad.setMaximumHeight(96); layout.addWidget(self.podglad)
        self.info=EtykietaStanu(); self.info.setWordWrap(True); self.info.hide(); layout.addWidget(self.info)
        self.pasek=QtWidgets.QProgressBar(); self.pasek.hide(); layout.addWidget(self.pasek)
        r=QtWidgets.QHBoxLayout(); layout.addLayout(r)
        self.generuj=QtWidgets.QPushButton(_t('Generate')); self.anuluj=QtWidgets.QPushButton(_t('Cancel'))
        self.wstaw=QtWidgets.QPushButton(_t('Insert into document')); self.eksport=QtWidgets.QPushButton(_t('Export 3MF'))
        for b in (self.generuj,self.anuluj,self.wstaw,self.eksport): r.addWidget(b)
        self.generuj.setDefault(True); self.generuj.clicked.connect(self.uruchom); self.anuluj.clicked.connect(self.przerwij)
        self.wstaw.clicked.connect(self.wstaw_wynik); self.eksport.clicked.connect(self.zapisz_wynik)
        self.timer=QtCore.QTimer(self); self.timer.setInterval(150); self.timer.timeout.connect(self.odswiez)
        self.rodzaj.currentIndexChanged.connect(self.zmien_rodzaj)
        for sygnal in (self.profil.currentIndexChanged,self.kat.valueChanged,self.cale.toggled,
                       self.limit.valueChanged,self.maks_skala.valueChanged,*(p.valueChanged for p in self.faza)):
            sygnal.connect(self.odblokuj)
        self.zmien_rodzaj(); self.odblokuj()
        # STUDIO Precision 0.3.0 — integracja
        from ..precision_ui import struktury, PreferencjeQt
        struktury(self, PreferencjeQt("PrecisionStruktury"), zadanie)

    def pola(self,layout,pola):
        while layout.rowCount(): layout.removeRow(0)
        wynik={}
        for p in pola:
            e=QtWidgets.QDoubleSpinBox(); e.setDecimals(3); e.setRange(p.minimum,p.maksimum); e.setValue(p.domyslne)
            e.setSingleStep(1 if p.jednostka=='count' else .1)
            if p.jednostka=='count': e.setDecimals(0)
            e.setSuffix('°' if p.jednostka=='deg' else '' if p.jednostka=='count' else ' mm'); layout.addRow(_t(p.etykieta),e); wynik[p.klucz]=e
        return wynik

    def zmien_rodzaj(self,*_):
        r=self.rodzaj.currentData(); self.ew=self.pola(self.fw,WYMIARY[r]); self.ep=self.pola(self.fp,pola_wzoru(r))
        plaska=r in ('plytka','prostopadloscian')
        for w in (self.profil,self.cale,self.kat,self.maks_skala,*self.faza): w.setEnabled(plaska)
        self.przyciski[3].setVisible(r in ZESPOLY)
        self.odswiez_kolory()
        for pole in (*self.ew.values(),*self.ep.values()): pole.valueChanged.connect(self.odblokuj)
        self.odblokuj()

    def odswiez_kolory(self):
        for b,k in zip(self.przyciski,self.kolory):
            b.setText(k); b.setIcon(self.probka(k))

    @staticmethod
    def probka(k):
        p=QtGui.QPixmap(20,20); p.fill(QtGui.QColor(k)); return QtGui.QIcon(p)

    def wybierz_kolor(self,i):
        k=QtWidgets.QColorDialog.getColor(QtGui.QColor(self.kolory[i]),self)
        if k.isValid(): self.kolory[i]=k.name(); self.odswiez_kolory(); self.odblokuj()

    def aktualne_zadanie(self):
        """Jedno źródło parametrów dla generacji i kontroli aktualności widoku."""
        r=self.rodzaj.currentData(); plaska=r in ('plytka','prostopadloscian')
        dane=zadanie(r,{k:w.value() for k,w in self.ew.items()},{k:w.value() for k,w in self.ep.items()},
                     profil=self.profil.currentData() if plaska else 'y',paleta=self.kolory if r in ZESPOLY else self.kolory[:3],
                     kat=self.kat.value() if plaska else 0.,cale=self.cale.isChecked() if plaska else False,
                     faza=tuple(e.value() for e in self.faza) if plaska else (0.,0.),limit=self.limit.value(),maks_skala=self.maks_skala.value() if plaska else 1.)
        return self.przygotuj_zadanie(dane)

    def zgodny_wynik(self):
        if self.proces is not None or self.gotowy is None or self.dane_gotowe is None:
            return False
        try: return self.aktualne_zadanie()==self.dane_gotowe
        except (ValueError,TypeError,KeyError): return False

    def wymagaj_aktualnego(self):
        if not self.zgodny_wynik():
            raise ValueError(_t('Settings changed. Generate again before insert or export.'))

    def odblokuj(self,*_):
        sprawdzam=getattr(getattr(self,'konfiguracja_silnika',None),'sprawdzam',False)
        wolny=self.proces is None and not sprawdzam
        self.pasek.setVisible(self.proces is not None)
        self.formularz.setEnabled(wolny); self.generuj.setEnabled(wolny); self.anuluj.setEnabled(not wolny)
        aktualny=self.zgodny_wynik()
        try: dokument=self.dokument() is not None
        except Exception: dokument=False
        self.wstaw.setEnabled(aktualny and dokument); self.eksport.setEnabled(aktualny)

    def przygotuj_zadanie(self,dane):
        return dane

    def sprawdz_kontekst(self):
        """Adapter CAD sprawdza źródło przed operacją, nie w cyklicznym odczycie pól."""

    def uruchom(self):
        if self.proces is not None: return
        try:
            self.sprawdz_kontekst()
            kon=getattr(self,'konfiguracja_silnika',None)
            if kon is not None:
                if kon.sprawdzam: return
                if not kon.gotowy():
                    kon.szukaj(generacja=True)
                    return
            elif not self.interpreter or not Path(self.interpreter).is_file():
                raise ValueError('Nie wskazano sprawnego interpretera Pythona.')
            self.dane=self.aktualne_zadanie()
            self.proces=ProcesStruktur(self.interpreter,Path(__file__).with_name('uruchom_struktury.py'),self.dane)
            self.pasek.setValue(0); self.info.setText(_t('Generating geometry…')); self.odblokuj(); self.timer.start()
        except Exception as e: self.info.setText(str(e))

    def odswiez(self):
        try:
            stan,r=self.proces.stan()
            if stan=='praca': self.pasek.setValue(r); return
            if stan=='gotowy':
                if self.gotowy is not None: self.gotowy.zamknij()
                self.gotowy,self.proces=self.proces,None; self.dane_gotowe=self.dane
                obraz=QtGui.QPixmap(str(self.gotowy.wynik.with_suffix('.png'))) if r.get('podglad') else QtGui.QPixmap()
                if obraz.isNull():
                    self.podglad.setMinimumHeight(72)
                    self.podglad.setMaximumHeight(96)
                    self.podglad.setText(_t('Preview unavailable. Geometry is ready.'))
                else:
                    self.podglad.setMaximumHeight(250)
                    self.podglad.setMinimumHeight(190)
                    self.podglad.setPixmap(obraz.scaled(540,230,QtCore.Qt.KeepAspectRatio,QtCore.Qt.SmoothTransformation))
                self.pasek.setValue(100); tekst=_t('Result: {0} parts, {1} triangles.').format(r['elementy'],r['trojkaty'])
                if 'dopasowanie_limitu' in r:
                    d=r['dopasowanie_limitu']; tekst+=' '+_t('Actual pitch: {0:.3f} mm (scale {1:.3f}).').format(d['wzor_uzyty']['podzialka'],d['skala'])
                if 'pomiar_odstepu' in r:
                    o=r['pomiar_odstepu']
                    if o['spelniony']: tekst+=' '+_t('Clearance at least {0:.3f} mm (within numerical tolerance).').format(o['prog_mm'])
                    else: tekst+=' '+_t('Clearance: {0:.3f} mm (target {1:.3f} mm). Clearance reduced after bending.').format(o['minimum_do_progu_mm'],o['prog_mm'])
                if 'kompensacja_luzu' in r:
                    o=r['kompensacja_luzu']; tekst+=' '+_t('Actual flat clearance: {0:.3f} mm; attempts: {1}.').format(o['luz_rozwiniecia_mm'],len(o['proby']))
                self.info.setText(tekst)
            else: self.zakoncz(_t('Calculation stopped.') if stan!='blad' else str(r)); return
        except Exception as e: self.zakoncz(str(e)); return
        self.timer.stop(); self.odblokuj()

    def zakoncz(self,tekst):
        self.timer.stop()
        if self.proces is not None: self.proces.zamknij(); self.proces=None
        self.info.setText(tekst); self.odblokuj()

    def przerwij(self):
        kon=getattr(self,'konfiguracja_silnika',None)
        if kon is not None and kon.sprawdzam: kon.anuluj()
        self.zakoncz(_t('Calculation cancelled. Previous result retained.'))

    def wstaw_wynik(self):
        try:
            self.wymagaj_aktualnego(); self.sprawdz_kontekst()
            doc=self.dokument()
            if doc is None: raise ValueError(_t('No active document.'))
            cz,_=self.gotowy.odbierz(); wstaw_do_dokumentu(doc,cz,self.dane_gotowe,self.fabryka_siatki)
            self.info.setText(_t('Result inserted into document.'))
        except Exception as e: self.info.setText(str(e))

    def zapisz_wynik(self):
        try: self.wymagaj_aktualnego()
        except ValueError as e: self.info.setText(str(e)); return
        n,_=QtWidgets.QFileDialog.getSaveFileName(self,_t('Export 3MF'),'SurfaceStudio.3mf','3MF (*.3mf)')
        if not n: return
        cel=Path(n)
        if cel.suffix.lower()!='.3mf': cel=cel.with_suffix('.3mf')
        try:
            with tempfile.TemporaryDirectory(dir=cel.parent) as tmp:
                p=Path(tmp)/'model.3mf'; shutil.copyfile(self.gotowy.wynik,p); os.replace(p,cel)
            self.info.setText(_t('3MF exported.'))
        except Exception as e: self.info.setText(str(e))

    def done(self,r):
        if hasattr(self,'konfiguracja_silnika'): self.konfiguracja_silnika.anuluj()
        self.timer.stop()
        for p in (self.proces,self.gotowy):
            if p is not None: p.zamknij()
        self.proces=self.gotowy=None
        super().done(r)
