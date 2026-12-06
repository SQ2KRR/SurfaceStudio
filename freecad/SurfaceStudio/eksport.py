# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Minimalny 3MF Core: jeden obiekt siatkowy, jednostki mm, bez dodatków producenta."""
import struct
import zipfile
import os
from pathlib import Path
try:
    from .komunikaty import Blad, QT_TRANSLATE_NOOP
except ImportError:
    from komunikaty import Blad, QT_TRANSLATE_NOOP

def stl_do_3mf(stl,cel):
    punkty=[]; indeks={}; sciany=[]
    with open(stl,'rb') as f:
        f.read(80); n=struct.unpack('<I',f.read(4))[0]
        if n>400000: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Mesh limit exceeded.'))
        for _ in range(n):
            d=struct.unpack('<12fH',f.read(50)); t=[]
            for i in (3,6,9):
                p=d[i:i+3]
                if p not in indeks: indeks[p]=len(punkty); punkty.append(p)
                t.append(indeks[p])
            sciany.append(t)
    cel=Path(cel); tmp=cel.with_suffix('.tmp3mf')
    try:
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
            z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/></Relationships>')
            with z.open('3D/3dmodel.model','w') as f:
                def pisz(s): f.write(s.encode('utf-8'))
                pisz('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="pl-PL" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><object id="1" type="model"><mesh><vertices>')
                for x,y,z0 in punkty: pisz(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z0:.9g}"/>')
                pisz('</vertices><triangles>')
                for a,b,c in sciany: pisz(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>')
                pisz('</triangles></mesh></object></resources><build><item objectid="1"/></build></model>')
        os.replace(tmp,cel)
    finally:
        if tmp.exists(): tmp.unlink()
