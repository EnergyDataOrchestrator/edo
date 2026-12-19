---
id: "PIGEON-011-T05 — Fuseki trigger adapter and bridge (authoritative fuseki-proto CLI / FusekiStore)"
type: task
priority: high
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
  - fuseki
  - trigger
  - adapter
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. Runs in parallel with T02–T04/T06/T07 after T01; write scope is the Fuseki trigger adapter, its one op script and its tests only.

# [[PIGEON-011-T05-fuseki-trigger-adapter]] — Fuseki trigger adapter and bridge

## Business Context
> **As a** data steward using the EDO Bridge screen or REST API
> **I want** controlled Fuseki status/ping and explicitly exposed store actions (backup, list backups, restore, load, wipe) with loud confirmation for destructive ones
> **So that** I can operate EDO's Fuseki store through the authoritative `fuseki-proto` tooling without hand-running CLI commands or risking an unconfirmed wipe.

## Current state (verified 2026-12-19, code)
- Authoritative tooling: `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py` provides `start`, `stop`, `restart`, `status`, `ping`, `backup`, `list-backups`, `restore`, `load`, `wipe`, plus `trip`, `agnostic-trip`, `crate`. Fuseki itself is in `infrastructure/fuseki-proto/docker-compose.yml` on host port `3031` (not in root compose). `core/src/regimo_core/lib/fuseki.py` (`FusekiStore`) defines `DEFAULT_FUSEKI_URL = "http://localhost:3031"`, `DEFAULT_DATASET = "projects"`, `DEFAULT_USER = "admin"`, `DEFAULT_PASSWORD = "edo-proto"`, endpoints `/{dataset}/{data,update,query}`.
- Pigeon already has `RuntimePort`/`ListRuntimeComponentsUseCase` (component start/stop/restart/status via `edo-infra`) and the `edo_infra_bridge.py` pattern that adds `infrastructure/fuseki-proto/tool/src` to `sys.path`.
- T01 fixes `FusekiOperation`, `FusekiTriggerRequest`, `FusekiTriggerResult`, `FusekiTriggerPort.trigger(...)`, `TriggerFusekiUseCase.execute(...)`, confirmation-required operations (`RESTORE`, `LOAD`, `WIPE`), the shared `edobridge/edo_bridge_common.py` and the `fuseki_trigger_bridge.py` protocol; T05 must not modify T01 types/ports/shared files.

## Scope
1. **Python op script `src/main/resources/edobridge/fuseki_trigger_bridge.py`** (concatenated after `edo_bridge_common.py`, no `from __future__ import annotations`, one JSON object on stdout):
   - Operations per T01 protocol: `status`, `ping`, `backup`, `list-backups`, `restore <name>`, `load <path>`, `wipe`, with `--dataset NAME`, `--fuseki-url URL` and `--confirm` where applicable.
   - Delegate to the authoritative `fuseki-proto` CLI / `FusekiStore` tooling (no re-implemented Fuseki HTTP/SPARQL in the bridge or Java beyond calling the tool). Return the T01 result shape: `action`, `dataset`, `message`, `details`, `durationMs`, `command`, `output` summary.
   - Destructive operations (`restore`, `load`, `wipe`) refuse without `--confirm` using the shared failure protocol (`kind: "invalid"`); never silently drop/replace data. Redact credentials via the shared helper; non-zero exit → loud failure.
2. **Java adapter `infrastructure/edobridge/PythonBridgeFusekiTriggerAdapter`** implementing `FusekiTriggerPort`:
   - Builds the bridge command from T01 config (dataset/url/timeout/`edoRepoRoot`, credentials via environment only); passes `--confirm` only when `FusekiTriggerRequest.isConfirmDestructive()` is true; validates required arguments before starting a process.
   - Parses the JSON result into `FusekiTriggerResult`; maps absent tooling → `EdoBridgeUnavailableException`, invalid/confirmation failures → `EdoBridgeInvalidRequestException`, tooling failures → `EdoBridgeActionException`; malformed output/timeout → typed exception.
   - Expose no arbitrary SPARQL mutation UI or query endpoint.
3. **Tests:** adapter tests with a fake `ProcessRunner` covering `status`, `ping`, `backup`, `list-backups`, `restore`/`load`/`wipe` with and without confirmation, missing tooling, non-zero exit, timeout, malformed JSON and secret redaction; confirm every destructive action is blocked without confirmation. No test requires real Fuseki/Docker/Python. Keep existing suite green.

## Acceptance Criteria
- [ ] `fuseki_trigger_bridge.py` delegates status/ping/backup/list-backups/restore/load/wipe to authoritative `fuseki-proto` tooling and returns the T01 result shape with dataset/outcome.
- [ ] Destructive operations require explicit confirmation in both the request validation and the bridge (`--confirm`); refusal is loud and no mutation occurs.
- [ ] `PythonBridgeFusekiTriggerAdapter` implements `FusekiTriggerPort` with correct typed mappings and no duplicated Fuseki HTTP/SPARQL logic.
- [ ] No arbitrary SPARQL mutation surface; credentials never logged.
- [ ] Adapter tests cover all operations/confirmation/unavailable/failure/timeout/malformed paths using fakes; full Pigeon suite green.
- [ ] Parallel contract maintained: no edits to T01 types/ports/shared `edo_bridge_common.py` or other task files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Depends on:** [[PIGEON-011-T01-edo-bridge-contract-foundation]].
- **Feeds:** [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T07-edo-bridge-desktop-ui]], [[PIGEON-011-T08-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/resources/edobridge/fuseki_trigger_bridge.py`; `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/edobridge/PythonBridgeFusekiTriggerAdapter.java` (and trigger-specific helper if needed); tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`, `infrastructure/fuseki-proto/docker-compose.yml`, `core/src/regimo_core/lib/fuseki.py`, `FusekiOperation`, `FusekiTriggerRequest`, `FusekiTriggerResult`, `FusekiTriggerPort`, `TriggerFusekiUseCase`, `EdoBridgeSupport`, `edo_bridge_common.py`, `ProcessRunner`, `edo_infra_bridge.py` (sys.path pattern).
- **Validation partner:** T04 RDMO trigger shares bridge failure/redaction contract; T06 REST and T07 desktop enforce confirmation before invoking this port.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-011-edo-bridge]].
