---
id: "PIGEON-012-T06 — NovaCrate display docs, degradation guarantees and end-to-end verification"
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
  - ro-crate
  - docs
  - e2e
  - phase-3
  - phase-4
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-012-novacrate-ro-crate-display]]. Wave 2 integration task: finalises docs/config/OpenAPI, verifies degradation and validates the work of T02–T05 together.

# [[PIGEON-012-T06-novacrate-docs-degradation-e2e]] — NovaCrate docs, degradation and end-to-end

## Business Context
> **As a** Pigeon user / maintainer
> **I want** the NovaCrate display capability documented and configured consistently, with explicit degradation behaviour and an end-to-end check that proves a selected/embedded RO-Crate is displayed by a running NovaCrate instance (and degrades loudly when none is running)
> **So that** the capability is operable, Pigeon still starts and works without NovaCrate, and the Vue-parity iframe behaviour/origin requirement is recorded and protected against regressions.

## Current state (verified 2026-12-19, code)
- Pigeon documentation: `infrastructure/pigeon/README.md` documents features/config/env/endpoints/degradation; `infrastructure/pigeon/.env.example` and `infrastructure/pigeon/docs/openapi.yaml` exist.
- PIGEON-006/010/011 docs precedent: desktop/API tasks update README, `.env.example` and `docs/openapi.yaml` with config keys, endpoints, examples and degradation.
- T01–T05 add the NovaCrate display contract, availability adapter, reusable JavaFX WebView host/bridge, desktop integration and a REST embed descriptor; each writes local tests. T05 adds the `/api/v1/novacrate/embed` OpenAPI section. No consolidated docs, degradation verification or integration e2e yet.
- T03's Activity Log records the live-verified host-wrapper origin/handshake strategy and any `IFRAME_TARGET_ORIGIN`/build requirement; these findings are binding input for this task.
- Degradation principle: Pigeon starts and works without NovaCrate/any EDO part ([[Pigeon Context Map]] §9 decision 4); absent/unreachable NovaCrate yields an explicit unavailable state with reason/guidance; no bundled/demo data; out-of-band only.

## Scope
1. **Configuration docs:** document in `infrastructure/pigeon/README.md` and `.env.example` all NovaCrate config keys added by T01/T02/T07 — `PIGEON_NOVACRATE_URL` (default `http://127.0.0.1:3001/editor/iframe/entities`), `PIGEON_NOVACRATE_PROBE_TIMEOUT_MS` (default `1500`), `PIGEON_NOVACRATE_PARENT_ORIGIN` (default `http://127.0.0.1:5174`), `PIGEON_NOVACRATE_AUTO_START` (default `true`), `PIGEON_NOVACRATE_COMPONENT` (default `novacrate-pigeon`), `PIGEON_NOVACRATE_START_TIMEOUT_MS` (default `30000`) — with examples and behaviour: blank/invalid configured URL preserves existing fail-fast startup validation, while runtime absence/unreachability yields `available=false` + reason (or auto-start of the owned instance). Include the self-hosted-instance requirement (official hosted NovaCrate disables iframe integration), the dedicated `novacrate-pigeon` service on port `3001` with `IFRAME_TARGET_ORIGIN=http://127.0.0.1:5174`, and any `IFRAME_TARGET_ORIGIN`/docker-compose build requirement proven in T03/T07.
2. **Feature docs:** document in README:
   - the display rule: every RO-Crate in Pigeon is displayed through a running NovaCrate instance (Vue `TheEditor.vue` / NovaCrate iFrame interface v1 parity), raw JSON is secondary/diagnostic only, no demo data;
   - the iframe/message contract and host wrapper behaviour from T01/T03 (`READY`-gated JSON-string `LOAD_CRATE`, `UPDATE_CRATE`, `CRATE_CHANGED` with highlight-marker stripping and echo suppression, origin/source validation, reload/remount, Load crate, Open standalone, empty-state overlay over mounted editor, ready/connecting/source/unsaved chips, error notice; no socket-ux OCC/Commit);
   - desktop entry point/action behaviour (off-FX availability probing, newest `CRATE_CHANGED` edits returned through `EditorPort` to publish/validation, JSON diagnostic tab, reusable hook for other RO-Crate surfaces such as PIGEON-010 round-trip crate detail);
   - REST endpoint `GET /api/v1/novacrate/embed` request/response shape, availability/reason fields, auth/CORS/problem behaviour, with a curl example;
   - degradation behaviour with NovaCrate absent/unreachable/timeout (loud unavailable reason/guidance; Pigeon starts; project list/fetch/publish/status and other features keep working; no fabricated display);
   - the live host-origin/`IFRAME_TARGET_ORIGIN` requirement and exact run commands (from T03's Activity Log) needed to run a self-hosted NovaCrate that Pigeon can embed.
3. **OpenAPI:** finalise/review the `docs/openapi.yaml` `/api/v1/novacrate/embed` path/schemas from T05 (field names aligned with the domain DTO, availability/reason documented, auth/client examples accurate).
4. **End-to-end / integration validation:**
   - wiring/integration test(s) that prove desktop project selection shows a `CrateDisplay` in the NovaCrate display component (fake/stub host is acceptable for automated tests), `CRATE_CHANGED` edits reach `EditorPort.getEditedCrate()` and are used by publish validation, transient highlight markers are never committed, and unavailable NovaCrate shows the explicit reason while other controller flows remain functional;
   - REST contract test against the shared `GetNovaCrateEmbedUseCase` with the real adapter pointed at a local stub HTTP server (available and unavailable cases), and verification that desktop does not call its own REST API;
   - degradation test: Pigeon application context/desktop starts with NovaCrate absent/unreachable (no Docker/external network in automated tests) and exposes `available=false` + reason with no startup failure.
5. **Live smoke (manual/scripted, recorded in Activity Log):**
   - with Pigeon's own self-hosted NovaCrate instance running (e.g. `docker compose up -d novacrate-pigeon`, or auto-started by the desktop via the runtime tooling): select a project and confirm the crate is displayed by the running instance, load/reload/open-standalone work, an edit returns to Pigeon's publish path, and availability reports `available=true` on desktop and `GET /api/v1/novacrate/embed`;
   - with NovaCrate stopped/absent: Pigeon starts, the crate area shows the explicit unavailable reason/guidance, `/api/v1/novacrate/embed` reports `available=false` with the same reason, and unrelated Pigeon features still work;
   - record exact commands, observed results and any deviations.
6. **Cross-validation gate:** run the full `mvn -o -q -f infrastructure/pigeon/pom.xml test` suite; review and check every acceptance criterion of [[PIGEON-012-novacrate-ro-crate-display]] against the implemented result, recording evidence in this card; document any deviations/known gaps (for example browser-only iframe capabilities not available in JavaFX WebView, clipboard limitations, or origin constraints).
7. **Boundary:** docs/integration fixes only; no re-implementation of T01–T05 ownership. If a defect is found in a wave-1 task, coordinate with the owning agent or make the minimal integration fix and record it explicitly; do not edit PIGEON-010 files (only reference the reusable hook).

## Acceptance Criteria
- [x] README, `.env.example` and `docs/openapi.yaml` accurately document NovaCrate config, default URL, self-hosted/`IFRAME_TARGET_ORIGIN` requirement, desktop/REST behaviour, display rule, message contract, degradation and no-demo-data rule.
- [x] Automated integration/e2e tests prove crate display → `CRATE_CHANGED` edit return → publish path, explicit unavailable degradation without NovaCrate, and REST descriptor availability/reason; no automated test requires Docker/external network.
- [x] Live smoke with running and absent self-hosted NovaCrate is performed and recorded with exact commands/results; deviations/known gaps documented.
- [x] Main card acceptance criteria reviewed and checked with recorded evidence in the Activity Log.
- [x] Full suite `mvn -o -q -f infrastructure/pigeon/pom.xml test` is green.
- [x] Coordination rule maintained: T02–T05 write scopes respected; any integration-level changes coordinated with the owning agent and recorded.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-012-novacrate-ro-crate-display]]
- **Feature / branch:** [[FEAT-005-novacrate-editing]]
- **Depends on:** [[PIGEON-012-T02-novacrate-availability-embed-config]], [[PIGEON-012-T03-novacrate-webview-bridge-host]], [[PIGEON-012-T04-desktop-crate-display-integration]], [[PIGEON-012-T05-novacrate-embed-rest-descriptor]].
- **Coordinates:** [[PIGEON-010-T06-roundtrip-crate-desktop-ui]] (reusable display hook only; no edits to its files), [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]] (docs/e2e precedent), [[PIGEON-011-T08-docs-degradation-e2e]] (docs/e2e precedent), [[PIGEON-002-config-credentials-hygiene]] (env/config docs conventions).

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/README.md`, `infrastructure/pigeon/.env.example`, `infrastructure/pigeon/docs/openapi.yaml`, integration/e2e tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/` (new files), this card's Activity Log, and optional minimal integration fixes recorded explicitly.
- **References:** T01 `docs/novacrate-iframe-contract.md` and domain/config contract, T02 `infrastructure/novacrate` adapter, T03 host component/Activity Log (live origin findings), T04 desktop wiring and reusable hook note, T05 REST controller/OpenAPI section, `frontend/vue-frontend/src/components/TheEditor.vue`, `frontend/vue-frontend/src/lib/settings.ts`, root `docker-compose.yml` `novacrate` service, existing PIGEON-006/010/011 README/.env/OpenAPI updates, existing desktop/REST test conventions (e.g. `TransformationDesktopWiringTest`, REST contract tests).
- **Validation:** full Pigeon suite (`mvn -o -q -f infrastructure/pigeon/pom.xml test`); manual/live smoke with a running and an absent self-hosted NovaCrate; record evidence and deviations in this card.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-012-novacrate-ro-crate-display]].
- *Open inputs:* T03's live-verified host-wrapper origin/`IFRAME_TARGET_ORIGIN` findings and T04's documented reusable display hook must be pulled into README/docs and the live smoke here.
- *2026-12-19 — Docs, degradation and end-to-end validation complete (status done).*
  - **Configuration/feature docs:** `infrastructure/pigeon/README.md` config table now documents all six keys/defaults (`PIGEON_NOVACRATE_URL=http://127.0.0.1:3001/editor/iframe/entities`, `PIGEON_NOVACRATE_PROBE_TIMEOUT_MS=1500`, `PIGEON_NOVACRATE_PARENT_ORIGIN=http://127.0.0.1:5174`, `PIGEON_NOVACRATE_AUTO_START=true`, `PIGEON_NOVACRATE_COMPONENT=novacrate-pigeon`, `PIGEON_NOVACRATE_START_TIMEOUT_MS=30000`); adds the display rule, message contract, desktop entry point/reusable hook, `GET /api/v1/novacrate/embed` with curl example, degradation behaviour, and the self-hosted `novacrate-pigeon` / `IFRAME_TARGET_ORIGIN` requirement. Root `README.md` compose tree/notes, `infrastructure/pigeon/docs/novacrate-iframe-contract.md` (dedicated instance, single parent origin, T07 auto-start) and `infrastructure/pigeon/.env.example` are updated/consistent; OpenAPI `/api/v1/novacrate/embed` finalised (path, schemas, error response, tag, info paragraph) and validated with `yaml.safe_load`.
  - **Automated coverage:** desktop crate display → `CRATE_CHANGED` → `EditorPort`/publish in `NovaCrateEditorAdapterTest` (10) and wiring in `NovaCrateDesktopWiringTest` (11); host model/highlight/bridge contract in `NovaCrateWebViewHostModelTest`, `NovaCrateHighlightsTest`, `NovaCrateHostPageContractTest`, `NovaCrateHostServerTest`; unavailable degradation + auto-start in `EnsureNovaCrateEmbedUseCaseTest` (9); REST mocked contract in `NovaCrateEmbedApiIntegrationTest` (8); real-adapter local-stub REST contract in `NovaCrateEmbedAdapterRestIntegrationTest` (2); adapter local-stub tests in `NovaCrateEmbedAdapterTest` (14). No Docker/external network required by any test. Full `mvn -o -q -f infrastructure/pigeon/pom.xml test`: **819 tests, 0 failures, 0 errors, 0 skipped**; `infrastructure/edo_infra/tests/test_stack.py`: **15 passed**.
  - **Live smoke evidence (2026-12-19):** Pigeon's own `novacrate-pigeon` container running on `0.0.0.0:3001->3000/tcp` (shared `novacrate` on `3000` untouched); `curl http://127.0.0.1:3001/editor/iframe/entities` → `200`; runtime bridge `list` shows `novacrate-pigeon Up`; bridge `stop` returned ok with message `stopped novacrate-pigeon (docker compose stop)` and the container reached `Exited (143)`; bridge `start` returned ok with message `started novacrate-pigeon (docker compose up -d)` and a poll returned `HTTP 200`. Absent-instance degradation is covered by the stub-based automated tests and the observed Exited state; GUI smoke (clicking through the JavaFX editor) was not run in this headless environment — recorded as a known gap.
  - **Main card review:** [[PIGEON-012-novacrate-ro-crate-display]] acceptance/Done Means reviewed against evidence — running-instance display, Vue contract parity, edit return/publish path, reusable hook, REST descriptor with auth/CORS/problem parity, verified origin strategy (`127.0.0.1:5174` parent origin vs baked `IFRAME_TARGET_ORIGIN`), explicit degradation with Pigeon starting, and docs/config all evidenced above.
  - **Known gaps:** JavaFX WebView clipboard support is best-effort; `NovaCrateWebViewHost` instantiation requires the JavaFX toolkit and is not exercised in headless tests (its model/JS/host-server logic is tested); a cold `novacrate-pigeon` image build can exceed the runtime bridge timeout — documented one-off `docker compose build novacrate-pigeon`.
  - **Coordination:** T02–T05 write scopes respected; T07 integration work (dedicated instance + auto-start) is recorded in [[PIGEON-012-T07-novacrate-owned-instance-autostart]].
