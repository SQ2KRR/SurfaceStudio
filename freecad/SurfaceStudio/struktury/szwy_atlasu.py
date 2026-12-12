# SPDX-License-Identifier: MIT
"""Deterministyczne rozcinanie nakładających się wysp atlasu płaskiego."""
from collections import defaultdict, deque
from dataclasses import replace
from graf_atlasu import buduj_atlas, nakladanie_rozwiniecia


def rozwin_bez_nakladania(wierzcholki, sciany, *, priorytety=None, szwy=(), maks_ciec=None):
    """Wybiera dodatkowe szwy do rozdzielenia nakładających się ścian.

    Każde cięcie wyłącza jedno dotychczas ciągłe połączenie. Wybiera
    najniższy priorytet na najkrótszej ścieżce (remisy po indeksach).
    Może zmienić rozwinięcie i ponownie połączyć inne krawędzie.
    Gwarancja zakończenia: skończona liczba połączeń; nie gwarantuje
    minimalnej liczby szwów. Przy wyczerpaniu limitu zgłasza błąd.
    """
    priorytety = dict(priorytety or {})
    reczne = set(szwy)
    dodatkowe = set()
    if maks_ciec is not None and (type(maks_ciec) is not int or maks_ciec < 0):
        raise ValueError('Nieprawidłowy limit dodatkowych szwów.')
    while True:
        a = buduj_atlas(wierzcholki, sciany, priorytety=priorytety, szwy=reczne | dodatkowe)
        konflikty = nakladanie_rozwiniecia(a, wierzcholki, sciany)
        if not konflikty:
            a.polaczenia = tuple(replace(p, stan='szew_rozwiniecia') if p.krawedz in dodatkowe else p
                                 for p in a.polaczenia)
            return a
        if maks_ciec is not None and len(dodatkowe) >= maks_ciec:
            raise ValueError('Przekroczono limit dodatkowych szwów rozwinięcia.')
        # Największe pole konfliktu rozpatrujemy jako pierwsze.
        start,cel,_ = min(konflikty, key=lambda p: (-p[2],p[0],p[1]))
        sasiedzi = defaultdict(list)
        for p in a.polaczenia:
            if p.stan == 'ciagle':
                s,t = p.sciany
                sasiedzi[s].append((t,p.krawedz))
                sasiedzi[t].append((s,p.krawedz))
        rodzic = {start:None}
        kolejka = deque([start])
        while kolejka and cel not in rodzic:
            s = kolejka.popleft()
            for t,k in sorted(sasiedzi[s]):
                if t not in rodzic:
                    rodzic[t] = (s,k)
                    kolejka.append(t)
        if cel not in rodzic:
            raise ValueError('Niespójna wyspa atlasu.')
        sciezka = []
        while cel != start:
            cel,k = rodzic[cel]
            sciezka.append(k)
        dodatkowe.add(min(sciezka, key=lambda k: (priorytety.get(k,0),k)))
