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
* **seed-parity derivations (CF2-013-T01-S01):** the remaining sections of
  the bespoke document, so the linkml side reaches M1 seed parity. The
  source contract gains **`ProjectInfo`** (the Project-model fields the
  bespoke mapping reads via `{project_field}` specs — pk/title/description/
  created/updated; populated by the DRIVER, not an answer). New
  derivations, all row-level like Cost/Host:
  - **dmp header:** `DmpHeader` (title template + created/modified
    isoformat, from ProjectInfo), `ProjectMeta` (project title/description),
    `ProjectSchedule` (start/end from the schedule answers). The minted
    dmp_id (uuid5 over `rdmo:project:{pk}`) stays a DRIVER concern.
  - **persons:** `Contact` (candidate bases `project/data_management` then
    `project/coordination`; name path `<base>/name`, mbox `<base>/mbox`),
    `PreservationContributor` (fixed role template inlined),
    `MetadataContributor` (role/set filled by the driver from the set
    element text).
  - **funding + language:** `FunderName`/`FunderId` (already bespoke-side;
    type default `url`, fixed `funding_status: granted` = driver),
    `DmpLanguage` (raw option uri_path; empty CV → dropped).
  - **dataset fields:** `DatasetDescription`, `DatasetQa` (raw text; the
    items_list split is driver), `DatasetTitle` (set element text;
    `Dataset #n` fallback is driver), `DatasetIdentifier`, `DataAccess`,
    `DistributionFormat`, `PidSystem`, `LicenseRef`, `LicenseStartDate`,
    `DatasetIssued` (one source attribute, two target slots → two
    derivations named after their target slot), `Keyword`,
    `DatasetLanguage`, `PersonalData`, `SensitiveData` (raw yesno text;
    bool + yes/no/unknown coercion is driver), `PreservationStatement`
    (checkbox values; `'; '` join is driver), `SecurityAndPrivacy` (fixed
    title inlined), `DatasetType`. `AccessUrl` gains `storage/uri` as the
    DURING candidate (bespoke role kept; placement is driver).
    `certified_with` stays derivation-free — register #12/#25: the yesno
    widget has no optionset, default `''` means never emitted.
  - [`verify_dataset_fields.py`](verify_dataset_fields.py) reproduces the
    bespoke `get_dataset` document from derivations + documented driver
    assembly (the T01-S02 prototype) on the enriched seed AND the seed
    alone; the EDO subset flattens the bespoke license list into
    `license_ref`/`license_start_date` on the distribution.

## Why the folder carries a source schema

[`answers-source-schema.yaml`](answers-source-schema.yaml) is the **source
contract of this transformation**: one row per RDMO answer keyed by attribute
path, exactly what the exporter's value provider
(`MaDMPRenderer.provider`: `get_value → .text / .value / .unit / .option`)
hands over. It is deliberately minimal and lives next to the map — the fuller
upstream schema with semantic slots (`01_P01_S01_rdmo-answers-schema.yaml`,
fuseki-proto inputs) is a different abstraction layer.

Target: the canonical maDMP schema
(`schema/ontology/Models/madmp-edo.yaml` — single source of
truth for the maDMP model in this repo; the copy under
`infrastructure/fuseki-proto/inputs/linkml/` is legacy and no longer
referenced by the round trip);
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
* **Seed-parity derivations:** CF2-013-T01-S01 (2026-12-07); the remaining
  sections of the bespoke document (header, persons, funding/language,
  dataset fields) + the `ProjectInfo` source-contract extension + the
  `AccessUrl` during candidate; branch `feat/mapping-tui`.
* **Engine adapter (full-document assembly):** CF2-013-T01-S02
  (2026-12-07); the S01 prototype driver assembly moved into engine code
  (`rdmo_questionary_tui/transformation_madmp.py`) — the linkml-map engine
  now produces every bespoke section (no fallback) and the pytest parity is
  in `rdmo-questionary-tui/tests/test_transformation_linkml.py`.
* **Feeds:** [[CF2-013-T01]] (renderer v2 / M1), [[CF1-009-T02]]/[[CF1-009-T03]]
  (cluster derivations follow this pattern).

Note: with several `class_derivations` sharing `populated_from` (`Cost`,
`Host`, `AccessUrl`, `MetadataStandard`, `ProjectSchedule`, `Contact`, …
from `AnswerRow`; `DmpHeader`, `ProjectMeta` from `ProjectInfo`),
`ObjectTransformer.map_object` is ambiguous — pass the explicit
`class_derivation` (every verify script does).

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
4. **Document assembly (CF2-013-T01-S02)** — the driver
   (`rdmo_questionary_tui/transformation_madmp.py`) owns: candidate priority
   (contact `base_attribute` list — first candidate answering `<base>/name`
   anchors name AND mbox), set-scoped role templates (`{set.text}` filled
   from the `project/dataset/id` row at the same `set_index`), CV
   translations through the bundled mapping's `options` tables,
   yes/no/unknown coercion, items/value-list joins, date normalisation,
   during/after distribution placement + the derived after `data_access`,
   `dmp_id` minting (uuid5 over `rdmo:project:{pk}`, type urn — no
   derivation by design) and the fixed `funding_status: granted`.
   Contributor specs bind to derivations via `base_attribute`; an unknown
   spec fails LOUDLY (`AssemblyError`).
5. **Documented gaps (declared, never silent):** person `contributor_id`
   has no derivation yet (no fixture answers `<base>/identifier`; parity
   unaffected — follow-up slice); `certified_with` deliberately
   derivation-free (yesno widget, empty CV, never emitted — register
   #12/#25); the host derivations bind the answer *text* while the bespoke
   during/after host specs read `extract: value` (equivalent on every
   fixture — text is populated; a value-only row would be a wire-form gap);
   security_and_privacy is emitted only when the answer text is non-empty
   (bespoke would carry an empty-text entry).
6. **Prototype correction carried into the harness** — the S01
   `verify_dataset_fields.py` prototype assembled dataset metadata entries
   with the key `standard`; the bespoke wire form is `metadata_standard_id`
   (CF1-009-T03 #22).  No fixture exercised it before; the harness now
   carries synthetic `metadata/standards` rows and locks the corrected form
   (same fix in the driver).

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
* [`verify_dmp_header.py`](verify_dmp_header.py) — dmp header + project meta
  (CF2-013-T01-S01): `DmpHeader`/`ProjectMeta` over a `ProjectInfo` instance
  (FakeProject values) vs the bespoke `get_dmp` header paths;
  `ProjectSchedule` over the ground-truth schedule rows; dmp_id minting
  confirmed as driver concern (uuid5 over `rdmo:project:{pk}`, type urn).
* [`verify_persons.py`](verify_persons.py) — contact + contributor
  derivations (CF2-013-T01-S01): ground-truth coordination contact,
  synthetic data_management branch (first-answering candidate anchors
  name AND mbox), preservation contributor (fixed role), metadata
  contributor (set-scoped role template, driver-filled), seed silence on
  contributors.
* [`verify_funding.py`](verify_funding.py) — funder + language
  (CF2-013-T01-S01): ground-truth funder name (no id → no funder_id),
  synthetic funder/id (type default `url`), empty language_options CV drop
  on both sides.
* [`verify_dataset_fields.py`](verify_dataset_fields.py) — the dataset
  field set (CF2-013-T01-S01): full-document equivalence between the
  bespoke `get_dataset` and the linkml derivations + documented driver
  assembly (T01-S02 prototype) on ground truth + synthetic rows covering
  every unanswered seed field, and on the seed alone; license flattened to
  `license_ref`/`license_start_date` (EDO subset), `issued` compared as
  ISO date, `pid_system` scalar (bespoke wire form); metadata entries in
  the `metadata_standard_id` wire form (S02 correction).
* **pytest full-document parity** (`rdmo-questionary-tui/tests/
  test_transformation_linkml.py`, CF2-013-T01-S02): the ENGINE (not the
  prototype) reproduces the full bespoke `get_dmp` document on the enriched
  seed AND the seed alone (license flatten + cost-order + JSON-date
  normalisation documented), plus `validation.structural_checks` green and
  per-section attribution (`transform_report`, fallback branch via
  monkeypatched capability).
* [`verify_m1_parity.py`](verify_m1_parity.py) — the M1 gate
  (CF2-013-T01-S03): full-document bespoke ≡ linkml-map on the seed alone
  (31 rows), field-level recursive diff over every leaf path (loud report
  with the differing path + both values), `validation.structural_checks`
  for BOTH outputs (37/37 each), documented normalisations identical to the
  pytest parity suite. **Result: M1 VERIFIED** — bespoke ≡ v2 on the seed.

Run:

```
.venv/bin/python schema/transformations/answers__to__madmp/verify_cost.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_host.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_access_url.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_metadata.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_repository_host.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_dmp_header.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_persons.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_funding.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_dataset_fields.py
.venv/bin/python schema/transformations/answers__to__madmp/verify_m1_parity.py   # the M1 gate
```

## Related cards

CF2-012-T03 · CF2-012-T03-S01 · CF1-008-T01-S01 (cost audit) · CF1-009-T02 (host slice) · CF1-009-T03 (access-url + metadata slices) · CF1-009-T04 (repository-host fallback slice) · CF2-013-T01-S01 (seed-parity derivations) · CF2-013-T01-S02 (engine adapter, full-document assembly) · CF2-013 (TUI loop)
