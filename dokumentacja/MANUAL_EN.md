# Surface Studio 1.0 — user manual

Surface Studio is an independent community add-on for FreeCAD (not a product of the FreeCAD team). MIT licence, no warranty; you may use the models you create without any restriction. Every document operation can be undone with Ctrl+Z. The source solid is never modified — the relief is a separate mesh object.

Contents: [Features](#features) · [Installation](#installation-update-uninstall) · [Quick start](#quick-start) · [Texturing faces](#texturing-faces) · [Pattern areas](#pattern-areas-zones-masks-holes) · [Further editing](#editing-the-solid-and-updating-the-relief) · [Solid generator](#textured-solid-generator) · [Pattern catalogue](#pattern-catalogue) · [Custom textures](#custom-textures-image-equation-presets) · [Printing](#3d-printing-tips) · [Export](#export) · [Language and options](#language-and-options) · [Limitations](#limitations) · [Troubleshooting](#troubleshooting) · [Reporting bugs](#reporting-bugs) · [Translations](#new-translations) · [Developers](#for-developers)

## Features

- A pattern on selected faces of a solid as a closed printable mesh; several faces of one solid, each with its own pattern, in one relief.
- Exact knurling on flat and cylindrical faces of existing solids (mesh aligned to tooth edges, integer number of teeth around the circumference).
- Planar, cylindrical, conical, spherical and toroidal faces; B-spline and revolved faces — experimental.
- 100 patterns in 12 categories, your own image or equation, blending two patterns.
- Zones, masks from an image or a sketch, a smooth band around holes.
- Parametric relief: update after the solid changes while keeping all patterns; safe refusal when a face is ambiguous.
- Computation in a separate process — FreeCAD does not freeze and cancelling leaves the document untouched.
- Quick preview on the model, watertightness and self-intersection check, printer-profile warnings, STL and 3MF export.

## Installation, update, uninstall

FreeCAD 1.0 or newer is required (used with FreeCAD 26.3 on Windows 11). The add-on installs no Python packages and never connects to the Internet.

Once Surface Studio is listed in FreeCAD's add-on index, the simplest way is *Tools → Addon manager* (which also updates and uninstalls). Without it:

1. Close FreeCAD. Unzip `SurfaceStudio_1.0.0.zip`.
2. In FreeCAD's Python console (View → Panels → Python console) type `import os; os.startfile(App.getUserAppDataDir())` (Windows; on Linux/macOS open the folder printed by `App.getUserAppDataDir()`). Enter `Mod` (create it if missing).
3. Move any older `SurfaceStudio` folder out of `Mod`, then copy the new `SurfaceStudio` folder there (the same content the Addon Manager installs).
4. Start FreeCAD and select the **Surface Studio** workbench.

Installing with a macro: Macro → Macros… → select `Zainstaluj_SurfaceStudio.FCMacro` → Execute, choose the ZIP file (the release ZIP or GitHub's *Download ZIP*). The macro keeps a copy of the previous version in `SurfaceStudio-kopie` and asks you to restart FreeCAD.

Updating works the same way. Reliefs created with earlier versions (0.5 and later) are read and updated without losing face settings (migration tested with FreeCAD mocks — trial B24).

Uninstall: delete `Mod/SurfaceStudio`. User files in the FreeCAD user folder — `SurfaceStudio-zestawy.json` (presets), `SurfaceStudio-pomiary.jsonl` (timings), `SurfaceStudio-bledy.log` (errors), `SurfaceStudio-diagnostyka-*.json/.txt` (reports), `SurfaceStudio-proby.json` (trials) — can be deleted by hand.

## Quick start

1. Open a document with a solid (e.g. a Part Design Pad) and click **Texture faces**.
2. Click a face in the 3D view. Ctrl+click adds or removes another face of the same solid.
3. Pick a category (icons) and a pattern from the gallery, set **Pitch** and **Relief height / tooth depth**.
4. Optionally **Preview on model** — coarser mesh, temporary object, removed when you apply the pattern.
5. **Apply pattern to selected faces** — the green button at the bottom left. Progress is shown; **Cancel** stops without changing the document.
6. **Export STL/3MF** saves the relief for your slicer.

## Toolbar

| Command | Purpose |
|---|---|
| Texture faces | Panel in face mode; clicks in the 3D view pick faces. |
| Face settings | Loads the pattern and parameters of a textured face. |
| Remove relief | Removes the relief from the selected faces (the rest is recomputed). |
| Update relief | Recomputes the selected relief or all out-of-date ones. |
| Solid ↔ relief | Shows the source solid for editing, or the relief again. |
| Textured solid | Panel in standalone-solid mode. |
| Export STL/3MF | Saves the relief to a file for printing. |

## Texturing faces

**Picking faces.** **Pick faces** is on when the panel opens. Clicking an existing relief selects the face of the solid underneath. **Clear selection** deselects all faces.

**Basic parameters.**

- **Pitch** — size of one pattern repeat. On cylinders, cones, spheres and tori an integer number of repeats fits around the circumference, so the real pitch may differ slightly (the panel reports it). The 2D preview caption gives the real size of the area shown — fine patterns are magnified there.
- **Patterns with fine detail** (perlage, Hilbert curve, bricks and paving with joints, sandblasting, plaster, leathers…) need a denser mesh, which the add-on chooses automatically. Until you change the pitch yourself, the panel sets it for the pattern and printer profile so that grooves are not narrower than the nozzle (e.g. perlage: 16 mm for a 0.4 mm nozzle, 2 mm for resin); once you change it, your value stays. If the mesh would exceed the 400,000-triangle limit at the pitch you entered, the add-on does not stop: it enlarges the pattern (or, with a manually reduced mesh step, coarsens the mesh) just enough and says what it changed — your stored settings stay as they are. Minimum pitches of all such patterns: [KATALOG_WZOROW.md](KATALOG_WZOROW.md).
- **Relief height / tooth depth** — height of the pattern above the face (for knurls: groove depth).
- **Relief: Raised / Inward** — inward relief needs an **Allowed depth**, because the add-on does not know the wall thickness.
- **Edge fade / run-out** — width of the band along the face edges in which the pattern fades out. For knurls, a fade equal to the depth gives a 45° chamfer.
- **Maximum mesh step** — a smaller step gives a more faithful pattern but more triangles and longer computation.
- **Additional skew**, **Lean (undercut)**, **Random seed** — pattern skew, overhanging teeth (3D printing only), variant of random patterns.
- **Band start / Band end / Band fade** — a single band along the face (along the axis on a cylinder) where the pattern is applied; for several areas use *Zones* below.

Every field has a tooltip explaining its effect (the **Tooltips** button toggles them).

**Exact knurl.** The option **Exact knurl on flat and cylindrical faces** (on by default) builds a mesh whose edges lie on the tooth edges: the profile is sharp and the triangle count is several times lower than with ordinary sampling. It applies to patterns of the *Exact knurling* category on planar and cylindrical faces without a second pattern, mask or zones. Otherwise the knurl is computed with the ordinary method (height sampling), without an error.

**Knurl tooth parameters**: tooth angle (90° by default), groove helix angle (30°), tooth asymmetry ("default for the type"). A depth below the theoretical one gives a truncated tip. **Lean (undercut)** shifts tips tangentially — teeth overhang like hooks; the mapping is one-to-one, so it cannot create self-intersections.

**Curved faces.** On cones, spheres and tori the pattern scales with the radius — the panel reports the factor when it exceeds 15%. On a sphere the pattern gets denser towards the poles: cover the pole with a larger fade or choose a fine pattern. B-spline and revolved faces need the worker with FreeCAD libraries (not available in compatibility mode) and have not been tried in real FreeCAD yet — treat them as experimental.

**More faces.** Pick other faces, choose another pattern and apply again — with **Add faces to the relief of this solid** checked they join the same relief. Earlier faces keep their settings.

## Pattern areas (zones, masks, holes)

Section **Pattern areas** of the panel.

- **Smooth band around holes** (mm) — around holes and cut-outs of the face (boundary loops shorter than half of the longest one) a smooth band of this width is kept; beyond it the pattern grows over the fade width. Useful near mounting features (screws, pins, washers).
- **Zones on the face** — **Add zone** adds a row: *U from–to %* (around the circumference or along the first face direction), *V from–to %* (along the axis or the second direction), pattern (*(main)* = the pattern selected in the gallery) and height. Up to 16 zones; outside the zones the face stays smooth; where zones overlap the higher relief wins. Zone borders are smoothed.
- **Pattern mask — From image…** — brightness of an image stretched over the whole face: white = pattern, black = smooth (invertible). The image is reduced to 128 px.
- **Pattern mask — From sketch** — select a sketch with a closed contour in the tree, click **From sketch**. The pattern appears inside the contours (a contour inside a contour is a cut-out), projected onto the face along the sketch normal. **Mask transition width** sets a smooth transition at the contour, **Invert mask** swaps inside and outside.
- A mask together with a **Second pattern**: the mask separates the two patterns (first inside, second outside) with a smooth transition.

The sketch mask is stored with the face settings as a contour — after changing the sketch, click **From sketch** and apply the pattern again.

## Editing the solid and updating the relief

1. Select the relief in the tree and click **Solid ↔ relief** (or right-click the relief → *Show source solid*). The solid is visible, the relief hidden.
2. Edit the solid as usual (sketch, Pad, fillets…). After a recompute the relief shows a warning icon, its property *Nieaktualny* (out of date) is true and *Status* explains why.
3. **Update relief** (toolbar or context menu). The pattern and parameters of each face are kept; face numbers (Face1, Face2…) may change — faces are re-identified by geometry (FreeCAD toponaming name when available, exact signature, then the unique nearest face of the same type and direction).
4. If a face cannot be identified unambiguously (it disappeared, or two similar faces appeared), the relief is **not changed** and you are asked to pick the face again.

Update safety: if the solid changes again during the computation, the result computed from the older geometry is discarded and the computation is repeated. With the *AutoAktualizacja* (auto update) property on, further changes are queued — several computations never run at once. Deleting the source solid or closing the document during the computation discards the result without changing anything.

The relief is saved in the FCStd file together with its settings. A copy of the relief (Copy/Paste) keeps the settings; updating the copy works as long as the source solid exists. Double-clicking a relief opens the panel with its faces.

## Textured solid generator

**Textured solid**: choose a shape (cylinder/knob, sleeve, plate, truncated cone, sphere), dimensions (only those used by the shape are shown), a pattern, then **Create solid**. On the cylinder, sleeve and plate a knurl without a second pattern uses a mesh aligned to the teeth. Back to faces: **Texture faces**.

## Pattern catalogue

100 patterns in 12 categories with thumbnails and descriptions: [KATALOG_WZOROW.md](KATALOG_WZOROW.md). **Search patterns…** filters by name in the current language. Pattern identifiers (e.g. `molet_rge`, `romby`) are stored in the document and do not depend on the language — a document opened with another interface language gives the same result.

## Custom textures (image, equation, presets)

**Texture from image**: **Load a PNG / JPG / SVG image…** (up to 10 MB). Brightness = height; the image is reduced to 128 px keeping proportions. Invert, brightness curve and smoothing work on a copy — the original file (up to 1 MB) and the source map are stored with the relief.

**Equation (u, v)**: an expression in pitches with a value of 0–1, e.g. `0.5+0.5*sin(tau*u)*cos(tau*v)`. Allowed: numbers, `u`, `v`, `pi`, `tau`, operators `+ - * / %` and functions `sin cos tan tanh sqrt exp log abs floor ceil min max`; write powers as products (`u*u`). At most 300 characters. The equation is evaluated by the add-on's own interpreter (no `eval`), so it cannot run any code — not even from a preset imported from someone else.

**Presets**: the **Presets** button — save the current settings, apply (click), delete, import, export the library. Library file: `SurfaceStudio-zestawy.json`. Import never overwrites presets with the same name (it appends "(import)"); a preset is validated when applied, like settings typed in the panel. If the library file is damaged, saving a new preset moves it to `SurfaceStudio-zestawy.uszkodzony.json` (for manual recovery) and starts a new library.

## 3D printing tips

- Select a **Printer profile** to get warnings: relief lower than a layer, pitch too small for the nozzle, tooth narrower than the nozzle, thin wall under the grooves, undercut overhang. Warnings never change geometry; the thresholds are starting values to be confirmed with a test print.
- FDM with a 0.4 mm nozzle: knurl pitch of about 1 mm or more, relief height of at least two layers.
- Print knurled cylinders standing up; textured plates with the texture facing up.
- Print undercuts (lean, patterns of the *3D printing only* category) without supports only after a test piece — results depend on printer and material.
- **Global self-intersection check** (on by default) rejects a result with self-intersections before it reaches the document.

## Export

**Export STL/3MF**: binary STL and 3MF (Core), in millimetres. The relief contains the whole solid — export the relief, not the source solid. The relief is a mesh; the add-on does not convert it to BREP. If you need a BREP solid, use FreeCAD's own tools (Part → Create shape from mesh) deliberately — for large meshes it is very slow.

## Language and options

**Options → Interface language**: *Same as FreeCAD* (default) or a chosen language; the change applies after restarting FreeCAD. Missing translations are shown in English. **Restore default settings** resets the panel settings (presets and reliefs are kept). **Diagnostic report…** saves a local report (versions, CPU, memory, timings, recent errors).

## Limitations

- Used and accepted on FreeCAD 26.3 with Windows 11; other FreeCAD versions (1.0 and later), Linux and macOS have not been tried yet. Trial list: [PROBY_W_FREECAD.md](PROBY_W_FREECAD.md) (Polish; the macro `Proby_SurfaceStudio.FCMacro` runs the automated trials and writes `SurfaceStudio-proby.json`).
- Patterns with fine detail need a large pitch (column in the pattern catalogue).
- The relief is a mesh, not a BREP solid; Part Design operations cannot be applied to it.
- Exact knurl: only planar and cylindrical faces without masks, zones or a second pattern.
- B-spline and revolved faces — experimental.
- Translations other than Polish, English and German cover the main interface; longer tooltips are in English.
- Full list (Polish): [OGRANICZENIA_I_ZADANIA.md](OGRANICZENIA_I_ZADANIA.md).

## Troubleshooting

- **Worker error**: a window with the full text (**Copy to clipboard**) and an entry in `SurfaceStudio-bledy.log` (size-limited, home paths anonymised).
- **"Cannot load the FreeCAD libraries in the computation process"**: **Choose Python interpreter…** and select the Python shipped with FreeCAD (`…\FreeCAD 26.3\bin\python.exe`).
- **"To stay within 400,000 triangles the settings were adapted…"**: not an error — the result was made with a larger pitch or a coarser mesh on the faces listed. For the exact values texture a smaller area or fewer faces at once.
- **The pattern looks different from the 2D preview**: check the preview caption (size of the area shown) and the printer-profile warnings — with too small a pitch the pattern detail is finer than can be printed.
- **Time limit exceeded**: increase **Computation time limit** or reduce the triangle count.
- **Out of memory** in the computation process ends only that process; the document is unchanged.
- **The relief does not update**: check *Status* in the property editor; if a face is ambiguous, pick it again.

## Reporting bugs

Include: Surface Studio and FreeCAD versions, the steps, the report from **Options → Diagnostic report…** (a local file — review it before sending) and, if possible, a small FCStd file. Details: [CONTRIBUTING.md](../CONTRIBUTING.md). The add-on never sends anything by itself.

## New translations

See [TLUMACZENIA.md](TLUMACZENIA.md) (bilingual) — a new language is added with a `.ts`/`.qm` file, without code changes.

## For developers

[DEVELOPERS.md](DEVELOPERS.md) (English) and [TECHNICZNA.md](TECHNICZNA.md) (Polish, full).
