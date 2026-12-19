---
id: "PIGEON-010-T04 — Round-trip crate catalogue adapter: list/detail under crate home with loud broken/non-round-trip states"
type: task
priority: medium
assignee: "@me"
status: done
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
  - catalogue
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]]. Runs in parallel with T02/T03/T05/T06 after T01; write scope is the catalogue bridge/adapter and its tests only.

# [[PIGEON-010-T04-roundtrip-crate-catalogue-adapter]] — Round-trip crate catalogue adapter

## Business Context
> **As a** data steward browsing Pigeon
> **I want** to see every crate under the crate home with its transformation key, creation time, recorded/latest verdict and evidence/provenance detail — with broken crates and non-round-trip crates shown explicitly rather than hidden or crashing the list
> **So that** I can choose a crate to inspect or verify and understand its state at a glance.

## Current state (verified 2026-12-19, code)
- No crate listing/detail reader exists in Pigeon.
- Crate home default (T01): `<edoRepoRoot>/projecting_spaces/EDO/Artefacts/09_ROCrates` (`PIGEON_TRANSFORMATIONS_ROUNDTRIP_CRATE_HOME`).
- Existing folders under `09_ROCrates/`: historical `20261204-120717-answers__to__madmp/` (has `provenance/recipe.json`, `ro-crate-metadata.json`, data dirs), `05_P05_S05_internal-format-json-schema-crate/` (+ zip), `cf2-006-weatherstation.crate/` (RO-Crate 1.1 but not a round-trip crate). Browser must tolerate all.
- Historical recipe shape (`20261204-120717-answers__to__madmp/provenance/recipe.json`): `profile`, `created_utc`, `transformation{key,source,target}`, `engines`, `manifest`, `tool_versions`, `command`. T01 extends recipe with a `request` section for T02/T03.
- Recorded verdict source for list rows: crate evidence (e.g. a saved verification report written by T03/verify action or `data/evidence/` JSON) where present; otherwise `UNKNOWN`; broken crate → loud error/problem state. Design exact state precedence in this task and document it (T01 `RoundTripCrateSummary` fields are fixed).
- T01 provides `RoundTripCrateCataloguePort`, `RoundTripCrateDetail`, `RoundTripCrateCatalogue`, `ListRoundTripCratesUseCase`, `GetRoundTripCrateDetailUseCase`, and the `roundtrip_catalogue_bridge.py` op contract.

## Scope
1. **Python bridge op script** `infrastructure/pigeon/src/main/resources/transformations/roundtrip_catalogue_bridge.py` (concatenated with `bridge_common.py` + `roundtrip_common.py`):
   - `list --crate-home DIR`: enumerate immediate child directories of crate home (sorted deterministically, newest first or by name; document); for each:
     - if it has `provenance/recipe.json` conforming to the round-trip profile → parse summary fields (key/source/target/created time from recipe or folder name, latest recorded verdict/reason from evidence if present, problem if unreadable/malformed);
     - if it is a directory without round-trip recipe (e.g. `cf2-006-weatherstation.crate`) → include with `notApplicable`/round-trip false + explicit reason (never crash, never pretend it is a round-trip crate);
     - if it looks like a round-trip crate but recipe/metadata is broken → include with loud `ERROR` state/problem and reason; do not silently drop;
     - ignore non-directory files (e.g. `.zip`) with no crash.
     - If crate home does not exist / tooling unavailable → follow T01 contract: unavailable catalogue with explicit reason (or empty with clear warning; document and keep consistent with T01).
   - `detail <crateId> --crate-home DIR`: resolve crate safely inside crate home (reject traversal/absolute); return `RoundTripCrateDetail` payload: summary, profile, recipe data (engines, params, tool versions, command, request), manifest entries (name, path, sha256, exists?), evidence files with metadata/recorded checks/diff report paths, plus loud error if the crate is broken or not a round-trip crate. Never mutate crate.
   - Never fetch HTTP, emit on bus or touch EDO state; stdout one JSON object; failure protocol from `bridge_common.py`.
2. **Java adapter** implementing `RoundTripCrateCataloguePort` (e.g. `PythonBridgeRoundTripCrateCatalogueAdapter` under `infrastructure/transformations/`), mapping JSON → `RoundTripCrateCatalogue`/`RoundTripCrateDetail`, error kinds → typed exceptions (`RoundTripCrateNotFoundException`, `RoundTripCrateUnavailableException`, `RoundTripCrateActionException`, base), honouring configured crate home/timeouts and degrading when Python/crate home unavailable.
3. **Tests:**
   - List with a temp crate home containing: a valid round-trip crate fixture (T02-produced or crafted minimal profile), the historical crate copy or crafted non-round-trip RO-Crate (`cf2-006`), a broken round-trip crate (missing recipe / malformed JSON), and a stray file/zip → deterministic list; valid crate shows verdict/state; non-round-trip shows reason; broken shows loud error; stray file ignored.
   - Detail for valid/broken/non-round-trip/unknown/traversal crate id → correct payload or loud typed error.
   - Unavailable tooling / missing crate home → explicit unavailable/degraded state with reason.
   - Keep existing tests green.

## Acceptance Criteria
- [x] `roundtrip_catalogue_bridge.py` lists and details crates under the crate home per T01 contract, with deterministic ordering and safe path resolution; broken/non-round-trip/stray entries are handled explicitly and loudly, never silently dropped or crashing.
- [x] Adapter maps JSON to T01 domain types and error kinds to typed exceptions; respects config and degradation.
- [x] Catalogue/detail never mutate crates, never fetch HTTP, never emit on bus or touch EDO state.
- [x] Tests cover valid, historical/non-round-trip, broken, unknown/traversal and unavailable cases; full Pigeon suite green.
- [x] Parallel contract maintained: no edits to T01 types/ports/shared primitives beyond additive helpers agreed with T01 owner; no edits to emitter/verifier/REST/UI files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Depends on:** [[PIGEON-010-T01-roundtrip-crate-contract-foundation]].
- **Feeds:** [[PIGEON-010-T05-roundtrip-crate-rest-api]], [[PIGEON-010-T06-roundtrip-crate-desktop-ui]], [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/resources/transformations/roundtrip_catalogue_bridge.py`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/transformations/PythonBridgeRoundTripCrateCatalogueAdapter.java`, catalogue tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** T01 `roundtrip_common.py`, `bridge_common.py`, `TransformationBridgeSupport`, existing PythonBridge adapters (`PythonBridgeTransformationRegistryAdapter`, `PythonBridgeTransformationDetailAdapter`), `09_ROCrates/README.md`, `09_ROCrates/20261204-120717-answers__to__madmp/`, `09_ROCrates/cf2-006-weatherstation.crate/`.
- **Validation partner:** T05 REST and T06 desktop agents consume this adapter's payloads via use cases; this agent should validate against T02/T03 evidence layout and document exact recorded-verdict lookup rules.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-010-round-trip-ro-crate]].
- *2026-12-19:* Implemented `roundtrip_catalogue_bridge.py`, `PythonBridgeRoundTripCrateCatalogueAdapter`, offline adapter unit tests (`PythonBridgeRoundTripCrateCatalogueAdapterTest`, 34 tests) and real-bridge integration tests (`RoundTripCatalogueBridgePythonIntegrationTest`, 8 tests).
  - **Bridge operations:** `list [--crate-home DIR]` and `detail <crateId> [--crate-home DIR]`. The script ends with `if __name__ == "__main__": main()` and defines `_dispatch`; `_cat_detail` receives args after the operation name (`args[0]` = crate id, `args[1:]` = options).
  - **Deterministic ordering:** immediate child directories only (files, zips, dotfiles ignored). Timestamped folders matching `^\d{8}-\d{6}-` first, sorted descending by folder name (newest first); all other directories follow, sorted descending by name. A symlink resolving outside the crate home is reported as `ERROR` with problem `crate link resolves outside crate home`.
  - **Summary verdict precedence:** (1) missing `provenance/recipe.json` or recipe with another profile → `NOT_APPLICABLE`, `round_trip: false`, explicit reason, no problem; (2) unreadable recipe / non-object recipe / structural problem (missing recipe fields `engines`/`manifest`/`request`/`metadata`, manifest shape/hashes/coverage, metadata context/graph/descriptor/references) → `ERROR` with a loud `problem`; (3) readable `provenance/verification.json` with valid `REPRODUCIBLE`/`NOT_REPRODUCIBLE` → that verdict (reason from `reason` or `reasons` string/list, else `recorded verification evidence reports <verdict>`); invalid recorded verdict → `ERROR`; (4) otherwise `UNKNOWN` with reason `no recorded verification evidence (provenance/verification.json absent)`.
  - **Detail:** safe resolution inside the crate home (traversal/separators/absolute → `invalid`), missing crate → `not_found`, broken or non-round-trip crate → `invalid` (`... is broken: ...` / `... is not a round-trip crate: ...`). Payload: summary, profile, engines (way, spec_file, params), tool_versions, command, request, manifest entries (name, path, sha256, exists), crate-relative `evidence_files` and `output_files`, and `recorded_verification` (`null` when absent/invalid, map otherwise).
  - **Degradation and errors:** `list` never throws — blank/unconfigured Python → `RoundTripCrateCatalogue.unavailable` without spawning a process; missing/unreadable crate home → `available:false` with explicit detail; malformed JSON / wrong `ok` flag / parse failure → unavailable with `Invalid round-trip crate tooling response: ...`; bridge `unavailable` → `RoundTripCrateUnavailableException`; `not_found` with a crate id → `RoundTripCrateNotFoundException`; `invalid`/`failed` → `RoundTripCrateActionException`; unknown kind → base `RoundTripCrateException`. `detail` blank id → `IllegalArgumentException` before spawning.
  - **Timeout:** reuses `transformations.getRoundTripVerifyTimeoutSeconds()` (fallback `AppConfig.DEFAULT_TRANSFORMATIONS_ROUNDTRIP_VERIFY_TIMEOUT_SECONDS` = 600s) because catalogue hashing/reads are comparable to verify cost.
  - **Validation:** `RoundTripCatalogueBridgePythonIntegrationTest` covers emitted crate list/detail without mutation, recorded verification precedence, non-round-trip/wrong-profile directories, malformed recipes and broken crates, deterministic ordering and stray entries, symlink escape, foreign/unknown/unsafe/unavailable detail failures, and the historical legacy crate (`20261204-120717-answers__to__madmp`, reported as `ERROR` with problem, detail `invalid`/broken — not special-cased). Targeted integration tests 8/8; full Pigeon suite green — `mvn -o -q test` → 787 tests, 0 failures, 0 errors, 0 skipped. No edits outside T04 write scope.
