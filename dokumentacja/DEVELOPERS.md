# Surface Studio 1.0 — developer overview (English)

Full technical documentation is in Polish: [TECHNICZNA.md](TECHNICZNA.md). Identifiers and comments in the code are Polish (project rule, see `AGENTS.md`); user-facing strings are English and translated with Qt.

## Architecture in one page

- **Add-on layout**: the repository root is the add-on (what the Addon Manager clones into `Mod/SurfaceStudio`): `package.xml` with a top-level `<icon>`, namespace package `freecad.SurfaceStudio` in `freecad/SurfaceStudio/`. Only `freecad/` is needed at run time; `tests/`, `narzedzia/` and `dokumentacja/` are for developers and users reading the docs. No dependency beyond what FreeCAD ships (numpy is optional, pure-Python fallbacks exist).
- **GUI process** (`init_gui.py`, `surface_panel.py`, `obiekt.py`, `zadanie.py`): a non-modal Qt panel, a parametric `Mesh::FeaturePython` relief object linked to the source solid with `PropertyLinkGlobal`, face re-identification after topology changes (toponaming name → exact signature → unique nearest candidate, otherwise refuse and keep the last relief).
- **Worker process** (`silnik.py` started with `QProcess` using FreeCAD's Python): reads a BREP + JSON, tessellates with `Part`, subdivides (`podzial_np.py`: longest-edge bisection + Delaunay flips, numpy), evaluates heights (`wzory*.py`, `maski.py`, optionally in a process pool — `rownolegle.py`), builds exact knurls along tooth edges (`molet_sciany.py`, `moletowanie.py`), checks topology and self-intersections (`walidacja.py`), writes STL/3MF. Progress: JSON lines on stdout. Errors: the last stderr line is JSON `{"szablon": "<English template>", "argumenty": [...]}` translated in the GUI.
- **Mesh density follows the pattern** (0.9.1): heights are sampled at vertices only, so the region step is min(user step, pitch / `wzory.PROBKI[pattern]`) (default 8; up to 80 for perlage), derived by `narzedzia/probkowanie_wzorow.py` from an aliasing measure. The triangle limit never stops the work (0.9.2): `siatka.dopasuj_do_limitu` / `silnik.dopasuj_bryle` enlarge the pattern (or coarsen a manually reduced mesh step) just enough and report it in `info['dopasowanie']`; the panel picks a printable starting pitch for fine patterns until the user changes it. Patterns must be defined for negative u and v.
- **Stale results are never applied**: the GUI records a hash of the source solid when the job starts and discards the result if the solid changed or was deleted meanwhile; auto-updates are queued.
- **Translations**: `translate('SurfaceStudio', text)` in GUI code, `QT_TRANSLATE_NOOP` in data and non-GUI modules, `App::Property` context for property tooltips. FreeCAD's language by default (`Gui.addLanguagePath`), optional manual override with a private `QTranslator`. Any `SurfaceStudio_<code>.qm` dropped into `resources/translations` is picked up without code changes.
- **Security**: equations are parsed with `ast` against a whitelist and evaluated by a small tree interpreter (no `eval`); images and preset files have size limits checked before decoding; logs are size-limited and anonymised; no network access, no telemetry, no `sys.path` changes in FreeCAD's own process.

## Tests and tools

| Command | What it does |
|---|---|
| `python narzedzia/uruchom_testy.py` | all unit tests (FreeCAD mocked; Qt offscreen); writes `testy.log` |
| `python narzedzia/tlumaczenia.py aktualizuj / sprawdz / kompiluj` | lupdate, coverage + placeholder check, lrelease |
| `python narzedzia/probkowanie_wzorow.py` | aliasing analysis of all patterns → `wzory.PROBKI` (several minutes on 2 cores) |
| `python freecad/SurfaceStudio/narzedzia/benchmark.py [out.json]` | local benchmark (no FreeCAD needed) |
| `Proby_SurfaceStudio.FCMacro` in FreeCAD | ten automated trials in real FreeCAD → `SurfaceStudio-proby.json` |
| `python dokumentacja/skrypty/przyklady.py <dir>` | regenerates example STL/3MF with the real worker and verifies them with trimesh |

The mocks reproduce only the parts of the FreeCAD API that the add-on uses; they do not prove compatibility with real FreeCAD. The trials macro exists for that and has **not yet been run**; the first manual trial (0.9.0, FreeCAD 26.3, Windows 11) found the perlage defect fixed in 0.9.1.

## Release checklist (for 1.0)

1. All unit tests and CI green on Linux, Windows and macOS.
2. `Proby_SurfaceStudio.FCMacro`: 10/10 on FreeCAD 1.0 and the current FreeCAD release, at least on Windows.
3. Manual trials from `PROBY_W_FREECAD.md` (selection, preview, visual check of icons, dark theme, HiDPI).
4. Translations reviewed by native speakers (or reduced to reviewed languages).
5. Maintainer e-mail and repository URL filled in `package.xml`; repository public for at least 30 days before submitting to the Addon Manager index.
