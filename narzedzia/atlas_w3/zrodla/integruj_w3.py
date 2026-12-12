# SPDX-License-Identifier: MIT
"""Nałożenie W3 na dokładne wydanie W2; zachowuje wszystkie kontrolki i silniki."""
from pathlib import Path
import shutil,sys,ast

def integruj(mod, zrodla):
    mod=Path(mod); zrodla=Path(zrodla)
    def zmien(n,a,b):
        p=mod/n; s=p.read_text(encoding='utf-8'); assert s.count(a)==1,(n,a)
        s=s.replace(a,b); ast.parse(s) if p.suffix=='.py' else None; p.write_text(s,encoding='utf-8')
    shutil.copyfile(zrodla/'wzory_p12_w3.py',mod/'wzory_p12_w3.py')
    with (mod/'wzory.py').open('a',encoding='utf-8') as f: f.write('''
# W3: siedem rodzin atlasu A01. Dotychczasowe identyfikatory pozostają bez zmian.
if __package__:
    from . import wzory_p12_w3
else:
    import wzory_p12_w3
FUNKCJE_WZOROW.update(wzory_p12_w3.FUNKCJE)
_wlasne=KATALOG.pop('Custom')
for _g,_w in wzory_p12_w3.KATALOG.items():
    KATALOG[_g]=[(k,en) for k,en,pl in _w]
KATALOG['Custom']=_wlasne
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)
PROBKI.update(wzory_p12_w3.PROBKI)
OKRESY_PODGLADU.update(wzory_p12_w3.OKRESY_PODGLADU)
''')
    zmien('jezyki.py','        from .opisy import NAPISY_STRUKTUR','        from .wzory_p12_w3 import TLUMACZENIA as w3\n        from .opisy import NAPISY_STRUKTUR')
    zmien('jezyki.py','**p12, **w2}','**p12, **w2, **w3}')
    with (mod/'opisy.py').open('a',encoding='utf-8') as f:f.write('''
# W3: opisy nowych rodzin, także przy pracy poza GUI.
if __package__:
    from .wzory_p12_w3 import OPISY as _opisy_w3
else:
    from wzory_p12_w3 import OPISY as _opisy_w3
OPISY.update(_opisy_w3)
''')
    zmien('zadanie.py','    for slownik in (t3, t2, t1):','    from .wzory_p12_w2 import TLUMACZENIA as t4\n    from .wzory_p12_w3 import TLUMACZENIA as t5\n    for slownik in (t5, t4, t3, t2, t1):')
    zmien('zadanie.py',"WERSJA = '1.2.0-beta.3-w2'","WERSJA = '1.2.0-beta.3-w3'")
    zmien('kontrola_instalacji.py',"'wzory_p11m.py','wzory_p12.py'","'wzory_p11m.py','wzory_p12.py','wzory_p12_w2.py','wzory_p12_w3.py'")
    zmien('kontrola_instalacji.py','    if braki:\n', '''    if (katalog/'wzory_p12_w3.py').is_file():
        if __package__:
            from .wzory_p12_w3 import NAZWY, ROZMIAR
        else:
            from wzory_p12_w3 import NAZWY, ROZMIAR
        for k in NAZWY:
            n='ornamenty_p12_w3/'+k+'.bin'; p=katalog/n
            if not p.is_file() or p.stat().st_size!=ROZMIAR**2: braki.append(n)
    if braki:
''')
    zmien('../../package.xml','161 patterns','182 patterns'); zmien('../../package.xml','1.2.0-beta.3-w2','1.2.0-beta.3-w3')
if __name__=='__main__': integruj(sys.argv[1],Path(__file__).parent)
