# Surface Studio 1.2.0-beta.3 — wygląd STUDIO Precision 02 „Kaliber”

Zmiana wyglądu doku; wzory, silniki i ustawienia jak w 1.2.0-beta.1 (P12).

- Wspólny plik wyglądu `kaliber.py`, bajtowo równy `rt_kaliber.py` w TechDraw Studio 0.7.0-beta9; tokeny `precision_tokens.json` 0.2.0 też równe.
- Akcent Surface Studio — miedź: przycisk główny, zaznaczony wzór, aktywna zakładka, suwaki.
- Pismo IBM Plex Sans, liczby w polach IBM Plex Mono (`czcionki/`, SIL OFL 1.1).
- Nagłówek jak w TechDraw Studio: znak dodatku i przycisk ◐ (motyw, układ zwarty). Dwie listy „Jasny / Standardowy” zniknęły z nagłówka.
- Suwaki pod polami z podziałką jak noniusz; wartość nadal zatwierdza się po puszczeniu.
- Przyciski wyboru (Wypukły / Wgłębny i inne) z ramką i wyraźnym stanem wybranym.
- Komunikat ze znakiem stanu.
- Poprawka: zmiana motywu dopisywała arkusz stylów do poprzedniego, więc rósł on z każdym przełączeniem. Teraz arkusz budowany jest od nowa.

Sprawdzone poza FreeCADem (PySide6 6.12 offscreen, atrapy FreeCAD): 13/13 prób doku, w tym szerokość 335 px. Testy P12 ze źródeł nie były dostępne w tej paczce. **W FreeCAD 26.3 nie uruchamiano.**

- beta.3: wspólny plik wyglądu zgodny z TechDraw Studio 0.7.0-beta9 (przycisk ◐ bez strzałki, cienki pasek postępu).
