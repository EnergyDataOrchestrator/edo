---
id: "PIGEON-010-T03 — Round-trip crate verifier: profile/hash validation, re-execution from crate-local contents and loud verdict"
type: task
priority: high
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
  - verifier
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]]. Runs in parallel with T02/T04/T05/T06 after T01; write scope is the verifier bridge/adapter and its tests only.

# [[PIGEON-010-T03-roundtrip-crate-verifier]] — Round-trip crate verifier

## Business Context
> **As a** researcher / data steward
> **I want** to point Pigeon at any round-trip crate (including one copied or moved outside the repository) and have it re-execute the recorded engines/parameters from the crate's own inputs and spec, compare fresh outputs against the recorded ones, and give a loud `REPRODUCIBLE` / `NOT REPRODUCIBLE` verdict with a diff report
> **So that** I can trust or reject the crate's evidence and see exactly why a reproduction failed.

## Current state (verified 2026-12-19, code)
- No verifier exists in Pigeon or in `rdmo-steward` (historical `rdmo-questionary-tui crate-verify` / `roundtrip_crate.py` was retired in commit `98c366a`).
- Authoritative runner available to Python bridges: `regimo_core.socket.run_transformation(spec_ref, source, *, method=..., class_derivation=..., roots=...)`; `roots` can point at a crate-local spec snapshot so resolution does not depend on repo state.
- Crate profile of record: `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`; historical crate layout/recipe in `09_ROCrates/20261204-120717-answers__to__madmp/` (inputs/spec/outputs/evidence/provenance/recipe.json + ro-crate-metadata.json). Existing non-round-trip crates (`05_P05_...`, `cf2-006-weatherstation.crate`) are not verifiable round-trip crates.
- Self-sufficiency rule: re-execution depends only on crate contents; failures loud and actionable (missing input, hash mismatch, engine unavailable).
- T01 provides `roundtrip_common.py` (profile constants, path safety, sha256, canonical JSON + diff), `RoundTripVerification` domain type, `RoundTripCrateVerifierPort`, `VerifyRoundTripCrateUseCase`, and the bridge protocol.

## Scope
1. **Python bridge op script** `infrastructure/pigeon/src/main/resources/transformations/roundtrip_verify_bridge.py` (concatenated with `bridge_common.py` + `roundtrip_common.py`):
   - `verify <crateId> --crate-home DIR` (also accept crate id as folder name; reject path traversal/absolute escaping crate home).
   - **Loud structural validation before any execution:** crate folder exists; is a round-trip crate (has `provenance/recipe.json` matching profile; otherwise loud `invalid`/`not_found` with clear reason, e.g. "not a round-trip crate"); `ro-crate-metadata.json` parses and has descriptor/root dataset; recipe required fields present (`profile`, `transformation`, `engines`, `manifest`, `request`); every manifest entry path is relative and stays inside crate; every manifest file exists and sha256 matches; referenced inputs/spec/outputs/evidence paths resolve. Collect failures as structured checks + loud error/verdict; never silently skip.
   - **Re-execution from crate-local contents only:** load input from `data/inputs/` (per recipe request/inputs), select engine(s) recorded in recipe (`linkml-map` / `java-class`), resolve transformation roots to the crate's `data/spec/` snapshot only (no repo paths; verify recipe paths are crate-relative), call `regimo_core.socket.run_transformation(...)` with recorded parameters (`method`, `class_derivation` etc.), with bounded timeouts/loud unavailable if tooling (Python package, Maven/Java, linkml-map) missing.
   - **Comparison:** normalise fresh output and recorded output (`data/outputs/<way>.json`) with the shared canonical JSON helper, produce structured diff (`path`, `kind`, recorded, fresh) and equality; also compare recorded evidence/checks where applicable. Any mismatch yields `NOT_REPRODUCIBLE` with actionable diff + mismatch reason; all matching yields `REPRODUCIBLE` with empty diff report; structural/hash failure yields loud failure (`NOT_REPRODUCIBLE` or unavailable/invalid per T01 contract — document exact mapping).
   - Never mutate the crate (no writing into crate directories during verify; write any temporary work in system temp and clean up); never fetch HTTP, emit on bus or touch EDO state.
   - Return JSON matching T01's `RoundTripVerification` shape: crate id/path, verdict, checks list (name, status, message, path), diff entries/paths, duration, timestamp, loud error; include engine/tool versions recorded vs used.
2. **Java adapter** implementing `RoundTripCrateVerifierPort` (e.g. `PythonBridgeRoundTripCrateVerifierAdapter` under `infrastructure/transformations/`), mapping JSON → `RoundTripVerification` and error kinds → typed exceptions, honouring configured crate home/timeouts; unavailable tooling → `RoundTripCrateUnavailableException`, missing crate → `RoundTripCrateNotFoundException`, malformed response → base exception.
3. **Tests:**
   - Happy path against a T02-emitted (or crafted fixture) crate: `REPRODUCIBLE`, checks green, empty diff.
   - **Moved crate:** copy crate to a fresh temp directory outside the repo and verify successfully; assert no repo paths are used (run with changed cwd / only crate path).
   - **Tampered output/input:** modify a recorded output or input → loud `NOT_REPRODUCIBLE`/hash failure with actionable reason/diff path; modifying metadata/manifest → loud structural failure.
   - **Broken crates:** missing recipe, missing manifest entry/file, invalid JSON, non-round-trip crate (e.g. `cf2-006-weatherstation.crate` fixture/name) → loud typed error, never crash; unknown crate id → not found.
   - Unavailable tooling (invalid Python/Maven command or missing package) → unavailable state with reason.
   - Keep existing tests green.

## Acceptance Criteria
- [x] `roundtrip_verify_bridge.py` validates profile/manifest/hashes, re-executes recorded engines/params from crate-local inputs/spec only, compares normalised outputs and returns loud `REPRODUCIBLE` / `NOT REPRODUCIBLE` with diff report/reason.
- [x] Verifying a crate copied/moved outside the repo succeeds with no repository-state dependency.
- [x] Tampering, missing files, hash mismatch, non-round-trip crates, unknown crates and unavailable tooling produce loud typed failures with actionable reasons.
- [x] Verifier never mutates the crate and never returns a silent failure.
- [x] Adapter maps all contract fields/error kinds; tests cover happy/moved/tampered/broken/unavailable paths; full Pigeon suite green.
- [x] Parallel contract maintained: no edits to T01 types/ports/shared primitives beyond additive helpers agreed with T01 owner; no edits to emitter/catalogue/REST/UI files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Depends on:** [[PIGEON-010-T01-roundtrip-crate-contract-foundation]]; validates artefacts produced by [[PIGEON-010-T02-roundtrip-crate-emitter]].
- **Feeds:** [[PIGEON-010-T04-roundtrip-crate-catalogue-adapter]] (recorded verdict/evidence reading), [[PIGEON-010-T05-roundtrip-crate-rest-api]], [[PIGEON-010-T06-roundtrip-crate-desktop-ui]], [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/resources/transformations/roundtrip_verify_bridge.py`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/transformations/PythonBridgeRoundTripCrateVerifierAdapter.java`, verifier tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** T01 `roundtrip_common.py` (canonical diff/hash/path safety), `bridge_common.py`, `ways_demo_bridge.py`, `TransformationBridgeSupport`, `core/src/regimo_core/socket.py`, `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`, historical crate layout `20261204-120717-answers__to__madmp/`.
- **Validation partner:** T02 emitter agent should verify T02-emitted crates with this verifier; this agent validates the recipe/spec-snapshot contract against T02 implementation and documents any gap.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-010-round-trip-ro-crate]].
- *2026-12-19:* Implemented `roundtrip_verify_bridge.py`, `PythonBridgeRoundTripCrateVerifierAdapter`, offline adapter unit tests (`PythonBridgeRoundTripCrateVerifierAdapterTest`) and real-bridge integration tests (`RoundTripVerifyBridgePythonIntegrationTest`).
  - **Bridge mapping decisions:** missing crate home or unknown crate id → `not_found` (`RoundTripCrateNotFoundException` with requested crate id); unsafe crate id (traversal/absolute), non-directory crate, missing/unreadable recipe or wrong recipe profile ("not a round-trip crate") → `invalid` (`RoundTripCrateActionException`); missing tooling markers / unimportable `regimo_core` / missing executable → `unavailable` (`RoundTripCrateUnavailableException`).
  - **Structural validation gate:** profile/required fields/transformation/request/engines/input/manifest shape+coverage+hashes/metadata (context, graph ids, descriptor+root, references)/optional evidence are checked before any execution. Any failed structural check returns normal verdict `NOT_REPRODUCIBLE` with `reason="structural validation failed: ..."`, `verified_ways=[]`, `diff_entries=[]`; no engine is executed.
  - **Crate-local re-execution:** only the crate's `data/spec/` snapshot is copied (`copy2`, preserving mtimes so a prebuilt java jar is not rebuilt) into a system temp dir and cleaned in `finally`; roots are restricted to that temp copy, input comes from `data/inputs/`; `--edo-root` is not required to verify a moved crate. The crate itself is never mutated (verified by pre/post tree snapshot incl. sha256+mtime) and no `provenance/verification.json` is written (T04 may read it optionally).
  - **Output comparison:** canonical JSON equality; mismatch returns `NOT_REPRODUCIBLE` with `reason="verification failed: ..."`, a failed `engine.<way>.output` check, canonical `diff_entries` (`path` starting at `$`), and includes the way in `verified_ways` (the way *was* re-executed). Run failures omit the way and add a failed `engine.<way>.run` check.
  - **Tool versions:** `tool_versions_recorded` comes from recipe `tool_versions`; `tool_versions_used` reports `python` + installed `linkml-map`/`linkml-runtime` where available.
  - **Validation:** targeted verifier tests and full Pigeon suite green — `mvn -o -q -f infrastructure/pigeon/pom.xml test` → 737 tests, 0 failures, 0 errors, 0 skipped. No edits outside T03 write scope.
