# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Niezależny generator zamkniętych siatek STL. Jednostki: mm."""
import math
import struct
import json
import sys
import os
from pathlib import Path

if not __package__:
    # Proces roboczy: katalog dodatku zawsze pierwszy na sys.path. Python uruchomiony z -P,
    # z plikiem ._pth lub PYTHONSAFEPATH nie dodaje katalogu skryptu, a inicjalizacja FreeCAD
    # wstawia na początek katalogi innych dodatków — moduł o tej samej nazwie nie może podmienić naszego.
    _KATALOG = os.path.dirname(os.path.abspath(__file__))
    if sys.path[:1] != [_KATALOG]:
        sys.path.insert(0, _KATALOG)

if __package__:
    from . import wzory, moletowanie, postep, domkniecia
    from .komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP
else:
    import wzory, moletowanie, postep, domkniecia
    from komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP
WZORY = wzory.WZORY
LIMIT = 400_000


def zapisz_dopasowanie(info, nazwa, przed, p):
    """[nazwa ściany, 'podzialka'|'krok', przed, po] — panel układa z tego komunikat po polsku/angielsku."""
    if info is None:
        return
    for klucz, stara in zip(('podzialka', 'krok'), przed):
        if abs(float(p[klucz]) - stara) > 1e-9:
            info.setdefault('dopasowanie', []).append([nazwa, klucz, round(stara, 4), round(float(p[klucz]), 4)])


def dopasuj_bryle(p, liczba_trojkatow):
    """Zamiast odmowy przy limicie: powiększa wzór albo zgrubia siatkę (wzory.zgrub), aż bryła się zmieści.
    Liczba trójkątów rośnie z kwadratem gęstości, więc skalujemy pierwiastkiem nadmiaru (najwyżej 2× na krok)."""
    for _ in range(40):
        liczba = liczba_trojkatow(p)
        if liczba <= LIMIT:
            return
        wzory.zgrub(p, min(2., math.sqrt(liczba / (.9 * LIMIT))) * 1.01)
    raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The mesh needs {0:,} triangles; the limit is {1:,}. Increase the pitch or reduce the dimensions.'), liczba_trojkatow(p), LIMIT)


def molet_dokladny_w_limicie(p):
    """Molet dokładny bryły: przy przekroczeniu limitu większa podziałka (mniej zębów) zamiast błędu.

    Najpierw szacunek (pomiar: do ~22 trójkątów na komórkę podziałka × podziałka przy dwóch rodzinach
    rowków, do ~4 przy jednej), bo przy skrajnie małej podziałce pełna siatka zajęłaby gigabajty
    pamięci, zanim moletowanie.generuj zdążyłoby sprawdzić limit."""
    obwod = math.pi * p['szerokosc'] if p['ksztalt'] == 'walec' else p['szerokosc']
    gestosc = 25 if len(moletowanie.TYPY[p['wzor']][1]) > 1 else 5
    szacunek = gestosc * (obwod / p['podzialka']) * (p['wysokosc'] / p['podzialka'])
    if szacunek > LIMIT:
        p['podzialka'] = float(p['podzialka']) * math.sqrt(szacunek / (.9 * LIMIT))
    for proba in range(5):
        try:
            return moletowanie.generuj(p, LIMIT)
        except PrzekroczonyLimit as e:
            if proba == 4:
                raise
            p['podzialka'] = float(p['podzialka']) * math.sqrt(e.argumenty[0] / (.9 * LIMIT)) * 1.01


TAU = math.tau

def parametry(d):
    p = dict(d)
    p['strefa_od'],p['strefa_do'],p['strefa_pas']=wzory.parametry_strefy(p)
    if p.get('ksztalt') not in ('walec','plytka','stozek','kula') or p.get('wzor') not in WZORY: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Unknown shape or pattern.'))
    if p.get('kierunek') not in ('wypukly','wklesly'): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Unknown relief direction.'))
    for k in ('szerokosc','wysokosc','grubosc','otwor','podzialka','amplituda','margines','krok'):
        p[k]=float(p[k])
        if not math.isfinite(p[k]): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Parameter is not finite: {0}'), k)
    if not (2 <= p['szerokosc'] <= 300 and 2 <= p['wysokosc'] <= 300 and .4 <= p['grubosc'] <= 100 and .2 <= p['podzialka'] <= 30 and .01 <= p['amplituda'] <= 10 and .05 <= p['krok'] <= 2 and 0 <= p['margines'] < min(p['szerokosc'],p['wysokosc'])/2): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Parameters out of the allowed range.'))
    if p['otwor'] < 0: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Negative hole diameter.'))
    if p['ksztalt']=='walec' and p['otwor']>=p['szerokosc']: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The hole must be smaller than the cylinder.'))
    scianka = (p['szerokosc']-p['otwor'])/2 if p['ksztalt']=='walec' else p['grubosc']
    if p['ksztalt'] in ('walec','plytka') and p['kierunek']=='wklesly' and scianka-p['amplituda'] < .4: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The wall would be too thin after applying the relief.'))
    p['gorna_srednica']=float(p.get('gorna_srednica',10))
    if p['ksztalt']=='stozek' and not .8<=p['gorna_srednica']<=300: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Top diameter of the truncated cone: 0.8–300 mm.'))
    if p['ksztalt'] in ('stozek','kula') and p['kierunek']=='wklesly' and min(p['szerokosc'],p['gorna_srednica'] if p['ksztalt']=='stozek' else p['szerokosc'])/2-p['amplituda']<.4: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The relief is too deep for this radius.'))
    p.setdefault('wzor2',''); p.setdefault('ziarno',42); p.setdefault('skos',0); p.setdefault('mieszanie',.5)
    if p['wzor2'] and p['wzor2'] not in WZORY: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Unknown second pattern.'))
    if not -60<=float(p['skos'])<=60 or not 0<=float(p['mieszanie'])<=1: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid blend or skew.'))
    if not 0<=int(p['ziarno'])<=999999: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid random seed.'))
    p['skos']=float(p['skos']); p['mieszanie']=float(p['mieszanie']); p['ziarno']=int(p['ziarno'])
    parametry_moletu(p)
    if 'rownanie' in (p['wzor'],p['wzor2']): wzory.kompiluj(p.get('rownanie',''))
    if __package__: from . import maski
    else: import maski
    maski.sprawdz(p)
    obraz=wzory.wzory_p12.OBRAZ_SCIANA
    if obraz in (p['wzor'],p['wzor2']):
        if not p.get('mapa'): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Choose an image for the pattern “Image over the whole face”.'))
        # Ustawienia obrazu sprowadzamy do zakresu zamiast przerywać pracę (zasada autora).
        p['obraz_wypelnienie']=min(max(float(p.get('obraz_wypelnienie',90)),5.),100.)
        p['obraz_obrot']=int(round(float(p.get('obraz_obrot',0))/90.))%4*90
        p['obraz_lustro']=bool(p.get('obraz_lustro',False))
    if 'mapa' in (p['wzor'],p['wzor2']) or obraz in (p['wzor'],p['wzor2']):
        w,h,d=p.get('mapa',(0,0,[]))
        if not (type(w)==type(h)==int and 2<=w<=256 and 2<=h<=256 and len(d)==w*h and all(isinstance(a,(int,float)) and 0<=a<=1 for a in d)): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid height map.'))
    return p

def parametry_moletu(p):
    """Kąty zęba i podcięcie; profil sprawdzamy od razu, by błąd nie trafił do GUI z opóźnieniem."""
    for k,dom in (('kat_zeba',90.),('kat_pochylenia',30.),('pochylenie',0.)):
        p[k]=float(p.get(k,dom))
        if not math.isfinite(p[k]): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Parameter is not finite: {0}'), k)
    if not -60<=p['pochylenie']<=60: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Lean (undercut): from −60° to 60°.'))
    if 'asymetria' in p:
        p['asymetria']=float(p['asymetria'])
        if not math.isfinite(p['asymetria']): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Parameter is not finite: {0}'), 'asymetria')
    for w in (p['wzor'],p['wzor2']):
        if w in moletowanie.TYPY:
            if not 1<=p['kat_pochylenia']<=60: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Knurl helix angle: 1–60°.'))
            moletowanie.zbuduj_profil(1.,1.,p['kat_zeba'],float(p.get('asymetria',moletowanie.TYPY[w][3])))

def dokladny(p):
    """Molet bez mieszania na walcu lub płytce budujemy siatką wyrównaną do zębów."""
    return p['wzor'] in moletowanie.TYPY and not p['wzor2'] and p['ksztalt'] in ('walec','plytka')

def wygladz(t):
    t=max(0,min(1,t)); return t*t*(3-2*t)

def okresy_obwodu(obwod,p):
    okresy=max(1,round(obwod/p['podzialka']))
    return max(2,2*round(okresy/2)) if 'komorki' in (p['wzor'],p['wzor2']) else okresy

def uklad_walca_plytki(p):
    """(okresy, nx, ny, liczba trójkątów) siatki walca/tulei/płytki — ta sama arytmetyka dla generatora i limitu."""
    x,y=p['szerokosc'],p['wysokosc']; krok=wzory.krok_wzoru(p); walec=p['ksztalt']=='walec'
    obwod=math.pi*x if walec else x
    okresy=okresy_obwodu(obwod,p)
    nx=max(16 if walec else 1,math.ceil(obwod/krok),okresy*8 if walec else 1)
    if walec: nx=math.ceil(nx/okresy)*okresy
    ny=max(1,math.ceil(y/krok))
    liczba=2*nx*ny + (4*nx if p['otwor']>0 else 2*nx) + (2*nx if p['otwor']>0 else 0) if walec else 2*nx*ny+6*(nx+ny)
    return okresy,nx,ny,liczba

def uklad_obrotowej(p):
    """(okresy, nx, ny, liczba trójkątów) stożka ściętego i kuli."""
    kula=p['ksztalt']=='kula'; r=p['szerokosc']/2; rt=r if kula else p['gorna_srednica']/2
    y=math.pi*r if kula else p['wysokosc']; obwod=TAU*max(r,rt); krok=wzory.krok_wzoru(p)
    okresy=okresy_obwodu(obwod,p)
    nx=max(16,math.ceil(obwod/krok),okresy*8); nx=math.ceil(nx/okresy)*okresy
    ny=max(3,math.ceil(y/krok))
    return okresy,nx,ny,2*nx*(ny+1)

def generuj(d,info=None):
    p=parametry(d)
    przed=(p['podzialka'],p['krok'])
    if dokladny(p):
        postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'exact knurl'),0.)
        punkty,trojkaty,opis=molet_dokladny_w_limicie(p)
        if info is not None: info.update(opis)
        zapisz_dopasowanie(info,'',przed,p)
        for a,b,c in trojkaty: yield punkty[a],punkty[b],punkty[c]
        return
    if p['ksztalt'] in ('stozek','kula'):
        dopasuj_bryle(p,lambda q: uklad_obrotowej(q)[-1])
        zapisz_dopasowanie(info,'',przed,p)
        yield from generuj_obrotowa(p); return
    dopasuj_bryle(p,lambda q: uklad_walca_plytki(q)[-1])
    zapisz_dopasowanie(info,'',przed,p)
    x,y=p['szerokosc'],p['wysokosc']; pod=p['podzialka']; amp=p['amplituda']*(-1 if p['kierunek']=='wklesly' else 1)
    marg=p['margines']; krok=wzory.krok_wzoru(p)
    walec=p['ksztalt']=='walec'
    okresy,nx,ny,_=uklad_walca_plytki(p)
    def relief(i,j):
        u=i*okresy/nx if walec else i*x/nx/pod
        v=j*y/ny/pod
        odleglosc=min(j*y/ny,y-j*y/ny)
        if not walec: odleglosc=min(odleglosc,i*x/nx,x-i*x/nx)
        # Nawet bez marginesu krawędź końcowa jest gładka: szczelne zamknięcie.
        pas=max(marg,krok)
        maska=wygladz(odleglosc/pas)
        if obraz:
            # Obraz raz na całą powierzchnię bryły (dla walca: rozwinięcie obwodu).
            return amp*maska*wzory.wzory_p12.obraz_w_kaflu(p_obrazu,i/nx,j/ny)
        return amp*maska*wzory.relief(u,v,p,okresy if walec else 0,j/ny)
    obraz=p['wzor']==wzory.wzory_p12.OBRAZ_SCIANA
    p_obrazu=dict(p,_rozmiar_uv=(math.pi*x if walec else x,y))
    tg=math.tan(math.radians(p['pochylenie']))
    if walec:
        prom=x/2; wew=p['otwor']/2
        cos=[math.cos(TAU*i/nx) for i in range(nx)]; sin=[math.sin(TAU*i/nx) for i in range(nx)]
        def pierscien(j):
            wynik=[]
            for i in range(nx):
                h=relief(i,j)
                if tg:
                    # Podcięcie: obrót o łuk h*tg; promień jednoznacznie wyznacza h,
                    # więc odwzorowanie pozostaje różnowartościowe (bez samoprzecięć).
                    k=TAU*i/nx+h*tg/prom; wynik.append(((prom+h)*math.cos(k),(prom+h)*math.sin(k),j*y/ny))
                else: wynik.append(((prom+h)*cos[i],(prom+h)*sin[i],j*y/ny))
            return wynik
        dol=pop=pierscien(0)
        for j in range(1,ny+1):
            postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'relief'),j/ny)
            gora=pierscien(j)
            for i in range(nx):
                k=(i+1)%nx
                yield pop[i],pop[k],gora[k]
                yield pop[i],gora[k],gora[i]
            pop=gora
        for i in range(nx):
            k=(i+1)%nx
            if wew:
                a=(wew*cos[i],wew*sin[i],0); b=(wew*cos[k],wew*sin[k],0)
                c=(a[0],a[1],y); e=(b[0],b[1],y)
                yield dol[i],a,b; yield dol[i],b,dol[k]
                yield gora[i],gora[k],e; yield gora[i],e,c
                yield a,c,e; yield a,e,b
            else:
                yield (0,0,0),dol[k],dol[i]
                yield (0,0,y),gora[i],gora[k]
    else:
        g=p['grubosc']
        def punkt(i,j):
            h=relief(i,j); return (i*x/nx+h*tg,j*y/ny,g+h)
        pop=[punkt(i,0) for i in range(nx+1)]
        for j in range(1,ny+1):
            postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'relief'),j/ny)
            gora=[punkt(i,j) for i in range(nx+1)]
            for i in range(nx):
                yield pop[i],pop[i+1],gora[i+1]; yield pop[i],gora[i+1],gora[i]
            pop=gora
        brzeg=([(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)])
        dno=[]
        for i,ij in enumerate(brzeg):
            a=punkt(*ij); b=punkt(*brzeg[(i+1)%len(brzeg)]); c=(a[0],a[1],0); e=(b[0],b[1],0)
            yield c,e,b; yield c,b,a; dno.append((a[0],a[1]))
        # Dno „zamkiem” zamiast wachlarza ze środka: bez setek trójkątów przez całą płytkę.
        for t in domkniecia.dno_prostokata(dno,x,y): yield tuple((q[0],q[1],0) for q in t)

def generuj_obrotowa(p):
    """Pełny stożek ścięty i kula, bez otworów, z gładkimi biegunami/brzegami."""
    kula=p['ksztalt']=='kula'; r=p['szerokosc']/2; rt=r if kula else p['gorna_srednica']/2
    y=math.pi*r if kula else p['wysokosc']; pod=p['podzialka']; krok=wzory.krok_wzoru(p)
    okresy,nx,ny,_=uklad_obrotowej(p)
    amp=p['amplituda']*(-1 if p['kierunek']=='wklesly' else 1); pas=max(p['margines'],krok)
    cos=[math.cos(TAU*i/nx) for i in range(nx)]; sin=[math.sin(TAU*i/nx) for i in range(nx)]
    tg=math.tan(math.radians(p['pochylenie']))
    obraz=p['wzor']==wzory.wzory_p12.OBRAZ_SCIANA
    p_obrazu=dict(p,_rozmiar_uv=(math.pi*(r+rt),y))
    def ring(j):
        t=j/ny; mask=wygladz(min(t,1-t)*y/pas); wynik=[]
        for i in range(nx):
            if obraz: h=amp*mask*wzory.wzory_p12.obraz_w_kaflu(p_obrazu,i/nx,t)
            else: h=amp*mask*wzory.relief(i*okresy/nx,t*y/pod,p,okresy,t)
            if kula:
                kat=math.pi*(t-.5); prom=(r+h)*math.cos(kat); z=r+(r+h)*math.sin(kat)
            else: prom=r+(rt-r)*t+h; z=t*y
            if tg and prom>1e-9:
                # Podcięcie jak w walcu: obrót wokół osi o łuk h*tg na lokalnym promieniu.
                k=TAU*i/nx+h*tg/prom; wynik.append((prom*math.cos(k),prom*math.sin(k),z))
            else: wynik.append((prom*cos[i],prom*sin[i],z))
        return wynik
    dol=pop=ring(1 if kula else 0)
    for j in range(2 if kula else 1,ny if kula else ny+1):
        postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'relief'),j/ny)
        gora=ring(j)
        for i in range(nx):
            k=(i+1)%nx; yield pop[i],pop[k],gora[k]; yield pop[i],gora[k],gora[i]
        pop=gora
    for i in range(nx):
        k=(i+1)%nx; yield (0,0,0),dol[k],dol[i]; yield (0,0,2*r if kula else y),pop[i],pop[k]

def zapis_stl(d, sciezka, info=None):
    sciezka=Path(sciezka); tmp=sciezka.with_suffix('.tmp')
    n=0
    try:
        with tmp.open('wb') as f:
            f.write(b'Surface Studio 0.4 | mm'.ljust(80,b'\0')); f.write(struct.pack('<I',0))
            for a,b,c in (generuj_import(d,info) if d.get('tryb')=='powierzchnia' else generuj(d,info)):
                # Normalna zgodna z kolejnością wierzchołków.
                u=tuple(b[i]-a[i] for i in range(3)); v=tuple(c[i]-a[i] for i in range(3))
                w=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]); dl=math.hypot(*w)
                if dl<1e-14: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Degenerate triangle.'))
                f.write(struct.pack('<12fH',*(q/dl for q in w),*a,*b,*c,0)); n+=1
            f.seek(80); f.write(struct.pack('<I',n))
        os.replace(tmp,sciezka)
        return n
    finally:
        if tmp.exists(): tmp.unlink()

def generuj_import(d,info=None):
    if __package__:
        from . import siatka
    else:
        import siatka
    if 'brep' in d:
        import geometria_cad
        d=geometria_cad.z_brep(d)
    yield from siatka.generuj(d,info)

def wczytaj_stl(sciezka):
    """Binarny STL -> siatka indeksowana (wierzchołki łączone po dokładnej pozycji)."""
    punkty=[]; indeks={}; trojkaty=[]
    with open(sciezka,'rb') as f:
        f.read(80); n=struct.unpack('<I',f.read(4))[0]
        for _ in range(n):
            d=struct.unpack('<12fH',f.read(50)); t=[]
            for i in (3,6,9):
                q=d[i:i+3]
                if q not in indeks: indeks[q]=len(punkty); punkty.append(q)
                t.append(indeks[q])
            trojkaty.append(tuple(t))
    return punkty,trojkaty

def kontrola_przeciec(sciezka):
    """Globalny test samoprzecięć gotowego pliku; błąd przerywa import do FreeCAD."""
    if __package__: from . import walidacja
    else: import walidacja
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'self-intersection check'),0.)
    punkty,trojkaty=wczytaj_stl(sciezka)
    pary=walidacja.samoprzeciecia(punkty,trojkaty,raport=lambda u: postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'self-intersection check'),u))
    if pary:
        a=trojkaty[pary[0][0]]; q=[round(sum(punkty[i][k] for i in a)/3,2) for k in range(3)]
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The result has self-intersections ({0} triangle pairs), e.g. near {1} mm. Reduce the relief height or the lean.'), f'{len(pary)}{"+" if len(pary)>=20 else ""}', q)

def praca(sciezka_json,sciezka_stl):
    """Proces roboczy uruchamiany przez panel: parametry JSON -> STL (+3MF)."""
    postep.wlacz()
    with open(sciezka_json,encoding='utf-8') as f: p=json.load(f)
    info={}
    n=zapis_stl(p,sciezka_stl,info)
    if p.get('kontrola_przeciec'): kontrola_przeciec(sciezka_stl)
    if p.get('eksport_3mf'):
        postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', '3MF export'),0.)
        if __package__: from . import eksport
        else: import eksport
        eksport.stl_do_3mf(sciezka_stl,str(Path(sciezka_stl).with_suffix('.3mf')))
    return dict(info,trojkaty=n)

def glowna():
    try:
        print(json.dumps(praca(sys.argv[1],sys.argv[2])),flush=True)
    except MemoryError:
        # Brak pamięci: czytelny komunikat zamiast śladu.
        komunikat(Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Not enough memory for this mesh. Increase the pitch or the mesh step, or select fewer faces.'))); sys.exit(1)
    except Exception as e:
        # Pełny ślad trafia do okna błędu w panelu; ostatni wiersz to komunikat (JSON do tłumaczenia).
        import traceback
        traceback.print_exc(file=sys.stderr)
        if isinstance(e, ImportError):
            # Rozstrzyga zgłoszenia „No module named …”: skąd naprawdę ładowano moduły.
            print('Surface Studio worker: ' + os.path.abspath(__file__), file=sys.stderr)
            print('sys.path[:8] = ' + repr(sys.path[:8]), file=sys.stderr)
        komunikat(e); sys.exit(1)

def komunikat(e):
    """Ostatni wiersz stderr: {szablon, argumenty} — panel tłumaczy go na język interfejsu."""
    d=e.jako_slownik() if hasattr(e,'jako_slownik') else dict(szablon=str(e).replace('{','{{').replace('}','}}'),argumenty=[])
    print(json.dumps(d,ensure_ascii=False),file=sys.stderr,flush=True)

if __name__=='__main__':
    # Silnik importujemy jako zwykły moduł: „import FreeCAD” w procesie roboczym
    # wykonuje skrypty startowe w przestrzeni __main__ i usuwa z niej nazwy
    # (m.in. math) — kod uruchomiony wprost jako __main__ tracił swoje importy.
    import silnik as _silnik
    _silnik.glowna()
