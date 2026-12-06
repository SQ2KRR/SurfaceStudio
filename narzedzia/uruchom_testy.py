# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Uruchamia wszystkie testy i zapisuje wynik (testy.log) — lokalnie i w GitHub Actions.

    python narzedzia/uruchom_testy.py [--szybkie]

--szybkie pomija testy panelu Qt i procesu roboczego (do szybkiej kontroli przy pracy nad silnikiem).
"""
import os
import sys
import time
import unittest
import platform
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]


def main():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    sys.path.insert(0, str(PROJEKT / 'tests'))
    wzor = 'test_*.py'
    zestaw = unittest.defaultTestLoader.discover(str(PROJEKT / 'tests'), pattern=wzor)
    if '--szybkie' in sys.argv:
        zestaw = unittest.TestSuite(t for t in _wszystkie(zestaw) if 'panel_qt' not in t.id() and 'Worker' not in t.id())
    log = PROJEKT / 'testy.log'
    with open(log, 'w', encoding='utf-8') as f:
        f.write(f'Surface Studio — testy {time.strftime("%Y-%m-%d %H:%M")} | {platform.platform()} | Python {sys.version.split()[0]}\n\n')
        wynik = unittest.TextTestRunner(stream=f, verbosity=2).run(zestaw)
    print(log.read_text(encoding='utf-8').splitlines()[-3:])
    sys.exit(0 if wynik.wasSuccessful() else 1)


def _wszystkie(zestaw):
    for t in zestaw:
        if isinstance(t, unittest.TestSuite):
            yield from _wszystkie(t)
        else:
            yield t


if __name__ == '__main__':
    main()
