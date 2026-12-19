---
id: "PIGEON-011-T01 — EDO Bridge contract, domain, ports, use cases, config and shared bridge protocol"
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
  - edo-overview
  - contract
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. This is the **serial foundation** task: every other PIGEON-011 task depends on the contract defined here and must not redefine it.

# [[PIGEON-011-T01-edo-bridge-contract-foundation]] — EDO Bridge contract and foundation

## Business Context
> **As a** Pigeon developer / parallel agent
> **I want** the EDO Bridge domain types, ports, thin use cases, config keys and shared Python bridge protocol fixed and committed first
> **So that** the model, impulses, RDMO-getter, Fuseki, REST and desktop tasks can run independently in parallel on disjoint files without guessing each other's types or behaviour.

## Current state (verified 2026-12-19, code)
- Pigeon already has the PIGEON-004 status slice: `StatusObservationPort`, `FileStatusObservationAdapter`, `GetEdoStatusUseCase`, `ListSocketsUseCase` and the domain types `RegistrySnapshot` (`SocketSpecification`, `TopicDefinition`, `TopicRoute`), `RuntimeSnapshot`, `EdoStatusSnapshot`. `RegistrySnapshot` already models sockets/topics/publications/subscriptions in `PubSubRegistry.to_dict()` shape and is reused by EDO Bridge as the communication-model section rather than duplicated.
- Bridge pattern (PIGEON-006): `TransformationBridgeSupport.loadCombinedScript(operationResource)` concatenates a shared common script + one op script and runs it with `python -c`; bridges print exactly one JSON object (`{"ok": true, ...}` or `{"ok": false, "error": {"kind": "not_found"|"unavailable"|"invalid"|"failed", "message": "..."}}`). Existing common script: `src/main/resources/transformations/bridge_common.py`; existing runtime bridge puts `infrastructure/edo_infra/src` and `infrastructure/fuseki-proto/tool/src` on `sys.path` (`src/main/resources/runtime/edo_infra_bridge.py`).
- Config pattern: `AppConfig` (`infrastructure/AppConfig.java`) nested classes `Runtime`, `Status`, `Exporters`, `Transformations` bound from `pigeon.<section>.*` / `PIGEON_<SECTION>_*`; invalid/missing config logs a warning and surfaces unavailable, never blocks startup. `ProcessRunner`/`DefaultProcessRunner`/`ProcessResult`/`ProcessTimeoutException` are the process abstraction.
- Authoritative sources: `core/src/regimo_core/registry.py` (`PubSubRegistry`, `communication_model()`, `to_dict()`), `core/src/regimo_core/cli.py` (Click group `regimo-core`: `sync`, `consume`, `pid-request`, `pid-record`), `core/src/regimo_core/lib/rdmo.py` (`RDMOClient`), `core/src/regimo_core/lib/fuseki.py` (`FusekiStore`), `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py` (`start`, `stop`, `restart`, `status`, `ping`, `backup`, `list-backups`, `restore`, `load`, `wipe`, `trip`, `agnostic-trip`, `crate`).
- **Anchor diagram:** `core/docs/edo-overview/edo-overview_v071.graphml` exists (yEd 3.25 GraphML; 4 top-level groups, 57 nodes incl. 14 groups, 60 edges; node keys `category`/`notes`/`url`/`description`, edge keys `relation`/`url`/`description`). T01 models it as the read-only overview anchor (`EdoOverviewGraph`, `EdoOverviewNode`, `EdoOverviewEdge`, `EdoOverviewGraphPort`) and fixes its config path; T02 parses it. User directive 2026-12-19: use it as the anchor for the **EDO Bridge** screen.

## Scope
1. **Java domain types (`edu.kit.iai.domain`)** — immutable, null-safe, following existing conventions (`of(...)`/factory, `getX()`, explicit `available` + `detail`):
   - `EdoBridgeOverview`: explicit availability + `detail` reason, reused `RegistrySnapshot communicationModel`, `List<RegimoCoreImpulse> impulses`, `EdoOverviewGraph overviewGraph`, trigger availability/configuration summary; no fabricated data when a section is unavailable.
   - `EdoOverviewGraph` (explicit availability + `detail` reason, `source`, nodes and edges) with `EdoOverviewNode` (id, label, parentId for nested groups, group flag, `category`, `notes`, `url`, `description`) and `EdoOverviewEdge` (source, target, `relation`, `description`) — read-only representation of the `core/docs/edo-overview/edo-overview_v071.graphml` anchor.
   - `RegimoCoreImpulse`: name, kind (`CLI` / `COMPOSE_SERVICE`), role, authoritative command/service, endpoints/config summary, availability + detail, `displayOnly` (true for `consume`), optional observable state.
   - `RdmoGetterResult`: verdict/ok, created/updated/removed/skipped counts, list of errors, duration, command, output summary, timestamp; loud failure detail.
   - `FusekiOperation` enum: `STATUS`, `PING`, `BACKUP`, `LIST_BACKUPS`, `RESTORE`, `LOAD`, `WIPE` (exact names finalised here); `boolean requiresConfirmation()` helper marking destructive operations (`RESTORE`, `LOAD`, `WIPE`).
   - `FusekiTriggerRequest`: operation, optional backup name / load path / dataset; validate non-null operation and required arguments, and require `confirmDestructive=true` for confirmation-required operations (reject otherwise with `IllegalArgumentException`/invalid-request before any process starts).
   - `FusekiTriggerResult`: operation, dataset, ok, message, structured details, duration, command, output summary, timestamp, loud error.
2. **Ports (`edu.kit.iai.application.ports`)** with typed exceptions mirroring `Transformation*`/`Runtime*`:
   - `EdoBridgeModelPort`: `RegistrySnapshot readModel()` — T02 adapter.
   - `EdoOverviewGraphPort`: `EdoOverviewGraph readGraph()` — T02 adapter (read-only GraphML parse; no Python bridge needed).
   - `EdoBridgeImpulsesPort`: `List<RegimoCoreImpulse> listImpulses()` (or an impulse snapshot carrying availability + detail) — T03 adapter.
   - `RdmoGetterTriggerPort`: `RdmoGetterResult trigger()` — T04 adapter.
   - `FusekiTriggerPort`: `FusekiTriggerResult trigger(FusekiTriggerRequest request)` — T05 adapter.
   - Base `EdoBridgeException` plus `EdoBridgeUnavailableException`, `EdoBridgeInvalidRequestException`, `EdoBridgeActionException` (mapping documented: missing tooling → unavailable, bad request/confirmation → invalid, tooling failure → action).
3. **Thin use cases (`edu.kit.iai.application.usecases`)** — exact signatures consumed by REST/desktop:
   - `GetEdoBridgeOverviewUseCase.overview()` / `execute()` → `EdoBridgeOverview` (composes model + anchor + impulses ports; never throws on unavailable sections, reports them).
   - `TriggerRdmoGetterUseCase.execute()` → `RdmoGetterResult`.
   - `TriggerFusekiUseCase.execute(FusekiTriggerRequest request)` → `FusekiTriggerResult` (validates confirmation/arguments before delegating).
   - No EDO semantics in Java beyond composition/validation/delegation.
4. **Configuration (`AppConfig.EdoBridge`)** bound from `pigeon.edo-bridge.*` / `PIGEON_EDO_BRIDGE_*`:
   - `pythonCommand`, `edoRepoRoot` (default mirrors existing `edoRepoRoot` handling), `overviewTimeoutSeconds`, `triggerTimeoutSeconds`, `rdmoUrl`, `fusekiUrl`, `fusekiDataset`, `stateFile`, `artifactsDir`; secrets (`rdmoToken`, `fusekiUser`, `fusekiPassword`) read from environment and passed to the child process via environment only, never logged.
   - `overviewGraphml` ↔ `PIGEON_EDO_BRIDGE_OVERVIEW_GRAPHML`; default resolves to `<edoRepoRoot>/core/docs/edo-overview/edo-overview_v071.graphml` (absolute used as-is, relative resolved against `edoRepoRoot`). Missing/malformed anchor never blocks startup; the overview anchor section reports unavailable with reason.
   - Missing/invalid config never blocks Pigeon startup; sections report unavailable with reason. Wire into `PigeonApplication`/config loading only additively.
5. **Shared Python primitives (`src/main/resources/edobridge/edo_bridge_common.py`)** — owned by T01 and concatenated before every op script:
   - Resolve EDO root and add `core/src` and `infrastructure/fuseki-proto/tool/src` to `sys.path` (mirroring `edo_infra_bridge.py`); locate `regimo-core` and `fuseki-proto` CLI entry points.
   - JSON output protocol helpers (single JSON object on stdout; failure protocol `{"ok": false, "error": {"kind": ..., "message": ...}}`), subprocess runner with timeout + stdout/stderr capture, secret redaction, path validation (reject escaping paths), UTC timestamp.
   - No op script uses `from __future__ import annotations`.
6. **Bridge protocol contract** (documented in `edo_bridge_common.py` docstring and this card's Activity Log) fixing operation names, arguments and JSON result shapes:
   - `model_bridge.py` (T02): `overview [--edo-root DIR]` → result in `PubSubRegistry.to_dict()` shape (`sockets`, `topics`, `publications`, `subscriptions`) + `available`/`detail`/`source`.
   - `impulses_bridge.py` (T03): `list [--edo-root DIR]` → `{"available": bool, "detail": str, "impulses": [ ...RegimoCoreImpulse fields... ]}`.
   - `rdmo_trigger_bridge.py` (T04): `sync [--once] [--edo-root DIR] [--rdmo-url URL] [--fuseki-url URL] [--dataset NAME] [--state-file PATH] [--artifacts-dir PATH]` → `{"ok": true, "result": {"created": n, "updated": n, "removed": n, "skipped": n, "errors": [...], "durationMs": n, "command": "...", "output": "..."}}`.
   - `fuseki_trigger_bridge.py` (T05): `status|ping|backup|list-backups|restore <name>|load <path>|wipe [--confirm] [--dataset NAME] [--fuseki-url URL]` → `{"ok": true, "result": {"action": "...", "dataset": "...", "message": "...", "details": {...}, "durationMs": n, "command": "...", "output": "..."}}`; destructive ops refuse without `--confirm` (`kind: "invalid"`).
   - Adapter/support Java package fixed as `edu.kit.iai.infrastructure.edobridge`; scripts under `src/main/resources/edobridge/` (one op script per parallel task; `edo_bridge_common.py` only T01 edits).
   - Minimal additive `EdoBridgeSupport` (Java) may be added under `edu.kit.iai.infrastructure.edobridge` for bridge command construction/combined script loading; do not break `TransformationBridgeSupport` or its tests.
   - The overview anchor is not a Python bridge operation: T02 parses the GraphML file read-only with standard JDK XML (no new dependency) into `EdoOverviewGraph`; the path comes from `AppConfig.EdoBridge.overviewGraphml`.
7. **Tests:** unit tests for domain validation, `FusekiOperation` confirmation rules, `AppConfig.EdoBridge` resolution/validation (incl. `overviewGraphml`), the anchor types, and all three use cases with fake ports (including available/unavailable anchor); a test for `edo_bridge_common.py` helpers (JSON/error/path) if the existing test convention allows; keep existing suite green.
   - `mvn -o -q -f infrastructure/pigeon/pom.xml test` green.

## Acceptance Criteria
- [ ] All domain types, ports, exceptions and use cases in items 1–3 exist with documented signatures and Javadoc; tests with fake ports pass.
- [ ] `AppConfig.EdoBridge` exposes the config keys (incl. `overviewGraphml`) with defaults/validation and never blocks startup; existing config tests pass.
- [ ] `EdoOverviewGraph`/`EdoOverviewNode`/`EdoOverviewEdge` and `EdoOverviewGraphPort` exist and are composed into `EdoBridgeOverview`; tests pass.
- [ ] `edo_bridge_common.py` exists with path/JSON/subprocess/redaction helpers and the bridge protocol documented; helper tests pass.
- [ ] `EdoBridgeSupport` (if added) and additive wiring do not break existing transformation/runtime bridges or tests.
- [ ] The contract (type/port/use-case signatures + bridge operation/JSON shapes + config keys) is recorded in the Activity Log / Notes so T02–T06 implement directly against it.
- [ ] `mvn -o -q -f infrastructure/pigeon/pom.xml test` is green.

## Subtasks
None — foundation is one coherent card; keep changes additive and minimal.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2 — EDO Runtime Control follow-up)
- **Unblocks:** [[PIGEON-011-T02-communication-model-adapter]], [[PIGEON-011-T03-regimo-core-impulses-adapter]], [[PIGEON-011-T04-rdmo-getter-trigger-adapter]], [[PIGEON-011-T05-fuseki-trigger-adapter]], [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T07-edo-bridge-desktop-ui]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/java/edu/kit/iai/domain/{EdoBridge*,EdoOverview*,FusekiOperation,RegimoCoreImpulse}.java`; `infrastructure/pigeon/src/main/java/edu/kit/iai/application/ports/{EdoBridge*,EdoOverviewGraphPort,RdmoGetter*,Fuseki*}.java`; `infrastructure/pigeon/src/main/java/edu/kit/iai/application/usecases/{GetEdoBridgeOverviewUseCase,TriggerRdmoGetterUseCase,TriggerFusekiUseCase}.java`; `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/AppConfig.java`; optional `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/edobridge/EdoBridgeSupport.java`; `infrastructure/pigeon/src/main/resources/edobridge/edo_bridge_common.py`; tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** `RegistrySnapshot` (`SocketSpecification`, `TopicDefinition`, `TopicRoute`), `StatusObservationPort`, `RuntimePort`, `TransformationBridgeSupport`, `bridge_common.py`, `edo_infra_bridge.py`, `ProcessRunner`/`DefaultProcessRunner`, `AppConfig.Transformations`, `core/src/regimo_core/registry.py`, `core/src/regimo_core/cli.py`, `core/src/regimo_core/lib/{rdmo,fuseki}.py`, `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`, `core/docs/edo-overview/edo-overview_v071.graphml`, `core/docs/edo-overview/schemas/ygraphml-yed/README.md`.
- **Parallel agents:** T02–T07 must inspect this committed contract and must not modify these types/ports/shared files without escalating; each parallel task owns only its adapter + one op script + its tests (or REST/desktop files).

## Activity Log / Notes
- *2026-12-19:* Card created as the serial foundation of [[PIGEON-011-edo-bridge]]; parallelisation plan fixed (T02–T06 wave 1 after T01, T07 parallel at wave 1 for desktop, T08 integration gate).
- *2026-12-19 — contract decisions:* communication model reuses existing `RegistrySnapshot` rather than a duplicate type; bridge scripts live under `edobridge/` with one shared `edo_bridge_common.py`; destructive Fuseki operations are `RESTORE`, `LOAD`, `WIPE` and require an explicit confirmation field/flag; use case signatures are `GetEdoBridgeOverviewUseCase.execute()`, `TriggerRdmoGetterUseCase.execute()`, `TriggerFusekiUseCase.execute(FusekiTriggerRequest)`.
- *2026-12-19 — anchor decision:* the **EDO Bridge** screen is anchored on `core/docs/edo-overview/edo-overview_v071.graphml`; the anchor is represented read-only by `EdoOverviewGraph` (nodes incl. nested group parent ids, edges with `relation`) and read by T02 from `AppConfig.EdoBridge.overviewGraphml` (default `<edoRepoRoot>/core/docs/edo-overview/edo-overview_v071.graphml`); missing/malformed file → `EdoOverviewGraph` unavailable with reason.
