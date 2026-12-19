---
id: "PIGEON-010-T07 — Round-trip crate docs, config/degradation guarantees and end-to-end verification"
type: task
priority: medium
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
  - docs
  - e2e
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]]. Wave 2 integration task: finalises docs/config/degradation and validates the work of T02–T06 together.

# [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]] — Round-trip crate docs, degradation and end-to-end

## Business Context
> **As a** Pigeon user / maintainer
> **I want** the round-trip crate capability documented and configured consistently, with explicit degradation behaviour and an end-to-end test that proves emit → browse → verify from a moved crate
> **So that** the capability is operable, operable without any EDO part running, and protected against regressions.

## Current state (verified 2026-12-19, code)
- Pigeon documentation: `infrastructure/pigeon/README.md` documents transformation features/config/env/endpoints/degradation; `.env.example` and `docs/openapi.yaml` exist.
- PIGEON-006 docs precedent: T06 updated README, `.env.example` and `docs/openapi.yaml` for transformations.
- T01–T06 add round-trip domain/ports/use cases, bridge scripts, adapters, REST and desktop UI; each task writes tests locally. No integration docs/e2e yet.
- Degradation principle: Pigeon starts and works without Python/EDO checkout/Maven/socket-ux; missing tooling yields explicit unavailable states with reasons; out-of-band only.

## Scope
1. **Configuration docs:** add round-trip config env vars to `infrastructure/pigeon/README.md` and `.env.example` (crate home `PIGEON_TRANSFORMATIONS_ROUNDTRIP_CRATE_HOME` with default resolution, timeouts, auto-emit flag if introduced) with examples; document invalid-config behaviour and default crate home under `projecting_spaces/EDO/Artefacts/09_ROCrates`.
2. **Feature docs:** document in README:
   - what a round-trip crate is and its profile of record (`09_ROCrates/README.md`), folder naming, `provenance/recipe.json` shape;
   - the bridge scripts (`roundtrip_emit_bridge.py`, `roundtrip_verify_bridge.py`, `roundtrip_catalogue_bridge.py`, shared `roundtrip_common.py`) and their dry-run, no-HTTP/no-bus/no-mutation guarantees;
   - REST endpoints and request/response shapes/status mappings, examples (curl);
   - desktop entry point, action behaviour (off FX thread), evidence pane, broken/non-round-trip state handling;
   - verdict semantics (`REPRODUCIBLE` / `NOT_REPRODUCIBLE` / unavailable/error) and the `bespoke` unavailable-with-references rule;
   - degradation behaviour when Python/EDO/Maven unavailable and independence from EDO parts.
3. **OpenAPI:** finalise `docs/openapi.yaml` round-trip paths/schemas (reviewing T05's fragment) and ensure auth/client examples are accurate.
4. **End-to-end tests / validation:** add or run an integration test that:
   - emits a crate for an executable transformation into a temp crate home (or uses a fixture crate from T02) and asserts profile + manifest + metadata;
   - lists it via catalogue and reads detail;
   - copies the crate to a temp location outside the repo and verifies it (T03) → `REPRODUCIBLE`; tampers an output → loud `NOT_REPRODUCIBLE`/structural failure;
   - exercises REST contract with stub ports and desktop panel model with fake use cases (if not already covered);
   - ensures no test requires network or a full Maven build where avoidable (or marks slow Maven build test appropriately, following existing test conventions).
5. **Cross-validation gate:** run the full `mvn -o -q -f infrastructure/pigeon/pom.xml test` suite; verify all PIGEON-010 acceptance criteria from the main card and record evidence/results in this card; document any deviations/known gaps (e.g. profile conformance not yet probed with ro-crate-java, if not covered).
6. **Dependency note (optional):** if PIGEON-010 changes EDO-side expectations, update [[Pigeon-EDO-Dependencies]] step 09 wording (only if accurate; coordinate with [[PIGEON-007-steward-workflow-first-slice]] to avoid duplicating step-panel scope).

## Acceptance Criteria
- [ ] README, `.env.example` and `docs/openapi.yaml` document all round-trip config, endpoints, bridges, verdicts, degradation and desktop entry accurately.
- [ ] End-to-end validation proves emit → catalogue/detail → moved-crate verify (`REPRODUCIBLE`) → tampered verify (loud failure), with all Pigeon tests green.
- [ ] Degradation is verified: Pigeon starts with no Python/EDO/Maven and round-trip surfaces show explicit reasons while other features work.
- [ ] Main card acceptance criteria reviewed and checked with recorded evidence; deviations/gaps documented.
- [ ] No overlapping edits with T02–T06 write scopes except integration-level fixes coordinated with the owning agent.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Depends on:** [[PIGEON-010-T02-roundtrip-crate-emitter]], [[PIGEON-010-T03-roundtrip-crate-verifier]], [[PIGEON-010-T04-roundtrip-crate-catalogue-adapter]], [[PIGEON-010-T05-roundtrip-crate-rest-api]], [[PIGEON-010-T06-roundtrip-crate-desktop-ui]].
- **Coordinates:** [[PIGEON-007-steward-workflow-first-slice]] (step 09 panel scope), [[Pigeon-EDO-Dependencies]] step 09, [[PIGEON-006-T06-transformation-desktop-cockpit]] docs precedent.

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/README.md`, `infrastructure/pigeon/.env.example`, `infrastructure/pigeon/docs/openapi.yaml`, integration/e2e tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`, this card's activity log, optional dependency-note wording.
- **References:** existing PIGEON-006 README/.env/OpenAPI updates, `TransformationDesktopWiringTest`, `PythonBridgeTransformationWaysDemoAdapterTest`, `TransformationVerifyDemoFlowTest`, `09_ROCrates/README.md`, `projecting_spaces/EDO/Artefacts/09_ROCrates/20261204-120717-answers__to__madmp/`.
- **Validation:** full Pigeon suite (`mvn -o -q -f infrastructure/pigeon/pom.xml test`); where possible a manual/live smoke on a temp crate home (do not require committing generated crates except T08's example).

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-010-round-trip-ro-crate]].
