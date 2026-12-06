# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Ostrzeżenia technologiczne druku 3D — informują, nie zmieniają geometrii.

Progi to proponowane wartości startowe do prób, nie normy. Właściwe
wartości trzeba potwierdzić wydrukiem próbek dla danej drukarki i materiału.
"""
try:
    from . import moletowanie, wzory
    from .komunikaty import Komunikat, QT_TRANSLATE_NOOP
except ImportError:
    import moletowanie
    import wzory
    from komunikaty import Komunikat, QT_TRANSLATE_NOOP

# Kod profilu (zapisywany w ustawieniach) → parametry; nazwy wyświetlane w NAZWY_PROFILI.
PROFILE = {
    'brak': None,
    'fdm_04_020': dict(dysza=.4, warstwa=.2, zywica=False),
    'fdm_04_012': dict(dysza=.4, warstwa=.12, zywica=False),
    'fdm_025_010': dict(dysza=.25, warstwa=.1, zywica=False),
    'fdm_06_030': dict(dysza=.6, warstwa=.3, zywica=False),
    'msla_005': dict(dysza=.05, warstwa=.05, zywica=True),
}
NAZWY_PROFILI = {
    'brak': QT_TRANSLATE_NOOP('SurfaceStudio', 'No warnings'),
    'fdm_04_020': QT_TRANSLATE_NOOP('SurfaceStudio', 'FDM — 0.4 mm nozzle, 0.2 mm layer'),
    'fdm_04_012': QT_TRANSLATE_NOOP('SurfaceStudio', 'FDM — 0.4 mm nozzle, 0.12 mm layer'),
    'fdm_025_010': QT_TRANSLATE_NOOP('SurfaceStudio', 'FDM — 0.25 mm nozzle, 0.1 mm layer'),
    'fdm_06_030': QT_TRANSLATE_NOOP('SurfaceStudio', 'FDM — 0.6 mm nozzle, 0.3 mm layer'),
    'msla_005': QT_TRANSLATE_NOOP('SurfaceStudio', 'Resin (MSLA) — 0.05 mm pixel, 0.05 mm layer'),
}


def ostrzezenia(p, nazwa_profilu):
    """Lista komunikatów dla parametrów p i wybranego profilu drukarki."""
    profil = PROFILE.get(nazwa_profilu)
    if not profil:
        return []
    wynik = []
    for regula in (_wysokosc, _podzialka, _szczegol, _zab, _scianka, _podciecie):
        wynik.extend(regula(p, profil))
    return wynik


def _wysokosc(p, profil):
    if float(p.get('amplituda', 0)) < profil['warstwa']:
        return [Komunikat(QT_TRANSLATE_NOOP('SurfaceStudio', 'The relief is lower than the layer height: it may disappear on horizontal surfaces.'))]
    return []


def _podzialka(p, profil):
    minimalna = (2 if profil['zywica'] else 2.5) * profil['dysza']
    if float(p.get('podzialka', 99)) < minimalna:
        return [Komunikat(QT_TRANSLATE_NOOP('SurfaceStudio', 'Pitch below {0:.2f} mm (≈{1:.1f}× nozzle/pixel): neighbouring teeth may merge.'),
                          minimalna, minimalna / profil['dysza'])]
    return []


def _szczegol(p, profil):
    """Wzory z drobnym szczegółem (wzory.PROBKI): rowek zajmuje ok. dwa kroki siatki, czyli 2·p/k.

    Dla zwykłych wzorów (k = 8) wystarcza reguła podziałki powyżej; tu chodzi o wzory, których
    podgląd 2D wygląda dobrze przy każdej podziałce, a wydruk — dopiero przy dużo większej."""
    k = wzory.probki(p)
    if k <= wzory.PROBKI_DOMYSLNE:
        return []
    szczegol = 2 * float(p.get('podzialka', 99)) / k
    if szczegol >= profil['dysza']:
        return []
    return [Komunikat(QT_TRANSLATE_NOOP('SurfaceStudio', 'The finest details of this pattern are about {0:.2f} mm — smaller than the nozzle/pixel ({1:.2f} mm). For this printer use a pitch of at least {2:.1f} mm.'),
                      szczegol, profil['dysza'], profil['dysza'] * k / 2)]


def zalecana_podzialka(p, nazwa_profilu, domyslna=1.):
    """Podziałka startowa dla wzoru: domyślna, a dla wzorów z drobnym szczegółem taka, by rowek (≈ 2·p/k)
    był co najmniej tak szeroki jak dysza; bez profilu — tak gęsta siatka na podziałkę jak dla zwykłych wzorów."""
    k = wzory.probki(p)
    if k <= wzory.PROBKI_DOMYSLNE:
        return domyslna
    profil = PROFILE.get(nazwa_profilu)
    minimalna = profil['dysza'] * k / 2 if profil else domyslna * k / wzory.PROBKI_DOMYSLNE
    return round(min(30., max(domyslna, minimalna)), 1)


def _zab(p, profil):
    """Szerokość zęba w połowie wysokości — dla moletów, gdzie profil znamy dokładnie."""
    if p.get('wzor') not in moletowanie.TYPY or profil['zywica']:
        return []
    try:
        punkty, teoretyczna = moletowanie.zbuduj_profil(
            float(p['podzialka']), float(p['amplituda']), float(p.get('kat_zeba', 90)),
            float(p.get('asymetria', moletowanie.TYPY[p['wzor']][3])))
    except (ValueError, KeyError):
        return []
    h = punkty[1][1]
    szer_polowy = float(p['podzialka']) * (1 - (punkty[1][0] + (1 - punkty[-2][0])) / 2)
    if h > 0 and szer_polowy < profil['dysza']:
        return [Komunikat(QT_TRANSLATE_NOOP('SurfaceStudio', 'At half height the tooth is about {0:.2f} mm wide — less than the nozzle; consider a larger pitch or a smaller tooth angle.'), szer_polowy)]
    return []


def _scianka(p, profil):
    if p.get('kierunek') != 'wklesly' or p.get('ksztalt') not in ('walec', 'plytka'):
        return []
    pozostala = ((float(p['szerokosc']) - float(p.get('otwor', 0))) / 2 if p['ksztalt'] == 'walec'
                 else float(p['grubosc'])) - float(p['amplituda'])
    if pozostala < 2 * profil['dysza']:
        return [Komunikat(QT_TRANSLATE_NOOP('SurfaceStudio', 'Only {0:.2f} mm of material remains under the grooves — less than two extrusion lines.'), pozostala)]
    return []


def _podciecie(p, profil):
    kat = float(p.get('pochylenie', 0))
    if not kat:
        return []
    if p.get('ksztalt') in ('walec', 'stozek'):
        return [Komunikat(QT_TRANSLATE_NOOP('SurfaceStudio', 'Undercut: print with the axis vertical — the undercut walls are then vertical and need no supports.'))]
    if p.get('ksztalt') == 'plytka' and abs(kat) > 45 - (5 if profil['zywica'] else 0):
        return [Komunikat(QT_TRANSLATE_NOOP('SurfaceStudio', 'A {0:.0f}° undercut on a flat-lying plate creates an overhang; print the plate on its side or with supports.'), abs(kat))]
    return []
