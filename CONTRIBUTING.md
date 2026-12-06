# Contributing to Surface Studio

*Po polsku: zgłoszenia i poprawki można pisać po polsku lub po angielsku.*

Surface Studio is an independent community project (not affiliated with the FreeCAD project). Contributions are accepted under the MIT licence of the project.

## Reporting a bug

Please include:

1. Surface Studio version (panel title) and FreeCAD version (*Help → About FreeCAD → Copy to clipboard*).
2. Operating system.
3. Steps to reproduce, what you expected and what happened.
4. The diagnostic report: panel → **Options → Diagnostic report…**. The report is saved locally (path shown in the panel status); home-folder paths and your user name are replaced, but **please read it before attaching** — it contains recent error messages, which may include object or file names.
5. If possible, a small FCStd file that shows the problem.

Surface Studio never sends anything by itself; there is no telemetry.

Report bugs in the repository's *Issues* (address in `package.xml`, `bugtracker`). Until the public repository exists, send reports directly to the maintainer.

## Running the automated trials in FreeCAD

`Proby_SurfaceStudio.FCMacro` (Macro → Macros… → Execute) runs ten trials in temporary documents and writes `SurfaceStudio-proby.json` to the FreeCAD user folder. Attach this file to reports about parametric updates, saving/reopening, undo or toponaming. Details: [dokumentacja/PROBY_W_FREECAD.md](dokumentacja/PROBY_W_FREECAD.md).

## Translations

See [dokumentacja/TLUMACZENIA.md](dokumentacja/TLUMACZENIA.md). Native-speaker review of the existing machine-assisted translations is the most valuable help right now.

## Code

- Read [AGENTS.md](AGENTS.md) (project rules: Polish identifiers without diacritics, comments explaining *why*, short functions, no new dependencies in FreeCAD's Python, English source strings marked for translation).
- Developer overview: [dokumentacja/DEVELOPERS.md](dokumentacja/DEVELOPERS.md); full technical documentation (Polish): [dokumentacja/TECHNICZNA.md](dokumentacja/TECHNICZNA.md).
- Run `python narzedzia/uruchom_testy.py` (Python 3.9+, numpy, PySide6) and `python narzedzia/tlumaczenia.py sprawdz` before submitting. The same checks run in GitHub Actions (`.github/workflows/testy.yml`) together with pyflakes and bandit.
- New patterns are added only when they bring something new for printing — not to increase the count.
- Every source file starts with `SPDX-License-Identifier: MIT`.
