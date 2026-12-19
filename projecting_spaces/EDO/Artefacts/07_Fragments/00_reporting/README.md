# Reporting

Dieser Ordner enthält datierte Statusberichte im Format
`YYYY-MM-DD_HHMM_<Titel>.md`. Der jeweils neueste Bericht ist maßgeblich;
ältere Berichte bleiben als eingefrorene Momentaufnahmen erhalten.

## Journey Notes

Neben den datierten Statusberichten enthalten kann dieser Ordner **Journey Notes** als
lebende Aufzeichnung eines Steward-Workflow-Durchlaufs (Schritte 01–11, HL/LL). Sie folgen
den Berichtskonventionen und werden ebenfalls von `./build_pdf.sh` konvertiert:

- Dateiname: `YYYY-MM-DD_HHMM_Journey-<LL|HL>-<slug>.md` (Zeitstempel der Erstellung).
- Anders als Statusberichte werden Journey Notes als lebende Aufzeichnung an Ort und Stelle
  aktualisiert.
- Exakte Struktur, Status-Legende und Beispiel: `projecting_spaces/PIGEON/Artefacts/02_Models/Journey-Note-Shape.md`.
- Artefakte bleiben an ihren kanonischen Pfaden im Repository und werden verlinkt, nicht kopiert.

## PDF erzeugen

Voraussetzungen:

- [pandoc](https://pandoc.org/) (getestet mit 3.10)
- ein XeLaTeX-fähiger TeX-Stack (TeX Live, MacTeX oder BasicTeX)
- Unicode-fähige Schriften; das Skript nutzt unter macOS `Arial Unicode MS`
  und `Menlo`, unter Linux `DejaVu Sans` und `DejaVu Sans Mono`
  (überschreibbar über `PDF_MAINFONT` und `PDF_MONOFONT`)

Alle datierten Berichte im Ordner als PDF erzeugen (Ausgabe neben der `.md`):

```sh
cd projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting
./build_pdf.sh
```

Einzelne Berichte konvertieren:

```sh
./build_pdf.sh 2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md
```

Das Skript kann auch aus einem anderen Verzeichnis aufgerufen werden, z. B.
`projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/build_pdf.sh`.
Ohne Argumente werden alle Dateien nach dem Muster `YYYY-MM-DD_HHMM_*.md`
konvertiert.

Hinweise:

- Die Status-Symbole in den Berichten sind bewusst monochrom (✓, ▲, ✗, ○, ☐),
  damit sie ohne Emoji-Schrift in PDFs dargestellt werden können.
- Codeblöcke mit der Sprache `mermaid` werden von pandoc nicht gerendert und
  erscheinen im PDF als Codeblock. Für gerenderte Diagramme diese vorab z. B.
  mit `mmdc` (mermaid-cli) als SVG/PNG exportieren und im Bericht einbinden.
- Erzeugte PDFs sind Build-Artefakte und werden per `.gitignore` nicht
  eingecheckt.

## Prompt für neue Berichte

Diesen Prompt beim Erstellen eines neuen Statusberichts verwenden:

```text
Erstelle einen neuen Statusbericht als Markdown-Datei unter
`projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` mit dem
Dateinamen `YYYY-MM-DD_HHMM_<Kurztitel>.md` (Zeitpunkt der Erstellung).

Der Bericht muss sich mit `./build_pdf.sh` ohne Nachbearbeitung nach PDF
konvertieren lassen. Beachte deshalb:
- Aufbau: `# <Titel>` am Anfang, danach fett gesetzte Metazeilen
  (`**Erstellt:** ...`, `**Basis:** ...`, `**Berichtsumfang:** ...`), dann
  `---` und die Abschnitte mit `##` bzw. `###`.
- Nur Standard-Markdown (Überschriften, Listen, Tabellen, Codeblöcke, Zitate);
  kein HTML, keine Wikilinks wie `[[...]]`.
- Keine farbigen Emojis. Status- und Offen-Symbole sind ausschließlich
  monochrom: ✓ abgeschlossen, ▲ teilweise, ✗ nicht realisiert, ○ ausstehend,
  ☐ offen/geplant.
- Tabellen mit Kopfzeile und Trennzeile (`|---|---|`), höchstens etwa 4 Spalten,
  Zellen kurz halten.
- Codeblöcke mit Sprachkennung (z. B. `sh`, `python`, `yaml`), keine
  Mermaid-Blöcke (Sprachmarke `mermaid`); Diagramme als SVG/PNG einbinden oder
  PlantUML-Quelle und Export separat ablegen.
- Deutsche Umlaute und typografische Zeichen (äöüß, „…“, →, —) sind erlaubt.
```
