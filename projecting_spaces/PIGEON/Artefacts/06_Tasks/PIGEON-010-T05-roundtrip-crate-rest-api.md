---
id: "PIGEON-010-T05 — Round-trip crate REST API: list, detail, verify and emit endpoints over shared use cases"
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
  - rest
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]]. Runs in parallel with T02/T03/T04/T06 after T01; write scope is REST controllers/DTOs/tests and OpenAPI fragment only.

# [[PIGEON-010-T05-roundtrip-crate-rest-api]] — Round-trip crate REST API

## Business Context
> **As a** client of Pigeon's headless REST backend (steward UI, script, future socket-ux integration)
> **I want** `/api/v1/roundtrip-crates` endpoints to list/detail crates, verify a crate and emit a new round-trip crate
> **So that** the same round-trip capabilities used by Pigeon's desktop shell are available to every API client with the established auth, CORS and loud problem-detail baseline.

## Current state (verified 2026-12-19, code)
- REST baseline (decision 13 in [[Pigeon Context Map]] §9): `/api/v1`, bearer token `PIGEON_API_TOKEN` (health exempt) enforced by `presentation/rest/ApiAuthFilter`, CORS by `ApiWebConfiguration`, RFC 9457 problem details by `ApiExceptionHandler`/`ApiProblems`; controllers only translate HTTP ↔ use cases.
- Existing transformation controllers: `TransformationApiController`, `TransformationDetailApiController`, `TransformationVerificationApiController`, `TransformationWaysDemoApiController` (e.g. `GET /api/v1/transformations`, `/{key}/ways`, `POST /{key}/demo`). Pigeon baseline port `8091`; `docs/openapi.yaml` exists.
- No round-trip crate endpoints yet. T01 defines `ListRoundTripCratesUseCase`, `GetRoundTripCrateDetailUseCase`, `EmitRoundTripCrateUseCase`, `VerifyRoundTripCrateUseCase`, domain types and typed exceptions (`RoundTripCrateNotFoundException`, `RoundTripCrateUnavailableException`, `RoundTripCrateActionException`, base).
- Pigeon is out-of-band: REST handlers must not fetch HTTP or mutate EDO state; verify/emit invoke authoritative tooling through ports.

## Scope
1. **Controllers** under `presentation/rest/` following existing patterns:
   - `RoundTripCrateApiController`:
     - `GET /api/v1/roundtrip-crates` → `RoundTripCrateCatalogue` (available flag/detail, crate summaries incl. broken/non-round-trip states).
     - `GET /api/v1/roundtrip-crates/{crateId}` → `RoundTripCrateDetail`.
     - `POST /api/v1/roundtrip-crates/{crateId}/verify` → `RoundTripVerification` (runs T03 verifier use case; deterministic response; timeout honoured).
     - `POST /api/v1/roundtrip-crates/emit` → `RoundTripEmitResult` (body `RoundTripEmitRequest`: key, fixture, ways, class derivation; validate malformed body as 400 before starting tooling).
   - Adjust exact route naming if T01 fixed different names; match T01 use case signatures exactly.
2. **HTTP/problem mapping:** extend `ApiExceptionHandler`/`ApiProblems` only as needed (additive) so:
   - missing crate → 404; unavailable tooling → 503; invalid input or failed action → 502/400 consistently with existing transformation controllers (follow their existing mapping precedent); malformed body → 400.
   - Round-trip verification with verdict `NOT_REPRODUCIBLE` or emit with a failed way is a normal domain result → HTTP 200 with loud verdict/error (mirror existing `unavailable`/`failed` demo precedent); unavailable catalogue is 200 with `available:false` + reason if consistent with transformation registry; document choice.
   - Auth/CORS inherited from baseline; no bypass.
3. **DTO/serialization:** use domain types directly if existing controllers do; avoid leaking file contents; cap large fields if needed. Ensure deterministic JSON field names.
4. **Contract tests** (MockMvc/WebMvcTest or equivalent pattern used by existing REST tests) with stubbed use cases/ports:
   - list returns catalogue incl. unavailable reason; detail returns payload; verify returns `REPRODUCIBLE` and `NOT_REPRODUCIBLE`; emit returns result;
   - 404/503/400/502 mappings; auth enforced (401 without token when baseline requires it; match existing test convention); no HTTP call back into itself or EDO.
   - Keep existing REST tests green.
5. **OpenAPI fragment:** add round-trip endpoints/schemas to `docs/openapi.yaml` (or note that T07 finalises docs if `docs/openapi.yaml` is owned by T07 — coordinate; avoid overlapping edit: if T07 owns final OpenAPI, T05 appends its routes and T07 reviews).

## Acceptance Criteria
- [x] Endpoints `/api/v1/roundtrip-crates` (list/detail/verify/emit) implemented over T01 use cases, matching T01 signatures and existing controller style.
- [x] Typed failures mapped to consistent problem details; domain verdicts returned loudly with HTTP 200 per documented precedent; validation happens before starting tooling.
- [x] Auth/CORS baseline respected; desktop does not need HTTP; no self-HTTP or EDO mutation.
- [x] Contract tests cover happy, verdict and error mappings and auth; existing suite green.
- [x] Parallel contract maintained: no edits to T01 types/ports/shared primitives beyond additive helpers agreed with T01 owner; no edits to emitter/verifier/catalogue/desktop files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Depends on:** [[PIGEON-010-T01-roundtrip-crate-contract-foundation]]; integration with real adapters from [[PIGEON-010-T02-roundtrip-crate-emitter]], [[PIGEON-010-T03-roundtrip-crate-verifier]], [[PIGEON-010-T04-roundtrip-crate-catalogue-adapter]] verified in [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]].
- **Feeds:** T07 docs/e2e, T08 auto-emission API surface.

## Technical Context & Resources
- **Write scope:** new `presentation/rest/RoundTripCrateApiController.java` (+ DTOs if needed), additive changes to `ApiExceptionHandler`/`ApiProblems`/`ApiWebConfiguration` only if required, REST tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`, OpenAPI round-trip section.
- **References:** `TransformationApiController`, `TransformationDetailApiController`, `TransformationVerificationApiController`, `TransformationWaysDemoApiController`, `ApiAuthFilter`, `ApiExceptionHandler`, `ApiProblems`, existing REST contract tests, `infrastructure/pigeon/README.md` REST sections, `docs/openapi.yaml`, [[Pigeon Context Map]] §9 decision 13.
- **Validation partner:** T06 desktop uses same use cases; T05 agent should validate use case method signatures against T01 code and coordinate OpenAPI ownership with T07.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-010-round-trip-ro-crate]].
- *2026-12-19:* Implemented `RoundTripCrateApiController` (four routes over the T01 use cases), extended `ApiProblems`/`ApiExceptionHandler` (additive), added `RoundTripCrateApiIntegrationTest` (20 MockMvc contract tests) and appended the round-trip section to `docs/openapi.yaml` (for T07 review).
  - **Routes (write scope):** `RoundTripCrateApiController` at `/api/v1/roundtrip-crates`:
    - `GET ""` → `ListRoundTripCratesUseCase.execute()` → `RoundTripCrateCatalogue`
    - `GET "/{crateId}"` → `GetRoundTripCrateDetailUseCase.execute(crateId)` → `RoundTripCrateDetail`
    - `POST "/{crateId}/verify"` → `VerifyRoundTripCrateUseCase.execute(crateId)` → `RoundTripVerification`
    - `POST "/emit"` (JSON body) → `EmitRoundTripCrateUseCase.execute(request)` → `RoundTripEmitResult`
  - **Domain verdicts are HTTP 200:** mirroring the transformation registry/verification/demo precedent, a degraded catalogue (`available:false` + `detail`), a `NOT_REPRODUCIBLE` verification (checks, loud `reason`, `diffEntries`) and a failed/unavailable emit (loud `error`, no partial crate) are successful responses. `NOT_COMPARABLE` parity and failed checks are represented inside the 200 payload.
  - **Error mapping (problem details, additive):** new type URIs in `ApiProblems`: `roundtrip-crate-not-found` (404, with `crate` property = crate id or transformation key), `roundtrip-crate-unavailable` (503), `roundtrip-crate-action-failed` (502), `roundtrip-crate-error` (502). Handlers in `ApiExceptionHandler` are ordered so the specific subclasses win over the base `RoundTripCrateException` handler.
  - **Validation before tooling:** body deserialisation binds `RoundTripEmitRequest` via its constructor; missing/blank `transformationKey` or `fixturePath` (and malformed/empty JSON) fail in the constructor/Jackson before any port is called and map to 400 `malformed-request`. A test asserts `verify(emitPort, never()).emit(any())` across all malformed bodies.
  - **Auth/CORS:** inherited unchanged from `ApiAuthFilter`/`ApiWebConfiguration`; each route rejects a missing token with 401 and the tests assert no port interaction. Controller returns domain types directly (no file contents, no HTTP fetch, no EDO mutation).
  - **Validation:** `RoundTripCrateApiIntegrationTest` (20 tests) covers auth on all 4 routes, available catalogue (valid/broken/non-round-trip summaries), explicit unavailable catalogue, full detail view (engines/params/manifest/recorded verification), `REPRODUCIBLE` and `NOT_REPRODUCIBLE` verdicts with diffs, emit passed/failed/unavailable, 404/503/502 (action) /502 (base) mappings, and 400 malformed/incomplete bodies with no tooling call. Targeted class 20/20; full Pigeon suite green — `mvn -o -q test` → 807 tests, 0 failures, 0 errors, 0 skipped. No edits outside T05 write scope.
  - **OpenAPI:** appended `roundtrip-crates` tag, 4 paths, `CrateId` parameter, 4 problem responses, 11 schemas and 4 error-table rows; YAML parses and references resolve. Left for T07 to review/finalise docs.
