---
id: "REF-009 — rdmo__to__madmp linkml-map and parity gate against the madmp-exporter"
type: task
priority: medium
assignee: "@me"
status: backlog
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; transformation chain layer 2)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - transformation
  - linkml-map
  - rdmo
  - madmp
  - parity
---

> **Trigger:** feasibility report open item #5 — "`rdmo__to__madmp`-Map + Paritätsentscheidung gegen den Exporter" (`projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md` line 373) and the verified state `schema/transformations/rdmo__to__madmp/README.md` ("Status: to be authored") with no `map.linkml-map.yaml`.

# [[REF-009-rdmo-to-madmp-map-parity]] — rdmo__to__madmp map and parity gate

## Business Context
> **As a** EDO maintainer / data steward
> **I want** the missing `rdmo__to__madmp` linkml-map authored and its output gated for parity against the in-RDMO `madmp-exporter`
> **So that** the declared chain `pigeon → RDMO → maDMP → regimo` has its missing link outside RDMO too, and the `Transformation` aggregate / `TransformationVerified` event can record the parity verdict.

## Current state (verified 2026-12-19, code)
- `schema/transformations/rdmo__to__madmp/` contains **only `README.md`**
  (status now **blocked — declarative feasibility finding documented**,
  REF-014). Required map: `map.linkml-map.yaml`,
  `source_schema = ../../rdmo_model/rdmo.linkml.yaml`,
  `target_schema = ../../target_models/madmp/madmp-edo.yaml`.
- **Declarative feasibility finding (2026-12-19):** see
  [[REF-014-rdmo-to-madmp-declarative-feasibility]] and the folder README —
  `rdmo__to__madmp` is the **same class of failure as ORCID** (no source
  schema for the RDMO answer store, presence-sensitive imperative rules,
  `uuid5`/engine gaps, target-schema divergences from the exporter). Do not
  author `map.linkml-map.yaml` before the path decision (envelope source
  schema + procedural `java-class`, or hybrid).
- The folder README names the **parity partner**: `components/socket-rdmo/madmp-exporter/`
  (declarative spec
  `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/transfo_spec/madmp-export.mapping.yaml`;
  generic renderer/transformation code in the same package). Seed fixture:
  `testing/rdmo/project-measurement-02/` (also `testing/rdmo/seed_project.py`).
- `schema/transformations/README.md:33-37` lists the current transformations
  (`madmp__to__regimo`, `pigeon__to__rdmo` to be authored, `pigeon__to__madmp` re-author) —
  `rdmo__to__madmp` is not yet listed.
- Usability plan: `projecting_spaces/EDO/Artefacts/03_Methods/Pigeon-to-regimo-usability-plan.md`
  names the chain `pigeon → RDMO → maDMP → regimo`; Phase 2 requires authoring
  `pigeon__to__rdmo`, `rdmo__to__madmp`, re-authoring `pigeon__to__madmp` and re-verifying
  `madmp__to__regimo`; **decision 2** (2026-12-06) is "`rdmo__to__madmp` lives in parallel
  to the `madmp-exporter` — both stay, with a parity gate". The parity verdict feeds the
  `Transformation` aggregate and its `TransformationVerified` event.
- Companion open links (not covered by this card): `schema/transformations/pigeon__to__rdmo/`
  (README only, reserved; see [[CF2-011-Pigeon-RDMO-mapping]] and
  [[FEAT-004-pigeon-madmp-edo]]) and `schema/transformations/pigeon__to__madmp/`
  (README + `legacy-pigeon-to-madmp.linkml-map.yaml` only, needs re-authoring).
- `schema/transformations/madmp__to__regimo/map.linkml-map.yaml` is verified (isomorphic
  graph, 41/41 checks); the missing link is `rdmo__to__madmp`.

## Scope
1. **Author** `schema/transformations/rdmo__to__madmp/map.linkml-map.yaml` via the
   **linkml-map-seed** procedure: start from the exporter's mapping spec + the seed project
   answers, grow slice by slice with per-slice verify scripts.
2. **Implement the parity harness**: compare the map output against the `madmp-exporter`
   output on `testing/rdmo/project-measurement-02/`; record a structured parity verdict as
   evidence and feed the `Transformation` aggregate / `TransformationVerified` path
   (coordinate with `regimo_core` owners; do not invent a parallel verdict store).
3. **Record the parity decision outcome** (parallel vs. replace). Default is usability-plan
   decision 2 (parallel + parity gate); only change it with an explicit user decision.
4. **Map-only logic** (FEAT-015): no bespoke driver; reshape schemas or express rules in
   linkml-map if the engine needs it.
5. **Update docs** — folder README provenance (cards, engine, verification),
   `schema/transformations/README.md` current list; document the companion
   `pigeon__to__rdmo`/`pigeon__to__madmp` status without silently marking them done.
6. **Tests/verify scripts** for the map and parity harness; preserve existing tests.
7. **Out of scope:** re-authoring `pigeon__to__rdmo` or `pigeon__to__madmp` here (companion
   open dependencies in the usability plan), changing the `madmp-exporter`'s behaviour, and
   changing chains already verified (`madmp__to__regimo` is only re-verified after upstream
   maps change).

## Done Means…
- `schema/transformations/rdmo__to__madmp/map.linkml-map.yaml` exists, is discovered by the
  registry, and maps the seed project's RDMO model to `madmp-edo.yaml`.
- A parity verdict against the `madmp-exporter` is produced for the seed project and recorded
  as evidence; the replace-vs-parallel decision is recorded (default: parallel + gate).
- `schema/transformations/README.md` and the folder README are updated; tests/verify green.

## Notes / Decisions
- **Feasibility finding (2026-12-19):** `rdmo__to__madmp` is stacked in the
  same case as ORCID (declarative linkml-map not viable as-is) — evidence in
  [[REF-014-rdmo-to-madmp-declarative-feasibility]] and
  `schema/transformations/rdmo__to__madmp/README.md` (B1–B4: no answer-store
  source schema; presence-sensitive imperative rules; two-level `uuid5` /
  engine gaps; target schema ↔ exporter divergences). Decision on the path
  (envelope source schema first + procedural `java-class` recommended) is
  **open**; REF-009 stays backlog and blocked on it.
- **Decision (2026-12-06, usability plan #2):** `rdmo__to__madmp` lives in parallel to the
  `madmp-exporter`; both stay behind a parity gate.
- **Decision (2026-12-04, FEAT-015):** mapping logic lives only in the linkml-map spec;
  generic engines execute it.
- **Dependency risk:** the chain's upstream link `pigeon__to__rdmo` is also unauthored;
  document whether this map is seeded/verified directly from RDMO model instances so it can
  progress independently.

## Traceability
- Report: `2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md` open item #5 (line 373);
  usability plan `Pigeon-to-regimo-usability-plan.md` §2 state table, Phase 2, decision 2.
- [[Pigeon-EDO-Dependencies]] §2 (steps 02, 05, 06, 07), §5 item 3.
- [[Steward-Workflow-and-Pigeon]] §2 (steps 02, 05–07).
- Cards: [[CF2-002-maDMP-EDO]], [[CF2-004-LinkML-Map]], [[CF2-011-Pigeon-RDMO-mapping]],
  [[CF2-012-transformation-registry]], [[CF3-001-mapping-procedure]],
  [[FEAT-004-pigeon-madmp-edo]], [[FEAT-015-transformation-registry]],
  [[FEAT-017-madmp-mapping-specs]].
- Code/schema: `schema/transformations/rdmo__to__madmp/README.md`,
  `schema/transformations/README.md:33-37`, `schema/rdmo_model/rdmo.linkml.yaml`,
  `schema/target_models/madmp/madmp-edo.yaml`,
  `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/transfo_spec/madmp-export.mapping.yaml`,
  `testing/rdmo/project-measurement-02/`, `testing/rdmo/seed_project.py`.
