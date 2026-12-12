# SPDX-License-Identifier: MIT
"""Kontrola kluczowych modułów i zasobów przed otwarciem środowiska CAD."""
from pathlib import Path
from importlib import invalidate_caches

MODULY=('wzory.py','wzory_dodatkowe.py','wzory_majow.py','wzory_ornamenty.py',
        'wzory_p11m.py','wzory_p12.py','wzory_p12_w2.py','wzory_p12_w3.py','pomoc_kontekstowa.py','opisy.py','strona_struktur.py','surface_panel.py',
        'silnik.py','siatka.py','struktury/uruchom_struktury.py')
MAPY=('celtycki_bordiura','celtycki_mandel','celtycki_pieciolistny',
      'celtycki_ramka','celtycki_rozetowy','celtycki_trefl','majowie_glify_pas',
      'majowie_greka','majowie_kamien','majowie_pasy','majowie_romby','majowie_rozeta')


def sprawdz(katalog=None):
    katalog=Path(__file__).resolve().parent if katalog is None else Path(katalog)
    braki=[n for n in MODULY if not (katalog/n).is_file()]
    for k in MAPY:
        n='ornamenty_p11m/'+k+'.bin'; p=katalog/n
        if not p.is_file() or p.stat().st_size!=192*192: braki.append(n)
    if (katalog/'wzory_p12_w3.py').is_file():
        if __package__:
            from .wzory_p12_w3 import NAZWY, ROZMIAR
        else:
            from wzory_p12_w3 import NAZWY, ROZMIAR
        for k in NAZWY:
            n='ornamenty_p12_w3/'+k+'.bin'; p=katalog/n
            if not p.is_file() or p.stat().st_size!=ROZMIAR**2: braki.append(n)
    if braki:
        raise ImportError('Surface Studio — niekompletna instalacja / incomplete installation.\n'
                          'Brak lub uszkodzenie / Missing or damaged: '+', '.join(braki)+'\n'
                          'Katalog / Directory: '+str(katalog)+'\n'
                          'Zamknij FreeCAD i wymień cały folder SurfaceStudio w Mod. / Close FreeCAD and replace the entire SurfaceStudio folder in Mod.')
    invalidate_caches()
