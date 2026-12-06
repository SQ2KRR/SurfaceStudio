# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Raport diagnostyczny zapisywany lokalnie — nic nie jest wysyłane.

Zawiera: wersje FreeCAD, Pythona, Qt; procesor, liczbę rdzeni, pamięć; ostatnie pomiary
generowania (czasy etapów, największe opóźnienie interfejsu); ostatnie błędy; wyniki
benchmarku i prób, jeśli były uruchamiane. Ścieżki z katalogiem domowym są skracane do ~,
a nazwa użytkownika usuwana — raport można dołączyć do zgłoszenia błędu.
"""
import os
import sys
import json
import time
import ctypes
import getpass
import platform
from pathlib import Path

try:
    from .jezyki import translate
except ImportError:   # uruchomienie jako osobny skrypt
    def translate(kontekst, tekst):
        return tekst

MAKS_LOG = 512 * 1024          # bajtów na plik dziennika; starsza połowa jest obcinana
PLIKI_UZYTKOWNIKA = ('SurfaceStudio-pomiary.jsonl', 'SurfaceStudio-bledy.log', 'SurfaceStudio-zestawy.json',
                     'SurfaceStudio-benchmark.json', 'SurfaceStudio-proby.json')


def katalog_uzytkownika():
    try:
        import FreeCAD
        return Path(FreeCAD.getUserAppDataDir())
    except Exception:
        return Path.home()


def anonimizuj(tekst):
    """Katalog domowy → ~, nazwa użytkownika → <użytkownik> (dane osobowe poza raportem)."""
    tekst = str(tekst)
    for dom in {str(Path.home()), str(Path.home()).replace('\\', '/')}:
        tekst = tekst.replace(dom, '~')
    try:
        uzytkownik = getpass.getuser()
    except Exception:
        uzytkownik = ''
    if len(uzytkownik) >= 3:
        tekst = tekst.replace(uzytkownik, '<user>')
    return tekst


def dopisz_log(sciezka, tekst):
    """Dopisuje do dziennika i ogranicza jego rozmiar (zostaje nowsza część)."""
    sciezka = Path(sciezka)
    with open(sciezka, 'a', encoding='utf-8') as f:
        f.write(anonimizuj(tekst))
    if sciezka.stat().st_size > MAKS_LOG:
        dane = sciezka.read_bytes()[-MAKS_LOG // 2:]
        poczatek = dane.find(b'\n') + 1
        sciezka.write_bytes(dane[poczatek:])


def pamiec():
    """Pamięć całkowita i dostępna w MB (bez dodatkowych bibliotek)."""
    try:
        if os.name == 'nt':
            class Stan(ctypes.Structure):
                _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong),
                            ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong),
                            ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                            ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong),
                            ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]
            s = Stan()
            s.dwLength = ctypes.sizeof(Stan)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
            return dict(calkowita_mb=s.ullTotalPhys // 2 ** 20, dostepna_mb=s.ullAvailPhys // 2 ** 20)
        if Path('/proc/meminfo').is_file():
            pola = dict(w.split(':', 1) for w in Path('/proc/meminfo').read_text().splitlines() if ':' in w)
            return dict(calkowita_mb=int(pola['MemTotal'].split()[0]) // 1024, dostepna_mb=int(pola['MemAvailable'].split()[0]) // 1024)
        strona, liczba = os.sysconf('SC_PAGE_SIZE'), os.sysconf('SC_PHYS_PAGES')
        return dict(calkowita_mb=strona * liczba // 2 ** 20)
    except Exception as e:
        return dict(blad=str(e))


def wersje():
    w = dict(python=sys.version.split()[0], system=platform.platform(), procesor=platform.processor() or platform.machine(),
             rdzenie=os.cpu_count())
    try:
        import FreeCAD
        w['freecad'] = '.'.join(FreeCAD.Version()[:3])
    except Exception:
        w['freecad'] = None
    try:
        from PySide import QtCore
        w['qt'] = QtCore.qVersion()
    except Exception:
        w['qt'] = None
    try:
        import numpy
        w['numpy'] = numpy.__version__
    except Exception:
        w['numpy'] = None
    try:
        from . import zadanie
        w['surface_studio'] = zadanie.WERSJA
    except Exception:
        pass
    return w


def ostatnie_wiersze(sciezka, n):
    try:
        return Path(sciezka).read_text(encoding='utf-8', errors='replace').splitlines()[-n:]
    except OSError:
        return []


def zbierz(katalog=None):
    k = Path(katalog) if katalog else katalog_uzytkownika()
    pomiary = []
    for w in ostatnie_wiersze(k / 'SurfaceStudio-pomiary.jsonl', 20):
        try:
            pomiary.append(json.loads(w))
        except ValueError:
            pass
    raport = dict(czas=time.strftime('%Y-%m-%d %H:%M:%S'), wersje=wersje(), pamiec=pamiec(), pomiary=pomiary,
                  bledy=[anonimizuj(w) for w in ostatnie_wiersze(k / 'SurfaceStudio-bledy.log', 60)])
    if pomiary:
        raport['podsumowanie'] = dict(maks_opoznienie_gui_ms=max(p.get('maks_przerwa_ms', 0) for p in pomiary),
                                      sredni_czas_obliczen_ms=round(sum(p['czasy_ms'].get('worker', 0) for p in pomiary) / len(pomiary)))
    for nazwa, klucz in (('SurfaceStudio-benchmark.json', 'benchmark'), ('SurfaceStudio-proby.json', 'proby')):
        try:
            raport[klucz] = json.loads((k / nazwa).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            pass
    return raport


def zapisz_raport(katalog=None):
    """Raport JSON i czytelny TXT w katalogu użytkownika FreeCAD; zwraca ścieżkę TXT."""
    k = Path(katalog) if katalog else katalog_uzytkownika()
    raport = zbierz(k)
    znacznik = time.strftime('%Y%m%d-%H%M%S')
    (k / f'SurfaceStudio-diagnostyka-{znacznik}.json').write_text(json.dumps(raport, ensure_ascii=False, indent=1), encoding='utf-8')
    linie = [translate('SurfaceStudio', 'Surface Studio — diagnostic report {0}').format(raport['czas']), '']
    linie += [f'{a}: {b}' for a, b in raport['wersje'].items()]
    linie += [translate('SurfaceStudio', 'memory: {0}').format(raport['pamiec']), '']
    if 'podsumowanie' in raport:
        linie += [f'{a}: {b}' for a, b in raport['podsumowanie'].items()]
    for klucz in ('benchmark', 'proby'):
        if klucz in raport:
            linie += ['', f'{klucz}: ' + json.dumps(raport[klucz].get('podsumowanie', raport[klucz]), ensure_ascii=False)[:2000]]
    linie += ['', translate('SurfaceStudio', 'Recent errors:')] + raport['bledy'][-20:]
    sciezka = k / f'SurfaceStudio-diagnostyka-{znacznik}.txt'
    sciezka.write_text(anonimizuj('\n'.join(linie)), encoding='utf-8')
    return sciezka


if __name__ == '__main__':
    print(zapisz_raport(sys.argv[1] if len(sys.argv) > 1 else None))
