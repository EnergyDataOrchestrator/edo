# 02 - DMP Erstellung

## Ziel

Mit Hilfe des RDMO wird ein einfacher DMP erstellt und präsentiert.

## Beschreibung

Ein Data Management Plan (DMP) wird unter Verwendung von RDMO (Research Data Management Organiser) erstellt. Dieser DMP dokumentiert, wie mit den Forschungsdaten im Rahmen des definierten Szenarios umgegangen wird.

## Aufgaben

- [x] RDMO-Projekt anlegen
- [x] DMP-Fragenbogen ausfüllen
- [x] Datenlebenszyklus dokumentieren
- [ ] Speicher- und Archivierungsstrategie definieren
- [x] Zugriffsrechte klären
- [x] DMP exportieren/presentieren

## Werkzeuge

- **RDMO** - Research Data Management Organiser
- **LinkML / LinkML Map** - Schema- und Mapping-Deklaration für die maDMP-Transformation (`infrastructure/fuseki-proto/prototype/dmp/`)

## Deliverables

- Exportierter DMP / RDMO-Projekt `Measurement_02`:
	- `testing/rdmo/project-measurement-02/Measurement_02.project.xml`
	- `testing/rdmo/project-measurement-02/Measurement_02-fresh-ui.json`
	- `testing/rdmo/project-measurement-02/ground-truth-answers.json`
- Roh-Export der RDMO-Antworten:
	- `testing/rdmo/project-measurement-02/01_A01_answers_rdmo.json` — Roh-Export der RDMO-Antworten (`question`, optional `set`, `values`)
- maDMP-Pipeline (`infrastructure/fuseki-proto/prototype/dmp/`):
	- `Measurement_02.json` — semantische Antworten (`RdmoAnswers`, Row-Form `{"row": [{"key", "value"}]}`), Ausgabe von Schritt 01
	- `Measurement_02.dmp.json` — maDMP gemäß `schema/target_models/madmp/madmp-edo.yaml`, Ausgabe von Schritt 02
	- `Measurement_02.json` und `Measurement_02.dmp.json` sind Standard-Ausgabepfade von `answers_to_dmp.py` (nicht eingecheckt)
- LinkML-Schemas und Mapping (`infrastructure/fuseki-proto/prototype/dmp/`):
	- `01_P01_S01_rdmo-answers-schema.yaml` — Quell-/Extraktionsschema (`RdmoAnswers`; Extraktionsregeln in Slot-Annotationen `rdmo_question`, `rdmo_extract`, `rdmo_default`)
	- `schema/target_models/madmp/madmp-edo.yaml` — Zielschema (maDMP-Teilmenge: `DMP`, `Contact`, `Dataset`, `Distribution`)
	- `02_P02_S02_madmp-mapping.transform.yaml` — LinkML-Map-Spezifikation
- Dokumentation der getroffenen Entscheidungen

## Notizen

### Transformation Workflow Explanation
The pipeline transforms the raw RDMO export `testing/rdmo/project-measurement-02/01_A01_answers_rdmo.json` into a machine-actionable Data Management Plan (`Measurement_02.dmp.json`) conforming to the target LinkML schema `schema/target_models/madmp/madmp-edo.yaml`. It runs in two steps, both orchestrated by `answers_to_dmp.py`; all transformation intelligence is declared in YAML (`--step 1` / `--step 2` restricts execution, `--ui` enables per-value confirmation/override).

**Step 01 — raw RDMO answers → semantic answers (`RdmoAnswers`):** The extraction rules live as annotations on the slots of `01_P01_S01_rdmo-answers-schema.yaml` (`rdmo_question`, `rdmo_extract` in `direct`, `from-set`, `split-first`, `lower`, `mime`, `default`, and `rdmo_default`). The runner reads these annotations via `SchemaView` and applies them to the raw export, writing the semantic answers in row form to `Measurement_02.json`.

**Step 02 — semantic answers → maDMP:** The LinkML Map specification `02_P02_S02_madmp-mapping.transform.yaml` maps the `RdmoAnswers` object to the target classes `DMP`, `Contact`, `Dataset`, `Distribution` of `schema/target_models/madmp/madmp-edo.yaml`. Expressions (`expr:`) are evaluated by a restricted evaluator (simpleeval) and read answer slots directly by name (e.g. `expr: main_research_question`); nested target objects are built via `object_derivations`.

#### Architecture Overview

```mermaid
graph TD
    A["01_A01_answers_rdmo.json (raw RDMO export, testing/rdmo/project-measurement-02/)"] --> B["answers_to_dmp.py step 01"]
    S["01_P01_S01_rdmo-answers-schema.yaml (rdmo_question / rdmo_extract)"] --> B
    B --> C["Measurement_02.json (semantic answers, row form)"]
    C --> D["answers_to_dmp.py step 02 (linkml_map Session)"]
    M["02_P02_S02_madmp-mapping.transform.yaml"] --> D
    T["schema/target_models/madmp/madmp-edo.yaml (target schema)"] --> D
    D --> E["Measurement_02.dmp.json (maDMP JSON)"]
```

#### Component Responsibilities

1. **Transformation Specification (`02_P02_S02_madmp-mapping.transform.yaml`)**
   The LinkML Map specification acts as a declarative contract and isolates the mapping rules from code:
   - **Target Binding**: maps target classes (`DMP`, `Contact`, `Dataset`, `Distribution`) of `schema/target_models/madmp/madmp-edo.yaml` from the source class `RdmoAnswers` via `populated_from`.
   - **Expression Evaluation**: uses embedded expressions (`expr:`) evaluated by a restricted evaluator (simpleeval) to populate scalar slots directly from the semantic answer slots by name; nested target objects are built with `object_derivations`.

2. **Execution Engine (`answers_to_dmp.py`)**
   The Python script implements the generic driver for both steps:
   - **Schema Introspection**: `SchemaView` from `linkml_runtime.utils.schemaview` reads the source schema and its slot annotations.
   - **Step 01 Extraction**: applies the named extractors (`direct`, `from-set`, `split-first`, `lower`, `mime`, `default`) declared via `rdmo_question` / `rdmo_extract` / `rdmo_default`.
   - **Step 02 Transformation**: `linkml_map.session.Session` (which wraps `ObjectTransformer`) executes the map; the runner sets `transformer.target_schemaview = SchemaView(schema/target_models/madmp/madmp-edo.yaml)` explicitly so single-/multi-valued target slots resolve.

#### Execution Steps
1. **Input Ingestion**: reads the raw RDMO export `testing/rdmo/project-measurement-02/01_A01_answers_rdmo.json` (list of `{question, set, values}` entries).
2. **Extraction (Step 01)**: matches answers by question text from the schema annotations and extracts slot values (optionally with `--ui`), writing `Measurement_02.json` in row form.
3. **Mapping (Step 02)**: the LinkML Map rules read the semantic answer slots (e.g. `main_research_question`, `project_start`, `contact_name`) and populate `DMP`, nested `Contact` / `Dataset` and `Distribution` objects.
4. **Serialisation**: the mapped dict is serialised with `json.dumps` to `Measurement_02.dmp.json`; the runner does not perform an explicit output validation step.

#### Offene Punkte
- Speicher- und Archivierungsstrategie (Checkbox in der Aufgabenliste nie abgehakt; siehe `00_reporting/2026-12-07_0008_Machbarkeitsstudie-Realisationsstand.md`)

#### Documentation to be revisited:

[LinkML Map Architecture](https://linkml.io/linkml-map/#architecture)

---

**Status:** ✅ Abgeschlossen
**Vorheriger Schritt:** [[01_Definition_low_level_Beispiel]]
**Nächster Schritt:** [[03_SMS_Beschreibung]]
