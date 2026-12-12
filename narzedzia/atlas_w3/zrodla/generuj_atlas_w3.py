# SPDX-License-Identifier: MIT
"""Budowa autorskich map atlasu W3. NumPy, SciPy i Pillow tylko na etapie budowy."""
from math import sin, cos, pi, tau, sqrt
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image, ImageDraw

N=192
S=3
D=N*S

def glad(t):
    t=np.clip(t,0,1); return t*t*(3-2*t)

def bezier(p):
    """Łańcuch krzywych sześciennych: punkt startu i kolejne trójki sterujące."""
    p=np.asarray(p,float); wynik=[p[0]]
    assert (len(p)-1)%3==0
    for i in range(1,len(p),3):
        a,b,c,d=p[i-1:i+3]
        for t in np.linspace(0,1,25)[1:]: wynik.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
    return np.asarray(wynik)

class Relief:
    def __init__(self): self.h=np.zeros((N,N))
    def warstwa(self,rysuj,h=1.,zbocze=.025,usun=False):
        im=Image.new('L',(D,D)); r=ImageDraw.Draw(im); rysuj(r)
        m=np.asarray(im.resize((N,N),Image.Resampling.LANCZOS))>=128
        if not m.any(): raise ValueError('Pusta warstwa')
        # Odległość okresowa zachowuje zgodność szwu, także dla pasów.
        t=np.tile(m,(3,3)); od=(distance_transform_edt(t)-distance_transform_edt(~t))[N:2*N,N:2*N]/N
        z=glad(.5+od/max(zbocze,.01))
        self.h=np.minimum(self.h,1-z) if usun else np.maximum(self.h,h*z)
    def linia(self,p,s=.048,h=1.,lustrz=False,usun=False):
        p=np.asarray(p,float)
        def rysuj(r):
            for q in (p, np.column_stack((1-p[:,0],p[:,1]))) if lustrz else (p,):
                k=[tuple(x*D) for x in q]; w=max(1,round(s*D)); r.line(k,fill=255,width=w,joint='curve')
                for x,y in (k[0],k[-1]): r.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
        self.warstwa(rysuj,h,usun=usun)
    def krzywa(self,p,**kw): self.linia(bezier(p),**kw)
    def pole(self,p,h=1.,lustrz=False,usun=False):
        p=np.asarray(p,float)
        def rysuj(r):
            for q in (p,np.column_stack((1-p[:,0],p[:,1]))) if lustrz else (p,): r.polygon([tuple(x*D) for x in q],fill=255)
        self.warstwa(rysuj,h,usun=usun)
    def obrys(self,p,**kw): self.pole(bezier(p),**kw)
    def elipsa(self,x,y,a,b,h=1.,kat=0.,usun=False):
        t=np.linspace(0,tau,100); ca,sa=cos(kat),sin(kat)
        self.pole(np.column_stack((x+a*np.cos(t)*ca-b*np.sin(t)*sa,y+a*np.cos(t)*sa+b*np.sin(t)*ca)),h,usun=usun)
    def spirala(self,x,y,a,k=1.,h=1.,s=.043):
        t=np.linspace(0,1,100); kat=k*t*tau*1.12; rr=a*(1-t*.86)
        self.linia(np.column_stack((x+rr*np.cos(kat),y+rr*np.sin(kat))),s,h)
    def wynik(self): return self.h

def parzenica():
    r=Relief()
    r.krzywa([(.5,.91),(.4,.72),(.09,.49),(.13,.25),(.16,.07),(.4,.07),(.5,.28)],s=.064,lustrz=True)
    r.krzywa([(.5,.87),(.45,.7),(.26,.64),(.26,.46),(.26,.27),(.46,.29),(.42,.42)],s=.043,lustrz=True)
    for x,k in ((.33,1),(.67,-1)): r.spirala(x,.43,.09,k,s=.04,h=.8)
    r.obrys([(.5,.18),(.37,.08),(.44,.035),(.5,.055),(.56,.035),(.63,.08),(.5,.18)],h=.75)
    r.elipsa(.5,.66,.044,.08,h=.85); return r.wynik()

def leluja():
    r=Relief(); r.linia([(.5,.9),(.5,.15)],s=.066)
    for y,a in ((.69,.32),(.48,.25),(.28,.17)):
        r.obrys([(.5,y+.09),(.5-a,y+.04),(.5-a,y-.17),(.5-a*.55,y-.13),(.5-a*.15,y-.09),(.46,y+.015),(.5,y+.09)],lustrz=True,h=.9)
        r.krzywa([(.5,y+.035),(.34,y+.04),(.28,y-.015),(.5-a,y-.03)],s=.032,lustrz=True,usun=True)
    r.elipsa(.5,.13,.09,.08); r.pole([(.3,.91),(.7,.91),(.61,.8),(.39,.8)],h=.9); return r.wynik()

def tulipan():
    r=Relief()
    for x,y in ((.25,.36),(.5,.18),(.75,.36)):
        r.krzywa([(.5,.88),(.5,.62),(x,.57),(x,y+.12)],s=.037,h=.72)
        r.obrys([(x-.12,y-.06),(x-.08,y+.01),(x-.04,y-.045),(x,y-.10),(x+.04,y-.045),(x+.08,y+.01),(x+.12,y-.06),(x+.12,y+.14),(x-.12,y+.14),(x-.12,y-.06)],h=1.)
    r.obrys([(.48,.77),(.17,.79),(.11,.55),(.12,.48),(.34,.53),(.47,.67),(.48,.77)],h=.85,lustrz=True); return r.wynik()

def biczyk():
    r=Relief()
    # Moduł o gładko zamkniętym obrysie, bez urwanych łodyg na brzegu.
    r.obrys([(.18,.92),(.12,.56),(.83,.62),(.78,.28),(.76,.11),(.57,.10),(.62,.07),(.98,.04),(.95,.47),(.7,.58),(.39,.72),(.27,.75),(.25,.92)],h=1.)
    r.krzywa([(.44,.67),(.4,.4),(.16,.4),(.19,.17)],s=.047,h=.8)
    r.obrys([(.19,.3),(.04,.23),(.14,.08),(.27,.06),(.34,.22),(.24,.27),(.19,.3)],h=.87)
    r.krzywa([(.59,.53),(.83,.76),(.91,.67),(.87,.87)],s=.044,h=.75)
    r.elipsa(.86,.85,.047,.09,kat=.4,h=.9); return r.wynik()

def lilie():
    r=Relief()
    for x,y in ((.34,.27),(.67,.37)):
        r.krzywa([(.5,.92),(.46,.64),(x,.58),(x,y+.1)],s=.042,h=.74)
        r.obrys([(x,y+.13),(x-.14,y+.09),(x-.16,y-.06),(x-.19,y-.13),(x-.07,y-.11),(x-.025,y-.07),(x,y-.015),(x+.02,y-.10),(x+.13,y-.15),(x+.17,y-.12),(x+.12,y+.06),(x+.08,y+.12),(x,y+.13)],h=1.)
        r.krzywa([(x,y+.1),(x-.035,y+.04),(x+.015,y-.04),(x+.05,y-.08)],s=.025,h=.8,usun=True)
    r.obrys([(.48,.81),(.25,.68),(.11,.70),(.09,.56),(.37,.51),(.46,.64),(.48,.81)],h=.7,lustrz=True); return r.wynik()

def maki():
    r=Relief()
    for x,y in ((.32,.3),(.68,.46)):
        r.krzywa([(.5,.92),(.42,.7),(x,.66),(x,y)],s=.039,h=.7)
        for a in np.linspace(0,tau,5,endpoint=False): r.elipsa(x+.083*cos(a),y+.083*sin(a),.098,.072,.85,a)
        r.elipsa(x,y,.066,.066,1.)
        for a in np.linspace(0,tau,6,endpoint=False): r.elipsa(x+.043*cos(a),y+.043*sin(a),.011,.011,usun=True)
    r.obrys([(.47,.82),(.2,.82),(.15,.64),(.12,.57),(.31,.59),(.42,.66),(.47,.82)],h=.8,lustrz=True); return r.wynik()

def papirus():
    r=Relief(); r.linia([(.5,.9),(.5,.46)],s=.06,h=.8)
    for a in np.linspace(-1.03,1.03,9):
        x,y=.5+.38*sin(a),.53-.42*cos(a)
        r.krzywa([(.5,.53),(.5+.13*sin(a),.4),(x,y+.08),(x,y)],s=.045,h=.95)
        r.elipsa(x,y,.036,.053,kat=a,h=1.)
    for x,k in ((.27,-1),(.73,1)): r.spirala(x,.71,.13,k,h=.85,s=.05)
    r.linia([(.14,.9),(.86,.9)],s=.052,h=.7); return r.wynik()

def wedjat():
    r=Relief()
    r.krzywa([(.12,.46),(.34,.18),(.64,.24),(.89,.43),(.65,.61),(.35,.64),(.12,.46)],s=.053)
    r.krzywa([(.12,.29),(.35,.09),(.63,.12),(.85,.26)],s=.061,h=.85)
    r.elipsa(.50,.44,.103,.117,h=1.)
    r.pole([(.48,.55),(.58,.55),(.49,.85),(.44,.85)],h=.92)
    r.krzywa([(.68,.53),(.66,.65),(.88,.7),(.78,.84),(.69,.94),(.53,.82),(.65,.76)],s=.057,h=.9); return r.wynik()

def rozeta():
    r=Relief(); r.linia([(.08,.08),(.92,.08),(.92,.92),(.08,.92),(.08,.08)],s=.052,h=.65)
    for a in np.linspace(0,tau,6,endpoint=False): r.elipsa(.5+.2*cos(a),.5+.2*sin(a),.20,.094,h=.93,kat=a)
    r.elipsa(.5,.5,.1,.1,h=1.); return r.wynik()

def optyczne(k):
    y,x=np.mgrid[0:N,0:N]/N
    if k=='op_cafe':
        j=np.floor(y*4); xx=(x*4+.5*(j%2))%1; yy=(y*4)%1
        h=np.where((np.floor(x*4+.5*(j%2))+j)%2==0,.95,.25)
        return h*glad(np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy))/.11)
    if k=='op_zollner':
        j=np.floor(x*4); xx=(x*4)%1-.5; yy=(y*5+np.where(j%2==0,xx,-xx))%1-.5
        return np.maximum(glad((.09-abs(xx))/.05),.86*glad((.12-abs(yy))/.07)*glad((.43-abs(xx))/.12))
    dx=x-.5; dy=y-.5; a=1+.8*np.exp(-12*(dx*dx+dy*dy))
    xx=(dx*a+.5)*6; yy=(dy*a+.5)*6
    # Wygaszenie na obrzeżu zachowuje okresowość kafla mimo odkształcenia.
    h=.5+.5*np.tanh(3*np.sin(pi*xx)*np.sin(pi*yy)); marg=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    return h*glad(marg/.06)

def mechaniczne(k):
    y,x=np.mgrid[0:N,0:N]/N
    if k=='mp_jeczmien':
        j=np.floor(y*4); xx=(x*2+.5*(j%2))%1-.5; yy=(y*4)%1-.5
        a=glad((1-(xx/.47)**2-(yy/.43)**2)/.4)
        return a*(.72+.28*glad(abs(yy)/.10))
    if k=='mp_koszyk':
        xx=x*2; yy=y*2; j=(np.floor(xx)+np.floor(yy))%2
        q=np.where(j==0,xx,yy); br=np.minimum(np.minimum(xx%1,1-xx%1),np.minimum(yy%1,1-yy%1))
        return glad(br/.055)*(.35+.65*(.5+.5*np.cos(tau*q*3)))
    a=(x*3)%1; b=(y+0.12*np.cos(tau*a))%1
    return glad(np.minimum(a,1-a)/.10)*(.50+.24*np.cos(tau*b*4)+.2*np.cos(tau*a))

def wazka():
    r=Relief(); obrys=bezier([(.09,.82),(.18,.45),(.4,.15),(.81,.12),(.96,.18),(.91,.49),(.73,.64),(.49,.85),(.22,.91),(.09,.82)])
    r.linia(obrys,s=.05,h=.86)
    os=bezier([(.1,.82),(.33,.63),(.54,.42),(.83,.19)]); r.linia(os,s=.057)
    # Dwie rodziny żeber głównych i łączniki; każdy koniec styka się z żebrem/obrysem.
    lewa=[(.21,.56),(.35,.37),(.53,.22),(.72,.14)]; prawa=[(.30,.87),(.48,.80),(.66,.69),(.82,.52)]
    punkty=[os[i] for i in (5,10,15,20)]
    for a,b,c in zip(punkty,lewa,prawa): r.linia([b,a,c],s=.032,h=.84)
    for i in range(3):
        for strona in (lewa,prawa): r.linia([strona[i],(np.asarray(punkty[i])+punkty[i+1])/2,strona[i+1]],s=.021,h=.60)
    return r.wynik()

def okrzemka():
    r=Relief(); t=np.linspace(0,tau,180); r.linia(np.column_stack((.5+.425*np.cos(t),.5+.425*np.sin(t))),s=.052,h=.9)
    for a in np.linspace(0,tau,18,endpoint=False):
        r.linia([(.5+.17*cos(a),.5+.17*sin(a)),(.5+.407*cos(a),.5+.407*sin(a))],s=.022,h=.8)
    r.elipsa(.5,.5,.12,.12,h=.95); r.elipsa(.5,.5,.061,.061,usun=True); return r.wynik()

def pennatowa():
    r=Relief(); r.krzywa([(.5,.06),(.13,.26),(.13,.74),(.5,.94),(.87,.74),(.87,.26),(.5,.06)],s=.046)
    r.linia([(.5,.08),(.5,.92)],s=.055,h=.87)
    for y in np.linspace(.20,.80,9):
        szer=.265*sqrt(max(0,1-((y-.5)/.43)**2)); r.linia([(.5-szer,y-.025),(.5,y),(.5+szer,y-.025)],s=.025,h=.72)
    return r.wynik()

def weze():
    r=Relief(); t=np.linspace(.13,.87,200); x=.5+.20*np.cos((t-.13)/.74*tau*1.5)
    a=np.column_stack((x,t)); b=np.column_stack((1-x,t))
    r.linia(a,s=.075,h=.82); r.linia(b,s=.075,h=.82)
    # Trzy znane przecięcia. Lokalnie usuwamy dolne pasmo i odtwarzamy górne.
    for i,j in enumerate((33,99,166)):
        dol,gora=(b,a) if i%2==0 else (a,b)
        r.linia(dol[j-10:j+11],s=.103,usun=True)
        r.linia(gora[j-14:j+15],s=.075,h=1.)
    for p,kat in ((a[0],.65),(b[-1],-.65)):
        r.elipsa(*p,.066,.09,kat=kat,h=1.); r.elipsa(p[0],p[1]-.025,.014,.014,usun=True)
    return r.wynik()

def ryby():
    r=Relief()
    r.obrys([(.18,.50),(.06,.18),(.42,.09),(.56,.24),(.7,.42),(.43,.58),(.18,.50)],h=.88)
    r.pole([(.18,.50),(.06,.38),(.065,.65)],h=.77)
    r.pole([(.32,.23),(.25,.10),(.43,.18)],h=.85)
    r.elipsa(.49,.29,.041,.041,usun=True)
    r.krzywa([(.38,.25),(.31,.28),(.31,.38),(.39,.41)],s=.028,usun=True)
    r.krzywa([(.2,.39),(.26,.31),(.28,.36),(.24,.45)],s=.025,usun=True)
    # Druga ryba przez obrót 180°, z przesunięciem w pionie, bez nakładania sylwetek.
    a=r.h.copy(); r.h=np.maximum(a,np.flip(a,(0,1)))
    return r.wynik()

def ptaki():
    r=Relief()
    r.obrys([(.42,.39),(.20,.27),(.13,.48),(.19,.57),(.10,.71),(.19,.87),(.32,.81),(.47,.71),(.37,.50),(.42,.39)],h=.85,lustrz=True)
    r.elipsa(.39,.35,.075,.088,h=1.); r.elipsa(.61,.35,.075,.088,h=1.)
    r.pole([(.43,.34),(.50,.40),(.43,.43)],h=.92,lustrz=True)
    for x in (.39,.61): r.elipsa(x,.33,.017,.017,usun=True)
    r.krzywa([(.20,.62),(.43,.47),(.39,.76),(.23,.72)],s=.043,lustrz=True,usun=True)
    for x,k in ((.24,1),(.76,-1)): r.spirala(x,.76,.10,k,h=.95,s=.035)
    return r.wynik()

FUNKCJE={'pl_parzenica':parzenica,'pl_leluja':leluja,'pl_tulipan':tulipan,
         'se_biczyk':biczyk,'se_lilie':lilie,'se_maki':maki,'an_papirus':papirus,'an_wedjat':wedjat,'an_rozeta':rozeta,
         'bi_wazka':wazka,'bi_okrzemka':okrzemka,'bi_pennatowa':pennatowa,'zw_weze':weze,'zw_ryby':ryby,'zw_ptaki':ptaki}
for k in ('op_cafe','op_zollner','op_szachownica'): FUNKCJE[k]=lambda k=k:optyczne(k)
for k in ('mp_jeczmien','mp_koszyk','mp_genewskie'): FUNKCJE[k]=lambda k=k:mechaniczne(k)

def generuj(cel):
    cel=Path(cel); cel.mkdir(parents=True,exist_ok=True)
    for k,f in FUNKCJE.items():
        a=np.asarray(f(),float)
        assert a.shape==(N,N) and np.isfinite(a).all() and a.min()>=0 and a.max()<=1.00001,k
        # Gładka interpolacja bez szumu kwantyzacji i zachowanie okresu.
        a=gaussian_filter(a,.65,mode='wrap')
        (cel/(k+'.bin')).write_bytes(np.rint(np.clip(a,0,1)*255).astype('uint8').tobytes())

if __name__=='__main__': generuj(sys.argv[1])
