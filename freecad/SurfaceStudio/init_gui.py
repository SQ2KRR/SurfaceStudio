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
    ToolTip = jezyki.tr(QT_TRANSLATE_NOOP('SurfaceStudio', 'Knurling and face textures for 3D printing'))
    Icon = os.path.join(os.path.dirname(__file__), 'ikona.svg')
    PASEK = 'Surface Studio'   # nazwa własna paska — identyfikator, nie tłumaczymy

    def Initialize(self):
        from . import surface_panel
        # Stare polecenie zostaje zarejestrowane dla pasków zapisanych przez wcześniejsze wersje.
        Gui.addCommand('SurfaceStudio_Generator', surface_panel.Polecenie())
        for nazwa, polecenie in surface_panel.POLECENIA.items():
            Gui.addCommand(nazwa, polecenie)
        self.appendToolbar(self.PASEK, list(surface_panel.POLECENIA))
        self.appendMenu('Surface Studio', list(surface_panel.POLECENIA))

    def Activated(self):
        # Podpisy pod ikonami tylko na naszym pasku — bez zmiany ustawień całego FreeCAD.
        try:
            from PySide import QtCore, QtWidgets
            for pasek in Gui.getMainWindow().findChildren(QtWidgets.QToolBar):
                if pasek.objectName() == self.PASEK or pasek.windowTitle() == self.PASEK:
                    pasek.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        except Exception:
            pass   # brak podpisów nie może zablokować środowiska

    def GetClassName(self):
        return 'Gui::PythonWorkbench'


Gui.addWorkbench(SurfaceStudioWorkbench())
