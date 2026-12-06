# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Raport postępu procesu obliczeniowego dla panelu FreeCAD.

Każdy raport to jeden wiersz JSON na stdout, np. {"etap": "relief", "postep": 0.4}.
Panel czyta te wiersze asynchronicznie (QProcess), więc obliczenia nigdy nie
czekają na GUI. Poza procesem roboczym (testy, import) raporty są wyłączone.
"""
import json
import time

_wlaczony = False
_ostatni = 0.
_ODSTEP = .15   # s; częstsze raporty tylko obciążałyby pętlę zdarzeń Qt


def wlacz():
    global _wlaczony
    _wlaczony = True


def raportuj(etap, ulamek=None):
    global _ostatni
    if not _wlaczony:
        return
    teraz = time.monotonic()
    posredni = ulamek is not None and 0 < ulamek < 1
    if posredni and teraz - _ostatni < _ODSTEP:
        return
    _ostatni = teraz
    print(json.dumps({'etap': etap, 'postep': ulamek}), flush=True)
