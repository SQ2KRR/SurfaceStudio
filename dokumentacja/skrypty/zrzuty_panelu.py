# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Zrzuty panelu Surface Studio w kilku językach — do dokumentacji.

Panel jest prawdziwym widżetem Qt dodatku, ale działa poza FreeCAD: na atrapach FreeCAD
z testów (tests/test_panel_qt.py) i w Qt offscreen. Dlatego podpisy obrazów muszą mówić
„panel poza FreeCAD”, a nie „zrzut z FreeCAD”.

Użycie: python zrzuty_panelu.py <katalog wynikowy> [kody języków, domyślnie pl en de ja]
"""
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
PROJEKT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(PROJEKT / 'tests'), str(PROJEKT)]

from PySide6 import QtCore, QtWidgets  # noqa: E402

APLIKACJA = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
from test_panel_qt import Bryla, Obiekt, zainstaluj_atrapy  # noqa: E402


def czekaj(ms=1500):
    for _ in range(ms // 30):
        APLIKACJA.processEvents()
        QtCore.QThread.msleep(30)


def tlumacz(kod):
    """Ustawia QTranslator z pliku QM dodatku; angielski to tekst źródłowy, więc bez tłumacza."""
    from freecad.SurfaceStudio import jezyki
    t = QtCore.QTranslator()
    if kod != 'en' and not t.load(str(jezyki.TLUMACZENIA / f'SurfaceStudio_{kod}.qm')):
        raise SystemExit(f'Brak pliku QM dla {kod}')
    jezyki.ustaw_tlumacza(None if kod == 'en' else t)


def zrzut(gui, zrodlo, kod, cel):
    from freecad.SurfaceStudio import surface_panel
    panel = surface_panel.Panel()
    panel.resize(1000, 900)
    panel.show()
    widok = gui.ActiveDocument.ActiveView
    widok.klik(zrodlo, (5, 5, 4), 'Face6')
    widok.klik(zrodlo, (10, 5, 2), 'Face2', ctrl=True)
    panel.wybierz('molet_rge')
    czekaj()
    panel.grab().save(str(cel / f'panel_{kod}.png'))
    panel.close()
    panel.deleteLater()


def main():
    cel = Path(sys.argv[1])
    cel.mkdir(parents=True, exist_ok=True)
    kody = sys.argv[2:] or ['pl', 'en', 'de', 'ja']
    _, gui, dokument = zainstaluj_atrapy(tempfile.mkdtemp())
    zrodlo = Obiekt(dokument, 'Pad')
    zrodlo.Shape = Bryla()
    dokument.Objects.append(zrodlo)
    for kod in kody:
        tlumacz(kod)   # referencję trzyma jezyki.ustaw_tlumacza, więc tłumacz żyje do następnej zmiany
        zrzut(gui, zrodlo, kod, cel)
        print('zapisano', cel / f'panel_{kod}.png')


if __name__ == '__main__':
    main()
    os._exit(0)   # atrapy zostawiają timery Qt; szybkie wyjście bez sprzątania jest tu wystarczające
