---
id: "PIGEON-013-T03 — Bridge communication model + regimo-core impulses UI: authoritative registry snapshot and CLI/compose entry points"
type: task
priority: medium
assignee: "@me"
status: backlog
story: "[[PIGEON-013-edo-bridge-iframe-app]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2 — EDO Runtime Control follow-up)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/013
  - edo-bridge
  - communication-model
  - regimo-core
  - ui
  - web-app
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-013-edo-bridge-iframe-app]]. Wave 1, parallel with T02/T04/T05/T06 after T01; write scope is the communication-model and regimo-core-impulses sections, fixtures/tests and card only.

# [[PIGEON-013-T03-bridge-communication-model-impulses-ui]] — Bridge communication model + regimo-core impulses UI

## Business Context
> **As a** data steward or EDO maintainer opening the **EDO Bridge** screen
> **I want** to see the authoritative EDO communication model (sockets, topics with schema ids, publications, subscriptions) and regimo-core's impulses (`sync`, `consume`, `pid-request`, `pid-record` and their compose services) with truthful availability/state
> **So that** I can understand how EDO's sockets/topics/engines connect and what regimo-core can be asked to do, without inspecting the registry code or Compose by hand, while the sections reuse NovaCrate's own UI components and patterns from the pinned `vendor/novacrate` submodule wherever possible.

## Current state (verified 2026-12-19, code)
- T01 creates the Next.js bridge app with NovaCrate-parity UI primitives, `/bridge/[mode]` routes, shared state/context hooks and the typed BFF client (`getOverview()` returning `EdoBridgeOverview` incl. `RegistrySnapshot`, impulses, trigger availability and unavailable reasons).
- **NovaCrate reuse source:** pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`v1.14.2`) — reuse its `components/ui/*` primitives (card, badge, table, tooltip, tabs, …), theme/tokens, layout patterns and test setup instead of re-creating them; keep the submodule read-only.
- **Communication model SSOT:** `core/src/regimo_core/registry.py` — `PubSubRegistry` (`SocketSpec`, `TopicSpec`, `Publication`, `Subscription`), `to_dict()`/`from_dict()`, `communication_model()`:
  - sockets (3): `regimo-core`, `socket-ux`, `socket-sms`;
  - topics (7): `edo.projects.v1` (schema `edo.projects.v1`), `edo.sync.v1` (schema `edo.sync.v1`), `edo.dmp.v1` (schema `madmp-edo`), `edo.transformations.v1` (schema `edo.transformations.v1`), `edo.crate.v1` (schema `ro-crate-1.1`), `edo.pid.request.v1` (schema `edo.pid.request.v1`), `edo.pid.v1` (schema `regimo`);
  - publications: `regimo-core` → `edo.projects.v1`, `edo.sync.v1`; `socket-ux` → `edo.crate.v1`;
  - subscriptions: `socket-ux` subscribes to all seven `edo.*` topics.
- **Impulses:** `core/src/regimo_core/cli.py` — `sync` (pulls RDMO, transforms, writes artifacts, updates Fuseki `/projects`, publishes change events; `--once`/`--loop`, `--kafka`, `--state-file`, etc.), `consume` (generic consuming loop, default `socket-ux`; display-only in Pigeon), `pid-request` (emits PID requests on `edo.pid.request.v1`; compose `regimo-core-trigger` runs `regimo-core pid-request --poll-seconds 24 -v`), `pid-record` (consumes `edo.pid.v1`, records statements into Fuseki; compose `regimo-core-recorder` runs `regimo-core pid-record -v`).
- **Dependency cards (Pigeon backend, backlog):** [[PIGEON-011-T02-communication-model-adapter]] produces the `RegistrySnapshot` from the authoritative registry; [[PIGEON-011-T03-regimo-core-impulses-adapter]] produces the impulses list (role/command/service/availability; `consume` display-only); [[PIGEON-011-T06-edo-bridge-rest-api]] exposes both via `GET /api/v1/edo-bridge`.
- Out-of-band rule: Pigeon/bridge app never creates a Kafka client, never subscribes/publishes on the bus, never runs `regimo-core consume`; `consume` is displayed as display-only/not triggerable.

## Scope
1. **Communication model section** (e.g. `components/bridge/communication-model/*`):
   - render the authoritative `RegistrySnapshot` from the API/BFF: sockets (name, description/role), topics (name, `schema_id`, description), publications (socket → topic), subscriptions (socket ← topic) with clear directional presentation; reuse NovaCrate's UI primitives/layout/theme patterns from `vendor/novacrate` (`components/ui/*`) wherever they fit instead of re-creating them;
   - explicit unavailable state with authoritative reason when the snapshot is unavailable/absent; never duplicate/edit the model in the app and never fabricate entries;
   - read-only presentation; no bus/Kafka access; accessible tables/cards consistent with the T01 design system.
2. **regimo-core impulses section** (e.g. `components/bridge/impulses/*`):
   - list `sync`, `consume`, `pid-request`, `pid-record` and related compose services (`regimo-core-trigger`, `regimo-core-recorder`) with role, authoritative command/service, configuration/endpoints where provided by the API, and truthful availability/state (including last sync-round/state evidence when provided); reuse NovaCrate's card/badge/table/tooltip components from `vendor/novacrate` for presentation;
   - `consume` is clearly marked **display-only / cannot be triggered**; no trigger controls in this section (triggers live in T04);
   - explicit unavailable/absent state with reason per item/section; never claim availability that the API does not confirm.
3. **State & context integration:** section navigation/selection uses T01 shared bridge state; selection/expanded section exposed for T05 `STATE_CHANGED`; context/highlight hints from T01 honoured without persisting transient markers.
4. **Tests:** component/unit tests with fixture `RegistrySnapshot`/impulses (including unavailable/partial availability, `consume` display-only, empty/absent reasons, selection→state); keep app typecheck/unit/build green. Reuse NovaCrate's testing setup and component-test patterns from `vendor/novacrate` with the tests.

## Acceptance Criteria
- [ ] The communication model section renders sockets, topics with `schema_id`, publications and subscriptions from the authoritative `RegistrySnapshot` with explicit unavailable state + reason; no entries are invented or edited in the app.
- [ ] The regimo-core impulses section lists `sync`, `consume`, `pid-request`, `pid-record` and `regimo-core-trigger`/`regimo-core-recorder` with role/command/availability truthfully from the API; `consume` is clearly display-only and cannot be triggered.
- [ ] Unavailable/absent states show the authoritative reason for each section/item; no demo/fabricated content; no Kafka/bus client or EDO logic in the app.
- [ ] Section interaction uses T01 shared state/hooks so state changes can be emitted via `STATE_CHANGED` (T05) and context/highlight hints are honoured without persisting transient markers.
- [ ] UI follows the T01 NovaCrate-parity design system and works in both `full` and `iframe` modes.
- [ ] Unit tests with fixtures cover normal, partial/unavailable and `consume` display-only cases plus selection→state; app typecheck/unit/build green.
- [ ] NovaCrate components/patterns from the pinned `infrastructure/pigeon/vendor/novacrate` submodule are reused wherever possible; any re-implementation is recorded in this card with the reason.
- [ ] Parallel contract maintained: no edits to T01 shared types/config/BFF contract or to T02/T04/T05/T06 files without escalation; no backend/domain changes.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-013-edo-bridge-iframe-app]]
- **Depends on:** [[PIGEON-013-T01-bridge-iframe-app-foundation]].
- **Coordinates:** [[PIGEON-011-T02-communication-model-adapter]], [[PIGEON-011-T03-regimo-core-impulses-adapter]], [[PIGEON-013-T05-bridge-iframe-messenger-context]], [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** new communication-model/impulses components, helpers, fixtures and tests under `infrastructure/pigeon/bridge-ui/` (e.g. `components/bridge/communication-model/`, `components/bridge/impulses/`, `lib/bridge/…`, test files), this card's Activity Log.
- **References:** `core/src/regimo_core/registry.py`, `core/src/regimo_core/cli.py`, `core/src/regimo_core/consume.py`, `core/README.md`, [[PIGEON-011-edo-bridge]] §Current state, [[PIGEON-011-T07-edo-bridge-desktop-ui]] (content contract), T01 BFF types/stubs, `core/docs/edo-overview/edo-overview_v071-component-mapping.md`, pinned submodule `infrastructure/pigeon/vendor/novacrate` (`components/ui/*`, `app/globals.css`, `jest.config.ts`; keep read-only and reuse where possible).
- **Validation partner:** T02/T04 sibling sections; T05 state emission; T07 live/e2e smoke.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-013-edo-bridge-iframe-app]].
- *2026-12-19 (reuse):* Reuse NovaCrate components from the pinned `infrastructure/pigeon/vendor/novacrate` submodule wherever possible and record deviations.
