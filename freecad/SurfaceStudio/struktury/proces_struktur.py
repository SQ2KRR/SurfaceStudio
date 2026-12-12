# SPDX-License-Identifier: MIT
"""Klient podprocesu bez Qt: odpytywanie, anulowanie, limit czasu, izolacja plików.
GUI może odpytywać go z QTimer. Odczyt wyniku po zakończeniu, nie w wątku roboczym.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import json
import os
import subprocess
from .odczyt_struktur import odczytaj

CZAS_SPRZATANIA_S=0.5
KROK_SPRZATANIA_S=0.025


def usun_katalog(katalog):
    """Windows może jeszcze blokować plik po zakończeniu procesu.

    Ponawiamy wyłącznie chwilową blokadę udostępniania/pliku. Nie
    ignorujemy trwałej odmowy dostępu ani innych błędów wejścia/wyjścia.
    """
    koniec=monotonic()+CZAS_SPRZATANIA_S
    while True:
        try:
            katalog.cleanup()
            return
        except PermissionError as e:
            pozostalo=koniec-monotonic()
            if getattr(e,'winerror',None) not in (32,33) or pozostalo<=0:
                raise
            sleep(min(KROK_SPRZATANIA_S,pozostalo))


def srodowisko_procesu():
    """Wybrany interpreter ma korzystać z własnego środowiska, nie z Pythona CAD."""
    e = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    for nazwa in ('PYTHONHOME', 'PYTHONPATH', 'PYTHONEXECUTABLE', '__PYVENV_LAUNCHER__'):
        e.pop(nazwa, None)
    return e


class ProcesStruktur:
    def __init__(self, interpreter, skrypt, dane, limit_s=600):
        if not interpreter or limit_s<=0: raise ValueError('Nieprawidłowy interpreter lub limit czasu.')
        self.katalog=TemporaryDirectory(prefix='surface-studio-')
        self.root=Path(self.katalog.name); self.wynik=self.root/'wynik.3mf'
        self.start=monotonic(); self.limit_s=limit_s; self.anulowany=False
        self._proces=None; self._zamkniety=False; self._przyczyna=None
        try:
            (self.root/'parametry.json').write_text(json.dumps(dane,allow_nan=False),encoding='utf-8')
            with (self.root/'postep.log').open('wb') as out, (self.root/'blad.log').open('wb') as err:
                self._proces=subprocess.Popen([interpreter,str(skrypt),str(self.root/'parametry.json'),str(self.wynik)],stdout=out,stderr=err,env=srodowisko_procesu())
        except Exception:
            usun_katalog(self.katalog); raise

    def stan(self):
        if self._zamkniety: raise RuntimeError('Proces został zamknięty.')
        # Po anulowaniu nie dotykamy plików procesu, który może nadal kończyć pracę.
        if self._przyczyna is not None: return (self._przyczyna,None)
        kod=self._proces.poll()
        if kod is None and monotonic()-self.start>self.limit_s:
            self._zatrzymaj('limit'); return ('limit',None)
        with (self.root/'postep.log').open('rb') as f:
            dane=f.read(262145)
        if len(dane)>262144:
            self.anuluj(); raise ValueError('Za duży raport procesu.')
        linie=dane.split(b'\n'); raport=None; postep=0
        for l in linie[:-1]:
            if not l.strip(): continue
            x=json.loads(l.decode('utf-8'))
            if not isinstance(x,dict): raise ValueError('Nieprawidłowy komunikat procesu.')
            if 'postep' in x:
                n=x['postep']
                if type(n) is not int or not postep<=n<=100: raise ValueError('Nieprawidłowy postęp.')
                postep=n
            elif 'trojkaty' in x: raport=x
            else: raise ValueError('Nieznany komunikat procesu.')
        if kod is None: return ('praca',postep)
        if kod!=0:
            with (self.root/'blad.log').open('rb') as f: blad=f.read(8192).decode('utf-8',errors='replace')
            return ('blad',blad.strip())
        if raport is None or not self.wynik.is_file(): raise ValueError('Brak kompletnego wyniku procesu.')
        return ('gotowy',raport)

    def odbierz(self):
        stan,raport=self.stan()
        if stan!='gotowy': raise RuntimeError('Wynik nie jest gotowy.')
        czesci=odczytaj(self.wynik)
        if len(czesci)!=raport.get('elementy') or sum(len(c.trojkaty) for c in czesci)!=raport.get('trojkaty'):
            raise ValueError('Raport nie zgadza się z wynikiem.')
        return czesci,raport

    def _zatrzymaj(self,przyczyna):
        if self._przyczyna is None: self._przyczyna=przyczyna
        self.anulowany=True
        if self._proces.poll() is None: self._proces.kill()

    def anuluj(self):
        self._zatrzymaj('anulowany')

    def zamknij(self):
        if self._zamkniety: return
        self.anuluj()
        self._proces.wait(timeout=5)
        usun_katalog(self.katalog)
        self._zamkniety=True
