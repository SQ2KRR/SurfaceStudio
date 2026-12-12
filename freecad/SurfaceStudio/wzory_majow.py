# SPDX-License-Identifier: MIT
"""Autorskie ornamenty inspirowane kamienną sztuką Majów, nie znaki pisma.
Kafel 12×12, cztery poziomy, płaskie tarasy i ciągłe przejścia.
"""
from functools import partial
from math import floor

KATEGORIA = 'Maya-inspired glyph reliefs'
TLUMACZENIA = {
    KATEGORIA: 'Glify Majów',
    'Maya-inspired mask': 'Maska monumentalna',
    'Maya-inspired temple': 'Schodkowa świątynia',
    'Maya-inspired scroll': 'Zwój kanciasty',
    'Maya-inspired serpent': 'Fryz wężowy',
    'Maya-inspired stela': 'Rzeźbiona stela',
    'Maya-inspired sun': 'Medalion słoneczny',
}
NAZWY = (
    ('majowie_maska','Maya-inspired mask'),
    ('majowie_schody','Maya-inspired temple'),
    ('majowie_meander','Maya-inspired scroll'),
    ('majowie_wezowy','Maya-inspired serpent'),
    ('majowie_stela','Maya-inspired stela'),
    ('majowie_sloneczny','Maya-inspired sun'),
)
MATRYCE = {
    'majowie_maska': (
        '000000000000','011111111110','012222222210','012333333210',
        '012300003210','012320023210','012233332210','012213312210',
        '012230032210','012222222210','011111111110','000000000000',
    ),
    'majowie_schody': (
        '000000000000','000033330000','000032230000','000232232000',
        '000233332000','002222222200','002311132200','022311132220',
        '022333332220','111111111111','122222222221','000000000000',
    ),
    'majowie_meander': (
        '000000000000','033333333330','030000000030','030222220030',
        '030200020030','030203020030','030203330030','030200000030',
        '030222222230','030000000000','033333333330','011111111110',
    ),
    'majowie_wezowy': (
        '000000000000','111111111111','002220002220','003320003320',
        '003332223330','000233333200','000022022000','002220022200',
        '003333333300','002222222200','111111111111','000000000000',
    ),
    'majowie_stela': (
        '000000000000','011111111110','013322223310','013302203310',
        '012223322210','012033330210','012233332210','012203302210',
        '013322223310','013333333310','011111111110','000000000000',
    ),
    'majowie_sloneczny': (
        '000000000000','000110011000','003220022300','032222222230',
        '012233332210','002320023200','002320023200','012233332210',
        '032222222230','003220022300','000110011000','000000000000',
    ),
}
ROZMIAR = 12
PROBKI_NA_KAFEL = 48
SIATKI = {k: tuple(tuple(int(c)/3 for c in r) for r in rows) for k,rows in MATRYCE.items()}


def wspolrzedna(t):
    x = (t % 1.)*ROZMIAR-.5
    i = floor(x)
    a = max(0., min(1., (x-i-.25)*2))
    return i % ROZMIAR, (i+1) % ROZMIAR, a*a*(3-2*a)


def wysokosc(kod,u,v,p=None,okres=0):
    """Ciągłe, okresowe pole wysokości z płaskimi polami."""
    x0,x1,a = wspolrzedna(u)
    y0,y1,b = wspolrzedna(v)
    s = SIATKI[kod]
    h = (1-b)*((1-a)*s[y0][x0]+a*s[y0][x1])+b*((1-a)*s[y1][x0]+a*s[y1][x1])
    return max(0.,min(1.,h))


FUNKCJE = {k: partial(wysokosc,k) for k,_ in NAZWY}
