# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Tłumaczenia interfejsu: standardowy mechanizm Qt/FreeCAD (pliki TS → QM).

Domyślnie obowiązuje język FreeCAD (Gui.addLanguagePath + Gui.updateLocale). Ręczny wybór
w Opcje → Język ładuje własny QTranslator i omija tłumacza FreeCAD tylko dla tekstów
Surface Studio. Brak tłumaczenia → tekst angielski (źródłowy). Nowy język: dodaj plik
resources/translations/SurfaceStudio_<kod>.ts (instrukcja w dokumentacja/TLUMACZENIA.md)
— bez zmian w kodzie generatora.
"""
from pathlib import Path

from .komunikaty import KONTEKST

TLUMACZENIA = Path(__file__).resolve().parent / 'resources' / 'translations'
# Nazwy języków w ich własnym zapisie — nie tłumaczymy ich.
JEZYKI = {
    'en': 'English', 'pl': 'Polski', 'de': 'Deutsch', 'fr': 'Français', 'it': 'Italiano', 'es': 'Español',
    'pt-PT': 'Português', 'pt-BR': 'Português (Brasil)', 'cs': 'Čeština', 'sk': 'Slovenčina',
    'uk': 'Українська', 'ru': 'Русский', 'nl': 'Nederlands', 'zh-CN': '简体中文', 'ja': '日本語', 'ko': '한국어',
}
_wlasny = None   # QTranslator wybranego ręcznie języka; None = język FreeCAD


def nazwa_jezyka(kod):
    """Nazwa w zapisie danego języka; dla języka spoza JEZYKI pytamy QLocale."""
    if kod in JEZYKI:
        return JEZYKI[kod]
    try:
        from PySide import QtCore
        return QtCore.QLocale(kod.replace('-', '_')).nativeLanguageName() or kod
    except Exception:
        return kod


def dostepne_jezyki():
    """[(kod, nazwa)]: angielski i każdy skompilowany plik QM — nowy język nie wymaga zmian w kodzie."""
    kody = sorted(p.stem[len('SurfaceStudio_'):] for p in TLUMACZENIA.glob('SurfaceStudio_*.qm'))
    return [(kod, nazwa_jezyka(kod)) for kod in ['en', *kody]]


def wybrany_jezyk():
    try:
        from PySide import QtCore
        return str(QtCore.QSettings('SurfaceStudio', 'Panel').value('jezyk', '') or '')
    except Exception:
        return ''


def zainstaluj():
    """Wołane z init_gui: rejestracja katalogu QM w FreeCAD i ewentualny ręczny wybór języka."""
    global _wlasny
    import FreeCADGui as Gui
    Gui.addLanguagePath(str(TLUMACZENIA))
    Gui.updateLocale()
    kod = wybrany_jezyk()
    if not kod:
        return
    from PySide import QtCore
    _wlasny = QtCore.QTranslator()
    if kod != 'en':
        _wlasny.load(str(TLUMACZENIA / f'SurfaceStudio_{kod}.qm'))


def ustaw_tlumacza(tlumacz):
    """Dla testów i narzędzi: jawny QTranslator (None = mechanizm Qt aplikacji)."""
    global _wlasny
    _wlasny = tlumacz


def kod_jezyka():
    kod = wybrany_jezyk()
    if kod:
        return kod
    try:
        from PySide import QtCore
        return QtCore.QLocale().name().replace('_', '-')
    except ImportError:
        return 'en'


def translate(kontekst, tekst):
    """Katalog Qt, następnie uzupełnienia wydania, na końcu tekst angielski."""
    kod = kod_jezyka()
    if kod == 'en':
        return tekst
    if _wlasny is not None:
        wynik = _wlasny.translate(kontekst, tekst) or tekst
    else:
        try:
            from PySide import QtCore
            wynik = QtCore.QCoreApplication.translate(kontekst, tekst)
        except ImportError:
            wynik = tekst
    if wynik == tekst and kontekst == KONTEKST:
        from .tlumaczenia_wydania import uzupelnij
        wynik = uzupelnij(kod, tekst)
    return wynik


def tr(tekst):
    """Tekst bez literału (np. etap postępu z procesu roboczego, nazwa wzoru z katalogu)."""
    wynik=translate(KONTEKST, tekst)
    if wynik==tekst:
        from .wzory_ornamenty import TLUMACZENIA as starsze
        from .wzory_p11m import TLUMACZENIA as aktualne
        from .wzory_p12 import TLUMACZENIA as p12
        from .wzory_p12_w2 import TLUMACZENIA as w2
        from .wzory_p12_w3 import TLUMACZENIA as w3
        from .opisy import NAPISY_STRUKTUR
        nowe = {**NAPISY_STRUKTUR, **starsze, **aktualne, **p12, **w2, **w3}
        if tekst in nowe:
            kod=wybrany_jezyk()
            try:
                from PySide import QtCore
                if kod=='pl' or (not kod and QtCore.QLocale().language()==QtCore.QLocale.Polish):
                    return nowe[tekst]
            except ImportError:
                pass
    return wynik


def tekst_bledu(e):
    """Komunikat wyjątku w języku interfejsu; Blad niesie szablon i parametry osobno."""
    szablon = getattr(e, 'szablon', None)
    if szablon is None:
        return str(e)
    try:
        return translate(KONTEKST, szablon).format(*e.argumenty)
    except (IndexError, KeyError, ValueError):
        return str(e)   # uszkodzone tłumaczenie (np. brak {0}) nie może ukryć błędu


def tekst_procesu(wiersz):
    """Ostatni wiersz stderr procesu roboczego: JSON {szablon, argumenty} albo zwykły tekst."""
    import json
    try:
        d = json.loads(wiersz)
        return translate(KONTEKST, d['szablon']).format(*d.get('argumenty', []))
    except (ValueError, KeyError, TypeError, IndexError):
        return wiersz
