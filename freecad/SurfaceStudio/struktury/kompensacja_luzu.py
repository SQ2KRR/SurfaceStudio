# SPDX-License-Identifier: MIT
"""Jawna kompensacja luzu gęstych sieci Y; jednostki mm.

Nie zakłada monotoniczności odstępu względem luzu. Wybiera pierwszy
poprawny z ograniczonej siatki prób, nie optimum ciągłe.
"""
from math import isfinite
from gesty_ciagly_y import gesty_ciagly_y
from odstep_siatek import zmierz
from kontrola_p04 import sprawdz

TOL_MM=1e-7
LICZBA_KROKOW=8


def generuj_z_kompensacja(wymiary,wzor,limit=400000):
    """Wymaga zgody (rezerwa_luzu > 0) na zmianę luzu rozwinięcia.

    Podziałka, grubość, ząb, szerokość mostka i gięcie pozostają stałe.
    Brak rozwiązania w budżecie oznacza odmowę, nie eksport gorszego wyniku.
    Nie ponawia prób po błędzie generatora ani walidatora.
    """
    cel=wzor.get('luz',.25); rezerwa=wzor.get('rezerwa_luzu',0.)
    if (type(cel) not in (int,float) or not isfinite(cel) or cel<=0
            or type(rezerwa) not in (int,float) or not isfinite(rezerwa) or not 0<=rezerwa<=1):
        raise ValueError('Nieprawidłowy luz lub rezerwa kompensacji.')
    if len(wymiary)!=6: raise ValueError('Kompensacja wymaga giętej sieci Y.')
    podzialka=wzor.get('podzialka',10.)
    if type(podzialka) not in (int,float) or not isfinite(podzialka) or podzialka<=0 or cel>.05*podzialka:
        raise ValueError('Nieprawidłowy stosunek luzu do podziałki.')
    maksimum=min(cel+rezerwa,.05*podzialka)
    kandydaci=sorted({cel,*[cel+(maksimum-cel)*i/LICZBA_KROKOW for i in range(1,LICZBA_KROKOW)],maksimum})
    proby=[]; topologia=None
    for luz in kandydaci:
        ob,raport=gesty_ciagly_y(*wymiary[:2],podzialka,wzor.get('zab',1.65),luz,
                                  wzor.get('grubosc',.8),wzor.get('mostek',1.),limit,giecie=wymiary[2:])
        k=sprawdz(ob)
        if any(k[x] for x in ('kolizje','zawieranie','samoprzeciecia_nieincydentne')):
            raise ValueError('Próba kompensacji nie przeszła kontroli geometrii.')
        podpis=tuple((kolor,m.euler_number) for _,kolor,m in ob),raport['obustronny_przeplot']
        if topologia is None: topologia=podpis
        elif podpis!=topologia: raise ValueError('Kompensacja zmienia topologię sieci Y.')
        pomiar=zmierz(ob,cel); pomiar['spelniony']=pomiar['minimum_do_progu_mm']>=cel-TOL_MM
        proby.append({'luz_rozwiniecia_mm':luz,'minimum_do_progu_mm':pomiar['minimum_do_progu_mm']})
        if pomiar['spelniony'] or rezerwa==0:
            raport['pomiar_odstepu']=pomiar
            if rezerwa>0:
                raport['kompensacja_luzu']={'luz_zadany_mm':cel,'luz_rozwiniecia_mm':luz,
                    'maks_luz_rozwiniecia_mm':maksimum,'proby':proby}
            return ob,raport
    raise ValueError('Nie osiągnięto wymaganego luzu w dopuszczalnej rezerwie.')
