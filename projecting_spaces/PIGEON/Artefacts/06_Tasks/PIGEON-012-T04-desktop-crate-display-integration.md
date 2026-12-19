---
id: "PIGEON-012-T04 — Desktop RO-Crate display integration: NovaCrate primary, JSON diagnostic, EditorPort edit return and reusable hook"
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
  - desktop
  - javafx
  - ro-crate
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-012-novacrate-ro-crate-display]]. Runs in parallel with T02/T03/T05 after T01; write scope is the desktop integration files (`MainController`, FXML, `PigeonApplication`, `NovaCrateEditorAdapter`) and its tests only. Consumes T03's reusable component; do not edit T03 component internals.

# [[PIGEON-012-T04-desktop-crate-display-integration]] — Desktop RO-Crate display integration

## Business Context
> **As a** data steward using Pigeon's desktop UI
> **I want** selecting a project to show its RO-Crate in the embedded NovaCrate editor as the primary view, with raw JSON only as an optional secondary diagnostic, edits returned to Pigeon's publish flow, and an explicit message when NovaCrate is not running
> **So that** I no longer edit RO-Crate JSON by hand as the main workflow, and every desktop RO-Crate surface can reuse the same display component.

## Current state (verified 2026-12-19, code)
- `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/MainController.java`: `webView`/`webEngine`/`novaCrateUrl`; `setupNova()` loads `novaCrateUrl` directly; `setNovaCrateUrl` reloads; `onProjectSelected(Project)` loads crate, fills `txtMetadataRecord`, calls `refreshNovaCrate(jsonMetadata)` (wildcard `window.postMessage` injection with ad-hoc escaping); `getTxtMetadataRecord()` returns the `TextArea`; `disposeBrowser()` loads `about:blank`.
- `src/main/resources/main_view_pigeon.fxml`: `WebView fx:id="webView"` labelled "Visual Editor (NovaCrate)"; separate `TextArea fx:id="txtMetadataRecord"` tab; `editorView` hidden until project selected, `emptyStateView` initially shown.
- `PigeonApplication.java`: `controller.setNovaCrateUrl(config.getNovaCrate().getUrl())`; `new NovaCrateEditorAdapter(controller.getTxtMetadataRecord(), serializer)` passed as `EditorPort`.
- `NovaCrateEditorAdapter.java`: implements `EditorPort` over the `TextArea`; `getEditedCrate()` returns `currentCrate` (metadata update commented out); `hasValidContent()` is `!textArea.getText().isBlank()` — publishes do not see NovaCrate edits.
- `EditorPort` methods: `openInEditor(RoCrate)`, `getEditedCrate()`, `hasValidContent()`; `RoCrate.updateMetadata(JsonNode)` and `RoCrateSerializer.serialize/deserialize` exist; `MainController.onPublishRequested()` uses `editorPort.getEditedCrate()`.
- `AppConfigTest` currently asserts `config.getNovaCrate().getUrl() == "http://localhost:3000"` and blank URL fail-fast; T01 updates the default and config contract. No `webView`/`txtMetadataRecord` assertions were found in existing tests beyond this config test; T04 must keep existing FXML wiring tests green.
- T01 defines the display contract (`CrateDisplay`, `NovaCrateDisplayComponent`, state/listener) and `GetNovaCrateEmbedUseCase`; T02 provides the availability adapter; T03 implements the reusable WebView host and records the verified origin/handshake approach (consume its public API as documented in its Activity Log).

## Scope
1. **Project crate screen — NovaCrate primary:**
   - Replace the direct `WebView` usage in `MainController`/FXML with the T03 reusable component (embed its node in the editor area; keep existing `editorView`/`emptyStateView` layout semantics and any required `fx:id` wiring tests green).
   - On project selection (`onProjectSelected`): build a `CrateDisplay` from the loaded `RoCrate` metadata (JSON string via existing serializer/`getMetadataGraph()` conversion) and show it in NovaCrate; do not inject `postMessage` manually anymore.
   - Demote the JSON `TextArea` to a clearly labelled **secondary/diagnostic** tab (or remove it from the display path if minimal); raw JSON must never be the default/primary representation; no demo data; empty-state when no project while the editor stays mounted per T03.
2. **Edit return and publish path:**
   - Reimplement `NovaCrateEditorAdapter` over the T03 display component/NovaCrate session instead of the `TextArea`: `openInEditor(RoCrate)` shows the crate in NovaCrate (or surfaces unavailable without faking success); `getEditedCrate()` returns an `RoCrate` reflecting the latest accepted `CRATE_CHANGED` metadata (using `RoCrate.updateMetadata` / `RoCrateSerializer.deserialize` with project id, preserving current crate when no user edit has arrived and keeping echo/highlight behavior correct); `hasValidContent()` validates the latest edited metadata; dirty state mirrors accepted edits.
   - Ensure `onPublishRequested()`/`PublishProjectUseCase` uses the NovaCrate-edited crate; transient highlight markers are never published/committed.
   - Preserve thread safety: callbacks from T03 arrive on the FX thread; parse/update domain state safely; no long-running work on the FX thread.
3. **Toolbar/status/actions and degradation:**
   - Expose the Vue display concepts through T03/component and desktop wiring: ready/connecting status, source chip/label where a source is known, unsaved indicator, **Load crate**, **Reload**, **Open standalone**, error notice; do not duplicate socket-ux OCC/Commit/If-Match conflict UI (Pigeon's publish remains its own action).
   - Resolve embed availability via `GetNovaCrateEmbedUseCase`/T02 off the FX thread; when unavailable show the explicit reason/guidance in the editor area while the rest of Pigeon (project list, fetch, status etc.) keeps working; Pigeon starts even when NovaCrate is absent.
   - Cleanup/dispose the component on application shutdown alongside `disposeBrowser`/controller lifecycle; remove obsolete direct-WebView setup code.
4. **Reusable hook for other RO-Crate surfaces:**
   - Document (in this card's Activity Log and public Javadoc/API) how another panel (e.g. [[PIGEON-010-T06-roundtrip-crate-desktop-ui]] round-trip crate detail) embeds the same NovaCrate display component with a `CrateDisplay` from its own crate model, without coupling to `RoCrate`/project types or editing round-trip types. Do not edit PIGEON-010 files; coordinate via the documented hook/API only.
5. **Tests:**
   - `NovaCrateEditorAdapterTest` with a fake display host/component: open displays crate, `getEditedCrate` reflects latest `CRATE_CHANGED` metadata, invalid metadata handling, unavailable state does not fabricate success, highlight markers stripped/not published.
   - Desktop controller/wiring tests (JavaFX toolkit patterns existing in the project): project selection shows a crate display / adapter receives crate, unavailable reason visible, existing `TransformationDesktopWiringTest` and other desktop tests remain green; no network/Docker/NovaCrate required.
   - Keep full suite green.

## Acceptance Criteria
- [x] Project crate screen displays selected project's RO-Crate in embedded NovaCrate (T03 component); raw JSON is secondary/diagnostic only; no demo data.
- [x] `NovaCrateEditorAdapter` returns accepted `CRATE_CHANGED` edits through `EditorPort` so validation/publish uses NovaCrate edits; markers/highlight echoes are never committed.
- [x] Unavailable NovaCrate shows explicit reason/guidance; Pigeon starts and other features work; availability checks run off the FX thread.
- [x] Toolbar actions/status match the agreed Vue display parity (Load crate/Reload/Open standalone/ready/connecting/source/unsaved/error), without duplicating socket-ux OCC.
- [x] Reusable integration hook for other RO-Crate surfaces is documented and demonstrated without editing PIGEON-010 files.
- [x] Parallel contract maintained: only listed desktop integration files/tests changed; T01/T02/T03/T05/T06 files untouched.
- [x] `mvn -o -q -f infrastructure/pigeon/pom.xml test` is green.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-012-novacrate-ro-crate-display]]
- **Feature / branch:** [[FEAT-005-novacrate-editing]]
- **Depends on:** [[PIGEON-012-T01-novacrate-display-contract-foundation]]; consumes [[PIGEON-012-T03-novacrate-webview-bridge-host]] (component API) and [[PIGEON-012-T02-novacrate-availability-embed-config]] via T01 port/use case. Integration with real adapters verified in [[PIGEON-012-T06-novacrate-docs-degradation-e2e]].
- **Coordinates:** [[PIGEON-010-T06-roundtrip-crate-desktop-ui]] (separate round-trip crate panel files; reuse T01/T03 display abstraction without mixing types), [[PIGEON-007-steward-workflow-first-slice]] (step 10 interim scope superseded for display).

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/MainController.java`, `infrastructure/pigeon/src/main/java/edu/kit/iai/PigeonApplication.java`, `infrastructure/pigeon/src/main/resources/main_view_pigeon.fxml` (and additive CSS only if needed), `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/NovaCrateEditorAdapter.java`, tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/presentation/` (new files; coordinate names with T01/T03 test files; do not modify T01/T03 tests).
- **References:** `MainController`, `main_view_pigeon.fxml`, `PigeonApplication`, `NovaCrateEditorAdapter`, `EditorPort`, `RoCrate`, `RoCrateSerializer`, `MainController.onPublishRequested`, existing desktop tests/FXML wiring tests, T01 `CrateDisplay`/`NovaCrateDisplayComponent`/`GetNovaCrateEmbedUseCase`, T03 component public API/Activity Log, T02 adapter, `frontend/vue-frontend/src/components/TheEditor.vue` toolbar/empty-state behavior.
- **Validation partner:** T03 agent confirms component API/threading; T05 REST agent mirrors use case; T06 repeats degradation and full-suite validation.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-012-novacrate-ro-crate-display]].
- *Reusable hook note:* T04 records the exact component/API usage for non-project RO-Crate surfaces here so [[PIGEON-010-T06-roundtrip-crate-desktop-ui]] can consume it without importing project `RoCrate` types.
- *2026-12-19 — Desktop integration implemented (status done).*
  - **FXML/controller:** `main_view_pigeon.fxml` replaces `<WebView fx:id="webView">` with `StackPane fx:id="novaCrateDisplayContainer"`, labels the primary area **RO-Crate Editor (NovaCrate)** and the JSON tab **Metadata JSON (diagnostic)**; `editorView`/`emptyStateView`/`txtMetadataRecord` wiring preserved. `MainController` removes `webView`/`webEngine`/`novaCrateUrl`/`setupNova`/`refreshNovaCrate`; adds `setNovaCrateDisplay(NovaCrateDisplayComponent)`, `getNovaCrateDisplay()`, `getNovaCrateDisplayContainer()`, attaches the component node into the container, mirrors accepted `CrateDisplayUpdate` JSON into the diagnostic tab via a listener, logs display errors, and disposes the component in `disposeBrowser()`. No manual `postMessage` remains (no wildcard origins).
  - **Project selection routing:** `onProjectSelected` loads the crate, fills the diagnostic JSON, then calls `routeProjectCrate(...)`: when an `EditorPort` is wired it calls `editorPort.openInEditor(crate)`; otherwise it falls back to `display.display(CrateDisplay.of(crateId, projectTitle, graphJson, "project"))` for direct display/tests. Package-private seams `toProjectCrateDisplay`, `routeProjectCrate` and `diagnosticJson` keep the controller testable without instantiating JavaFX controls (no toolkit startup in tests).
  - **Adapter (`NovaCrateEditorAdapter`)** now takes `(NovaCrateDisplayComponent, RoCrateSerializer)` instead of a `TextArea`. `openInEditor` strips highlight markers, stores the opened crate as baseline and shows a clean `CrateDisplay` (`source="project"`); `getEditedCrate` returns the latest accepted, marker-stripped `CRATE_CHANGED` metadata as an `RoCrate` marked dirty (deserialized with the project id), returns the opened crate unchanged when no edit/echo equals baseline, and returns a clean baseline crate when the opened crate itself carried markers so markers are never published. Blank/malformed/non-object updates are ignored and logged; no edit is fabricated when NovaCrate is unavailable/error. `hasValidContent()` requires the effective metadata to be a JSON object; `getDisplayState()/getDisplayStateReason()` delegate to the component.
  - **Application lifecycle:** `PigeonApplication` constructs `NovaCrateWebViewHost(GetNovaCrateEmbedUseCase, externalOpener)` on the FX thread, injects it into the controller and into the new adapter, calls `refreshAvailability()` after showing the stage, and disposes it on close/`stop()` before closing Spring. Availability probing and host-server start/stop remain off the FX thread per T03.
  - **Reusable hook for other RO-Crate surfaces (e.g. [[PIGEON-010-T06-roundtrip-crate-desktop-ui]]):** on the JavaFX thread create `new NovaCrateWebViewHost(getNovaCrateEmbedUseCase, url -> hostServices.showDocument(url))`; embed `display.getNode()` in any JavaFX container; call `display.refreshAvailability()` once after mounting; register a `NovaCrateDisplayListener` (`onStateChanged(state, reason)`, `onCrateChanged(CrateDisplayUpdate)` with clean metadata JSON, optional `onError`); convert the panel's own crate model to `CrateDisplay.of(crateId, label, metadataJson, source)` (for round-trip use e.g. source `"round-trip"`/`"committed"`) and pass it to `display.display(...)`. Accepted updates arrive as `CrateDisplayUpdate.getMetadataJson()` with transient highlights already stripped. Call `display.dispose()` on teardown. No project `RoCrate` or round-trip types are required and no PIGEON-010 files were edited; the same pattern is documented in `MainController.setNovaCrateDisplay` Javadoc.
  - **Tests:** new `NovaCrateEditorAdapterTest` (10 tests: display payload, latest accepted edit + dirty flag, echo baseline, invalid metadata ignored/logged, no crate, marker stripping on display and publish, reset on reopen, unavailable no fabricated edit, state/reason delegation, null crate rejection) and new `NovaCrateDesktopWiringTest` (11 tests: FXML static contract, controller API/no raw `webView`/`webEngine`, routing to `EditorPort`, fallback to display, no-op routing, diagnostic JSON mirroring, listener attach/replace/detach, disposal/no-op safety, unavailable fallback). `FakeNovaCrateDisplayComponent` is a recording fake. Existing `TransformationDesktopWiringTest` remains green; no JavaFX toolkit or network needed.
  - **Validation:** `mvn -o -q -f infrastructure/pigeon/pom.xml -Dtest=NovaCrateEditorAdapterTest,NovaCrateDesktopWiringTest,TransformationDesktopWiringTest test` passed; full `mvn -o -q -f infrastructure/pigeon/pom.xml test` green: **737 tests, 0 failures, 0 errors, 0 skipped**.
  - **Scope note:** T01/T02/T03/T05/T06 files untouched; raw JSON remains diagnostic-only; no socket-ux OCC/Commit/If-Match UI added.
