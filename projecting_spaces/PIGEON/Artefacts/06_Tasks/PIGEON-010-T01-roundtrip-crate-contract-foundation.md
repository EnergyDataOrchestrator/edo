---
id: "PIGEON-010-T01 — Round-trip crate contract, domain, ports, use cases, config and shared Python primitives"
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
  - contract
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]]. This is the **serial foundation** task: every other PIGEON-010 task depends on the contract defined here and must not redefine it.

# [[PIGEON-010-T01-roundtrip-crate-contract-foundation]] — Round-trip crate contract and foundation

## Business Context
> **As a** Pigeon developer / parallel agent
> **I want** the round-trip crate domain types, ports, thin use cases, config keys, shared canonical JSON/hash/path helpers and the bridge protocol fixed and committed first
> **So that** the emitter, verifier, catalogue, REST and desktop tasks can run independently in parallel on disjoint files without guessing each other's types or behaviour.

## Current state (verified 2026-12-19, code)
- No round-trip crate types or ports exist in `infrastructure/pigeon`; the existing transformation slice (PIGEON-006) has `TransformationSnapshot`, `TransformationVerification`, `TransformationWays`, `TransformationDemoResult` and ports `TransformationRegistryPort`/`DetailPort`/`VerificationPort`/`WaysDemoPort`, use cases under `application/usecases/`, adapters under `infrastructure/transformations/`, and Python bridges under `src/main/resources/transformations/`.
- Bridge execution pattern: `TransformationBridgeSupport.loadCombinedScript(operationResource)` concatenates `/transformations/bridge_common.py` + one op script and runs it with `python -c`; bridges print exactly one JSON object (`{"ok": true, ...}` or `{"ok": false, "error": {"kind": "not_found"|"unavailable"|"invalid"|"failed", "message": "..."}}`).
- `AppConfig.Transformations` (`infrastructure/AppConfig.java`) has `pythonCommand`, `edoRepoRoot` (default `../..`), `roots`, timeouts, `mavenCommand`, `fixtureRoots` (default `testing`), `fixtureFolder`, `demoTimeoutSeconds`; config is bound from `PIGEON_TRANSFORMATIONS_*`.
- Authoritative runner: `core/src/regimo_core/socket.py` (`run_transformation`, `run_map`, `run_java_class`, `MapRunError`). Crate profile of record: `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`; example historical recipe: `09_ROCrates/20261204-120717-answers__to__madmp/provenance/recipe.json`.
- The `bespoke` way has no mapping-only entry point through the shared runner (see `ways_demo_bridge.py`), so the contract must model unavailable ways explicitly.

## Scope
1. **Java domain types (`edu.kit.iai.domain`)** — immutable, null-safe value types following existing conventions (static `of(...)`, `getX()`, constants for verdicts), covering at minimum:
   - `RoundTripCrateSummary`: folder name/crate id, absolute path, transformation key/source/target, createdAt (UTC), `lastVerdict`, `verdictReason`, loud `problem` (nullable) for broken crates, whether it is a round-trip crate (non-round-trip crates listed with `notApplicable` reason).
   - `RoundTripCrateDetail`: summary + profile URL, recipe metadata (engines → spec file, parameters, tool versions, command, request info), manifest entries (`name`, `path`, `sha256`), evidence file listing and recorded verification metadata.
   - `RoundTripCrateCatalogue`: explicit availability (`available` + `detail` reason when tooling unavailable, mirroring `TransformationSnapshot`), list of crate summaries and scanned crate home.
   - `RoundTripEmitRequest`: transformation key, fixture path, optional `classDerivation`, selected ways (default: all executable declarative ways discovered for the key; `bespoke` may be reported unavailable), optional fixture roots; validate non-blank key/fixture with `IllegalArgumentException` before starting a process.
   - `RoundTripEmitResult`: crate summary/path, per-way execution outcomes (verdict/output summary/error/duration), canonical parity/diff evidence summary, overall verdict/error, timestamp.
   - `RoundTripVerification`: crate id/path, verdict (`REPRODUCIBLE` / `NOT_REPRODUCIBLE` / unavailable/error as appropriate), list of structured checks/evidence entries (name, passed/failed/unavailable, message, path), canonical diff entries/path, duration, timestamp, loud error reason.
   - `RoundTripCrateEngine`, `RoundTripCrateManifestEntry`, `RoundTripCrateCheck` (or equivalent nested types) as needed; keep exact names documented in Javadoc.
2. **Ports (`edu.kit.iai.application.ports`)** with typed exceptions mirroring `Transformation*`:
   - `RoundTripCrateCataloguePort`: `list()` → `RoundTripCrateCatalogue`; `detail(crateId)` → `RoundTripCrateDetail`.
   - `RoundTripCrateEmitterPort`: `emit(RoundTripEmitRequest)` → `RoundTripEmitResult`.
   - `RoundTripCrateVerifierPort`: `verify(crateId)` → `RoundTripVerification`.
   - Base `RoundTripCrateException` plus `RoundTripCrateNotFoundException`, `RoundTripCrateUnavailableException`, `RoundTripCrateActionException` (mapping: invalid/failed → action, missing crate → not found, missing tooling → unavailable, malformed bridge output → base).
3. **Thin use cases (`edu.kit.iai.application.usecases`)** over the ports, with exact public signatures consumed by REST/desktop:
   - `ListRoundTripCratesUseCase.execute()` → `RoundTripCrateCatalogue`.
   - `GetRoundTripCrateDetailUseCase.execute(String crateId)` → `RoundTripCrateDetail`.
   - `EmitRoundTripCrateUseCase.execute(RoundTripEmitRequest request)` → `RoundTripEmitResult`.
   - `VerifyRoundTripCrateUseCase.execute(String crateId)` → `RoundTripVerification`.
   - No business logic beyond validation/delegation (catalogue + verify/emit semantics stay in the authoritative Python side and adapters).
4. **Configuration (`AppConfig.Transformations`)**:
   - `roundTripCrateHome` ↔ `PIGEON_TRANSFORMATIONS_ROUNDTRIP_CRATE_HOME`; default resolves to `<edoRepoRoot>/projecting_spaces/EDO/Artefacts/09_ROCrates` (document resolution: absolute path used as-is, relative resolved against EDO repo root / cwd consistently with existing `edoRepoRoot` handling).
   - `roundTripTimeoutSeconds` / reuse existing timeouts: define bounded emit and verify timeouts (e.g. `emitTimeoutSeconds`/`verifyTimeoutSeconds` or reuse `demoTimeoutSeconds`/`verifyTimeoutSeconds`; document choice), `roundTripAutoEmit` (default `false`, reserved for T08).
   - Invalid config never prevents Pigeon from starting; surfaces unavailable with reason (mirror existing validation).
5. **Shared Python primitives (`src/main/resources/transformations/roundtrip_common.py`)** concatenated for round-trip bridges (extend `TransformationBridgeSupport` minimally with an overload that loads an additional shared common script; keep existing PIGEON-006 behaviour/tests unchanged):
   - Profile constants (`https://w3id.org/edo/trafos/roundtrip-crate/1.0`, RO-Crate 1.1 context/URL), folder naming `YYYYMMDD-HHMMSS-<source-stem>__to__<target-stem>` (UTC), collision rule (never overwrite; loud failure), safe relative-path checks (reject absolute/`..` escaping the crate).
   - `sha256_file` / `sha256_bytes`, UTC timestamp helper, manifest helpers, minimal JSON read/write helpers.
   - **Canonical JSON normalisation + diff** used identically by emitter and verifier: deterministic serialisation (sorted object keys, stable list order, unicode preserved), structured diff output (`path`, `kind` added/removed/changed, `recorded`, `fresh`) with JSONPath-like paths (`$.a.b[0]`), equality helper. This is generic evidence, never transformation semantics.
6. **Bridge protocol contract** (documented in `roundtrip_common.py` docstring and the task card/notes) fixing operation names, arguments, and JSON result shapes so T02/T03/T04 implement disjoint op scripts and T04/T05/T06 rely on the contract:
   - `roundtrip_emit_bridge.py`: `emit <key> --fixture PATH [--way W ...] [--class-derivation C] [--fixture-root R ...] [--crate-home DIR]` → `{"ok": true, "result": { ...RoundTripEmitResult fields... }}`.
   - `roundtrip_verify_bridge.py`: `verify <crateId> --crate-home DIR` → `{"ok": true, "result": { ...RoundTripVerification fields... }}`.
   - `roundtrip_catalogue_bridge.py`: `list --crate-home DIR` → catalogue payload; `detail <crateId> --crate-home DIR` → detail payload.
   - All use `bridge_common.py` failure protocol (`not_found`/`unavailable`/`invalid`/`failed`); no op script uses `from __future__ import annotations`; stdout stays one JSON object.
   - Include the `provenance/recipe.json` shape (profile, `created_utc`, `transformation{key,source,target}`, `request{fixture,ways,class_derivation,...}`, `engines{way:{spec_file,params}}`, `manifest[]`, `tool_versions`, `command`) matching the profile of record + historical example.
7. **Tests:** unit tests for domain validation, config resolution/validation, and all four use cases with fake ports; unit test for `roundtrip_common.py` diff/hash/path helpers (e.g. Python test executed via Maven/JUnit or existing test convention) — no real crate files needed; keep existing suite green.

## Acceptance Criteria
- [x] All domain types, ports, exceptions and use cases in item 1–3 exist with documented signatures and Javadoc; use case tests with fake ports pass.
- [x] `AppConfig.Transformations` exposes the round-trip config keys with defaults and validation; existing config tests pass.
- [x] `roundtrip_common.py` exists with profile/path/hash/canonical-diff helpers and the bridge protocol documented; helper tests pass.
- [x] `TransformationBridgeSupport` supports concatenating the extra round-trip common script without breaking existing transformation bridges/tests.
- [x] The contract (types/ports/use-case signatures + bridge operation/JSON shapes + recipe shape) is documented in this card's Activity Log / Notes so parallel agents can implement T02–T06 directly against it.
- [x] `mvn -o -q -f infrastructure/pigeon/pom.xml test` is green.

## Subtasks
None — foundation is one coherent card; keep changes additive and minimal.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)
- **Unblocks:** [[PIGEON-010-T02-roundtrip-crate-emitter]], [[PIGEON-010-T03-roundtrip-crate-verifier]], [[PIGEON-010-T04-roundtrip-crate-catalogue-adapter]], [[PIGEON-010-T05-roundtrip-crate-rest-api]], [[PIGEON-010-T06-roundtrip-crate-desktop-ui]].

## Technical Context & Resources
- **Files/repos affected (write scope):** `infrastructure/pigeon/src/main/java/edu/kit/iai/domain/RoundTrip*.java`, `infrastructure/pigeon/src/main/java/edu/kit/iai/application/ports/RoundTrip*.java`, `infrastructure/pigeon/src/main/java/edu/kit/iai/application/usecases/{ListRoundTripCratesUseCase,GetRoundTripCrateDetailUseCase,EmitRoundTripCrateUseCase,VerifyRoundTripCrateUseCase}.java`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/AppConfig.java`, `infrastructure/pigeon/src/main/resources/transformations/roundtrip_common.py`, minimal additive change to `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/transformations/TransformationBridgeSupport.java`, tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** PIGEON-006 domain/ports/use cases/adapters patterns; `TransformationSnapshot`, `TransformationVerification`, `TransformationCheck`, `TransformationDemoRequest/Result`; `TransformationBridgeSupport`; `bridge_common.py`; `ways_demo_bridge.py`; `09_ROCrates/README.md`; `09_ROCrates/20261204-120717-answers__to__madmp/provenance/recipe.json`; `core/src/regimo_core/socket.py`; `core/src/regimo_core/domain.py` (`VerifyProvenance`).
- **Parallel agents:** T02–T06 may inspect the committed T01 types and must not modify them without escalating; T02/T03/T04 share `roundtrip_common.py` (owned by T01) and extend only via their own op script.

## Activity Log / Notes
- *2026-12-19:* Card created as the serial foundation of [[PIGEON-010-round-trip-ro-crate]]; parallelisation plan fixed (T02–T06 wave 1 after T01, T07 wave 2, T08 stretch).
- *2026-12-19 — contract decisions:* profile URL `https://w3id.org/edo/trafos/roundtrip-crate/1.0`; folder naming `YYYYMMDD-HHMMSS-<source>__to__<target>`; collision = loud failure, never overwrite; `bespoke` modelled as unavailable-with-references; crate-local spec snapshot must be sufficient for re-execution; canonical diff is generic JSON evidence; recipe includes a `request` section so a crate records how it was made without repo state.
- *2026-12-19 — implemented (foundation landed, suite green 573 tests):*
  - Domain (`edu.kit.iai.domain`): `RoundTripVerdict`; `RoundTripCrateSummary.of(crateId,path,roundTrip,transformationKey,source,target,createdAt,lastVerdict,verdictReason,problem)`; `RoundTripCrateEngine.of(way,specFile,params)`; `RoundTripCrateManifestEntry.of(name,path,sha256,exists)`; `RoundTripCrateCheck.of(name,status,message,path)` (`STATUS_PASSED/FAILED/UNAVAILABLE`); `RoundTripDiffEntry.of(path,kind,recorded,fresh)` (`KIND_ADDED/REMOVED/CHANGED`; null side → `""`); `RoundTripEngineOutcome.of(way,verdict,outputPath,outputSummary,error,durationMs)`; `RoundTripCrateCatalogue.available(crateHome,crates)` / `.unavailable(crateHome,detail)`; `RoundTripCrateDetail.of(summary,profile,engines,toolVersions,command,request,manifest,evidenceFiles,outputFiles,recordedVerification)` (summary required; maps allow null values); `RoundTripEmitRequest(transformationKey,fixturePath,classDerivation,ways,fixtureRoots)` — single public 5-arg ctor + `of(...)` (Jackson parameter-names binding for REST), rejects blank key/fixture; `RoundTripEmitResult.of(verdict,error,crateId,cratePath,outcomes,parityVerdict,paritySummary,diffEntries,durationMs,timestamp)` (`VERDICT_PASSED/FAILED/UNAVAILABLE`); `RoundTripVerification.of(crateId,cratePath,verdict,reason,checks,diffEntries,toolVersionsRecorded,toolVersionsUsed,verifiedWays,durationMs,timestamp)` (`VERDICT_REPRODUCIBLE/NOT_REPRODUCIBLE`; reason blank → `""`).
  - Ports (`application.ports`): `RoundTripCrateCataloguePort.list()/detail(crateId)`; `RoundTripCrateEmitterPort.emit(RoundTripEmitRequest)`; `RoundTripCrateVerifierPort.verify(crateId)`; `RoundTripCrateException` base with `RoundTripCrateNotFoundException(crate[,message])`, `RoundTripCrateUnavailableException(message[,cause])`, `RoundTripCrateActionException(message[,cause])`.
  - Use cases (`application.usecases`, `@Service`): `ListRoundTripCratesUseCase.execute()`, `GetRoundTripCrateDetailUseCase.execute(crateId)` (blank → `IllegalArgumentException`), `EmitRoundTripCrateUseCase.execute(request)` (null → NPE), `VerifyRoundTripCrateUseCase.execute(crateId)` (blank → `IllegalArgumentException`).
  - Config (`AppConfig.Transformations`): `roundTripCrateHome` (`PIGEON_TRANSFORMATIONS_ROUNDTRIP_CRATE_HOME`, default `<edoRepoRoot>/projecting_spaces/EDO/Artefacts/09_ROCrates` via `roundTripCrateHomeOrDefault(Path resolvedEdoRoot)`; invalid path warns and falls back), `roundTripEmitTimeoutSeconds` (default 600), `roundTripVerifyTimeoutSeconds` (default 600), `roundTripAutoEmit` (default false); `application.properties` binds `PIGEON_TRANSFORMATIONS_ROUNDTRIP_*`.
  - Bridge support: `roundtrip_common.py` contains the full protocol contract in its module docstring plus constants/helpers (`utc_timestamp`, `crate_folder_timestamp`, `split_transformation_key`, `crate_folder_name`, `is_safe_relative_path`, `require_safe_relative_path`, `resolve_crate_path`, `crate_path_for`, `sha256_bytes`, `sha256_file`, `read_json`, `write_json_file`, `manifest_entry`, `canonicalize_json`, `canonical_json`, `canonical_pretty_json`, `json_values_equal`, `json_diff`). `TransformationBridgeSupport.loadRoundTripCombinedScript(op)` = `bridge_common.py` + `roundtrip_common.py` + op script. `RoundTripCrateFallbackConfiguration` registers unavailable fallbacks for the three ports guarded by `@ConditionalOnMissingBean` so T02–T04 adapters replace them automatically and the Spring context stays green meanwhile.
  - Contract recap: error kinds map `not_found`→NotFoundException, `unavailable`→UnavailableException, `invalid`/`failed`→ActionException, malformed→base; `list()` degrades to `RoundTripCrateCatalogue.unavailable`; summary verdict precedence: no recipe→`NOT_APPLICABLE` (roundTrip=false, reason, no problem), structural problem→`ERROR` + loud problem, recorded verification evidence→its verdict, else `UNKNOWN` reason; verify structural/hash/metadata/output mismatch is a normal `NOT_REPRODUCIBLE` result (skip re-execution when structural fails), missing/unknown crate→not_found, non-round-trip/unparseable recipe/traversal→invalid, tooling unavailable→unavailable; emit fails loud with no partial crate, `bespoke`-only→unavailable; crate layout per `09_ROCrates/README.md` (`ro-crate-metadata.json`, `data/inputs/`, `data/spec/` self-contained snapshot, `data/outputs/<way>.json`, `data/evidence/`, `provenance/recipe.json`); recipe shape with `profile`, `created_utc`, `transformation{key,source,target}`, `request{fixture,ways,class_derivation,fixture_roots}`, `engines{way:{spec_file,params}}`, `manifest[{name,path,sha256}]`, `tool_versions`, `command`; detail payload fields per `roundtrip_common.py` docstring; list ordering newest crate id first, stray files ignored.
