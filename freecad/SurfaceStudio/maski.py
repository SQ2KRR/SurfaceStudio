# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Obszary wzoru na ścianie: strefy, maska z obrazu, maska ze szkicu, gładki pas wokół otworów.

Współrzędne znormalizowane (un, vn) w [0, 1] to zakres parametrów (u, v) ściany — na walcu
un biegnie po obwodzie, vn wzdłuż osi. Maska daje t ∈ [0, 1]: 1 = wzór, 0 = gładko albo
drugi wzór (płynne przejście). Wszystko liczone w procesie roboczym, bez Qt i FreeCAD.
"""
import math as m
from collections import defaultdict

if __package__:
    from . import wzory
    from .komunikaty import Blad, QT_TRANSLATE_NOOP
else:
    import wzory
    from komunikaty import Blad, QT_TRANSLATE_NOOP

MAKS_STREF = 16
MAKS_PUNKTOW_SZKICU = 20000


# ---------------------------------------------------------------- walidacja (wołana z silnik.parametry)

def sprawdz(p):
    """Błąd przy nieprawidłowych danych stref i masek — także z importowanych zestawów."""
    strefy = p.get('strefy') or []
    if not isinstance(strefy, list) or len(strefy) > MAKS_STREF:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Zones: at most {0}.'), MAKS_STREF)
    for s in strefy:
        _sprawdz_strefe(s)
    if p.get('maska') is not None:
        _sprawdz_rastr(p['maska'], 'maska')
    if p.get('maska_szkic') is not None:
        _sprawdz_szkic(p['maska_szkic'])
    for klucz, gora in (('margines_otworow', 100.), ('maska_przejscie', 50.)):
        if klucz in p and not (isinstance(p[klucz], (int, float)) and 0 <= float(p[klucz]) <= gora):
            raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Parameter {0}: 0–{1:g} mm.'), klucz, gora)


def _liczba(x, lo, hi):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and m.isfinite(x) and lo <= x <= hi


def _sprawdz_strefe(s):
    if not isinstance(s, dict):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid zone description.'))
    u0, u1, v0, v1 = (s.get(k, d) for k, d in (('u0', 0.), ('u1', 1.), ('v0', 0.), ('v1', 1.)))
    if not all(_liczba(x, 0., 1.) for x in (u0, u1, v0, v1)) or u0 >= u1 or v0 >= v1:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Zone: ranges 0–100%, start lower than end.'))
    if not _liczba(s.get('pas', .05), 0., .5):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Zone: fade 0–50%.'))
    if s.get('wzor') and s['wzor'] not in wzory.WZORY:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Zone: unknown pattern.'))
    if 'amplituda' in s and not _liczba(s['amplituda'], 0., 10.):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Zone: height 0–10 mm.'))


def _sprawdz_rastr(r, nazwa):
    try:
        w, h, d = r
    except (TypeError, ValueError):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid image mask or map.')) from None
    if not (type(w) is int and type(h) is int and 2 <= w <= 256 and 2 <= h <= 256 and isinstance(d, list)
            and len(d) == w * h and all(_liczba(a, 0., 1.) for a in d)):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid image mask or map.'))


def _sprawdz_szkic(s):
    if not isinstance(s, dict):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid sketch mask.'))
    for k in ('baza', 'ex', 'ey'):
        if not (isinstance(s.get(k), list) and len(s[k]) == 3 and all(_liczba(x, -1e7, 1e7) for x in s[k])):
            raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid placement of the mask sketch.'))
    wiel = s.get('wielokaty')
    if not isinstance(wiel, list) or not wiel:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The sketch mask has no closed contours.'))
    if sum(len(w) for w in wiel) > MAKS_PUNKTOW_SZKICU:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The sketch mask has too many points.'))
    for w in wiel:
        if not (isinstance(w, list) and len(w) >= 3 and all(isinstance(q, list) and len(q) == 2
                                                           and all(_liczba(x, -1e7, 1e7) for x in q) for q in w)):
            raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid contour in the sketch mask.'))


# ---------------------------------------------------------------- otwory

def krawedzie_otworow(t, pts, w, krawedzie_brzegu):
    """Krawędzie pętli brzegu ściany w krótszych niż połowa najdłuższej pętli (otwory).

    Zewnętrzny brzeg płaskiej ściany jest najdłuższy; na walcu oba okręgi brzegowe mają tę
    samą długość, więc żaden nie zostanie uznany za otwór, a mały otwór w ścianie — tak."""
    rodzic = {}

    def korzen(i):
        while rodzic.setdefault(i, i) != i:
            rodzic[i] = rodzic[rodzic[i]]
            i = rodzic[i]
        return i
    for a, b in krawedzie_brzegu:
        rodzic[korzen(a)] = korzen(b)
    dlugosc = defaultdict(float)
    wierzcholki = defaultdict(set)
    for a, b in krawedzie_brzegu:
        k = korzen(a)
        dlugosc[k] += m.dist(pts[a], pts[b])
        wierzcholki[k] |= {a, b}
    if len(dlugosc) < 2:
        return set()
    najdl = max(dlugosc.values())
    otwory = {k for k, d in dlugosc.items() if d < .5 * najdl}
    return [(a, b) for a, b in krawedzie_brzegu if korzen(a) in otwory]


def _odl_odcinek(q, a, b):
    d = [b[k] - a[k] for k in range(3)]
    dd = sum(x * x for x in d)
    s = min(max(sum((q[k] - a[k]) * d[k] for k in range(3)) / dd, 0.), 1.) if dd > 0 else 0.
    return m.dist(q, [a[k] + s * d[k] for k in range(3)])


def odleglosci_do_odcinkow(punkty, odcinki):
    """Odległość euklidesowa punktów 3D od najbliższego odcinka (numpy, pętla po odcinkach).

    Odległość po krawędziach siatki (Dijkstra) zawyża dystans o ~10% przy ukośnych ścieżkach —
    pas wokół otworu byłby węższy niż zadany."""
    try:
        import numpy as np
    except ImportError:   # numpy jest częścią FreeCAD; wariant czysty — wolniejszy, ten sam wynik
        return [min(_odl_odcinek(q, a, b) for a, b in odcinki) for q in punkty]
    P = np.asarray(punkty, float)
    wynik = np.full(len(P), np.inf)
    for a, b in odcinki:
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        s = np.clip((P - a) @ d / max(float(d @ d), 1e-300), 0., 1.)
        wynik = np.minimum(wynik, np.linalg.norm(P - a - s[:, None] * d, axis=1))
    return wynik.tolist()


# ---------------------------------------------------------------- maski

def probka(rastr, un, vn):
    """Wartość mapy (dwuliniowo) w punkcie znormalizowanym; wiersz 0 to góra obrazu (vn = 1)."""
    w, h, d = rastr
    x = min(max(un, 0.), 1.) * (w - 1)
    y = (1 - min(max(vn, 0.), 1.)) * (h - 1)
    i, j = min(int(x), w - 2), min(int(y), h - 2)
    a, b = x - i, y - j
    return ((1 - a) * (1 - b) * d[j * w + i] + a * (1 - b) * d[j * w + i + 1]
            + (1 - a) * b * d[(j + 1) * w + i] + a * b * d[(j + 1) * w + i + 1])


def maska_szkicu(punkty, opis):
    """t ∈ [0, 1] dla punktów 3D: rzut na płaszczyznę szkicu, wnętrze konturów (reguła parzystości),
    płynne przejście o szerokości opis['przejscie'] mm wzdłuż granicy."""
    try:
        import numpy as np
    except ImportError:
        return _maska_szkicu_czysta(punkty, opis)
    P = np.asarray(punkty, float) - np.asarray(opis['baza'], float)
    x, y = P @ np.asarray(opis['ex'], float), P @ np.asarray(opis['ey'], float)
    wewnatrz = np.zeros(len(P), bool)
    odl = np.full(len(P), np.inf)
    for wiel in opis['wielokaty']:
        W = np.asarray(wiel, float)
        A, B = W, np.roll(W, -1, 0)
        for (ax, ay), (bx, by) in zip(A, B):
            przecina = ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / np.where(by != ay, by - ay, 1e-300) + ax)
            wewnatrz ^= przecina
            dx, dy = bx - ax, by - ay
            s = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-300), 0, 1)
            odl = np.minimum(odl, np.hypot(x - ax - s * dx, y - ay - s * dy))
    znak = np.where(wewnatrz, 1., -1.)
    if opis.get('odwroc'):
        znak = -znak
    szer = max(float(opis.get('przejscie', 1.)), 1e-6)
    t = np.clip(.5 + znak * odl / szer, 0., 1.)
    return (t * t * (3 - 2 * t)).tolist()


def _maska_szkicu_czysta(punkty, opis):
    """Ta sama maska bez numpy (punkt po punkcie)."""
    baza, ex, ey = opis['baza'], opis['ex'], opis['ey']
    szer = max(float(opis.get('przejscie', 1.)), 1e-6)
    wynik = []
    for q in punkty:
        d = [q[k] - baza[k] for k in range(3)]
        x, y = sum(d[k] * ex[k] for k in range(3)), sum(d[k] * ey[k] for k in range(3))
        wewnatrz, odl = False, m.inf
        for wiel in opis['wielokaty']:
            for (ax, ay), (bx, by) in zip(wiel, wiel[1:] + wiel[:1]):
                if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                    wewnatrz = not wewnatrz
                odl = min(odl, _odl_odcinek((x, y, 0), (ax, ay, 0), (bx, by, 0)))
        znak = (1 if wewnatrz else -1) * (-1 if opis.get('odwroc') else 1)
        t = min(max(.5 + znak * odl / szer, 0.), 1.)
        wynik.append(t * t * (3 - 2 * t))
    return wynik


def wartosc_stref(strefy, un, vn):
    """[(strefa, waga)] stref obejmujących punkt; waga z płynnym brzegiem strefy."""
    wynik = []
    for s in strefy:
        u0, u1, v0, v1 = s.get('u0', 0.), s.get('u1', 1.), s.get('v0', 0.), s.get('v1', 1.)
        if not (u0 <= un <= u1 and v0 <= vn <= v1):
            continue
        pas = max(float(s.get('pas', .05)), 1e-6)
        waga = 1.
        for d, krawedz in ((un - u0, u0 > 0), (u1 - un, u1 < 1), (vn - v0, v0 > 0), (v1 - vn, v1 < 1)):
            if krawedz:
                waga *= wzory.glad(d / pas)
        if waga > 0:
            wynik.append((s, waga))
    return wynik


def wysokosc(u, v, p, okres, vn, un, t_maski):
    """Wysokość względna (w jednostkach amplitudy p) z uwzględnieniem stref i maski."""
    if p.get('wzor') == wzory.wzory_p12.OBRAZ_SCIANA and p.get('mapa') and not p.get('strefy'):
        # Obraz raz na całą ścianę: współrzędne znormalizowane ściany, proporcje obrazu zachowane.
        h = wzory.wzory_p12.obraz_w_kaflu(p, un, vn)
        return h * t_maski if t_maski is not None else h
    if p.get('strefy'):
        h = 0.
        for s, waga in wartosc_stref(p['strefy'], un, vn):
            ps = dict(p, wzor=s.get('wzor') or p['wzor'])
            skala = float(s.get('amplituda', p['amplituda'])) / max(p['amplituda'], 1e-9)
            h = max(h, waga * skala * wzory.relief(u, v, ps, okres, vn))
        return h * t_maski if t_maski is not None else h
    if t_maski is None:
        return wzory.relief(u, v, p, okres, vn)
    if p.get('wzor2'):
        # Maska rozdziela dwa wzory (płynne przejście), zamiast stałego mieszania.
        h1 = wzory.relief(u, v, dict(p, wzor2=''), okres, vn)
        h2 = wzory.relief(u, v, dict(p, wzor=p['wzor2'], wzor2=''), okres, vn)
        return t_maski * h1 + (1 - t_maski) * h2
    return t_maski * wzory.relief(u, v, p, okres, vn)


def wartosci_masek(p, punkty, un, vn):
    """Wartość maski (obraz × szkic) dla listy punktów albo None, gdy ściana nie ma maski."""
    if p.get('maska') is None and p.get('maska_szkic') is None:
        return None
    t = [1.] * len(punkty)
    if p.get('maska') is not None:
        odwr = bool(p.get('maska_odwroc'))
        t = [ti * ((1 - s) if odwr else s) for ti, s in zip(t, (probka(p['maska'], a, b) for a, b in zip(un, vn)))]
    if p.get('maska_szkic') is not None:
        opis = dict(p['maska_szkic'], przejscie=p.get('maska_przejscie', p['maska_szkic'].get('przejscie', 1.)))
        t = [a * b for a, b in zip(t, maska_szkicu(punkty, opis))]
    return t
