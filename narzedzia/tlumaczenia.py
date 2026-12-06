# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Pliki tłumaczeń: wyciągnięcie napisów (lupdate), kontrola i kompilacja (lrelease).

    python narzedzia/tlumaczenia.py aktualizuj   # lupdate: szablon SurfaceStudio.ts i wszystkie SurfaceStudio_<kod>.ts
    python narzedzia/tlumaczenia.py sprawdz      # pokrycie i zgodność {0}, {1:,}… w każdym języku
    python narzedzia/tlumaczenia.py kompiluj     # lrelease: pliki QM

Wymaga Qt6 lupdate/lrelease (np. pyside6-lupdate, pyside6-lrelease z PySide6). Nowy język:
skopiuj SurfaceStudio.ts jako SurfaceStudio_<kod>.ts, ustaw atrybut language, przetłumacz
(Qt Linguist lub dowolny edytor), uruchom „kompiluj”. Kod generatora się nie zmienia.
"""
import re
import sys
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

MODUL = Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'
KATALOG = MODUL / 'resources' / 'translations'
WZORZEC = KATALOG / 'SurfaceStudio.ts'
POLE = re.compile(r'\{\d+(?::[^}]*)?\}')


def narzedzie(nazwa):
    for kandydat in (f'pyside6-{nazwa}', nazwa, f'{nazwa}-qt6'):
        if shutil.which(kandydat):
            return shutil.which(kandydat)
    raise SystemExit(f'Brak narzędzia {nazwa} (Qt6). Zainstaluj PySide6 albo Qt Linguist.')


def pliki_jezykow():
    return sorted(KATALOG.glob('SurfaceStudio_*.ts'))


def aktualizuj():
    zrodla = [str(p) for p in sorted(MODUL.rglob('*.py'))]
    for ts in [WZORZEC, *pliki_jezykow()]:
        # -no-obsolete: napisy usunięte z kodu znikają z TS — inaczej zostają jako „vanished”
        # i myliłyby kontrolę kompletności oraz tłumaczy.
        subprocess.run([narzedzie('lupdate'), *zrodla, '-no-obsolete', '-ts', str(ts)], check=True)


def wiadomosci(plik):
    for kontekst in ET.parse(plik).getroot().iter('context'):
        nazwa = kontekst.find('name').text
        for m in kontekst.iter('message'):
            yield nazwa, m


def sprawdz():
    zrodlowe = {(k, m.find('source').text) for k, m in wiadomosci(WZORZEC)}
    bledy = 0
    for ts in pliki_jezykow():
        gotowe = 0
        for k, m in wiadomosci(ts):
            t = m.find('translation')
            if t is None or not (t.text or '').strip() or t.get('type') in ('unfinished', 'obsolete', 'vanished'):
                continue
            gotowe += 1
            if sorted(POLE.findall(m.find('source').text)) != sorted(POLE.findall(t.text)):
                print(f'{ts.name}: niezgodne pola w „{m.find("source").text[:60]}”')
                bledy += 1
        print(f'{ts.stem[14:]:6s} {gotowe:4d}/{len(zrodlowe)} ({100 * gotowe / len(zrodlowe):.0f}%)')
    return bledy


def kompiluj():
    for ts in pliki_jezykow():
        subprocess.run([narzedzie('lrelease'), str(ts), '-qm', str(ts.with_suffix('.qm'))], check=True, capture_output=True)


if __name__ == '__main__':
    polecenie = sys.argv[1] if len(sys.argv) > 1 else 'sprawdz'
    if polecenie == 'aktualizuj':
        aktualizuj()
    elif polecenie == 'kompiluj':
        kompiluj()
    else:
        sys.exit(1 if sprawdz() else 0)
