---
id: LinkML Map für Transformation ins interne Format
type: user-story
epic: "[[CF2]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-09
due: 19.03.2027
tags:
  - priority/victory
  - feado/07
---

## Business Context
> **As a** System architect
> **I want to** Define concrete LinkML Map mappings from DMP/SMS into the internal format
> **So that** The transformations are automated and validated

---

## Acceptance Criteria
- [x] **Scenario:** LinkML Map transformations tested (2026-11-19, see activity log)
	- **Given:** LinkML schemas for DMP, SMS and internal format exist
	- **When:** Mapping specifications are written
	- **Then:** The mappings transform source instances correctly and pass validation

---

## Technical Context & Resources
- **Fragment:** [[07_LinkML_Map]]
- **Tool:** LinkML Map (schema mapping)
- **Deliverables:** Two LinkML Map files (DMP→internal, SMS→internal) + test results + validation report — delivered, see activity log

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 07. Mapping definition pending.
- *2026-11-19:* **Realised — the map-driven second way of the CF2-003 transformation.** Full documentation: `schema/transformations/README.md` §8–§13 (promoted 2026-12-03 from the deleted fragments copy). Summary:

  **Deliverables produced**

  | Deliverable | File |
  |---|---|
  | LinkML Map, DMP half (compiles catalogue rules P1–P42) | `schema/transformations/dmp-to-internal.linkml-map.yaml` |
  | LinkML Map, SMS half (compiles rules S1–S16) | `schema/transformations/sms-to-internal.linkml-map.yaml` |
  | Agnostic executor (wires linkml-map ObjectTransformer + schema-driven serialiser) | `07_Fragments/scripts/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py`, registered as `fuseki-proto agnostic-trip` |
  | Internal-format schema reconciled with the CF2-003 realisation | `07_Fragments/scripts/linkml/05_P05_S05_internal-format-schema.yaml` (smscv prefix; mappings for measured_quantity/sampling_media/compartment/measured_quantity_name/license_start_date; interval_end → time:hasEnd; format → uriorcurie; range decimals — README §9) |

  **How the maps carry the logic.** Each LinkML Map is a linkml-map
  TransformationSpecification (linkml-map 0.5.2, version-pinned): class
  derivations keyed by target class with `populated_from` = source class; slot
  derivations either `populated_from` (direct copy, recursing into nested
  derivations) or `expr` (restricted LinkML evaluator: null-propagating
  operators, `case()`, schema-bound attribute access). The four maDMP CVs are
  `mirror_source` pass-through enum derivations. The translation tables of the
  catalogue are compiled into `case()` expressions (role → RDA CV = P8, format
  → IANA media types = P34, datasheet overrides = S10–S12), so the map files —
  not the tool — are the single container of the transformation logic. Export
  deviations are reconciled inside the map via `source_schema_patches` (F4:
  `project` as list; F5: `license` as `LicenseRef` array). Tool-side (not
  expressible in a map): JSON:API envelope unwrapping/filtering, device IRI
  minting (S6), and the schema-driven serialiser (predicates from slot
  `mappings`, datatyping from ranges, types from `class_uri`).

  **Scenario execution** (the CF2-003 scenarios double as acceptance criteria;
  run `fuseki-proto agnostic-trip run`, artifacts
  `07_Fragments/scripts/fuseki-proto/data/agnostic-trip/20261119-182411/`):

  1. *Mappings transform source instances correctly* — `agnostic-trip
     transform` applies both maps via linkml-map 0.5.2 to
     `Measurement_02-13.json` + `device-67.json` (+ property 159); the report
     records the compiled derivations and the transformed objects. Equivalence
     check against the CF2-003 hand-coded graph: all IRI/literal triples
     identical, graphs isomorphic modulo 4 documented `rdf:type` triples (the
     agnostic serialiser types every class node; 82 vs. 78 triples, README §11).
  2. *Stored and validated* — 82 triples in `/projects`, retrievable via
     SPARQL; pyshacl against `project-claim-shapes.ttl`: exactly 1 violation,
     the documented F1 conflict (`sh:minCount 1` on `edo:hasContact` vs. the
     faithful P6 omission) — identical to CF2-003, decision still open.
  3. *Round trip preserves the data* — dump (6307 bytes) re-uploaded into
     `<urn:edo:agnostic-trip:replay>`: **41/41 field-level checks passed** on
     replay AND store, triple-count equality 82==82.

  **Findings F8–F12** (linkml-map 0.5.x pinning, `str()` list distribution,
  P34 substring refinement, stale JSON Schema, P30/S6 outside the maps):
  `trafos/README.md` §13.

- *2026-11-19:* **F11 closed** — JSON Schema regenerated with
  `.venv/bin/gen-json-schema` (linkml 1.11.1, pinned for linkml-map 0.5.2 per
  F8; note the resulting `metamodel_version` downgrade 1.12.0 -> 1.11.0 in the
  generated file). Deltas to the superseded linkml-1.12.0 version (commit
  `09a25eb`, blob `14c33a8b…`): the §9 reconciliation descriptions, one
  generator behaviour change (`data_access`: `anyOf`+`null` -> direct `$ref`).
  The provenance of this version is documented in a **RO-Crate 1.1**
  (`scripts/linkml/05_P05_S05_internal-format-json-schema-crate/`, 20
  entities): copies of the two files that constitute the version (generated
  JSON Schema + LinkML source), references (repo-relative, not copied) to
  spec, sibling maDMP/SMS schemas, patterns.md and the two LinkML Maps,
  trip.py / agnostic_trip.py, trafos README, and cards CF1-006/CF1-007/
  CF2-003/CF2-004 — each stating how the file relates to the version — plus
  the generation run as `CreateAction` (`instrument`, `object`, `result`,
  start/end time) and the CF2-004 schema reconciliation as second activity.
  Details: crate README.md; trafos README §9 (NB) and §13 (F11 -> Closed).

- *2026-11-22:* **Map-only spec change — funder mapped.** The v0.2 internal-format Project class (which had declared funder "lost" by design) gained `hasFunding`/`Funder`; `dmp-to-internal.linkml-map.yaml` compiles the maDMP `funder` → internal `Funder` derivation (commits `848ac89`, `9cb1e16`). Crate side: `edo:hasFunding` → schema.org `funder`.
- *2026-11-23:* **Map-only spec change — Person/contact derivation.** `dmp-to-internal.linkml-map.yaml` gained a `Person` class derivation (`populated_from: Contact`, mbox → `mailto:` cast). Before this, the sync chain crashed with "Could not find class derivation for Contact" on any project whose export carries a contact — combined with the CF2-007 exporter fallback, DOI-based project #11 now flows DMP → internal → graph end-to-end (commit `fe4d701`).
- *2026-11-23:* **New tool command in the same tool:** `fuseki-proto agnostic-trip instance` serialises a transform report's transformed objects into a compact, schema-driven JSON-LD **linked instance** (CF2-004 → CF2-006 bridge; the linked instance is now generatable, no longer only hand-authored as the CF2-005 example). Scope note: the map's catalogue claim "compiles rules P1–P42" now includes contact (P-mandated) and funder — previously declared "lost" in the v0.2 spec; the two derivations above are the only map-file changes since the 2026-11-19 delivery.

- *2026-11-19:* **F11, follow-up — the provenance crate made self-sufficient and
  repeatable.** The crate now contains everything not referenceable from the
  repository: `reproduce.sh` (the generation step as a script),
  `environment/pip-freeze.txt` (full `pip freeze` of the .venv, Python 3.12.12,
  Darwin arm64, linkml 1.11.1 / linkml-runtime 1.11.1 pinned via F8) and
  `environment/linkml-types.yaml` (the linkml:types module of the installed
  linkml-runtime, resolution target of the source's `imports:` statement).
  Relationship chain completed: CreateAction -> instrument (SoftwareApplication
  1.11.1 + reproduce.sh) -> object (LinkML source) -> result (JSON Schema);
  reproduce.sh/software `dcterms:requires` the environment snapshot, the source
  `dcterms:requires` the types module. **Repetition verified:** running
  reproduce.sh over the archived source reproduced the archived JSON Schema
  byte-identically.
- *2026-12-19 — Status reconciliation:* scenario tested 2026-11-19 (see log above). Current map locations are `schema/transformations/madmp__to__regimo/` and `schema/transformations/sms__to__regimo/` (the old `dmp-to-internal`/`sms-to-internal` paths are historical); findings F8–F12 are recorded in `schema/transformations/README.md` §13. Status set to `done`.
