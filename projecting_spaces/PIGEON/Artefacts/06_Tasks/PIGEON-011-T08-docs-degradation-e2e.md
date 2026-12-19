---
id: "PIGEON-011-T08 — EDO Bridge docs, config, degradation guarantees and end-to-end validation"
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
  - docs
  - degradation
  - e2e
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. Integration gate after T02–T07; write scope is final docs/config/OpenAPI, degradation guarantees and end-to-end tests.

# [[PIGEON-011-T08-docs-degradation-e2e]] — EDO Bridge docs, degradation and end-to-end validation

## Business Context
> **As a** Pigeon maintainer or user
> **I want** the EDO Bridge documented with its config keys, verified source paths, endpoints and degradation guarantees, plus end-to-end tests proving it works without EDO parts
> **So that** the feature is maintainable, Pigeon starts independently of EDO, and unavailable dependencies are explicit rather than silently ignored.

## Current state (verified 2026-12-19, code)
- Pigeon docs/config: `infrastructure/pigeon/README.md`, `infrastructure/pigeon/.env.example`, `infrastructure/pigeon/docs/openapi.yaml`; config bound in `AppConfig` from `pigeon.<section>.*` / `PIGEON_<SECTION>_*`. Existing patterns for degradation warnings in `AppConfig`.
- T01 defines config keys (`pigeon.edo-bridge.*`), types/ports/use cases and the bridge protocol; T02–T05 implement adapters/bridges; T06 adds REST endpoints + OpenAPI fragment; T07 adds the desktop screen. T08 owns the final docs/config/OpenAPI completion and integration/e2e validation.
- Pigeon is out-of-band: never joins the Kafka bus, never requires EDO/socket-ux to start, facade first ([[Pigeon Context Map]] §9 decisions 4, 5, 13).
- **Anchor (user directive 2026-12-19):** the **EDO Bridge** screen and overview are anchored on `core/docs/edo-overview/edo-overview_v071.graphml` (read-only; path via `PIGEON_EDO_BRIDGE_OVERVIEW_GRAPHML`, default `<edoRepoRoot>/core/docs/edo-overview/edo-overview_v071.graphml`); T02 parses it in Java (standard JDK XML, no Python bridge); missing/malformed anchor → explicit unavailable while Pigeon still starts.

## Scope
1. **Documentation (`infrastructure/pigeon/README.md`):**
   - EDO Bridge section: purpose, the four sections (overview anchor, communication model, regimo-core impulses, triggers), screen name **EDO Bridge**, the overview anchor file `core/docs/edo-overview/edo-overview_v071.graphml` and its read-only rule, REST endpoints, config keys/env vars (incl. `overviewGraphml` / `PIGEON_EDO_BRIDGE_OVERVIEW_GRAPHML` default `<edoRepoRoot>/core/docs/edo-overview/edo-overview_v071.graphml`), authoritative source paths (`core/src/regimo_core/registry.py`, `cli.py`, `lib/rdmo.py`, `lib/fuseki.py`, `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`, root compose services), and the terminology note that “RDMO getter” means `regimo-core sync`/`RDMOClient` pull (distinct from read-only `RdmoApiPort`/`FetchProjectsUseCase`).
   - Degradation contract: explicit `unavailable`/`absent` states and reasons when Python, EDO checkout, Docker, RDMO, Fuseki or the overview GraphML anchor are missing/malformed; triggers fail loudly and never silently mutate; the anchor is never edited; Pigeon starts without EDO parts.
   - Confirmation rules for destructive Fuseki operations and the rule that `consume` is display-only (Pigeon never starts a Kafka consumer/joins the bus).
2. **Config (`.env.example` and properties):** document every `PIGEON_EDO_BRIDGE_*` key with defaults (`pythonCommand`, `edoRepoRoot`, `overviewGraphml` default `<edoRepoRoot>/core/docs/edo-overview/edo-overview_v071.graphml`, timeouts, `rdmoUrl`, `fusekiUrl`, `fusekiDataset`, `stateFile`, `artifactsDir`, secret env vars); match T01 `AppConfig.EdoBridge` exactly; no secrets committed.
3. **OpenAPI (`docs/openapi.yaml`):** finalise the EDO Bridge endpoints/schemas appended by T06, confirming auth/CORS/problem-detail documentation and exact request/response shapes align with the implemented controller.
4. **Degradation guarantees and integration verification:**
   - Tests proving Pigeon starts and existing features work when Python/EDO checkout/Docker/RDMO/Fuseki or the overview GraphML anchor is absent/malformed; each overview section (incl. the anchor) reports explicit unavailable with reason; triggers are disabled or fail loudly without mutation.
   - End-to-end/integration tests (with stubbed authoritative tooling or test doubles where real tools are unavailable) covering: overview composition from anchor graph + model + impulses (anchor present and anchor absent/malformed); RDMO trigger result; Fuseki status/ping/backup and destructive confirmation gate; REST and desktop share the same use cases.
   - Verify no Kafka client/consumer is created anywhere; verify `consume` is never started by Pigeon.
   - Run the full Pigeon suite (`mvn -o -q -f infrastructure/pigeon/pom.xml test` or project convention) and report the result; do not claim green unless verified.
5. **Final review gate:** cross-check T02–T07 outputs against the T01 contract (types/ports/use-case signatures, bridge JSON shapes, config keys); resolve or escalate any shared-contract drift before marking the story done (only with actual implementation evidence).

## Acceptance Criteria
- [ ] `README.md`, `.env.example` and `docs/openapi.yaml` document EDO Bridge endpoints, config keys, authoritative source paths, terminology and degradation/confirmation contract accurately.
- [ ] Tests prove explicit unavailable states and no silent mutation when Python/EDO/Docker/RDMO/Fuseki or the overview GraphML anchor are absent/malformed; Pigeon still starts and the anchor is never edited.
- [ ] Integration/e2e tests cover overview, RDMO trigger, Fuseki actions and destructive confirmation over shared use cases; no Kafka client/bus membership.
- [ ] Full Pigeon test suite run and reported; no unverified “green” claims.
- [ ] Contract cross-check between T02–T07 and T01 completed; any drift documented/escalated.
- [ ] Parallel contract maintained: T08 edits docs/config/e2e only, not adapter/controller/desktop implementation internals beyond minimal additive config/docs changes agreed with the owning task.

## Subtasks
None — scoped as one integration gate.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Depends on:** [[PIGEON-011-T02-communication-model-adapter]], [[PIGEON-011-T03-regimo-core-impulses-adapter]], [[PIGEON-011-T04-rdmo-getter-trigger-adapter]], [[PIGEON-011-T05-fuseki-trigger-adapter]], [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T07-edo-bridge-desktop-ui]].
- **Feeds:** completion of [[PIGEON-011-edo-bridge]] (only after verified evidence).

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/README.md`, `infrastructure/pigeon/.env.example`, `infrastructure/pigeon/docs/openapi.yaml`, integration/e2e tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`, minimal additive config documentation/defaults if required (`AppConfig`/`application.properties`) agreed with T01.
- **References:** `infrastructure/pigeon/README.md`, `.env.example`, `docs/openapi.yaml`, `AppConfig`, existing degradation/config tests, [[Pigeon Context Map]] §9 decisions 4, 5, 13, [[Pigeon-EDO-Dependencies]], `core/docs/edo-overview/edo-overview_v071.graphml`, `core/docs/edo-overview/schemas/ygraphml-yed/README.md`.
- **Validation partner:** all T02–T07 agents; T08 is the final gate running the full suite and the end-to-end bridge flow.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-011-edo-bridge]].
- *2026-12-19 — anchor directive:* docs/config/OpenAPI and degradation/e2e must cover the read-only GraphML overview anchor (`core/docs/edo-overview/edo-overview_v071.graphml`, `PIGEON_EDO_BRIDGE_OVERVIEW_GRAPHML`, default under `<edoRepoRoot>`), including present/absent/malformed anchor tests and the rule that this file is never edited.
