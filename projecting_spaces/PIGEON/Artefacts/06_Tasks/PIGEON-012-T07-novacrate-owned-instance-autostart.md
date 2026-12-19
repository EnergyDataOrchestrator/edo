---
id: "PIGEON-012-T07 — Own NovaCrate instance (novacrate-pigeon) and desktop auto-start"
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
  - autostart
  - runtime
  - docker
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-012-novacrate-ro-crate-display]]. Wave 2 integration task (parallel with [[PIGEON-012-T06-novacrate-docs-degradation-e2e]]): Pigeon gets a dedicated NovaCrate compose service and starts it automatically when the embedded instance is not running, instead of showing "NovaCrate unavailable".

# [[PIGEON-012-T07-novacrate-owned-instance-autostart]] — Own NovaCrate instance and auto-start

## Business Context
> **As a** data steward using Pigeon
> **I want** Pigeon to use its own NovaCrate instance and start it automatically when it is not running
> **So that** an RO-Crate is displayed in a running NovaCrate editor out of the box, without the user manually starting Docker Compose or seeing "NovaCrate unavailable" while an instance could be started.

## Current state (verified 2026-12-19, code)
- NovaCrate bakes **exactly one** parent origin into its image (`IFRAME_TARGET_ORIGIN` build arg). Root `docker-compose.yml` had a single shared `novacrate` service on host port `3000` with `IFRAME_TARGET_ORIGIN: "http://localhost:5173"`, which belongs to the EDO Vue frontend. Pigeon's host wrapper serves its parent page from `http://127.0.0.1:5174` (T03), so it cannot share that instance.
- Pigeon's default configuration pointed at `http://127.0.0.1:3001/editor/iframe/entities` with parent origin `http://127.0.0.1:5174` (T02/T03), but no service listened on `3001` unless started manually; when absent the probe returned `available=false` and the desktop showed "NovaCrate unavailable".
- Authoritative EDO runtime tooling exists: `infrastructure/edo_infra/src/edo_infra/stack.py` (`RuntimePort` / `edo_infra`) with the bridge `infrastructure/pigeon/src/main/resources/runtime/edo_infra_bridge.py` used by the existing runtime control card (PIGEON-011) to list/start/stop EDO components.
- `GetNovaCrateEmbedUseCase` / `NovaCrateEmbedPort` already resolve the embed descriptor and probe availability out-of-band (T01/T02); desktop resolves the display through `NovaCrateWebViewHost` (T03) and `NovaCrateEditorAdapter` (T04).

## Scope
1. **Dedicated compose service `novacrate-pigeon`** (root `docker-compose.yml`):
   - Build `kit-data-manager/NovaCrate#v1.14.2` (same pinned upstream as the shared service) with build arg `IFRAME_TARGET_ORIGIN: "http://127.0.0.1:5174"` so Pigeon's host wrapper origin is accepted.
   - Host port mapping `3001:3000`, restart `unless-stopped`. Leave the shared `novacrate` service on `3000` untouched for the EDO Vue frontend.
   - One-off image build note (`docker compose build novacrate-pigeon`) because a cold build can exceed the runtime bridge timeout.
2. **Runtime stack support** (`infrastructure/edo_infra`):
   - `stack.py`: `compose_services`/`is_compose_service`; `start()` validates compose-service membership and can start a stopped compose service (`docker compose up -d <service>`).
   - `infrastructure/pigeon/src/main/resources/runtime/edo_infra_bridge.py`: correct action failure classification (`startable` check) and unknown/stopped service behaviour so `start novacrate-pigeon` works reliably.
   - Preserve existing host-process/docker error tests.
3. **Configuration** (`pigeon.novacrate.*`, defaults and `.env.example`):
   - `pigeon.novacrate.url` (`PIGEON_NOVACRATE_URL`) default `http://127.0.0.1:3001/editor/iframe/entities`
   - `pigeon.novacrate.parent-origin` (`PIGEON_NOVACRATE_PARENT_ORIGIN`) default `http://127.0.0.1:5174`
   - `pigeon.novacrate.auto-start` (`PIGEON_NOVACRATE_AUTO_START`) default `true`
   - `pigeon.novacrate.component` (`PIGEON_NOVACRATE_COMPONENT`) default `novacrate-pigeon`
   - `pigeon.novacrate.start-timeout-ms` (`PIGEON_NOVACRATE_START_TIMEOUT_MS`) default `30000`
   - `NovaCrateHostServer` default parent origin `http://127.0.0.1:5174`; `NovaCrateWebViewHost` resolver overload/guidance for auto-start.
4. **Desktop auto-start** (`EnsureNovaCrateEmbedUseCase` + `NovaCrateAutoStartConfiguration`):
   - When the availability probe fails and auto-start is enabled, start the configured compose service through the authoritative runtime tooling (`RuntimePort` / `edo_infra` bridge), then poll until the instance answers or `start-timeout-ms` elapses.
   - All probing/start/poll runs off the JavaFX Application Thread; failures degrade explicitly with reason/guidance (no silent fake display).
   - Wire into `PigeonApplication` / `MainController`; keep the REST path read-only (no auto-start side effect in `GET /api/v1/novacrate/embed`).
5. **Tests:** `EnsureNovaCrateEmbedUseCaseTest` (9 tests) covering auto-start success, timeout, disabled, failure classification and degradation; `AppConfigTest` updated for the new keys/defaults; `NovaCrateEmbedAdapterRestIntegrationTest` (2 tests) for the REST descriptor; full suite green.
6. **Docs:** README/root README/iframe contract/OpenAPI/`.env.example` updated for the dedicated instance and auto-start (coordinated with [[PIGEON-012-T06-novacrate-docs-degradation-e2e]]).

## Acceptance Criteria
- [x] `novacrate-pigeon` compose service exists on host port `3001` with `IFRAME_TARGET_ORIGIN=http://127.0.0.1:5174`; shared `novacrate` on `3000` untouched.
- [x] Pigeon defaults/config keys resolve to the owned instance (`http://127.0.0.1:3001/editor/iframe/entities`, parent origin `http://127.0.0.1:5174`).
- [x] Desktop auto-starts the owned service via authoritative runtime tooling when unavailable and polls until ready or timeout; explicit degradation otherwise; work off the FX thread.
- [x] REST embed endpoint remains read-only (no auto-start side effect).
- [x] Tests green (unit, config, REST contract, full suite) and docs updated.
- [x] Live verification: bridge lists the service; stop/start through the bridge works; iframe URL responds `200`.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-012-novacrate-ro-crate-display]]
- **Feature / branch:** [[FEAT-005-novacrate-editing]]
- **Depends on:** [[PIGEON-012-T01-novacrate-display-contract-foundation]], [[PIGEON-012-T02-novacrate-availability-embed-config]], [[PIGEON-012-T03-novacrate-webview-bridge-host]], [[PIGEON-012-T04-desktop-crate-display-integration]].
- **Coordinates:** [[PIGEON-012-T06-novacrate-docs-degradation-e2e]] (docs/e2e), [[PIGEON-011-edo-bridge]] / runtime control card (authoritative `edo_infra` tooling).

## Technical Context & Resources
- **Write scope:** root `docker-compose.yml` (`novacrate-pigeon` service), `infrastructure/edo_infra/src/edo_infra/stack.py` (+ tests), `infrastructure/pigeon/src/main/resources/runtime/edo_infra_bridge.py`, `EnsureNovaCrateEmbedUseCase.java`, `NovaCrateAutoStartConfiguration.java`, `NovaCrateWebViewHost.java`, `NovaCrateHostServer.java`, `PigeonApplication.java`, `MainController.java`, config classes/`application.properties`/`.env.example`, tests.
- **References:** root `docker-compose.yml`, `infrastructure/edo_infra/src/edo_infra/stack.py`, `infrastructure/edo_infra/tests/test_stack.py`, `infrastructure/pigeon/src/main/resources/runtime/edo_infra_bridge.py`, `AppConfig`, `.env.example`, [[Pigeon Context Map]] §9 decisions 4, 8, 13.
- **Validation partner:** T06 continues docs/e2e and records the full-suite cross-validation.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-012-novacrate-ro-crate-display]].
- *2026-12-19 — Own NovaCrate instance and desktop auto-start implemented (status done).*
  - **Why a dedicated instance:** NovaCrate bakes a single `IFRAME_TARGET_ORIGIN` at build time. The shared `novacrate` service on port `3000` targets the EDO Vue frontend origin `http://localhost:5173`; Pigeon's host wrapper serves from `http://127.0.0.1:5174`, so Pigeon needs its own image/instance. Added `novacrate-pigeon` (build `kit-data-manager/NovaCrate#v1.14.2`, `IFRAME_TARGET_ORIGIN: "http://127.0.0.1:5174"`, ports `3001:3000`, restart unless-stopped); shared `novacrate` on `3000` untouched.
  - **Runtime stack:** `stack.py` gained `compose_services`/`is_compose_service`; `start()` validates compose-service membership and can start a stopped compose service. `edo_infra_bridge.py` fixed action failure classification (`startable` check) and unknown/stopped service behaviour. `infrastructure/edo_infra/tests/test_stack.py` → **15 passed**.
  - **Config/defaults:** added the six `pigeon.novacrate.*` keys and `.env.example` values (`PIGEON_NOVACRATE_URL=http://127.0.0.1:3001/editor/iframe/entities`, `PIGEON_NOVACRATE_PARENT_ORIGIN=http://127.0.0.1:5174`, `PIGEON_NOVACRATE_AUTO_START=true`, `PIGEON_NOVACRATE_COMPONENT=novacrate-pigeon`, `PIGEON_NOVACRATE_START_TIMEOUT_MS=30000`). `NovaCrateHostServer` default parent origin is now `http://127.0.0.1:5174`.
  - **Auto-start:** new `EnsureNovaCrateEmbedUseCase` + `NovaCrateAutoStartConfiguration`; `NovaCrateWebViewHost` gained a supplier/resolver overload with guidance; wired into `PigeonApplication`/`MainController`. On probe failure with auto-start enabled, starts `novacrate-pigeon` via `RuntimePort`/`edo_infra`, polls until the iframe URL responds or timeout, and degrades explicitly otherwise. `GET /api/v1/novacrate/embed` stays read-only (no auto-start side effect, verified by `NovaCrateEmbedApiIntegrationTest` mocks).
  - **Tests:** `EnsureNovaCrateEmbedUseCaseTest` 9 tests, `AppConfigTest` 31, `NovaCrateEmbedAdapterTest` 14, `NovaCrateEditorAdapterTest` 10, `NovaCrateDesktopWiringTest` 11, `NovaCrateEmbedApiIntegrationTest` 8, `NovaCrateEmbedAdapterRestIntegrationTest` 2. Full `mvn -o -q test`: **819 tests, 0 failures, 0 errors, 0 skipped**.
  - **Live verification (2026-12-19):**
    - `docker ps`: `edo-fresh-novacrate-pigeon-1` on `0.0.0.0:3001->3000/tcp`; shared `edo-fresh-novacrate-1` on `0.0.0.0:3000->3000/tcp`.
    - Bridge `list`: `{"ok": true, "components": [...]}` includes `novacrate-pigeon` state `Up`.
    - `curl http://127.0.0.1:3001/editor/iframe/entities` → `200`; shared `http://localhost:3000/editor/iframe/entities` → `200`.
    - Bridge stop: `{"ok": true, "component": "novacrate-pigeon", "operation": "stop", "message": "stopped novacrate-pigeon (docker compose stop)"}`; `docker ps -a` showed `edo-fresh-novacrate-pigeon-1 Exited (143)`.
    - Bridge start: `{"ok": true, "component": "novacrate-pigeon", "operation": "start", "message": "started novacrate-pigeon (docker compose up -d)"}`; poll `http://127.0.0.1:3001/editor/iframe/entities` → `HTTP 200`. Instance left running.
    - Commands from `infrastructure/pigeon`: `python3 -c "exec(open('src/main/resources/runtime/edo_infra_bridge.py').read())" --edo-root ../.. <list|start|stop> novacrate-pigeon`.
  - **REST remains read-only:** headless clients can start the service via existing runtime tooling (`POST /api/v1/runtime/components/novacrate-pigeon/start`) if desired; `GET /api/v1/novacrate/embed` only reports availability.
