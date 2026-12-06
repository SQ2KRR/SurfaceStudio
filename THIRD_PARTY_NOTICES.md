# Third-party notices / Informacje o komponentach zewnętrznych

Surface Studio does **not** bundle or redistribute any third-party code, fonts or images. All files of the add-on (Python code, SVG icons, PNG pattern thumbnails, translation files, documentation and images) were written or generated within this project and are covered by the project's [MIT licence](LICENSE).

At run time Surface Studio uses the following components, which are supplied by FreeCAD (or by the user's Python) and remain under their own licences:

| Component | Used for | Licence | Supplied by |
|---|---|---|---|
| FreeCAD (App, Gui, Part, Mesh, Sketcher) | host application, geometry, document objects | LGPL-2.1-or-later | FreeCAD installation |
| Qt 5/6 via PySide2/PySide6 (`PySide` module of FreeCAD) | user interface, translations (QTranslator) | LGPL-3.0 (Qt for Python) | FreeCAD installation |
| numpy | mesh subdivision, distance fields, candidate filtering in the self-intersection check | BSD-3-Clause | FreeCAD installation (optional: pure-Python fallbacks exist) |
| Python standard library | everything else | PSF-2.0 | FreeCAD installation |

Development-only tools (not shipped, not needed by users): PySide6 (tests, `pyside6-lupdate`/`pyside6-lrelease` for translations), trimesh (MIT, independent verification of example meshes), matplotlib (PSF-compatible, renders for documentation), pyflakes (MIT), bandit (Apache-2.0).

Algorithms implemented from published descriptions (no code copied): Möller–Trumbore-style triangle–triangle intersection test, longest-edge (Rivara) bisection, Delaunay edge flipping, Sutherland–Hodgman polygon clipping, Gray–Scott-like reaction–diffusion approximation, Truchet tiles, Hilbert curve, Voronoi noise.

## Compatibility of MIT with the FreeCAD add-on ecosystem

FreeCAD is LGPL-2.1-or-later. An add-on that only *uses* FreeCAD's public Python API and does not include FreeCAD code may be published under MIT; the FreeCAD Addon Academy lists MIT among licences recognised for add-ons. Qt/PySide is used through FreeCAD as a dynamically loaded library, which LGPL permits. numpy (BSD-3-Clause) is permissive. No component imposes copyleft terms on Surface Studio's own code.

## Models created with Surface Studio

Surface Studio places **no restrictions** on the models, meshes, STL/3MF files and documents you create with it. They are yours to use, modify, sell and share. (The licence of FreeCAD and of your own source models still applies to those, as usual.)

---

**PL (skrót):** Surface Studio nie zawiera kodu, czcionek ani grafik osób trzecich; wszystkie pliki dodatku są objęte licencją MIT. W czasie działania korzysta z FreeCAD (LGPL-2.1-or-later), Qt/PySide (LGPL-3.0), numpy (BSD-3-Clause) i Pythona (PSF) — dostarczanych przez instalację FreeCAD, na ich własnych licencjach. Modele utworzone w Surface Studio należą do Ciebie: projekt nie nakłada na nie żadnych ograniczeń.
