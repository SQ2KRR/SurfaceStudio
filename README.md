<p align="center">
  <img src="docs/media/banner.png" alt="Surface Studio — FreeCAD workbench" width="100%">
</p>
<p align="center"><a href="README.pl.md"><strong>Polski</strong></a> · <strong>English</strong> · <a href="LICENSE">MIT License</a></p>

# Surface Studio for FreeCAD

**Turn ordinary CAD faces into real, functional and decorative 3D surfaces.**

Surface Studio began with a practical question: how can we knurl a part for 3D printing without building hundreds of separate CAD features? It grew into an independent FreeCAD workbench for procedural surface structures, precise knurling and printable reliefs. Instead of applying a visual material, it generates actual geometry that can be exported to a slicer.

| 100 patterns | Parametric workflow | STL / 3MF | Open source |
| :---: | :---: | :---: | :---: |
| Technical, organic and decorative | Keep editing the source solid | Real mesh geometry | MIT · offline · no registration |

## See it in action

![Surface Studio 1.0.0 — organic texture on a real enclosure in FreeCAD](docs/media/organic.png)

*Actual Surface Studio 1.0.0 session in FreeCAD 26.3 on Windows. The enclosure is a real hobby project, not a mock-up.*

| Diamond quilting | Perlage-inspired metal finish |
| :---: | :---: |
| ![Diamond quilting on a model](docs/media/diamond.png) | ![Perlage pattern on a model](docs/media/perlage.png) |

## More than knurling

- **Functional surfaces:** knobs, handles, grips, directional treads and technical patterns.
- **Decorative surfaces:** leather, fabric, paving, organic and mathematical structures, metal-inspired finishes.
- **Precise knurling:** RAA/RBL/RBR/RGE/RGV/RKE/RKV-inspired profiles on supported planar and cylindrical faces, with configurable pitch and profile. No claim of DIN 82 compliance.
- **Flexible placement:** multiple faces, multiple zones, image/sketch masks, edge fade, convex or recessed reliefs and blended patterns.
- **Custom designs:** PNG/JPG/SVG height maps, mathematical expressions and reusable presets.
- **Standalone textured solids:** knobs, sleeves, plates, cones and spheres.

<details>
<summary><strong>Explore the pattern library</strong></summary>

![Catalogue of procedural patterns](dokumentacja/obrazy/katalog_wzorow.png)

[Full pattern catalogue](dokumentacja/KATALOG_WZOROW.md)
</details>

## Designed for real engineering workflows

1. Open a parametric solid and choose **Surface Studio** from the workbench selector.
2. Select one or more faces in the 3D view, choose a pattern and enter pitch, height and other parameters.
3. Preview the pattern and apply it. Heavy calculations run in a separate process with progress and cancellation.
4. Continue editing the original solid using **Solid ↔ relief**. Update the linked relief after changing the model; ambiguous face matches require manual selection.
5. Export the **relief**, rather than both the relief and source body, to STL or 3MF.

![Geometry processing in a separate process, actual FreeCAD session](docs/media/processing.png)

The original solid is preserved. The textured result is a mesh, not a new Part Design BREP feature. It is intended primarily for 3D printing. The exact knurling mode is limited to supported planar/cylindrical faces and compatible settings; curved and freeform surfaces have additional limitations.

## Installation

**Current release: 1.0.0.** Developed and used with FreeCAD 26.3 on Windows. The package declares FreeCAD 1.0 or newer; other versions and platforms need further testing.

1. Download the [source ZIP](https://github.com/SQ2KRR/SurfaceStudio/archive/refs/heads/main.zip) (or the installable ZIP from [Releases](https://github.com/SQ2KRR/SurfaceStudio/releases), when available). The installer macro accepts both archive layouts.
2. In FreeCAD, enable **View → Panels → Python console**. On Windows run:

   ```python
   import os; os.startfile(os.path.join(App.getUserAppDataDir(), "Mod"))
   ```

   On other systems, `print(App.getUserAppDataDir())` shows the user data directory; open its `Mod` subfolder.
3. Close FreeCAD. Move any older Surface Studio installation outside `Mod`, then extract the add-on folder into `Mod` and name it `SurfaceStudio` (the folder must contain `package.xml`).
4. Restart FreeCAD and select **Surface Studio**.

No additional packages should be required for a normal FreeCAD installation. The standard installer macro is also included. Official Addon Manager indexing is planned, not currently claimed.

## Documentation and support

| Resource | Link |
| --- | --- |
| User manual | [English](dokumentacja/MANUAL_EN.md) · [Polski](dokumentacja/INSTRUKCJA.md) |
| Pattern library | [Catalogue](dokumentacja/KATALOG_WZOROW.md) |
| Limitations | [Known limitations](dokumentacja/OGRANICZENIA_I_ZADANIA.md) |
| Translations | [Coverage and contribution guide](dokumentacja/TLUMACZENIA.md) |
| Development | [Developer guide](dokumentacja/DEVELOPERS.md) · [Contributing](CONTRIBUTING.md) |
| Testing | [Test procedure](dokumentacja/PROBY_W_FREECAD.md) · [Measurements](dokumentacja/TESTY_I_POMIARY.md) |
| Report a problem | [Issues](../../issues) |

## Release quality and limitations

Version 1.0.0 is the first public milestone. Practical use of the panel and texture generation is demonstrated in the screenshots above. The supplied development report records 169 automated tests; an independent Linux run passed 131, skipped 38 (Qt tooling unavailable), and found no failures. These are not a certification of all FreeCAD integrations or physical prints. Windows/FreeCAD 26.3 has been used by the author; Linux, macOS and older FreeCAD versions remain unverified in the real application. CI is configured, not yet reported as passing.

- English and Polish are complete in the project translation report; German and 13 additional languages are partial, with English fallback. Translation quality outside Polish has not been independently reviewed.
- Planar, cylindrical, conical, spherical and toroidal faces are implemented. B-spline and revolved surfaces are experimental.
- The current limit is 400,000 triangles per relief. The add-on may increase the pattern pitch or coarsen the mesh to stay within this limit and reports the change. Verify actual dimensions for technical use.
- Mesh checks and printability warnings are helpful, not guarantees. Inspect the result in your slicer before printing. Heavy computation is offloaded; importing and displaying large meshes can still temporarily occupy the GUI.

## Free to use, modify and share

Surface Studio is an independent open-source project, licensed under [MIT](LICENSE). Use it privately or commercially, modify it, redistribute it and build on it. Keep the required copyright and licence notices. Third-party dependencies retain their own licences: [notices](THIRD_PARTY_NOTICES.md).

**Your models remain yours.** Surface Studio imposes no additional restrictions on generated geometry; rights in your own input models still apply. The software is provided without warranty. No activation, subscription, telemetry or mandatory Internet access.

Developed as a practical Polish hobby-engineering project. Maintained by **SQ2KRR and contributors**. Surface Studio is not affiliated with or endorsed by FreeCAD or Microsoft.

[Contributions and reports welcome](CONTRIBUTING.md) · [MIT License](LICENSE)
