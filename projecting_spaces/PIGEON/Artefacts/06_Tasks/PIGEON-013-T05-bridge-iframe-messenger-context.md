---
id: "PIGEON-013-T05 — Bridge iframe messenger + context/state handling: READY, LOAD_CONTEXT/UPDATE_CONTEXT, STATE_CHANGED, origin validation and lockdown"
type: task
priority: high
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
  - iframe
  - postmessage
  - context
  - web-app
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-013-edo-bridge-iframe-app]]. Wave 1, parallel with T02/T03/T04/T06 after T01; write scope is the bridge-side messenger/provider, mock parent harness, iframe e2e tests and card only.

# [[PIGEON-013-T05-bridge-iframe-messenger-context]] — Bridge iframe messenger + context/state handling

## Business Context
> **As a** developer embedding the EDO Bridge in EDO's Vue frontend (or any parent page)
> **I want** the bridge app to implement the iFrame interface v1 exactly like NovaCrate's messenger: announce `READY` once, accept `LOAD_CONTEXT`/`UPDATE_CONTEXT` only from the configured parent origin, emit `STATE_CHANGED` on bridge state changes, suppress identical echoes and lock down iframe mode
> **So that** EDO's `<TheEdoBridge />` (T06) can exchange clean context/state with the bridge over `postMessage` safely, with no wildcard origins and no demo/leaked data, reusing NovaCrate's own iframe messenger, message schemas, origin handling and test harness from the pinned `vendor/novacrate` submodule wherever possible.

## Current state (verified 2026-12-19, code)
- T01 creates the app foundation: `/bridge/[mode]` routes (`full`/`iframe`), `useIsEmbedded`-equivalent hook, `lib/iframe/iframe-messages.ts` zod discriminated unions, shared context/state types/helpers (clean serialization, transient-marker stripping, identical-echo suppression, target-origin resolution from `NEXT_PUBLIC_IFRAME_TARGET_ORIGIN`), shared bridge UI state, and `docs/edo-bridge-iframe-contract.md`.
- **NovaCrate reuse source:** pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`v1.14.2`; keep read-only, reuse/adapt directly where possible) — start the messenger, message schemas, origin handling and test harness from its `components/iframe-messenger.tsx`, `lib/persistence/iframe/iframe-messages.ts`, `app/test/iframe/page.test.tsx` and `tests/e2e/iframe-integration.test.ts` instead of re-creating them.
- **NovaCrate reference** (pinned submodule `infrastructure/pigeon/vendor/novacrate`, `v1.14.2`): `components/iframe-messenger.tsx` — renderless component; `getTargetOrigin()` = `z.string().parse(process.env.NEXT_PUBLIC_IFRAME_TARGET_ORIGIN)`; `postToParent(msg)` = `window.parent.postMessage(msg, getTargetOrigin())`; listener parses incoming schema and accepts only `e.origin === targetOrigin`; sends `READY` once with `packageJson.version` and `messageInterfaceVersion: 1`; handles `LOAD_CRATE`/`UPDATE_CRATE`/`GET_CRATE`; mounted via `{mode === "iframe" && <IFrameMessenger />}` in `components/providers/in-editor.tsx`; persistence provider selects the iframe service when `mode === "iframe"`; `lib/hooks/hooks.ts` `useIsEmbedded()` hides nav/tour in iframe mode.
- **NovaCrate iframe rule (docs/iframe-interface.md):** iframe integration is enabled only when **both** the build-time `IFRAME_TARGET_ORIGIN` env var and the `iframe` URL segment are present; parent must satisfy the baked origin.
- **Test harness precedent:** NovaCrate `vendor/novacrate/app/test/iframe/page.test.tsx` (parent test page with metadata input, buttons, message log, `<iframe src="/editor/iframe/entities">`) and `vendor/novacrate/tests/e2e/iframe-integration.test.ts` (Playwright ready → load → edit → `CRATE_CHANGED` → update → get); `build:test` sets `ENABLE_TESTS=yes IFRAME_TARGET_ORIGIN=http://localhost:3000`.
- **T06 (parallel):** EDO Vue `TheEdoBridge.vue` is the parent-side counterpart (`event.origin === bridgeOrigin`, `data.source === "edo-bridge"`, `READY` gating, `LOAD_CONTEXT`/`UPDATE_CONTEXT` send, `STATE_CHANGED` parse/echo). T05 and T06 must align on the T01 contract; coordinate any contract-level question with T01 rather than diverging.

## Scope
1. **Bridge-side messenger** (e.g. `components/iframe-messenger.tsx`; start from and reuse/adapt NovaCrate's `components/iframe-messenger.tsx` and `lib/persistence/iframe/iframe-messages.ts` in `vendor/novacrate` wherever possible instead of rewriting):
   - renderless component mounted only in `iframe` mode (provider wiring in the bridge shell); throws/degrades loudly if target origin env is missing in iframe mode;
   - sends `READY` **once** on mount with `{ source: "edo-bridge", type: "READY", bridgeVersion: <package.json version>, messageInterfaceVersion: 1 }` to the explicit target origin (`NEXT_PUBLIC_IFRAME_TARGET_ORIGIN`, never `'*'`);
   - listener validates incoming message against the T01 zod schema **and** `event.origin === targetOrigin`; handles `LOAD_CONTEXT` and `UPDATE_CONTEXT` (JSON-string `context` → clean context applied to T01 shared bridge state; transient markers stripped; malformed JSON ignored);
   - subscribes to bridge state changes from T01 shared state and emits `STATE_CHANGED` with `state` as a JSON **string** (clean state, transient markers stripped, identical echo suppressed);
   - origin mismatch/invalid messages are ignored (never applied); errors logged without leaking tokens.
2. **Context/state handling:**
   - define/confirm clean context fields consumed by sections (e.g. active project id/title, active crate id/title, selection/highlight hints) and bridge state fields emitted (active section, selected overview node, last trigger outcome/operation); use only T01 types/helpers, no ad-hoc serialization;
   - `UPDATE_CONTEXT` applies transient updates (e.g. highlight node) without persisting markers; `LOAD_CONTEXT` replaces the clean context; echo suppression prevents `STATE_CHANGED` loops from context-driven updates;
   - state survives section changes in `full` mode; in `iframe` mode no demo data is seeded and parent context is required for project/crate-specific content (empty state with guidance otherwise).
3. **Iframe lockdown wiring:** ensure the bridge shell in `iframe` mode renders only the bridge screen (no navigation/sidebar/recent items/theme pickers that break the host look-and-feel; mirror NovaCrate's `useIsEmbedded`/`Nav` behaviour where applicable), while `full` mode stays standalone.
4. **Mock parent harness + e2e tests** (adapted from NovaCrate's `vendor/novacrate/app/test/iframe/page.test.tsx` and `vendor/novacrate/tests/e2e/iframe-integration.test.ts`, enabled by the test build flag or equivalent T01 mechanism):
   - parent harness page with context JSON input, Load context/Update context buttons, state message log, and `<iframe src="/bridge/iframe">`; start from NovaCrate's harness page and adapt it to the context/state contract;
   - Playwright/integration test (adapted from `vendor/novacrate/tests/e2e/iframe-integration.test.ts`): iframe loads with `IFRAME_TARGET_ORIGIN` set → bridge emits `READY` → parent sends `LOAD_CONTEXT` → bridge applies context (assert visible) → bridge emits `STATE_CHANGED` on navigation/selection → `UPDATE_CONTEXT` highlight applied → echo suppressed; assert outgoing target origin is explicit and messages from a mismatched origin are ignored (unit-level test where e2e origin control is impractical);
   - unit tests for schema validation, origin/target-origin resolution, clean/strip/echo helpers, `READY`-once behaviour, invalid JSON ignored, no `'*'` postMessage (e.g. spy assertion), missing env in iframe mode fails loudly.

## Acceptance Criteria
- [ ] In `iframe` mode the bridge emits `READY` once with `bridgeVersion` and `messageInterfaceVersion: 1`, accepts `LOAD_CONTEXT`/`UPDATE_CONTEXT` (JSON-string `context`) only when schema-valid and `event.origin === targetOrigin`, and emits `STATE_CHANGED` (JSON-string `state`) on bridge state changes.
- [ ] Outgoing `postMessage` always uses the explicit target origin from `NEXT_PUBLIC_IFRAME_TARGET_ORIGIN` (never `'*'`); a missing target origin in iframe mode fails loudly; mismatched origins and invalid messages are ignored.
- [ ] Identical echoes are suppressed and transient highlight markers are stripped from emitted `STATE_CHANGED`; `UPDATE_CONTEXT` highlights do not persist in stored state; no demo data is seeded.
- [ ] `iframe` mode is locked down to the bridge screen (no navigation/sidebar/recent items) while `full` mode remains standalone; the shell uses the T01 design system in both modes.
- [ ] Mock parent harness and automated tests prove the end-to-end handshake/context/state flow (ready → load context → state changed → update context/highlight/echo) and origin/target-origin rules; app typecheck/unit/build/e2e green without external network.
- [ ] NovaCrate messenger/schema/origin/test artefacts from the pinned `infrastructure/pigeon/vendor/novacrate` submodule are reused wherever possible; any re-implementation is recorded in this card with the reason.
- [ ] Parallel contract maintained: contract compatible with T06's `TheEdoBridge.vue` and T01 `docs/edo-bridge-iframe-contract.md`; no edits to T01 shared schema/types or T02/T03/T04/T06 files without escalation; contract gaps escalated to T01/T07 and recorded.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-013-edo-bridge-iframe-app]]
- **Depends on:** [[PIGEON-013-T01-bridge-iframe-app-foundation]].
- **Coordinates:** [[PIGEON-013-T06-edo-vue-bridge-embed]] (parent-side counterpart; shared message/context contract), [[PIGEON-013-T02-bridge-overview-anchor-ui]], [[PIGEON-013-T03-bridge-communication-model-impulses-ui]], [[PIGEON-013-T04-bridge-triggers-ui]] (state fields emitted), [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]] (e2e/live smoke, contract finalisation).

## Technical Context & Resources
- **Write scope:** new messenger/provider/iframe-lockdown wiring and mock parent harness/tests under `infrastructure/pigeon/bridge-ui/` (e.g. `components/iframe-messenger.tsx`, `components/providers/*`, `app/test/iframe/*`, `tests/e2e/*`, unit tests), this card's Activity Log.
- **References:** pinned submodule `infrastructure/pigeon/vendor/novacrate` (`https://github.com/kit-data-manager/NovaCrate.git`, tag `v1.14.2`; `git -C infrastructure/pigeon submodule update --init`; keep read-only and reuse where possible) — `components/iframe-messenger.tsx`, `components/providers/{in-editor,persistence-provider}.tsx`, `lib/hooks/hooks.ts`, `lib/persistence/iframe/{iframe-messages.ts,IFramePersistenceService.ts}`, `docs/iframe-interface.md`, `app/test/iframe/page.test.tsx`, `tests/e2e/iframe-integration.test.ts`; T01 `docs/edo-bridge-iframe-contract.md` and shared state/helpers; EDO Vue `frontend/vue-frontend/src/components/TheEditor.vue`.
- **Validation partner:** T06 confirms the parent-side flow against this messenger; T07 records live/e2e evidence and finalises the contract doc.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-013-edo-bridge-iframe-app]].
- *2026-12-19 (reuse):* Reuse NovaCrate's iframe messenger, schemas, origin handling and test harness from the pinned `infrastructure/pigeon/vendor/novacrate` submodule wherever possible and record deviations.
