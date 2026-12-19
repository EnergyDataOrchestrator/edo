---
id: "PIGEON-010-T08 — Auto-emit round-trip crate from demo/round-trip action and commit one example crate (stretch)"
type: task
priority: low
assignee: "@me"
status: backlog
story: "[[PIGEON-010-round-trip-ro-crate]]"
feature: "[[FEAT-018-roundtrip-ro-crate]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/010
  - roundtrip
  - ro-crate
  - stretch
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]] (stretch slice, mirroring CF2-014-T03). Depends on the emitter, catalogue and both Pigeon surfaces; do not start before T02/T04/T05/T06 are integrated.

# [[PIGEON-010-T08-roundtrip-crate-auto-emission-example]] — Auto-emission and example crate (stretch)

## Business Context
> **As a** researcher / data steward
> **I want** a round-trip action in Pigeon to optionally emit its RO-Crate automatically and one committed example crate to demonstrate the whole loop
> **So that** round trips in Pigeon naturally leave executable provenance and the capability is demonstrable out of the box.

## Current state (verified 2026-12-19, code)
- PIGEON-010 T02–T06 (target): explicit emit/verify, catalogue and REST/desktop surfaces; T01 config reserves `roundTripAutoEmit` (default `false`).
- Existing Pigeon transformation demo (`RunTransformationDemoUseCase` / `ways_demo_bridge.py` / `TransformationAdminPanelModel`) runs one fixture through the shared runner but emits no crate and does not support multi-way comparison; [[PIGEON-007-steward-workflow-first-slice]] owns step 09 panel/divergence evidence (do not duplicate).
- Crate home already contains historical/example crates: `20261204-120717-answers__to__madmp/`, `05_P05_S05_internal-format-json-schema-crate/`, `cf2-006-weatherstation.crate/`.

## Scope
1. **Opt-in auto-emission:** when `PIGEON_TRANSFORMATIONS_ROUNDTRIP_AUTO_EMIT=true` (or the config key chosen by T01), a Pigeon transformation demo/round-trip action emits a crate using the T02 emitter after a successful run (or for all executable ways), with loud non-blocking evidence if emission fails (do not silently swallow and do not break the demo result). Default remains off. Emit must respect the never-overwrite/collision rule and configured crate home.
2. **Surfaces:** expose the auto-emission toggle/result consistently in REST and desktop (result crate summary/verification reference shown in the UI/evidence); no duplicate emission when both paths aren't used separately; desktop remains off FX thread.
3. **Example crate:** commit one generated round-trip crate under `projecting_spaces/EDO/Artefacts/09_ROCrates/` using a stable fixture and executable transformation (e.g. a linkml-map transformation with a fixture under `testing/probes/...`), named per the convention; run T03 verifier to confirm `REPRODUCIBLE` and record the verdict/evidence in the crate and card. Keep crate size reasonable; no secrets/host-specific absolute paths.
4. **Docs/tests:** update README/.env.example/OpenAPI for the auto-emit option and example crate; add tests for opt-in default off, auto-emission on success, loud emission failure handling, and no double-emission; keep full suite green.

## Acceptance Criteria
- [ ] Auto-emission is opt-in (default off), emits a crate through the T02 emitter after a round-trip/demo, reports emission result/errors loudly, and never blocks/breaks the primary action.
- [ ] REST and desktop surfaces reflect the option/result consistently and keep threading/degradation guarantees.
- [ ] One example round-trip crate is committed under `09_ROCrates/` per profile/naming, verifies `REPRODUCIBLE`, and contains no secrets/absolute host paths.
- [ ] Docs/config/OpenAPI updated; tests cover opt-in on/off, failure handling and no double emission; full Pigeon suite green.
- [ ] No duplicate of [[PIGEON-007-steward-workflow-first-slice]] step 09 panel; no transformation semantics in Java; no EDO state mutation.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Depends on:** [[PIGEON-010-T02-roundtrip-crate-emitter]], [[PIGEON-010-T04-roundtrip-crate-catalogue-adapter]], [[PIGEON-010-T05-roundtrip-crate-rest-api]], [[PIGEON-010-T06-roundtrip-crate-desktop-ui]], [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]] (for docs).
- **Mirrors:** CF2-014-T03 (emission on every round trip + example crate, stretch).

## Technical Context & Resources
- **Write scope:** integration changes to `RunTransformationDemoUseCase`/desktop demo action/REST demo path as agreed with owning T02/T05/T06 agents, `AppConfig` auto-emit key (from T01), `README.md`/`.env.example`/`docs/openapi.yaml` auto-emit sections, new example crate folder under `projecting_spaces/EDO/Artefacts/09_ROCrates/`, T08 tests.
- **References:** T01 config/use cases, T02 emitter, T03 verifier, `ways_demo_bridge.py`, `RunTransformationDemoUseCase`, `TransformationAdminPanelModel`, `09_ROCrates/README.md`, `testing/probes/**`.
- **Validation partner:** T07 integration gate; T03 verifier validates the committed example crate.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-010-round-trip-ro-crate]] as the stretch slice (mirrors CF2-014-T03).
