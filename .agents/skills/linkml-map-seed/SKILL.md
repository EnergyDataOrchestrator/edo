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
- Target schema for maDMP: `infrastructure/fuseki-proto/inputs/linkml/05_P05_S05_madmp-schema.yaml`.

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

## Don'ts

- Don't encode driver logic (filters, CV checks) into the map — document it instead.
- Don't delete or "fix" the bespoke baseline while slices are in flight; both must stay runnable
  for A/B comparison (that comparability is the point of CF2-013).
- Don't run the live RDMO suite for map work; verify scripts are Django-free by design.
