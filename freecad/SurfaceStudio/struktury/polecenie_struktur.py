# SPDX-License-Identifier: MIT
"""Polecenie workbencha; biblioteki geometryczne pozostają w podprocesie."""
import json
from pathlib import Path
from PySide import QtCore, QtWidgets
import FreeCAD as App
import FreeCADGui as Gui


if __package__:
    from ..jezyki import tr as _t
else:
    def _t(s): return QtCore.QCoreApplication.translate('SurfaceStudio',s)


class PolecenieStruktur:
    def GetResources(self):
        return {'MenuText':_t('Spatial structures'),'ToolTip':_t('Create or edit multicolour spatial structures'),
                'Pixmap':str(Path(__file__).parent.parent/'ikona.svg')}

    def IsActive(self): return True

    def Activated(self):
        from ..surface_panel import pokaz_panel
        pokaz_panel().pokaz_struktury(zaznaczenie=True)

    def utworz_panel(self, rodzic=None, *, samodzielne=False):
        """Buduje panel w głównym oknie; bez pytania o interpreter przy otwarciu."""
        from .panel_struktur import PanelStruktur
        from .formularz_struktur import KOLOR_PODLOZA
        from .dokument_struktur import stan, zapisz, odtworz_formularz, sprawdz_trwaly, sprawdz_wiazanie, ZNACZNIK
        from .zrodlo_struktur import pobierz, sprawdz_zrodlo
        import Mesh
        doc=App.ActiveDocument
        ex=[] if samodzielne or doc is None else Gui.Selection.getSelectionEx()
        grupy=[x.Object for x in ex if not x.SubElementNames and getattr(x.Object,'TypStruktury','')==ZNACZNIK and x.Object.TypeId=='App::DocumentObjectGroup']
        grupa=grupy[0] if len(grupy)==1 else None
        zrodlo=None; aktualizuj=False
        try:
            if len(grupy)>1: raise ValueError(_t('Select only one structure.'))
            if grupa:
                sprawdz_trwaly(grupa)
                zapis=json.loads(grupa.ParametryJSON)
                stare=zapis.get('zrodlo') if zapis.get('schemat')==3 else None
                if len(ex)==2:
                    x=next(x for x in ex if x.Object.Name!=grupa.Name)
                    if len(x.SubElementNames)!=1 or x.Object.Document.Name!=doc.Name or stare is None:
                        raise ValueError(_t('Select a linked structure and one face of its source.'))
                    zrodlo=pobierz(doc,x.Object.Name,x.SubElementNames[0])
                    sprawdz_wiazanie(grupa,stare,zrodlo,aktualizuj=True)
                    if zrodlo!=stare:
                        odpowiedz=QtWidgets.QMessageBox.question(Gui.getMainWindow(),'Surface Studio',
                            _t('Update the structure using selected face {0}? The previous result will be replaced only after successful generation and confirmation.').format(zrodlo['sciana']))
                        if odpowiedz!=QtWidgets.QMessageBox.Yes: return
                        aktualizuj=True
                elif len(ex)==1:
                    zrodlo=stare
                    if zrodlo is not None: sprawdz_zrodlo(doc,zrodlo)
                else: raise ValueError(_t('Select a linked structure and one face of its source.'))
            elif any(x.SubElementNames for x in ex):
                if len(ex)!=1 or len(ex[0].SubElementNames)!=1 or ex[0].Object.Document.Name!=doc.Name:
                    raise ValueError(_t('Select exactly one supported face.'))
                zrodlo=pobierz(doc,ex[0].Object.Name,ex[0].SubElementNames[0])
        except Exception as e:
            QtWidgets.QMessageBox.warning(Gui.getMainWindow(),'Surface Studio',str(e)); return
        pref=App.ParamGet('User parameter:BaseApp/Preferences/Mod/SurfaceStudio')
        exe=pref.GetString('StructuresPython','')
        from .konfiguracja_p11l import KonfiguracjaSilnika
        def dokument():
            try: return doc if doc is not None and App.getDocument(doc.Name) is doc else None
            except Exception: return None
        class Okno(PanelStruktur):
            def sprawdz_kontekst(self):
                d=dokument()
                if d is None and (doc is not None or zrodlo is not None):
                    raise ValueError(_t('Original document is no longer available.'))
                if zrodlo is not None: sprawdz_zrodlo(d,zrodlo)
            def przygotuj_zadanie(self,dane):
                if zrodlo is None: return dane
                if 'rodzaj' in zrodlo:
                    dane=dict(dane,wymiary=zrodlo['wymiary'])
                return {'schemat':3,'zadanie':dane,'zrodlo':zrodlo}
            def wstaw_wynik(self):
                try:
                    self.wymagaj_aktualnego(); self.sprawdz_kontekst()
                    d=dokument()
                    if d is None: raise ValueError(_t('Original document is no longer available.'))
                    cz,raport=self.gotowy.odbierz()
                    g=zapisz(d,cz,self.dane_gotowe,Mesh.Mesh,self.poprzedni,aktualizuj_zrodlo=aktualizuj,raport=raport)
                    self.poprzedni=stan(g)
                    self.info.setText(_t('Result inserted into document.'))
                except Exception as e: self.info.setText(str(e))
        try:
            if grupa:
                sprawdz_trwaly(grupa)
            okno=Okno(exe,dokument,Mesh.Mesh,rodzic or Gui.getMainWindow()); okno.poprzedni=stan(grupa) if grupa else None
            okno.konfiguracja_silnika=KonfiguracjaSilnika(okno,pref,App.getHomePath())
            okno.powiazany_ze_zrodlem=zrodlo is not None or grupa is not None
            if grupa:
                r,w,p,o=odtworz_formularz(json.loads(grupa.ParametryJSON))
                if any(abs(x)>1000 for x in o['faza']): raise ValueError(_t('Saved options are not editable in this panel.'))
                okno.rodzaj.setCurrentIndex(okno.rodzaj.findData(r))
                for k,v in w.items(): okno.ew[k].setValue(v)
                for k,v in p.items(): okno.ep[k].setValue(v)
                okno.profil.setCurrentIndex(okno.profil.findData(o['profil']))
                for e,v in zip(okno.faza,o['faza']): e.setValue(v)
                okno.limit.setValue(o['limit']); okno.maks_skala.setValue(o.get('maks_skala',1.))
                okno.kat.setValue(o['kat']); okno.cale.setChecked(o['cale']); okno.kolory=list(o['paleta'])+([KOLOR_PODLOZA] if len(o['paleta'])==3 else []); okno.odswiez_kolory()
                r=json.loads(getattr(grupa,'RaportWynikuJSON','{}') or '{}')
                if 'dopasowanie_limitu' in r:
                    d=r['dopasowanie_limitu']; okno.info.setText(_t('Previous actual pitch: {0:.3f} mm (scale {1:.3f}).').format(d['wzor_uzyty']['podzialka'],d['skala']))
            if zrodlo is not None:
                okno.rodzaj.setCurrentIndex(okno.rodzaj.findData(zrodlo.get('rodzaj','plytka')))
                okno.rodzaj.setEnabled(False); okno.wymiary.hide()
                okno.setWindowTitle('Surface Studio — '+_t('Selected source face')+' '+zrodlo['nazwa']+'/'+zrodlo['sciana'])
                # Wymiary formularza są ignorowane przez zadanie ze źródłem.
            return okno
        except Exception as e: QtWidgets.QMessageBox.warning(Gui.getMainWindow(),'Surface Studio',str(e))
