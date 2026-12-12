# SPDX-License-Identifier: MIT
"""Wykrywanie Pythona i odczyt rzeczywistej diagnostyki silnika 3MF."""
import json
import os
import shutil
import sys
from pathlib import Path


def rejestr_windows():
    if os.name != 'nt':
        return []
    import winreg as r
    wynik=[]
    for ul in (r.HKEY_CURRENT_USER,r.HKEY_LOCAL_MACHINE):
        for widok in (0,r.KEY_WOW64_64KEY,r.KEY_WOW64_32KEY):
            try:
                with r.OpenKey(ul,r'Software\Python\PythonCore',0,r.KEY_READ|widok) as klucz:
                    for i in range(r.QueryInfoKey(klucz)[0]):
                        wersja=r.EnumKey(klucz,i)
                        try:
                            with r.OpenKey(klucz,wersja+r'\InstallPath') as p:
                                try: exe=r.QueryValueEx(p,'ExecutablePath')[0]
                                except OSError: exe=str(Path(r.QueryValueEx(p,'')[0])/'python.exe')
                                wynik.append(exe)
                        except OSError: pass
            except OSError: pass
    return wynik


def kandydaci(zapisany='', katalog_cad='', *, dom=None, env=None):
    dom=Path.home() if dom is None else Path(dom)
    env=os.environ if env is None else env
    nazwy=('python.exe',) if os.name=='nt' else ('python3','python')
    pod='Scripts' if os.name=='nt' else 'bin'
    sciezki=[zapisany]
    srodowiska=[dom/'SurfaceStudio-venv',dom/'SurfaceStudio-P11d-venv',env.get('VIRTUAL_ENV'),env.get('CONDA_PREFIX')]
    # P12: typowe miejsca środowisk conda/mamba, pyenv i uv (najnowsze wersje najpierw); tylko odczyt katalogów.
    for baza in ('miniforge3','mambaforge','miniconda3','anaconda3'):
        srodowiska.append(dom/baza)
        srodowiska.extend(sorted((dom/baza/'envs').glob('*'),reverse=True) if (dom/baza/'envs').is_dir() else ())
    for katalog in (dom/'.pyenv'/'versions',dom/'.local'/'share'/'uv'/'python',
                    Path(env.get('APPDATA',''))/'uv'/'python' if env.get('APPDATA') else None):
        if katalog is not None and katalog.is_dir():
            srodowiska.extend(sorted(katalog.glob('*'),reverse=True))
    srodowiska+=[sys.prefix,katalog_cad]
    for k in srodowiska:
        if k:
            for n in nazwy: sciezki.extend((Path(k)/pod/n,Path(k)/'bin'/n,Path(k)/n))
    sciezki.extend(shutil.which(n,path=env.get('PATH','')) for n in nazwy)
    if os.name=='nt':
        for v in ('313','312','311','314','310'):
            if env.get('LOCALAPPDATA'):
                sciezki.append(Path(env['LOCALAPPDATA'])/'Programs'/'Python'/('Python'+v)/'python.exe')
            if env.get('ProgramFiles'):
                sciezki.append(Path(env['ProgramFiles'])/('Python'+v)/'python.exe')
    elif sys.platform=='darwin':
        sciezki.extend(Path(x) for x in ('/opt/homebrew/bin/python3','/usr/local/bin/python3'))
        sciezki.extend(sorted(Path('/Library/Frameworks/Python.framework/Versions').glob('3.*/bin/python3'),reverse=True))
    sciezki.extend(rejestr_windows())
    wynik=[]; znane=set()
    for x in sciezki:
        if not x: continue
        p=Path(x).absolute(); k=os.path.normcase(str(p))
        if k not in znane and p.is_file() and p.name.lower() in ('python.exe','python','python3','python3.10','python3.11','python3.12','python3.13','python3.14') and 'windowsapps' not in k.lower():
            znane.add(k); wynik.append(str(p))
    return wynik[:24]


def odczytaj_probe(kod,wyjscie,blad):
    try:
        d=json.loads(wyjscie)
        if not isinstance(d,dict) or not isinstance(d.get('bledy'),list): raise ValueError('Nieprawidłowy raport')
        if kod==0 and d.get('gotowy') is True and d.get('proba_3mf') is True and not any(e.get('wymagana') for e in d['bledy']):
            return True,'Python '+str(d.get('python','?'))+'; 3MF: OK',d
        opis='; '.join(str(e.get('biblioteka','?'))+': '+str(e.get('opis','')) for e in d['bledy'] if e.get('wymagana'))
        return False,opis or 'Próba 3MF niezaliczona (kod '+str(kod)+').',d
    except (ValueError,TypeError,AttributeError):
        return False,(blad.strip() or wyjscie.strip() or 'Brak raportu (kod '+str(kod)+').')[-3000:],None


def polecenia_windows(wymagania):
    plik=str(wymagania).replace("'","''")
    return ('py -3.13 -m venv "$env:USERPROFILE\\SurfaceStudio-venv"\n'
            '& "$env:USERPROFILE\\SurfaceStudio-venv\\Scripts\\python.exe" -m pip install -r '+"'"+plik+"'")
