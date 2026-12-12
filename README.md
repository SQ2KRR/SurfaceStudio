# Surface Studio 1.2.0-rc.1 for FreeCAD

[Polski](README.pl.md) · [MIT](LICENSE) · [Issues](https://github.com/SQ2KRR/SurfaceStudio/issues)

An independent FreeCAD workbench for functional and decorative reliefs and 3D-printable spatial structures. **182 patterns and modes, 22 pattern families, Precision 02 (Kaliber)**. The relief is real mesh geometry, not a visual texture. The source solid remains editable. The workbench operates offline; there is no registration or telemetry.

## Install

1. Close FreeCAD. Move any existing `SurfaceStudio` folder out of `Mod` as a backup.
2. Extract the entire `SurfaceStudio` folder into your user `Mod` directory. Run `print(App.getUserAppDataDir())` in the FreeCAD Python console to find the user directory. The resulting path must be `Mod/SurfaceStudio/package.xml`.
3. Restart FreeCAD and select Surface Studio. Use a copy of your model for the first tests.

## Features

- Exact knurling on supported flat and cylindrical faces, decorative reliefs, masks, zones and blended patterns, image-to-height-map and full-face images.
- Seven new ornament families: Polish folk, Art Nouveau, ancient, optical, precision finishing, bionic and animal interlace. Original interpretations, not exact historical reproductions.
- Spatial 3MF constructions: interlaced parts, baskets and other structures. For these, use the separate Python diagnostic and setup instructions in the panel. Requirements are not installed automatically. Ordinary reliefs use FreeCAD's environment.
- New linked surface metadata (`OpisPowierzchniJSON`) for engineering drawings, including requested/applied values where available. It is not a measurement of Ra/Rz or a certificate of standard compliance.
- W4 face-selection mode: select the native solid below the relief. In the relief context menu choose **Enable solid face selection**, or **Show relief mesh only** to inspect a recessed texture. After adding a Part Design operation, choose **Rebuild on Body tip**. If the face correspondence is ambiguous, select the faces manually. Export the relief only; a panel export refuses stale source geometry. FreeCAD's own export commands do not implement this check.

## Languages

English, Polish, German, French, Italian, Spanish, Portuguese (Portugal and Brazil), Czech, Slovak, Ukrainian, Russian, Dutch, Simplified Chinese, Japanese, Korean. Choose Options → Language and restart FreeCAD. All 182 pattern names and 22 family labels have catalogue entries in these 16 language variants. Some specialised help texts and messages in languages other than Polish and English still fall back to English. Translation quality and layout have not been independently reviewed in all languages.

## Release status

Release candidate, not a certified stable release. The W3 geometry tests (21 plates and 7 small cylinders), language data checks and W4 source-state logic tests passed locally. Previous W4 native tests in FreeCAD 1.0 used a separate test environment; this candidate still requires native GUI acceptance on Windows and Linux with FreeCAD 1.1.3, full regression, TechDraw integration and physical prints. The ornament atlas is currently tile-based. Converted fonts are not redistributed; the panel uses installed IBM Plex or system fallbacks. See `RELEASE_NOTES.md` and `THIRD_PARTY_NOTICES.md`.


[Download / Pobierz ZIP](wydania/SurfaceStudio_1.2.0-rc.1_MOD.zip?raw=true)
