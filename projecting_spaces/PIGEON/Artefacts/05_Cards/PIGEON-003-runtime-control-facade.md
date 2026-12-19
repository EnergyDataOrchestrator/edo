---
id: "PIGEON-003 — Runtime Control facade: stack lifecycle behind a RuntimePort (Phase 2)"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2; facade first)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - runtime
  - facade
  - phase-2
---

> **Trigger:** user directive 2026-12-19 — Pigeon is the interface for **launching and monitoring EDO**; decisions 4 and 5 (out-of-band operator, facade first). Pigeon's Runtime Control context has no code yet; today the work is done by `infrastructure/edo_infra` (`stack list/stop/start/restart`), `infrastructure/fuseki-proto` (`start/stop/restart/status/ping/backup/list-backups/restore/load/wipe`) and root `docker-compose.yml`.

# [[PIGEON-003-runtime-control-facade]] — Runtime Control facade (Phase 2)

## Business Context
> **As a** data steward working in Pigeon
> **I want** to see the EDO stack components and start/stop/restart them from Pigeon
> **So that** launching and monitoring EDO is one cockpit operation, without leaving the tool, while the authoritative tooling stays where it is.

## Current state (verified 2026-12-19, code)
- Nothing in Pigeon's Runtime Control context. No `RuntimePort`, no component status view.
- Authoritative tooling: `infrastructure/edo_infra/src/edo_infra/cli.py` (Click `stack list/stop/start/restart`, `tui`) and `stack.py` (`Component` dataclass, `discover()`, `find()`, `classify_container()`, `compose_target()`, `stop/start/restart()` returning display `str` via `click.echo` / `ClickException`).
- `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`: Click group `FusekiContext` with `start`, `stop`, `restart`, `status`, `ping`, `backup`, `list-backups`, `restore`, `load`, `wipe`; `docker.py`, `trip.py`, `agnostic_trip.py`, `ro_crate.py`.
- Root `docker-compose.yml` declares the stack (Kafka, Schema Registry, socket-ux, NovaCrate, bus-view, regimo-core trigger/recorder, socket-instrument, …); host ports in use include `8081`, `8090`, `8095`, `3000`, `3031`, `9092`.
- Library conversions are tracked in [[REF-004-edo-infra-as-library]] and [[REF-006-fuseki-proto-as-library]].

## Scope
1. **`RuntimePort` in Pigeon** (`application/ports`): list components with state (name, kind, compose service/container, state, ports), start/stop/restart a component, optional host-process information; typed results (`ComponentStatus`, `RuntimeAction`) and typed exceptions (`RuntimeException`).
2. **Adapter, facade first.** Delegate to `edo_infra`'s library API when [[REF-004-edo-infra-as-library]] lands (or to `fuseki-proto`'s library API per [[REF-006-fuseki-proto-as-library]]); until then invoke the authoritative CLIs through a narrow adapter and parse only stable/structured output — never UI display strings. No Docker/compose logic is re-implemented in Pigeon; no process supervision moves into Pigeon.
3. **Expose through use cases** to the desktop Runtime Control view and — per [[Pigeon Context Map]] §9 decision 13 — to REST: `GET /api/v1/runtime/components`, `POST /api/v1/runtime/components/{name}/start|stop|restart` (same problem-details and auth rules as [[PIGEON-001-headless-rest-backend]]).
4. **Degradation.** Missing Docker, CLI or component yields an explicit `unavailable`/`absent` state; Pigeon still starts and its non-runtime features work.
5. **Tests.** Adapter tests with a stubbed library/CLI; use-case tests; REST contract tests.
6. **Out of scope:** socket registrations and sync-state observation ([[PIGEON-004-edo-status-socket-observability]]), exporter/variant administration ([[PIGEON-005-exporter-questionary-admin]]), changing the stack definition or compose file.

## Done Means…
- `RuntimePort` and adapter exist; component list/status and start/stop/restart work through authoritative tooling.
- No compose/Docker logic in Pigeon; no display-string parsing for programmatic decisions.
- Desktop and REST expose the same use cases; degradation without Docker/CLI is explicit.
- Tests green; README/docs updated.

## Notes / Decisions
- **Decision (2026-12-19):** facade first — Pigeon wraps existing authoritative tooling behind ports before any supervision moves ([[Pigeon Context Map]] §7 Phase 2, §9 decision 5).
- **Decision (2026-12-19):** Pigeon is out-of-band and runs independently of any EDO part ([[Pigeon Context Map]] §9 decision 4).
- **Decision (2026-12-19):** REST baseline rules from §9 decision 13 apply to the phase 2 endpoints.
- Sequencing: start with status/list and the small slice needed by [[PIGEON-007-steward-workflow-first-slice]]; expand as REF-004/REF-006 deliver structured APIs.

## Outcome (2026-12-19)
- Delivered in `infrastructure/pigeon` at commit `71a4f6f`: `RuntimePort` and typed `RuntimeException` hierarchy; use cases `ListRuntimeComponentsUseCase`, `StartRuntimeComponentUseCase`, `StopRuntimeComponentUseCase`, `RestartRuntimeComponentUseCase`; adapter `PythonBridgeRuntimeAdapter` + `DefaultProcessRunner`/`ProcessRunner`/`ProcessResult`/`ProcessTimeoutException` backed by `resources/runtime/edo_infra_bridge.py` (JSON bridge, no display-string scraping); `RuntimeApiController` (`GET /api/v1/runtime/components`, start/stop/restart). Tests: `RuntimeControlUseCasesTest`, `PythonBridgeRuntimeAdapterTest`, `RuntimeApiIntegrationTest`.

## Traceability
- [[Pigeon Context Map]] §2 (context 2 Runtime Control), §6, §7 Phase 2, §9 decisions 4, 5, 13 · [[Pigeon DDD]] §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§3.
- EDO cards: [[REF-004-edo-infra-as-library]] · [[REF-006-fuseki-proto-as-library]] · [[CF1-011-edo-infra]] · [[FEAT-011-edo-infra-admin-tui]].
- Related cards: [[PIGEON-001-headless-rest-backend]], [[PIGEON-004-edo-status-socket-observability]], [[PIGEON-005-exporter-questionary-admin]].
- Code: `infrastructure/edo_infra/src/edo_infra/{cli,stack}.py`, `infrastructure/fuseki-proto/tool/src/fuseki_proto/{cli,docker}.py`, root `docker-compose.yml`.
