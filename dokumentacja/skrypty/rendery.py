# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Rendery przykładów (matplotlib, tylko do dokumentacji). Użycie: python rendery.py <katalog przykładów> [plik.png]"""
import sys
from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
K = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('przyklady_0.9')


def render(ax, m, wyciecie, widok, tytul):
    """Trójkąty w całości wewnątrz prostopadłościanu wycięcia, cieniowanie jednym światłem."""
    t = m.triangles
    maska = np.all([((t[:, :, i] >= lo) & (t[:, :, i] <= hi)).all(1) for i, (lo, hi) in enumerate(wyciecie)], axis=0)
    tr, n = m.triangles[maska], m.face_normals[maska]
    swiatlo = np.array([.4, -.5, .75]) / np.linalg.norm([.4, -.5, .75])
    jas = np.clip(.25 + .75 * (n @ swiatlo), .08, 1)
    ax.add_collection3d(Poly3DCollection(tr, facecolors=np.stack([.62 * jas, .68 * jas, .76 * jas, np.ones_like(jas)], 1), edgecolors='none'))
    lo, hi = tr.reshape(-1, 3).min(0), tr.reshape(-1, 3).max(0)
    s, srod = (hi - lo).max() / 2, (hi + lo) / 2
    ax.set_xlim(srod[0] - s, srod[0] + s); ax.set_ylim(srod[1] - s, srod[1] + s); ax.set_zlim(srod[2] - s, srod[2] + s)
    ax.view_init(*widok); ax.set_axis_off(); ax.set_title(tytul, fontsize=10)

def mapa_z_gory(ax, m, z_min, tytul):
    """Wierzchołki górnej ściany barwione wysokością — w rzucie 3D maska i gładki pas giną."""
    v = m.vertices[m.vertices[:, 2] > z_min]
    ax.scatter(v[:, 0], v[:, 1], c=v[:, 2], s=.25, cmap='viridis', rasterized=True)
    ax.set_aspect('equal'); ax.set_axis_off(); ax.set_title(tytul, fontsize=10)


fig = plt.figure(figsize=(14, 14), dpi=110)
w = [('sciana_walcowa_molet_RGE_dokladny', [(8, 16), (-7, 7), (-1, 21)], (14, -5), 'Ściana walcowa — molet RGE dokładny'),
     ('plyta_otwor_maska_szkic_strefy', 3.99, None, 'Płyta z otworem — maska ze szkicu, gładki pas\n(widok z góry, kolor = wysokość)'),
     ('walec_z_zaokragleniem_molet_i_torus', [(12.2, 17), (-8, 8), (11, 24.5)], (18, -5), 'Walec RGE + zaokrąglenie (torus) — punkty'),
     ('sciana_stozkowa_romby', [(5, 16), (-8, 8), (-1, 19.95)], (12, -5), 'Ściana stożkowa — romby'),
     ('sciana_kulista_luski', [(3, 16), (-10, 10), (-1, 16)], (20, -5), 'Ściana kulista — łuski'),
     ('bryla_pokretlo_RGE_30x20', [(8, 16), (-6, 6), (-1, 21)], (12, -5), 'Generator brył: pokrętło RGE'),
     ('bryla_tuleja_RAA_30x20_otwor12', [(5, 16), (-8, 8), (-1, 21)], (12, -5), 'Generator brył: tuleja RAA'),
     ('bryla_stozek_skora_weza', [(5, 16), (-8, 8), (-1, 21)], (12, -5), 'Generator brył: stożek — wąż'),
     ('bryla_plytka_cegla_polska_60x40', [(-1, 30), (-1, 22), (.5, 4)], (38, -60), 'Generator brył: płytka — cegła polska')]
for i, (n, wyc, wid, tyt) in enumerate(w, 1):
    if wid is None:
        mapa_z_gory(fig.add_subplot(3, 3, i), trimesh.load(K / (n + '.stl')), wyc, tyt)
    else:
        render(fig.add_subplot(3, 3, i, projection='3d'), trimesh.load(K / (n + '.stl')), wyc, wid, tyt)
cel = Path(sys.argv[2]) if len(sys.argv) > 2 else K / 'rendery.png'
plt.tight_layout(); plt.savefig(cel); print('zapisano', cel)
