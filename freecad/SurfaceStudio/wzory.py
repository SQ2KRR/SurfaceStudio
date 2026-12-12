# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Proceduralne pola wysokości, bez zależności zewnętrznych. Współrzędne w podziałkach."""
import ast
import math as m
import functools
if __package__:
    from . import moletowanie
    from .komunikaty import Blad, QT_TRANSLATE_NOOP
else:
    import moletowanie
    from komunikaty import Blad, QT_TRANSLATE_NOOP
TAU=m.tau
KATALOG={
 QT_TRANSLATE_NOOP('SurfaceStudio', 'Exact knurling'): [(k,v[0]) for k,v in moletowanie.TYPY.items()],
 QT_TRANSLATE_NOOP('SurfaceStudio', 'Classic'): [('proste',QT_TRANSLATE_NOOP('SurfaceStudio', 'Straight')),('skosne_prawe',QT_TRANSLATE_NOOP('SurfaceStudio', 'Diagonal right')),('skosne_lewe',QT_TRANSLATE_NOOP('SurfaceStudio', 'Diagonal left')),('romby',QT_TRANSLATE_NOOP('SurfaceStudio', 'Raised diamonds')),('romby_wklesle',QT_TRANSLATE_NOOP('SurfaceStudio', 'Recessed diamonds')),('kratka',QT_TRANSLATE_NOOP('SurfaceStudio', 'Raised grid')),('kratka_wklesla',QT_TRANSLATE_NOOP('SurfaceStudio', 'Recessed grid'))],
 QT_TRANSLATE_NOOP('SurfaceStudio', 'Geometric'): [('komorki',QT_TRANSLATE_NOOP('SurfaceStudio', 'Periodic cells')),('punkty',QT_TRANSLATE_NOOP('SurfaceStudio', 'Hemispheres')),('piramidy',QT_TRANSLATE_NOOP('SurfaceStudio', 'Pyramids')),('stozki',QT_TRANSLATE_NOOP('SurfaceStudio', 'Cones')),('pierscienie',QT_TRANSLATE_NOOP('SurfaceStudio', 'Rings')),('ryfle',QT_TRANSLATE_NOOP('SurfaceStudio', 'Flutes')),('jodelka',QT_TRANSLATE_NOOP('SurfaceStudio', 'Herringbone')),('szachownica',QT_TRANSLATE_NOOP('SurfaceStudio', 'Checkerboard')),('cegly',QT_TRANSLATE_NOOP('SurfaceStudio', 'Small bricks')),('szesciokaty',QT_TRANSLATE_NOOP('SurfaceStudio', 'Honeycomb')),('trojkaty',QT_TRANSLATE_NOOP('SurfaceStudio', 'Triangles')),('splot',QT_TRANSLATE_NOOP('SurfaceStudio', 'Weave')),('twill',QT_TRANSLATE_NOOP('SurfaceStudio', 'Twill weave')),('spirale',QT_TRANSLATE_NOOP('SurfaceStudio', 'Spirals')),('krzyze',QT_TRANSLATE_NOOP('SurfaceStudio', 'Crosses')),('rozety',QT_TRANSLATE_NOOP('SurfaceStudio', 'Rosettes')),('oczka',QT_TRANSLATE_NOOP('SurfaceStudio', 'Eyelets'))],
 QT_TRANSLATE_NOOP('SurfaceStudio', 'Mathematical'): [('fale',QT_TRANSLATE_NOOP('SurfaceStudio', 'Wave interference')),('labirynt',QT_TRANSLATE_NOOP('SurfaceStudio', 'Wavy maze')),('gyroid',QT_TRANSLATE_NOOP('SurfaceStudio', 'Gyroid-inspired relief')),('voronoi',QT_TRANSLATE_NOOP('SurfaceStudio', 'Voronoi — edges')),('voronoi_komorki',QT_TRANSLATE_NOOP('SurfaceStudio', 'Voronoi — cells')),('perlin',QT_TRANSLATE_NOOP('SurfaceStudio', 'Gradient noise')),('fraktal',QT_TRANSLATE_NOOP('SurfaceStudio', 'Fractal noise')),('kwazikrysztal',QT_TRANSLATE_NOOP('SurfaceStudio', 'Fivefold quasicrystal')),('fibonacci',QT_TRANSLATE_NOOP('SurfaceStudio', 'Logarithmic spiral — golden ratio')),('turing',QT_TRANSLATE_NOOP('SurfaceStudio', 'Reaction–diffusion')),('moire',QT_TRANSLATE_NOOP('SurfaceStudio', 'Moiré')),('szum_falowy',QT_TRANSLATE_NOOP('SurfaceStudio', 'Irregular waves')),('pasy_wirujace',QT_TRANSLATE_NOOP('SurfaceStudio', 'Swirling bands'))],
 QT_TRANSLATE_NOOP('SurfaceStudio', 'Organic'): [('luski',QT_TRANSLATE_NOOP('SurfaceStudio', 'Stylised scales')),('skora',QT_TRANSLATE_NOOP('SurfaceStudio', 'Grained leather')),('kora',QT_TRANSLATE_NOOP('SurfaceStudio', 'Bark')),('drewno',QT_TRANSLATE_NOOP('SurfaceStudio', 'Wood grain')),('mlotek',QT_TRANSLATE_NOOP('SurfaceStudio', 'Hammered finish')),('rekin',QT_TRANSLATE_NOOP('SurfaceStudio', 'Sharkskin-inspired riblets')),('papilarne',QT_TRANSLATE_NOOP('SurfaceStudio', 'Fingerprint lines')),('koral',QT_TRANSLATE_NOOP('SurfaceStudio', 'Stylised coral')),('kamienie',QT_TRANSLATE_NOOP('SurfaceStudio', 'Pebbles')),('wydmy',QT_TRANSLATE_NOOP('SurfaceStudio', 'Dunes'))],
 QT_TRANSLATE_NOOP('SurfaceStudio', '3D printing only'): [('filotaksja',QT_TRANSLATE_NOOP('SurfaceStudio', 'Phyllotaxis — golden angle')),('truchet',QT_TRANSLATE_NOOP('SurfaceStudio', 'Truchet tiles')),('hilbert',QT_TRANSLATE_NOOP('SurfaceStudio', 'Hilbert curve (8×8 tile)')),('kolczuga',QT_TRANSLATE_NOOP('SurfaceStudio', 'Chain mail')),('luski_kierunkowe',QT_TRANSLATE_NOOP('SurfaceStudio', 'Directional scales')),('pierscienie_zmienne',QT_TRANSLATE_NOOP('SurfaceStudio', 'Rings with increasing pitch')),('gwiazdy',QT_TRANSLATE_NOOP('SurfaceStudio', 'Eight-pointed stars')),('diamenty',QT_TRANSLATE_NOOP('SurfaceStudio', 'Diamond cut'))],
 QT_TRANSLATE_NOOP('SurfaceStudio', 'Custom'): [('mapa',QT_TRANSLATE_NOOP('SurfaceStudio', 'Height map from PNG / SVG')),('rownanie',QT_TRANSLATE_NOOP('SurfaceStudio', 'Mathematical equation'))]
}
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)
def ogranicz(x): return max(0.,min(1.,x))
def troj(x): return 1-2*abs(x%1-.5)
def glad(x): x=ogranicz(x); return x*x*(3-2*x)
def hash2(x,y,ziarno):
    n=(x*374761393+y*668265263+ziarno*1442695041)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return (n^(n>>16))/4294967295

def szum(u,v,ziarno,okres=0):
    i,j=m.floor(u),m.floor(v); a,b=u-i,v-j
    def grad(x,y):
        kat=TAU*hash2(x%okres if okres else x,y,ziarno)
        return m.cos(kat)*(u-x)+m.sin(kat)*(v-y)
    t,s=glad(a),glad(b); d0=grad(i,j)*(1-t)+grad(i+1,j)*t; d1=grad(i,j+1)*(1-t)+grad(i+1,j+1)*t
    return ogranicz(.5+.75*(d0*(1-s)+d1*s))

def voronoi(u,v,ziarno,okres=0):
    i,j=m.floor(u),m.floor(v); d1=d2=10.
    for y in range(j-2,j+3):
        for x in range(i-2,i+3):
            k=x%okres if okres else x
            dx=u-x-.15-.7*hash2(k,y,ziarno); dy=v-y-.15-.7*hash2(k,y,ziarno+17)
            d=dx*dx+dy*dy
            if d<d1: d2,d1=d1,d
            elif d<d2: d2=d
    return m.sqrt(d1),m.sqrt(d2)

@functools.lru_cache(maxsize=3)
def reakcja(ziarno):
    # Model Gray–Scott na okresowej siatce. Stały krok i ziarno zapewniają powtarzalność.
    n=48; a=[1.]*(n*n); b=[0.]*(n*n)
    for k in range(10):
        x=int(hash2(k,0,ziarno)*n); y=int(hash2(k,1,ziarno)*n)
        for j in range(-2,3):
            for i in range(-2,3): q=((y+j)%n)*n+(x+i)%n; a[q]=.5; b[q]=.25
    sasiedzi=[(y*n+(x-1)%n,y*n+(x+1)%n,((y-1)%n)*n+x,((y+1)%n)*n+x) for y in range(n) for x in range(n)]
    for _ in range(650):
        aa=[]; bb=[]
        for q,(l,r,d,g) in enumerate(sasiedzi):
            u,v=a[q],b[q]; uvv=u*v*v
            aa.append(ogranicz(u+.2*(a[l]+a[r]+a[d]+a[g]-4*u)-uvv+.035*(1-u)))
            bb.append(ogranicz(v+.1*(b[l]+b[r]+b[d]+b[g]-4*v)+uvv-(.035+.058)*v))
        a,b=aa,bb
    mn,mx=min(b),max(b); return n,n,tuple((x-mn)/max(mx-mn,1e-12) for x in b)

def mapa(w,h,dane,u,v):
    # Próbkowanie okresowe, interpolacja dwuliniowa.
    x=(u%1)*w; y=(v%1)*h; i,j=int(x),int(y); a,b=x-i,y-j
    def q(i,j): return dane[(j%h)*w+i%w]
    return (1-b)*((1-a)*q(i,j)+a*q(i+1,j))+b*((1-a)*q(i,j+1)+a*q(i+1,j+1))

def przetworz_mape(w,h,dane,odwroc=False,gamma=1.,promien=0):
    """Rysunek -> mapa wysokości: rozmycie okresowe, pełny zakres 0..1, krzywa jasności, odwrócenie."""
    d=list(dane)
    for _ in range(int(promien)):
        d=[(d[y*w+(x-1)%w]+d[y*w+x]+d[y*w+(x+1)%w])/3 for y in range(h) for x in range(w)]
        d=[(d[((y-1)%h)*w+x]+d[y*w+x]+d[((y+1)%h)*w+x])/3 for y in range(h) for x in range(w)]
    lo,hi=min(d),max(d)
    d=[((x-lo)/(hi-lo) if hi>lo else .5)**gamma for x in d]
    # 4 miejsca po przecinku: wynik zapisywany w FCStd (ScianyJSON), a dalsze cyfry nic nie wnoszą.
    return [w,h,[round(1-x,4) for x in d] if odwroc else [round(x,4) for x in d]]

FUNKCJE={'sin':m.sin,'cos':m.cos,'tan':m.tan,'sqrt':m.sqrt,'abs':abs,'min':min,'max':max,'tanh':m.tanh,'floor':m.floor,'ceil':m.ceil,'exp':m.exp,'log':m.log}
@functools.lru_cache(maxsize=16)
def kompiluj(tekst):
    if not isinstance(tekst,str) or len(tekst)>300: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Equation: limit of 300 characters.'))
    drzewo=ast.parse(tekst,mode='eval'); wezly=list(ast.walk(drzewo))
    dozwolone=(ast.Expression,ast.BinOp,ast.UnaryOp,ast.Call,ast.Name,ast.Load,ast.Constant,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Mod,ast.UAdd,ast.USub)
    if len(wezly)>100: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The equation is too complex.'))
    for n in wezly:
        if not isinstance(n,dozwolone): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Element not allowed in the equation; write powers as products.'))
        if isinstance(n,ast.Name) and n.id not in {'u','v','pi','tau',*FUNKCJE}: raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Unknown name in the equation: {0}'), n.id)
        if isinstance(n,ast.Call) and (not isinstance(n.func,ast.Name) or n.func.id not in FUNKCJE or not 1<=len(n.args)<=4): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Function not allowed.'))
        if isinstance(n,ast.Constant) and (type(n.value) not in (int,float) or not -1e6<=n.value<=1e6): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Constant not allowed.'))
    return drzewo

# Interpreter drzewa zamiast eval(): wykonuje tylko węzły sprawdzone w kompiluj (bez eval —
# zalecenie skanera Bandit i zasada najmniejszych uprawnień dla danych z importowanych zestawów).
_DZIALANIA={ast.Add:lambda a,b:a+b,ast.Sub:lambda a,b:a-b,ast.Mult:lambda a,b:a*b,ast.Div:lambda a,b:a/b,ast.Mod:lambda a,b:a%b}
def oblicz(wezel,zmienne):
    if isinstance(wezel,ast.Expression): return oblicz(wezel.body,zmienne)
    if isinstance(wezel,ast.Constant): return float(wezel.value)
    if isinstance(wezel,ast.Name): return zmienne[wezel.id]
    if isinstance(wezel,ast.UnaryOp): x=oblicz(wezel.operand,zmienne); return -x if isinstance(wezel.op,ast.USub) else x
    if isinstance(wezel,ast.BinOp): return _DZIALANIA[type(wezel.op)](oblicz(wezel.left,zmienne),oblicz(wezel.right,zmienne))
    return FUNKCJE[wezel.func.id](*(oblicz(a,zmienne) for a in wezel.args))

def wysokosc(n,u,v,p,okres=0):
    a,b=TAU*u,TAU*v; x,y=u%1-.5,v%1-.5; r=m.hypot(x,y); kat=m.atan2(y,x); z=int(p.get('ziarno',42))
    if n=='proste': return troj(u)
    if n=='skosne_prawe': return troj(u-v)
    if n=='skosne_lewe': return troj(u+v)
    if n in ('romby','romby_wklesle','kratka','kratka_wklesla'):
        h=min(troj(u+v),troj(u-v)) if n.startswith('romby') else min(troj(u),troj(v)); return 1-h if n.endswith('wklesle') else h
    if n=='fale': return .5+.25*(m.sin(a+m.sin(b))+m.cos(b+m.cos(a)))
    if n=='labirynt': return .5+.5*m.tanh(2.5*m.sin(a+2*m.sin(b)))
    if n=='splot': return .5+.5*m.sin(a)*m.sin(b)
    if n=='punkty': return m.sqrt(max(0,1-(r/.43)**2))
    if n=='luski': return m.sin(m.pi*(v%1))**2*m.sin(m.pi*((u+.5*(m.floor(v)%2))%1))**2
    if n=='komorki': return ogranicz(1-abs(m.sin(a)+m.sin(-a/2+m.pi*v)+m.sin(-a/2-m.pi*v))*1.6)
    if n=='piramidy': return max(0,1-2*max(abs(x),abs(y)))
    if n=='stozki': return max(0,1-r/.46)
    if n=='pierscienie': return max(0,1-abs(r-.3)/.1)
    if n=='ryfle': return max(0,1-abs(x)/.24)
    if n=='jodelka': return troj(u+abs(y))
    if n=='szachownica': return .5+.5*m.tanh(5*m.sin(a)*m.sin(b))
    if n=='cegly': return min(glad((.5-abs((u+.5*(m.floor(v)%2))%1-.5))/.08),glad((.5-abs(y))/.12))
    if n=='szesciokaty':
        # Heksagonalne komórki w prostokątnym okresie (dwa rzędy).
        d=min(max(abs(xx),abs(.5*xx+.5*yy),abs(.5*xx-.5*yy)) for xx,yy in ((x,y*2),(x-.5,y*2-1),(x+.5,y*2-1),(x-.5,y*2+1),(x+.5,y*2+1)))
        return glad((d-.30)/.08)
    if n=='trojkaty': return (1+m.sin(a)*m.sin(b)*m.sin(a+b))/2
    if n=='twill': return .5+.5*m.sin(a+2*b)*m.cos(b)
    if n=='spirale': return (1+m.cos(3*kat-TAU*2*r))/2*max(0,1-r/.5)
    if n=='krzyze': return max(0,1-min(abs(x),abs(y))/.12)*max(0,1-max(abs(x),abs(y))/.48)
    if n=='rozety': return max(0,1-r/.5)*(.5+.5*m.cos(6*kat)*m.sin(8*r))
    if n=='oczka': return glad((.44-r)/.08)*glad((r-.19)/.08)
    if n=='gyroid': return .5+.25*(m.sin(a)*m.cos(b)+m.sin(b))
    if n in ('voronoi','voronoi_komorki','skora','mlotek','kamienie','koral'):
        d,e=voronoi(u,v,z,okres); gran=glad((e-d)/.18)
        if n=='voronoi': return 1-gran
        if n=='voronoi_komorki': return gran
        if n=='skora': return gran*(.55+.45*szum(u*2,v*2,z+2,okres*2))
        if n=='mlotek': return ogranicz(d*d*1.6)
        if n=='kamienie': return gran*max(0,1-d*.9)
        return glad((e-d)/.35)*(.5+.5*m.cos(8*d))
    if n=='perlin': return szum(u,v,z,okres)
    if n=='fraktal': return sum(szum(u*2**i,v*2**i,z+i,okres*2**i)/2**i for i in range(4))/1.875
    if n=='kwazikrysztal': return .5+.1*sum(m.cos(TAU*(u*m.cos(i*TAU/5)+v*m.sin(i*TAU/5))) for i in range(5))
    if n=='fibonacci':
        r0=m.hypot(u,v); return .5+.5*glad(r0/.25)*m.cos(13*(m.atan2(v,u)-m.log1p(r0)/(2*m.log((1+m.sqrt(5))/2)/m.pi)))
    if n=='turing': return mapa(*reakcja(z),u/5,v/5)
    if n=='moire': return .5+.25*(m.cos(a+b)+m.cos(.93*a-1.11*b))
    if n=='szum_falowy': return .5+.5*m.sin(a+4*szum(u,v,z,okres))
    if n=='pasy_wirujace': return .5+.5*m.cos(a+3*m.sin(b)+2*m.cos(a+b))
    if n=='kora': return .5+.5*m.sin(a+6*szum(u,v*.25,z,okres))
    if n=='drewno': return .5+.5*m.sin(a+5*szum(u,v*.15,z,okres))
    if n=='rekin': return max(0,1-abs(x)/.2)*(.6+.4*m.cos(b)**2)
    if n=='papilarne': return .5+.5*m.cos(TAU*m.hypot(u+2,v+2)+.5*m.sin(b))
    if n=='wydmy': return .5+.5*m.sin(a+2*m.sin(b*.5))
    if n in FUNKCJE_WZOROW:
        return FUNKCJE_WZOROW[n](u,v,p,okres)
    if n in moletowanie.TYPY:
        # Na walcu i płytce silnik buduje molet dokładny; tu przybliżenie dla
        # podglądu, stożka, kuli, ścian oraz mieszania z drugim wzorem.
        return moletowanie.wysokosc_przyblizona(n,u,v,p)
    if n=='mapa':
        # Kafel: szerokość jednej podziałki, wysokość wg proporcji obrazu (rysunek nie jest rozciągany).
        w,h,d=p['mapa']; return mapa(w,h,d,u,v*w/h)
    if n=='rownanie':
        try: h=oblicz(kompiluj(p['rownanie']),{'u':u,'v':v,'pi':m.pi,'tau':TAU})
        except (ZeroDivisionError,OverflowError,ValueError,TypeError): h=m.inf
        if not m.isfinite(h): raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'The equation returns an infinite value.'))
        return ogranicz(h)
    raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Unknown pattern: {0}'), n)

# ---------------------------------------------------------------- wzory tylko dla druku 3D
# Każda funkcja: (u, v) w podziałkach, wynik 0..1, okresowa w u z okresem
# dzielącym liczbę okresów na obwodzie walca (szew bez nieciągłości).

def grzbiet(d,szer):
    """Profil grzbietu wzdłuż linii: 1 na linii, 0 w odległości szer."""
    return glad(1-d/szer)

@functools.lru_cache(maxsize=16)
def baza_filotaksji(n):
    """Zredukowana baza kraty helikalnej: punkty k*(złoty kąt*n, 1/n) mod n.

    Kolejne punkty spirali generatywnej obracają się o złoty kąt; na walcu
    o obwodzie n podziałek daje to kratę, której najkrótsze wektory to
    parastychy Fibonacciego. Gęstość: jeden guzek na podziałkę².
    """
    a,b=[(m.sqrt(5)-1)/2*n,1/n],[float(n),0.]
    for _ in range(64):
        if a[0]*a[0]+a[1]*a[1]>b[0]*b[0]+b[1]*b[1]: a,b=b,a
        k=round((a[0]*b[0]+a[1]*b[1])/(a[0]*a[0]+a[1]*a[1]))
        if k==0: break
        b=[b[0]-k*a[0],b[1]-k*a[1]]
    return a,b

def filotaksja(u,v,p,okres):
    (a0,a1),(b0,b1)=baza_filotaksji(okres or 21)
    wyz=a0*b1-a1*b0; i=round((u*b1-v*b0)/wyz); j=round((a0*v-a1*u)/wyz)
    d=min(m.hypot(u-(i+di)*a0-(j+dj)*b0,v-(i+di)*a1-(j+dj)*b1) for di in (-1,0,1) for dj in (-1,0,1))
    r=.46*m.hypot(a0,a1)
    return m.sqrt(max(0.,1-(d/r)**2))

def truchet(u,v,p,okres):
    i,j=m.floor(u),m.floor(v); x,y=u-i,v-j
    # Łuki kończą się w środkach boków komórki, więc sąsiednie kafle łączą się w ścieżki.
    if hash2(i%okres if okres else i,j,int(p.get('ziarno',42))+7)<.5: srodki=((0,0),(1,1))
    else: srodki=((1,0),(0,1))
    d=min(abs(m.hypot(x-cx,y-cy)-.5) for cx,cy in srodki)
    return grzbiet(d,.17)

def _hilbert_xy(d,rzad=8):
    x=y=0; s=1; t=d
    while s<rzad:
        rx=1&(t//2); ry=1&(t^rx)
        if ry==0:
            if rx==1: x,y=s-1-x,s-1-y
            x,y=y,x
        x+=s*rx; y+=s*ry; t//=4; s*=2
    return x,y

@functools.lru_cache(maxsize=1)
def odcinki_hilberta():
    """Dla każdej z 8×8 komórek: odcinki krzywej (środki komórek) w jej sąsiedztwie."""
    punkty=[_hilbert_xy(d) for d in range(64)]
    odcinki=[((punkty[k][0]+.5,punkty[k][1]+.5),(punkty[k+1][0]+.5,punkty[k+1][1]+.5)) for k in range(63)]
    return {(i,j):[o for o in odcinki if min(o[0][0],o[1][0])<i+2.5 and max(o[0][0],o[1][0])>i-1.5 and min(o[0][1],o[1][1])<j+2.5 and max(o[0][1],o[1][1])>j-1.5] for i in range(8) for j in range(8)}

def _odl_odcinek(px,py,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=ogranicz(((px-a[0])*dx+(py-a[1])*dy)/(dx*dx+dy*dy))
    return m.hypot(px-a[0]-t*dx,py-a[1]-t*dy)

def hilbert(u,v,p,okres):
    # Cały kafel 8×8 komórek mieści się w jednej podziałce: podziałka 8 mm = kanał co 1 mm.
    x,y=(u%1)*8,(v%1)*8; i,j=min(7,int(x)),min(7,int(y))
    d=min(_odl_odcinek(x,y,a,b) for a,b in odcinki_hilberta()[(i,j)])
    return grzbiet(d,.3)

def kolczuga(u,v,p,okres):
    """Kółka splecione: wysokość pierścienia zmienia się z kątem, dając złudzenie przeplotu."""
    wynik=0.
    for ox,oy,znak in ((0,0,1),(.5,.5,-1)):
        x=(u-ox)%1-.5; y=(v-oy)%1-.5
        for sx in (0,1):
            for sy in (0,1):
                cx,cy=x-sx*(1 if x>0 else -1),y-sy*(1 if y>0 else -1)
                r=m.hypot(cx,cy); kat=m.atan2(cy,cx)
                h=grzbiet(abs(r-.36),.09)*(.72+.28*znak*m.cos(2*kat))
                wynik=max(wynik,h)
    return wynik

def luski_kierunkowe(u,v,p,okres):
    """Łuski z ostrą krawędzią w jednym kierunku: tarcie zależne od kierunku ruchu."""
    rzad=m.floor(v); y=v-rzad; x=(u+.5*(rzad%2))%1-.5
    ksztalt=1-(2*x)**2   # parabola: brzeg łuski bez pionowej stycznej, szew walca ciągły
    return ogranicz(y*ksztalt*1.1)

def pierscienie_zmienne(u,v,p,okres):
    """Podziałka rośnie wzdłuż osi (1 → ok. 1,8 po 10 podziałkach) — niemożliwe stałym radełkiem.

    Rośnie w obie strony od v = 0: początek układu ściany bywa w jej środku, a dawne max(v, 0)
    dawało gładką połowę ściany."""
    k=.08
    return troj(m.copysign(m.log1p(k*abs(v))/k,v))

def gwiazdy(u,v,p,okres):
    x,y=u%1-.5,v%1-.5
    kwadrat=max(abs(x),abs(y))-.3; romb=max(abs(x+y),abs(x-y))/m.sqrt(2)-.3
    gwiazda=min(kwadrat,romb)
    naroze=max(abs(abs(x)-.5),abs(abs(y)-.5))-.09
    return max(grzbiet(abs(gwiazda),.06),grzbiet(abs(naroze),.05),.35*glad(-gwiazda/.08))

def diamenty(u,v,p,okres):
    """Ośmiokątny szlif fasetowy: dwa pierścienie płaszczyzn i tafla — kawałkami płaski."""
    x,y=u%1-.5,v%1-.5
    pawilon=min(1-(x*m.cos(k*m.pi/4)+y*m.sin(k*m.pi/4))/.46 for k in range(8))
    korona=min(.82-(x*m.cos((k+.5)*m.pi/4)+y*m.sin((k+.5)*m.pi/4))/.95 for k in range(8))
    return ogranicz(min(pawilon,korona,.62)/.62)

# Kroki siatki na podziałkę, których wymaga najdrobniejszy szczegół wzoru. Wysokość liczymy tylko
# w wierzchołkach: szczegół drobniejszy niż krok nie znika, lecz zamienia się w szum albo mory
# (aliasing) — tak w 0.9.0 „szlif perłowy” wychodził jako ziarno. Wartości z narzędzia
# narzedzia/probkowanie_wzorow.py (próg 0,3); brak wpisu = PROBKI_DOMYSLNE.
PROBKI_DOMYSLNE=8
PROBKI={'hilbert':32,'piaskowanie':32,'tynk_baranek':20,'dzins':16,'aluminium_szlifowane':80,'bydleca':32,'pumeks':32,
        'trawa':32,'kostka_granitowa':16,'lisc':32,'kamien_dziki':32,'krokodyl':20,'gwiazdy':20,'plyty_chodnikowe':16,
        'cegla_stosowa':20,'cegla_wozowkowa':20,'cegla_krzyzowa':20,'cegla_angielska':20,'perlage':80,'dzianina':16,
        'bieznik_kierunkowy':16,'pikowanie':16,'cegla_polska':20,'jaszczurka':16,'bieznik_zimowy':32,'blacha_ryflowana':16,
        'waz':16,'deski':16,'dachowka':20,'liscie':20,'kolczuga':16,'fibonacci':10,'strus':16,'komorki':10,'oczka':10}

def probki(p):
    """Największe wymaganie spośród wzorów ściany: głównego, drugiego i wzorów stref."""
    kody=[p.get('wzor'),p.get('wzor2')]+[s.get('wzor') for s in p.get('strefy') or ()]
    return max([PROBKI.get(k,PROBKI_DOMYSLNE) for k in kody if k] or [PROBKI_DOMYSLNE])

def krok_wzoru(p):
    """Krok siatki: nie większy niż ustawiony przez użytkownika ani niż wymaga szczegół wzoru."""
    return min(float(p['krok']),float(p['podzialka'])/probki(p))

def zgrub(p,skala):
    """Mniej trójkątów o czynnik skala²: gdy krok wyznacza szczegół wzoru, powiększamy wzór (podziałkę),
    bo rzadsza siatka zamieniłaby go w szum; inaczej zgrubiamy siatkę. Zmienia p w miejscu."""
    klucz='podzialka' if float(p['podzialka'])/probki(p)<float(p['krok']) else 'krok'
    p[klucz]=float(p[klucz])*skala

# Podgląd 2D pokazuje domyślnie 4 okresy; kafel Hilberta ma 8×8 komórek w jednym okresie.
OKRESY_PODGLADU={'hilbert':1,'perlage':1,'dzins':1,'piaskowanie':1,'aluminium_szlifowane':1,'dzianina':2,'tynk_baranek':2,'pumeks':2,'bydleca':2,'trawa':2,'frez_kulowy':2,'krokodyl':2,'strus':2,'jaszczurka':2}

DRUK3D={'filotaksja':filotaksja,'truchet':truchet,'hilbert':hilbert,'kolczuga':kolczuga,'luski_kierunkowe':luski_kierunkowe,'pierscienie_zmienne':pierscienie_zmienne,'gwiazdy':gwiazdy,'diamenty':diamenty}

# Wzory nieokresowe mają łagodnie zszywany pas na obwodzie walca.
NIEOKRESOWE={'kwazikrysztal','fibonacci','moire','papilarne','turing','rownanie','komorki'}
def pole(n,u,v,p,okres=0):
    if okres:
        u%=okres
        if n in NIEOKRESOWE and u>okres-min(1,okres*.25):
            szer=min(1,okres*.25); t=glad((u-okres+szer)/szer)
            return ogranicz((1-t)*wysokosc(n,u,v,p,okres)+t*wysokosc(n,u-okres,v,p,okres))
    return ogranicz(wysokosc(n,u,v,p,okres))

def parametry_strefy(p):
    """Ułamek długości powierzchni, nie współrzędna okresowego wzoru."""
    od,do,pas=(float(p.get(k,d)) for k,d in [('strefa_od',0),('strefa_do',1),('strefa_pas',.05)])
    if not (0 <= od < do <= 1 and 0 < pas <= .5):
        raise Blad(QT_TRANSLATE_NOOP('SurfaceStudio', 'Zone: start < end, range 0–100%, fade > 0 and up to 50%.'))
    return od,do,pas

def maska_strefy(t,p):
    od,do,pas=p.get('strefa_od',0),p.get('strefa_do',1),p.get('strefa_pas',.05)
    if od==0 and do==1: return 1.
    if t<od or t>do: return 0.
    pas=min(pas,(do-od)/2)
    lewa=glad((t-od)/pas) if od>0 else 1.
    prawa=glad((do-t)/pas) if do<1 else 1.
    return lewa*prawa

def relief(u,v,p,okres=0,proporcja=.5):
    maska=maska_strefy(proporcja,p)
    if maska==0: return 0.
    # Kąt jako ścinanie współrzędnej u zapewnia okresowość na walcu.
    u=u+v*m.tan(m.radians(p.get('skos',0)))
    h=pole(p['wzor'],u,v,p,okres)
    drugi=p.get('wzor2','')
    if drugi:
        t=p.get('mieszanie',.5)
        if p.get('gradient',False): t=glad(proporcja)
        h=(1-t)*h+t*pole(drugi,u,v,p,okres)
    return h*maska

# ---------------------------------------------------------------- biblioteka faktur użytkowych
# Import na końcu: moduł korzysta z funkcji pomocniczych zdefiniowanych powyżej.
if __package__:
    from . import wzory_dodatkowe
else:
    import wzory_dodatkowe
FUNKCJE_WZOROW={**DRUK3D,**wzory_dodatkowe.FUNKCJE}
_wlasne=KATALOG.pop('Custom'); KATALOG.update(wzory_dodatkowe.KATALOG); KATALOG['Custom']=_wlasne
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)

# P11g: oryginalne ornamenty inspirowane glifami Majów.
if __package__:
    from . import wzory_majow
else:
    import wzory_majow
FUNKCJE_WZOROW.update(wzory_majow.FUNKCJE)
_wlasne=KATALOG.pop('Custom')
KATALOG[QT_TRANSLATE_NOOP("SurfaceStudio",'Maya-inspired glyph reliefs')]=[
    ('majowie_maska',QT_TRANSLATE_NOOP("SurfaceStudio",'Maya-inspired mask')),
    ('majowie_schody',QT_TRANSLATE_NOOP("SurfaceStudio",'Maya-inspired temple')),
    ('majowie_meander',QT_TRANSLATE_NOOP("SurfaceStudio",'Maya-inspired scroll')),
    ('majowie_wezowy',QT_TRANSLATE_NOOP("SurfaceStudio",'Maya-inspired serpent')),
    ('majowie_stela',QT_TRANSLATE_NOOP("SurfaceStudio",'Maya-inspired stela')),
    ('majowie_sloneczny',QT_TRANSLATE_NOOP("SurfaceStudio",'Maya-inspired sun'))
]
KATALOG['Custom']=_wlasne
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)
PROBKI.update({k:48 for k,_ in wzory_majow.NAZWY})
OKRESY_PODGLADU.update({k:1 for k,_ in wzory_majow.NAZWY})

# P11i: dalsze ornamenty, zachowane wcześniejsze identyfikatory i funkcje.
if __package__:
    from . import wzory_ornamenty
else:
    import wzory_ornamenty
FUNKCJE_WZOROW.update(wzory_ornamenty.FUNKCJE)
_wlasne=KATALOG.pop('Custom')
KATALOG[wzory_majow.KATEGORIA]=[(k,'Maya-inspired geometric frieze' if k=='majowie_wezowy' else n)
                                 for k,n in KATALOG[wzory_majow.KATEGORIA]]
for grupa,pozycje in wzory_ornamenty.KATEGORIE.items():
    KATALOG.setdefault(grupa,[]).extend((k,en) for k,en,pl,proby in pozycje)
KATALOG['Custom']=_wlasne
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)
PROBKI.update(wzory_ornamenty.PROBKI)
OKRESY_PODGLADU.update({k:1 for k in wzory_ornamenty.NAZWY})

# P11m: nowy kod regularnego plastra, historyczna geometria bez zmian.
if __package__:
    from . import wzory_p11m
else:
    import wzory_p11m
FUNKCJE_WZOROW.update(wzory_p11m.FUNKCJE)
_g=KATALOG['Geometric']
_i=next(i for i,(k,n) in enumerate(_g) if k=='szesciokaty')
_g[_i:_i+1]=[(wzory_p11m.PLASTER,'Regular honeycomb'),('szesciokaty','Legacy honeycomb')]
for _g,_w in wzory_p11m.KATALOG.items():
    KATALOG[_g].extend((k,en) for k,en,pl in _w)
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)
PROBKI.update(wzory_p11m.PROBKI)
OKRESY_PODGLADU.update({k:1 for k in wzory_p11m.NAZWY})
OKRESY_PODGLADU[wzory_p11m.PLASTER]=3

# P12: sploty tkackie, węzły celtyckie z nad/pod, klasyczne ornamenty, obraz na całą ścianę.
if __package__:
    from . import wzory_p12
else:
    import wzory_p12
FUNKCJE_WZOROW.update(wzory_p12.FUNKCJE)
_wlasne=KATALOG.pop('Custom')
for _g,_w in wzory_p12.KATALOG.items():
    if _g==wzory_p12.WLASNE:
        _wlasne=_wlasne+[(k,en) for k,en,pl,n,o in _w]
    else:
        KATALOG.setdefault(_g,[]).extend((k,en) for k,en,pl,n,o in _w)
KATALOG['Custom']=_wlasne
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)
PROBKI.update(wzory_p12.PROBKI)
OKRESY_PODGLADU.update(wzory_p12.OKRESY_PODGLADU)
# Obraz na ścianie: rozdzielczość wynika z obrazu, nie z podziałki — krok siatki ustala użytkownik.
PROBKI[wzory_p12.OBRAZ_SCIANA]=1

# Wzory, których układ zależy od ziarna losowego — tylko dla nich panel pokazuje pole „Ziarno”.
# Zbiór sprawdza test (porównanie wyników dla dwóch ziaren); nowy wzór losowy dopisz tutaj.
LOSOWE=frozenset({'voronoi','voronoi_komorki','perlin','fraktal','turing','szum_falowy','skora','kora','drewno','mlotek',
    'koral','kamienie','truchet','waz','krokodyl','bydleca','strus','jaszczurka','trawa','lisc','liscie','pumeks',
    'cegla_wozowkowa','cegla_polska','cegla_angielska','cegla_krzyzowa','cegla_stosowa','kostka_granitowa',
    'plyty_chodnikowe','kamien_dziki','tynk_baranek','deski','dzins','sztruks','aluminium_szlifowane','piaskowanie'})|wzory_p12.LOSOWE

# W2: nowe wzory, bez zmian dotychczasowych kodów i ustawień.
if __package__:
    from . import wzory_p12_w2
else:
    import wzory_p12_w2
FUNKCJE_WZOROW.update(wzory_p12_w2.FUNKCJE)
for _g,_w in wzory_p12_w2.KATALOG.items():
    KATALOG[_g].extend((k,en) for k,en,pl,n,o in _w)
WZORY=tuple(k for grupa in KATALOG.values() for k,_ in grupa)
PROBKI.update(wzory_p12_w2.PROBKI)
OKRESY_PODGLADU.update(wzory_p12_w2.OKRESY_PODGLADU)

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
