---
id: "PIGEON-012-T01 — NovaCrate RO-Crate display contract, domain/ports/use cases, config and presentation interfaces"
type: task
priority: high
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
  - ro-crate
  - contract
  - phase-3
  - phase-4
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-012-novacrate-ro-crate-display]]. This is the **serial foundation** task: every other PIGEON-012 task depends on the contract defined here and must not redefine it.

# [[PIGEON-012-T01-novacrate-display-contract-foundation]] — NovaCrate display contract foundation

## Business Context
> **As a** Pigeon developer / parallel agent
> **I want** the RO-Crate display domain types, ports, thin use cases, config keys, presentation component interfaces and iframe/message contract fixed and committed first
> **So that** the availability adapter, WebView bridge host, desktop integration and REST tasks can run independently in parallel on disjoint files without guessing each other's types or behaviour.

## Current state (verified 2026-12-19, code)
- Vue contract of record: `frontend/vue-frontend/src/components/TheEditor.vue` (message shapes in its header comment: `READY`, `LOAD_CRATE`, `UPDATE_CRATE`, `CRATE_CHANGED` — NovaCrate iFrame interface v1) and `frontend/vue-frontend/src/lib/settings.ts` (`novaCrateUrl: "http://localhost:3000/editor/iframe/entities"`; self-hosted instance with iframe mode; official instance disables iframe integration).
- Pigeon has no NovaCrate embed descriptor, availability model, use case or presentation contract: `AppConfig.NovaCrate` only holds `url` defaulting to `http://localhost:3000` (`AppConfig.DEFAULT_NOVACRATE_URL`), bound via `application.properties` `pigeon.novacrate.url=${PIGEON_NOVACRATE_URL:http://localhost:3000}`. The URL lacks the Vue iframe route.
- Existing desktop/edit boundary: `EditorPort` (`openInEditor(RoCrate)`, `getEditedCrate()`, `hasValidContent()`), implemented by `NovaCrateEditorAdapter` over a JavaFX `TextArea`; `MainController` loads the WebView URL directly and injects `window.postMessage({target:'novacrate', type:'LOAD_CRATE', metadata: ...}, '*')` with ad-hoc escaping (`refreshNovaCrate`). No `READY` wait, origin validation, `CRATE_CHANGED` ingestion, `UPDATE_CRATE`, host iframe wrapper or availability state.
- `RoCrate` (`domain/RoCrate.java`) is mutable (`updateMetadata(JsonNode)`, `hasUnsavedChanges()`, `clearDirtyFlag()`); `RoCrateSerializer.deserialize(projectId, json)` exists for parsing edited metadata.
- Root `docker-compose.yml` builds self-hosted NovaCrate `kit-data-manager/NovaCrate#v1.14.2` with `IFRAME_TARGET_ORIGIN: "http://localhost:5173"`; parent-origin alignment is a known verification risk for the host bridge.
- Pigeon conventions: immutable domain value types with static factories/`getX()`; ports in `application/ports` with typed exceptions; thin use cases in `application/usecases`; config in `infrastructure/AppConfig` with `PIGEON_*` env binding; REST baseline in `presentation/rest`; long-running work off the JavaFX Application Thread; Pigeon out-of-band/start-independent ([[Pigeon Context Map]] §9 decisions 4, 13).

## Scope
1. **Domain value types (`edu.kit.iai.domain`, immutable, null-safe, existing conventions, Javadoc for exact fields/factories):**
   - `NovaCrateEmbedDescriptor`: configured URL, normalized iframe URL, crate origin (derived from normalized URL), optional expected parent origin (for the host wrapper / `IFRAME_TARGET_ORIGIN` alignment), external editor URL (derived like Vue `openExternal`: replace `/editor/iframe.*` with `/editor`), and embedded `NovaCrateAvailability`.
   - `NovaCrateAvailability`: `available` flag, explicit non-blank `reason` when unavailable, probed URL/endpoint and optional checked-at; availability is a normal domain state, not an exception.
   - `CrateDisplay`: crate identifier, display label and `metadataJson` as a `String` matching the iframe contract (convert from `RoCrate.getMetadataGraph()` at the boundary; validate non-blank metadata), optional source label for a UI chip; do not couple to round-trip crate types.
   - `CrateDisplayUpdate`: metadata JSON string received from `CRATE_CHANGED` (and optional received-at/source metadata as needed); parsing/validation stays at the adapter/boundary.
   - URL normalisation rule fixed here (and documented): a bare scheme/host URL (e.g. `http://localhost:3000`) resolves to `http://localhost:3000/editor/iframe/entities`; an explicit path (e.g. already `/editor/iframe/entities`) is preserved. **Configured blank/invalid URL keeps the existing fail-fast startup validation** (`AppConfig.logConfiguration`/`validateUrl`; `AppConfigTest.shouldFailFastOnBlankNovaCrateUrl`); only runtime absence/unreachability of a configured NovaCrate yields `available=false` + reason. `externalEditorUrl` follows the Vue replacement rule.
2. **Port (`edu.kit.iai.application.ports`):**
   - `NovaCrateEmbedPort` with `NovaCrateEmbedDescriptor resolve()` — resolves config + availability; absence/unreachability is returned as `available=false` with reason; typed `NovaCrateEmbedException` (or existing-style base plus specific subtype) only for unexpected adapter failures, documented.
3. **Thin use case (`edu.kit.iai.application.usecases`):**
   - `GetNovaCrateEmbedUseCase.execute()` → `NovaCrateEmbedDescriptor`, pure delegation/validation with exact signature consumed by desktop (T03/T04) and REST (T05). No UI or HTTP logic in the use case.
4. **Configuration (`AppConfig.NovaCrate` + `application.properties`):**
   - `url` ↔ `PIGEON_NOVACRATE_URL` (property `pigeon.novacrate.url`), default updated to `http://localhost:3000/editor/iframe/entities`; existing config tests adjusted.
   - `probeTimeoutMs` ↔ `PIGEON_NOVACRATE_PROBE_TIMEOUT_MS` (property `pigeon.novacrate.probe-timeout-ms`, bounded positive default e.g. `1500`); invalid values fall back to the safe default with a warning (consistent with existing degraded-settings patterns and tests) rather than failing startup — document choice.
   - `parentOrigin` ↔ `PIGEON_NOVACRATE_PARENT_ORIGIN` (property `pigeon.novacrate.parent-origin`, optional/blank by default) for the local host wrapper origin / NovaCrate `IFRAME_TARGET_ORIGIN` alignment; documented as verification-dependent input for T03/T06.
5. **Presentation contract interfaces (`edu.kit.iai.presentation.novacrate`, interfaces/enum only — no UI implementation):**
   - `NovaCrateDisplayState` enum: `CONNECTING`, `READY`, `UNAVAILABLE`, `ERROR` (exact values documented; no crate-selected is an overlay concern, not a separate state).
   - `NovaCrateDisplayListener`: state changes (with reason) and `CRATE_CHANGED` updates (`CrateDisplayUpdate`); optional error notification; exact signatures documented in Javadoc.
   - `NovaCrateDisplayComponent`: reusable contract for the host component — placement node, show/display a `CrateDisplay`, clear, reload (remount), open external, transient `highlightEntity(String entityId)` (null clears; never committed), add/remove listener, dispose, current state; exact signatures documented in Javadoc. T03 implements it, T04 consumes it.
   - Document the `EditorPort` lifecycle expectation for T04: `openInEditor(RoCrate)` displays via NovaCrate (or surfaces unavailable without pretending success), `getEditedCrate()` returns the latest accepted edited metadata, `hasValidContent()` validates the edited JSON; exact name of any additional helper is fixed in T01.
6. **Iframe/message contract document (`infrastructure/pigeon/docs/novacrate-iframe-contract.md`):**
   - Message shapes and rules for interface v1: `READY`, `LOAD_CRATE` (JSON **string** metadata, sent only after `READY`, target origin = crate origin), `UPDATE_CRATE` (clean metadata + transient markers), `CRATE_CHANGED` (parse string, strip highlight markers, ignore identical echo); origin validation `event.origin === crateOrigin` and `source === "novacrate"`; empty-state overlay with editor mounted; no demo data; toolbar/status/actions parity matrix against `TheEditor.vue` (including that socket-ux Commit/OCC is out of scope).
   - Host-wrapper/origin notes: record the current direct-load/wildcard-posting gap and mark the chosen wrapper/iframe + `IFRAME_TARGET_ORIGIN` strategy as **verified by T03** (link the follow-up in the Activity Log once known).
7. **Tests:** domain validation/normalisation/origin/external-URL tests; `GetNovaCrateEmbedUseCaseTest` with a fake `NovaCrateEmbedPort`; config default/validation tests updated; no JavaFX, HTTP server or running NovaCrate required; keep existing suite green.

## Acceptance Criteria
- [x] Domain types, `NovaCrateEmbedPort`, `GetNovaCrateEmbedUseCase` and presentation interfaces exist with documented signatures/Javadoc; use-case and domain tests with fakes pass.
- [x] `AppConfig.NovaCrate` exposes `url` (default `http://localhost:3000/editor/iframe/entities`), `probeTimeoutMs`, `parentOrigin` with env binding documented; `application.properties` updated; existing config tests adjusted and green.
- [x] Normalisation rules (bare URL → iframe route, explicit path preserved, origin derivation, external editor URL) and config behaviour are fixed and tested: blank/invalid configured URL preserves existing fail-fast startup validation, while runtime absence/unreachability yields `available=false`.
- [x] `docs/novacrate-iframe-contract.md` documents the message protocol, origin validation, echo/highlight rules, UI parity matrix and the T03-verified host/origin open item.
- [x] No round-trip crate types are overloaded or mixed; no UI component/bridge implementation and no edits to `MainController`, FXML, `PigeonApplication`, `NovaCrateEditorAdapter`, REST controllers or docs owned by other tasks.
- [x] Contract decisions and exact names/signatures are recorded in this card's Activity Log for parallel agents; `mvn -o -q -f infrastructure/pigeon/pom.xml test` is green.

## Subtasks
None — foundation is one coherent card; keep changes additive and minimal.

## Parent / Context
- **Story:** [[PIGEON-012-novacrate-ro-crate-display]]
- **Feature / branch:** [[FEAT-005-novacrate-editing]]
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3–4)
- **Unblocks:** [[PIGEON-012-T02-novacrate-availability-embed-config]], [[PIGEON-012-T03-novacrate-webview-bridge-host]], [[PIGEON-012-T04-desktop-crate-display-integration]], [[PIGEON-012-T05-novacrate-embed-rest-descriptor]].

## Technical Context & Resources
- **Files/repos affected (write scope):** new `infrastructure/pigeon/src/main/java/edu/kit/iai/domain/{NovaCrateEmbedDescriptor,NovaCrateAvailability,CrateDisplay,CrateDisplayUpdate}.java`, new `application/ports/NovaCrateEmbedPort.java`, new `application/usecases/GetNovaCrateEmbedUseCase.java`, new `presentation/novacrate/{NovaCrateDisplayState,NovaCrateDisplayListener,NovaCrateDisplayComponent}.java` (contract only), `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/AppConfig.java` (`NovaCrate` only), `infrastructure/pigeon/src/main/resources/application.properties` (NovaCrate keys), new `infrastructure/pigeon/docs/novacrate-iframe-contract.md`, tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/` (domain/usecase/config; adjust existing config tests for the new default).
- **References:** `frontend/vue-frontend/src/components/TheEditor.vue` (header contract and `onMessage`/`postCrate`/`postUpdateCrate`/`reload`/`openExternal`), `frontend/vue-frontend/src/lib/settings.ts`, `infrastructure/pigeon/src/main/java/edu/kit/iai/domain/RoCrate.java`, `RoCrateSerializer`, `EditorPort`, `NovaCrateEditorAdapter`, `AppConfig`, `application.properties`, `docker-compose.yml` (`novacrate` service), [[Pigeon Context Map]] §3/§9 decisions 4, 8, 13.
- **Parallel agents:** T02–T05 must implement against the committed T01 types/names and must not modify T01 files without escalating; T03 verifies the host/origin strategy live and records findings; T04 consumes the presentation contract; T05 consumes the use case.

## Activity Log / Notes
- *2026-12-19:* Card created as the serial foundation of [[PIGEON-012-novacrate-ro-crate-display]]; parallelisation plan fixed (T02–T05 wave 1 after T01, T06 wave 2).
- *2026-12-19 — contract skeleton to fix in implementation:* `NovaCrateEmbedDescriptor` (configured/iframe/origin/parentOrigin/externalEditorUrl/availability), `NovaCrateAvailability` (available + reason), `CrateDisplay` (id/label/metadataJson), `CrateDisplayUpdate` (metadataJson), `NovaCrateEmbedPort.resolve()`, `GetNovaCrateEmbedUseCase.execute()`, `NovaCrateDisplayState` (`CONNECTING`/`READY`/`UNAVAILABLE`/`ERROR`), `NovaCrateDisplayComponent`/`NovaCrateDisplayListener`; default URL `http://localhost:3000/editor/iframe/entities`; probe timeout 1500 ms; optional parent-origin setting. Final exact names/signatures to be recorded here when T01 lands.
- *2026-12-19 — T01 landed (exact contract for parallel agents):*
  - **Domain (`edu.kit.iai.domain`, immutable, static factories + `getX()`):**
    - `NovaCrateEmbedDescriptor`: `DEFAULT_IFRAME_ROUTE = "/editor/iframe/entities"`; `of(String configuredUrl, String parentOrigin, NovaCrateAvailability availability)` (throws `IllegalArgumentException` on invalid configured URL/parent origin, `NullPointerException` on null availability); `invalid(String configuredUrl, String parentOrigin, String reason, String checkedAt)` (never throws; derived fields null; availability false + reason); `normalizeIframeUrl(String)` (blank/invalid throws; bare/empty/`/` → `/editor/iframe/entities`; explicit path preserved with trailing slashes stripped; query preserved, fragment dropped; lowercase scheme/host; default ports 80/443 omitted); `deriveOrigin(String)`; `deriveExternalEditorUrl(String)` (Vue rule: `/editor/iframe.*$` → `/editor`); `originOf(String)`; `normalizeParentOrigin(String)` (blank→null; origin-only http(s), optional `/`, rejects path/query/fragment/non-http; lowercases host/omits default port). Getters: `getConfiguredUrl()` (trimmed raw, trailing slash preserved), `getIframeUrl()`, `getCrateOrigin()`, `getParentOrigin()`, `getExternalEditorUrl()`, `getAvailability()`.
    - `NovaCrateAvailability`: `available(String probedUrl, String checkedAt)` (reason null), `unavailable(String reason, String probedUrl, String checkedAt)` (reason non-blank required, throws otherwise); getters `isAvailable()`, `getReason()`, `getProbedUrl()`, `getCheckedAt()`.
    - `CrateDisplay`: `of(String crateId, String label, String metadataJson, String source)` (`crateId`+`metadataJson` required non-blank; blank label→crateId; blank source→null; trims); getters `getCrateId()`, `getLabel()`, `getMetadataJson()`, `getSource()`.
    - `CrateDisplayUpdate`: `of(String metadataJson, String source, String receivedAt)` (`metadataJson` required non-blank; blank optional→null); getters `getMetadataJson()`, `getSource()`, `getReceivedAt()`.
  - **Ports/use case (`edu.kit.iai.application.ports`, `...usecases`):** `NovaCrateEmbedPort { NovaCrateEmbedDescriptor resolve(); }` (synchronous, bounded; absence/unreachability → `available=false`; only unexpected failures throw); `NovaCrateEmbedException extends RuntimeException` with `(String)`/`(String, Throwable)`; `GetNovaCrateEmbedUseCase(NovaCrateEmbedPort)` `@Service` with `NovaCrateEmbedDescriptor execute()` (delegates; null descriptor → `NovaCrateEmbedException`).
  - **Presentation contract (`edu.kit.iai.presentation.novacrate`):** `NovaCrateDisplayState { CONNECTING, READY, UNAVAILABLE, ERROR }`; `NovaCrateDisplayListener { void onStateChanged(NovaCrateDisplayState state, String reason); void onCrateChanged(CrateDisplayUpdate update); default void onError(String message, Throwable cause) {} }`; `NovaCrateDisplayComponent { Node getNode(); void display(CrateDisplay crate); void clear(); void reload(); void openExternal(); void highlightEntity(String entityId); void refreshAvailability(); void addListener(NovaCrateDisplayListener listener); void removeListener(NovaCrateDisplayListener listener); void dispose(); NovaCrateDisplayState getState(); String getStateReason(); }`.
  - **Config:** `AppConfig.DEFAULT_NOVACRATE_URL = "http://localhost:3000/editor/iframe/entities"`, `AppConfig.DEFAULT_NOVACRATE_PROBE_TIMEOUT_MS = 1500`; `AppConfig.NovaCrate` getters `getUrl()`, `getProbeTimeoutMs()`, `effectiveProbeTimeoutMs()` (non-positive → 1500), `getParentOrigin()`. Properties: `pigeon.novacrate.url` ↔ `PIGEON_NOVACRATE_URL`; `pigeon.novacrate.probe-timeout-ms` ↔ `PIGEON_NOVACRATE_PROBE_TIMEOUT_MS`; `pigeon.novacrate.parent-origin` ↔ `PIGEON_NOVACRATE_PARENT_ORIGIN` (blank default). Blank/invalid URL still fails fast at startup; invalid probe timeout warns and falls back to 1500; invalid non-blank parent origin warns and is tolerated at startup (adapter will return an unavailable/invalid descriptor with explicit reason).
  - **Docs:** `infrastructure/pigeon/docs/novacrate-iframe-contract.md` added (protocol table, origin/source validation, highlight/echo rules, host-wrapper/origin findings, UI parity matrix, EditorPort lifecycle).
  - **Tests:** `NovaCrateEmbedDescriptorTest`, `NovaCrateAvailabilityTest`, `CrateDisplayTest`, `GetNovaCrateEmbedUseCaseTest`, updated `AppConfigTest` — all green.
