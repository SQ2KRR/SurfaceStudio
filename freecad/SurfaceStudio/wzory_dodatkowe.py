# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Biblioteka faktur użytkowych: skóry, mur, bieżniki, tkaniny, metal.

Każda funkcja: (u, v, p, okres) -> wysokość 0..1, gdzie u, v to współrzędne
w podziałkach. Okresowość w u jest wymagana na ścianach walcowych: indeksy
komórek bierzemy modulo liczba komórek na obwodzie (okres), a regularne
struktury mają okres będący dzielnikiem jedności.
"""
import math as m

try:
    from . import wzory as w
    from .komunikaty import QT_TRANSLATE_NOOP
except ImportError:
    import wzory as w
    from komunikaty import QT_TRANSLATE_NOOP


def _z(p, dodatek=0):
    return int(p.get('ziarno', 42)) + dodatek


def _h(i, j, ziarno, okres, gestosc=1):
    """Losowa wartość komórki, okresowa na obwodzie walca."""
    return w.hash2(i % (okres * gestosc) if okres else i, j, ziarno)


def _kopula(d):
    """Zaokrąglony wierzchołek: 1 w środku, 0 dla d >= 1."""
    return m.sqrt(max(0., 1 - d * d))


# ---------------------------------------------------------------- skóry i natura

def waz(u, v, p, okres):
    """Łuski węża: rombowe, w rzędach przesuniętych o pół łuski, z bruzdą między łuskami."""
    rzad = m.floor(v * 3)
    x = u * 2 + .5 * (rzad % 2)
    i = m.floor(x)
    lx, ly = x - i - .5, v * 3 - rzad
    # Romb sięga do połowy sąsiednich rzędów, więc łuski zachodzą na siebie jak dachówki.
    d = abs(lx) / .5 + abs(ly - .5) / .95
    wierzch = .7 + .3 * (1 - ly)
    los = .88 + .12 * _h(i, rzad, _z(p), okres, 2)
    return w.ogranicz(w.glad((1 - d) / .22) * wierzch * los)


def krokodyl(u, v, p, okres):
    """Duże prostokątne tarcze rozdzielone głębokimi bruzdami."""
    d1, d2 = w.voronoi(u * 2, v * 3, _z(p, 3), okres * 2)
    tarcza = w.glad((d2 - d1) / .22)
    return tarcza * (.82 + .18 * w.szum(u * 4, v * 4, _z(p, 4), okres * 4))


def bydleca(u, v, p, okres):
    """Lico skóry bydlęcej: drobne nieregularne ziarno i łagodne zmarszczki."""
    d1, d2 = w.voronoi(u * 5, v * 5, _z(p, 5), okres * 5)
    ziarno = w.glad((d2 - d1) / .3)
    zmarszczki = w.szum(u * 2, v * 2, _z(p, 6), okres * 2)
    return .55 * ziarno + .45 * zmarszczki


def strus(u, v, p, okres):
    """Skóra strusia: rozproszone guzki po piórach na drobnym ziarnie."""
    d1, _ = w.voronoi(u * 2, v * 2, _z(p, 7), okres * 2)
    guzek = w.glad(1 - d1 / .22)
    tlo = .25 * w.szum(u * 6, v * 6, _z(p, 8), okres * 6)
    return max(guzek, tlo)


def jaszczurka(u, v, p, okres):
    """Paciorkowate łuski jaszczurki w układzie heksagonalnym, o różnej wielkości."""
    k, h = 4, .866
    najblizsze, wynik = 9., 0.
    rzad0 = m.floor(v * k / h)
    for r in (rzad0 - 1, rzad0, rzad0 + 1):
        przes = .5 * (r % 2)
        for i in range(m.floor(u * k - przes) - 1, m.floor(u * k - przes) + 2):
            d = m.hypot(u * k - (i + .5 + przes), v * k - (r + .5) * h)
            if d < najblizsze:
                promien = .36 + .1 * _h(i, r, _z(p, 9), okres, k)
                najblizsze, wynik = d, (_kopula(d / promien) if d < promien else 0.)
    return wynik


def trawa(u, v, p, okres):
    """Źdźbła trawy: smukłe, lekko wygięte, zwężające się ku górze."""
    wynik = 0.
    k = 6
    i0, j0 = m.floor(u * k), m.floor(v * 1.5)
    for j in (j0 - 1, j0):
        for i in range(i0 - 1, i0 + 2):
            z = _z(p, 10)
            x0 = (i + _h(i, j, z, okres, k)) / k
            y0 = (j + .3 * _h(i, j, z + 1, okres, k)) / 1.5
            t = v - y0
            dlugosc = .9 + .6 * _h(i, j, z + 2, okres, k)
            if not 0 <= t <= dlugosc:
                continue
            wygiecie = (.08 * (_h(i, j, z + 3, okres, k) - .5)) * t * t / dlugosc
            dx = abs(u - x0 - wygiecie)
            szer = .045 * (1 - t / dlugosc) + .006
            wynik = max(wynik, (1 - t / dlugosc * .4) * w.glad(1 - dx / szer))
    return wynik


def lisc(u, v, p, okres):
    """Unerwienie liścia: nerw główny i nerwy boczne odchodzące pod kątem."""
    x = (u % 1) - .5
    glowny = w.grzbiet(abs(x), .05)
    boczne = w.grzbiet(abs(((v * 3 - abs(x) * 2.2) % 1) - .5) * .33, .03) * w.glad((.5 - abs(x)) / .1)
    blaszka = .3 * w.szum(u * 5, v * 5, _z(p, 11), okres * 5)
    return max(glowny, .8 * boczne, blaszka)


def liscie(u, v, p, okres):
    """Mozaika zachodzących liści z nerwem głównym."""
    wynik, najwyzszy = 0., -1.
    i0, j0 = m.floor(u * 2), m.floor(v * 2)
    for j in range(j0 - 1, j0 + 2):
        for i in range(i0 - 1, i0 + 2):
            z = _z(p, 12)
            cx = (i + .5 + .3 * (_h(i, j, z, okres, 2) - .5)) / 2
            cy = (j + .5 + .3 * (_h(i, j, z + 1, okres, 2) - .5)) / 2
            kat = 2 * m.pi * _h(i, j, z + 2, okres, 2)
            dx, dy = u - cx, v - cy
            a = dx * m.cos(kat) + dy * m.sin(kat)
            b = -dx * m.sin(kat) + dy * m.cos(kat)
            ksztalt = (a / .48) ** 2 + (b / (.24 * (1 - .5 * a / .48 if abs(a) < .48 else 1))) ** 2
            kolejnosc = _h(i, j, z + 3, okres, 2)
            if ksztalt < 1 and kolejnosc > najwyzszy:
                najwyzszy = kolejnosc
                wynik = .45 + .4 * _kopula(m.sqrt(ksztalt)) + .15 * w.grzbiet(abs(b), .02)
    return wynik


def pumeks(u, v, p, okres):
    """Kamień porowaty: gęsto rozsiane wgłębienia różnej wielkości."""
    d1, _ = w.voronoi(u * 4, v * 4, _z(p, 13), okres * 4)
    d1b, _ = w.voronoi(u * 9, v * 9, _z(p, 14), okres * 9)
    return 1 - .6 * w.glad(1 - d1 / .35) - .4 * w.glad(1 - d1b / .3)


# ---------------------------------------------------------------- mur i bruk

# Proporcje cegły 250 × 65 mm ze spoiną 10 mm: wysokość warstwy ≈ 0,29 długości wozówki.
WARSTWA = .29
SPOINA = .045


def _mur(u, v, p, okres, spoiny_warstwy):
    """Mur ceglany: spoiny pionowe zależne od wiązania, lekko szorstkie lico cegły."""
    k = m.floor(v / WARSTWA)
    y = v / WARSTWA - k
    x = u % 1
    dx = min(min(abs(x - s), 1 - abs(x - s)) for s in spoiny_warstwy(k))
    lico = min(w.glad(dx / SPOINA), w.glad(min(y, 1 - y) * WARSTWA / SPOINA))
    szorstkosc = .9 + .1 * w.szum(u * 8, v * 8, _z(p, 20), okres * 8)
    return lico * szorstkosc


def cegla_wozowkowa(u, v, p, okres):
    """Wiązanie wozówkowe (pospolite): każda warstwa przesunięta o pół cegły."""
    return _mur(u, v, p, okres, lambda k: (.5 * (k % 2),))


def cegla_polska(u, v, p, okres):
    """Wiązanie polskie (gotyckie): w warstwie na przemian wozówka i główka."""
    wozowka = 260 / 390
    przesun = wozowka / 2 - (130 / 390) / 2
    return _mur(u, v, p, okres, lambda k: ((0., wozowka) if k % 2 == 0 else (przesun, przesun + 130 / 390)))


def cegla_angielska(u, v, p, okres):
    """Wiązanie pospolite angielskie: warstwy wozówkowe na przemian z główkowymi."""
    return _mur(u, v, p, okres, lambda k: (0.,) if k % 2 == 0 else (.25, .75))


def cegla_krzyzowa(u, v, p, okres):
    """Wiązanie krzyżowe: jak angielskie, ale co druga warstwa wozówkowa przesunięta o pół cegły."""
    return _mur(u, v, p, okres, lambda k: (0.,) if k % 4 == 0 else ((.5,) if k % 4 == 2 else (.25, .75)))


def cegla_stosowa(u, v, p, okres):
    """Układ stosowy (bez przewiązania): spoiny pionowe w jednej linii."""
    return _mur(u, v, p, okres, lambda k: (0.,))


def kostka_granitowa(u, v, p, okres):
    """Kostka brukowa: rzędy kostek o losowej długości, lekko wypukłe lica."""
    rzad = m.floor(v * 2)
    y = v * 2 - rzad
    podzial = 2 + int(3 * _h(rzad, 0, _z(p, 21), 0))
    przes = _h(rzad, 1, _z(p, 21), 0)
    x = (u * podzial + przes) % 1
    i = m.floor(u * podzial + przes)
    krawedz = min(w.glad(min(x, 1 - x) / .12), w.glad(min(y, 1 - y) / .12))
    kopula = .85 + .15 * _kopula(m.hypot(x - .5, y - .5) * 1.6)
    return krawedz * kopula * (.9 + .1 * _h(i, rzad, _z(p, 22), okres, podzial))


def plyty_chodnikowe(u, v, p, okres):
    """Płyty chodnikowe z fazowanymi krawędziami i drobnym piaskowaniem."""
    x, y = u % 1, v % 1
    faza = min(min(x, 1 - x), min(y, 1 - y))
    return w.ogranicz(faza / .06) * (.93 + .07 * w.szum(u * 10, v * 10, _z(p, 23), okres * 10))


def kamien_dziki(u, v, p, okres):
    """Mur z kamienia łamanego: spłaszczone kamienie w zaprawie."""
    d1, d2 = w.voronoi(u * 2, v * 3.4, _z(p, 24), okres * 2)
    kamien = w.glad((d2 - d1) / .2)
    return kamien * (.7 + .3 * w.szum(u * 3, v * 3, _z(p, 25), okres * 3))


def tynk_baranek(u, v, p, okres):
    """Tynk „baranek”: gęste, nieregularne ziarna."""
    d1, _ = w.voronoi(u * 7, v * 7, _z(p, 26), okres * 7)
    return w.glad(1 - d1 / .42) * (.75 + .25 * w.szum(u * 3, v * 3, _z(p, 27), okres * 3))


def deski(u, v, p, okres):
    """Deski z fugami i usłojeniem; łączenia desek w losowych miejscach."""
    rzad = m.floor(v)
    y = v - rzad
    z = _z(p, 28)
    odl = 9.
    for i in range(m.floor(u) - 1, m.floor(u) + 2):
        # Łączenie w danej podziałce występuje losowo — długość desek jest nieregularna.
        if _h(i, rzad, z, okres) < .45:
            odl = min(odl, abs(u - i - .15 - .7 * _h(i, rzad, z + 1, okres)))
    fuga = min(w.glad(min(y, 1 - y) / .05), w.glad(odl / .05))
    sloje = w.troj(y * 7 + 1.2 * w.szum(u, v * 3, z + 2, okres))
    return fuga * (.8 + .2 * sloje)


def dachowka(u, v, p, okres):
    """Dachówka karpiówka: zaokrąglone dolne krawędzie, każda zachodzi na niższą."""
    rzad = m.floor(v * 2)
    x = (u + .5 * (rzad % 2)) % 1 - .5
    luk = .3 * (2 * x) ** 2   # łuk bez pionowej stycznej na styku dachówek
    t = (v * 2 + luk) % 1
    return w.ogranicz(1 - t) * .85 + .15 * w.glad(min(abs(x) - .5 + .04, 0) / -.04)


# ---------------------------------------------------------------- bieżniki i chwyty

def _blok(x, y, sx, sy, zaokr):
    """Wysokość prostokątnego klocka o połówkach sx, sy (środek w 0, 0) z zaokrąglonymi krawędziami."""
    dx, dy = sx - abs(x), sy - abs(y)
    return w.glad(min(dx, dy) / zaokr) if dx > 0 and dy > 0 else 0.


def bieznik_kierunkowy(u, v, p, okres):
    """Bieżnik kierunkowy „V”: skośne rowki od środka ku barkom i rowek środkowy."""
    x = (u % 1) - .5
    skos = (v * 2 + 1.4 * abs(x)) % 1
    rowek_v = w.glad(min(skos, 1 - skos) / .12)
    rowek_srodek = w.glad(abs(x) / .05)
    return min(rowek_v, rowek_srodek)


def bieznik_terenowy(u, v, p, okres):
    """Bieżnik terenowy: duże przestawne klocki z szerokimi rowkami samooczyszczającymi."""
    rzad = m.floor(v * 1.5)
    y = v * 1.5 - rzad - .5
    x = (u * 2 + .5 * (rzad % 2)) % 1 - .5
    return _blok(x, y, .3, .32, .06)


def bieznik_zimowy(u, v, p, okres):
    """Bieżnik zimowy: klocki z zygzakowatymi lamelkami (nacięciami)."""
    rzad = m.floor(v * 2)
    y = v * 2 - rzad - .5
    x = (u * 3 + .5 * (rzad % 2)) % 1 - .5
    blok = _blok(x, y, .4, .4, .05)
    zygzak = abs(((y * 3 + .15 * w.troj(x * 4)) % 1) - .5)
    lamelka = w.glad(zygzak / .06) if abs(x) < .36 else 1.
    return blok * lamelka


def bieznik_kostkowy(u, v, p, okres):
    """Bieżnik kostkowy (rower, motocykl terenowy): kostki w szachownicę."""
    i, j = m.floor(u * 2), m.floor(v * 2)
    if (i + j) % 2:
        return 0.
    return _blok(u * 2 - i - .5, v * 2 - j - .5, .36, .36, .12)


def blacha_ryflowana(u, v, p, okres):
    """Blacha ryflowana (łezkowa): wypukłe soczewki naprzemiennie pod ±45°."""
    i, j = m.floor(u * 2), m.floor(v * 2)
    x, y = u * 2 - i - .5, v * 2 - j - .5
    kat = m.pi / 4 if (i + j) % 2 else -m.pi / 4
    a = x * m.cos(kat) + y * m.sin(kat)
    b = -x * m.sin(kat) + y * m.cos(kat)
    return _kopula(m.hypot(a / .42, b / .1))


# ---------------------------------------------------------------- tkaniny

def _nitka(t):
    """Przekrój nitki: pełny łuk o skończonym nachyleniu na brzegu (bez pionowej ściany)."""
    return 1 - (2 * t - 1) ** 4


def _zanurzenie(t):
    """Nitka schodzi pod spód na granicy komórki — wysokość ciągła między komórkami."""
    return w.glad(min(t, 1 - t) / .3)


def dzins(u, v, p, okres):
    """Dżins: splot skośny 3/1 (przekątne prążki) z nierównomierną przędzą."""
    n = 4   # cztery nitki na podziałkę: raport splotu 3/1 domyka się na obwodzie
    i, j = m.floor(u * n), m.floor(v * n)
    fx, fy = u * n - i, v * n - j
    osnowa_na_wierzchu = (i - j) % 4 != 0
    nitka = _nitka(fx) * _zanurzenie(fy) if osnowa_na_wierzchu else _nitka(fy) * _zanurzenie(fx)
    pogrubienie = .85 + .15 * w.szum(u * 2, v * 9, _z(p, 30), okres * 2)
    return (.55 + .45 * nitka) * pogrubienie


def dzianina(u, v, p, okres):
    """Dzianina (oczka lewe/prawe): rzędy łańcuszków w kształcie litery V."""
    i, j = m.floor(u * 3), m.floor(v * 4)
    x, y = u * 3 - i, v * 4 - j
    # Dwie nóżki oczka zbiegające się u dołu; wysokość jak przekrój przędzy.
    d = min(abs((x - .5) - (1 - y) * .32), abs((x - .5) + (1 - y) * .32))
    return w.grzbiet(d, .2) * (.8 + .2 * _nitka(y))


def pikowanie(u, v, p, okres):
    """Pikowanie w romby: wypełnione poduszki i przeszycia."""
    s1, s2 = (u + v) % 1 - .5, (u - v) % 1 - .5
    d = max(abs(s1), abs(s2)) * 2
    return 1 - d ** 6   # płaska poduszka, łagodne zejście do przeszycia


def sztruks(u, v, p, okres):
    """Sztruks: zaokrąglone prążki z krótkim włosem."""
    x = (u * 2) % 1
    return _nitka(x) * (.9 + .1 * w.szum(u * 12, v * 12, _z(p, 31), okres * 12))


def wiklina(u, v, p, okres):
    """Plecionka koszykowa: pasma po trzy, naprzemiennie wzdłuż i w poprzek."""
    i, j = m.floor(u * 2), m.floor(v * 2)
    x, y = u * 2 - i, v * 2 - j
    wzdluz = (i + j) % 2 == 0
    t = (y if wzdluz else x) * 3 % 1
    return _nitka(t) * _zanurzenie(x if wzdluz else y)


# ---------------------------------------------------------------- wykończenia metalu

def aluminium_szlifowane(u, v, p, okres):
    """Szlif liniowy (szczotkowanie): drobne, długie rysy wzdłuż u."""
    y = v * 16
    r = m.floor(y)
    t = w.glad(y - r)
    z = _z(p, 32)
    rysa = (1 - t) * w.hash2(r, 0, z) + t * w.hash2(r + 1, 0, z)
    zmiennosc = w.szum(u * 2, v * 16, z + 1, okres * 2)
    return .3 + .5 * rysa * (.6 + .4 * zmiennosc) + .2 * w.hash2(m.floor(v * 64), 1, z)


def perlage(u, v, p, okres):
    """Szlif perłowy (perlage): nachodzące koła z drobnymi rowkami, jak w zegarmistrzostwie."""
    # -inf, nie -1: dla v < 0 numery wierszy są ujemne i każde koło przegrywałoby z wartownikiem —
    # w 0.9.0 połowa ściany (współrzędne ujemne) wychodziła przez to gładka.
    najwyzszy, wynik = -m.inf, 0.
    for j in range(m.floor(v * 2) - 1, m.floor(v * 2) + 2):
        for i in range(m.floor(u * 2) - 1, m.floor(u * 2) + 2):
            cx, cy = (i + .5) / 2, (j + .5) / 2
            r = m.hypot(u - cx, v - cy)
            # Później nałożone koło przykrywa wcześniejsze: kolejność wierszami, potem kolumnami.
            kolejnosc = j * 100000 + (i % (2 * okres) if okres else i)
            if r < .4 and kolejnosc > najwyzszy:
                najwyzszy = kolejnosc
                wynik = .5 + .5 * m.cos(2 * m.pi * r / .05)
    return wynik


def frez_kulowy(u, v, p, okres):
    """Ślady frezu kulistego: muszelki między przejściami i drobne znaki posuwu."""
    y = (v * 3) % 1 - .5
    luk = m.sqrt(max(0., .25 - y * y)) / .5
    posuw = .06 * w.troj(u * 12)
    return w.ogranicz(luk - posuw)


def piaskowanie(u, v, p, okres):
    """Piaskowanie: gęste, płytkie wżery."""
    d1, _ = w.voronoi(u * 10, v * 10, _z(p, 33), okres * 10)
    return .6 + .4 * w.glad(d1 / .45) - .15 * w.szum(u * 4, v * 4, _z(p, 34), okres * 4)


KATALOG = {
    QT_TRANSLATE_NOOP('SurfaceStudio', 'Leathers and nature'): [('waz', QT_TRANSLATE_NOOP('SurfaceStudio', 'Snakeskin')), ('krokodyl', QT_TRANSLATE_NOOP('SurfaceStudio', 'Crocodile leather')), ('bydleca', QT_TRANSLATE_NOOP('SurfaceStudio', 'Cowhide (grain side)')),
                       ('strus', QT_TRANSLATE_NOOP('SurfaceStudio', 'Ostrich leather')), ('jaszczurka', QT_TRANSLATE_NOOP('SurfaceStudio', 'Lizard scales')), ('trawa', QT_TRANSLATE_NOOP('SurfaceStudio', 'Grass')),
                       ('lisc', QT_TRANSLATE_NOOP('SurfaceStudio', 'Leaf venation')), ('liscie', QT_TRANSLATE_NOOP('SurfaceStudio', 'Leaves')), ('pumeks', QT_TRANSLATE_NOOP('SurfaceStudio', 'Porous stone'))],
    QT_TRANSLATE_NOOP('SurfaceStudio', 'Masonry and paving'): [('cegla_wozowkowa', QT_TRANSLATE_NOOP('SurfaceStudio', 'Brick — stretcher bond')), ('cegla_polska', QT_TRANSLATE_NOOP('SurfaceStudio', 'Brick — Flemish (Polish) bond')),
                   ('cegla_angielska', QT_TRANSLATE_NOOP('SurfaceStudio', 'Brick — English bond')), ('cegla_krzyzowa', QT_TRANSLATE_NOOP('SurfaceStudio', 'Brick — English cross bond')),
                   ('cegla_stosowa', QT_TRANSLATE_NOOP('SurfaceStudio', 'Brick — stack bond')), ('kostka_granitowa', QT_TRANSLATE_NOOP('SurfaceStudio', 'Granite setts')),
                   ('plyty_chodnikowe', QT_TRANSLATE_NOOP('SurfaceStudio', 'Paving slabs')), ('kamien_dziki', QT_TRANSLATE_NOOP('SurfaceStudio', 'Rubble stone')),
                   ('tynk_baranek', QT_TRANSLATE_NOOP('SurfaceStudio', 'Textured render (“lamb” plaster)')), ('deski', QT_TRANSLATE_NOOP('SurfaceStudio', 'Boards')), ('dachowka', QT_TRANSLATE_NOOP('SurfaceStudio', 'Beaver-tail roof tiles'))],
    QT_TRANSLATE_NOOP('SurfaceStudio', 'Treads and grips'): [('bieznik_kierunkowy', QT_TRANSLATE_NOOP('SurfaceStudio', 'Directional “V” tread')), ('bieznik_terenowy', QT_TRANSLATE_NOOP('SurfaceStudio', 'Off-road tread')),
                          ('bieznik_zimowy', QT_TRANSLATE_NOOP('SurfaceStudio', 'Winter tread with sipes')), ('bieznik_kostkowy', QT_TRANSLATE_NOOP('SurfaceStudio', 'Block tread')),
                          ('blacha_ryflowana', QT_TRANSLATE_NOOP('SurfaceStudio', 'Chequer plate (teardrop)'))],
    QT_TRANSLATE_NOOP('SurfaceStudio', 'Fabrics'): [('dzins', QT_TRANSLATE_NOOP('SurfaceStudio', 'Denim (3/1 twill)')), ('dzianina', QT_TRANSLATE_NOOP('SurfaceStudio', 'Knit')), ('pikowanie', QT_TRANSLATE_NOOP('SurfaceStudio', 'Diamond quilting')),
                ('sztruks', QT_TRANSLATE_NOOP('SurfaceStudio', 'Corduroy')), ('wiklina', QT_TRANSLATE_NOOP('SurfaceStudio', 'Basket weave'))],
    QT_TRANSLATE_NOOP('SurfaceStudio', 'Metal finishes'): [('aluminium_szlifowane', QT_TRANSLATE_NOOP('SurfaceStudio', 'Brushed aluminium')), ('perlage', QT_TRANSLATE_NOOP('SurfaceStudio', 'Perlage (pearl grain)')),
                           ('frez_kulowy', QT_TRANSLATE_NOOP('SurfaceStudio', 'Ball-end mill marks')), ('piaskowanie', QT_TRANSLATE_NOOP('SurfaceStudio', 'Sandblasted'))],
}

FUNKCJE = {k: globals()[k] for grupa in KATALOG.values() for k, _ in grupa}
