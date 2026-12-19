---
id: "PIGEON-012 — NovaCrate RO-Crate display: render every RO-Crate through a running NovaCrate instance (Vue TheEditor.vue parity)"
type: task
priority: high
assignee: "@me"
status: done
story: "[[CF3-002-NovaCrate]]"
feature: "[[FEAT-005-novacrate-editing]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3–4 — RO-Crate Curation / NovaCrate editing)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/012
  - novacrate
  - ro-crate
  - iframe
  - display
  - phase-3
  - phase-4
---

> **Trigger:** user directive 2026-12-19 — "in pigeon, if you should display an ro-crate use a running instance of novacrate to represent it. you can imitate the vue user interface." This realises [[Pigeon Context Map]] §9 decision 8 (NovaCrate embedded WebView; edits return over the iFrame interface) and step 10 of the feasibility workflow ([[Steward-Workflow-and-Pigeon]]), complementing [[PIGEON-007-steward-workflow-first-slice]] (step 10 panel) and [[PIGEON-010-round-trip-ro-crate]] (whose crate detail surfaces must display RO-Crates the same way).

# [[PIGEON-012-novacrate-ro-crate-display]] — NovaCrate RO-Crate display

## Business Context
> **As a** data steward / researcher using Pigeon
> **I want** every RO-Crate displayed in Pigeon — the project crate today, round-trip crates and future workflow crates once available — to be represented by a running NovaCrate instance embedded in Pigeon with the same handshake and UI patterns as the EDO Vue frontend, and an explicit unavailable state when NovaCrate is not running
> **So that** I review and edit real RO-Crate content in the authoritative editor instead of raw JSON, with edits flowing back into Pigeon's crate/publish flow, while Pigeon keeps starting independently of any EDO part.

## Definition of record
- **Display rule (2026-12-19):** every RO-Crate display in Pigeon uses a **running NovaCrate instance** as its representation. Raw JSON may remain only as a clearly secondary/diagnostic view, never the primary/default representation. No bundled or demo crate data.
- **Contract of record:** NovaCrate iFrame interface v1 (`NovaCrate docs/iframe-interface.md`) as implemented by `frontend/vue-frontend/src/components/TheEditor.vue`:

| Direction | Message | Rule |
|---|---|---|
| NovaCrate → parent | `{ source: "novacrate", type: "READY", ... }` | Mark editor ready; only then send `LOAD_CRATE`. |
| parent → NovaCrate | `{ target: "novacrate", type: "LOAD_CRATE", metadata: "<json string>" }` | Target origin = NovaCrate origin derived from the configured URL; metadata is a JSON **string**. |
| parent → NovaCrate | `{ target: "novacrate", type: "UPDATE_CRATE", metadata: "<json string>" }` | Used for transient highlight markers; payload always built from clean metadata; markers never committed. |
| NovaCrate → parent | `{ source: "novacrate", type: "CRATE_CHANGED", metadata: "<json string>" }` | Parse metadata string, strip transient highlight markers, ignore identical echo, update the edited crate / dirty state. |

- **Origin validation:** parent accepts messages only from the configured NovaCrate origin (`event.origin === crateOrigin`, derived from the configured URL), ignoring payloads whose `source` is not `"novacrate"`.
- **Running instance requirement:** NovaCrate must be a **self-hosted instance with iframe mode enabled** — the official hosted instance disables iframe integration. NovaCrate bakes exactly one parent origin (`IFRAME_TARGET_ORIGIN` build arg), so Pigeon uses its **own dedicated instance** `novacrate-pigeon` (root `docker-compose.yml`, pinned `v1.14.2`, `IFRAME_TARGET_ORIGIN: "http://127.0.0.1:5174"`, host port `3001`), separate from the shared `novacrate` service on `3000` that targets the EDO Vue frontend origin `http://localhost:5173`. When the embedded instance is not running, Pigeon auto-starts `novacrate-pigeon` via the authoritative EDO runtime tooling (`edo_infra` bridge) and polls until ready or degrades explicitly (T07).
- **Default configuration:** Pigeon's URL defaults to its owned instance `http://127.0.0.1:3001/editor/iframe/entities` (a bare origin such as `http://127.0.0.1:3001` normalizes to the iframe route), with parent origin `http://127.0.0.1:5174`; configurable via `PIGEON_NOVACRATE_URL` and `PIGEON_NOVACRATE_PARENT_ORIGIN`. Autostart keys: `PIGEON_NOVACRATE_AUTO_START=true`, `PIGEON_NOVACRATE_COMPONENT=novacrate-pigeon`, `PIGEON_NOVACRATE_START_TIMEOUT_MS=30000`. Vue's `http://localhost:3000/editor/iframe/entities` remains the historical/contract reference (shared instance for EDO Vue).
- **UX parity scope:** imitate the Vue display toolbar/status concepts — title, ready/connecting chip, source chip, unsaved-edit indicator, active crate label, **Load crate**, **Reload**, **Open standalone**, empty-state overlay while the iframe stays mounted, error notice, iframe fills the panel, clipboard `allow` — **not** socket-ux-specific Commit/If-Match/OCC conflict UI; Pigeon's publish flow stays `EditorPort` / `PublishProjectUseCase`. `UPDATE_CRATE` / transient highlight support is retained as a reusable capability (`highlightEntity` equivalent) without committing markers.
- **Edits return to Pigeon:** `CRATE_CHANGED` metadata becomes the edited RO-Crate (feeding `EditorPort.getEditedCrate()` and publish/validation); echo suppression and highlight-marker stripping mirror Vue.
- **Degradation:** no running NovaCrate → explicit unavailable state with the authoritative reason, Pigeon starts and all other features keep working; never silently fake a crate display or fall back to raw JSON as the primary view.

## Current state (verified 2026-12-19, code)

### Vue frontend — the contract and UI to imitate
- `frontend/vue-frontend/src/lib/settings.ts`: `DEFAULT_SETTINGS.novaCrateUrl = "http://localhost:3000/editor/iframe/entities"`; comment: must be a self-hosted instance with iframe mode enabled — the official instance has iframe integration disabled.
- `frontend/vue-frontend/src/components/TheEditor.vue`:
  - `<iframe :src="novaCrateUrl" allow="clipboard-read; clipboard-write" frameborder="0">` fills the panel; iframe stays mounted when no crate is selected (empty-state overlay covers it) so the `READY` handshake still works once a crate is picked; no demo data.
  - `onMessage`: requires `event.origin === crateOrigin` (from `new URL(novaCrateUrl).origin`) and `data.source === "novacrate"`; `READY` sets ready and posts the active crate; `CRATE_CHANGED` parses the JSON string, strips transient highlight markers (`stripHighlights`), ignores identical echo, updates `currentCrate` and marks OCC dirty.
  - `postCrate()`: only when an active crate exists and editor is ready; sends `{target: "novacrate", type: "LOAD_CRATE", metadata: JSON.stringify(...)}` to `crateOrigin`.
  - `postUpdateCrate()`: sends `UPDATE_CRATE` with metadata built from clean `currentCrate.metadata`; `highlightEntity(id)` exposed via `defineExpose`, markers never stored.
  - `reload()` resets `ready` and bumps `iframeKey` to remount; `openExternal()` opens `novaCrateUrl.replace(/\/editor\/iframe.*$/, "/editor")` in a new tab.
  - Toolbar: title "NovaCrate — RO-Crate editor", ready/connecting chip, source chip, unsaved-edits chip, active crate label, Commit (socket-ux OCC, If-Match), **Load crate**, **Reload**, **Open standalone**; error notice and stale/conflict dialogs.
- Root `docker-compose.yml` `novacrate` service: build context `https://github.com/kit-data-manager/NovaCrate.git#v1.14.2`, build arg `IFRAME_TARGET_ORIGIN: "http://localhost:5173"`; host port `3000`.

### Pigeon desktop — current direct-load WebView, not the Vue contract
- `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/MainController.java`:
  - has JavaFX `WebView webView` + `WebEngine webEngine` and `String novaCrateUrl`; `setupNova()` calls `webEngine.load(novaCrateUrl)` directly; `setNovaCrateUrl(String)` reloads only when `webEngine` exists.
  - `onProjectSelected(Project)` puts `crate.getMetadataGraph().toPrettyString()` into `txtMetadataRecord` and calls `refreshNovaCrate(jsonMetadata)`.
  - `refreshNovaCrate(String json)` injects `window.postMessage({target:'novacrate', type:'LOAD_CRATE', metadata: <ad-hoc-escaped>}, '*')` via `webEngine.executeScript(...)` (only escapes backslash, single quote, newline). No `READY` wait, no origin validation, no `CRATE_CHANGED`, no `UPDATE_CRATE`, no availability check, no host iframe parent, wildcard target origin.
  - `getTxtMetadataRecord()` exposes the JSON `TextArea`; `disposeBrowser()` loads `about:blank`.
- `infrastructure/pigeon/src/main/resources/main_view_pigeon.fxml`: `WebView fx:id="webView"` labelled "Visual Editor (NovaCrate)" and separate `TextArea fx:id="txtMetadataRecord"` tab; `editorView` hidden until a project is selected, `emptyStateView` shown initially.
- `infrastructure/pigeon/src/main/java/edu/kit/iai/PigeonApplication.java`: `controller.setNovaCrateUrl(config.getNovaCrate().getUrl())`; `new NovaCrateEditorAdapter(controller.getTxtMetadataRecord(), serializer)` passed as `EditorPort`.
- `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/NovaCrateEditorAdapter.java`: implements `EditorPort` over the JavaFX `TextArea`; `getEditedCrate()` returns `currentCrate` (the `updateMetadata` call is commented out) and `hasValidContent()` is `!textArea.getText().isBlank()` — not actual NovaCrate editing.
- `EditorPort` (`application/ports/EditorPort.java`): `openInEditor(RoCrate)`, `getEditedCrate()`, `hasValidContent()`; `RoCrate` supports `updateMetadata(JsonNode)` and `RoCrateSerializer.deserialize(projectId, json)` already exists.
- Local bridge stub: `src/main/resources/www/index.html` ("NovaCrate Internal Bridge", `window.importCrate`) plus `pigeon_style.css`/`hmc_style.css`; not a real host wrapper.

### Configuration and REST baseline
- `AppConfig.DEFAULT_NOVACRATE_URL = "http://localhost:3000"`; `src/main/resources/application.properties` has `pigeon.novacrate.url=${PIGEON_NOVACRATE_URL:http://localhost:3000}` (missing the `/editor/iframe/entities` route); README config table documents the same.
- Pigeon REST baseline ([[Pigeon Context Map]] §9 decision 13): `/api/v1`, bearer auth (`ApiAuthFilter`), CORS (`ApiWebConfiguration`), RFC 9457 problem details (`ApiExceptionHandler`/`ApiProblems`); no NovaCrate embed/availability endpoint exists yet.

### Boundaries and related scope
- Pigeon is an out-of-band operator and starts independently of socket-ux/NovaCrate/any EDO part ([[Pigeon Context Map]] §9 decision 4); long-running work must run off the JavaFX Application Thread (decision 13 baseline; existing background-runner pattern).
- [[Pigeon Context Map]] §6 records "NovaCrate embedded WebView + iFrame edit return still open"; §5 step 10 is "JSON editor + WebView push"; [[PIGEON-007-steward-workflow-first-slice]] keeps interim JSON editing + `LOAD_CRATE` push for step 10 and defers edit return; PIGEON-012 realises the decided target.
- [[PIGEON-010-round-trip-ro-crate]] keeps round-trip crate types/ports separate from project `RoCrate`; its desktop task T06 must reuse PIGEON-012's display abstraction for round-trip crate surfaces without mixing the two paths.
- **Key technical gap to resolve:** JavaFX `WebView` is a leaf browser view, not a parent page with a native `<iframe>` parent; the current code bypasses the iframe contract by injecting `postMessage` inside the NovaCrate page with `'*'`. Imitating Vue requires a local host HTML page with an `<iframe>` (or a verified equivalent bridge) plus an origin strategy compatible with NovaCrate's baked `IFRAME_TARGET_ORIGIN`. This must be verified against a running NovaCrate instance and documented — never assumed.

## Scope
1. **Single display rule and reusable abstraction.** Define one Pigeon display contract/component that renders any RO-Crate through a running NovaCrate instance and is reusable by the project crate screen, PIGEON-010 round-trip crate surfaces, and future workflow panels. Keep raw JSON only as a secondary/diagnostic view; no demo data.
2. **Vue `TheEditor.vue` contract and UI parity.** Configurable NovaCrate URL defaulting to Pigeon's owned instance `http://127.0.0.1:3001/editor/iframe/entities` (self-hosted instance with iframe mode, parent origin `http://127.0.0.1:5174`); `READY`-gated `LOAD_CRATE`/`UPDATE_CRATE` with JSON-string metadata; origin validation (`event.origin === crateOrigin`, `source === "novacrate"`); `CRATE_CHANGED` ingestion with highlight-marker stripping and identical-echo suppression; reload (remount), Load crate, Open standalone (`/editor/iframe.*` → `/editor`), empty-state overlay while the editor stays mounted, ready/connecting/source/unsaved status chips, error notice, iframe fills the panel, clipboard capability; transient highlight capability exposed without committing markers; socket-ux OCC/Commit UI not duplicated.
3. **JavaFX host bridge.** Build a reusable JavaFX WebView host component that imitates the Vue parent page (local host HTML wrapper with `<iframe>`, or a verified equivalent) and bridges the iframe protocol to Java; verify the parent-origin/handshake strategy against a running NovaCrate instance and document any `IFRAME_TARGET_ORIGIN`/configuration requirement. All UI updates stay on the JavaFX Application Thread; availability probing and any long-running work run off it.
4. **Embed configuration and availability/degradation.** Ports + adapter resolve the normalized iframe URL, crate origin, external editor URL, optional parent origin and a bounded out-of-band probe with explicit `available=false` + reason when NovaCrate is absent/unreachable. When enabled, the desktop auto-starts its own `novacrate-pigeon` instance via the authoritative EDO runtime tooling (`RuntimePort` / `edo_infra` bridge) and polls until ready or the start timeout elapses. Pigeon starts and other features work without NovaCrate; the crate surface shows the explicit unavailable state with guidance; no silent fake crate display.
5. **Integration surfaces.**
   - Desktop project crate screen: NovaCrate becomes the primary representation; JSON `TextArea` demoted to secondary diagnostic or removed from the display path; `NovaCrateEditorAdapter`/`EditorPort` wired to return `CRATE_CHANGED` edits so publish/validation uses them; reusable hook documented for PIGEON-010-T06 round-trip crate detail and future panels.
   - Headless REST: expose the embed descriptor/availability over the shared use case with the existing auth/CORS/problem-detail baseline and OpenAPI documentation.
6. **Boundaries.** Pigeon embeds and controls the running instance; no reimplementation of NovaCrate editor UX or RO-Crate editing semantics in Pigeon ([[Pigeon Context Map]] §3 ACL, §9 decision 8); round-trip crate types stay separate from project `RoCrate` (PIGEON-010 decision); no bus membership/out-of-band (decision 4); desktop and REST share use cases (no desktop HTTP call to its own REST API).
7. **Tests and docs.** Domain/use-case tests with fake ports; normalization/origin/availability adapter tests with a local stub HTTP server; JavaFX bridge/state tests and a mock NovaCrate contract page where feasible; REST contract tests; degradation tests with NovaCrate absent; live smoke with a running and an absent NovaCrate recorded in the integration task; README/`.env.example`/`docs/openapi.yaml` updated; full Pigeon suite green.

## Task decomposition (parallel friendly)

T01 is the **serial foundation** (domain types, ports, use cases, config keys, presentation contract interfaces and the documented iframe/message contract). Once T01 lands, **T02–T05 are independent and can run in parallel** by separate agents on disjoint files, each validating its own surface against the T01 contract. T03 additionally performs the live origin/handshake verification against a running NovaCrate and records the chosen host strategy. T06 integrates docs, degradation and end-to-end validation after T02–T05; T07 (own dedicated `novacrate-pigeon` instance + desktop auto-start) lands alongside T06 as a wave-2 integration task.

| Task | Deliverable (disjoint write scope) | Depends on | Wave |
|---|---|---|---|
| [[PIGEON-012-T01-novacrate-display-contract-foundation]] | Domain types, `NovaCrateEmbedPort` + use case, config keys (`pigeon.novacrate.*`), presentation contract interfaces/state enum, `docs/novacrate-iframe-contract.md`, unit tests with fakes. | — | 0 (serial) |
| [[PIGEON-012-T02-novacrate-availability-embed-config]] | `NovaCrateEmbedAdapter` in `infrastructure/novacrate/`: URL normalization, origin/external URL, bounded out-of-band HTTP probe, explicit unavailable reason; tests with local stub HTTP server. | T01 | 1 (parallel) |
| [[PIGEON-012-T03-novacrate-webview-bridge-host]] | Reusable JavaFX WebView host + local host wrapper HTML/JS mimicking `TheEditor.vue`: READY/LOAD_CRATE/UPDATE_CRATE/CRATE_CHANGED, origin check, echo/highlight handling, toolbar/empty/unavailable states; live handshake/origin verification findings; tests/mock page. | T01 | 1 (parallel) |
| [[PIGEON-012-T04-desktop-crate-display-integration]] | `MainController`/FXML/`PigeonApplication`/`NovaCrateEditorAdapter` integration: NovaCrate primary, JSON diagnostic only, `EditorPort` edit return, unavailable state, reusable hook for PIGEON-010-T06; wiring tests. | T01 | 1 (parallel) |
| [[PIGEON-012-T05-novacrate-embed-rest-descriptor]] | New REST controller/DTO/tests under `/api/v1/novacrate/embed` over the shared use case with auth/CORS/problem mapping + OpenAPI section. | T01 | 1 (parallel) |
| [[PIGEON-012-T06-novacrate-docs-degradation-e2e]] | README/`.env.example`/OpenAPI finalisation; degradation guarantees; end-to-end/integration tests; live smoke with running and absent NovaCrate; full-suite cross-validation gate. | T02–T05 | 2 |
| [[PIGEON-012-T07-novacrate-owned-instance-autostart]] | Dedicated `novacrate-pigeon` compose service (port `3001`, `IFRAME_TARGET_ORIGIN=http://127.0.0.1:5174`), runtime stack/bridge support, config keys, `EnsureNovaCrateEmbedUseCase` desktop auto-start via `RuntimePort`/`edo_infra`, tests and live stop/start smoke. | T01–T04 | 2 (parallel/integration with T06) |

Cross-validation rule (agent workflow): parallel agents validate each other's work against the T01 contract before T06 integration; T03's origin/handshake findings are binding input for T06 documentation and live validation; T06 is the final gate that runs the full Pigeon suite and records the end-to-end evidence.

## Done Means…
- Selecting a project in Pigeon displays its RO-Crate in a running NovaCrate instance embedded in the desktop shell; raw JSON is no longer the primary representation (secondary/diagnostic only), and no demo data is shown.
- The embedded editor matches the Vue `TheEditor.vue` contract: `READY`-gated `LOAD_CRATE`/`UPDATE_CRATE` with JSON-string metadata, origin validation, `CRATE_CHANGED` edit return with highlight stripping and echo suppression, reload/Load crate/Open standalone, empty state with editor mounted, ready/connecting/source/unsaved status, error notice, and explicit unavailable state with reason when NovaCrate is not running.
- Edits made in NovaCrate return to Pigeon's edited RO-Crate and are used by validation/publish (`EditorPort.getEditedCrate()`), with transient highlight markers never committed.
- The display abstraction is reusable by other RO-Crate surfaces (documented hook for PIGEON-010-T06 round-trip crates and future workflow panels) and the headless REST API exposes the NovaCrate embed descriptor/availability with auth/CORS/problem-detail parity.
- The host wrapper/origin strategy and any `IFRAME_TARGET_ORIGIN` requirement are verified against a running self-hosted NovaCrate instance and documented; absent NovaCrate yields explicit degradation while Pigeon starts and other features keep working.
- Pigeon uses its own NovaCrate instance (`novacrate-pigeon`, port `3001`, parent origin `http://127.0.0.1:5174`) and automatically starts it via the authoritative runtime tooling when it is not running, polling until ready or degrading explicitly with reason/guidance.
- Tests are green (unit, bridge/state, REST contract, degradation, integration) and README/`.env.example`/`docs/openapi.yaml` are updated; full suite `mvn -o -q -f infrastructure/pigeon/pom.xml test` passes.

## Notes / Decisions
- **Decision (2026-12-19):** every RO-Crate display in Pigeon uses a running NovaCrate instance as its representation; the Vue frontend `TheEditor.vue` and NovaCrate iFrame interface v1 are the contract of record. Because NovaCrate bakes a single `IFRAME_TARGET_ORIGIN`, Pigeon runs its own `novacrate-pigeon` instance (host port `3001`, `IFRAME_TARGET_ORIGIN=http://127.0.0.1:5174`) while the shared `novacrate` on `3000` continues serving the EDO Vue frontend (`http://localhost:5173`); Pigeon defaults to `http://127.0.0.1:3001/editor/iframe/entities` with parent origin `http://127.0.0.1:5174`.
- **Decision (2026-12-19):** raw JSON is at most a secondary/diagnostic view, never the default representation; no bundled/demo data; empty state overlays the still-mounted editor so the `READY` handshake can complete.
- **Decision (2026-12-19):** imitate Vue's display/embed UX and protocol, but do not duplicate socket-ux OCC/Commit/If-Match conflict handling; Pigeon's publish path remains `EditorPort`/`PublishProjectUseCase`; `UPDATE_CRATE`/highlight support is exposed as a reusable capability without committing markers.
- **Decision (2026-12-19):** Pigeon starts its own NovaCrate instance when it is not running (desktop auto-start via `RuntimePort`/`edo_infra`, configurable with `PIGEON_NOVACRATE_AUTO_START`/`PIGEON_NOVACRATE_COMPONENT`/`PIGEON_NOVACRATE_START_TIMEOUT_MS`, polled off the FX thread); degradation remains explicit if start fails or times out. The REST `GET /api/v1/novacrate/embed` stays read-only (no auto-start side effect; headless clients can use the existing runtime control endpoint).
- **Decision (2026-12-19):** Pigeon embeds and controls the running NovaCrate instance only; no NovaCrate editor/RO-Crate editing logic is reimplemented in Pigeon ([[Pigeon Context Map]] §3, §9 decision 8).
- **Decision (2026-12-19):** Pigeon remains an out-of-band operator and starts independently of NovaCrate/any EDO part (decision 4); availability is probed out-of-band with a bounded timeout, surfaces an explicit `available=false` + reason, and never silently fabricates a crate display or blocks startup.
- **Technical verification required (T03/T06):** the current Pigeon WebView loads NovaCrate directly and posts `window.postMessage(..., '*')`; JavaFX has no native iframe parent. The chosen host wrapper (local HTML with `<iframe>` or verified equivalent) and its parent-origin alignment with NovaCrate's baked `IFRAME_TARGET_ORIGIN` must be verified against a running instance and documented; do not assume `http://localhost:5173` works and do not silently use wildcard origins.
- **Decision (2026-12-19):** round-trip crate types and project `RoCrate` stay separate (PIGEON-010 decision); PIGEON-012 provides the reusable display abstraction/hook only; coordinate with [[PIGEON-010-T06-roundtrip-crate-desktop-ui]] to avoid overlapping desktop write scope.
- **Decision (2026-12-19):** long-running work runs off the JavaFX Application Thread; desktop and REST share the same use cases/ports (decision 13 baseline; no desktop-to-REST HTTP call).

## Traceability
- [[CF3-002-NovaCrate]] · [[FEAT-005-novacrate-editing]] · [[10_NovaCrate]]
- [[Pigeon Context Map]] §2 (context 5 · RO-Crate Curation), §3 (Pigeon ↔ NovaCrate ACL), §5 (step 10), §6 (implementation status), §7 (Phase 3–4), §9 decisions 4, 8, 13 · [[Pigeon DDD]] · [[Steward-Workflow-and-Pigeon]] step 10.
- Related cards: [[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-009-embedded-questionary-wizard]] (analogous embedded UI + degradation pattern), [[PIGEON-010-round-trip-ro-crate]], [[PIGEON-010-T06-roundtrip-crate-desktop-ui]], [[PIGEON-002-config-credentials-hygiene]], [[PIGEON-001-headless-rest-backend]], [[PIGEON-011-edo-bridge]].
- Code/docs (Vue): `frontend/vue-frontend/src/components/TheEditor.vue`, `frontend/vue-frontend/src/lib/settings.ts`, `frontend/vue-frontend/README.md` §NovaCrate (CF3).
- Code/docs (Pigeon): `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/MainController.java`, `src/main/resources/main_view_pigeon.fxml`, `PigeonApplication.java`, `infrastructure/NovaCrateEditorAdapter.java`, `application/ports/EditorPort.java`, `domain/RoCrate.java`, `infrastructure/RoCrateSerializer.java`, `infrastructure/AppConfig.java`, `src/main/resources/application.properties`, `src/main/resources/www/index.html`, `infrastructure/pigeon/README.md`.
- Running instance: root `docker-compose.yml` `novacrate-pigeon` service (`kit-data-manager/NovaCrate#v1.14.2`, `IFRAME_TARGET_ORIGIN=http://127.0.0.1:5174`, host port `3001`) for Pigeon; shared `novacrate` service on `3000` with `IFRAME_TARGET_ORIGIN=http://localhost:5173` remains for EDO Vue; upstream `NovaCrate docs/iframe-interface.md`.
