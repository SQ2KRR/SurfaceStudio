# Translations / Tłumaczenia

## Status (1.0.0)

The source language of the interface is **English** (556 strings). Coverage is measured by `python narzedzia/tlumaczenia.py sprawdz`.

| Language | Code | Strings | Notes |
|---|---|---|---|
| English | `en` | 556/556 | source text |
| Polski | `pl` | 556/556 | complete; taken from the original Polish interface of 0.8 and adapted |
| Deutsch | `de` | 493/556 (89%) | everything except the long tooltips of the panel fields |
| Français, Italiano, Español, Português (PT, BR), Čeština, Slovenčina, Українська, Русский, Nederlands, 简体中文, 日本語, 한국어 | `fr it es pt-PT pt-BR cs sk uk ru nl zh-CN ja ko` | 251/556 (45%) | main interface: buttons, labels, categories, all 100 pattern names, commands, statuses; tooltips and most error messages in English |

**None of the translations other than Polish has been reviewed by a native speaker.** They were prepared with machine assistance and must be checked before the 1.0 release. Untranslated strings fall back to English automatically.

## How the language is chosen

- Default: the FreeCAD interface language (FreeCAD loads `SurfaceStudio_<code>.qm` from `resources/translations` registered with `Gui.addLanguagePath`).
- Manual choice: panel → **Options → Interface language** (stored in Qt settings `SurfaceStudio/Panel/jezyk`); applies after restarting FreeCAD.
- Saved documents and presets never contain translated text — only identifiers — so a document opens identically in every language.

## Adding or improving a language (no code changes)

1. Copy `freecad/SurfaceStudio/resources/translations/SurfaceStudio.ts` to `SurfaceStudio_<code>.ts`, where `<code>` is the FreeCAD language code with a hyphen (e.g. `sv-SE`, `pt-BR`, `zh-TW`). Set the `language` attribute of `<TS>` (e.g. `sv_SE`).
2. Translate with **Qt Linguist** (or any XML/PO-capable editor, e.g. via Crowdin). Keep placeholders `{0}`, `{1:,}` and HTML tags such as `<b>` unchanged; keep translations short — the panel is narrow.
3. Compile: `python narzedzia/tlumaczenia.py kompiluj` (needs `pyside6-lrelease` or Qt `lrelease`), or *File → Release* in Qt Linguist.
4. Check: `python narzedzia/tlumaczenia.py sprawdz` reports coverage and mismatched placeholders; `python narzedzia/uruchom_testy.py` runs the translation tests.
5. Restart FreeCAD. The new `.qm` file is picked up automatically — both when FreeCAD uses that language and in **Options → Interface language** (the language name comes from Qt; `JEZYKI` in `jezyki.py` only fixes names of the bundled languages).

After code changes, refresh all files with `python narzedzia/tlumaczenia.py aktualizuj` (runs `pyside6-lupdate`; existing translations are kept).

---

## Stan (1.0.0) — skrót po polsku

Tekst źródłowy interfejsu jest angielski (556 napisów). Polski: 556/556; niemiecki: 493/556; trzynaście pozostałych języków: 251/556 — główny interfejs (przyciski, etykiety, kategorie, wszystkie 100 nazw wzorów, polecenia, statusy); dymki i większość komunikatów błędów po angielsku. **Żadne tłumaczenie poza polskim nie było sprawdzone przez rodzimego użytkownika języka** — przygotowano je z pomocą tłumaczenia maszynowego i wymagają weryfikacji przed 1.0.

## Dodanie języka

1. Skopiuj `resources/translations/SurfaceStudio.ts` jako `SurfaceStudio_<kod>.ts` (kod FreeCAD z myślnikiem), ustaw atrybut `language`.
2. Przetłumacz w Qt Linguist (lub np. Crowdin). Nie zmieniaj `{0}`, `{1:,}` ani znaczników `<b>`; pisz krótko — panel jest wąski.
3. `python narzedzia/tlumaczenia.py kompiluj` → plik `.qm`.
4. `python narzedzia/tlumaczenia.py sprawdz` i `python narzedzia/uruchom_testy.py`.
5. Uruchom ponownie FreeCAD. Nowy plik `.qm` jest wykrywany sam — gdy FreeCAD używa tego języka i w **Opcje → Język interfejsu** (nazwa języka z Qt).
