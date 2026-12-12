# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Relief wybranej ściany zamkniętej siatki. Wspólne krawędzie dzielone bez szczelin."""
import math as m
import heapq
from collections import defaultdict
if __package__:
    from . import wzory, silnik, walidacja, postep, molet_sciany, maski, rownolegle
    from .komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP
else:
    import wzory, silnik, walidacja, postep, molet_sciany, maski, rownolegle
    from komunikaty import Blad, PrzekroczonyLimit, QT_TRANSLATE_NOOP

# Rozpisane współrzędne zamiast zip/genexpr: te funkcje są wołane miliony razy (pomiar: ~3× szybciej).
def dod(a,b): return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def ode(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def razy(a,s): return (a[0]*s,a[1]*s,a[2]*s)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): return m.hypot(*a)
def jednostka(a):
    n=norm(a)
    if n<1e-12: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Cannot determine the surface direction.'))
    return razy(a,1/n)
def klucz(a,b): return (min(a,b),max(a,b))
def kraw(t): a,b,c=t; return ((a,b),(b,c),(c,a))

def sprawdz(punkty,trojkaty):
    # Jedna implementacja kontroli dla wszystkich generatorów (walidacja.py).
    return walidacja.sprawdz_topologie(punkty,trojkaty)

def wczytaj(d):
    """Siatka indeksowana; znacznik trójkąta = numer regionu (1, 2, …) albo 0 poza reliefem."""
    punkty=[]; indeks={}; trojkaty=[]
    for f in d['sciany']:
        region=int(f.get('region',1 if f.get('wybrana') else 0))
        mapa=[]
        for p in f['punkty']:
            p=tuple(float(x) for x in p)
            if len(p)!=3 or not all(m.isfinite(x) for x in p): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid point.'))
            k=tuple(round(x*1e6) for x in p)
            if k not in indeks: indeks[k]=len(punkty); punkty.append(p)
            mapa.append(indeks[k])
        for t in f['trojkaty']:
            a,b,c=(mapa[i] for i in t); trojkaty.append((a,b,c,region))
            if len(trojkaty)>silnik.LIMIT: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Source mesh too large.'))
    sprawdz(punkty,trojkaty)
    return punkty,trojkaty

def najdluzsza(p,i,j,k):
    # Remis rozstrzygają numery wierzchołków — sąsiednie trójkąty muszą wybrać tę samą krawędź.
    return max((klucz(a,b) for a,b in kraw((i,j,k))),key=lambda e: (norm(ode(p[e[0]],p[e[1]])),e))

def domknij(p,t,dziel):
    """Tylko wybrany region wymaga domknięcia najdłuższej krawędzi. Sąsiedzi dzielą wyłącznie wspólne krawędzie."""
    while True:
        nowe={najdluzsza(p,i,j,k) for i,j,k,w in t if w and any(klucz(a,b) in dziel for a,b in kraw((i,j,k)))}-dziel
        if not nowe: return dziel
        dziel|=nowe

def bisekcja(a,b,c,s):
    """Trójkąt (a, b, c) z najdłuższą krawędzią a–b: podział jej środkiem, potem ewentualnie
    pozostałych zaznaczonych krawędzi w każdej połowie. Kolejność wierzchołków zachowana."""
    mid=s[klucz(a,b)]; wynik=[]
    for x,y,z,kr in ((a,mid,c,(c,a)),(mid,b,c,(b,c))):
        q=s.get(klucz(*kr))
        if q is None: wynik.append((x,y,z))
        elif kr==(c,a): wynik+=[(x,y,q),(y,z,q)]
        else: wynik+=[(x,y,q),(x,q,z)]
    return wynik

def ctg(p,a,b,c):
    """Cotangens kąta przy wierzchołku a w trójkącie (a, b, c)."""
    u,v=ode(p[b],p[a]),ode(p[c],p[a])
    return dot(u,v)/max(norm(cross(u,v)),1e-300)

def odwracaj(p,t,nowe=None,prog=m.cos(m.radians(12))):
    """Zamiana przekątnych (Delaunay) wewnątrz każdej wybranej ściany: poprawia kształt
    wąskich trójkątów, zanim bisekcja zacznie je dzielić. Tylko pary trójkątów tego samego
    regionu, prawie współpłaszczyznowe; brzegi ścian i reszta bryły pozostają bez zmian."""
    krawedzie={}
    for n_,(a,b,c,w) in enumerate(t):
        if w:
            for x,y in kraw((a,b,c)): krawedzie[x,y]=n_
    # Sprawdzamy tylko krawędzie trójkątów zmienionych w tej rundzie; reszta jest już Delaunaya.
    kolejka=list(krawedzie) if nowe is None else [e for n_ in nowe if t[n_][3] for e in kraw(t[n_][:3])]
    while kolejka:
        a,b=kolejka.pop()
        i,j=krawedzie.get((a,b)),krawedzie.get((b,a))
        if i is None or j is None or t[i][3]!=t[j][3]: continue
        c=next(x for x in t[i][:3] if x not in (a,b)); d=next(x for x in t[j][:3] if x not in (a,b))
        if c==d or (c,d) in krawedzie or (d,c) in krawedzie or ctg(p,c,a,b)+ctg(p,d,a,b)>=-1e-12: continue   # warunek Delaunaya: α+β>π ⇔ ctg α+ctg β<0
        n1=cross(ode(p[b],p[a]),ode(p[c],p[a])); n2=cross(ode(p[a],p[b]),ode(p[d],p[b]))
        m1,m2=cross(ode(p[a],p[c]),ode(p[d],p[c])),cross(ode(p[b],p[d]),ode(p[c],p[d]))
        if min(norm(n1),norm(n2),norm(m1),norm(m2))<1e-18: continue
        if dot(n1,n2)<prog*norm(n1)*norm(n2) or dot(m1,n1)<=0 or dot(m2,n1)<=0: continue
        w=t[i][3]
        for x,y in ((a,b),(b,c),(c,a),(b,a),(a,d),(d,b)): krawedzie.pop((x,y),None)
        t[i],t[j]=(c,a,d,w),(d,b,c,w)
        for n_,tr in ((i,t[i]),(j,t[j])):
            for x,y in kraw(tr[:3]): krawedzie[x,y]=n_
        kolejka+=[(d,a),(a,c),(c,b),(b,d)]
    return t

def srodki(p,t,dziel,rzuty):
    """Nowe wierzchołki w środkach krawędzi, rzutowane na powierzchnię ściany.

    Środek cięciwy leży pod zakrzywioną ścianą (strzałka rośnie z kwadratem długości
    krawędzi); rzut przywraca rzeczywisty wymiar bryły przed nałożeniem reliefu."""
    region={}
    for a,b,c,w in t:
        if w and w in rzuty:
            for e in kraw((a,b,c)): region.setdefault(klucz(*e),w)
    s={}
    for e in sorted(dziel):
        q=razy(dod(p[e[0]],p[e[1]]),.5); w=region.get(e)
        s[e]=len(p); p.append(rzuty[w](q) if w else q)
    return s

def podziel(p,t,krok,rzuty=None,numpy=True):
    """krok: liczba albo {region: krok} — każda ściana dzielona tylko tak drobno, jak wymaga jej wzór.

    Z numpy (zawsze dostępne w FreeCAD) liczy podzial_np — kilkukrotnie szybciej; bez numpy
    ta sama metoda w czystym Pythonie poniżej."""
    kroki=krok if isinstance(krok,dict) else defaultdict(lambda: krok)
    if numpy:
        try:
            if __package__: from . import podzial_np
            else: import podzial_np
        except ImportError:
            podzial_np=None
        if podzial_np is not None:
            if not isinstance(krok,dict): kroki={w:krok for *_,w in t}
            return podzial_np.podziel(p,t,kroki,rzuty or {},silnik.LIMIT)
    # Bisekcja najdłuższej krawędzi (Rivara): kąty nie maleją bez końca, a wąskie trójkąty
    # z teselacji walca są cięte tylko wzdłuż, bez drzazg w poprzek. Dzielenie wszystkich
    # długich krawędzi naraz dawało ~10× więcej trójkątów. Sąsiedni (także niewybrany)
    # trójkąt dostaje ten sam środek krawędzi — siatka zostaje szczelna.
    for _ in range(96):
        dziel=set()
        for i,j,k,wybrana in t:
            if wybrana:
                e=najdluzsza(p,i,j,k)
                if norm(ode(p[e[0]],p[e[1]]))>kroki[wybrana]*1.000001: dziel.add(e)
        if not dziel: return p,t
        dziel=domknij(p,t,dziel)
        if len(t)+2*len(dziel)>silnik.LIMIT: raise PrzekroczonyLimit(QT_TRANSLATE_NOOP('SurfaceStudio', 'The limit of {0:,} triangles was exceeded; reduce the area or increase the pitch.'), silnik.LIMIT)
        s=srodki(p,t,dziel,rzuty or {})
        nt=[]; nowe=[]
        for a,b,c,w in t:
            # Poza reliefem wystarcza lokalny podział wskazanych krawędzi.
            # Nie propagujemy zagęszczenia przez pozostałą część bryły.
            e=najdluzsza(p,a,b,c)
            if e not in s:
                e=next((klucz(x,y) for x,y in kraw((a,b,c)) if klucz(x,y) in s),None)
            if e is None: nt.append((a,b,c,w)); continue
            while klucz(a,b)!=e: a,b,c=b,c,a   # obrót cykliczny: najdłuższa krawędź jako a–b
            for q in bisekcja(a,b,c,s): nowe.append(len(nt)); nt.append((*q,w))
        t=odwracaj(p,nt,nowe)
    raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The required resolution was not reached.'))

def regiony(d):
    """Lista regionów: każda wybrana ściana ma własny rodzaj powierzchni i parametry wzoru.

    Format 0.4: jedna ściana opisana w samym d (rodzaj_sciany, os, ...).
    Format 0.5: d['regiony'] = [{rodzaj, os, srodek, promien, ustawienia}, ...].
    """
    if 'regiony' not in d:
        klucze=('os','srodek','promien','promien_maly','kat','_powierzchnia')
        return [dict(rodzaj=d.get('rodzaj_sciany'),**{k:d.get(k) for k in klucze},ustawienia=d)]
    return [dict(r,ustawienia={**d,**r['ustawienia']}) for r in d['regiony']]

OBSLUGIWANE=('Plane','Cylinder','Cone','Sphere','Toroid','UV')

def parametry_regionu(r):
    # Parametry bryły zastępcze służą wyłącznie wspólnej walidacji reliefu.
    u=r['ustawienia']
    p=silnik.parametry({**u,'ksztalt':'plytka','szerokosc':300,'wysokosc':300,'grubosc':100,'otwor':0})
    if r['rodzaj'] not in OBSLUGIWANE: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Unsupported surface type: {0}'), r['rodzaj'])
    if p['kierunek']=='wklesly' and p['amplituda']>float(u.get('dopuszczalne_wglebienie',0)):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'For an existing solid, set the allowed depth explicitly. The wall thickness is unknown.'))
    return p

def okresy(dlugosc,p):
    """Całkowita liczba powtórzeń na zamkniętym obwodzie — wzór schodzi się na szwie bez skoku."""
    n=max(1,round(dlugosc/p['podzialka']))
    return max(2,2*round(n/2)) if 'komorki' in (p['wzor'],p.get('wzor2')) else n

def zawin(kat):
    """Kąt w (−π, π]: cięcie gałęzi po przeciwnej stronie niż punkt odniesienia."""
    return (kat+m.pi)%m.tau-m.pi

class Osiowe:
    """Układ związany z osią obrotu: kąt wokół osi liczony od punktu odniesienia ściany."""
    def __init__(self,r,q0):
        self.os=jednostka(tuple(r['os'])); self.srodek=tuple(r['srodek'])
        self.e1=jednostka(self.radialny(q0)); self.e2=cross(self.os,self.e1)
    def wysokosc(self,q): return dot(ode(q,self.srodek),self.os)
    def radialny(self,q): w=ode(q,self.srodek); return ode(w,razy(self.os,dot(w,self.os)))
    def kat(self,q): w=self.radialny(q); return zawin(m.atan2(dot(w,self.e2),dot(w,self.e1)))
    def obwodowy(self,q):
        w=self.radialny(q); n=norm(w)
        return razy(w,1/n) if n>1e-9 else self.e1

def mapa_plaszczyzny(r,p,n,q0,punkty):
    # Stabilna baza niezależna od podziału trójkątów.
    baza=(1.,0.,0.) if abs(n[0])<.9 else (0.,1.,0.)
    e1=jednostka(ode(baza,razy(n,dot(baza,n)))); e2=cross(n,e1)
    def uvn(q):
        w=ode(q,q0); return dot(w,e1)/p['podzialka'],dot(w,e2)/p['podzialka'],n,e1
    return uvn,0,1.

def mapa_walca(r,p,n,q0,punkty):
    uk=Osiowe(r,q0); prom=float(r['promien'])
    if not m.isfinite(prom) or prom<=0: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Invalid radius.'))
    zwrot=1 if dot(n,uk.e1)>0 else -1; okres=okresy(m.tau*prom,p)
    def uvn(q):
        rj=uk.obwodowy(q)
        return uk.kat(q)/m.tau*okres,uk.wysokosc(q)/p['podzialka'],razy(rj,zwrot),cross(uk.os,rj)
    return uvn,okres,1.

def mapa_stozka(r,p,n,q0,punkty):
    """Stożek: kąt wokół osi i długość tworzącej. Powtórzeń na obwodzie jest tyle, ile mieści
    średni promień ściany — przy mniejszym promieniu wzór się zagęszcza (rozciągnięcie w info)."""
    uk=Osiowe(r,q0); alfa=float(r['kat'])
    promienie=[norm(uk.radialny(q)) for q in punkty]
    sredni=sum(promienie)/len(promienie)
    if sredni<=1e-6: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Conical face without a circumference.'))
    okres=okresy(m.tau*sredni,p)
    def normalna(q):
        # Gradient ρ − (R + z·tg α): normalna nachylona do osi o kąt rozwarcia.
        return jednostka(ode(razy(uk.obwodowy(q),m.cos(alfa)),razy(uk.os,m.sin(alfa))))
    zwrot=1 if dot(n,normalna(q0))>=0 else -1
    def uvn(q):
        return (uk.kat(q)/m.tau*okres,uk.wysokosc(q)/m.cos(alfa)/p['podzialka'],razy(normalna(q),zwrot),
                cross(uk.os,uk.obwodowy(q)))
    return uvn,okres,max(promienie)/max(min(promienie),1e-6)

def mapa_kuli(r,p,n,q0,punkty):
    """Kula: długość i szerokość geograficzna; powtórzenia według równika. Przy biegunach wzór
    się zagęszcza — dlatego rozciągnięcie zwracamy, a bieguny warto objąć marginesem."""
    uk=Osiowe(r,q0); prom=float(r['promien']); okres=okresy(m.tau*prom,p)
    zwrot=1 if dot(n,jednostka(ode(q0,uk.srodek)))>=0 else -1
    def szerokosc(q): return m.asin(max(-1.,min(1.,uk.wysokosc(q)/prom)))
    def uvn(q):
        w=jednostka(ode(q,uk.srodek)); styczna=cross(uk.os,w)
        styczna=jednostka(styczna) if norm(styczna)>1e-9 else uk.e2
        return uk.kat(q)/m.tau*okres,szerokosc(q)*prom/p['podzialka'],razy(w,zwrot),styczna
    biegun=max(abs(szerokosc(q)) for q in punkty)
    return uvn,okres,1/max(m.cos(biegun),1e-3)

def mapa_torusa(r,p,n,q0,punkty):
    """Torus (np. zaokrąglenie krawędzi walca): kąt wokół osi i kąt wokół rury; oba obwody
    mają całkowitą liczbę powtórzeń, więc pełny torus nie ma szwu."""
    uk=Osiowe(r,q0); R=float(r['promien']); rm=float(r['promien_maly'])
    okres=okresy(m.tau*R,p); okres_v=okresy(m.tau*rm,p)
    def rura(q):
        rj=uk.obwodowy(q); d=ode(uk.radialny(q),razy(rj,R)); d=dod(d,razy(uk.os,uk.wysokosc(q)))
        return rj,d,m.atan2(dot(d,uk.os),dot(d,rj))
    psi0=rura(q0)[2]; zwrot=1 if dot(n,jednostka(rura(q0)[1]))>=0 else -1
    def uvn(q):
        rj,d,psi=rura(q)
        return uk.kat(q)/m.tau*okres,zawin(psi-psi0)/m.tau*okres_v,razy(jednostka(d),zwrot),cross(uk.os,rj)
    zasiegi=[R+rm*m.cos(rura(q)[2]) for q in punkty]
    return uvn,okres,max(zasiegi)/max(min(zasiegi),1e-6)

def mapa_uv(r,p,n,q0,punkty):
    """Dowolna powierzchnia (B-spline, obrotowa, wyciągnięta): parametry (u, v) z FreeCAD
    przeskalowane średnią metryką ściany. Funkcja r['_powierzchnia'] istnieje tylko w procesie
    roboczym z FreeCAD; rozciągnięcie mierzy nierównomierność metryki."""
    pw=r.get('_powierzchnia')
    if pw is None: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'This surface needs the FreeCAD libraries in the computation process (compatibility mode does not support it).'))
    su,sv=pw.metryka(); u0,v0=pw.parametry(q0); okres_u=okresy(pw.okres_u*su,p) if pw.okres_u else 0
    # Zwrot ustalamy raz, w punkcie odniesienia; dalej normalna ściany jest ciągła.
    zwrot=1 if dot(n,pw.kierunki(u0,v0)[0])>=0 else -1
    def uvn(q):
        u,v=pw.parametry(q)
        du=zawin((u-u0)/pw.okres_u*m.tau)/m.tau*okres_u if okres_u else (u-u0)*su/p['podzialka']
        normalna,styczna=pw.kierunki(u,v)
        return du,(v-v0)*sv/p['podzialka'],razy(normalna,zwrot),styczna
    return uvn,okres_u,pw.rozciagniecie()

def rzut_osiowy(r,promien):
    """Rzut przy stałej współrzędnej osiowej: punkt na krawędzi z płaską podstawą (z = const)
    zostaje w jej płaszczyźnie, więc sąsiednia niewybrana ściana się nie odkształca."""
    os=jednostka(tuple(r['os'])); srodek=tuple(r['srodek'])
    def rzut(q):
        w=ode(q,srodek); z=dot(w,os); rad=ode(w,razy(os,z)); dl=norm(rad); R=promien(z,dl)
        if dl<1e-12 or R is None or R<=0: return q
        return dod(dod(srodek,razy(os,z)),razy(rad,R/dl))
    return rzut

def rzut_regionu(r):
    """Funkcja rzutu punktu na powierzchnię ściany albo None (płaszczyzna, rodzaj nieznany)."""
    rodzaj=r.get('rodzaj')
    if rodzaj=='Cylinder': return rzut_osiowy(r,lambda z,dl: float(r['promien']))
    if rodzaj=='Cone':
        tg=m.tan(float(r['kat'])); return rzut_osiowy(r,lambda z,dl: float(r['promien'])+z*tg)
    if rodzaj=='Sphere':
        R=float(r['promien']); return rzut_osiowy(r,lambda z,dl: m.sqrt(R*R-z*z) if abs(z)<R else None)
    if rodzaj=='Toroid':
        R,rm=float(r['promien']),float(r['promien_maly'])
        # Zewnętrzna albo wewnętrzna połowa rury — według bieżącego położenia punktu.
        return rzut_osiowy(r,lambda z,dl: R+m.copysign(m.sqrt(rm*rm-z*z),dl-R) if abs(z)<rm else None)
    pw=r.get('_powierzchnia')
    return pw.rzut if rodzaj=='UV' and hasattr(pw,'rzut') else None

MAPY=dict(Plane=mapa_plaszczyzny,Cylinder=mapa_walca,Cone=mapa_stozka,Sphere=mapa_kuli,Toroid=mapa_torusa,UV=mapa_uv)

def odwzorowanie(r,p,pts,trojkat,punkty=None):
    """(punkt -> (u, v, normalna, styczna), liczba okresów na obwodzie, rozciągnięcie wzoru)."""
    a,b,c=trojkat; n=jednostka(cross(ode(pts[b],pts[a]),ode(pts[c],pts[a])))
    return MAPY[r['rodzaj']](r,p,n,pts[a],punkty or [pts[a],pts[b],pts[c]])

def odleglosci(brzeg,siec,pas):
    """Odległość geodezyjna (po krawędziach) od brzegu, obcięta na pas."""
    odl={i:0. for i in brzeg}; kolejka=[(0.,i) for i in brzeg]; heapq.heapify(kolejka)
    while kolejka:
        dyst,i=heapq.heappop(kolejka)
        if dyst!=odl[i] or dyst>=pas: continue
        for j,dl in siec[i].items():
            nd=dyst+dl
            if nd<odl.get(j,m.inf): odl[j]=nd; heapq.heappush(kolejka,(nd,j))
    return odl

def gladkie_otwory(t,pts,wszystkie,siec,par,pasy,region,odl):
    """Gładki pas o szerokości margines_otworow wokół otworów ściany (elementy montażowe):
    odległość efektywna = min(odległość od brzegu, odległość od otworu − margines)."""
    cap=max(pasy.values())
    for w,p in enumerate(par,1):
        M=float(p.get('margines_otworow',0))
        if M<=0 or w not in pasy: continue
        brzegowe=[e for e,s in wszystkie.items() if len(s)>=2 and w in s]
        otwory=maski.krawedzie_otworow(t,pts,w,brzegowe)
        if not otwory: continue
        ind=[i for i,rw in region.items() if rw==w]
        d=maski.odleglosci_do_odcinkow([pts[i] for i in ind],[(pts[a],pts[b]) for a,b in otwory])
        for i,di in zip(ind,d):
            odl[i]=min(odl.get(i,cap),max(0.,di-M))

def wartosci_masek(region,wsp,par,pts,zakres_u,zakres_v):
    """{punkt: t maski} dla regionów z maską (obraz, szkic)."""
    wynik={}
    for w,p in enumerate(par,1):
        if p.get('maska') is None and p.get('maska_szkic') is None or w not in zakres_u: continue
        ind=[i for i,rw in region.items() if rw==w]
        (ulo,uhi),(lo,hi)=zakres_u[w],zakres_v[w]
        un=[(wsp[i][0]-ulo)/max(1e-9,uhi-ulo) for i in ind]; vn=[(wsp[i][1]-lo)/max(1e-9,hi-lo) for i in ind]
        wynik.update(zip(ind,maski.wartosci_masek(p,[pts[i] for i in ind],un,vn)))
    return wynik

class Wysokosci(dict):
    """{punkt: (wysokość profilu, odległość od brzegu)} oraz głębokość zęba każdego regionu."""
    glebokosci={}

def dokladny_molet(pts,t,dokladne,rg,par,odl,mapy,pierwszy,info,odl_max,wszystkie=None):
    """Zastępuje trójkąty regionów moletu dokładnego siatką wyrównaną do zębów (molet_sciany)."""
    wys=Wysokosci(); wys.glebokosci={}
    for w in sorted(dokladne):
        postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'exact knurl'),0.)
        a=pierwszy[w][0]; n0=mapy[w][0](pts[a])[2]
        pts,t,nowe,opis=molet_sciany.zastap_region(pts,t,w,rg[w-1],par[w-1],odl,rzut_regionu(rg[w-1]),n0,odl_max)
        wys.update(nowe); wys.glebokosci[w]=opis['glebokosc']
        if info is not None:
            info.update(opis)
            # Wartości faktyczne każdej ściany osobno (metadane dla rysunku), nie tylko ostatniej.
            info.setdefault('molet_scian',{})[rg[w-1].get('nazwa','')]={k:opis[k] for k in ('liczba_zebow','podzialka_rzeczywista','glebokosc') if k in opis}
    if dokladne:
        brzegi={w:[(pts[a],pts[b]) for (a,b),s in (wszystkie or {}).items() if len(s)>=2 and w in s] for w in dokladne}
        srodki={}
        t=molet_sciany.napraw_t(pts,t,srodki)
        for s,(a,b,c) in srodki.items():
            wart=[wys.get(i,(0.,odl.get(i,odl_max))) for i in (a,b,c)]
            wys[s]=tuple(sum(x[k] for x in wart)/3 for k in range(2))
        odleglosci_dokladne(pts,t,dokladne,par,brzegi,wys,wszystkie)
    return pts,t,wys

def odleglosci_dokladne(pts,t,dokladne,par,brzegi,wys,wszystkie):
    """Odległość od brzegu ściany liczona wprost (euklidesowo) dla każdego wierzchołka moletu.

    Interpolacja z wierzchołków trójkątów bazowych zawodziła na małych ścianach: gdy
    trójkąt bazowy obejmował całą ścianę, wszystkie jego wierzchołki leżały na brzegu
    i cały molet znikał (odległość 0)."""
    for w in dokladne:
        ind=sorted({i for a,b,c,rw in t if rw==w for i in (a,b,c)})
        if not ind or not brzegi[w]: continue
        q=[pts[i] for i in ind]
        d=maski.odleglosci_do_odcinkow(q,brzegi[w])
        M=float(par[w-1].get('margines_otworow',0))
        if M>0:
            otwory=maski.krawedzie_otworow(t,pts,w,[e for e,s in wszystkie.items() if len(s)>=2 and w in s])
            if otwory:
                dh=maski.odleglosci_do_odcinkow(q,[(pts[a],pts[b]) for a,b in otwory])
                d=[min(x,max(0.,y-M)) for x,y in zip(d,dh)]
        for i,di in zip(ind,d):
            wys[i]=(wys.get(i,(0.,0.))[0],di)

# Trójkąty·krok²/pole po podziale najdłuższej krawędzi: końcowy trójkąt prostokątny równoramienny ma
# przeciwprostokątną między krok/√2 a krok, czyli pole krok²/8…krok²/4 (pomiar: 4,3–7,0).
GESTOSC_PODZIALU=(4.,8.)

def pola_regionow(pts,t,pominiete):
    pola=defaultdict(float)
    for a,b,c,w in t:
        if w and w not in pominiete: pola[w]+=norm(cross(ode(pts[b],pts[a]),ode(pts[c],pts[a])))/2
    return pola

def dopasuj_do_limitu(pts,t,par,pominiete):
    """Zamiast odmowy: gdy siatka nie zmieści się w limicie, największy region dostaje rzadszą siatkę,
    a gdy krok wyznacza szczegół wzoru — większy wzór (wzory.zgrub). Wynik jest „naciągnięty”, ale
    powstaje zawsze i wygląda jak podgląd 2D; info['dopasowanie'] mówi panelowi, co zmieniono.
    Liczymy z górnym szacunkiem gęstości, by prawdziwy podział zmieścił się bez ponownej próby."""
    pola=pola_regionow(pts,t,pominiete)
    cel=.9*silnik.LIMIT-len(t)
    for _ in range(60):
        n={w:GESTOSC_PODZIALU[1]*pole/wzory.krok_wzoru(par[w-1])**2 for w,pole in pola.items()}
        nadmiar=sum(n.values())-cel
        if nadmiar<=0 or cel<=0: return
        w=max(n,key=n.get)
        # Najwyżej 2× na krok pętli: po zmianie rodzaju kroku (siatka → wzór) zysk jest mniejszy.
        wzory.zgrub(par[w-1],min(2.,m.sqrt(n[w]/max(n[w]-nadmiar,n[w]/4)))*1.01)

def kroki_regionow(rg,par,dokladne):
    kroki={w:wzory.krok_wzoru(p) for w,p in enumerate(par,1)}
    # Molet dokładny: siatkę tną krawędzie zębów, a nowe punkty są rzutowane na ścianę, więc
    # trójkąty bazowe mogą być duże (kilka podziałek) — każdy dodatkowy bok to dodatkowe cięcia.
    for w in dokladne:
        p=par[w-1]; kroki[w]=molet_sciany.KROK_BAZOWY*max(p['margines'],p['podzialka'])
    return kroki

def podziel_w_limicie(pts,t,rg,par,dokladne,rzuty):
    """Szacunek gęstości bywa niedokładny dla nietypowych trójkątów źródłowych — wtedy zgrubiamy dalej."""
    for proba in range(5):
        kroki=kroki_regionow(rg,par,dokladne)
        try:
            # Czysty Python dopisuje punkty w miejscu. Każda próba zaczyna
            # od niezmienionej siatki, również po przekroczeniu budżetu.
            return podziel(pts.copy(),t.copy(),kroki,rzuty)+(kroki,)
        except PrzekroczonyLimit:
            if proba==4: raise
            for w,p in enumerate(par,1):
                if w not in dokladne: wzory.zgrub(p,1.3)

def opis_dopasowania(rg,przed,par):
    """[(ściana, 'podzialka'|'krok', przed, po)] — liczby dla komunikatu w panelu."""
    wynik=[]
    for w,(r,(pod,krok)) in enumerate(zip(rg,przed),1):
        for klucz,stara in (('podzialka',pod),('krok',krok)):
            if abs(par[w-1][klucz]-stara)>1e-9: wynik.append([r.get('nazwa',''),klucz,round(stara,4),round(par[w-1][klucz],4)])
    return wynik

def generuj(d,info=None):
    rg=regiony(d); par=[parametry_regionu(r) for r in rg]
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'reading the face'),0.)
    pts,t=wczytaj(d)
    dokladne={w for w,p in enumerate(par,1) if molet_sciany.obslugiwany(p,rg[w-1]['rodzaj'])}
    if any(w>len(rg) for *_,w in t): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'A face refers to a non-existent parameter set.'))
    przed=[(p['podzialka'],p['krok']) for p in par]
    dopasuj_do_limitu(pts,t,par,dokladne)
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'mesh subdivision'),0.)
    rzuty={w:f for w,r in enumerate(rg,1) if (f:=rzut_regionu(r)) is not None}
    pts,t,kroki=podziel_w_limicie(pts,t,rg,par,dokladne,rzuty)
    if info is not None and (zmiany:=opis_dopasowania(rg,przed,par)): info['dopasowanie']=zmiany
    if not any(w for *_,w in t): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'No face selected.'))
    wszystkie=defaultdict(set); siec=defaultdict(dict); region={}; pierwszy={}
    for a,b,c,w in t:
        for i,j in kraw((a,b,c)):
            wszystkie[klucz(i,j)].add(w)
            if w:
                odl=norm(ode(pts[i],pts[j])); siec[i][j]=odl; siec[j][i]=odl
        if w:
            pierwszy.setdefault(w,(a,b,c))
            for i in (a,b,c): region[i]=w
    # Brzeg: krawędzie między różnymi regionami lub regionem a resztą bryły — tam relief
    # wygasa do zera, więc każda ściana ma własne, niezależne odwzorowanie wzoru.
    brzeg={i for e,s in wszystkie.items() if len(s)>=2 for i in e}
    # Zamknięta ściana bez krawędzi (pełna kula, pełny torus) nie ma brzegu — wtedy relief nie wygasa.
    if not brzeg and not all(w for *_,w in t): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The selected face must have a boundary separating it from the other faces.'))
    pasy={w:max(par[w-1]['margines'],kroki[w]*1.5) for w in pierwszy}
    odl=odleglosci(brzeg,siec,max(pasy.values()))
    gladkie_otwory(t,pts,wszystkie,siec,par,pasy,region,odl)
    punkty_regionu=defaultdict(list)
    for i,w in region.items(): punkty_regionu[w].append(pts[i])
    mapy={w:odwzorowanie(rg[w-1],par[w-1],pts,pierwszy[w],punkty_regionu[w]) for w in pierwszy}
    if info is not None: info['rozciagniecie']=round(max(mp[2] for mp in mapy.values()),3)
    dokladne&=set(pierwszy)
    pts,t,wys=dokladny_molet(pts,t,dokladne,rg,par,odl,mapy,pierwszy,info,max(pasy.values()),wszystkie)
    region={}
    for a,b,c,w in t:
        if w:
            for i in (a,b,c): region[i]=w
    info_dokl={w:wys.glebokosci[w] for w in dokladne}
    wsp={i:mapy[w][0](pts[i]) for i,w in region.items()}
    zakres_u,zakres_v={},{}
    for i,w in region.items():
        for zakres,x in ((zakres_u,wsp[i][0]),(zakres_v,wsp[i][1])):
            lo,hi=zakres.get(w,(m.inf,-m.inf)); zakres[w]=(min(lo,x),max(hi,x))
    maski_regionow=wartosci_masek(region,wsp,par,pts,zakres_u,zakres_v)
    wynik=pts.copy(); kierunek={}
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'relief'),0.)
    # Wysokości wzoru liczone partiami (rownolegle: kilka procesów przy dużych siatkach).
    zadania={w:[] for w in pierwszy if w not in dokladne}; indeksy={w:[] for w in zadania}
    for i,(u,v,n,styczna) in wsp.items():
        w=region[i]; p=par[w-1]
        # Przemieszczenie wzdłuż stałego (dla wierzchołka) kierunku n + tg*styczna:
        # wysokość nad ścianą wyznacza punkt jednoznacznie, więc podcięcie nie
        # tworzy samoprzecięć z sąsiednim reliefem.
        kierunek[i]=dod(n,razy(styczna,m.tan(m.radians(p['pochylenie']))))
        if i in brzeg: continue
        znak=-1 if p['kierunek']=='wklesly' else 1
        if w in dokladne:
            # Profil dokładny, wybieg jako faza: min(F, H·odległość/pas) — jak moletowanie.rampa.
            f,dist=wys.get(i,(0.,0.)); hmax=info_dokl[w]
            h=znak*max(0.,min(f,hmax*dist/max(p['margines'],1e-3)))
            wynik[i]=dod(pts[i],razy(kierunek[i],h)); continue
        (lo,hi),(ulo,uhi)=zakres_v[w],zakres_u[w]
        zadania[w].append((u,v,(v-lo)/max(1e-9,hi-lo),(u-ulo)/max(1e-9,uhi-ulo),maski_regionow.get(i)))
        indeksy[w].append(i)
    kolejnosc=list(zadania)
    # Obraz na całą ścianę potrzebuje proporcji rozwinięcia ściany (u, v w podziałkach) — tylko w procesie roboczym.
    def parametry_wysokosci(w):
        p=par[w-1]
        if p.get('wzor')!=wzory.wzory_p12.OBRAZ_SCIANA or w not in zakres_u: return p
        return dict(p,_rozmiar_uv=(zakres_u[w][1]-zakres_u[w][0],zakres_v[w][1]-zakres_v[w][0]))
    wartosci=rownolegle.wysokosci([(parametry_wysokosci(w),mapy[w][1],zadania[w]) for w in kolejnosc])
    for w,hs in zip(kolejnosc,wartosci):
        p=par[w-1]; pas=pasy[w]; amp=p['amplituda']*(-1 if p['kierunek']=='wklesly' else 1)
        for i,h in zip(indeksy[w],hs):
            wynik[i]=dod(pts[i],razy(kierunek[i],amp*h*wzory.glad(odl.get(i,pas)/pas)))
    postep.raportuj(QT_TRANSLATE_NOOP('SurfaceStudio', 'checking'),0.)
    sprawdz(wynik,t)
    # Odrzucenie lokalnie odwróconych trójkątów (względem kierunku przemieszczenia);
    # globalne samoprzecięcia sprawdza osobno walidacja.samoprzeciecia.
    for a,b,c,w in t:
        n1=cross(ode(wynik[b],wynik[a]),ode(wynik[c],wynik[a]))
        if w:
            k=dod(dod(kierunek.get(a,(0,0,0)),kierunek.get(b,(0,0,0))),kierunek.get(c,(0,0,0)))
            if dot(k,k)<1e-24: k=cross(ode(pts[b],pts[a]),ode(pts[c],pts[a]))
        else: k=cross(ode(pts[b],pts[a]),ode(pts[c],pts[a]))
        if dot(k,n1)<=0: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The relief flipped a triangle; reduce the height or the lean.'))
        yield wynik[a],wynik[b],wynik[c]
