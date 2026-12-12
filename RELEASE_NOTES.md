# 1.2.0-rc.1 • 2026-12-12

- W3: 182 patterns and modes; 22 pattern families; 21 new atlas ornaments. Precision 02 and W1 mesh validation optimisation retained.
- W4: native source face selection below the relief, explicit Body tip rebuild, panel export guards. Preserved document identifiers; new view flag added without changing old documents automatically.
- 108 supplementary source strings in 13 language dictionaries, with Portuguese Portugal/Brazil sharing the new terminology. Together with existing Qt catalogues and Polish dictionaries this covers the 204 pattern/family labels across all 16 language variants. Main new navigation labels and W4 statuses (PL/EN). English fallback for untranslated specialist texts.
- No converted font files shipped; MIT and separate third-party notices.
- Local checks: 6/6 W3 methods, including 28 geometry cases; 5/5 RC methods (catalogues, format placeholders, language fallback, W4 source-state logic using test doubles and version). No new native GUI acceptance or print test in this build. Existing W4 FreeCAD 1.0 tests do not certify the full RC package.
- Known limits: no separate placement modes for atlas medallions/borders; optical and bionic reliefs do not guarantee optical/material function. No automatic dependency installation. Maintainer contact still needs confirmation before submission to an official add-on index.

**PL:** Wydanie kandydujące, nie stabilne. Zachowano wszystkie wzory i kokpit Precision 02, dodano W4 i uzupełnienia językowe. Brak pełnego odbioru RC w FreeCAD i niezależnej kontroli wszystkich tłumaczeń.
