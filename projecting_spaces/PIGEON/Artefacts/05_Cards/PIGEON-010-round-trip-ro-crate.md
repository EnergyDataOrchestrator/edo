---
id: "PIGEON-010 — Round-trip RO-Crate: emit, consume and verify transformation reproducibility (CF2-014 realisation)"
type: task
priority: high
assignee: "@me"
status: backlog
story: "[[CF2-014-round-trip-RO-Crate]]"
feature: "[[FEAT-018-roundtrip-ro-crate]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/010
  - roundtrip
  - ro-crate
  - transformation
  - phase-3
---

> **Trigger:** [[CF2-014-round-trip-RO-Crate]] defines the round-trip RO-Crate capability (self-sufficient crate per transformation round trip, movable and re-executable, loud reproducibility verdict, browsable/guided consumption). Its historical TUI implementation was retired with the bespoke `answers→maDMP` subsystem, so the capability must be realised against the current EDO stack and surfaced in Pigeon's desktop and REST surfaces ([[Pigeon Context Map]] §7 Phase 3, decision 2 out-of-band operator, decision 10 REST baseline).

# [[PIGEON-010-round-trip-ro-crate]] — Round-trip RO-Crate

## Business Context
> **As a** researcher / data steward
> **I want** every transformation round trip wrapped in a self-sufficient RO-Crate under `09_ROCrates/`, and a Pigeon view that browses crates, shows the evidence and re-runs the recorded round trip for a loud reproducibility verdict
> **So that** I can reproduce a transformation, evaluate its qualitative aspects, and trust or reject the evidence without relying on hidden repository state.

## Definition of record
[[CF2-014-round-trip-RO-Crate]] and the crate profile of record in
`projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`:

- One crate folder per round trip, named `YYYYMMDD-HHMMSS-<source-stem>__to__<target-stem>/`
  under `projecting_spaces/EDO/Artefacts/09_ROCrates/`.
- Crate contents (minimal profile): `ro-crate-metadata.json` (RO-Crate 1.1 + `https://w3id.org/edo/trafos/roundtrip-crate/1.0`), `data/inputs/` (hashed inputs), `data/spec/` (mapping spec(s) as run), `data/outputs/` (produced document(s) per engine), `data/evidence/` (verification results: checks, parity/diff), `provenance/recipe.json` (engines, parameters, tool versions, command).
- **Self-sufficiency rule:** re-execution depends only on crate contents, never repo state; a crate copied or moved anywhere must be verifiable. Failures are loud and actionable (missing input, hash mismatch, engine unavailable).
- **Verifier verdicts:** loud `REPRODUCIBLE` with a diff report, or loud `NOT REPRODUCIBLE` with the actionable reason/diff.
- **Consumption:** crate browser lists crates with verdict status, evidence pane shows recorded verification results, guided action re-runs the recorded round trip.

## Current state (verified 2026-12-19, code)

### CF2-014's original implementation is historical, not current
- [[CF2-014-round-trip-RO-Crate]] still says T01/T02 were done in `components/socket-rdmo/rdmo-questionary-tui/` (`roundtrip_crate.py`, `transformation_run.py`, `transformation_eval.py`, CLI `roundtrip-crate`/`crate-verify`, TUI `CrateBrowserScreen`).
- **Verified current tree:** that subsystem was **retired** in nested repo `components/socket-rdmo` commit `98c366a` (“rdmo-steward rename, ubiquitous-language commands, remove retired bespoke answers-to-maDMP subsystem”). `rdmo-questionary-tui` no longer exists; `components/socket-rdmo/rdmo-steward/src/rdmo_steward` has **no** round-trip module (`__init__, cli, creation, doi_plan, dropin, exporters, feasibility, mapping_inspector, model_tui, orm_ops, pattern_catalogue, pattern_interview, preview, rdmo_attributes_to_linkml, rdmo_bridge, seed, socket_wiring, transform_registry, transform_scaffold, transformation_preview, tui, variants`).
- **Still present in EDO domain:** `core/src/regimo_core/domain.py` has `VerifyProvenance`, `Transformation.record_roundtrip` / `record_reexecution` (round-trip provenance model hooks). Pigeon must surface/align with these semantics, not invent a conflicting model.
- Therefore PIGEON-010 **realises the CF2-014 definition against the current stack**; no existing Pigeon crate writer/verifier/browser exists yet.

### Current authoritative transformation stack Pigeon can call
- **Single shared runner:** `core/src/regimo_core/socket.py` — `run_transformation(spec_ref, source, *, source_type=None, target_type=None, class_derivation=None, method=None, roots=None)` dispatches on the descriptor kind:
  - `linkml-map` → `run_map(...)` (declarative `map.linkml-map.yaml`);
  - `java-class` → `run_java_class(...)` (descriptor `map.java-class.yaml`, `plan.yaml`, Maven fat jar built on demand, JSON stdin/stdout CLI).
  - Failures raise `MapRunError` (and Java-class failures are loud typed errors).
- **Discovery:** `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transform_registry.py` (`discover(roots)`, `VALID_KINDS = ("linkml-map", "java-class")`, `EDO_TRANSFORMATIONS_ROOTS`).
- **Pigeon bridge pattern (existing):** `infrastructure/pigeon/src/main/resources/transformations/bridge_common.py` + one operation script (`registry_bridge.py`, `detail_bridge.py`, `verify_bridge.py`, `ways_demo_bridge.py`), concatenated and run with `python -c`; always one JSON object, `{"ok": false, "error": {"kind": "not_found"|"unavailable"|"invalid"|"failed", "message": "..."}}`. Loaded/launched by `infrastructure/transformations/TransformationBridgeSupport.java`.
- **Existing demo operation (`ways_demo_bridge.py`):** `ways <key>` and `demo <key> --way W --fixture PATH [--class-derivation C] [--fixture-root R ...]`; the demo runs one fixture through `regimo_core.socket.run_transformation` and returns `{key, way, fixture_path, output, duration_ms, verdict, error, timestamp}`. It is **dry-run only** (no HTTP fetch, no bus emit, no publish, no state mutation).
- **Important constraint — bespoke:** the `bespoke` way has **no mapping-only entry point through the shared runner**; `ways_demo_bridge.py` reports `verdict: "unavailable"` with resolver provenance and socket A/B tests as the loud reason. Pigeon never invents a second executor and never imports socket resolvers. Round-trip crates therefore execute the declarative ways available through `run_transformation` (`linkml-map`, `java-class`); `bespoke` is recorded as an explicit unavailable way with references unless a shared bespoke entry point is added by EDO later.
- **Existing transformation slice in Pigeon (PIGEON-006 T01–T06, delivered in working tree):** domain/ports/use cases/adapters for registry, detail, verification, ways/demo; REST `/api/v1/transformations*`; desktop `TransformationAdminPanelModel/View/Dialog`, `TransformationBackgroundRunner`, toolbar **Transformations**; `TransformationStepStateProvider` for steps 06/07.
- **Config:** `infrastructure/AppConfig.java` `AppConfig.Transformations`: `pythonCommand`, `edoRepoRoot` (default `../..`), `roots`, `timeoutSeconds`, `verifyTimeoutSeconds`, `mavenCommand`, `mavenTimeoutSeconds`, `fixtureRoots` (default `testing`), `fixtureFolder`, `demoTimeoutSeconds`; env `PIGEON_TRANSFORMATIONS_*`. No crate-home / round-trip config yet.

### Crate home and existing crates (browser must tolerate all)
- `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md` is the profile of record (contents table above; self-sufficiency rule; folder naming).
- Existing folders under `09_ROCrates/`:
  - `20261204-120717-answers__to__madmp/` — **historical** CF2-014 crate (transformation retired; profile reference only). `provenance/recipe.json` shape verified: `profile`, `created_utc`, `transformation{key,source,target}`, `engines{way:{spec_file,params}}`, `manifest[{name,path,sha256}]`, `tool_versions{...}`, `command`; `ro-crate-metadata.json` is RO-Crate 1.1 context with descriptor `uploads` root `Dataset` and data/evidence entities.
  - `05_P05_S05_internal-format-json-schema-crate/` (+ `.zip`) — historical provenance crate.
  - `cf2-006-weatherstation.crate/` — CF2-006 example crate (RO-Crate 1.1 from linked DMP+SMS).
- **Consequence:** the Pigeon crate browser/catalogue must list all crates under the home, mark non-round-trip crates as **not applicable / skipped with reason**, and keep broken round-trip crates visible with a loud `ERROR` row — never crash the listing.
- **Profile discrepancy to resolve/validate:** older docs mention `edo-roundtrip-crate/1.0`; the profile of record uses `https://w3id.org/edo/trafos/roundtrip-crate/1.0`. PIGEON-010 follows the README URL; metadata conformance can be probed via `schema/crating/README.md` (`ro-crate-java`) without changing the profile silently.

### Existing Pigeon crate handling is NOT the round-trip crate
- `RoCrateMapper`, `RoCrateValidator`, `RoCrateSerializer` in `application/usecases/` serve the project crate editing path (step 10), backed by the projects API. PIGEON-010 must not overload these for round-trip crates; new round-trip types/ports/bridges are separate (avoid semantic mixing, keep [[PIGEON-007-steward-workflow-first-slice]] step 09 scope distinct).

## Scope
1. **Round-trip emission (writer).** From one explicit transformation key + fixture + selected executable way(s), run the authoritative `regimo_core.socket.run_transformation` from a Pigeon Python bridge, capture per-way outputs/params/tool versions, produce generic canonical JSON equality/diff evidence, and emit a self-sufficient crate under the configured crate home following the profile of record (timestamp folder, `ro-crate-metadata.json`, hashed `data/inputs/`, self-contained `data/spec/`, `data/outputs/`, `data/evidence/`, `provenance/recipe.json`).
   - No transformation semantics in Pigeon: delegate all mapping/building to the shared runner; Pigeon only orchestrates, hashes, normalises/diffs JSON and records evidence.
   - Crate emission is explicit/dry-run safe: no HTTP fetch, no bus emit, no publish, no registry/EDO state mutation. Never overwrite an existing crate folder (loud actionable failure on collision).
   - `bespoke` is reported as unavailable with references (same rule as the existing demo), not executed by importing resolvers.
2. **Crate reader + re-execution verifier.** Validate crate profile structure and manifest (`sha256` of every recorded input/spec/output/evidence file), read `provenance/recipe.json`, re-execute the recorded engine(s)/parameters **from crate-local inputs and spec only** (`roots` pointed at the crate's spec snapshot, crate-local fixture), compare fresh outputs with recorded outputs using the shared canonical diff, and emit a loud verdict (`REPRODUCIBLE` with diff report or `NOT REPRODUCIBLE` with actionable reason/diff). Must work on a crate copied/moved anywhere; missing profile file, missing manifest entry, hash mismatch, unsupported engine or unavailable tooling must be loud typed errors/failures.
3. **Catalogue and evidence view.** List crates under the crate home with folder name, transformation key, created time, recorded/latest verdict and loud error/problem for broken crates; read detail/provenance (recipe engines, params, tool versions, command, manifest, evidence files, diff reports); non-round-trip crates remain visible as not applicable with a reason.
4. **Pigeon application and surfaces.** Domain types, ports, thin use cases, Python bridge ops and adapters (same pattern as PIGEON-006); REST surface under `/api/v1` (e.g. `GET /api/v1/roundtrip-crates`, `GET /api/v1/roundtrip-crates/{crateId}`, `POST /api/v1/roundtrip-crates/{crateId}/verify`, `POST /api/v1/roundtrip-crates/emit` or equivalent — exact routes fixed in T01) reusing the existing auth/CORS/problem-detail baseline; desktop panel/dialog (or a tab in the transformation cockpit) for list/detail/evidence/verify/emit with all long-running work off the JavaFX Application Thread via the existing background-runner pattern.
5. **Degradation and independence.** Pigeon remains an out-of-band operator and starts without Python, the EDO checkout, Maven or any EDO part; missing tooling yields explicit unavailable states/reasons and other Pigeon features keep working. Emitting/verify failures are loud and actionable.
6. **Auto-emission (stretch, opt-in).** Optionally emit a crate automatically from a Pigeon transformation demo/round-trip action when configured, and commit one example round-trip crate under `09_ROCrates/` demonstrating the loop end to end.
7. **Docs and tests.** Config env vars, endpoints, bridge scripts, verdict semantics and degradation behaviour in `infrastructure/pigeon/README.md`, `.env.example` and `docs/openapi.yaml`; tests including a moved crate, a tampered output (`NOT REPRODUCIBLE`), a broken/missing manifest (loud), non-round-trip crates in the catalogue, and REST/desktop contract tests.

## Task decomposition (parallel friendly)

T01 is the **serial foundation** (domain/ports/use cases/config/shared Python primitives/bridge contract). Once T01 lands, **T02–T06 are independent and can run in parallel** by separate agents on disjoint files, each validating its own bridge/use-case/UI surface against the T01 contract. T07 integrates docs/degradation/e2e after the implementation tasks; T08 (stretch) follows T02/T04/T05/T06.

| Task | Deliverable (disjoint write scope) | Depends on | Wave |
|---|---|---|---|
| [[PIGEON-010-T01-roundtrip-crate-contract-foundation]] | Domain types, ports, use cases, config keys, shared Python round-trip primitives and bridge protocol contract; unit tests with fake ports. | — | 0 (serial) |
| [[PIGEON-010-T02-roundtrip-crate-emitter]] | `roundtrip_emit_bridge.py` + emitter adapter + tests: execute round trip through `run_transformation`, canonical diff evidence, emit crate. | T01 | 1 (parallel) |
| [[PIGEON-010-T03-roundtrip-crate-verifier]] | `roundtrip_verify_bridge.py` + verifier adapter + tests: profile/manifest validation, re-execution from crate-local inputs/spec, verdict + diff. | T01 | 1 (parallel) |
| [[PIGEON-010-T04-roundtrip-crate-catalogue-adapter]] | `roundtrip_catalogue_bridge.py` + catalogue adapter + tests: list/detail under crate home, broken/non-round-trip handling. | T01 | 1 (parallel) |
| [[PIGEON-010-T05-roundtrip-crate-rest-api]] | REST controllers/DTOs/tests under `/api/v1/roundtrip-crates` over T01 use cases, auth/CORS/problem mapping. | T01 | 1 (parallel) |
| [[PIGEON-010-T06-roundtrip-crate-desktop-ui]] | Desktop panel model/view/dialog/FXML wiring, evidence pane, verify/emit actions off the FX thread + tests. | T01 | 1 (parallel) |
| [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]] | README/openapi/.env docs, degradation guarantees, end-to-end tests and integration verification. | T02–T06 | 2 |
| [[PIGEON-010-T08-roundtrip-crate-auto-emission-example]] | Opt-in auto-emission from demo/round-trip action + committed example round-trip crate. | T02, T04, T05, T06 | 2–3 (stretch) |

Cross-validation rule (agent workflow): parallel agents validate each other's work against the T01 contract before T07 integration; T07 is the final gate that runs the full Pigeon suite and the end-to-end crate flow.

## Done Means…
- A round trip of a currently executable transformation (e.g. `doi__to__regimo`, `ror__to__regimo`, `orcid__to__regimo`, `pidinst__to__regimo`, `sms__to__regimo`, `madmp__to__regimo`) produces a self-sufficient crate under `09_ROCrates/` meeting the profile of record, with loud errors on every failure.
- A crate copied to a temporary directory outside the repo verifies with the recorded engines/parameters from crate-local contents: fresh outputs match recorded (normalised) and the verdict is loud `REPRODUCIBLE` with diff report; tampering with an output/input produces loud `NOT REPRODUCIBLE` (or loud hash/validation failure) with the reason.
- Pigeon's REST and desktop surfaces list crates (including broken and non-round-trip crates with explicit states), show evidence/provenance, and trigger verify/emit off the UI thread; Pigeon still starts and works when tooling is absent.
- Tests green across new and existing suites; docs/config/OpenAPI updated.
- `bespoke` is shown as explicitly unavailable with references, never silently skipped or executed through a second executor.

## Notes / Decisions
- **Decision (2026-12-19):** PIGEON-010 realises [[CF2-014-round-trip-RO-Crate]] against the current stack because CF2-014's original `rdmo-questionary-tui` implementation was retired in `components/socket-rdmo` commit `98c366a`; the old crate remains as profile reference only.
- **Decision (2026-12-19):** Pigeon is an out-of-band operator ([[Pigeon Context Map]] §9 decision 2): emit/verify are dry-run, never fetch HTTP, never emit on the bus, never publish and never mutate EDO or registry state.
- **Decision (2026-12-19):** facade first / no duplicated semantics: Pigeon calls `regimo_core.socket.run_transformation` through its Python bridge; canonical JSON normalisation/diff is generic evidence, not transformation logic; Pigeon never imports socket resolvers.
- **Decision (2026-12-19):** `bespoke` has no mapping-only entry point through the shared runner; round-trip crates record it as unavailable with provenance references (same behaviour as `ways_demo_bridge.py`). If EDO later adds a shared bespoke mapping entry point, only the bridge catalogue needs extending.
- **Decision (2026-12-19):** crate profile of record is `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`; use `https://w3id.org/edo/trafos/roundtrip-crate/1.0` in metadata; `provenance/recipe.json` record includes everything needed to re-execute from the crate alone (including crate-local relative spec/input paths and a `request` section with the original fixture reference/key/ways/class-derivation). Existing non-round-trip crates stay untouched and are shown as not applicable.
- **Decision (2026-12-19):** `RoCrateMapper`/`RoCrateValidator`/`RoCrateSerializer` keep serving project editing (step 10); round-trip crates use separate types/ports/adapters.
- **Decision (2026-12-19):** all long-running emit/verify work runs off the JavaFX Application Thread via the existing background-runner pattern; desktop shares the same use cases as REST (no HTTP call from desktop, decision 13 baseline).

## Traceability
- [[CF2-014-round-trip-RO-Crate]] · [[FEAT-018-roundtrip-ro-crate]] · `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`
- [[Pigeon Context Map]] §7 Phase 3, §9 decisions 2, 10, 13 · [[Steward-Workflow-and-Pigeon]] step 09 · [[Transformations-and-Pigeon]] §1–§4 · [[Pigeon-EDO-Dependencies]] §2 step 09.
- Related cards: [[PIGEON-006-steward-workflow-model]], [[PIGEON-006-T04-three-transformation-ways-demo]], [[PIGEON-006-T06-transformation-desktop-cockpit]], [[PIGEON-007-steward-workflow-first-slice]], [[CF2-006-RO-Crate]], [[REF-011-socket-resolver-linkml-maps]], [[REF-012-procedural-transformation-java-codegen]].
- Code: `core/src/regimo_core/socket.py` (`run_transformation`, `run_map`, `run_java_class`, `MapRunError`), `core/src/regimo_core/domain.py` (`VerifyProvenance`, `Transformation.record_roundtrip`/`record_reexecution`), `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transform_registry.py`, `infrastructure/pigeon/src/main/resources/transformations/{bridge_common.py,ways_demo_bridge.py}`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/transformations/TransformationBridgeSupport.java`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/AppConfig.java` (`Transformations`), `infrastructure/pigeon/src/main/java/edu/kit/iai/application/usecases/` (`RoCrateMapper`, `RoCrateValidator`, `RoCrateSerializer` — step 10 only).
