# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Przykłady 0.8.0: prawdziwy proces roboczy (silnik.py jak z panelu) + niezależna kontrola trimesh.

Bryły samodzielne (generator brył) oraz reliefy ścian nowych rodzajów powierzchni
na siatkach analitycznych (jak z teselacji FreeCAD). Bez FreeCAD — ściany B-spline
nie są tu generowane, bo wymagają biblioteki Part.
"""
import sys, json, math, subprocess, time
from pathlib import Path
import trimesh   # tylko do niezależnej kontroli; nie jest zależnością dodatku
PROJEKT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJEKT / 'tests'))
from test_powierzchnie import obrotowa
SILNIK = PROJEKT / 'freecad' / 'SurfaceStudio' / 'silnik.py'
CEL = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('przyklady_0.8')
CEL.mkdir(exist_ok=True)
bryla = dict(szerokosc=30, wysokosc=20, grubosc=3, otwor=0, podzialka=1, amplituda=.5, margines=.5, krok=.25,
             kierunek='wypukly', kat_zeba=90, kat_pochylenia=30, kontrola_przeciec=True, eksport_3mf=True)
sciana = dict(wzor='romby', kierunek='wypukly', podzialka=2, amplituda=.4, margines=.8, krok=.3,
              tryb='powierzchnia', kontrola_przeciec=True, eksport_3mf=True)
stozek = obrotowa([(15, 0), (12.5, 10), (10, 20)], 96)
R, rm = 12, 4   # zaokrąglenie: walec z toroidalnym przejściem (ćwierć rury) do płaskiej góry
torus_profil = [(R + rm * math.cos(math.radians(k)), 20 + rm * math.sin(math.radians(k))) for k in range(0, 91, 6)]
kula = obrotowa([(15 * math.cos(math.radians(k)), 15 * math.sin(math.radians(k))) for k in range(0, 76, 3)], 96)
przyklady = {
 'bryla_pokretlo_RGE_30x20': dict(bryla, ksztalt='walec', wzor='molet_rge'),
 'bryla_tuleja_RAA_30x20_otwor12': dict(bryla, ksztalt='walec', otwor=12, wzor='molet_raa', podzialka=1.2, amplituda=.6),
 'bryla_stozek_skora_weza': dict(bryla, ksztalt='stozek', gorna_srednica=18, wzor='waz', podzialka=4, amplituda=.5, krok=.4),
 'bryla_plytka_cegla_polska_60x40': dict(bryla, ksztalt='plytka', szerokosc=60, wysokosc=40, wzor='cegla_polska', podzialka=12, amplituda=.6, krok=.4, eksport_3mf=False),
 'sciana_stozkowa_romby': dict(sciana, sciany=stozek, regiony=[dict(rodzaj='Cone', os=[0, 0, 1], srodek=[0, 0, 0], promien=15, kat=-math.atan(.25), ustawienia={})]),
 'sciana_kulista_luski': dict(sciana, wzor='luski', sciany=kula, margines=1.5, regiony=[dict(rodzaj='Sphere', os=[0, 0, 1], srodek=[0, 0, 0], promien=15, ustawienia={})]),
}
# Walec z zaokrągloną krawędzią: bok (region 1, walec) + zaokrąglenie (region 2, torus) + góra i dół.
n = 96; prof = [(R + rm, 12)] + torus_profil
pk = [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for r, z in prof for i in range(n)]
def pas(j0): return [t for i in range(n) for a, b in [(j0 * n + i, j0 * n + (i + 1) % n)] for t in ((a, b, b + n), (a, b + n, a + n))]
sciany = [dict(punkty=pk, trojkaty=pas(0), region=1),
          dict(punkty=pk, trojkaty=[t for j in range(1, len(prof) - 1) for t in pas(j)], region=2),
          dict(punkty=pk + [(0, 0, 12)], trojkaty=[(len(pk), (i + 1) % n, i) for i in range(n)], region=0),
          dict(punkty=pk + [(0, 0, 24)], trojkaty=[(len(pk), (len(prof) - 1) * n + i, (len(prof) - 1) * n + (i + 1) % n) for i in range(n)], region=0)]
przyklady['walec_z_zaokragleniem_molet_i_torus'] = dict(sciana, sciany=sciany, regiony=[
    dict(rodzaj='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0], promien=R + rm, ustawienia=dict(wzor='molet_rge', podzialka=1.6, amplituda=.5, krok=.2)),
    dict(rodzaj='Toroid', os=[0, 0, 1], srodek=[0, 0, 20], promien=R, promien_maly=rm, ustawienia=dict(wzor='punkty', podzialka=1.6, amplituda=.3))])
# 0.9: molet dokładny na istniejącej ścianie walcowej i ściana płyty z otworem, gładkim pasem i maską ze szkicu.
from test_powierzchnie import obrotowa as _obr  # noqa: E402
from test_molet_sciany import plyta_z_otworem  # noqa: E402
_walec = _obr([(15, 0), (15, 20)], 96)
przyklady['sciana_walcowa_molet_RGE_dokladny'] = dict(sciana, wzor='molet_rge', podzialka=1., amplituda=.5, margines=.5, krok=.25, sciany=_walec,
    regiony=[dict(rodzaj='Cylinder', os=[0, 0, 1], srodek=[0, 0, 0], promien=15, ustawienia={})])
przyklady['plyta_otwor_maska_szkic_strefy'] = dict(sciana, wzor='romby', wzor2='punkty', podzialka=2., amplituda=.4, margines=.4,
    krok=.3, margines_otworow=1.5, sciany=plyta_z_otworem(40., 4., 6.), regiony=[dict(rodzaj='Plane', ustawienia=dict(
        maska_szkic=dict(baza=[0, 0, 4], ex=[1, 0, 0], ey=[0, 1, 0], przejscie=1.,
                         wielokaty=[[[2, 2], [38, 2], [38, 15], [2, 15]], [[2, 25], [38, 25], [38, 38], [2, 38]]])))])
wyniki = {}
for nazwa, p in przyklady.items():
    (CEL / (nazwa + '.json')).write_text(json.dumps(p, ensure_ascii=False), encoding='utf-8')
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, str(SILNIK), str(CEL / (nazwa + '.json')), str(CEL / (nazwa + '.stl'))], capture_output=True, text=True)
    czas = time.perf_counter() - t0
    if r.returncode:
        print(nazwa, 'BŁĄD', r.stderr[-400:]); continue
    info = json.loads(r.stdout.splitlines()[-1])
    m = trimesh.load(CEL / (nazwa + '.stl'))
    wyniki[nazwa] = dict(info=info, czas_s=round(czas, 2), trimesh=dict(szczelna=bool(m.is_watertight), orientacja=bool(m.is_winding_consistent),
                         objetosc_mm3=round(float(m.volume), 1), bryla=bool(m.is_volume), wymiary_mm=[round(float(x), 3) for x in m.extents]))
    if 'sciany' in p:   # w JSON zostawiamy parametry, nie całą siatkę źródłową
        (CEL / (nazwa + '.json')).write_text(json.dumps({k: v for k, v in p.items() if k != 'sciany'}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"{nazwa:40s} tr={info['trojkaty']:7d} {czas:6.2f}s szczelna={m.is_watertight} orient={m.is_winding_consistent} V={m.volume:10.1f} wym={[round(float(x),2) for x in m.extents]} {({k:v for k,v in info.items() if k!='trojkaty'})}")
(CEL / 'wyniki_weryfikacji.json').write_text(json.dumps(wyniki, ensure_ascii=False, indent=1), encoding='utf-8')
