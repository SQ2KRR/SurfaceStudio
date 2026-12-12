# SPDX-License-Identifier: MIT
"""Sprawdzenie silnika na żądanie, bez blokowania GUI i bez instalacji."""
import json
import os
import shlex
from pathlib import Path
from PySide import QtCore as C, QtWidgets as Q
from ..precision_ui import tlumacz
from .silnik_p11l import kandydaci, odczytaj_probe, polecenia_windows
from .proces_struktur import srodowisko_procesu


class KonfiguracjaSilnika(C.QObject):
    def __init__(self,panel,pref,katalog_cad):
        super().__init__(panel)
        self.panel=panel; self.pref=pref; self.katalog_cad=katalog_cad
        self.proba=None; self.sprawdzam=False; self.sprawdzony=''; self.kolejka=[]; self.raport=[]; self.generacja=False
        self.timer=C.QTimer(self); self.timer.setSingleShot(True); self.timer.setInterval(15000); self.timer.timeout.connect(self.limit)
        self.przycisk=Q.QPushButton(tlumacz('Python — konfiguracja i diagnostyka','Python — setup and diagnostics'))
        menu=Q.QMenu(self.przycisk); self.przycisk.setMenu(menu)
        menu.addAction(tlumacz('Sprawdź automatycznie','Detect and check')).triggered.connect(lambda:self.szukaj())
        menu.addAction(tlumacz('Wskaż Python ręcznie…','Choose Python manually…')).triggered.connect(self.wskaz)
        menu.addAction(tlumacz('Skopiuj polecenia przygotowania','Copy setup commands')).triggered.connect(self.instrukcja)
        menu.addAction(tlumacz('Skopiuj raport diagnostyczny','Copy diagnostic report')).triggered.connect(self.kopiuj)
        panel.layout().insertWidget(panel.layout().indexOf(panel.info),self.przycisk)

    def gotowy(self):
        return bool(self.sprawdzony and self.sprawdzony==self.panel.interpreter and Path(self.sprawdzony).is_file())

    def szukaj(self,generacja=False):
        if self.sprawdzam or self.panel.proces is not None: return
        self.rozpocznij(kandydaci(self.panel.interpreter,self.katalog_cad),generacja)

    def wskaz(self,*_):
        if self.sprawdzam or self.panel.proces is not None: return
        p,_=Q.QFileDialog.getOpenFileName(self.panel,tlumacz('Wskaż plik Python','Choose Python executable'),self.panel.interpreter or str(Path.home()),'Python (python.exe python python3 python3.*)')
        if p: self.rozpocznij([p],False)

    def rozpocznij(self,kolejka,generacja):
        self.kolejka=list(kolejka); self.raport=[]; self.sprawdzony=''; self.sprawdzam=True; self.generacja=generacja
        self.przycisk.setEnabled(False); self.panel.odblokuj(); self.nastepny()

    def nastepny(self):
        if not self.kolejka:
            self.sprawdzam=False; self.generacja=False; self.przycisk.setEnabled(True); self.panel.odblokuj()
            if self.raport:
                # Pierwszy kandydat to zapisane lub dedykowane środowisko. Pełny raport obejmuje wszystkie.
                opis=self.raport[0]['opis']
                tekst=tlumacz('Python znaleziony, ale silnik niegotowy: ','Python found, but engine is not ready: ')+opis[:400]
            else: tekst=tlumacz('Nie znaleziono pliku Python.','No Python executable found.')
            self.panel.info.setText(tekst+'\n'+tlumacz('Użyj przycisku Python, aby skopiować raport lub polecenia przygotowania.','Use the Python button to copy the report or setup commands.'))
            return
        self.sprawdzany=self.kolejka.pop(0); p=C.QProcess(self); self.proba=p
        s=C.QProcessEnvironment()
        for k,v in srodowisko_procesu().items(): s.insert(k,v)
        p.setProcessEnvironment(s)
        p.finished.connect(lambda kod,stan,proces=p:self.koniec(proces,kod))
        p.errorOccurred.connect(lambda blad,proces=p:self.blad(proces,blad))
        self.panel.info.setText(tlumacz('Sprawdzam Python, biblioteki i zapis 3MF…','Checking Python, libraries and 3MF…')+'\n'+self.sprawdzany)
        self.timer.start(); p.start(self.sprawdzany,[str(Path(__file__).with_name('uruchom_struktury.py')),'--diagnostyka'])

    def koniec(self,p,kod):
        if p is not self.proba: return
        self.timer.stop(); self.proba=None
        wyjscie=bytes(p.readAllStandardOutput()).decode('utf-8','replace'); blad=bytes(p.readAllStandardError()).decode('utf-8','replace')
        if kod==-1 and not blad: blad=p.errorString()
        p.deleteLater(); ok,opis,d=odczytaj_probe(kod,wyjscie,blad)
        self.raport.append({'python':self.sprawdzany,'kod':kod,'opis':opis,'diagnostyka':d})
        if not ok: self.nastepny(); return
        self.sprawdzony=self.sprawdzany; self.panel.interpreter=self.sprawdzony; self.pref.SetString('StructuresPython',self.sprawdzony)
        self.kolejka.clear(); self.sprawdzam=False; self.przycisk.setEnabled(True); self.panel.odblokuj()
        self.panel.info.setText(tlumacz('Silnik gotowy: ','Engine ready: ')+opis)
        generacja,self.generacja=self.generacja,False
        if generacja: self.panel.uruchom()

    def blad(self,p,blad):
        if p is self.proba and blad==C.QProcess.FailedToStart: self.koniec(p,-1)

    def limit(self):
        if self.proba is not None: self.proba.kill()

    def anuluj(self):
        self.kolejka.clear(); self.timer.stop(); p,self.proba=self.proba,None; self.sprawdzam=False; self.generacja=False
        if p is not None: p.kill(); p.deleteLater()
        self.przycisk.setEnabled(True)

    def kopiuj(self,*_):
        Q.QApplication.clipboard().setText(json.dumps({'proby':self.raport,'wybrany':self.panel.interpreter},ensure_ascii=False,indent=2))
        self.panel.info.setText(tlumacz('Raport skopiowano do schowka.','Report copied to clipboard.'))

    def instrukcja(self,*_):
        plik=Path(__file__).with_name('requirements.txt')
        if os.name=='nt': polecenia=polecenia_windows(plik)
        else: polecenia='python3 -m venv "$HOME/SurfaceStudio-venv"\n"$HOME/SurfaceStudio-venv/bin/python" -m pip install -r '+shlex.quote(str(plik))
        Q.QApplication.clipboard().setText(polecenia)
        self.panel.info.setText(tlumacz('Polecenia skopiowano. Wklej je do PowerShell lub terminala (zalecany Python 3.13). Pobranie bibliotek wymaga Internetu. Potem kliknij Generuj.','Commands copied. Paste into PowerShell or a terminal (Python 3.13 recommended). Downloading libraries requires Internet. Then click Generate.'))
