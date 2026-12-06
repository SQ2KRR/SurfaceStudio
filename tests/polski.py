# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Tekst po polsku dla komunikatów silnika (szablony angielskie) — z pliku SurfaceStudio_pl.ts.

Testy silnika działają bez Qt, a asercje na polskich tekstach sprawdzają przy okazji, że
polskie tłumaczenie danego komunikatu istnieje.
"""
import json
import functools
import xml.etree.ElementTree as ET
from pathlib import Path

TS = Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio' / 'resources' / 'translations' / 'SurfaceStudio_pl.ts'


@functools.lru_cache(maxsize=1)
def slownik():
    return {m.find('source').text: m.find('translation').text for m in ET.parse(TS).getroot().iter('message')}


def po_polsku(x):
    """Wyjątek/Komunikat z szablonem, wiersz JSON z procesu roboczego albo sam tekst źródłowy."""
    if hasattr(x, 'szablon'):
        return slownik().get(x.szablon, x.szablon).format(*x.argumenty)
    if isinstance(x, str) and x.startswith('{'):
        try:
            d = json.loads(x)
            return slownik().get(d['szablon'], d['szablon']).format(*d.get('argumenty', []))
        except (ValueError, KeyError):
            pass
    return slownik().get(x, x)
