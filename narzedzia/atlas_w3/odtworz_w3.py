# SPDX-License-Identifier: MIT
"""Odtwarza dokładnie pięć przetestowanych plików źródłowych W3."""
import ast,base64,hashlib,json,lzma,sys
from pathlib import Path
SUMA='f77243ae35307252c530b35b481e07248f3b81db77cdb292ca2830a2ed1f6f59'
BLOBY={
 'buduj_w3.py':'2608bda72ab55b6ae78a310745b96b2b24c04158',
 'generuj_atlas_w3.py':'8e78803a23f8eb1dc4938e517dbd217dad2637d6',
 'integruj_w3.py':'dd65b32651c14c79c519d0403a7c9110dd3e55e7',
 'test_w3.py':'2dbacf20b40dabd7a0e3d211f35900b741b5adaf',
 'wzory_p12_w3.py':'d492985b563f18a9e5ff970c04d0fc2235aeaa13',
}
def odtworz(cel):
    cel=Path(cel)
    kod=b''.join(Path(__file__).with_name('W3_zrodla.xz.b64').read_bytes().split())
    if len(kod)!=13136: raise ValueError('Niezgodna długość źródeł.')
    d=lzma.decompress(base64.b64decode(kod,validate=True),memlimit=128*1024*1024)
    if len(d)!=26969 or hashlib.sha256(d).hexdigest()!=SUMA: raise ValueError('Niezgodna suma źródeł.')
    f=json.loads(d)
    if set(f)!=set(BLOBY): raise ValueError('Niezgodne nazwy.')
    for n,s in f.items():
        b=s.encode('utf-8')
        if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=BLOBY[n]: raise ValueError(n)
        ast.parse(s,filename=n)
    cel.mkdir(parents=True,exist_ok=False)
    for n,s in f.items(): (cel/n).write_bytes(s.encode('utf-8'))
if __name__=='__main__': odtworz(sys.argv[1])
