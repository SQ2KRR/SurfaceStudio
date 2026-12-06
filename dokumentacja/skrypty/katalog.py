# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Katalog wzorów do dokumentacji: KATALOG_WZOROW.md (nazwy EN i PL) oraz arkusz miniatur PNG.

Dane pochodzą wprost z kodu (wzory.KATALOG, pomoc.OPISY_WZOROW) i z pliku tłumaczenia
polskiego — katalog nie może rozjechać się z programem.

Użycie: python katalog.py <katalog dokumentacji>
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

MODUL = Path(__file__).resolve().parents[2] / 'freecad' / 'SurfaceStudio'
sys.path.insert(0, str(MODUL))

import pomoc  # noqa: E402
import wzory  # noqa: E402


def polski():
    plik = MODUL / 'resources' / 'translations' / 'SurfaceStudio_pl.ts'
    return {m.find('source').text: m.find('translation').text for m in ET.parse(plik).iter('message')}


def tabela(grupa, wpisy, pl):
    wiersze = [f'## {grupa} / {pl.get(grupa, grupa)}', '',
               '| ID | English | Polski | Min. pitch FDM 0.4 / resin | Use / zastosowanie |', '|---|---|---|---|---|']
    for kod, nazwa in wpisy:
        opis = pomoc.OPISY_WZOROW.get(kod)
        wiersze.append(f'| `{kod}` | {nazwa} | {pl.get(nazwa, nazwa)} | {minimalna_podzialka(kod)} | {opis or "—"} |')
    return wiersze + ['']


def minimalna_podzialka(kod):
    """Tylko wzory z drobnym szczegółem (wzory.PROBKI) — ta sama reguła co ostrzeżenie w panelu."""
    k = wzory.PROBKI.get(kod)
    return f'{.4 * k / 2:g} / {.05 * k / 2:g} mm' if k else '—'


def markdown(pl):
    liczba = sum(len(w) for w in wzory.KATALOG.values())
    tekst = ['# Pattern catalogue / Katalog wzorów — Surface Studio 1.0', '',
             f'{liczba} patterns in {len(wzory.KATALOG)} categories. The **ID** is stored in documents and presets and never '
             'changes with the interface language. Names are translated; descriptions come from the panel tooltips. '
             '**Min. pitch** is given for patterns with fine detail: below it the grooves are narrower than the nozzle '
             '(0.4 mm FDM) or pixel (0.05 mm resin), and on large faces the mesh needs a larger pitch still.',
             '',
             f'{liczba} wzorów w {len(wzory.KATALOG)} kategoriach. **ID** jest zapisywany w dokumentach i zestawach i nie zależy '
             'od języka interfejsu. **Min. podziałka** dotyczy wzorów z drobnym szczegółem: poniżej niej rowki są węższe niż '
             'dysza (FDM 0,4 mm) lub piksel (żywica 0,05 mm). Arkusz miniatur: [obrazy/katalog_wzorow.png](obrazy/katalog_wzorow.png); miniatury: '
             '`freecad/SurfaceStudio/miniatury/<ID>.png`.', '']
    for grupa, wpisy in wzory.KATALOG.items():
        tekst += tabela(grupa, wpisy, pl)
    return '\n'.join(tekst)


def arkusz(cel):
    """Miniatury z kodu (te same, które pokazuje galeria panelu), podpisane ID."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg
    kody = [kod for wpisy in wzory.KATALOG.values() for kod, _ in wpisy]
    kolumny = 10
    fig, osie = plt.subplots((len(kody) + kolumny - 1) // kolumny, kolumny, figsize=(15, 17), dpi=90)
    for os_, kod in zip(osie.flat, kody + [None] * (osie.size - len(kody))):
        os_.set_axis_off()
        plik = MODUL / 'miniatury' / f'{kod}.png'
        if kod and plik.is_file():
            os_.imshow(mpimg.imread(plik))
            os_.set_title(kod, fontsize=7)
    plt.tight_layout()
    plt.savefig(cel)


if __name__ == '__main__':
    katalog = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('dokumentacja')
    (katalog / 'KATALOG_WZOROW.md').write_text(markdown(polski()) + '\n', encoding='utf-8')
    (katalog / 'obrazy').mkdir(exist_ok=True)
    arkusz(katalog / 'obrazy' / 'katalog_wzorow.png')
    print('zapisano', katalog / 'KATALOG_WZOROW.md')
