# `pigeon__to__rdmo` — pigeon → standard RDMO domain

**Status: to be authored.** This folder is reserved for the linkml-map
TransformationSpecification that lifts the canonical questionary into the
standard RDMO domain — layer 1 of the chain

    pigeon (canonical questionary) → RDMO standard domain → maDMP → regimo

(see the domain layering doctrine in `schema/README.md`).

## What will live here

* `map.linkml-map.yaml` — THE specification (all mapping logic):
  `source_schema` = `../../source_models/pigeon/pigeon-schema.yaml`,
  `target_schema` = `../../rdmo_model/rdmo.linkml.yaml` (generated, see
  `schema/rdmo_model/README.md`).
* `README.md` — provenance (cards, engine, verification).

## Rules for the authoring

* The map is the **only** container of transformation logic. Anything the
  linkml-map engine cannot express (envelope unwrapping, row assembly,
  priority selection) must NOT be pushed into a driver — reshape the
  schemas or the map instead (paradigm FEAT-015,
  `../README.md`).
* Attribute families (dublin-core, kit, zenodo, oep — see
  `../../source_models/pigeon/README.md`) are questions/attributes of the *same*
  pigeon schema; the lift must map the whole domain, not per-variant
  subsets.

## Baseline material

* The pigeon questionary variants:
  `schema/source_models/pigeon/variants/` (dublin-core, kit, oep,
  zenodo) — the attribute families in their concrete RDMO shape.
* Legacy groundwork: `schema/source_models/pigeon/groundwork/` (v2dmp iterations, rdmo
  client experiments).
