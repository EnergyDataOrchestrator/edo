---
id: "PIGEON-011-T03 — regimo-core impulses adapter and bridge (CLI entry points and stack services)"
type: task
priority: medium
assignee: "@me"
status: backlog
story: "[[PIGEON-011-edo-bridge]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2 — EDO Runtime Control follow-up)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/011
  - edo-bridge
  - regimo-core
  - adapter
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. Runs in parallel with T02–T07 after T01; write scope is the impulses adapter, its one op script and its tests only.

# [[PIGEON-011-T03-regimo-core-impulses-adapter]] — regimo-core impulses adapter and bridge

## Business Context
> **As a** data steward using the EDO Bridge screen or REST API
> **I want** to see `regimo-core`'s operational entry points (`sync`, `consume`, `pid-request`, `pid-record`) and related compose services with which ones are available/running
> **So that** I know what the engine can do and what is currently reachable, without reading the CLI source or Docker Compose by hand.

## Current state (verified 2026-12-19, code)
- Authoritative CLI: `core/src/regimo_core/cli.py`, Click group `regimo-core` with commands `sync` (`--once`/`--loop`, `--interval`, `--kafka`, `--state-file`, `--artifacts-dir`, `--rdmo-url`, `--token`, `--fuseki-url`, `--dataset`, `--fuseki-user`, `--fuseki-password`, `-v`), `consume` (generic consuming loop for a declared socket, default `socket-ux`; `--kafka`, `--group-id`, `--max-events`, `-v`), `pid-request` (scans RDMO values and emits PID requests; dry-run without `--kafka`), `pid-record` (consumes `edo.pid.v1` and records into Fuseki).
- Related root `docker-compose.yml` services: `regimo-core-trigger` (`regimo-core pid-request --poll-seconds 24 -v`), `regimo-core-recorder` (`regimo-core pid-record -v`), plus `socket-ux`, `bus-view`, `kafka` (`9092`), `schema-registry` (`8081`), `novacrate`, `socket-instrument`; Fuseki lives in `infrastructure/fuseki-proto/docker-compose.yml` on host port `3031`. `regimo-core-trigger`/`regimo-core-recorder` stream `-v` output with `*_request.log` artefacts.
- Existing Pigeon observation: `RuntimePort`/`ListRuntimeComponentsUseCase` (runtime component status), `StatusObservationPort.readSyncState()` (`SyncStateSnapshot`), `GetEdoStatusUseCase`. T01 fixes `EdoBridgeImpulsesPort`, `RegimoCoreImpulse`, the shared `edobridge/edo_bridge_common.py` and the `impulses_bridge.py list` protocol; T03 must not modify T01 types/ports/shared files.

## Scope
1. **Python op script `src/main/resources/edobridge/impulses_bridge.py`** (concatenated after `edo_bridge_common.py`, no `from __future__ import annotations`, one JSON object on stdout):
   - `list [--edo-root DIR]` introspects the authoritative CLI (Click command metadata from `regimo_core.cli` or a safe import-free/help-based inspection) and root compose service definitions to return the four CLI impulses and related compose services (`regimo-core-trigger`, `regimo-core-recorder`), each with `name`, `kind`, `role`, `command`, `service`, `endpoints`, `displayOnly`, and availability/detail.
   - Mark `consume` as `displayOnly: true` — Pigeon never starts a Kafka consumer itself and must not invoke `regimo-core consume` as an action.
   - Report explicit unavailable state with reason when the EDO checkout/Python/compose files are absent; never fabricate services or states.
   - Do not create Kafka clients; do not mutate EDO files.
2. **Java adapter `infrastructure/edobridge/PythonBridgeEdoBridgeImpulsesAdapter`** implementing `EdoBridgeImpulsesPort`:
   - Runs the bridge with T01's overview timeout and parses the result into `List<RegimoCoreImpulse>` (or the impulse snapshot type fixed by T01, carrying availability + detail).
   - Reuse `RuntimePort`/`StatusObservationPort` (`SyncStateSnapshot`) where the T01 contract allows to enrich observable availability/state (e.g. component status, last sync state) without duplicating Docker/compose logic in Java.
   - Absent tooling → unavailable with reason; malformed output/timeout → typed exception; no silent fallback.
3. **Tests:** adapter tests with a fake `ProcessRunner` covering populated impulses (all four CLI commands + compose services), missing checkout, malformed JSON, timeout, and the `consume` display-only flag; ensure no test requires a real EDO checkout, Docker or Kafka. Keep existing suite green.

## Acceptance Criteria
- [ ] `impulses_bridge.py` returns the four CLI impulses and related compose services with truthful role/command/endpoints/availability, marking `consume` display-only.
- [ ] `PythonBridgeEdoBridgeImpulsesAdapter` implements `EdoBridgeImpulsesPort` and maps all outcomes without fabricating data.
- [ ] Explicit unavailable states when EDO checkout/Python/compose/Docker are absent; no Kafka client and no bus membership.
- [ ] Adapter tests cover populated/unavailable/display-only/malformed/timeout paths using fakes; full Pigeon suite green.
- [ ] Parallel contract maintained: no edits to T01 types/ports/shared `edo_bridge_common.py` or other task files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Depends on:** [[PIGEON-011-T01-edo-bridge-contract-foundation]].
- **Feeds:** [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T07-edo-bridge-desktop-ui]], [[PIGEON-011-T08-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/resources/edobridge/impulses_bridge.py`; `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/edobridge/PythonBridgeEdoBridgeImpulsesAdapter.java` (and impulse-specific helper if needed); tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** `core/src/regimo_core/cli.py`, `core/src/regimo_core/consume.py`, `core/src/regimo_core/sync/{engine,state,events}.py`, root `docker-compose.yml`, `RuntimePort`, `StatusObservationPort`, `SyncStateSnapshot`, `EdoBridgeImpulsesPort`, `RegimoCoreImpulse`, `edo_bridge_common.py`, `ProcessRunner`.
- **Validation partner:** T02 shares the Python-availability contract; T04/T05 delegate triggers (Pigeon never starts its own consumer).

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-011-edo-bridge]].
