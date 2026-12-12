# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Środowisko Surface Studio: rejestracja tłumaczeń, poleceń, paska i menu (bez obliczeń przy starcie)."""
import os
import FreeCADGui as Gui
from PySide.QtCore import QT_TRANSLATE_NOOP

from . import jezyki

jezyki.zainstaluj()   # katalog plików QM + ewentualny ręczny wybór języka (tanie, bez wczytywania modułów panelu)


class SurfaceStudioWorkbench(Gui.Workbench):
    MenuText = 'Surface Studio'
    ToolTip = jezyki.translate('SurfaceStudio', QT_TRANSLATE_NOOP('SurfaceStudio', 'Knurling and face textures for 3D printing'))
    Icon = os.path.join(os.path.dirname(__file__), 'ikona.svg')
    PASEK = 'Surface Studio'   # nazwa własna paska — identyfikator, nie tłumaczymy

    def Initialize(self):
        from .kontrola_instalacji import sprawdz
        sprawdz()
        from . import surface_panel
        # Stare polecenie zostaje zarejestrowane dla pasków zapisanych przez wcześniejsze wersje.
        Gui.addCommand('SurfaceStudio_Generator', surface_panel.Polecenie())
        for nazwa, polecenie in surface_panel.POLECENIA.items():
            Gui.addCommand(nazwa, polecenie)
        from .struktury.polecenie_struktur import PolecenieStruktur
        Gui.addCommand('SurfaceStudio_Structures', PolecenieStruktur())
        self.appendMenu('Surface Studio', list(surface_panel.POLECENIA) + ['SurfaceStudio_Structures'])

    def Activated(self):
        from . import surface_panel
        from PySide import QtWidgets
        # Usuwamy z widoku także zapamiętany pasek poprzedniej wersji.
        for pasek in Gui.getMainWindow().findChildren(QtWidgets.QToolBar):
            if pasek.objectName() == self.PASEK or pasek.windowTitle() == self.PASEK:
                pasek.hide()
        surface_panel.pokaz_panel()

    def Deactivated(self):
        from . import surface_panel
        surface_panel.ukryj_panel()

    def GetClassName(self):
        return 'Gui::PythonWorkbench'


Gui.addWorkbench(SurfaceStudioWorkbench())
