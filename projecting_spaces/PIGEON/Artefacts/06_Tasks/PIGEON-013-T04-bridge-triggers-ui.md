---
id: "PIGEON-013-T04 — Bridge triggers UI: RDMO getter and Fuseki operations with confirmation, dataset display and loud outcomes"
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
  - triggers
  - rdmo
  - fuseki
  - ui
  - web-app
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-013-edo-bridge-iframe-app]]. Wave 1, parallel with T02/T03/T05/T06 after T01; write scope is the triggers section UI, its tests and card only.

# [[PIGEON-013-T04-bridge-triggers-ui]] — Bridge triggers UI

## Business Context
> **As a** data steward or EDO maintainer opening the **EDO Bridge** screen
> **I want** plain-language controls to trigger the RDMO getter (authoritative `regimo-core sync --once`) and Fuseki operations, with the affected dataset shown, explicit confirmation before destructive actions, busy states and loud outcomes/errors
> **So that** I can operate both systems from the bridge screen without CLI/Docker/Compose, while Pigeon stays an out-of-band operator and never risks an accidental destructive Fuseki action, and the controls reuse NovaCrate's own UI components and patterns from the pinned `vendor/novacrate` submodule wherever possible.

## Current state (verified 2026-12-19, code)
- T01 creates the Next.js bridge app with NovaCrate-parity UI primitives (incl. dialog/alert/badge/button), `/bridge/[mode]` routes, shared state/context hooks and a typed BFF client with `triggerRdmoGetter()` and `triggerFuseki(request)` (stubs/degraded until Pigeon REST lands).
- **NovaCrate reuse source:** pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`v1.14.2`) — reuse its `components/ui/{dialog,alert,badge,button,select,input,sonner,…}` primitives, toast/theme patterns and test setup instead of re-creating them; keep the submodule read-only.
- **Pigeon REST contract ([[PIGEON-011-T06-edo-bridge-rest-api]], backlog):** `POST /api/v1/edo-bridge/triggers/rdmo-getter` (no body) → `RdmoGetterResult` (created/updated/removed/skipped/errors/duration summary); `POST /api/v1/edo-bridge/triggers/fuseki` body `FusekiTriggerRequest` (`operation`, backup name / load path / dataset, `confirmDestructive` boolean) → `FusekiTriggerResult` (action, dataset, message/details); destructive actions require `confirmDestructive: true` and are rejected before tooling starts otherwise; domain outcomes returned loudly (HTTP 200 with verdict/details), typed failures mapped to problem details.
- **RDMO getter definition:** authoritative `regimo-core sync --once` (RDMO pull/get via `RDMOClient`; `core/src/regimo_core/lib/rdmo.py`, `DEFAULT_RDMO_URL = "http://localhost:8000"`); Pigeon's separate read-only RDMO project fetch is not conflated with it.
- **Fuseki operations:** `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py` provides `start`, `stop`, `restart`, `status`, `ping`, `backup`, `list-backups`, `restore`, `load`, `wipe`, `trip`, `agnostic-trip`, `crate`; Pigeon-011 domain `FusekiOperation` includes `STATUS`, `PING`, `BACKUP`, `LIST_BACKUPS`, `RESTORE`, `LOAD`, `WIPE` (see [[PIGEON-011-T05-fuseki-trigger-adapter]]); dataset default `projects` (`core/src/regimo_core/lib/fuseki.py`, `DEFAULT_DATASET = "projects"`, `DEFAULT_FUSEKI_URL = "http://localhost:3031"`).
- **Rules:** destructive Fuseki actions (`RESTORE`, `LOAD`, `WIPE`, clearing/replacing data) require explicit confirmation; affected dataset shown; no arbitrary SPARQL UI; `consume` is never triggered; long-running triggers never block the UI (async calls with busy state); failures shown loudly, never silently succeed.

## Scope
1. **RDMO getter control** (e.g. `components/bridge/triggers/rdmo-getter/*`):
   - button with clear label (e.g. "Run RDMO getter (regimo-core sync)"), busy/in-progress state, disabled state with authoritative reason when unavailable; use NovaCrate's button/alert/badge/sonner components from `vendor/novacrate` (via T01 design system) wherever possible;
   - result summary rendering `RdmoGetterResult` (created/updated/removed/skipped/errors/duration) and loud failure detail (typed error/problem details) using alerts/toasts;
   - explicit outcome semantics: success with summary, partial success with errors, unavailable, failure.
2. **Fuseki operations control** (e.g. `components/bridge/triggers/fuseki/*`):
   - operation selector for the supported operations (`STATUS`, `PING`, `BACKUP`, `LIST_BACKUPS`, `RESTORE`, `LOAD`, `WIPE` as exposed by the API), inputs where required (backup name, load path, dataset prefilled from overview/config), **affected dataset always shown** before and with the outcome;
   - **destructive confirmation dialog** for `RESTORE`/`LOAD`/`WIPE` (reusing T01 `ui/dialog` primitive, itself derived from NovaCrate's `components/ui/dialog` in `vendor/novacrate`): clearly states operation, dataset and target/backup/path; only on explicit confirm sends the request with `confirmDestructive: true`; cancellation sends nothing; non-destructive operations don't require the gate;
   - busy/in-progress state while the trigger runs; loud outcome/verdict/error/detail display (action, dataset, message/details; alerts/toasts); availability disabled with reason when Fuseki tooling is unavailable;
   - no arbitrary SPARQL input; no `consume` trigger; no EDO/RDMO/Fuseki logic in the app — always call the BFF/API.
3. **State integration:** action busy/outcome/selected operation reflected in T01 shared bridge state and exposed for T05 `STATE_CHANGED`; section navigation uses T01 shared state; do not persist secrets/tokens.
4. **Tests:** component/hook tests with mocked BFF client: RDMO getter success/partial/error/unavailable and busy; Fuseki each operation incl. destructive confirm accepted/cancelled (assert `confirmDestructive` only on confirm and no request on cancel), dataset display, loud error/unavailable; no real network/tooling required; app typecheck/unit/build green. Reuse NovaCrate's testing setup and component-test patterns from `vendor/novacrate` where applicable.

## Acceptance Criteria
- [ ] The triggers section offers a clear RDMO getter action (`regimo-core sync` authority) with busy state, result summary (created/updated/removed/skipped/errors/duration), loud failure detail and explicit unavailable state with reason.
- [ ] The triggers section offers Fuseki operations (`STATUS`, `PING`, `BACKUP`, `LIST_BACKUPS`, `RESTORE`, `LOAD`, `WIPE` as exposed), showing the affected dataset and required inputs, with busy state and loud outcome/verdict/error/detail display.
- [ ] Destructive Fuseki operations (`RESTORE`, `LOAD`, `WIPE`) require an explicit confirmation dialog stating operation/dataset/target; `confirmDestructive: true` is sent only on confirm and cancellation sends nothing.
- [ ] No arbitrary SPARQL UI, no `consume` trigger, and no EDO/RDMO/Fuseki/Docker logic in the app; all triggers go through the T01 BFF client/API and never expose tokens to the browser.
- [ ] Action busy/outcome/selection state is reflected in T01 shared state for `STATE_CHANGED` emission (T05); UI follows the NovaCrate-parity design system and works in both `full` and `iframe` modes.
- [ ] Unit/component tests with a mocked client cover RDMO success/partial/error/unavailable, each Fuseki operation, confirm/cancel gating, dataset display and loud errors; app typecheck/unit/build green.
- [ ] NovaCrate components/patterns from the pinned `infrastructure/pigeon/vendor/novacrate` submodule are reused wherever possible; any re-implementation is recorded in this card with the reason.
- [ ] Parallel contract maintained: no edits to T01 shared types/config/BFF contract or to T02/T03/T05/T06 files without escalation; no backend/domain changes.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-013-edo-bridge-iframe-app]]
- **Depends on:** [[PIGEON-013-T01-bridge-iframe-app-foundation]].
- **Coordinates:** [[PIGEON-011-T04-rdmo-getter-trigger-adapter]], [[PIGEON-011-T05-fuseki-trigger-adapter]], [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-013-T05-bridge-iframe-messenger-context]], [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** new triggers components/hooks/tests under `infrastructure/pigeon/bridge-ui/` (e.g. `components/bridge/triggers/`, `lib/bridge/triggers/`, test files), this card's Activity Log.
- **References:** [[PIGEON-011-edo-bridge]] §Current state — Impulses / defaults, [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T07-edo-bridge-desktop-ui]] (content contract), `core/src/regimo_core/cli.py`, `core/src/regimo_core/lib/{rdmo,fuseki}.py`, `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`, T01 BFF client/types, T01 design system primitives, pinned submodule `infrastructure/pigeon/vendor/novacrate` (`components/ui/*`, `app/globals.css`, `jest.config.ts`; keep read-only and reuse where possible).
- **Validation partner:** T02/T03 sibling sections; T05 state emission; T07 live/e2e smoke with real Pigeon REST when available.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-013-edo-bridge-iframe-app]].
- *2026-12-19 (reuse):* Reuse NovaCrate components from the pinned `infrastructure/pigeon/vendor/novacrate` submodule wherever possible and record deviations.
