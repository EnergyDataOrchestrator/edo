# `rdmo__to__madmp` — standard RDMO domain → maDMP

**Status: blocked — declarative feasibility finding documented
(REF-014, 2026-12-19).** The folder holds no `map.linkml-map.yaml` (and no
`map.java-class.yaml`). The declarative attempt reached the **same class of
wall as ORCID** (REF-011 finding → REF-012/REF-013 procedural `java-class`
path): the source representation needed by the map does not exist as a
LinkML schema, the rules are presence-sensitive imperative control flow,
and the current target schema does not match the parity partner's output.
The path decision is open — see **Decision needed** below and card
REF-009 / REF-014.

This folder is meant to hold the transformation that lifts the RDMO pivot
model into the machine-actionable DMP (RDA maDMP 1.2, EDO subset
`../../target_models/madmp/madmp-edo.yaml`) — the link of the chain

    pigeon (canonical questionary) → RDMO standard domain → maDMP → regimo

that the layering doctrine (`../../README.md`,
`../../source_models/pigeon/README.md`) names but the repository lacked
(folder scaffolded 2026-12-06, see
`projecting_spaces/EDO/Artefacts/03_Methods/Pigeon-to-regimo-usability-plan.md`).

## Declarative feasibility finding (2026-12-19, REF-014)

**Question:** is `rdmo__to__madmp` stacked in the same case as ORCID
(REF-011 → REF-012/REF-013), i.e. not expressible as a declarative
linkml-map?

**Answer: yes — same class of failure, different immediate mechanism.**
Unlike ORCID, hyphenated payload keys are *not* the blocker: the installed
linkml-map 0.5.2 evaluator (`eval_expr_with_mapping`, simpleeval /
asteval fallback) supports dict literals, list comprehensions with `if`,
conditional expressions, `or` chains, `in`, `len`, `int()`/`float()`/`bool()`,
string joins/splits/subscripts, and attribute distribution over lists of
`DynObj`. Most individual rules are *expressible* in isolation. The wall is
the combination below — verified 2026-12-19 against
`schema/rdmo_model/rdmo.linkml.yaml`,
`schema/target_models/madmp/madmp-edo.yaml`,
`components/socket-rdmo/madmp-exporter/` and the seed fixture
`testing/rdmo/project-measurement-02/ground-truth-answers.json`.

### B1 — No source schema for the RDMO answer store (representation gap)

* `../../rdmo_model/rdmo.linkml.yaml` is the **semantic pivot domain**
  (generated from `attributes.xml`; leaf slots are plain strings, no
  `multivalued`/`inlined` anywhere, `default_range: string`, `dataset`
  single-valued). It is **not** the representation of an RDMO answer store.
* The live data has the answer envelope:
  `{attribute, set_prefix, set_index, collection_index, text, value, option, unit}`
  (`Value{text, value, option, unit, set_index, collection_index}`), with
  option answers stored as option URIs (e.g.
  `dataset_sharing_options/69`), sets assembled by `set_prefix`/`set_index`,
  lists by `collection_index`, and a `unit` facet for costs. **No LinkML
  schema for that envelope exists anywhere in the repo** (only JSON fixtures
  in `testing/rdmo/`), and there is **no answers → rdmo-model-instance
  converter**.
* A linkml-map can therefore only be run on a **hand-collapsed,
  lossy fixture**: envelope unwrapping, set assembly, option extraction and
  empty-answer filtering would have to happen **outside** the map. That
  violates FEAT-015 ("the map is the only container of transformation
  logic"; never a bespoke driver) — the exact problem the map exists to
  avoid.

### B2 — Imperative, presence-sensitive rules

The parity partner (`madmp-exporter`) is a procedural renderer with
guard/loop semantics that a per-slot expression cannot carry once answers
are collapsed to plain strings/`None`. Concrete rules from
`src/rdmo_madmp_exporter/renderer.py`:

* **presence vs empty text is semantically distinct**: a cost entry is
  emitted only if `value.text` is non-empty; the
  `security_and_privacy` entry is emitted when a `Value` exists **even with
  empty text** (`{title: "Access authentication", description: value.text}`);
  the after-distribution is emitted unconditionally while the
  during-distribution only if any field is present; the project block only
  if both `start` and `end` exist; contributor entries only if the
  responsible-person answer exists. Collapsing to `string | None` loses
  this distinction.
* **loops / ordered assembly**: the cost list iterates a fixed ordered
  set of cost questions, parses each answer (`int` else `float` else `0`),
  and skips unanswered entries; dataset sets are assembled from
  `set_index`/`collection_index`; contributor role templates iterate set
  elements.
* **first-candidate precedence**: `contact` takes the first person with an
  answer in the order `data_management` → `coordination`
  (`<base>/name`).
* **conditional derivation**: after-distribution
  `data_access = "open" if during.data_access == "open" else "closed"`;
  option translation through the exporter's `data_access_options` /
  `pid_system_options` / `license_ref_options` tables (an option not in the
  table — e.g. the seed's `dataset_license_types/233` — yields no license);
  `yes`/`no`/`unknown` mapping for
  `personal_data`/`sensitive_data`; `items_list` splitting
  (`data_quality_assurance`) and `value_list` joining with `"; "`
  (`preservation/purpose`).

### B3 — linkml-map engine gaps (probed)

* **`dmp_id` cannot be minted**: the exporter emits
  `urn:uuid:<uuid.uuid5(uuid.NAMESPACE_URL, 'rdmo:project:<pk>')>`
  (single-level uuid5; for the seed `urn:uuid:5b62b83d-2872-5695-85f2-4b237404dec1`).
  linkml-map's `uuid5(namespace, name)` is **two-level**
  (`uuid5(uuid5(NAMESPACE_URL, ns), name)`; probe:
  `uuid5('https://w3id.org/edo', 'rdmo:project:14')` →
  `2ebb1c15-e649-5d69-9a32-07f49997f155`), and `__import__` is unavailable
  in both the simpleeval and asteval contexts. Exact `dmp_id` parity is
  impossible from an expression without an engine change or driver
  responsibility.
* **No dict methods on plain dicts**: `_distributed_getattr` on a plain
  dict returns `list(values)`, so `d.get(...)` / `d.items()` fail with
  `AttributeError`; `sorted` is not defined.
* **Every fixture key must be modelled**: `dynamic_object` calls
  `sv.induced_slot(k, target)` for every key at every modelled level; a
  non-multivalued slot holding a list passes the list through as plain
  dicts (breaking attribute access) — so list leaves need
  `multivalued: true` patches.
* **Schema gaps that would require `source_schema_patches` / reshaping**:
  `Project` lacks `pk`, `created`, `updated`, `description`, `language`;
  `dataset` must become `multivalued: true` (and `dataset_identifier`,
  `language` are missing on `Dataset`); collection-valued leaves (`format`,
  `metadata.standards`, `preservation.purpose` value list,
  `research_question.keywords` — which is a `Keywords` class, not a list,
  `data_quality_assurance`) are unmodelled; the cost **`unit` facet does
  not exist in the schema at all** (the exporter derives cost
  `description`/`currency_code` from `value.unit`).

### B4 — Target schema ↔ exporter divergences (parity gate cannot pass as-is)

Comparing `schema/target_models/madmp/madmp-edo.yaml` with the exporter's
output for the seed project:

| Aspect | Target schema (`madmp-edo.yaml`) | `madmp-exporter` output |
|---|---|---|
| `project` | single inlined `Project` | list `[{title, description, start, end}]` |
| `personal_data` / `sensitive_data` | `boolean` | `"yes"` / `"no"` / `"unknown"` |
| metadata | `Metadata.standard` | `{"metadata_standard_id": text}` |
| license | `license_ref` + `license_start_date` on `Distribution` | `license: [{license_ref, start_date}]` |
| contributor role | `string` | list |
| funding | `grant_id` Identifier list | no `grant_id` entries |
| cost | `title, value, currency, description, currency_code` | parsed number + `description`/`currency_code` from `unit` |
| keywords | `keyword` string list | source `Keywords` class (`gnd`/`other`/`wikidata`) |

The map cannot reproduce the exporter byte-for-byte while the target
schema and the exporter disagree; either the target schema is reshaped /
normalised or the parity gate needs an explicit, documented projection —
both are outside this folder.

### Comparison: ORCID vs `rdmo__to__madmp`

| Dimension | ORCID → regimo (REF-011 failure) | RDMO → maDMP (this finding) |
|---|---|---|
| Immediate blocker | Hyphenated payload keys unreachable as expression variables; eager `case()` | No schema for the RDMO answer store (B1) |
| Rule shape | Name precedence, first named employment, conditional ROR, Ringgold drop | Presence guards, ordered cost loop, first-candidate contact, option translation, list split/join (B2) |
| Engine limits | Unreachable keys, eager `case()` | Two-level `uuid5` (single-level needed), no `__import__`, no dict methods, all keys must be modelled (B3) |
| Schema state | Wire classes exist (`orcid-schema.yaml`) | Pivot schema lacks answer envelope, `multivalued`, cost `unit` (B1, B3) |
| Parity partner | n/a (driver verifies fixture) | `madmp-exporter` output diverges from target schema (B4) |
| Verdict | Procedural `java-class` via REF-012/013 | **Same class** → procedural `java-class`, or author an answer-envelope source schema first |

### Decision needed (open — REF-009 / REF-014)

1. **Procedural `java-class` (REF-012/013)** — `plan.yaml` +
   `map.java-class.yaml` + template + checked-in generated Java class,
   parity-gated against `madmp-exporter` on the seed project. Requires an
   explicit input contract for the RDMO answer store (first stage of the
   plan, or a separate envelope source schema).
2. **Answer-envelope source schema first** — author a LinkML schema for the
   RDMO answers envelope (`attribute`, `set_prefix`, `set_index`,
   `collection_index`, `text`, `value`, `option`, `unit`) under
   `schema/rdmo_model/` (or a new source model), then retry the declarative
   map for envelope → domain; keep `rdmo → madmp` procedural (or
   re-evaluate its rules). This turns envelope unwrapping from driver logic
   into schema, satisfying FEAT-015's spirit.
3. **Hybrid** — declarative envelope → `rdmo.linkml.yaml` map (if option
   abstraction / text-vs-value selection / set assembly prove expressible)
   plus procedural `rdmo → madmp`.

**Recommendation:** 2 + 1 combined — the answer-envelope schema is the
missing first-class source representation, and `rdmo → madmp` is procedural
according to B2–B4 (the exporter spec
`components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/transfo_spec/madmp-export.mapping.yaml`
is the executable reference). **Do not author `map.linkml-map.yaml` before
the path is decided.**

**Current code state:** no map/plan/descriptor exists in this folder; the
`socket-rdmo` wiring (`RDMO_METHODS`, default `linkml-map`) still raises
the loud "to be authored" error on `MapRunError`, and
`components/socket-rdmo/rdmo-steward/tests/test_socket_wiring.py` is
unchanged.

## Parity partner (the gate)

Inside a running RDMO instance the **`madmp-exporter`**
(`components/socket-rdmo/madmp-exporter/`) renders the same maDMP straight
from the answers (declarative `madmp-export.mapping.yaml` + procedural
`renderer.py`). Whatever path is chosen, the transformation authored here
must reproduce the exporter's output for the seed project
(`testing/rdmo/project-measurement-02/`) — the parity verdict feeds the
`Transformation` aggregate (`regimo_core.domain`) and its
`TransformationVerified` event. Whether the map replaces the exporter or
both live behind the parity gate is decided in the usability plan (open
question 2; default: parallel + gate).

## Rules for the authoring (once the path is decided)

* The transformation folder remains the **only** container of
  transformation logic (FEAT-015 paradigm, `../README.md`): envelope
  unwrapping, set assembly, boolean coercion live in the artifact (map
  expression for a `linkml-map`, `plan.yaml`/template for a `java-class`)
  or force a schema reshape — never a bespoke driver.
* If the declarative path is retried after the envelope schema exists: seed
  and extend per the **linkml-map-seed** procedure — start from the
  exporter's mapping spec + the seed-project answers, grow slice by slice
  with per-slice verify scripts.
* If the procedural path is chosen: follow the REF-012/REF-013 contract —
  self-describing `plan.yaml` + `map.java-class.yaml` + template, generated
  class checked in, `schema/codegen/generate_java_transformation.py
  --check` clean, verify script in this folder.

## References

* Card **REF-009** — `rdmo__to__madmp` map and parity gate (work card,
  backlog, blocked on the decision).
* Card **REF-014** — this declarative-feasibility finding.
* Cards **REF-011**, **REF-012**, **REF-013** — ORCID declarative failure
  and the procedural `java-class` path; `../patterns_orcid.md`.
* Feature **FEAT-015** — declarative transformation registry.
* `../../rdmo_model/README.md`, `../../rdmo_model/rdmo.linkml.yaml`,
  `../../target_models/madmp/madmp-edo.yaml`,
  `components/socket-rdmo/madmp-exporter/`,
  `testing/rdmo/project-measurement-02/`.
