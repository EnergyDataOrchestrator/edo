---
id: "PIGEON-006-T04 — Three transformation ways and fixture demo"
type: task
priority: medium
assignee: "@me"
status: done
story: "[[PIGEON-006-steward-workflow-model]]"
feature: "[[FEAT-015-transformation-registry]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/006
  - transformation
  - demo
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete the mid-way
> transformation slice towards [[PIGEON-006-steward-workflow-model]].

# [[PIGEON-006-T04-three-transformation-ways-demo]] — Three transformation ways and fixture demo

## Business Context
> **As a** data steward / Pigeon maintainer
> **I want** Pigeon to show which of EDO's three transformation ways (bespoke,
> linkml-map, java-class) exist for a transformation key, and to run one explicitly
> selected fixture through the authoritative shared runner
> **So that** I can compare the ways and see a concrete mapping result — with the
> authoritative tool producing the output — without Pigeon re-implementing any
> transformation logic or emitting anything onto the bus.

## Current state (verified 2026-12-19, code)
- **Three ways ([[Transformations-and-Pigeon]] §1.1):**
  - **bespoke** — interim Python rule tables inside socket resolvers
    (`components/socket-*/src/socket_*/resolver.py`: `DATACITE_MAPPING`,
    `ORCID_MAPPING`, `ROR_MAPPING`, `ROR_FUNDER_MAPPING`, `PIDINSTResolver.SERVICE_MAPPINGS`);
    **not** discovered by `transform_registry`; no registry entry; a selectable branch
    inside each resolver (`method="bespoke"`, the default).
  - **linkml-map** — `schema/transformations/<source>__to__<target>/map.linkml-map.yaml`,
    discovered with `kind: linkml-map`, executed by `regimo_core.socket.run_map` via
    `run_transformation`.
  - **java-class** — `schema/transformations/orcid__to__regimo/map.java-class.yaml` +
    `plan.yaml` + `template/` + `java/`, discovered with `kind: java-class`; executed by
    `regimo_core.socket.run_java_class` via `run_transformation`.
- **Authoritative run functions** (`core/src/regimo_core/socket.py`):
  `resolve_map_path(spec_ref, roots)`, `run_map(spec_ref, source, *, source_type,
  target_type, class_derivation, roots)`, `run_java_class(spec_ref, source, *, roots,
  build=True)`, `run_transformation(spec_ref, source, *, source_type, target_type,
  class_derivation, roots)` which dispatches on the declared `kind`; failures are loud
  `MapRunError` / `JavaClassRunError`. `run_java_class` builds the fat jar through Maven
  when missing or stale (slow).
- **Socket wiring caveat:** `EmitMap` / `IngestMap` declarations carry `spec_ref` and
  `impl_kind`; a **bespoke** declaration has `spec_ref=""` while the dataclass default
  `impl_kind` is `"linkml-map"`. Socket wiring sets both only when the declared branch
  is chosen, and the resolver method defaults are `doi_method="bespoke"`,
  `ror_method="bespoke"`, `orcid_method="bespoke"`, `pidinst_method="bespoke"`. So
  **key on `spec_ref` (and the chosen method), never on the default `impl_kind` alone.**
- **Pigeon:** T01/T02 provide the registry facade and detail; no ways listing or demo
  runner yet. `DefaultProcessRunner` / `ProcessResult` / `ProcessTimeoutException`
  and the `PythonBridgeExporterAdminAdapter` bridge pattern are the precedent for
  invoking Python tooling with bounded timeouts.

## Scope
1. **Extend the port** (`TransformationRegistryPort` or a companion demo port):
   `TransformationWays ways(String key)` and `TransformationDemoResult demonstrate(String
   key, TransformationDemoRequest request)`. Typed `TransformationNotFoundException` for
   an unknown key, `TransformationUnavailableException` for missing tooling,
   `TransformationActionException` for a failed demo.
2. **Domain records:**
   - `TransformationWays`: `key`, and per way (`bespoke`, `linkml-map`, `java-class`) an
     entry carrying `available` (boolean), `reason` (explicit when unavailable) and
     references (resolver source + rule-table symbol for bespoke; canonical map file for
     linkml-map; descriptor/plan for java-class).
   - `TransformationDemoRequest`: chosen `way`, `fixturePath` (explicit fixture), optional
     `classDerivation` (linkml-map, required when the map has several derivations).
   - `TransformationDemoResult`: `key`, `way`, `fixturePath`, `output` (the produced regimo
     mapping as returned by the runner), `durationMs`, `verdict`
     (`passed` | `failed` | `unavailable`), `error` (nullable, loud), `timestamp`.
3. **Bridge operations** on the bundled transformation bridge:
   - `ways <key>`: report the ways present for the key — bespoke from a **small read-only
     mapping** of key → resolver module/rule-table symbol (or from the resolver source
     reference when no stable mapping exists); linkml-map when the discovered spec has
     `kind: linkml-map`; java-class when the discovered spec has `kind: java-class`. A
     way's absence is reported with an explicit reason (e.g. "no bespoke branch for
     `sms__to__regimo`", "no `map.java-class.yaml`").
   - `demo <key> <way> <fixture> [class-derivation]`: read the fixture JSON, then call the
     **authoritative shared runner** — `regimo_core.socket.run_transformation` for the
     declared kinds (`linkml-map` → `run_map`, `java-class` → `run_java_class`). Never
     re-implement a transformation. For **bespoke**: do not invent a second executor — if
     a stable mapping-only library entry exists, invoke it; otherwise return `unavailable`
     with an explicit reason and the resolver rule-table/provenance reference plus the
     recorded A/B parity verdict (socket tests) as display-only evidence.
4. **Dry-run only.** The demo performs **no HTTP fetch, no bus emit, no publish, no
   notification**; it produces only the in-memory mapping result. The fixture path is
   validated against the configured allowed fixture roots; unknown way, missing fixture or
   missing `classDerivation` yield an explicit error. A demo result is evidence for the
   steward (fixture, way, output, timestamp); it is not a new transformation and never
   alters the registry or any EDO state.
5. **Execution policy.** `java-class` demo triggers the Maven jar build on demand (slow;
   bounded configurable timeout; **only on explicit action — never on list/detail**);
   `linkml-map` needs linkml-map in the repo venv; missing tooling is reported explicitly.
   `ways` never runs a build or a transformation.
6. **REST** (decision 13 baseline: auth, RFC 9457 problems, degraded explicit):
   `GET /api/v1/transformations/{key}/ways` and
   `POST /api/v1/transformations/{key}/demo` (body selects way, fixture, optional
   `classDerivation`).
7. **Use cases** `ListTransformationWaysUseCase`, `RunTransformationDemoUseCase`.
8. **Tests:** ways for a linkml-map key, a java-class key and a key with no declarative
   spec; demo fixture for a linkml-map key (pass), for a java-class key (pass via stub),
   unknown way / missing fixture / missing derivation errors, unavailable tooling
   (no Python / no linkml-map / no Maven) with explicit reason, bespoke `unavailable`
   with rule-table reference; REST contract tests. No real Maven/Python execution in unit
   tests (heavier checks tagged separately).

## Acceptance Criteria
- [x] `GET /api/v1/transformations/{key}/ways` reports, per key, which of the three ways
      exist with references and an explicit reason for any missing way; `impl_kind` is
      never inferred from its dataclass default alone (keyed on `spec_ref` / chosen
      method).
- [x] `POST /api/v1/transformations/{key}/demo` runs one explicit fixture through
      `regimo_core.socket.run_transformation` (→ `run_map` / `run_java_class`, with an
      explicit `class_derivation` where the map has several) and returns the produced
      output, way, duration, timestamp and loud error on failure.
- [x] The bespoke way is shown by its rule-table/provenance reference plus the recorded
      A/B parity verdict; Pigeon never invents a second bespoke executor and reports
      `unavailable` with a reason when no mapping-only entry exists.
- [x] The demo is dry-run only: no HTTP fetch, no bus emit, no publish/notification, no
      registry or EDO mutation; fixture paths are validated against allowed roots;
      unknown way / missing fixture / missing derivation are explicit errors.
- [x] A `java-class` demo's Maven build is on-demand, bounded by a configurable timeout
      and never triggered implicitly; missing tooling is explicit and Pigeon still starts.
- [x] Tests green; README endpoint and config list updated.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-006-steward-workflow-model]]
- **Feature / branch:** [[FEAT-015-transformation-registry]] (`feat/pigeon-transformations`)
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)
- **Slice plan:** [[Transformations-and-Pigeon]]

## Technical Context & Resources
- **Depends on:** [[PIGEON-006-T01-transformation-registry-facade]] (port, domain records,
  bridge plumbing, config).
- **Files / repos affected:** `infrastructure/pigeon/src/main/java/edu/kit/iai/application/ports/TransformationWaysDemoPort.java`,
  `…/domain/TransformationWays.java`, `TransformationWay.java`,
  `TransformationDemoRequest.java`, `TransformationDemoResult.java`,
  `…/application/usecases/ListTransformationWaysUseCase.java`,
  `RunTransformationDemoUseCase.java`,
  `…/infrastructure/transformations/PythonBridgeTransformationWaysDemoAdapter.java`,
  `infrastructure/pigeon/src/main/resources/transformations/ways_demo_bridge.py`,
  `…/infrastructure/AppConfig.java`,
  `…/presentation/rest/TransformationWaysDemoApiController.java`,
  `infrastructure/pigeon/README.md`.
- **References:** `core/src/regimo_core/socket.py` (`resolve_map_path`, `run_map`,
  `run_java_class`, `run_transformation`, `MapRunError`, `JavaClassRunError`,
  `EmitMap`/`IngestMap`, `Socket.declaration()`);
  `components/socket-{publication,publisher,founder,instrument}/src/socket_*/{resolver,socket_wiring}.py`;
  `schema/transformations/orcid__to__regimo/{map.java-class.yaml,plan.yaml}`;
  `schema/codegen/README.md`; [[REF-011-socket-resolver-linkml-maps]] Wave 2,
  [[REF-012-procedural-transformation-java-codegen]], [[REF-013-business-imperative-movement]];
  [[Transformations-and-Pigeon]] §4; [[Pigeon Context Map]] §9 decisions 4, 5, 13.

## Activity Log / Notes
- *2026-12-19:* Created as part of the mid-way transformation management slice towards
  [[PIGEON-006-steward-workflow-model]] ([[Transformations-and-Pigeon]]).
- *2026-12-19:* Implemented in `infrastructure/pigeon`: `TransformationWaysDemoPort`,
  `ListTransformationWaysUseCase`, `RunTransformationDemoUseCase`,
  `PythonBridgeTransformationWaysDemoAdapter` and `ways_demo_bridge.py`;
  exposed via `GET /api/v1/transformations/{key}/ways` and
  `POST /api/v1/transformations/{key}/demo`. Reports bespoke/linkml-map/java-class with
  explicit reasons; demos are dry-run only through `regimo_core.socket.run_transformation`
  with fixture roots restricted and failures returned as verdict `failed`.
- *2026-12-19:* Closed as **done**: full Pigeon suite green (`mvn -o -q test`: 527 tests,
  0 failures, 0 errors) including ways/demo adapter, use-case, REST and flow tests;
  acceptance criteria verified and checked.
