# `rdmo__to__madmp` — standard RDMO domain → maDMP

**Status: to be authored.** This folder holds the linkml-map
TransformationSpecification that lifts the RDMO pivot model into the
machine-actionable DMP (RDA maDMP 1.2, EDO subset
`../../target_models/madmp/madmp-edo.yaml`) — the link of the chain

    pigeon (canonical questionary) → RDMO standard domain → maDMP → regimo

that the layering doctrine (`../../README.md`,
`../../source_models/pigeon/README.md`) names but the repository lacked
(folder scaffolded 2026-12-06, see
`projecting_spaces/EDO/Artefacts/03_Methods/Pigeon-to-regimo-usability-plan.md`).

## What will live here

* `map.linkml-map.yaml` — THE specification (all mapping logic):
  `source_schema` = `../../rdmo_model/rdmo.linkml.yaml`,
  `target_schema` = `../../target_models/madmp/madmp-edo.yaml`.
* `README.md` — provenance (cards, engine, verification).

## Parity partner (the gate)

Inside a running RDMO instance the **`madmp-exporter`**
(`components/socket-rdmo/madmp-exporter/`) renders the same maDMP straight
from the answers (declarative `madmp-export.mapping.yaml`). The map authored
here must reproduce the exporter's output for the seed project
(`testing/rdmo/project-measurement-02/`) — the parity verdict feeds the
`Transformation` aggregate (`regimo_core.domain`) and its
`TransformationVerified` event. Whether the map replaces the exporter or
both live behind the parity gate is decided in the usability plan (open
question 2).

## Rules for the authoring

* The map is the **only** container of transformation logic (FEAT-015
  paradigm, `../README.md`): envelope unwrapping, set assembly, boolean
  coercion live in the map (LinkML `expr`) or force a schema reshape — never
  a bespoke driver.
* Seed and extend per the **linkml-map-seed** procedure: start from the
  exporter's mapping spec + the seed-project answers, grow slice by slice
  with per-slice verify scripts.
