---
name: linkml-map-seed
description: Seed a new linkml-map transformation (schema/transformations/<source>__to__<target>/) from a bespoke baseline, then extend it incrementally with per-slice verify scripts. Use when starting or growing a declarative mapping under schema/transformations/.
---

# Seed & grow a linkml-map transformation

Goal: replace a bespoke mapping (e.g. a YAML grammar consumed by a Python renderer) with
declarative linkml-map rules — incrementally, one verified slice at a time, so both
implementations can be compared at any point.

## Repository conventions (must follow)

- Transformation tree: `schema/transformations/<source>__to__<target>/` containing **always**:
  - `map.linkml-map.yaml` — the derivation spec (id URI `https://w3id.org/edo/trafos/...`)
  - `README.md` — provenance: which cards/commits motivated the slice, driver responsibilities, how to verify
  - one verify script per slice (e.g. `verify_cost.py`, `verify_host.py`)
- Source contract: `answers-source-schema.yaml` in the same folder if the source is RDMO answers
  (`AnswerRow`: attribute / set_prefix / set_index / collection_index / text / value / unit / option).
- Discovery: `rdmo_questionary_tui.transform_registry.discover` validates id / source_schema /
  target_schema / class_derivations and fails loudly — run it after every edit.
- Target schema for maDMP: `schema/ontology/Models/madmp-edo.yaml`
  (single source of truth; the copy under
  `infrastructure/fuseki-proto/inputs/linkml/` is legacy).

## Workflow

1. **Read the baseline.** Source schema, target schema, and the bespoke mapping (e.g.
   `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml`)
   plus its renderer. Note exact attribute paths and any transformations (options, templates,
   defaults, minted ids).
2. **Seed minimally.** Author `map.linkml-map.yaml` with ONE derivation slice
   (`class_derivations` with `populated_from: AnswerRow`, `expr:` over attribute paths).
   Provenance-stamp the description (card id, date, source of truth) and document driver
   responsibilities in the description + README:
   - unanswered-row filtering (driver-side, not in the map)
   - controlled-vocabulary membership checks (driver-side)
   - **`case()` evaluates eagerly** — use lazy conditional exprs for branches that would raise.
3. **Verify the slice.** Write `verify_<slice>.py` following `verify_cost.py`:
   - Django-free, run with the parent `.venv`
   - bespoke side: `MaDMPRenderer` + `tests/fakes.py` FakeExport + bundled mapping
   - linkml side: `ObjectTransformer(unrestricted_eval=True)` + `SchemaView`
   - ground truth: `testing/rdmo/project-measurement-02/ground-truth-answers.json`
     (+ synthetic rows where needed); exit 0/1 with a loud report.
   - If the bespoke side does NOT yet emit the value (that's often why the slice exists),
     compare the linkml output against the **expected literal** and say so in the harness output.
4. **Extend incrementally.** One slice per iteration: new derivation block → verify script →
   run `discover` → run all earlier verify scripts (regression) → update README provenance.
   Never widen scope mid-slice; log deviations on the card.

## Lessons learned (T02, follow these)

- **Multiple class_derivations from the same source type make `map_object` ambiguous.** Once
  two derivations share `populated_from` (e.g. `Cost` + `Host` from `AnswerRow`),
  `tr.map_object(src, source_type="AnswerRow")` raises. Pick the derivation explicitly:
  `next(c for c in tr.specification.class_derivations or [] if getattr(c, "name", None) == "Host")`
  and pass it as `class_derivation=`. Every verify script must do this (and keep older scripts
  working — update them in the same iteration).
- **The map file's top-level `description:` is a YAML literal block (`|`)** after a bad
  double-quoted multi-line edit broke parsing — prefer `|` blocks for long provenance text.
- **Probe the bespoke side with the rows it needs to assemble output**: the bespoke `get_dmp`
  iterates the dataset set, so a host/distribution probe needs a synthetic
  `project/dataset/id` row even when the ground truth has none, and the attribute path must
  match the mapping spec exactly (e.g. `project/dataset/preservation/repository`, NOT
  `project/preservation/repository`).
- **Verification split of concerns when bespoke ≠ target behaviour**: assert (a) the linkml
  side maps the sliced row to the expected literal, (b) every other row yields None (driver
  filters), (c) the bespoke side is confirmed silent for the sliced attribute but still
  emits its own neighbouring value (proves the baseline hasn't changed under you).
- **Name row-level derivations after the TARGET value, not the source attribute**
  (`Cost`, `Host`, `AccessUrl` — not `StorageType`, `DatasetUri`). One derivation per
  target slot/kind keeps the spec stable while source attributes churn.
- **Factor the generic helpers in each verify script**: a `derivation(tr, name)` picker
  (the ambiguity lesson, parameterised) and a `row(attribute, text)` synthetic-row builder.
  Each new verify script copies them; when a new lesson changes them, update ALL scripts
  in the same iteration.
- **For distribution-pair slices, probe BOTH distributions**: the bespoke renderer emits a
  during- and an after-distribution per dataset; the harness must show the sliced value is
  absent from bespoke output entirely while the neighbouring (already-mapped) value still
  appears on the distribution the bespoke mapping intends.
- **Collection-valued answers (one attribute, several collection_index rows) map row-level
  to one derivation; the DRIVER collects the entries** (e.g. `metadata/standards` → two
  `Metadata.standard` entries). The verify script must map each collection_index separately
  and assert one entry per row — the map itself stays row-level, no list logic in `expr`.
- **Target-schema extensions are part of the slice when the mapped decision needs a slot
  that maDMP 1.2 has but the EDO subset lacks** (precedent: `Cost.description/currency_code`
  in CF2-012-T03-S01; `Dataset.metadata`/`Metadata` in CF1-009-T03). Extend backward-
  compatibly (optional, multivalued where collection-valued), commit in the infrastructure
  submodule, and cite the precedent in the schema description + register row.
- **Gap-list rows can be trace-coverage artifacts — probe the bespoke side before deciding.**
  A value that appears in the answered-but-not-exported report may ALREADY be exported by
  the bespoke mapping (e.g. `funder/{id,name}` → `funding.funder.*`, `coordination/name`
  → contact fallback in CF1-009-T04): the report just lacks a trace row for that section.
  Run a bespoke `MaDMPRenderer.get_dmp` probe with synthetic rows BEFORE recording a mapped
  decision; if it is already exported, the fix is a trace-matrix row (T05), not a new
  derivation. Register the finding as a trace-coverage note, not as a gap.
- **Extending an existing derivation beats a sibling derivation when both map to the same
  target slot/kind** (CF1-009-T04: `sharing/repository` → after-distribution `host.title`
  fallback extended `Host.title`'s expr to a third candidate attribute instead of adding a
  `RepositoryHost` class). Document candidate priority (e.g. preservation before sharing)
  as a DRIVER assembly concern in the derivation description + README. Every verify script
  whose "all other rows → None" filter enumerates candidate attributes must be updated in
  the SAME iteration (a ground-truth row on the new candidate would otherwise fail the
  older harness).

## Don'ts

- Don't encode driver logic (filters, CV checks) into the map — document it instead.
- Don't delete or "fix" the bespoke baseline while slices are in flight; both must stay runnable
  for A/B comparison (that comparability is the point of CF2-013).
- Don't run the live RDMO suite for map work; verify scripts are Django-free by design.
