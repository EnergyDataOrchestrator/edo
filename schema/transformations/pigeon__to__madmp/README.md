# `pigeon__to__madmp` — pigeon → maDMP

**Status: to be re-authored declaratively.** This folder holds the direct
lift of the canonical questionary into the machine-actionable DMP (RDA
maDMP 1.2, EDO subset `schema/target_models/madmp/madmp-edo.yaml`) — layer 2 of
the chain

    pigeon (canonical questionary) → RDMO standard domain → maDMP → regimo

(see the domain layering doctrine in `schema/README.md`).

## What lives here

* `legacy-pigeon-to-madmp.linkml-map.yaml` — the **legacy baseline**
  (moved here from `schema/source_models/pigeon/groundwork/Translation-Bindings/`,
  2026-12-06; not discovered by the registry — it predates the
  `map.linkml-map.yaml` contract and carries no `source_schema` /
  `target_schema`). Reference material for the re-authoring, not an
  executable spec.
* `map.linkml-map.yaml` — **to be authored**: the clean
  TransformationSpecification (`source_schema` =
  `../../source_models/pigeon/pigeon-schema.yaml`, `target_schema` =
  `../../target_models/madmp/madmp-edo.yaml`).

## Why re-authored, not migrated

The previous answers→maDMP mapping (`answers__to__madmp`, removed
2026-12-06) had accumulated **driver assembly knowledge outside the map** —
row-instance merging, candidate-priority selection, fallback synthesis,
boolean coercion — documented as "DRIVER concerns" in the spec and realised
in bespoke Python (`transformation_madmp.py` + the `verify_*.py` scripts).
That violates the paradigm (FEAT-015): the map is the only container of
transformation logic; engines are schema-agnostic generic drivers. The
re-authoring must express this knowledge **in the map** (LinkML `expr`)
or reshape the schemas — anything else is out of scope by definition.

## Baseline material

* `legacy-pigeon-to-madmp.linkml-map.yaml` (this folder) — the v2dmp
  consolidation.
* `schema/target_models/madmp/pigeon-to-madmp-mapping.yaml` — the design
  mapping (slot-level `map_to` paths).
* The removed `answers__to__madmp/` spec + verify scripts — recoverable
  from git history (edo-fresh, `schema/transformations/answers__to__madmp/`,
  pre-2026-12-06) if a detail of the driver behaviour is needed.
* Target schema documentation: `schema/README.md` (maDMP pipeline).
