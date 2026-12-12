# SPDX-License-Identifier: MIT
"""P12: sploty tkackie, węzły celtyckie z czytelnym nad/pod, klasyczne ornamenty, obraz na ścianie.

Każda funkcja: (u, v) w podziałkach, wynik 0..1, określona także dla ujemnych u, v,
okresowa w u z okresem 1 (całkowita liczba okresów na obwodzie walca = szew bez skoku).
Kafel ma jedną podziałkę; szczegóły w środku kafla określa PROBKI (krok siatki).

Ornamenty są autorskimi konstrukcjami geometrycznymi według ogólnie znanych zasad
(sploty, siatka węzłów, meander, gilosz, wzory tradycyjne) — nie kopiami cudzych grafik.
Moduł nie importuje wzory.py (unikamy cyklu importu); własne funkcje pomocnicze.
"""
from math import cos, sin, atan2, hypot, floor, pi, sqrt, tau

SPLOTY = 'Fabrics'   # istniejąca rodzina „Tkaniny”
CELTOWIE = 'Celtic-inspired ornaments'
ORNAMENTY = 'Classic ornaments'
WLASNE = 'Custom'
OBRAZ_SCIANA = 'obraz_sciana'

# kod, nazwa angielska (tekst źródłowy), nazwa polska, kroki siatki na podziałkę, okresy podglądu
KATALOG = {
    SPLOTY: (
        ('splot_plocienny', 'Plain weave', 'Splot płócienny', 16, 3),
        ('splot_koszykowy', 'Hopsack weave 2×2', 'Splot panama 2×2', 20, 2),
        ('splot_skosny', 'Twill weave 2/2', 'Splot skośny 2/2', 20, 2),
        ('splot_jodelkowy', 'Herringbone weave', 'Splot jodełkowy', 40, 1),
        ('splot_atlasowy', 'Satin weave', 'Splot atłasowy', 32, 2),
    ),
    CELTOWIE: (
        ('celtycki_plecionka', 'Celtic plaitwork', 'Plecionka celtycka', 16, 2),
        ('celtycki_pas', 'Celtic braided bands', 'Pasy plecionki celtyckiej', 32, 1),
        ('celtycki_kwadrat', 'Celtic square knots', 'Węzły celtyckie w kwadratach', 32, 1),
        ('celtycki_krzyz', 'Celtic four-loop knots', 'Węzły celtyckie czteropętlowe', 40, 1),
    ),
    ORNAMENTY: (
        ('meander_grecki', 'Greek key meander', 'Meander grecki', 20, 2),
        ('gilosz_liniowy', 'Linear guilloché', 'Gilosz liniowy', 32, 1),
        ('gilosz_rozeta', 'Guilloché rosettes', 'Rozety giloszowe', 80, 1),
        ('fale_seigaiha', 'Seigaiha waves (Japanese pattern)', 'Fale seigaiha (wzór japoński)', 32, 2),
        ('asanoha', 'Asanoha hemp leaf (Japanese pattern)', 'Liść konopi asanoha (wzór japoński)', 20, 2),
        ('shippo', 'Shippō interlocking circles', 'Splecione okręgi shippō', 20, 2),
        ('gwiazda_krzyz', 'Star and cross (Islamic geometry)', 'Gwiazda i krzyż (geometria islamska)', 32, 2),
        ('rozeta_szesciolistna', 'Six-petal rosettes (folk carving)', 'Rozety sześciopłatkowe (snycerka ludowa)', 32, 1),
        ('maswerk', 'Gothic quatrefoil tracery', 'Maswerk gotycki — czwórliście', 32, 1),
        ('wachlarze_deco', 'Art Deco fans', 'Wachlarze art déco', 32, 2),
    ),
    WLASNE: (
        (OBRAZ_SCIANA, 'Image over the whole face', 'Obraz na całą ścianę', 8, 1),
    ),
}
TLUMACZENIA = {ORNAMENTY: 'Klasyczne ornamenty'}
TLUMACZENIA.update({en: pl for grupa in KATALOG.values() for _, en, pl, _, _ in grupa})
NAZWY = {k: en for grupa in KATALOG.values() for k, en, _, _, _ in grupa}
PROBKI = {k: n for grupa in KATALOG.values() for k, _, _, n, _ in grupa}
OKRESY_PODGLADU = {k: o for grupa in KATALOG.values() for k, _, _, _, o in grupa}
# Wzory, których wynik zależy od ziarna losowego (pole „Ziarno” w panelu).
LOSOWE = frozenset()

PIERWIASTEK3 = sqrt(3.)


def ogranicz(x):
    return 0. if x < 0. else 1. if x > 1. else x


def glad(x):
    x = ogranicz(x)
    return x * x * (3. - 2. * x)


def pasmo(d, polowa, fazka):
    """Płaski grzbiet pasma o półszerokości polowa, łagodne zbocze szerokości fazka."""
    return glad((polowa - d) / fazka + .5)


def odl_odcinek(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = ogranicz(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy))
    return hypot(px - ax - t * dx, py - ay - t * dy)


# ---------------------------------------------------------------- sploty tkackie

def _macierz_splotu(kod, n):
    """Funkcja (kolumna osnowy i, rząd wątku j) → True, gdy osnowa leży na wierzchu."""
    if kod == 'splot_plocienny':
        return lambda i, j: (i + j) % 2 == 0
    if kod == 'splot_koszykowy':
        return lambda i, j: (i // 2 + j // 2) % 2 == 0
    if kod == 'splot_skosny':
        return lambda i, j: (i - j) % 4 < 2
    if kod == 'splot_jodelkowy':
        return lambda i, j: ((i - j) % 4 < 2) if (i // 4) % 2 == 0 else ((i + j + 1) % 4 < 2)
    # Atłas 5-nicielnicowy: osnowa pod wątkiem tylko raz na pięć skrzyżowań (długie flotowania).
    return lambda i, j: j % 5 != (2 * i) % 5


LICZBA_NITEK = {'splot_plocienny': 2, 'splot_koszykowy': 4, 'splot_skosny': 4, 'splot_jodelkowy': 8, 'splot_atlasowy': 5}
NAD, POD, PROMIEN = .74, .34, .26   # wysokość osi nitki nad / pod skrzyżowaniem, promień przekroju


def _os_nitki(polozenie, n, nad):
    """Wysokość osi nitki między skrzyżowaniami: kosinusowe przejście nad ↔ pod."""
    x = polozenie * n - .5
    k = floor(x)
    t = x - k
    a = NAD if nad(k % n) else POD
    b = NAD if nad((k + 1) % n) else POD
    return a + (b - a) * (.5 - .5 * cos(pi * t))


def splot(kod, u, v):
    """Pole wysokości splotu: okrągłe nitki osnowy (wzdłuż v) i wątku (wzdłuż u), nad/pod wg macierzy.

    Między nitkami zostaje szczelina — splot czytelny na wydruku, a nie falista kratka."""
    n = LICZBA_NITEK[kod]
    w = .38 / n
    nad = _macierz_splotu(kod, n)
    x, y = u % 1., v % 1.
    wynik = 0.
    i = int(x * n) % n
    d = abs(x * n - (i + .5)) / n
    if d < w:
        c = _os_nitki(y, n, lambda j: nad(i, j))
        wynik = _przekroj(c, d, w)
    j = int(y * n) % n
    d = abs(y * n - (j + .5)) / n
    if d < w:
        c = _os_nitki(x, n, lambda k: not nad(k, j))
        wynik = max(wynik, _przekroj(c, d, w))
    return ogranicz(wynik)


def _przekroj(c, d, w):
    """Okrągła nitka o łagodnym brzegu: bez pionowej ściany na krawędzi (lepsze próbkowanie i wydruk)."""
    return (c + PROMIEN * sqrt(1. - (d / w) ** 2)) * glad((w - d) / (.3 * w))


# ---------------------------------------------------------------- węzły celtyckie

def _sciana_wezla(px, py, uklad, a):
    """Rodzaj skrzyżowania w punkcie siatki węzła: 'X' (przeplot), 'H' lub 'V' (przerwa)."""
    def na(x, okres):
        r = x % okres
        return r < 1e-9 or okres - r < 1e-9
    if uklad in ('pas', 'kwadrat', 'krzyz') and na(py, a):
        return 'H'
    if uklad in ('kwadrat', 'krzyz') and na(px, a):
        return 'V'
    if uklad == 'krzyz':
        sx, sy = px % a, py % a
        if abs(sx - a / 2) < 1e-9 and abs(sy - a / 2) <= 1. + 1e-9:
            return 'V'
        if abs(sy - a / 2) < 1e-9 and abs(sx - a / 2) <= 1. + 1e-9:
            return 'H'
    return 'X'


def wezel(uklad, a, u, v, polowa=.2, fazka=.09, szczelina=.1):
    """Węzeł na siatce ukośnej: pasma biegną po przekątnych, przerwy tworzą zamknięte pętle.

    Siatka obrócona: s = x + y, t = y − x; każda komórka (s, t) to skrzyżowanie dwóch pasm
    albo dwa łuki (przerwa). Nad/pod przemiennie wzdłuż każdego pasma (parzystość komórki);
    pasmo dolne ma szczelinę przy górnym — przeplot czytelny także w małej skali."""
    x, y = a * u, a * v
    s, t = x + y, y - x
    k, m = floor(s), floor(t)
    p, q = s - k, t - m
    rodzaj = _sciana_wezla((k - m) / 2., (k + m + 1) / 2., uklad, a)
    if rodzaj == 'H':
        d = min(abs(hypot(p - 1., q - 1.) - .5), abs(hypot(p, q) - .5))
        return pasmo(d, polowa, fazka)
    if rodzaj == 'V':
        d = min(abs(hypot(p, q - 1.) - .5), abs(hypot(p - 1., q) - .5))
        return pasmo(d, polowa, fazka)
    d1, d2 = abs(p - .5), abs(q - .5)
    if (k + m) % 2 == 0:
        gora, dol, wzdluz = d1, d2, d1
    else:
        gora, dol, wzdluz = d2, d1, d2
    h_gora = pasmo(gora, polowa, fazka)
    zanurzenie = .55 + .45 * glad(wzdluz / .5)
    h_dol = zanurzenie * pasmo(dol, polowa, fazka) * glad((gora - polowa) / szczelina)
    return max(h_gora, h_dol)


UKLADY_WEZLOW = {'celtycki_plecionka': ('plecionka', 1), 'celtycki_pas': ('pas', 2),
                 'celtycki_kwadrat': ('kwadrat', 3), 'celtycki_krzyz': ('krzyz', 4)}


# ---------------------------------------------------------------- klasyczne ornamenty

# Meander: kafel 4 × 4 jednostek, pas wysokości 3, przerwa 1; linia ciągła bez samoprzecięć.
MEANDER = ((0, 0), (0, 3), (3, 3), (3, 1), (2, 1), (2, 2), (1, 2), (1, 0), (4, 0))


def meander(u, v):
    x, y = (u % 1.) * 4., (v % 1.) * 4. - .5
    d = 9.
    for dx in (-4., 0., 4.):
        for (ax, ay), (bx, by) in zip(MEANDER, MEANDER[1:]):
            d = min(d, odl_odcinek(x, y, ax + dx, ay, bx + dx, by))
    return pasmo(d, .27, .12)


def gilosz_liniowy(u, v, n=6, amp=.9):
    """Dwie rodziny fal przesuniętych w fazie — „rzeźbione” wstęgi jak na tarczach zegarków."""
    x, y = u % 1., v % 1.
    wynik = 0.
    for znak in (1., -1.):
        f = n * y - znak * amp * sin(tau * x)
        g = hypot(znak * amp * tau * cos(tau * x), n)
        d = abs(f - floor(f + .5)) / g
        wynik = max(wynik, pasmo(d, .045, .03))
    return wynik


def gilosz_rozeta(u, v):
    """Rozeta giloszowa w kaflu: falujące pierścienie z przesunięciem fazy (linie się przeplatają)."""
    x, y = u % 1. - .5, v % 1. - .5
    r = hypot(x, y)
    kat = atan2(y, x)
    if r > .47:
        naroze = hypot(abs(x) - .5, abs(y) - .5)
        return .6 * pasmo(naroze, .05, .04)
    wynik = 0.
    for faza in (0., pi / 12):
        f = r * 9. + .6 * sin(10 * kat + faza * 10)
        d = abs(f - floor(f + .5)) / hypot(9., 6. * .6 / max(r, .05))
        wynik = max(wynik, pasmo(d, .014, .012))
    obrzeze = pasmo(abs(r - .47), .012, .01)
    return max(wynik * glad((.46 - r) / .02), obrzeze)


def _luska(u, v, promien=.5):
    """Widoczna łuska w układzie rzędów (seigaiha, wachlarze): (dx, dy, ρ) względem jej środka.

    Rzędy co promien/2, co drugi przesunięty o promień; niższy rząd przykrywa wyższy."""
    x, y = u % 1., v % 1.
    krok = promien / 2.
    j0 = floor(-y / krok) - 4
    for j in range(j0 + 8, j0 - 1, -1):
        cy = -j * krok
        if abs(y - cy) > promien:
            continue
        przes = promien if j % 2 else 0.
        cx = round((x - przes) / (2 * promien)) * 2 * promien + przes
        for c in (cx, cx - 2 * promien, cx + 2 * promien):
            r = hypot(x - c, y - cy)
            if r < promien:
                return x - c, y - cy, r / promien
    return 0., 0., 1.


def seigaiha(u, v):
    dx, dy, rho = _luska(u, v)
    pierscienie = pasmo(abs((rho * 4. + .5) % 1. - .5), .16, .14)
    return pierscienie * glad((1. - rho) / .07)


def wachlarze(u, v):
    dx, dy, rho = _luska(u, v)
    kat = atan2(dy, dx)
    promienie = pasmo(abs((kat / (pi / 7) + .5) % 1. - .5) * rho * (pi / 7), .045, .04)
    luk = pasmo(abs(rho - .82), .05, .04)
    srodek = glad((.22 - rho) / .05)
    return max(promienie * glad((rho - .24) / .05), luk, srodek) * glad((1. - rho) / .06)


def asanoha(u, v):
    """Siatka trójkątów równobocznych i odcinki od środka trójkąta do wierzchołków; fasety z rowkami."""
    # Okres w v wynosi √3 podziałki (trójkąty równoboczne, bez ściskania).
    x, y = (u % 1.), v % PIERWIASTEK3
    w = PIERWIASTEK3 / 2.
    rzad = floor(y / w)
    yy = y - rzad * w
    xx = x - (.5 if rzad % 2 else 0.)
    i = floor(xx)
    xx -= i
    # Trójkąt zawierający punkt w pasie rzędu: wierzchołki rzędu dolnego (0, 0), (1, 0), górnego (0,5, w).
    if yy <= w * (1. - abs(2. * xx - 1.)):
        wierzcholki = ((0., 0.), (1., 0.), (.5, w))
    elif xx < .5:
        wierzcholki = ((0., 0.), (-.5, w), (.5, w))
    else:
        wierzcholki = ((1., 0.), (.5, w), (1.5, w))
    sx = sum(a for a, _ in wierzcholki) / 3.
    sy = sum(b for _, b in wierzcholki) / 3.
    d = min(odl_odcinek(xx, yy, sx, sy, a, b) for a, b in wierzcholki)
    for (ax, ay), (bx, by) in zip(wierzcholki, wierzcholki[1:] + wierzcholki[:1]):
        d = min(d, odl_odcinek(xx, yy, ax, ay, bx, by))
    return glad((d - .015) / .045)


def shippo(u, v):
    """Okręgi o promieniu 0,5 w węzłach dwóch przesuniętych sieci kwadratowych — grzbiety obwodów."""
    x, y = u % 1., v % 1.
    d = 9.
    for ox, oy in ((0., 0.), (.5, .5)):
        for i in (-1, 0, 1, 2):
            for j in (-1, 0, 1, 2):
                d = min(d, abs(hypot(x - i - ox, y - j - oy) - .5))
    return pasmo(d, .045, .04)


def _kwadrat(x, y, polowa):
    return max(abs(x), abs(y)) - polowa


def gwiazda_krzyz(u, v):
    """Gwiazdy ośmioramienne (dwa kwadraty) w węzłach sieci; krzyże powstają między nimi."""
    x, y = u % 1. - .5, v % 1. - .5
    r = .5
    romb = (abs(x) + abs(y)) / sqrt(2.) - r / sqrt(2.)
    kwadrat = _kwadrat(x, y, r / sqrt(2.))
    gwiazda = min(romb, kwadrat)
    obrys = pasmo(abs(gwiazda), .03, .03)
    return max(obrys, .35 * glad(-gwiazda / .04))


def rozeta_szesciolistna(u, v):
    """Rozeta z cyrkla: sześć płatków (soczewki dwóch okręgów) w okręgu; kropki w narożach."""
    x, y = u % 1. - .5, v % 1. - .5
    R = .4
    r = hypot(x, y)
    wynik = pasmo(abs(r - R), .022, .02)
    if r < R + .03:
        srodki = [(R * cos(k * pi / 3), R * sin(k * pi / 3)) for k in range(6)]
        for k in range(6):
            a, b = srodki[(k - 1) % 6], srodki[(k + 1) % 6]
            platek = max(hypot(x - a[0], y - a[1]) - R, hypot(x - b[0], y - b[1]) - R)
            wynik = max(wynik, pasmo(abs(platek), .02, .02), .4 * glad(-platek / .03))
    naroze = hypot(abs(x) - .5, abs(y) - .5)
    return max(wynik, glad((.07 - naroze) / .03))


def maswerk(u, v):
    """Czwórliść w okręgu: obrys sumy czterech kół i okrąg zewnętrzny jako ażurowe żebra."""
    x, y = u % 1. - .5, v % 1. - .5
    c, rk = .15, .16
    lisc = min(hypot(x - dx, y - dy) - rk for dx, dy in ((c, 0.), (-c, 0.), (0., c), (0., -c)))
    r = hypot(x, y)
    zebra = max(pasmo(abs(lisc), .022, .02), pasmo(abs(r - .44), .025, .02))
    naroza = min(hypot(abs(x) - .5, abs(y) - .5), .5)
    wypelnienie = .55 * glad((r - .45) / .03) * glad((.25 - naroza) / .05)
    return max(zebra, .3 * glad(-lisc / .03), wypelnienie)


# ---------------------------------------------------------------- obraz na ścianie

def obraz_w_kaflu(p, x, y):
    """Obraz dopasowany do prostokąta 0..1 z zachowaniem proporcji; poza obrazem gładko (0).

    x, y znormalizowane (0..1) w obszarze dopasowania, y = 1 to góra obrazu.
    Parametry: obraz_wypelnienie (%), obraz_obrot (0/90/180/270), obraz_lustro."""
    w, h, dane = p['mapa']
    rozmiar = p.get('_rozmiar_uv') or (1., 1.)
    su, sv = max(rozmiar[0], 1e-9), max(rozmiar[1], 1e-9)
    obrot = int(p.get('obraz_obrot', 0)) % 360
    proporcja = (h / w) if obrot in (90, 270) else (w / h)
    wyp = min(max(float(p.get('obraz_wypelnienie', 90.)), 5.), 100.) / 100.
    # Wymiary obrazu (w jednostkach ściany): największy prostokąt o proporcji obrazu × wypełnienie.
    if su / sv > proporcja:
        bv = wyp * sv
        bu = bv * proporcja
    else:
        bu = wyp * su
        bv = bu / proporcja
    a = ((x - .5) * su) / bu + .5
    b = ((y - .5) * sv) / bv + .5
    if not (0. <= a <= 1. and 0. <= b <= 1.):
        return 0.
    if p.get('obraz_lustro'):
        a = 1. - a
    if obrot == 90:
        a, b = b, 1. - a
    elif obrot == 180:
        a, b = 1. - a, 1. - b
    elif obrot == 270:
        a, b = 1. - b, a
    # Wiersz 0 obrazu to jego góra (b = 1).
    px = a * (w - 1)
    py = (1. - b) * (h - 1)
    i, j = min(int(px), w - 2), min(int(py), h - 2)
    s, t = px - i, py - j
    return ((1 - s) * (1 - t) * dane[j * w + i] + s * (1 - t) * dane[j * w + i + 1]
            + (1 - s) * t * dane[(j + 1) * w + i] + s * t * dane[(j + 1) * w + i + 1])


def obraz_sciana(u, v, p, okres=0):
    """Podgląd i strefy: obraz raz na kafel (na ścianie silnik używa obraz_w_kaflu z zakresem ściany)."""
    if not p.get('mapa'):
        return 0.
    return obraz_w_kaflu(p, u % 1., 1. - (v % 1.))


def _funkcja(kod):
    if kod in LICZBA_NITEK:
        return lambda u, v, p, okres: splot(kod, u, v)
    if kod in UKLADY_WEZLOW:
        uklad, a = UKLADY_WEZLOW[kod]
        return lambda u, v, p, okres: wezel(uklad, a, u, v)
    proste = {'meander_grecki': meander, 'gilosz_liniowy': gilosz_liniowy, 'gilosz_rozeta': gilosz_rozeta,
              'fale_seigaiha': seigaiha, 'asanoha': asanoha, 'shippo': shippo, 'gwiazda_krzyz': gwiazda_krzyz,
              'rozeta_szesciolistna': rozeta_szesciolistna, 'maswerk': maswerk, 'wachlarze_deco': wachlarze}
    if kod in proste:
        f = proste[kod]
        return lambda u, v, p, okres: f(u, v)
    return obraz_sciana


FUNKCJE = {k: _funkcja(k) for k in NAZWY}
