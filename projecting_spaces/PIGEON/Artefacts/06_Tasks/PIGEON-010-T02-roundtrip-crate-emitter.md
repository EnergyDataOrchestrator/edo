---
id: "PIGEON-010-T02 — Round-trip crate emitter: run round trip via shared runner and write self-sufficient crate"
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
  - emitter
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]]. Runs in parallel with T03–T06 after T01; write scope is the emitter bridge/adapter and its tests only.

# [[PIGEON-010-T02-roundtrip-crate-emitter]] — Round-trip crate emitter

## Business Context
> **As a** researcher / data steward
> **I want** an explicit round-trip action in Pigeon to run a transformation fixture through the authoritative shared runner and emit a self-sufficient RO-Crate with all inputs, spec, outputs, evidence and executable provenance
> **So that** the round trip is reproducible later from the crate alone and its evidence is trustworthy.

## Current state (verified 2026-12-19, code)
- No crate emission exists in `infrastructure/pigeon`; PIGEON-006 `ways_demo_bridge.py` runs one fixture through `regimo_core.socket.run_transformation` for a single declarative way and returns `{key, way, fixture_path, output, duration_ms, verdict, error, timestamp}` (dry-run only). The `bespoke` way reports `unavailable` with resolver provenance.
- `TransformationBridgeSupport.loadCombinedScript` concatenates `bridge_common.py` + op script; T01 adds `roundtrip_common.py` support and the contract types/ports/use cases (`RoundTripEmitRequest`, `RoundTripEmitResult`, `RoundTripCrateEmitterPort`, `RoundTripCrateEmitterAdapter` naming per T01).
- Profile of record: `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`; historical recipe shape in `09_ROCrates/20261204-120717-answers__to__madmp/provenance/recipe.json`.
- Default crate home config (T01): `PIGEON_TRANSFORMATIONS_ROUNDTRIP_CRATE_HOME`, default `<edoRepoRoot>/projecting_spaces/EDO/Artefacts/09_ROCrates`.
- Fixtures under `testing/probes/**` (e.g. `testing/probes/doi/datacite-10.5445-ir-1000162908.json`, `testing/probes/pidinst/charlie.json`, `testing/probes/sockets/orcid/orcid-record-ringgold.json`, `testing/probes/sms/**`, `testing/probes/madmp/**`); allowed fixture roots default `testing` via `fixtureRoots`.

## Scope
1. **Python bridge op script** `infrastructure/pigeon/src/main/resources/transformations/roundtrip_emit_bridge.py` (concatenated with `bridge_common.py` + `roundtrip_common.py` from T01):
   - `emit <key> --fixture PATH [--way W ...] [--class-derivation C] [--fixture-root R ...] [--crate-home DIR]`.
   - Validate request like `ways_demo_bridge.py`: fixture exists, inside allowed fixture roots, valid JSON; unknown key loud `_NotFound`; unknown way `_Invalid`; `class-derivation` only for `linkml-map`; selected way must be declared for the key.
   - Determine executable ways from discovery (`rdmo_steward.transform_registry.discover`) and requested ways; `bespoke` is reported unavailable with references (never imported/executed); at least one executable way must be selected or the result is a loud failure.
   - Run each selected way through `regimo_core.socket.run_transformation(spec_ref=key, source=fixture_obj, method=way, roots=resolved_roots, ...)`; capture output, duration and loud error per way.
   - Emit crate under crate home with UTC timestamp folder `YYYYMMDD-HHMMSS-<source-stem>__to__<target-stem>` (source/target from transformation key split on `__to__`; no overwrite — loud actionable collision failure).
   - Crate contents per profile of record:
     - `ro-crate-metadata.json` — RO-Crate 1.1 context + descriptor `CreativeWork` (conformsTo RO-Crate 1.1 + `https://w3id.org/edo/trafos/roundtrip-crate/1.0`) + root `Dataset` (`@id ./`, name, description, datePublished, license) + Dataset/File entities for every data and provenance file (relative `@id`, `encodingFormat`, `contentSize`, `hasPart` containers; no dangling `@id`; validate graph references internally).
     - `data/inputs/` — the fixture/seed input JSON (hashed).
     - `data/spec/` — **self-contained as-run snapshot**: for `linkml-map` copy the transformation folder's canonical map (`map.linkml-map.yaml`) + referenced source/target schemas/imports needed by `run_map` (resolve relative paths/imports so running with `roots=[<crate>/data/spec]` resolves from crate only); for `java-class` copy the descriptor (`map.java-class.yaml`), `plan.yaml`, template, generated Java sources + Maven project (pom) needed to rebuild/run from crate only (decide whether to include jar vs build; document in recipe and verify with T03). Include a manifest of every copied spec file with sha256.
     - `data/outputs/` — produced document per way (e.g. `linkml-map.json`, `java-class.json`), canonical pretty JSON.
     - `data/evidence/` — structural/checks and parity/diff results (at minimum a canonical parity/diff JSON across ways and a structural/self-check JSON; same canonical diff helper from T01).
     - `provenance/recipe.json` — profile URL, `created_utc`, `transformation{key,source,target}`, `request{fixture (relative to crate inputs), ways, class_derivation, fixture_root info}`, `engines{<way>:{spec_file, params, command?, tool_versions}}`, `manifest[{name, path, sha256}]` covering inputs/spec/outputs/evidence, `tool_versions` (python, linkml-map if resolvable, java/maven as applicable), `command` describing the emit invocation.
     - Recipe must be sufficient for T03 to re-execute from crate-local forms and inputs only; record the transformation key and crate-local spec entry point.
   - Return JSON result matching T01's `RoundTripEmitResult` shape; failures loud (`failed`/`invalid`/`unavailable`), no partial crate left behind on failure (write to temp dir and move atomically or clean up; never leave a half-built named crate that collides later).
2. **Java adapter** implementing `RoundTripCrateEmitterPort` (e.g. `PythonBridgeRoundTripCrateEmitterAdapter` under `infrastructure/transformations/`), using `TransformationBridgeSupport` to load/run the bridge, map JSON → `RoundTripEmitResult`, map error kinds → typed exceptions, honour configured timeouts/crate home/fixture roots, and degrade to `RoundTripCrateUnavailableException` when Python/fields are missing.
3. **Tests:**
   - Bridge/adapter tests for at least one `linkml-map` transformation (e.g. `doi__to__regimo` with `testing/probes/doi/datacite-10.5445-ir-1000162908.json`) and one `java-class` transformation (`orcid__to__regimo`? check fixture availability; Maven build may be slow — use a small existing fixture or mock build if needed) producing a crate in a temp crate home; assert profile files, manifest hashes, metadata graph references, recipe content, naming convention.
   - Loud failure tests: unknown key, missing fixture, fixture outside allowed roots, invalid way/class derivation, non-existent crate home (or unwritable), collision with existing folder, unavailable Python/tooling.
   - `bespoke` request shows unavailable way with references and is not executed.
   - Keep existing tests green.

## Acceptance Criteria
- [x] `roundtrip_emit_bridge.py` emits a profile-conformant crate for an executable transformation and selected ways, with hashed inputs/spec/outputs/evidence and executable recipe; no half-built crate on failure.
- [x] Emitted crate is self-sufficient: T03 can verify it from a copied location using only crate-local data/spec/inputs (validated together with T03).
- [x] `bespoke` is reported unavailable with references; Pigeon never imports socket resolvers.
- [x] Adapter maps all bridge error kinds to typed exceptions and honours config/timeouts/degradation.
- [x] Tests cover happy paths and loud failure modes; full Pigeon suite green.
- [x] Parallel contract maintained: no edits to T01 types/ports/shared primitives beyond additive helpers agreed with T01 owner; no edits to verifier/catalogue/REST/UI files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Depends on:** [[PIGEON-010-T01-roundtrip-crate-contract-foundation]]
- **Feeds:** [[PIGEON-010-T03-roundtrip-crate-verifier]], [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]], [[PIGEON-010-T08-roundtrip-crate-auto-emission-example]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/resources/transformations/roundtrip_emit_bridge.py`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/transformations/PythonBridgeRoundTripCrateEmitterAdapter.java`, emitter tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** `ways_demo_bridge.py`, `bridge_common.py`, T01 `roundtrip_common.py`, `TransformationBridgeSupport`, `regimo_core.socket.run_transformation`, `rdmo_steward.transform_registry.discover`, `09_ROCrates/README.md`, historical crate `20261204-120717-answers__to__madmp/` (`provenance/recipe.json`, `ro-crate-metadata.json`).
- **Validation partner:** T03 verifier agent should verify a T02-produced crate (including moved copy); T02 agent should validate T03's verifier expectations against the recipe/spec snapshot.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-010-round-trip-ro-crate]].
- *2026-12-19 — implemented:* `src/main/resources/transformations/roundtrip_emit_bridge.py` (`emit <key> --fixture ... --crate-home ...`), `infrastructure/transformations/PythonBridgeRoundTripCrateEmitterAdapter.java`, `PythonBridgeRoundTripCrateEmitterAdapterTest` (25 offline tests) and `RoundTripEmitBridgePythonIntegrationTest` (6 real-bridge tests).
  - Bridge writes atomically via temp dir + move; crate layout `data/inputs`, `data/spec/schema/...` (canonical map + referenced schemas for linkml-map; descriptor, plan, template, pom, sources + built jar for java-class), `data/outputs/<way>.json`, `data/evidence/{parity,structural}.json`, `provenance/recipe.json`, `ro-crate-metadata.json` with a validated, dangling-free graph and manifest covering every file under `data/`.
  - Real runs validated: `doi__to__regimo` (linkml-map, `NOT_COMPARABLE` parity) and `orcid__to__regimo` (java-class, jar snapshot without `original-*.jar`). Bespoke-only request reports `unavailable` without touching socket resolvers.
  - Adapter error mapping covered: not_found, unavailable, invalid, failed, timeout, non-zero exit, blank stdout, malformed payload, null request.
  - Verification: emitter unit 25/25, integration 6/6, full Pigeon suite 643 tests green after unblocking PIGEON-012-T02 `NovaCrateEmbedPort` wiring.
