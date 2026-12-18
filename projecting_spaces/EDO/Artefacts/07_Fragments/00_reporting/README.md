# Reporting

Dieser Ordner enthält datierte Statusberichte im Format
`YYYY-MM-DD_HHMM_<Titel>.md`. Der jeweils neueste Bericht ist maßgeblich;
ältere Berichte bleiben als eingefrorene Momentaufnahmen erhalten.

## PDF erzeugen

Voraussetzungen:

- [pandoc](https://pandoc.org/) (getestet mit 3.10)
- ein XeLaTeX-fähiger TeX-Stack (TeX Live, MacTeX oder BasicTeX)
- Unicode-fähige Schriften; unter macOS `Arial Unicode MS` und `Menlo`
  (Systemschriften). Unter Linux z. B.
  `-V mainfont="DejaVu Sans" -V monofont="DejaVu Sans Mono"` verwenden.

Alle Berichte im Ordner als PDF (Ausgabe neben der jeweiligen `.md`).
Im Ordner `00_reporting/` ausführen:

```sh
for f in 2026-*.md; do
  sed -e 's/⚠️/▲/g' -e 's/⚠/▲/g' -e 's/✅/✓/g' -e 's/❌/✗/g' -e 's/⏳/○/g' -e 's/⬜/☐/g' "$f" \
    | pandoc -f markdown -o "${f%.md}.pdf" \
        --pdf-engine=xelatex \
        -V geometry:margin=2cm \
        -V fontsize=10pt \
        -V mainfont="Arial Unicode MS" \
        -V monofont="Menlo"
done
```

Einzelnen Bericht konvertieren:

```sh
sed -e 's/⚠️/▲/g' -e 's/⚠/▲/g' -e 's/✅/✓/g' -e 's/❌/✗/g' -e 's/⏳/○/g' -e 's/⬜/☐/g' \
  2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md \
  | pandoc -f markdown \
      -o 2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.pdf \
      --pdf-engine=xelatex \
      -V geometry:margin=2cm \
      -V fontsize=10pt \
      -V mainfont="Arial Unicode MS" \
      -V monofont="Menlo"
```

Hinweise:

- Die `sed`-Ersetzung wandelt Emoji in monochrome Symbole um
  (✅ → ✓, ⚠️ → ▲, ❌ → ✗, ⏳ → ○, ⬜ → ☐), da XeLaTeX Farb-Emoji-Schriften
  (z. B. *Apple Color Emoji*) nicht einbetten kann. Ohne Ersetzung bleiben an
  diesen Stellen Lücken bzw. es entstehen `Missing character`-Warnungen.
- Codeblöcke mit der Sprache `mermaid` werden von pandoc nicht gerendert und
  erscheinen im PDF als Codeblock. Für gerenderte Diagramme diese vorab z. B.
  mit `mmdc` (mermaid-cli) als SVG/PNG exportieren und im Bericht einbinden.
- Erzeugte PDFs sind Build-Artefakte und sollten nicht eingecheckt werden.
