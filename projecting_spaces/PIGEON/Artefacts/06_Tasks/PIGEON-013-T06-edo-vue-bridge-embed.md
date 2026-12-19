---
id: "PIGEON-013-T06 — EDO Vue bridge embed: edoBridgeUrl setting, TheEdoBridge.vue, /bridge route and navigation (TheEditor.vue parity)"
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
  - vue
  - embedding
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-013-edo-bridge-iframe-app]]. Wave 1, parallel with T02–T05 after T01; write scope is the EDO Vue frontend embed (settings, `TheEdoBridge.vue`, router/navigation, tests) and card only.

# [[PIGEON-013-T06-edo-vue-bridge-embed]] — EDO Vue bridge embed

## Business Context
> **As a** data steward using the EDO Vue frontend
> **I want** the EDO Bridge web app embedded in an `<iframe>` inside EDO exactly the way EDO embeds NovaCrate — configurable endpoint setting, origin-validated handshake, `READY` gating, reload/Open standalone, empty-state overlay, status chips and error notice
> **So that** EDO can host the bridge (the PIGEON-011 EDO Bridge screen) with the same look and feel and embedding conventions as NovaCrate, without coupling EDO to Pigeon's internals, reusing NovaCrate's existing `TheEditor.vue` helpers/patterns and parent-side iframe contract/test material from the pinned `vendor/novacrate` submodule wherever possible.

## Current state (verified 2026-12-19, code)
- **NovaCrate reuse source:** pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`v1.14.2`; keep read-only, reuse/adapt directly where possible) — reuse/adapt existing `TheEditor.vue` helpers/patterns and NovaCrate's parent-side iframe semantics/test harness from `vendor/novacrate/components/iframe-messenger.tsx`, `vendor/novacrate/lib/persistence/iframe/iframe-messages.ts`, `vendor/novacrate/docs/iframe-interface.md` and `vendor/novacrate/app/test/iframe/page.test.tsx` instead of re-creating them.
- **Reference embed (`TheEditor.vue`)** — `frontend/vue-frontend/src/components/TheEditor.vue`: `novaCrateUrl = computed(() => loadSettings().novaCrateUrl)`, `iframeKey`, `ready`, `activeCrate`, `crateOrigin = new URL(novaCrateUrl).origin`; `onMessage` requires `event.origin === crateOrigin && data.source === "novacrate"`; `READY` → `ready = true` and `postCrate()`; `CRATE_CHANGED` parses the JSON string, `stripHighlights`, ignores identical echo, updates `currentCrate`, marks dirty; `postCrate()` sends `{ target: "novacrate", type: "LOAD_CRATE", metadata: JSON.stringify(activeCrate) }` to `crateOrigin`; `postUpdateCrate()` sends `UPDATE_CRATE` built from clean metadata; `reload()` resets `ready` + bumps `iframeKey`; `openExternal()` opens `novaCrateUrl.replace(/\/editor\/iframe.*$/, "/editor")` in a new tab; `watch(novaCrateUrl, reload)` and `watch(activeCrate, ...)`; toolbar title "NovaCrate — RO-Crate editor", ready/connecting chip, source/unsaved chips, active crate label, Commit/Load crate/Reload/Open standalone buttons; `v-alert`s; template iframe `allow="clipboard-read; clipboard-write" frameborder="0"`, fill-panel CSS; empty-state overlay `v-if="!activeCrate"` while the iframe stays mounted; `embedded?: boolean` prop.
- **Settings:** `frontend/vue-frontend/src/lib/settings.ts` — `EdoSettings` (`role`, `novaCrateUrl` default `http://localhost:3000/editor/iframe/entities`, `busBridgeUrl`, `socketUxUrl`, `busPinned`); `DEFAULT_SETTINGS`; localStorage key `edo-settings`; `readStored()` merges stored values over defaults; `loadSettings()`, `saveSettings()`, reactive `settingsState`. `frontend/vue-frontend/src/components/TheSettings.vue` line 81: `v-model="settingsState.novaCrateUrl"` in the "Endpoints" card (label "NovaCrate editor URL (CF3, iframe mode)").
- **Router/nav:** `frontend/vue-frontend/src/router/index.ts` — `/editor` → `TheEditor.vue`; role-gated routes use `meta: { minRole: ... }` with `roleMeets(effectiveRole(...))` (e.g. `/databus` `minRole: 'steward'`). `frontend/vue-frontend/src/views/ProjectCcaView.vue` and `ProjectFepView.vue` use `<TheEditor embedded />` in workspace tabs.
- **Bridge side (T05, parallel):** implements `READY` once (`{ source: "edo-bridge", type: "READY", bridgeVersion, messageInterfaceVersion: 1 }`), accepts `LOAD_CONTEXT`/`UPDATE_CONTEXT` (`{ target: "edo-bridge", type, context: "<json string>" }`), emits `STATE_CHANGED` (`{ source: "edo-bridge", type, state: "<json string>" }`); inbound origin validation + explicit target origin; default bridge embed URL `http://localhost:3010/bridge/iframe`, standalone `/bridge`; build-time `IFRAME_TARGET_ORIGIN` default `http://localhost:5173` (EDO Vite dev origin). Contract: `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md` (T01).
- **Repository caution:** `frontend/vue-frontend` is a nested git repository/submodule; make minimal surgical edits; keep existing tests green.

## Scope
1. **Settings:** add `edoBridgeUrl: string` to `EdoSettings` and `DEFAULT_SETTINGS` (`"http://localhost:3010/bridge/iframe"`) in `src/lib/settings.ts` (existing `readStored()` merge handles old stored settings); add a settings field in `TheSettings.vue` "Endpoints" card next to `novaCrateUrl` (label e.g. "EDO Bridge URL (iframe mode)", hint with default and self-hosted/bridge-app requirement); keep `saveSettings()`/localStorage behaviour intact.
2. **`src/components/TheEdoBridge.vue`** modelled on `TheEditor.vue` (reuse/adapt `TheEditor.vue` helpers, watchers, CSS and patterns wherever possible, and align message semantics with NovaCrate's `vendor/novacrate/components/iframe-messenger.tsx` + `vendor/novacrate/lib/persistence/iframe/iframe-messages.ts`):
   - `bridgeUrl = computed(() => loadSettings().edoBridgeUrl)`, `bridgeOrigin = computed(() => new URL(bridgeUrl.value).origin)`, `iframeKey`, `ready`, `iframeRef`; `embedded?: boolean` prop; iframe `:src="bridgeUrl"` `allow="clipboard-read; clipboard-write"` `frameborder="0"` filling the panel (fill-panel CSS); `iframeKey` remount on reload;
   - `onMessage`: require `event.origin === bridgeOrigin.value` and `data.source === "edo-bridge"`; `READY` → `ready = true` and push clean context via `LOAD_CONTEXT` (JSON string, only when `ready`); `STATE_CHANGED` → parse JSON string, strip transient markers, ignore identical echo, update local bridge state (e.g. active section/selection/last outcome), surface error state;
   - `postContext()` → `{ target: "edo-bridge", type: "LOAD_CONTEXT", context: JSON.stringify(cleanContext) }` sent to `bridgeOrigin.value`; `postUpdateContext()`/watch → `UPDATE_CONTEXT` with clean context (transient highlight hints only, never persisted); watch `bridgeUrl` → reload; watch context changes (e.g. active project/crate/selection provided to the component, analogous to `activeCrate`) → update/load context when ready;
   - `reload()` resets `ready`, bumps `iframeKey`; `openExternal()` opens `bridgeUrl.value.replace(/\/bridge\/iframe.*$/, "/bridge")` (fallback when no `/iframe` segment) in a new tab with `noopener`;
   - toolbar/title "EDO Bridge", ready/connecting chip, context/project chip, busy/state chip (e.g. last trigger outcome/section), **Reload**, **Load context**, **Open standalone** buttons, error notice/`v-alert` for message/config errors; empty-state overlay while no context/iframe not ready, keeping the iframe mounted so `READY` handshake can complete; no demo data.
3. **Route & navigation:** add `/bridge` route in `src/router/index.ts` rendering `TheEdoBridge` (document the `minRole`, e.g. `'steward'` consistent with `/databus` diagnostics; coordinate with the existing RBAC matrix) and a navigation entry where consistent with the app shell (AppBar/nav used for `/editor`/`/databus`); optionally allow `<TheEdoBridge embedded />` in project workspace tabs following `ProjectCcaView.vue`/`ProjectFepView.vue` if it fits without disrupting them (record choice).
4. **Tests** (vitest/component tests following existing frontend test conventions and reusing NovaCrate's parent-side iframe test patterns from `vendor/novacrate` — e.g. `app/test/iframe/page.test.tsx`, `tests/e2e/iframe-integration.test.ts` — and existing `TheEditor.vue` test conventions where present): settings default/merge (`edoBridgeUrl`); `TheEdoBridge.vue` — origin validation (ignores wrong origin/source), `READY` gating (sends `LOAD_CONTEXT` only after ready), `STATE_CHANGED` JSON-string parse/highlight strip/echo suppression, `UPDATE_CONTEXT` clean payload, reload remount (`iframeKey` change), `openExternal` `/bridge/iframe` → `/bridge`, empty-state overlay while iframe stays mounted, error notice, toolbar chips/buttons; router/nav entry test where existing router tests exist; keep existing frontend tests green.
5. **Docs touchpoints:** add the `edoBridgeUrl` setting to any EDO frontend README/settings documentation that lists endpoints (if present); note the dependency on the bridge app running at the configured URL; do not document the bridge contract here (T07 finalises docs).

## Acceptance Criteria
- [ ] `edoBridgeUrl` exists in `EdoSettings`/`DEFAULT_SETTINGS` (default `http://localhost:3010/bridge/iframe`), persists in localStorage `edo-settings`, and is editable in the settings "Endpoints" card; existing stored settings still load.
- [ ] `TheEdoBridge.vue` embeds the bridge via iframe like `TheEditor.vue`: origin + `source === "edo-bridge"` validation, `READY`-gated `LOAD_CONTEXT`, `UPDATE_CONTEXT` clean transient updates, `STATE_CHANGED` JSON-string parse with transient marker stripping and identical-echo suppression, reload remount, Load context, Open standalone (`/bridge/iframe.*` → `/bridge`), empty-state overlay with iframe mounted, ready/connecting/context/busy chips, error notice, clipboard `allow`, fill-panel CSS.
- [ ] `/bridge` route + navigation entry exist (role gate documented); optional `embedded` workspace usage recorded if added; existing EDO views/routes/tests unaffected.
- [ ] No wildcard `postMessage` target origin; outgoing messages always use `bridgeOrigin`; malformed or foreign messages are ignored safely.
- [ ] Unit/component tests cover settings, origin/source validation, `READY` gating, context/state exchange, echo suppression, marker stripping, reload, Open standalone, empty state and error notice; frontend test suite green.
- [ ] NovaCrate parent-side iframe contract/test artefacts and existing `TheEditor.vue` patterns from the pinned `infrastructure/pigeon/vendor/novacrate` submodule are reused wherever possible; any re-implementation is recorded in this card with the reason.
- [ ] Parallel contract maintained: message/context shapes match T01 contract and T05 bridge messenger; any contract gap escalated to T01/T07 and recorded; no edits to unrelated EDO components or bridge app files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-013-edo-bridge-iframe-app]]
- **Depends on:** [[PIGEON-013-T01-bridge-iframe-app-foundation]] (contract); runtime handshake verified against [[PIGEON-013-T05-bridge-iframe-messenger-context]].
- **Coordinates:** [[PIGEON-013-T05-bridge-iframe-messenger-context]], [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]] (live smoke on `http://localhost:5173`), [[PIGEON-012-novacrate-ro-crate-display]] (embedding precedent).

## Technical Context & Resources
- **Write scope:** `frontend/vue-frontend/src/lib/settings.ts`, `frontend/vue-frontend/src/components/TheSettings.vue`, new `frontend/vue-frontend/src/components/TheEdoBridge.vue`, `frontend/vue-frontend/src/router/index.ts` (+ navigation component if required), new frontend tests, optional small docs touchpoint, this card's Activity Log.
- **References:** `frontend/vue-frontend/src/components/TheEditor.vue`, `src/components/TheSettings.vue` (line 81), `src/lib/settings.ts`, `src/router/index.ts`, `src/views/ProjectCcaView.vue`, `src/views/ProjectFepView.vue`, `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md`, `infrastructure/pigeon/docs/novacrate-iframe-contract.md`; pinned submodule `infrastructure/pigeon/vendor/novacrate` (`https://github.com/kit-data-manager/NovaCrate.git`, tag `v1.14.2`; `git -C infrastructure/pigeon submodule update --init`; keep read-only and reuse where possible) — `lib/persistence/iframe/iframe-messages.ts`, `components/iframe-messenger.tsx`, `docs/iframe-interface.md`, `app/test/iframe/page.test.tsx`, `tests/e2e/iframe-integration.test.ts` (message semantics parity and test harness reuse).
- **Validation partner:** T05 bridge messenger; T07 e2e/live smoke; note the frontend dev origin `http://localhost:5173` must equal the bridge build-time `IFRAME_TARGET_ORIGIN`.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-013-edo-bridge-iframe-app]].
- *2026-12-19 (reuse):* Reuse NovaCrate's parent-side iframe contract/test artefacts and existing `TheEditor.vue` patterns from the pinned `infrastructure/pigeon/vendor/novacrate` submodule wherever possible and record deviations.
