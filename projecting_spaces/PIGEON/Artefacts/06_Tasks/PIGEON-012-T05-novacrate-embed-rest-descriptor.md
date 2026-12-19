---
id: "PIGEON-012-T05 — NovaCrate embed descriptor REST API over the shared use case (auth/CORS/problem baseline)"
type: task
priority: medium
assignee: "@me"
status: done
story: "[[PIGEON-012-novacrate-ro-crate-display]]"
feature: "[[FEAT-005-novacrate-editing]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3–4)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/012
  - novacrate
  - rest
  - api
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-012-novacrate-ro-crate-display]]. Runs in parallel with T02/T03/T04 after T01; write scope is the new REST controller/DTO/tests and its OpenAPI section only.

# [[PIGEON-012-T05-novacrate-embed-rest-descriptor]] — NovaCrate embed descriptor REST API

## Business Context
> **As a** client of Pigeon's headless REST backend (steward UI, script, future socket-ux integration)
> **I want** an authenticated `/api/v1` endpoint that returns the configured NovaCrate embed descriptor — iframe URL, origin, external editor URL and explicit availability/reason — from the same use case as the desktop shell
> **So that** any Pigeon client can embed the running NovaCrate instance consistently, and degradation is explicit, using the established auth/CORS/problem-detail baseline.

## Current state (verified 2026-12-19, code)
- REST baseline ([[Pigeon Context Map]] §9 decision 13): `/api/v1`, bearer token `PIGEON_API_TOKEN` (only `GET /api/v1/health` exempt) via `presentation/rest/ApiAuthFilter`, CORS via `ApiWebConfiguration`, RFC 9457 problem details via `ApiExceptionHandler`/`ApiProblems`; controllers translate HTTP ↔ use cases; port `8091`; `docs/openapi.yaml` exists.
- Existing controllers under `presentation/rest/` (e.g. `TransformationApiController`, `StatusApiController`, `RuntimeApiController`) follow this pattern; no NovaCrate endpoint exists.
- T01 defines `NovaCrateEmbedDescriptor`, `NovaCrateAvailability`, `GetNovaCrateEmbedUseCase`; T02 provides `NovaCrateEmbedPort`/adapter (availability probe out-of-band). T04's desktop shell uses the same use case (no desktop HTTP call to REST).
- Pigeon is out-of-band; this endpoint is read-only and must not mutate state or call EDO/socket-ux.

## Scope
1. **Controller** under `presentation/rest/` (e.g. `NovaCrateApiController`):
   - `GET /api/v1/novacrate/embed` → a deterministic JSON DTO of the current `NovaCrateEmbedDescriptor`: configured/iframe URL, crate origin, optional parent origin, external editor URL, availability (`available`, explicit `reason` when false) — exact field names aligned with the T01 domain/OpenAPI and documented (e.g. camelCase consistent with existing controllers).
   - Thin translation only: call `GetNovaCrateEmbedUseCase.execute()`; do not probe HTTP or compute normalisation in the controller.
   - Read-only; no mutation, no bus, no EDO calls. Availability probe is bounded by T02; no long-running operation beyond the probe timeout.
2. **HTTP/problem mapping:**
   - Available and unavailable instance are both normal reads: return HTTP 200 with `available` flag/reason (mirror existing `RuntimeApiController`/status unavailable-state precedent if consistent); invalid/malformed request or unexpected adapter failure mapped consistently with existing `ApiExceptionHandler`/`ApiProblems` (additive edits only if needed, document choice).
   - Auth/CORS inherited from the baseline; verify auth is enforced (401 without token per existing tests convention); no bypass.
3. **Tests** (MockMvc/WebMvcTest or existing REST test pattern) with stubbed `GetNovaCrateEmbedUseCase`/port:
   - available descriptor payload; unavailable descriptor with reason; normalisation fields present; auth enforced; unexpected failure mapped to problem detail; existing REST tests remain green; no network/Docker required.
4. **OpenAPI:** add the `/api/v1/novacrate/embed` path and response schema to `docs/openapi.yaml` (append-only section; T06 finalises/reviews docs after wave 1).
5. **Boundary:** no edits to T01/T02/T03/T04 files, no desktop code, no README/`.env.example` (T06 owns final docs), no NovaCrate editing/mutation.

## Acceptance Criteria
- [x] `GET /api/v1/novacrate/embed` implemented over `GetNovaCrateEmbedUseCase` with deterministic DTO fields matching T01 and explicit availability/reason.
- [x] Auth/CORS/problem-detail baseline respected; auth test and unavailable/available contract tests pass; no self-HTTP/EDO calls.
- [x] OpenAPI section added for the endpoint and schemas.
- [x] Parallel contract maintained: only the new REST controller/DTO/tests and OpenAPI section are changed; other scopes untouched.
- [x] `mvn -o -q -f infrastructure/pigeon/pom.xml test` is green.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-012-novacrate-ro-crate-display]]
- **Feature / branch:** [[FEAT-005-novacrate-editing]]
- **Depends on:** [[PIGEON-012-T01-novacrate-display-contract-foundation]]; integrates with [[PIGEON-012-T02-novacrate-availability-embed-config]] adapter in T06 validation.
- **Feeds:** [[PIGEON-012-T06-novacrate-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** new `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/rest/NovaCrateApiController.java` (+ response DTO if needed), new REST tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/` (new files), OpenAPI `/api/v1/novacrate/embed` section in `infrastructure/pigeon/docs/openapi.yaml`.
- **References:** `TransformationApiController`, `StatusApiController`, `RuntimeApiController`, `HealthController`, `ApiAuthFilter`, `ApiWebConfiguration`, `ApiExceptionHandler`, `ApiProblems`, existing REST contract tests, T01 `NovaCrateEmbedDescriptor`/`GetNovaCrateEmbedUseCase`, `infrastructure/pigeon/README.md` REST sections, `infrastructure/pigeon/docs/openapi.yaml`, [[Pigeon Context Map]] §9 decision 13.
- **Validation partner:** T04 confirms shared use case; T06 finalises OpenAPI/docs and records endpoint examples.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-012-novacrate-ro-crate-display]].
- *2026-12-19 — REST embed descriptor implemented (status done).*
  - **Endpoint:** `GET /api/v1/novacrate/embed` in `presentation/rest/NovaCrateApiController` (via the REST adapter) calls `GetNovaCrateEmbedUseCase.execute()` and returns the `NovaCrateEmbedDescriptor` directly as JSON (`iframeUrl`, `origin`, `parentOrigin`, `externalEditorUrl`, `availability` with `available`/`reason`/`probedUrl`/`checkedAt`). Thin translation only — no probing or URL normalization in the controller; read-only, no EDO/bus calls.
  - **HTTP mapping:** available and unavailable instances both return HTTP 200 with the availability flag/reason; unexpected adapter failure or null descriptor maps to `https://pigeon.kit.edu/problems/novacrate-embed-error` (502) via the existing `ApiExceptionHandler`/`ApiProblems`; auth (401 without token) and CORS inherited from the baseline.
  - **OpenAPI:** added `/api/v1/novacrate/embed` path (`operationId: getNovaCrateEmbed`), `NovaCrateEmbedDescriptor` and `NovaCrateAvailability` schemas, `NovaCrateEmbedError` response, tag `novacrate`, info description and error-table row in `infrastructure/pigeon/docs/openapi.yaml` (YAML validated with `yaml.safe_load`).
  - **Tests:** `NovaCrateEmbedApiIntegrationTest` 8 tests (available payload, unavailable reason, auth 401, CORS, problem mapping, `verify(embedPort)`/`verifyNoInteractions` proving no auto-start/self-HTTP side effects); existing REST tests green. Full `mvn -o -q test`: **819 tests, 0 failures, 0 errors, 0 skipped**.
  - **Scope note:** T01/T02/T03/T04/T06 files untouched; no desktop code, README or `.env.example` edits in this task.
