# SPDX-License-Identifier: MIT
"""Atlas A01, seria W3. Okresowe pola wysokości z autorskich konturów.
Mapy powstają podczas budowy, w wykonaniu wystarcza standardowy Python.
"""
from functools import lru_cache, partial
from pathlib import Path

ROZMIAR = 192
# Kod, nazwa EN, nazwa PL, ID badawcze, opis PL, opis EN.
RODZINY = (
    ('Polish folk ornaments', 'Polskie zdobnictwo', (
        ('pl_parzenica', 'Highland heart ornament', 'Parzenica podhalańska', 'PL-01', 'Sercowaty ornament z symetrycznymi zawijasami i liśćmi.', 'Heart-shaped ornament with mirrored scrolls and leaves.'),
        ('pl_leluja', 'Kurpie tree cutout', 'Leluja kurpiowska', 'PL-02', 'Symetryczne drzewko z ażurową koroną.', 'Symmetrical tree inspired by paper cutouts.'),
        ('pl_tulipan', 'Kashubian tulip sprig', 'Tulipan kaszubski', 'PL-08', 'Trzy stylizowane kielichy i wygięte liście.', 'Three stylised blossoms and curved leaves.'),
    )),
    ('Art Nouveau ornaments', 'Secesja', (
        ('se_biczyk', 'Whiplash stems', 'Łodygi biczykowe', 'SE-01', 'Esowate łodygi z płynnym zwężeniem i odgałęzieniami.', 'S-curved stems with flowing tips and branches.'),
        ('se_lilie', 'Stylised lilies', 'Lilie secesyjne', 'SE-02', 'Smukłe łodygi i rozwarte kielichy lilii.', 'Slender stems and open lily blossoms.'),
        ('se_maki', 'Art Nouveau poppies', 'Maki secesyjne', 'SE-04', 'Obłe kwiaty z wyraźnym środkiem i falistymi liśćmi.', 'Rounded blossoms with raised centres and flowing leaves.'),
    )),
    ('Ancient ornaments', 'Sztuka starożytna', (
        ('an_papirus', 'Papyrus and volutes', 'Papirus i woluty', 'AN-02', 'Wachlarz papirusu z symetrycznymi zwojami.', 'Papyrus fan with symmetrical scrolls.'),
        ('an_wedjat', 'Wedjat eye', 'Oko wedjat', 'AN-04', 'Stylizowane oko z charakterystyczną brwią i zawijasem.', 'Stylised eye with distinctive brow and scroll.'),
        ('an_rozeta', 'Framed Assyrian-inspired rosette', 'Rozeta w oprawie asyryjskiej', 'AN-06', 'Sześciopłatkowa rozeta w kwadratowej oprawie.', 'Six-petal rosette within a square frame.'),
    )),
    ('Optical geometry', 'Geometria optyczna', (
        ('op_cafe', 'Cafe Wall relief', 'Café Wall', 'OP-01', 'Przesunięte prostokąty o dwóch wysokościach i proste spoiny.', 'Offset rectangles at two heights with straight joints.'),
        ('op_zollner', 'Zollner-inspired lines', 'Linie Zöllnera', 'OP-02', 'Równoległe osie z naprzemiennymi ukośnymi kreskami.', 'Parallel axes with alternating oblique strokes.'),
        ('op_szachownica', 'Warped checkerboard', 'Szachownica wybrzuszona', 'OP-06', 'Szachownica o zakrzywionej siatce, nie rzeczywista wypukła bryła.', 'Checkerboard on a warped grid, not a bulged solid.'),
    )),
    ('Precision finishing', 'Mechanika precyzyjna', (
        ('mp_jeczmien', 'Barleycorn engraving', 'Gilosz — ziarno jęczmienia', 'MP-01', 'Przesunięte, soczewkowe ziarna z rowkiem środkowym.', 'Staggered lens-shaped grains with a central groove.'),
        ('mp_koszyk', 'Engine-turned basket', 'Giloszowany koszyk', 'MP-03', 'Pola równoległych rowków obrócone naprzemiennie o 90°.', 'Engraved blocks with alternating groove direction.'),
        ('mp_genewskie', 'Geneva stripe relief', 'Pasy genewskie — relief', 'MP-10', 'Szerokie pasy z płytkimi łukami. Nie symuluje połysku metalu.', 'Wide bands with shallow arcs. Does not simulate metal reflectance.'),
    )),
    ('Bionic structures', 'Bionika', (
        ('bi_wazka', 'Dragonfly wing veins', 'Skrzydło ważki — żyłki', 'BI-01', 'Hierarchiczny graf żyłek i żeber, bez otworów przelotowych.', 'Hierarchical network of veins and ribs, without through-holes.'),
        ('bi_okrzemka', 'Centric diatom', 'Okrzemka centryczna', 'BI-02', 'Promieniście ułożone żebra i zagłębienia w obrzeżu.', 'Radial ribs and recesses enclosed by a rim.'),
        ('bi_pennatowa', 'Pennate diatom', 'Okrzemka pennatowa', 'BI-03', 'Wydłużony obrys, centralna oś i poprzeczne żebra.', 'Elongated outline, central axis and transverse ribs.'),
    )),
    ('Animal interlace ornaments', 'Ornamenty zwierzęce', (
        ('zw_weze', 'Interlaced serpents', 'Przeplot dwóch węży', 'ZW-01', 'Dwa pasma z głowami i naprzemiennymi przejściami nad/pod.', 'Two strands with heads and alternating over/under crossings.'),
        ('zw_ryby', 'Paired fish medallion', 'Medalion dwóch ryb', 'ZW-06', 'Dwie ryby w symetrii obrotowej, płetwy i oczy.', 'Two fish in rotational symmetry, fins and eyes.'),
        ('zw_ptaki', 'Paired ornamental birds', 'Para ptaków — ornament', 'ZW-03', 'Lustrzana para ptaków z zawiniętymi ogonami.', 'Mirrored birds with curled tails.'),
    )),
)
KATALOG = {en: tuple((k, n, pl) for k,n,pl,*_ in wpisy) for en,_,wpisy in RODZINY}
NAZWY = {k:n for wpisy in KATALOG.values() for k,n,_ in wpisy}
TLUMACZENIA = {en:pl for en,pl,_ in RODZINY}
TLUMACZENIA.update({n:pl for wpisy in KATALOG.values() for _,n,pl in wpisy})
OPISY = {k:(p+' Autorska interpretacja. W galerii powtarzany kafel; podziałka jest jego bokiem.',
            e+' Original interpretation. Repeating tile in the gallery; pitch is its side length.')
         for _,_,wpisy in RODZINY for k,_,_,_,p,e in wpisy}
# Ustalane przez test błędu interpolacji; niższa liczba ogranicza koszt siatki.
PROBKI = dict(zip(NAZWY, (
    48,48,32, 40,32,40, 48,40,40, 32,64,24, 40,32,24, 40,48,48, 40,40,40,
)))
OKRESY_PODGLADU = {k:1 for k in NAZWY}
OKRESY_PODGLADU.update({k:2 for k in ('op_cafe','op_zollner','mp_jeczmien','mp_koszyk','mp_genewskie')})

@lru_cache(maxsize=24)
def mapa(kod):
    d=(Path(__file__).parent/'ornamenty_p12_w3'/(kod+'.bin')).read_bytes()
    if len(d)!=ROZMIAR**2:
        raise ValueError('Nieprawidłowa mapa ornamentu W3: '+kod)
    return d

def wysokosc(kod,u,v,p=None,okres=0):
    d=mapa(kod); n=ROZMIAR
    x=(u%1.)*n; y=(v%1.)*n; i=int(x); j=int(y); a=x-i; b=y-j
    i1=(i+1)%n; j1=(j+1)%n
    return ((1-b)*((1-a)*d[j*n+i]+a*d[j*n+i1])+b*((1-a)*d[j1*n+i]+a*d[j1*n+i1]))/255.

FUNKCJE = {k:partial(wysokosc,k) for k in NAZWY}
