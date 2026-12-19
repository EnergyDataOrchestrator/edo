---
id: "REF-014 — rdmo__to__madmp declarative feasibility: same class of failure as ORCID"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; transformation chain layer 2)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - transformation
  - linkml-map
  - procedural
  - rdmo
  - madmp
  - parity
---

> **Trigger:** user question 2026-12-19 (after the ORCID REF-011 failure):
> *"are you stacked in the same case like orcid? please document the cas very
> clear"* — asked while preparing `schema/transformations/rdmo__to__madmp/`
> ([[REF-009-rdmo-to-madmp-map-parity]]) for authoring.

# [[REF-014-rdmo-to-madmp-declarative-feasibility]] — rdmo__to__madmp declarative feasibility finding

## Business Context
> **As a** EDO maintainer / transformation author
> **I want** an explicit, evidence-based answer to whether `rdmo__to__madmp`
> is expressible as a declarative linkml-map or hits the same procedural
> wall as ORCID
> **So that** [[REF-009-rdmo-to-madmp-map-parity]] does not repeat the ORCID
> dead end and the chain `pigeon → RDMO → maDMP → regimo` gets a realistic
> authoring path (answer-envelope source schema / procedural `java-class` /
> hybrid).

## Question
Is `rdmo__to__madmp` stacked in the same case as `orcid__to__regimo` — i.e.
not expressible as a declarative linkml-map (REF-011 finding → REF-012 /
REF-013 procedural `java-class` path)?

## Answer
**Yes — same class of failure, different immediate mechanism.** The
per-slot linkml-map evaluator can express most *single* rules (unlike
ORCID, hyphenated keys are not the blocker), but the transformation fails
declaratively on four verified grounds: the source representation does not
exist as a schema, the rules are presence-sensitive imperative control
flow, the engine cannot carry the required derivations, and the target
schema does not match the parity partner's output.

## Evidence (verified 2026-12-19)

Full detail lives in [`schema/transformations/rdmo__to__madmp/README.md`](../../../../schema/transformations/rdmo__to__madmp/README.md).

### B1 — No source schema for the RDMO answer store (representation gap)
- `schema/rdmo_model/rdmo.linkml.yaml` is the **semantic pivot domain**
  (generated from `attributes.xml`): plain-string leaf slots, no
  `multivalued`/`inlined`, `default_range: string`, `dataset`
  single-valued. It is **not** an RDMO answer store.
- The answered data carries an envelope —
  `{attribute, set_prefix, set_index, collection_index, text, value, option, unit}`
  — with option answers as option URIs (e.g. `dataset_sharing_options/69`),
  sets by `set_prefix`/`set_index`, lists by `collection_index`, and a cost
  `unit` facet. **No LinkML schema for that envelope exists** (only JSON
  fixtures under `testing/rdmo/`), and no answers → rdmo-model-instance
  converter exists.
- A map would run only on a **hand-collapsed, lossy fixture**: envelope
  unwrapping, set assembly, option extraction and empty-answer filtering
  would be transformation logic **outside** the map — violating FEAT-015
  ("map is the only container of transformation logic", never a bespoke
  driver).

### B2 — Imperative, presence-sensitive rules
`components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/renderer.py`
is a procedural renderer; once answers are collapsed to `string | None`, the
distinctions are lost:
- **presence vs empty text matters**: cost entry only if `value.text`
  non-empty; `security_and_privacy` entry emitted when a `Value` exists
  **even with empty text**; after-distribution always emitted,
  during-distribution only if any field is present; project block only if
  both `start` and `end` exist; contributor only if the responsible-person
  answer exists.
- **loops / ordered assembly**: fixed ordered cost question list with
  `int` else `float` else `0` parsing and skip of unanswered entries;
  dataset sets assembled from `set_index`/`collection_index`; contributor
  role templates over set elements.
- **first-candidate precedence**: `contact` = first answer in order
  `data_management` → `coordination` (`<base>/name`).
- **conditional derivation**: after-distribution `data_access = "open" if
  during.data_access == "open" else "closed"`; mandatory `project`
  emission rule (list, only if start+end); option tables
  (`data_access_options`, `pid_system_options`, `license_ref_options`;
  unknown option e.g. seed `dataset_license_types/233` → no license);
  `yes`/`no`/`unknown` mapping; `items_list` splitting
  (`data_quality_assurance`) and `value_list` joining with `"; "`
  (`preservation/purpose`).

### B3 — linkml-map engine gaps (probed with installed 0.5.2)
- **`dmp_id` cannot be minted**: exporter emits
  `urn:uuid:<uuid.uuid5(uuid.NAMESPACE_URL, 'rdmo:project:<pk>')>` —
  single-level uuid5; seed expected
  `urn:uuid:5b62b83d-2872-5695-85f2-4b237404dec1`. linkml-map `uuid5` is
  **two-level** (`uuid5(uuid5(NAMESPACE_URL, ns), name)`; probe
  `uuid5('https://w3id.org/edo', 'rdmo:project:14')` →
  `2ebb1c15-e649-5d69-9a32-07f49997f155`), and `__import__` is unavailable
  in both simpleeval and asteval contexts. Exact `dmp_id` parity is
  impossible from an expression without an engine change or driver
  responsibility.
- **No dict methods on plain dicts**: `_distributed_getattr` on a plain
  dict returns `list(values)`, so `d.get(...)` / `d.items()` fail
  (`AttributeError`); `sorted` is undefined.
- **Every fixture key must be modelled**: `dynamic_object` calls
  `sv.induced_slot(k, target)` for every key at every modelled level; a
  non-multivalued slot holding a list passes it through as plain dicts
  (breaking attribute access) → list leaves need `multivalued: true`
  patches.
- **Schema gaps needing patches/reshape**: `Project` lacks `pk`, `created`,
  `updated`, `description`, `language`; `dataset` must become multivalued
  (`Dataset` lacks `dataset_identifier`, `language`); collection-valued
  leaves unmodelled (`format`, `metadata.standards`,
  `preservation.purpose` value list, `research_question.keywords` is a
  `Keywords` class not a list, `data_quality_assurance`); the cost **`unit`
  facet is absent from the schema entirely** (exporter derives cost
  `description`/`currency_code` from `value.unit`).

### B4 — Target schema ↔ exporter divergences (parity gate cannot pass as-is)
`schema/target_models/madmp/madmp-edo.yaml` vs exporter output for the seed:

| Aspect | Target schema | `madmp-exporter` output |
|---|---|---|
| `project` | single inlined `Project` | list `[{title, description, start, end}]` |
| `personal_data` / `sensitive_data` | `boolean` | `"yes"` / `"no"` / `"unknown"` |
| metadata | `Metadata.standard` | `{"metadata_standard_id": text}` |
| license | `license_ref` + `license_start_date` | `license: [{license_ref, start_date}]` |
| contributor role | `string` | list |
| funding | `grant_id` Identifier list | no `grant_id` entries |
| cost | `title, value, currency, description, currency_code` | parsed number + `description`/`currency_code` from `unit` |
| keywords | `keyword` string list | source `Keywords` class (`gnd`/`other`/`wikidata`) |

### Comparison: ORCID vs `rdmo__to__madmp`

| Dimension | ORCID → regimo (REF-011 failure) | RDMO → maDMP (this finding) |
|---|---|---|
| Immediate blocker | Hyphenated payload keys unreachable as expression variables; eager `case()` | No schema for the RDMO answer store (B1) |
| Rule shape | Name precedence, first named employment, conditional ROR, Ringgold drop | Presence guards, ordered cost loop, first-candidate contact, option translation, list split/join (B2) |
| Engine limits | Unreachable keys, eager `case()` | Two-level `uuid5` (single-level needed), no `__import__`, no dict methods, all keys must be modelled (B3) |
| Schema state | Wire classes exist (`orcid-schema.yaml`) | Pivot schema lacks answer envelope, `multivalued`, cost `unit` (B1, B3) |
| Parity partner | n/a | `madmp-exporter` output diverges from target schema (B4) |
| Verdict | Procedural `java-class` via REF-012/013 | **Same class** → procedural `java-class`, or answer-envelope source schema first |

**What is *not* the blocker (unlike ORCID):** the evaluator handles dict
literals, list comprehensions with `if`, conditional expressions, `or`
chains, `in`, `len`, `int()`/`float()`/`bool()`, string joins/splits and
attribute distribution over lists of `DynObj`; payload keys are plain
underscore names.

## Decision needed (open — follow-up in [[REF-009-rdmo-to-madmp-map-parity]])
1. **Procedural `java-class` (REF-012/013)** — `plan.yaml` +
   `map.java-class.yaml` + template + checked-in generated Java class,
   parity-gated against `madmp-exporter`; needs an explicit input contract
   for the RDMO answer store (first plan stage, or an envelope schema).
2. **Answer-envelope source schema first** — author a LinkML schema for the
   RDMO answers envelope under `schema/rdmo_model/` (or a new source
   model), then retry a declarative map for envelope → domain and keep
   `rdmo → madmp` procedural (or re-evaluate).
3. **Hybrid** — declarative envelope → `rdmo.linkml.yaml` map (if
   option/text/set rules are expressible) + procedural `rdmo → madmp`.

**Recommendation:** 2 + 1 combined — the answer-envelope schema is the
missing first-class source representation; `rdmo → madmp` is procedural
per B2–B4 (exporter spec
`components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/transfo_spec/madmp-export.mapping.yaml`
is the executable reference). **Do not author `map.linkml-map.yaml` before
the path is decided.**

## Done Means (this card — documentation)
- [x] Finding documented clearly in
  `schema/transformations/rdmo__to__madmp/README.md` (status, B1–B4
  evidence, ORCID comparison, decision options, recommendation).
- [x] This card records the finding and the options.
- [x] [[REF-009-rdmo-to-madmp-map-parity]] points to the finding (remains
  backlog, not silently marked done).
- [ ] User decision on the path (follow-up, tracked in REF-009).
- [ ] Authoring (`map.linkml-map.yaml` or `plan.yaml` + `map.java-class.yaml`)
  — out of scope here; stays in REF-009.

## Outcome (2026-12-19)
- `schema/transformations/rdmo__to__madmp/README.md` rewritten: status
  "blocked — declarative feasibility finding documented (REF-014)";
  sections B1–B4, ORCID comparison table, decision options, recommendation.
- No map, plan or descriptor authored; `components/socket-rdmo/rdmo-steward`
  wiring/tests untouched (default `linkml-map` still raises the loud
  "to be authored" error).
- Scratch evaluator probe removed (no file left in the transformation
  folder besides `README.md`).
- `schema/transformations/README.md` current-transformations list and
  `schema/transformations/patterns.md` intro point to the finding.

## Traceability
- User question 2026-12-19: "are you stacked in the same case like orcid?
  please document the cas very clear".
- Cards: [[REF-009-rdmo-to-madmp-map-parity]],
  [[REF-012-procedural-transformation-java-codegen]],
  [[REF-013-business-imperative-movement]],
  [[REF-011-socket-resolver-linkml-maps]],
  [[FEAT-015-transformation-registry]], [[CF2-004-LinkML-Map]].
- Code/schema: `schema/transformations/rdmo__to__madmp/README.md`,
  `schema/rdmo_model/rdmo.linkml.yaml`,
  `schema/target_models/madmp/madmp-edo.yaml`,
  `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/renderer.py`,
  `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/transfo_spec/madmp-export.mapping.yaml`,
  `testing/rdmo/project-measurement-02/ground-truth-answers.json`,
  `schema/transformations/patterns_orcid.md`.
