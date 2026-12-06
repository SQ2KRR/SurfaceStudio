# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Ile kroków siatki na podziałkę potrzebuje każdy wzór — dane do wzory.PROBKI.

Wysokość jest liczona tylko w wierzchołkach siatki. Szczegół drobniejszy niż krok siatki
nie znika, tylko zamienia się w szum albo mory (aliasing) — tak 0.9.0 zamieniało
„szlif perłowy” w ziarno. Miarą jest różnica między próbkowaniem punktowym w kroku p/k
a idealnym uśrednieniem w tym samym kroku, względem kontrastu wzoru.

Użycie (programiści, bez FreeCAD): python narzedzia/probkowanie_wzorow.py [próg=0.3]
Wynik: tabela błędów i słownik do wklejenia w wzory.PROBKI.
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'freecad' / 'SurfaceStudio'))
import wzory  # noqa: E402

GESTOSC = 160                      # próbek odniesienia na podziałkę
OKRESY = 2                         # pole 2 × 2 podziałki
KANDYDACI = (8, 10, 16, 20, 32, 40, 80)   # dzielniki GESTOSC
BEZ_FUNKCJI = ('mapa', 'rownanie')         # wysokość z danych użytkownika — zależy od nich, nie od wzoru


def bledy(kod):
    xs = (np.arange(GESTOSC * OKRESY) + .5) / GESTOSC
    p = dict(wzor=kod, podzialka=1.)
    H = np.array([[wzory.pole(kod, x, y, p, 0) for x in xs] for y in xs])
    kontrast = H.std() + 1e-9
    wynik = {}
    for k in KANDYDACI:
        b = GESTOSC // k
        n = len(xs) // b
        srednia = H.reshape(n, b, n, b).mean((1, 3))
        punkty = H[b // 2::b, b // 2::b]
        wynik[k] = float(np.sqrt(((punkty - srednia) ** 2).mean()) / kontrast)
    return kod, wynik


def main():
    prog = float(sys.argv[1]) if len(sys.argv) > 1 else .3
    kody = [k for grupa in wzory.KATALOG.values() for k, _ in grupa if k not in BEZ_FUNKCJI]
    with Pool() as pula:
        wyniki = dict(pula.map(bledy, kody))
    tabela = {}
    for kod, b in sorted(wyniki.items(), key=lambda w: -w[1][8]):
        k = next((k for k in KANDYDACI if b[k] < prog), KANDYDACI[-1])
        if k > 8:
            tabela[kod] = k
        print(f'{kod:24s} ' + ' '.join(f'{k}:{b[k]:.2f}' for k in KANDYDACI) + f'  → {k}')
    print('PROBKI =', tabela)


if __name__ == '__main__':
    main()
