---
type: design-doc
title: "Journey note shape — writer specification for PIGEON-006 (decision 12)"
status: accepted
created: 2026-12-19
owner: "@me"
branch: "feat/pigeon-steward-interface"
tags:
  - design
  - pigeon
  - workflow
  - journey
  - reporting
related:
  - "[[Pigeon Context Map]]"
  - "[[PIGEON-006-steward-workflow-model]]"
  - "[[Steward-Workflow-and-Pigeon]]"
  - "[[Pigeon-EDO-Dependencies]]"
  - "[[Pigeon DDD]]"
---

# Journey note shape — writer specification (decision 12)

> **One-liner:** This note is the implementation-ready writer specification for a Journey
> note: the exact file name, metadata lines, section order, table columns, status lexicon,
> golden example and renderer obligations. It refines [[Pigeon Context Map]] §9 decision 12
> without adding new document sections.

**Normative source.** [[Pigeon Context Map]] §9 decision 12 (closed 2026-12-19). If this note
and decision 12 ever disagree, decision 12 wins and this note is corrected.

**Owner.** [[PIGEON-006-steward-workflow-model]] (domain model and renderer). The note is a
human record: Pigeon derives live step state from artefacts and evidence and **never reads
the journey note back as its state store**.

---

## 1 · Record contract

| Property | Rule |
|---|---|
| Location | `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` |
| File name | `YYYY-MM-DD_HHMM_Journey-<LL\|HL>-<slug>.md` |
| Name regex | `^\d{4}-\d{2}-\d{2}_\d{4}_Journey-(LL\|HL)-[a-z0-9]+(-[a-z0-9]+)*\.md$` |
| `LL` | Low-level journey — one measurement series (steps 01–11). |
| `HL` | High-level journey — project application; the instantiation of step 12 (steps 01–11 at project level, linked to its LL journeys). |
| `<slug>` | Lowercase project slug, `[a-z0-9-]`, no umlauts or spaces. |
| Timestamp | Creation moment (`YYYY-MM-DD_HHMM`). The note is a **living record** edited in place, unlike dated status reports, which stay frozen. |
| LL/HL link | An `HL` note names its LL journeys (`**Untergeordnete Journeys:**`); an `LL` note may name its parent HL note (`**Übergeordnetes Journey:**`). Values are paths relative to `00_reporting/`. |
| PDF | The timestamp prefix matches the `build_pdf.sh` glob (`YYYY-MM-DD_HHMM_*.md`); `./build_pdf.sh <note>.md` converts it unchanged. Generated PDFs are build artefacts and stay untracked. |

Examples of valid names:

- `2026-12-19_1030_Journey-LL-weatherstation-q3-2026.md`
- `2026-12-19_1030_Journey-HL-weatherstation-project.md`

---

## 2 · Markdown and PDF rules

A journey note follows the reporting conventions unchanged:

- Standard Markdown only: headings, lists, tables, inline code and fenced code blocks,
  blockquotes. No HTML. No YAML front matter (the note starts with the `#` title).
- No Obsidian wikilinks (`[[...]]`). Artefacts stay at their canonical repository paths and
  are referenced in inline code (repo-root-relative), never copied.
- No Mermaid blocks; no `mermaid` language tag.
- Monochrome status symbols only: `✓ abgeschlossen`, `▲ teilweise`, `✗ nicht realisiert`,
  `○ ausstehend`, `☐ offen/geplant`. No coloured emojis.
- Tables use a header row and a separator row (`|---|---|`); at most four columns; cells
  stay short; no pipe characters inside cells.
- German umlauts and typographic characters (äöüß, „…“, →, —) are allowed; UTF-8 encoding.
- The only `##` sections are `Overview`, the eleven step sections in order, and `Gates`.
  Do not add further `##` sections without reopening decision 12.

---

## 3 · Document structure (exact)

1. **Title (H1):** `# Journey <LL|HL> — <project title>`
2. **Metadata lines:** bold key lines, one per line, no list markers, in this order:
   - `**Erstellt:** YYYY-MM-DD, HH:MM` — required.
   - `**Level:** LL — low-level measurement series` or
     `**Level:** HL — high-level project application` — required.
   - `**Projekt:** <project title> (<RDMO project id>)` — required.
   - `**Basis:** <fragment paths>` — required; paths relative from `00_reporting/`, e.g.
     `../01_Definition_low_level_Beispiel.md` … `../11_Veroeffentlichung_OEP.md`.
   - `**Übergeordnetes Journey:** <path>` — optional, `LL` notes only.
   - `**Untergeordnete Journeys:** <path>, <path>` — required for `HL` notes; comma-separated.
3. **Separator:** `---` on its own line.
4. **`## Overview`** — one table, one row per step `01`–`11` in order. Exact columns:
   `| Schritt | Status | Evidenz |`. The `Status` cell repeats the symbol and label of the
   step section; `Evidenz` is a short path or verdict. Step 12 is not a table row: an `HL`
   journey note **is** the step-12 instantiation and links its LL journeys.
5. **Eleven step sections** in order, `## <NN> · <step name>`, each with exactly these three
   bullets in this order:
   - `- **Status:** <symbol> <label> — <reason>` — required; the reason states what is
     present and what is missing.
   - `- **Artefakt:** <canonical repo path(s)>` — required; `—` when none exists.
   - `- **Evidenz:** <verdict / result / source path>` — required; `—` when none exists.
   The step names are fixed to the catalogue in [[Steward-Workflow-and-Pigeon]] §2:

   | NN | Step name |
   |---|---|
   | 01 | Definition |
   | 02 | DMP creation |
   | 03 | SMS description |
   | 04 | Internal format description |
   | 05 | LinkML schemas |
   | 06 | Transformations |
   | 07 | LinkML map |
   | 08 | Link DMP and SMS |
   | 09 | RO-Crate generation |
   | 10 | NovaCrate |
   | 11 | Publish to OEP |

6. **`## Gates`** — closing table, exact columns:
   `| Gate | Schritt | Status | Evidenz |`. `Gate` is a short gate id and name; `Schritt` is
   the two-digit step (or range); `Status` uses the legend; `Evidenz` names the result/path.
   The table is mandatory. If no gate is evaluated yet, use one placeholder row:
   `| — | — | ☐ offen/geplant | noch keine Evidenz |`.

---

## 4 · Golden example (LL journey)

Illustrative example for the seed project `Measurement_02`; statuses show the shape and the
known facts of 2026-12-19, not a live journey.

```markdown
# Journey LL — Weatherstation Q3-2026 (Measurement_02)

**Erstellt:** 2026-12-19, 10:30
**Level:** LL — low-level measurement series
**Projekt:** Weatherstation Q3-2026 (RDMO-Projekt Measurement_02)
**Basis:** ../01_Definition_low_level_Beispiel.md … ../11_Veroeffentlichung_OEP.md
**Übergeordnetes Journey:** 2026-12-19_1030_Journey-HL-weatherstation-project.md

---

## Overview

| Schritt | Status | Evidenz |
|---|---|---|
| 01 · Definition | ✓ abgeschlossen | `testing/rdmo/project-measurement-02/` |
| 02 · DMP creation | ✓ abgeschlossen | `testing/rdmo/project-measurement-02/Measurement_02.project.xml` |
| 03 · SMS description | ▲ teilweise | `schema/source_models/sms/sms-source-schema.yaml`; Karte fehlt |
| 04 · Internal format description | ✓ abgeschlossen | `schema/target_models/regimo/regimo-schema.yaml` |
| 05 · LinkML schemas | ▲ teilweise | `rdmo__to__madmp` fehlt |
| 06 · Transformations | ▲ teilweise | `madmp__to__regimo` verifiziert (41/41) |
| 07 · LinkML map | ▲ teilweise | `madmp__to__regimo` vorhanden; SMS-Karte fehlt |
| 08 · Link DMP and SMS | ○ ausstehend | `linkage-strategy.md` |
| 09 · RO-Crate generation | ○ ausstehend | — |
| 10 · NovaCrate | ☐ offen/geplant | — |
| 11 · Publish to OEP | ☐ offen/geplant | — |

## 01 · Definition

- **Status:** ✓ abgeschlossen — Messreihen-Szenario Weatherstation Q3-2026 festgelegt.
- **Artefakt:** `testing/rdmo/project-measurement-02/`
- **Evidenz:** RDMO-Projekt Measurement_02, Sensor PIDINST `21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8`.

## 02 · DMP creation

- **Status:** ✓ abgeschlossen — RDMO-Projekt Measurement_02 vorhanden; Antworten exportiert.
- **Artefakt:** `testing/rdmo/project-measurement-02/Measurement_02.project.xml`, `testing/rdmo/project-measurement-02/Measurement_02-fresh-ui.json`
- **Evidenz:** `testing/rdmo/project-measurement-02/01_A01_answers_rdmo.json`

## 03 · SMS description

- **Status:** ▲ teilweise — SMS-Quellschema und Beispielrecords vorhanden; die deklarative Karte `sms__to__regimo` fehlt (REF-008).
- **Artefakt:** `schema/source_models/sms/sms-source-schema.yaml`, `testing/sms/device-67.json`
- **Evidenz:** `testing/sms/device-67.json`, `testing/sms/device-67-property-157-wind-speed.json`

## 04 · Internal format description

- **Status:** ✓ abgeschlossen — regimo-Interlingua beschrieben.
- **Artefakt:** `schema/target_models/regimo/regimo-schema.yaml`, `schema/target_models/regimo/internal-format-spec.md`, `schema/target_models/regimo/linkage-strategy.md`
- **Evidenz:** `schema/target_models/regimo/linkage-strategy.md`

## 05 · LinkML schemas

- **Status:** ▲ teilweise — LinkML-Beschreibungen für SMS, RDMO, maDMP und regimo vorhanden; `rdmo__to__madmp` fehlt (REF-009).
- **Artefakt:** `schema/source_models/sms/sms-source-schema.yaml`, `schema/rdmo_model/rdmo.linkml.yaml`, `schema/target_models/madmp/madmp-edo.yaml`, `schema/target_models/regimo/regimo-schema.yaml`
- **Evidenz:** `schema/transformations/README.md`

## 06 · Transformations

- **Status:** ▲ teilweise — `madmp__to__regimo` verifiziert (isomorpher Graph, 41/41 Checks); SMS-Karte fehlt (REF-008).
- **Artefakt:** `schema/transformations/madmp__to__regimo/map.linkml-map.yaml`
- **Evidenz:** `schema/transformations/agnostic-trip.md`

## 07 · LinkML map

- **Status:** ▲ teilweise — `madmp__to__regimo` vorhanden und verifiziert; `sms__to__regimo` und `rdmo__to__madmp` fehlen.
- **Artefakt:** `schema/transformations/madmp__to__regimo/map.linkml-map.yaml`
- **Evidenz:** `schema/transformations/README.md`

## 08 · Link DMP and SMS

- **Status:** ○ ausstehend — Verknüpfung Dataset→Sensor PID ist einseitig (CF2-005); PID-Resolver für publication, publisher und founder fehlen (REF-010).
- **Artefakt:** `schema/target_models/regimo/linkage-strategy.md`
- **Evidenz:** —

## 09 · RO-Crate generation

- **Status:** ○ ausstehend — RO-Crate-Route vorhanden; für diese Journey noch kein Crate erzeugt.
- **Artefakt:** —
- **Evidenz:** —

## 10 · NovaCrate

- **Status:** ☐ offen/geplant — Bearbeitung im Editor noch nicht durchgeführt.
- **Artefakt:** —
- **Evidenz:** —

## 11 · Publish to OEP

- **Status:** ☐ offen/geplant — Veröffentlichung im Zielrepository OEP noch nicht durchgeführt.
- **Artefakt:** —
- **Evidenz:** —

## Gates

| Gate | Schritt | Status | Evidenz |
|---|---|---|---|
| G04 · Internes Format beschrieben | 04 | ✓ abgeschlossen | `schema/target_models/regimo/regimo-schema.yaml` |
| G06 · Transformation verifiziert | 06 | ▲ teilweise | `madmp__to__regimo` 41/41; SMS-Karte fehlt |
| G09 · RO-Crate erzeugt | 09 | ○ ausstehend | noch kein Crate |
```

An `HL` journey has the same structure with `Level: HL`, `Projekt` naming the project
application, and `**Untergeordnete Journeys:**` listing its LL notes; its `Overview` and step
sections still list steps 01–11 at project level, and the note itself is the instantiation
of step 12.

---

## 5 · Renderer obligations (PIGEON-006)

1. **Deterministic output.** Rendering the same step states, artefacts and evidence yields
   the same bytes; section order, table columns and bullet order are fixed as in §3.
2. **Derived state.** Every `Status` comes from a step-state provider reading artefacts
   and/or EDO evidence, with an explicit reason. Pigeon never hand-sets a status flag and
   never recomputes transformation semantics.
3. **Unknown EDO.** When an EDO part cannot be reached or read, the step gets the appropriate
   legend state with an explicit reason (e.g. `○ ausstehend — EDO-Evidenz nicht erreichbar`);
   Pigeon does not fabricate a green verdict.
4. **Reference, never copy.** `Artefakt` and `Evidenz` contain canonical repo-root-relative
   paths or verdict identifiers, never copied file contents.
5. **Write, never read back.** The renderer writes or updates the note at the decided path;
   the model never parses the note to derive state.
6. **PDF compatibility.** Output uses only §2-conformant Markdown so `./build_pdf.sh`
   converts it unchanged.
7. **Golden test.** Pigeon's test suite carries a golden fixture based on §4 and asserts
   byte-for-byte rendering for a fixture journey; a second check asserts no wikilinks, no
   HTML, no `mermaid` fences, at most four table columns and eleven step sections.

---

## 6 · Traceability

- **Decision:** [[Pigeon Context Map]] §9 decision 12 (journey record shape), decisions 4, 6,
  7, 13 · [[Pigeon Context Map]] §5 (workflow ownership), §7 Phase 3.
- **Model card:** [[PIGEON-006-steward-workflow-model]] · [[PIGEON-007-steward-workflow-first-slice]] ·
  [[PIGEON-008-steward-workflow-dryrun-model-steps]].
- **Workflow mapping:** [[Steward-Workflow-and-Pigeon]] §1–§3 · fragments
  `projecting_spaces/EDO/Artefacts/07_Fragments/01`–`12`.
- **Reporting conventions:** `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/README.md`
  · `build_pdf.sh`.
- **Dependencies:** [[Pigeon-EDO-Dependencies]] §2, §4–§5.
