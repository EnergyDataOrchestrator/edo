---
id: "PIGEON-011-T06 — EDO Bridge REST API: overview and RDMO/Fuseki trigger endpoints over shared use cases"
type: task
priority: medium
assignee: "@me"
status: backlog
story: "[[PIGEON-011-edo-bridge]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2 — EDO Runtime Control follow-up)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/011
  - edo-bridge
  - edo-overview
  - graphml
  - rest
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. Runs in parallel with T02–T05 and T07 after T01; write scope is REST controllers/DTOs/tests and the OpenAPI fragment only.

# [[PIGEON-011-T06-edo-bridge-rest-api]] — EDO Bridge REST API

## Business Context
> **As a** client of Pigeon's headless REST backend (steward UI, script, future integration)
> **I want** `/api/v1/edo-bridge` endpoints to read the bridge overview and trigger the RDMO getter and Fuseki operations
> **So that** the same EDO Bridge capabilities used by Pigeon's desktop shell are available to every API client with the established auth, CORS and loud problem-detail baseline.

## Current state (verified 2026-12-19, code)
- REST baseline ([[Pigeon Context Map]] §9 decision 13): `/api/v1`, bearer token `PIGEON_API_TOKEN` (health exempt) enforced by `presentation/rest/ApiAuthFilter`, CORS by `ApiWebConfiguration`, RFC 9457 problem details by `ApiExceptionHandler`/`ApiProblems`; controllers only translate HTTP ↔ use cases. Pigeon default port `8091`; `docs/openapi.yaml` exists.
- Existing controllers (e.g. `StatusApiController`, `RuntimeApiController`, `TransformationApiController`, `TransformationWaysDemoApiController`) show the established routing/error style; `GET /api/v1/status`, `/api/v1/status/sockets`, `/api/v1/runtime/components` exist.
- T01 defines `GetEdoBridgeOverviewUseCase`, `TriggerRdmoGetterUseCase`, `TriggerFusekiUseCase`, domain types (`EdoBridgeOverview`, `EdoOverviewGraph`, `EdoOverviewNode`, `EdoOverviewEdge`, `RdmoGetterResult`, `FusekiOperation`, `FusekiTriggerRequest`, `FusekiTriggerResult`) and typed exceptions (`EdoBridgeUnavailableException`, `EdoBridgeInvalidRequestException`, `EdoBridgeActionException`, base). `EdoBridgeOverview.overviewGraph` carries the read-only GraphML overview anchor (`core/docs/edo-overview/edo-overview_v071.graphml`) parsed by T02 (`EdoOverviewGraphPort`).
- Pigeon is out-of-band: REST handlers must not fetch HTTP on the bus or mutate EDO state directly; triggers invoke authoritative tooling through ports. No desktop-to-REST HTTP calls.

## Scope
1. **Controller** `presentation/rest/EdoBridgeApiController` (exact route naming may adjust to T01, documented):
   - `GET /api/v1/edo-bridge` → `EdoBridgeOverview` (communication model via `RegistrySnapshot`, the read-only overview anchor graph `EdoOverviewGraph` incl. availability/detail/nodes/edges, impulses, trigger availability, explicit unavailable reasons). The anchor is exposed read-only; no endpoint edits or duplicates report content.
   - `POST /api/v1/edo-bridge/triggers/rdmo-getter` → `RdmoGetterResult` (runs `TriggerRdmoGetterUseCase`; no body required).
   - `POST /api/v1/edo-bridge/triggers/fuseki` → `FusekiTriggerResult` (body: `EdoBridgeTriggerDto`/`FusekiTriggerRequest`: operation, backup name / load path / dataset, `confirmDestructive` boolean; validate malformed body as 400 before starting tooling).
   - Match T01 use-case signatures exactly; do not duplicate use-case logic in the controller.
2. **HTTP/problem mapping** (additive to `ApiExceptionHandler`/`ApiProblems` only as needed):
   - missing tooling/unavailable → 503; invalid input or missing destructive confirmation → 400/422 consistent with existing controllers (choose and document); tooling action failure → 502/500 consistent with existing transformation/runtime trigger precedent; malformed JSON → 400.
   - Domain outcomes (e.g. RDMO sync with partial errors, Fuseki action returning `ok:false` details) are normal results → HTTP 200 with loud verdict/details where consistent with existing precedent; document choice.
   - Auth/CORS inherited from baseline; no bypass.
3. **DTO/serialization:** keep deterministic JSON field names; use domain types directly where existing controllers do; avoid leaking secrets or huge raw output (truncate per existing convention, e.g. `TransformationBridgeSupport.truncate`).
4. **Contract tests** (MockMvc/WebMvcTest or equivalent existing pattern) with stubbed use cases:
   - overview returns model + anchor graph (available/unavailable) + impulses + unavailable reasons; RDMO trigger returns summary; Fuseki trigger covers status/ping/backup and destructive operation confirmation; validation/error mappings (400/503/502), auth enforced; no self-HTTP or EDO mutation.
   - Keep existing REST tests green.
5. **OpenAPI fragment:** add EDO Bridge endpoints/schemas to `docs/openapi.yaml` (coordinate ownership with T08, which finalises docs; T06 appends its routes, T08 reviews).

## Acceptance Criteria
- [ ] Endpoints `GET /api/v1/edo-bridge`, `POST /api/v1/edo-bridge/triggers/rdmo-getter`, `POST /api/v1/edo-bridge/triggers/fuseki` implemented over T01 use cases matching their signatures; the overview payload includes the read-only overview anchor graph with available/unavailable states.
- [ ] Destructive Fuseki actions require an explicit `confirmDestructive`/confirmation field; unconfirmed requests are rejected with 400/422 and never start tooling.
- [ ] Typed failures mapped to consistent problem details; domain outcomes returned loudly with documented HTTP status; auth/CORS baseline respected.
- [ ] Contract tests cover happy/verdict/error/confirmation/auth paths; full Pigeon suite green.
- [ ] Parallel contract maintained: no edits to T01 types/ports/shared files beyond additive helpers agreed with T01 owner; no edits to adapters, desktop files or T08 integration files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Depends on:** [[PIGEON-011-T01-edo-bridge-contract-foundation]]; real adapter integration verified in [[PIGEON-011-T08-docs-degradation-e2e]].
- **Feeds:** T08 docs/e2e; API surface for external clients.

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/rest/EdoBridgeApiController.java` (+ DTOs if needed), additive changes to `ApiExceptionHandler`/`ApiProblems`/`ApiWebConfiguration` only if required, REST tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`, OpenAPI EDO Bridge section.
- **References:** `StatusApiController`, `RuntimeApiController`, `TransformationApiController`, `TransformationWaysDemoApiController`, `ApiAuthFilter`, `ApiWebConfiguration`, `ApiExceptionHandler`, `ApiProblems`, existing REST tests, `docs/openapi.yaml`, `infrastructure/pigeon/README.md` REST sections, [[Pigeon Context Map]] §9 decision 13, `core/docs/edo-overview/edo-overview_v071.graphml` (anchor exposed read-only through `EdoBridgeOverview.overviewGraph`).
- **Validation partner:** T07 desktop uses the same use cases (no HTTP); T08 finalises OpenAPI/docs and runs e2e.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-011-edo-bridge]].
