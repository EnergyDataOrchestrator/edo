# answers__to__madmp — RDMO answers → maDMP

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the transformation logic. **Slices:**

* **cost (CF2-012-T03-S01):** the 20 audited cost leaves (CF1-008-T01-S01)
  expressed as linkml-map derivations.
* **host (CF1-009-T02):** the during-distribution host — the mapped decision
  `project/dataset/storage/type` (e.g. "GitLab.") →
  `dataset.distribution[during]/host.title`. The bespoke baseline fills
  `host.title` only on the AFTER-project distribution (from
  `project/preservation/repository`) and exports `storage/type` nowhere —
  hence the mapped decision. The derivation is row-level like `Cost`
  (non-storage rows → `title=None`, driver filters); which distribution
  (during vs after) receives the host, and `host.url`, are **driver assembly
  concerns**.
* **access_url (CF1-009-T03):** the after-distribution access URL — the mapped
  decision `project/dataset/uri` (published OEP table URL) →
  `dataset.distribution[after]/access_url`. Bespoke fills only the
  during-distribution access_url (from `project/dataset/storage/uri`); the
  derivation is row-level, the during/after assignment is a driver concern.
* **metadata_standard (CF1-009-T03):** `project/dataset/metadata/standards`
  (one row per collection element) → `dataset.metadata[*].standard` — the
  target schema gained an optional multivalued `Metadata` block for this slice
  (maDMP 1.2 `dataset/metadata/metadata_standard_id`; backward-compatible, same
  precedent as the `Cost` extension). The driver collects the per-collection
  entries.
* **repository_host_fallback (CF1-009-T04):** the after-distribution host
  gains a fallback candidate — `project/dataset/sharing/repository` (ground
  truth: "OpenEnergy Platform", exported nowhere by the bespoke baseline) →
  `dataset.distribution[after]/host.title`, BEHIND the first candidate
  `project/dataset/preservation/repository` (the bespoke role, kept). The
  `Host` derivation was extended (three candidate attributes) instead of
  adding a sibling derivation — one derivation per target slot/kind; the
  candidate priority (preservation before sharing) is a **driver assembly
  concern**. Ground truth contains the `sharing/repository` row but no
  `preservation/repository` row — both sides are probed in
  [`verify_repository_host.py`](verify_repository_host.py).

## Why the folder carries a source schema

[`answers-source-schema.yaml`](answers-source-schema.yaml) is the **source
contract of this transformation**: one row per RDMO answer keyed by attribute
path, exactly what the exporter's value provider
(`MaDMPRenderer.provider`: `get_value → .text / .value / .unit / .option`)
hands over. It is deliberately minimal and lives next to the map — the fuller
upstream schema with semantic slots (`01_P01_S01_rdmo-answers-schema.yaml`,
fuseki-proto inputs) is a different abstraction layer.

Target: the canonical maDMP schema
(`infrastructure/fuseki-proto/inputs/linkml/05_P05_S05_madmp-schema.yaml`);
its `Cost` class was extended with the two real maDMP 1.2 fields
(`description`, `currency_code`) for this slice — backward-compatible,
optional.

## Provenance

* **Origin:** CF2-012-T03-S01 (2026-12-04); bespoke baseline:
  `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/`
  (`renderer.get_cost` + the cost list in `data/madmp-export.mapping.yaml`).
* **Host slice:** CF1-009-T02 (2026-12-05); decisions triaged in
  `projecting_spaces/EDO/Artefacts/07_Fragments/scripts/dmp/measurement_02/
  cluster-triage.md` (cluster (b)).
* **Access-url + metadata slices:** CF1-009-T03 (2026-12-05); clusters (c) and
  (d) of the same triage; metadata slice needed the target-schema extension
  (infrastructure commit, `Metadata` class).
* **Repository-host fallback slice:** CF1-009-T04 (2026-12-06); cluster (f) of
  the same triage; clusters (e) turned out to be largely trace-coverage
  artifacts — the bespoke side already exports funder + coordination contact
  (see register #24 and the CF1-009-T04 card).
* **Feeds:** [[CF2-013-T01]] (renderer v2 / M1), [[CF1-009-T02]]/[[CF1-009-T03]]
  (cluster derivations follow this pattern).

Note: with two `class_derivations` (`Cost`, `Host`) both populated from
`AnswerRow`, `ObjectTransformer.map_object` is ambiguous — pass the explicit
`class_derivation` (see both verify scripts).

## Engine capability notes (driver responsibilities)

Same pattern as rule C6 / the SMS JSON:API unwrap in CF2-004 — these stay
outside the map:

1. **Unanswered-row filtering** — the bespoke `get_cost` returns `None` and the
   driver skips it. The spec maps `text=None → value=None`; the driver filters
   falsy rows before transformation.
2. **Currency-CV membership** — the spec emits the raw first-3-uppercase of
   the unit (`Euro → EUR`); membership in the ISO 4217 CV
   (`options.currency_codes` of the bespoke mapping) is applied by the driver
   until the options section migrates (CF2-012-T03-S02).
3. **linkml-map `case()` evaluates branch values eagerly** — a raising branch
   poisons the whole expression; therefore the value coercion uses lazy
   conditional expressions (`int(text) if … else …`) instead of `case()` for
   the raising branches.

## Verification

Django-free harnesses (parent `.venv`):

* [`verify_cost.py`](verify_cost.py) — compares the linkml-map output against
  the bespoke `get_cost` on the shared ground truth
  (`testing/rdmo/project-measurement-02/ground-truth-answers.json`, 18 answered
  + 2 unanswered leaves) plus synthetic unit rows (`Euro`, `hours`) for the
  description/currency path.
* [`verify_host.py`](verify_host.py) — verifies the host slice against the
  expected literal (`storage/type` → `Host(title='GitLab.')`), the driver-side
  filter on all 31 non-storage ground-truth rows, and (for contrast) that the
  bespoke baseline stays silent for `storage/type` while still emitting its
  after-host from a synthetic `project/dataset/preservation/repository` row
  (`RADAR4KIT`). Ground truth contains no `storage/type` row — the value comes
  from the live project dump behind the CF1-009-T01 triage.
* [`verify_access_url.py`](verify_access_url.py) — `dataset/uri` →
  `AccessUrl(access_url=…)` literal, filter + bespoke-silence checks, during
  access_url from a synthetic `storage/uri` row as the neighbouring-value probe.
* [`verify_metadata.py`](verify_metadata.py) — collection-row handling: each
  `metadata/standards` collection element maps to one `Metadata(standard=…)`
  entry (driver collects), filter + bespoke-silence checks.
* [`verify_repository_host.py`](verify_repository_host.py) — the fallback
  slice: ground-truth `sharing/repository` row → `Host(title='OpenEnergy
  Platform')`, synthetic `preservation/repository` row →
  `Host(title='RADAR4KIT')` (both candidates row-level; priority is driver
  assembly), filter on the remaining rows, and the bespoke-silence checks.
  [`verify_host.py`](verify_host.py) was updated in the same iteration (its
  non-candidate filter now excludes all three host attributes).

Run:

```
.venv/bin/python schema/transformations/answers__to__madmp/verify_cost.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_host.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_access_url.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_metadata.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_repository_host.py
```

## Related cards

CF2-012-T03 · CF2-012-T03-S01 · CF1-008-T01-S01 (cost audit) · CF1-009-T02 (host slice) · CF1-009-T03 (access-url + metadata slices) · CF1-009-T04 (repository-host fallback slice) · CF2-013 (TUI loop)
