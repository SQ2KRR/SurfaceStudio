# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Moletowanie dokładne — siatka wyrównana do krawędzi zębów.

Regularna siatka próbkująca pole wysokości daje schodki na skośnych
krawędziach zębów i wymaga setek tysięcy trójkątów. Tutaj dzielimy
rozwiniętą powierzchnię na wielokąty, w których wysokość jest funkcją
liniową. Krawędzie zębów, fazy wybiegu i granice stref leżą wtedy
dokładnie na krawędziach trójkątów, a trójkątów jest wielokrotnie mniej.

Rozwinięcie: x — wzdłuż obwodu walca lub szerokości płytki,
z — wzdłuż osi walca lub długości płytki. Pole F(x, z) >= 0 w mm.
Profile oznaczeń DIN 82 są inspiracją (kąt zęba 90°, pochylenie 30°,
podziałka = odległość wierzchołków zębów); nie deklarujemy zgodności.
"""
import math as m
from bisect import bisect_left, bisect_right
from collections import defaultdict

try:
    from . import walidacja, domkniecia, postep
    from .komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP
except ImportError:
    import walidacja, domkniecia, postep
    from komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP

# id: (nazwa, rodziny rowków, łączenie, domyślna asymetria)
# Rodzina 'obwod' to rowki prostopadłe do osi; liczba to kąt rowka względem osi,
# znak + oznacza linię śrubową prawoskrętną.
TYPY = {
    'molet_raa': (QT_TRANSLATE_NOOP('SurfaceStudio', 'RAA — straight, axial'), ('0',), 'jeden', 0.),
    'molet_rbl': (QT_TRANSLATE_NOOP('SurfaceStudio', 'RBL — diagonal, left-hand'), ('-b',), 'jeden', 0.),
    'molet_rbr': (QT_TRANSLATE_NOOP('SurfaceStudio', 'RBR — diagonal, right-hand'), ('+b',), 'jeden', 0.),
    'molet_rge': (QT_TRANSLATE_NOOP('SurfaceStudio', 'RGE — crossed, raised points'), ('+b', '-b'), 'min', 0.),
    'molet_rgv': (QT_TRANSLATE_NOOP('SurfaceStudio', 'RGV — crossed, recessed points'), ('+b', '-b'), 'max', 0.),
    'molet_rke': (QT_TRANSLATE_NOOP('SurfaceStudio', 'RKE — square grid, raised points'), ('0', 'obwod'), 'min', 0.),
    'molet_rkv': (QT_TRANSLATE_NOOP('SurfaceStudio', 'RKV — square grid, recessed points'), ('0', 'obwod'), 'max', 0.),
    'molet_zapadka': (QT_TRANSLATE_NOOP('SurfaceStudio', 'Asymmetric ratchet (3D printing)'), ('0',), 'jeden', .8),
    'molet_kierunkowe': (QT_TRANSLATE_NOOP('SurfaceStudio', 'Directional pyramids (3D printing)'), ('+b', '-b'), 'min', .7),
}
# Asymetria dodatnia: stromy bok zęba po stronie +x. Pochylenie dodatnie przesuwa
# wierzchołki w stronę +x, więc dla tych typów tworzy haczyk (podcięcie) nad stromym bokiem.
TOLERANCJA_CIECIWY = .01   # mm; dopuszczalne odchylenie cięciwy od łuku walca
EPS = 1e-9


# ---------------------------------------------------------------- profil zęba

def zbuduj_profil(podzialka, glebokosc, kat_zeba, asymetria):
    """Profil jednego okresu: lista (s, h), s w [0, 1], h w mm, h(0)=h(1)=0.

    Boki zęba mają kąty od normalnej fi1, fi2 (suma = kąt zęba). Głębokość
    ostrego zęba wynika z geometrii; mniejsza głębokość daje płaski wierzchołek.
    """
    if not 30 <= kat_zeba <= 150:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Tooth angle: 30–150°.'))
    if not -.95 <= asymetria <= .95:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Tooth asymmetry: from −95% to 95%.'))
    if kat_zeba / 2 * (1 + abs(asymetria)) > 85:
        # Bok odchylony od normalnej o 90° i więcej to podcięcie — tego nie da się
        # opisać profilem wysokości; podcięcia daje parametr „pochylenie”.
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The tooth flank exceeds 85° from the normal: reduce the tooth angle or the asymmetry.'))
    fi1 = m.radians(kat_zeba / 2 * (1 + asymetria))
    fi2 = m.radians(kat_zeba / 2 * (1 - asymetria))
    teoretyczna = podzialka / (m.tan(fi1) + m.tan(fi2))
    h = min(glebokosc, teoretyczna)
    if 1 - h / teoretyczna < 1e-3:
        # Płaski wierzchołek węższy niż 0,1% podziałki nie ma znaczenia przy druku,
        # a dwie prawie pokrywające się linie dają numerycznie kłopotliwe paski.
        h = teoretyczna
    bieg1 = h * m.tan(fi1) / podzialka
    bieg2 = h * m.tan(fi2) / podzialka
    punkty = [(0., 0.), (bieg1, h)]
    if h < teoretyczna:
        # Ścięty wierzchołek: zachowujemy kąty boków, skracamy ząb.
        punkty.append((1 - bieg2, h))
    punkty.append((1., 0.))
    return punkty, teoretyczna


def odwroc_profil(punkty, h):
    """Profil rowka (H - P) — do reliefu wgłębnego."""
    return [(s, h - w) for s, w in punkty]


def wartosc_profilu(punkty, s):
    s -= m.floor(s)
    i = max(1, min(len(punkty) - 1, bisect_right([p[0] for p in punkty], s)))
    (s0, h0), (s1, h1) = punkty[i - 1], punkty[i]
    return h0 + (h1 - h0) * (s - s0) / (s1 - s0)


# ---------------------------------------------------------------- rodziny i pole

class Rodzina:
    """Rodzina równoległych rowków: s = ax*x + az*z, profil okresowy w s."""

    def __init__(self, ax, az, profil):
        self.ax, self.az, self.profil = ax, az, profil
        self.zalamania = [s for s, _ in profil[:-1]]

    def s(self, x, z):
        return self.ax * x + self.az * z

    def kawalek(self, x, z):
        """Funkcja liniowa (a, b, c) profilu w okolicy punktu (x, z)."""
        s = self.s(x, z)
        n = m.floor(s)
        i = max(1, min(len(self.profil) - 1, bisect_right(self.zalamania + [1.], s - n)))
        (s0, h0), (s1, h1) = self.profil[i - 1], self.profil[i]
        k = (h1 - h0) / (s1 - s0)
        return (k * self.ax, k * self.az, h0 - k * (n + s0))

    def wartosci_linii(self, s_min, s_max):
        """Wartości s wszystkich linii załamań w przedziale."""
        wynik = []
        for n in range(m.floor(s_min), m.floor(s_max) + 1):
            wynik.extend(n + b for b in self.zalamania if s_min < n + b < s_max)
        return wynik


def funkcja_kawalkowa(wezly):
    """Węzły (t, wartość) funkcji kawałkami liniowej; poza zakresem stała."""
    def wartosc(t):
        if t <= wezly[0][0]:
            return wezly[0][1]
        if t >= wezly[-1][0]:
            return wezly[-1][1]
        i = bisect_right([w[0] for w in wezly], t)
        (t0, v0), (t1, v1) = wezly[i - 1], wezly[i]
        return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return wartosc


def rampa(dlugosc, h, wybieg, od=0., do=1., pas=.05):
    """Ograniczenie wysokości wzdłuż jednej osi: wybieg przy brzegach i strefa.

    Zwraca węzły funkcji kawałkami liniowej min(rampy) przyciętej do [0, h].
    Liniowe rampy dają fazę o stałym kącie — tak wygląda wybieg moletu
    po fazowaniu toczonego detalu.
    """
    liniowe = [(0., h)]
    if wybieg > 0:
        liniowe += [(h / wybieg, 0.), (-h / wybieg, h * dlugosc / wybieg)]
    if od > 0 or do < 1:
        szer = min(pas, (do - od) / 2) * dlugosc
        if od > 0:
            liniowe.append((h / szer, -h * od * dlugosc / szer))
        if do < 1:
            liniowe.append((-h / szer, h * do * dlugosc / szer))
    if len(liniowe) == 1:
        return [(0., h), (dlugosc, h)]
    return _obwiednia_1d(liniowe, dlugosc, h)


def _obwiednia_1d(liniowe, dlugosc, h):
    def f(t):
        return max(0., min(h, min(a * t + b for a, b in liniowe)))
    kandydaci = {0., dlugosc}
    proste = liniowe + [(0., 0.)]
    for i, (a1, b1) in enumerate(proste):
        for a2, b2 in proste[i + 1:]:
            if abs(a1 - a2) > 1e-12:
                t = (b2 - b1) / (a1 - a2)
                if 0 < t < dlugosc:
                    kandydaci.add(t)
    wezly = [(t, f(t)) for t in sorted(kandydaci)]
    # Usuwamy węzły współliniowe, aby nie mnożyć linii cięcia.
    wynik = [wezly[0]]
    for i in range(1, len(wezly) - 1):
        (t0, v0), (t1, v1), (t2, v2) = wynik[-1], wezly[i], wezly[i + 1]
        if abs(v0 + (v2 - v0) * (t1 - t0) / (t2 - t0) - v1) > 1e-9:
            wynik.append(wezly[i])
    wynik.append(wezly[-1])
    return wynik


class Pole:
    """F(x, z) = min(rampa_z, rampa_x, łączenie(profile rodzin))."""

    def __init__(self, rodziny, laczenie, wezly_z, wezly_x):
        self.rodziny, self.laczenie = rodziny, laczenie
        self.wezly_z, self.wezly_x = wezly_z, wezly_x
        self.rampa_z = funkcja_kawalkowa(wezly_z)
        self.rampa_x = funkcja_kawalkowa(wezly_x) if wezly_x else None

    def __call__(self, x, z):
        h = [wartosc_profilu(r.profil, r.s(x, z)) for r in self.rodziny]
        g = h[0] if self.laczenie == 'jeden' else (min(h) if self.laczenie == 'min' else max(h))
        g = min(g, self.rampa_z(z))
        if self.rampa_x:
            g = min(g, self.rampa_x(x))
        return max(0., g)

    def kawalek_rampy(self, wezly, t, os_x):
        i = max(1, min(len(wezly) - 1, bisect_right([w[0] for w in wezly], t)))
        (t0, v0), (t1, v1) = wezly[i - 1], wezly[i]
        k = (v1 - v0) / (t1 - t0) if t1 > t0 else 0.
        return (k, 0., v0 - k * t0) if os_x else (0., k, v0 - k * t0)

    def kawalki(self, x, z):
        """Funkcje liniowe aktywne w otoczeniu punktu wewnętrznego komórki."""
        rodzin = [r.kawalek(x, z) for r in self.rodziny]
        rampy = [self.kawalek_rampy(self.wezly_z, z, False)]
        if self.wezly_x:
            rampy.append(self.kawalek_rampy(self.wezly_x, x, True))
        return rodzin, rampy


# ---------------------------------------------------------------- geometria 2D

def przytnij(wielokat, a, b, c):
    """Część wielokąta wypukłego, w której a*x + b*z + c <= 0."""
    dl = m.hypot(a, b)
    if dl < 1e-15:
        return list(wielokat) if c <= EPS else []
    a, b, c = a / dl, b / dl, c / dl
    wynik = []
    n = len(wielokat)
    for i in range(n):
        p, q = wielokat[i], wielokat[(i + 1) % n]
        gp = a * p[0] + b * p[1] + c
        gq = a * q[0] + b * q[1] + c
        if gp <= EPS:
            wynik.append(p)
        if (gp < -EPS and gq > EPS) or (gp > EPS and gq < -EPS):
            t = gp / (gp - gq)
            wynik.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return oczysc(wynik)


def oczysc(wielokat):
    """Usuwa powtórzone wierzchołki; wielokąt bez pola zwraca jako pusty."""
    wynik = []
    for p in wielokat:
        if not wynik or abs(p[0] - wynik[-1][0]) + abs(p[1] - wynik[-1][1]) > 1e-10:
            wynik.append(p)
    while len(wynik) > 1 and abs(wynik[0][0] - wynik[-1][0]) + abs(wynik[0][1] - wynik[-1][1]) <= 1e-10:
        wynik.pop()
    return wynik if len(wynik) >= 3 and pole_wielokata(wynik) > 1e-12 else []


def pole_wielokata(w):
    """Pole ze znakiem: dodatnie dla obiegu przeciwnego do ruchu wskazówek zegara."""
    return .5 * sum(w[i - 1][0] * w[i][1] - w[i][0] * w[i - 1][1] for i in range(len(w)))


def potnij(wielokat, a, b, wartosci):
    """Tnie wielokąt prostymi równoległymi a*x + b*z = v (v rosnąco)."""
    kawalki = []
    reszta = wielokat
    for v in wartosci:
        if not reszta:
            break
        lewy = przytnij(reszta, a, b, -v)
        reszta = przytnij(reszta, -a, -b, v)
        if lewy:
            kawalki.append(lewy)
    if reszta:
        kawalki.append(reszta)
    return kawalki


def zakres(wielokat, a, b):
    w = [a * p[0] + b * p[1] for p in wielokat]
    return min(w), max(w)


def obwiednia_dolna(wielokat, funkcje):
    """Podział wielokąta na obszary, gdzie dana funkcja liniowa jest najmniejsza."""
    funkcje = _bez_zdominowanych(wielokat, funkcje)
    if len(funkcje) == 1:
        return [(wielokat, funkcje[0])]
    wynik = []
    for i, fi in enumerate(funkcje):
        czesc = wielokat
        for j, fj in enumerate(funkcje):
            if i != j and czesc:
                czesc = przytnij(czesc, fi[0] - fj[0], fi[1] - fj[1], fi[2] - fj[2])
        if czesc:
            wynik.append((czesc, fi))
    return wynik


def _bez_zdominowanych(wielokat, funkcje):
    """Odrzuca funkcje nie mniejsze od innej w całym wielokącie.

    Funkcje liniowe porównujemy w wierzchołkach — dla wielokąta wypukłego
    to wystarcza. Dzięki temu typowa komórka nie wymaga żadnego cięcia.
    """
    wartosci = [[f[0] * p[0] + f[1] * p[1] + f[2] for p in wielokat] for f in funkcje]
    zostaja = []
    for j in range(len(funkcje)):
        zdominowana = any(
            k != j and all(wk <= wj + 1e-9 for wk, wj in zip(wartosci[k], wartosci[j]))
            and (k < j or any(wk < wj - 1e-9 for wk, wj in zip(wartosci[k], wartosci[j])))
            for k in range(len(funkcje)))
        if not zdominowana:
            zostaja.append(funkcje[j])
    return zostaja


def podziel_komorke(wielokat, pole):
    """Obszary komórki z liniową wysokością."""
    cx = sum(p[0] for p in wielokat) / len(wielokat)
    cz = sum(p[1] for p in wielokat) / len(wielokat)
    rodzin, rampy = pole.kawalki(cx, cz)
    if pole.laczenie != 'max':
        return obwiednia_dolna(wielokat, rodzin + rampy)
    wynik = []
    ujemne = [(-a, -b, -c) for a, b, c in rodzin]
    for czesc, f in obwiednia_dolna(wielokat, ujemne):
        g = (-f[0], -f[1], -f[2])
        wynik.extend(obwiednia_dolna(czesc, [g] + rampy))
    return wynik


# ---------------------------------------------------------------- indeks wierzchołków

class Indeks:
    """Łączy punkty bliższe niż eps; współrzędna x okresowa dla walca.

    Gdzie spotyka się kilka krawędzi zębów i rampa wybiegu, przycinanie
    w arytmetyce zmiennoprzecinkowej rozrzuca jeden punkt na skupisko
    o średnicy ~1e-7 mm. Próg 2e-6 mm scala takie skupiska, a jest
    o rzędy wielkości mniejszy od najmniejszego cechy drukowalnej.
    """

    def __init__(self, okres, eps=2e-6):
        self.okres, self.eps, self.krok = okres, eps, 2e-5
        self.kosze = defaultdict(list)
        self.punkty = []

    def kanoniczny(self, x):
        if not self.okres:
            return x
        x %= self.okres
        return x - self.okres if x > self.okres - self.eps else x

    def id(self, x, z):
        x = self.kanoniczny(x)
        kx, kz = round(x / self.krok), round(z / self.krok)
        for i in (kx - 1, kx, kx + 1):
            for j in (kz - 1, kz, kz + 1):
                for n in self.kosze.get((i, j), ()):
                    px, pz = self.punkty[n]
                    if abs(px - x) <= self.eps and abs(pz - z) <= self.eps:
                        return n
        self.punkty.append((x, z))
        self.kosze[(kx, kz)].append(len(self.punkty) - 1)
        return len(self.punkty) - 1


# ---------------------------------------------------------------- budowa siatki

def geometria_rodzin(typ, p, obwod, okresowy):
    """Kierunki rowków: lista (ax, az, podziałka prostopadła) i opis.

    Na walcu liczba zębów musi być całkowita, inaczej wzór nie domknie się
    na obwodzie — podziałkę korygujemy i raportujemy rzeczywistą wartość.
    """
    _, spec, _, _ = TYPY[typ]
    t, beta = p['podzialka'], m.radians(float(p.get('kat_pochylenia', 30.)))
    if any(r in ('+b', '-b') for r in spec) and not 1 <= m.degrees(beta) <= 60:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Knurl helix angle: 1–60°.'))
    kierunki, opis = [], {}
    for r in spec:
        if r == 'obwod':
            kierunki.append((0., 1 / t, t))
            continue
        kat = {'0': 0., '+b': beta, '-b': -beta}[r]
        tc = t / m.cos(kat)
        if okresowy:
            n = max(3, round(obwod / tc))
            tc = obwod / n
            opis['liczba_zebow'] = n
        opis['podzialka_rzeczywista'] = round(tc * m.cos(kat), 4)
        kierunki.append((1 / tc, -m.tan(kat) / tc, tc * m.cos(kat)))
    return kierunki, opis


def rodziny_typu(typ, p, obwod, okresowy):
    """Rodziny rowków ze wspólną głębokością (ważne dla reliefu wgłębnego)."""
    kierunki, opis = geometria_rodzin(typ, p, obwod, okresowy)
    asym = float(p.get('asymetria', TYPY[typ][3]))
    teoretyczne = [zbuduj_profil(t, 1e9, p['kat_zeba'], asym)[1] for _, _, t in kierunki]
    h = min(min(teoretyczne), p['amplituda'])
    opis['glebokosc_teoretyczna'] = round(min(teoretyczne), 4)
    opis['glebokosc'] = round(h, 4)
    rodziny = [(ax, az, zbuduj_profil(t, h, p['kat_zeba'], asym)[0]) for ax, az, t in kierunki]
    return rodziny, TYPY[typ][2], opis, h


def zbuduj_pole(typ, p, szer, dl, okresowy):
    # Głębokość obliczeniowa nie może być zaokrąglona: rampa niższa od grzbietu
    # choćby o 1e-7 mm tnie ząb na mikroskopijne paski.
    rodziny, laczenie, opis, h = rodziny_typu(typ, p, szer, okresowy)
    wklesly = p['kierunek'] == 'wklesly'
    gotowe = []
    for ax, az, prof in rodziny:
        # Rowek wgłębny: H - P, a łączenie min/max zamienia się rolami.
        gotowe.append(Rodzina(ax, az, odwroc_profil(prof, h) if wklesly else prof))
    if wklesly and laczenie != 'jeden':
        laczenie = 'max' if laczenie == 'min' else 'min'
    marg = p['margines']
    wezly_z = rampa(dl, h, marg, p.get('strefa_od', 0.), p.get('strefa_do', 1.), p.get('strefa_pas', .05))
    wezly_x = None if okresowy else rampa(szer, h, marg)
    if wezly_x == [(0., h), (szer, h)]:
        wezly_x = None
    return Pole(gotowe, laczenie, wezly_z, wezly_x), opis


def dlugosc_cieciwy(promien):
    """Najdłuższa cięciwa łuku o promieniu r przy odchyłce TOLERANCJA_CIECIWY."""
    return 2 * m.sqrt(2 * promien * TOLERANCJA_CIECIWY)


def jedna_skosna(pole):
    return len(pole.rodziny) == 1 and pole.rodziny[0].az != 0


def linie_pomocnicze(szer, promien, pole):
    """Proste x = const ograniczające długość cięciw na walcu.

    Pojedyncze rowki skośne dzielimy liniami z = const (patrz linie_z);
    tu chodzi o zbyt szerokie komórki przy dużej podziałce.
    """
    if not promien or jedna_skosna(pole):
        return []
    najszersza = max(_najwieksza_przerwa(r) / r.ax for r in pole.rodziny if r.ax)
    seg = dlugosc_cieciwy(promien)
    if najszersza <= seg:
        return []
    n = max(8, m.ceil(szer / seg))
    return [szer * i / n for i in range(1, n)]


def _najwieksza_przerwa(rodzina):
    s = rodzina.zalamania + [1.]
    return max(s[i + 1] - s[i] for i in range(len(s) - 1))


def linie_z(dl, promien, pole):
    """Proste z = const: załamania ramp, rowki obwodowe i podział długich rowków skośnych."""
    wartosci = {t for t, _ in pole.wezly_z if 0 < t < dl}
    for r in pole.rodziny:
        if not r.ax:
            wartosci.update(v / r.az for v in r.wartosci_linii(0, dl * r.az))
    if promien and jedna_skosna(pole):
        r = pole.rodziny[0]
        krok = dlugosc_cieciwy(promien) * abs(r.ax / r.az)
        n = max(1, m.ceil(dl / krok))
        wartosci.update(dl * i / n for i in range(1, n))
    return rozrzedz(wartosci, dl)


def linie_x(szer, promien, pole):
    wartosci = set(linie_pomocnicze(szer, promien, pole))
    if pole.wezly_x:
        wartosci.update(t for t, _ in pole.wezly_x if 0 < t < szer)
    return rozrzedz(wartosci, szer)


def rozrzedz(wartosci, koniec, odstep=1e-5):
    """Scala linie cięcia bliższe niż odstep — pasek węższy niż próg scalania
    wierzchołków rozpadłby się niespójnie. Błąd rampy wynosi wtedy < 1e-5 mm."""
    wynik = []
    for v in sorted(wartosci):
        if odstep < v < koniec - odstep and (not wynik or v - wynik[-1] > odstep):
            wynik.append(v)
    return wynik


def potnij_wszystkie(wielokaty, a, b, wartosci):
    """Tnie każdy wielokąt prostymi a*x + b*z = v leżącymi w jego zakresie."""
    wynik = []
    for w in wielokaty:
        lo, hi = zakres(w, a, b)
        wynik.extend(potnij(w, a, b, wartosci[bisect_right(wartosci, lo + EPS):bisect_left(wartosci, hi - EPS)]))
    return wynik


def komorki(szer, dl, pole, promien):
    """Podział prostokąta rozwinięcia na wypukłe komórki z liniową wysokością."""
    wielokaty = potnij([(0., 0.), (szer, 0.), (szer, dl), (0., dl)], 0., 1., linie_z(dl, promien, pole))
    wielokaty = potnij_wszystkie(wielokaty, 1., 0., linie_x(szer, promien, pole))
    for r in pole.rodziny:
        if not r.ax:
            continue
        nowe = []
        for w in wielokaty:
            lo, hi = zakres(w, r.ax, r.az)
            nowe.extend(potnij(w, r.ax, r.az, r.wartosci_linii(lo + EPS, hi - EPS)))
        wielokaty = nowe
    for w in wielokaty:
        yield from podziel_komorke(w, pole)


def oczysc_petle(petla):
    """Usuwa powtórzenia i ostrogi (a, b, a) powstałe po scaleniu wierzchołków."""
    zmiana = True
    while zmiana and len(petla) >= 3:
        zmiana = False
        n = len(petla)
        for i in range(n):
            if petla[i] == petla[(i + 1) % n]:
                del petla[i]
                zmiana = True
                break
            if petla[i] == petla[(i + 2) % n]:
                for k in sorted({(i + 1) % n, (i + 2) % n}, reverse=True):
                    del petla[k]
                zmiana = True
                break
    return petla if len(set(petla)) >= 3 and len(set(petla)) == len(petla) else []


def napraw_t_zlacza(petle, wsp, okres):
    """Wstawia wierzchołki leżące na krawędzi sąsiada (złącza typu T).

    Krawędź u->v bez pary v->u ma po drugiej stronie łańcuch v->...->u
    z wierzchołkami pośrednimi; dopisujemy je, aby siatka była szczelna.
    """
    krawedzie = {(p[i], p[(i + 1) % len(p)]) for p in petle for i in range(len(p))}
    brak = {(u, v) for u, v in krawedzie if (v, u) not in krawedzie}
    if not brak:
        return petle
    nastepne = defaultdict(list)
    for u, v in brak:
        nastepne[u].append(v)
    wynik = []
    for p in petle:
        nowa = []
        for i, u in enumerate(p):
            v = p[(i + 1) % len(p)]
            nowa.append(u)
            if (u, v) in brak:
                nowa.extend(_lancuch(v, u, nastepne, wsp, okres))
        wynik.append(nowa)
    return wynik


def _lancuch(start, cel, nastepne, wsp, okres):
    """Wierzchołki pośrednie łańcucha start->...->cel leżące na odcinku (odwrócone)."""
    ax, az = wsp[start]
    bx, bz = _blisko(wsp[cel], ax, okres)
    dx, dz = bx - ax, bz - az
    dl2 = dx * dx + dz * dz
    droga, biezacy = [], start
    for _ in range(64):
        kandydaci = []
        for n in nastepne.get(biezacy, ()):
            px, pz = _blisko(wsp[n], ax, okres)
            t = ((px - ax) * dx + (pz - az) * dz) / dl2
            odchyl = abs((px - ax) * dz - (pz - az) * dx) / m.sqrt(dl2)
            if odchyl < 1e-6 and t > 1e-9:
                kandydaci.append((t, n))
        if not kandydaci:
            return []
        _, biezacy = min(kandydaci)
        if biezacy == cel:
            return droga[::-1]
        droga.append(biezacy)
    return []


def _blisko(p, x_odn, okres):
    if not okres:
        return p
    return (p[0] + okres * round((x_odn - p[0]) / okres), p[1])


def triangulacja(petla, wsp, okres, dodaj_srodek):
    """Trójkąty wielokąta wypukłego; przy wierzchołkach współliniowych wachlarz od środka."""
    x0 = wsp[petla[0]][0]
    pkt = [_blisko(wsp[i], x0, okres) for i in petla]
    n = len(pkt)
    wspolliniowe = any(
        abs((pkt[i][0] - pkt[i - 1][0]) * (pkt[(i + 1) % n][1] - pkt[i - 1][1])
            - (pkt[i][1] - pkt[i - 1][1]) * (pkt[(i + 1) % n][0] - pkt[i - 1][0])) < 1e-10
        for i in range(n))
    if not wspolliniowe:
        return [(petla[0], petla[i], petla[i + 1]) for i in range(1, n - 1)]
    c = dodaj_srodek(sum(p[0] for p in pkt) / n, sum(p[1] for p in pkt) / n)
    return [(c, petla[i], petla[(i + 1) % n]) for i in range(n)]


def siatka_powierzchni(szer, dl, pole, okresowy, promien):
    """Siatka górnej (bocznej) powierzchni w rozwinięciu: wierzchołki (x, z) i trójkąty."""
    indeks = Indeks(szer if okresowy else 0.)
    okres = szer if okresowy else 0.
    petle = []
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'splitting into cells'), .05)
    for wiel, _ in komorki(szer, dl, pole, promien):
        petla = oczysc_petle([indeks.id(x, z) for x, z in wiel])
        if petla:
            petle.append(petla)
    wsp = indeks.punkty
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'mesh consistency'), .6)
    petle = napraw_t_zlacza(petle, wsp, okres)
    trojkaty = []

    def dodaj_srodek(x, z):
        wsp.append((indeks.kanoniczny(x), z))
        return len(wsp) - 1
    for petla in petle:
        trojkaty.extend(triangulacja(petla, wsp, okres, dodaj_srodek))
    return wsp, trojkaty


# ---------------------------------------------------------------- bryły

def _pochylenie(p):
    return m.tan(m.radians(float(p.get('pochylenie', 0.))))


def walec(p, typ):
    """Walec lub tuleja z moletem na powierzchni zewnętrznej."""
    r, dl, otw = p['szerokosc'] / 2, p['wysokosc'], p['otwor'] / 2
    obwod = m.tau * r
    pole, opis = zbuduj_pole(typ, p, obwod, dl, True)
    _wymagaj_wybiegu(p, pole, opis)
    wsp, trojkaty = siatka_powierzchni(obwod, dl, pole, True, r)
    znak = -1 if p['kierunek'] == 'wklesly' else 1
    tg = _pochylenie(p)
    punkty = []
    for x, z in wsp:
        f = pole(x, z)
        # Podcięcie: przesunięcie styczne proporcjonalne do wysokości; promień
        # jednoznacznie wyznacza F, więc odwzorowanie pozostaje różnowartościowe.
        kat = (x + znak * f * tg) / r
        punkty.append(((r + znak * f) * m.cos(kat), (r + znak * f) * m.sin(kat), z))
    trojkaty = [tuple(t) for t in trojkaty]
    _zamknij_walec(punkty, trojkaty, wsp, dl, otw, r)
    return punkty, trojkaty, opis


def _wymagaj_wybiegu(p, pole, opis):
    if abs(_pochylenie(p)) > 1e-12 and p['margines'] <= 0:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'An undercut needs a run-out at the edges (margin > 0) so that the edge of the solid stays flat.'))


def _krawedzie_brzegu(trojkaty):
    krawedzie = {(t[i], t[(i + 1) % 3]) for t in trojkaty for i in range(3)}
    return [(u, v) for u, v in krawedzie if (v, u) not in krawedzie]


def _zamknij_walec(punkty, trojkaty, wsp, dl, otw, r):
    brzeg = _krawedzie_brzegu(trojkaty)
    dol = [(u, v) for u, v in brzeg if wsp[u][1] < dl / 2]
    gora = [(u, v) for u, v in brzeg if wsp[u][1] >= dl / 2]
    if not otw:
        for krawedzie, z in ((dol, 0.), (gora, dl)):
            srodek = len(punkty)
            punkty.append((0., 0., z))
            trojkaty.extend((srodek, v, u) for u, v in krawedzie)
        return
    n = max(24, m.ceil(m.tau * otw / (2 * m.sqrt(2 * otw * TOLERANCJA_CIECIWY))))
    pierscienie = []
    for z in (0., dl):
        pierscienie.append(list(range(len(punkty), len(punkty) + n)))
        punkty.extend((otw * m.cos(m.tau * k / n), otw * m.sin(m.tau * k / n), z) for k in range(n))
    for krawedzie, wew, dolna in ((dol, pierscienie[0], True), (gora, pierscienie[1], False)):
        trojkaty.extend(_zamek(punkty, krawedzie, wew, dolna))
    b, g = pierscienie
    for k in range(n):
        j = (k + 1) % n
        trojkaty.extend([(b[k], g[k], g[j]), (b[k], g[j], b[j])])


def _petla(krawedzie):
    """Uporządkowana pętla wierzchołków z krawędzi skierowanych."""
    nast = dict(krawedzie)
    if len(nast) != len(krawedzie):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Ambiguous boundary of the knurled surface.'))
    start = krawedzie[0][0]
    petla, v = [start], nast[start]
    while v != start:
        petla.append(v)
        v = nast[v]
        if len(petla) > len(krawedzie):
            raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The boundary of the knurled surface is not a closed loop.'))
    return petla


def _zamek(punkty, krawedzie, wewnetrzny, dolna):
    """Pierścień między zewnętrznym brzegiem a okręgiem otworu (scalanie po kącie)."""
    zew = sorted(_petla(krawedzie), key=lambda i: m.atan2(punkty[i][1], punkty[i][0]) % m.tau)
    wew = wewnetrzny
    kz = [m.atan2(punkty[i][1], punkty[i][0]) % m.tau for i in zew]
    kw = [m.tau * k / len(wew) for k in range(len(wew))]
    wynik, i, j = [], 0, 0
    nz, nw = len(zew), len(wew)
    while i < nz or j < nw:
        nastepny_zew = kz[(i + 1) % nz] + (m.tau if i + 1 >= nz else 0)
        nastepny_wew = kw[(j + 1) % nw] + (m.tau if j + 1 >= nw else 0)
        if j >= nw or (i < nz and nastepny_zew <= nastepny_wew):
            t = (zew[i % nz], zew[(i + 1) % nz], wew[j % nw])
            i += 1
        else:
            t = (zew[i % nz], wew[(j + 1) % nw], wew[j % nw])
            j += 1
        wynik.append(_orientuj(punkty, t, -1 if dolna else 1))
    return wynik


def _orientuj(punkty, t, znak_z):
    a, b, c = (punkty[i] for i in t)
    nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return t if nz * znak_z > 0 else (t[0], t[2], t[1])


def plytka(p, typ):
    """Płytka z moletem na górnej powierzchni."""
    szer, dl, g = p['szerokosc'], p['wysokosc'], p['grubosc']
    pole, opis = zbuduj_pole(typ, p, szer, dl, False)
    _wymagaj_wybiegu(p, pole, opis)
    if p['kierunek'] == 'wklesly' and g - opis['glebokosc'] < .4:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The plate under the knurl grooves is too thin.'))
    wsp, trojkaty = siatka_powierzchni(szer, dl, pole, False, 0.)
    znak = -1 if p['kierunek'] == 'wklesly' else 1
    tg = _pochylenie(p)
    punkty = [(x + znak * pole(x, z) * tg, z, g + znak * pole(x, z)) for x, z in wsp]
    trojkaty = [tuple(t) for t in trojkaty]
    dno = {}

    def id_dna(q):
        if (q[0], q[1]) not in dno:
            dno[(q[0], q[1])] = len(punkty)
            punkty.append((q[0], q[1], 0.))
        return dno[(q[0], q[1])]
    for u, v in _krawedzie_brzegu(trojkaty):
        u0, v0 = id_dna(punkty[u]), id_dna(punkty[v])
        trojkaty.extend([(u0, v0, v), (u0, v, u)])
    # Dno „zamkiem” (domkniecia.py), nie wachlarzem przez całą płytkę.
    trojkaty.extend(tuple(dno[q] for q in t) for t in domkniecia.dno_prostokata(list(dno), szer, dl))
    return (punkty, trojkaty), opis


def generuj(p, limit=400_000):
    """Siatka indeksowana moletu dokładnego: (punkty, trójkąty, opis)."""
    typ = p['wzor']
    if p['ksztalt'] == 'walec':
        punkty, trojkaty, opis = walec(p, typ)
    elif p['ksztalt'] == 'plytka':
        (punkty, trojkaty), opis = plytka(p, typ)
    else:
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Exact knurling: cylinder, sleeve or plate.'))
    if len(trojkaty) > limit:
        raise PrzekroczonyLimit(QT_TRANSLATE_NOOP('SurfaceStudio', 'The knurl needs {0:,} triangles; the limit is {1:,}. Increase the pitch.'), len(trojkaty), limit)
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'topology check'), .9)
    opis['objetosc'] = round(walidacja.sprawdz_topologie(punkty, trojkaty), 3)
    opis['trojkaty'] = len(trojkaty)
    return punkty, trojkaty, opis


# ---------------------------------------------------------------- pole przybliżone

def wysokosc_przyblizona(typ, u, v, p):
    """Pole 0..1 w jednostkach podziałki — dla podglądu, stożka, kuli i ścian.

    Podziałka mierzona po obwodzie, aby wzór domykał się na szwie walca.
    """
    _, spec, laczenie, asym0 = TYPY[typ]
    beta = m.radians(float(p.get('kat_pochylenia', 30.)))
    amp = max(1e-9, float(p.get('amplituda', .5)) / float(p.get('podzialka', 2)))
    prof, teor = _profil_jednostkowy(float(p.get('kat_zeba', 90.)), float(p.get('asymetria', asym0)), amp)
    h = []
    for r in spec:
        s = v if r == 'obwod' else u - v * {'0': 0., '+b': m.tan(beta), '-b': -m.tan(beta)}[r]
        h.append(wartosc_profilu(prof, s))
    g = h[0] if laczenie == 'jeden' else (min(h) if laczenie == 'min' else max(h))
    return max(0., min(1., g / amp))


_PROFILE = {}


def _profil_jednostkowy(kat, asym, amp):
    klucz = (round(kat, 6), round(asym, 6), round(amp, 9))
    if klucz not in _PROFILE:
        _PROFILE[klucz] = zbuduj_profil(1., amp, kat, asym)
    return _PROFILE[klucz]
