# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Komunikaty silnika niezależne od języka (proces roboczy nie ma Qt).

Tekst źródłowy jest angielski i oznaczony QT_TRANSLATE_NOOP — lupdate wyciąga go do plików
TS, a panel tłumaczy go dopiero przy wyświetleniu (jezyki.tekst_bledu). Parametry są
przekazywane osobno ({0}, {1}…), więc tłumaczenie nie zależy od liczb w komunikacie.
"""
KONTEKST = 'SurfaceStudio'


def QT_TRANSLATE_NOOP(kontekst, tekst):
    """Znacznik dla lupdate (nazwa wymagana przez narzędzie); w działaniu zwraca tekst bez zmian."""
    return tekst


class Blad(ValueError):
    """Błąd z szablonem do tłumaczenia; str() daje wersję angielską (dzienniki, testy)."""

    def __init__(self, szablon, *argumenty):
        self.szablon, self.argumenty = szablon, argumenty
        super().__init__(szablon.format(*argumenty))

    def jako_slownik(self):
        return dict(szablon=self.szablon, argumenty=[a if isinstance(a, (int, float)) else str(a) for a in self.argumenty])


class PrzekroczonyLimit(Blad):
    """Siatka przekroczyła limit trójkątów — silnik łapie go i dopasowuje ustawienia zamiast przerywać."""


class Komunikat:
    """Ostrzeżenie lub informacja z szablonem do tłumaczenia (nie wyjątek)."""

    def __init__(self, szablon, *argumenty):
        self.szablon, self.argumenty = szablon, argumenty

    def __str__(self):
        return self.szablon.format(*self.argumenty)

    def __repr__(self):
        return f'Komunikat({str(self)!r})'
