# SPDX-License-Identifier: MIT
"""Natywny wybór ścian pod pełną siatką reliefu, bez globalnego filtra FreeCAD."""

def _tekst(pl, en):
    from .jezyki import kod_jezyka, translate
    return pl if kod_jezyka().split('-')[0] == 'pl' else translate('SurfaceStudio', en)


ZNACZNIK = 'SurfaceStudioPrzepuscKlikW4'


def koniec_bryly(zrodlo):
    """Nie odsłaniaj starej operacji PartDesign po dodaniu np. kolejnej kieszeni."""
    rodzic = getattr(zrodlo, 'getParentGeoFeatureGroup', lambda: None)()
    if rodzic is not None and rodzic.isDerivedFrom('PartDesign::Body'):
        koniec = rodzic.Tip
        if koniec is not None and hasattr(koniec, 'Shape'):
            return koniec
    return zrodlo


def przepusc(widok, wlacz):
    """Wyłącznie gałąź siatki. Zaznaczanie z drzewa pozostaje dostępne do eksportu."""
    from pivy import coin
    korzen = widok.RootNode
    for i in range(korzen.getNumChildren()):
        wezel = korzen.getChild(i)
        if str(wezel.getName()) == ZNACZNIK and isinstance(wezel, coin.SoPickStyle):
            if not wlacz:
                korzen.removeChild(i)
            return
    if wlacz:
        styl = coin.SoPickStyle()
        styl.setName(ZNACZNIK)
        styl.style.setValue(coin.SoPickStyle.UNPICKABLE)
        styl.setOverride(True)
        korzen.insertChild(styl, 0)


def odtworz_filtr(obj):
    """Węzły Coin nie są zapisywane w FCStd. Zachowaj widoczność zapisaną przez użytkownika."""
    widok = getattr(obj, 'ViewObject', None)
    if widok is None:
        return
    wlacz = bool(getattr(obj, 'DostepDoScian', False) and getattr(obj, 'Zrodlo', None))
    try:
        przepusc(widok, wlacz)
    except Exception as blad:
        import FreeCAD as App
        App.Console.PrintWarning('Surface Studio — brak filtra wyboru. '+str(blad)+'\n')
        if wlacz:
            widok.Visibility = False
        return False
    return True


def ustaw_widok(obj):
    zrodlo = getattr(obj, 'Zrodlo', None)
    if zrodlo is None or getattr(obj, 'ViewObject', None) is None:
        return
    cel = koniec_bryly(zrodlo)
    edycja = getattr(obj, 'DostepDoScian', False)
    filtr = odtworz_filtr(obj)
    if cel.Name != zrodlo.Name:
        # Wynik z poprzedniego etapu zasłoniłby nową operację.
        obj.ViewObject.Visibility = False
        cel.ViewObject.Visibility = True
        return
    cel.ViewObject.Visibility = bool(edycja or not obj.Aktywny)
    obj.ViewObject.Visibility = bool(obj.Aktywny and (not edycja or filtr))


def przelacz(obj, wlacz):
    """Przełącz istniejący relief bez ponownego generowania lub modyfikacji bryły."""
    if not getattr(obj, 'Zrodlo', None):
        raise ValueError(_tekst('Brak bryły źródłowej reliefu.', 'The relief has no source solid.'))
    doc = obj.Document
    doc.openTransaction('Surface Studio — dostęp do ścian')
    try:
        obj.DostepDoScian = wlacz
        ustaw_widok(obj)
        doc.recompute()
        doc.commitTransaction()
    except Exception:
        doc.abortTransaction()
        odtworz_filtr(obj)
        raise


def problem_eksportu(obj):
    """Przy dodawaniu operacji poprzedni Chamfer może zachować ten sam podpis."""
    if not hasattr(obj, 'Zrodlo'):
        return ''
    zrodlo = obj.Zrodlo
    if zrodlo is None:
        return _tekst('Brak bryły źródłowej. Sprawdź powiązanie reliefu.', 'Source solid missing. Check the relief link.')
    if koniec_bryly(zrodlo).Name != zrodlo.Name:
        return _tekst('Bryła ma nowszą operację. W menu reliefu wybierz „Przelicz na końcu Body”.', 'The Body has a newer operation. Choose “Rebuild on Body tip” in the relief menu.')
    if getattr(obj, 'Nieaktualny', False):
        return _tekst('Bryła uległa zmianie. Przed eksportem zaktualizuj relief.', 'The solid has changed. Update the relief before export.')
    return ''
