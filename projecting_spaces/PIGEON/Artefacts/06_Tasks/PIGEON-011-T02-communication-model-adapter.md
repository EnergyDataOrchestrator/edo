---
id: "PIGEON-011-T02 — Communication model and EDO overview anchor adapters (authoritative regimo-core registry + read-only GraphML)"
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
  - communication-model
  - edo-overview
  - graphml
  - adapter
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. Runs in parallel with T03–T07 after T01; write scope is the model adapter, the overview anchor adapter, their tests and the one op script only.

# [[PIGEON-011-T02-communication-model-adapter]] — Communication model and overview anchor adapters

## Business Context
> **As a** data steward using the EDO Bridge screen or REST API
> **I want** the communication model section to show the authoritative sockets, topics, publications and subscriptions declared by `regimo-core`
> **So that** I can understand how EDO's components are supposed to connect without inspecting `registry.py` or Kafka, and with an explicit reason when the source is unavailable.

## Current state (verified 2026-12-19, code)
- Authoritative SSOT: `core/src/regimo_core/registry.py` — `PubSubRegistry`, `SocketSpec`, `TopicSpec`, `Publication`, `Subscription`, `communication_model()` and `to_dict()` / `from_dict()` (handlers omitted). Current model: 3 sockets (`regimo-core`, `socket-ux`, `socket-sms`), 7 topics (`edo.projects.v1`, `edo.sync.v1`, `edo.dmp.v1`, `edo.transformations.v1`, `edo.crate.v1`, `edo.pid.request.v1`, `edo.pid.v1`) with schema ids, 2 publications (`regimo-core` → `edo.projects.v1`, `edo.sync.v1`; `socket-ux` → `edo.crate.v1`) and `socket-ux` subscriptions to all seven topics.
- Existing Pigeon read-only snapshot: `StatusObservationPort.readRegistry()` / `FileStatusObservationAdapter` reads `pigeon.status.registry-file` (default `data/regimo-core/registry.json`) in `to_dict()` shape and returns `RegistrySnapshot.unavailable(...)` with a reason when absent. Reuse this type; never duplicate the model.
- T01 fixes `EdoBridgeModelPort.readModel()` returning `RegistrySnapshot`, `EdoOverviewGraphPort.readGraph()` returning `EdoOverviewGraph` (with `EdoOverviewNode` / `EdoOverviewEdge`), the shared `edobridge/edo_bridge_common.py` and the `model_bridge.py overview` protocol. T02 must not modify T01 types/ports/shared files.
- **Anchor diagram (user directive 2026-12-19):** `core/docs/edo-overview/edo-overview_v071.graphml` is the read-only anchor for the **EDO Bridge** screen (yEd 3.25 GraphML: 4 top-level groups, 57 nodes incl. 14 groups, 60 directed edges; node data keys `category`/`notes`/`url`/`description`; edge data keys `relation`/`url`/`description`; nested group ids like `n0::n0` with parent group id as prefix). T02 parses it in Java into `EdoOverviewGraph`; path from `AppConfig.EdoBridge.overviewGraphml` (`PIGEON_EDO_BRIDGE_OVERVIEW_GRAPHML`, default `<edoRepoRoot>/core/docs/edo-overview/edo-overview_v071.graphml`). It is not a Python bridge operation and is never written.

## Scope
1. **Python op script `src/main/resources/edobridge/model_bridge.py`** (concatenated after `edo_bridge_common.py`, no `from __future__ import annotations`, one JSON object on stdout):
   - `overview [--edo-root DIR]` imports `regimo_core.registry` from the authoritative checkout and returns `communication_model()` serialised in `PubSubRegistry.to_dict()` shape (`sockets`, `topics`, `publications`, `subscriptions`) plus `available`/`detail`/`source`.
   - When Python, the EDO checkout or `regimo_core` is absent/unimportable, return `{"ok": false, "error": {"kind": "unavailable", "message": "..."}}` or an explicit `available: false` result as fixed by T01; never invent declarations.
   - Never import or construct a Kafka client; never write registry files.
2. **Java adapter `infrastructure/edobridge/PythonBridgeEdoBridgeModelAdapter`** implementing `EdoBridgeModelPort`:
   - Builds the bridge command via `EdoBridgeSupport`/`TransformationBridgeSupport` helpers + `ProcessRunner` with T01's overview timeout; parses the JSON result into `RegistrySnapshot` (using `RegistrySnapshot.available(...)`/`unavailable(...)` and the existing `SocketSpecification`/`TopicDefinition`/`TopicRoute` types).
   - Reuse the configured PIGEON-004 registry snapshot (`StatusObservationPort.readRegistry()`) when `pigeon.status.registry-file` is available, or prefer it as a fallback per T01's documented precedence; report the resolved source path.
   - Malformed bridge output → typed exception with loud message; absent tooling → unavailable with reason; never silent fallback.
3. **Java overview anchor adapter `infrastructure/edobridge/GraphMlEdoOverviewGraphAdapter`** implementing `EdoOverviewGraphPort` (suggested class name, under `edu.kit.iai.infrastructure.edobridge`):
   - Parses the GraphML anchor with standard JDK XML (StAX/DOM; no Python bridge, no new dependency; mirror existing XML handling in the repo if any).
   - Recursively reads nested `<graph>`/`<node>` groups: maps node ids (incl. nested ids such as `n0::n0`), labels from `<y:NodeLabel>` first line, `parentId` as the enclosing group id, group flag, and node data keys `category`, `notes`, `url`, `description`; reads edges with `source`, `target`, `relation`, `description` and edge `url`.
   - Resolves the file path from `AppConfig.EdoBridge.overviewGraphml` (absolute as-is, relative against `edoRepoRoot`); read-only — never writes or edits the file.
   - File missing, unreadable or malformed XML/GraphML → `EdoOverviewGraph.unavailable(detail, source)` with an explicit reason; never fabricate nodes/edges and never throw out of the port; failed parse must not block overview composition.
4. **Tests:** adapter tests with a fake `ProcessRunner` covering populated model, unavailable/missing Python/checkout, malformed JSON and timeout; fixture test parsing a realistic `PubSubRegistry.to_dict()` JSON; anchor adapter tests with a fixture GraphML covering nested groups, node/edge data keys, missing file and malformed XML; ensure no test requires a real EDO checkout or Python. Keep existing suite green.

## Acceptance Criteria
- [ ] `model_bridge.py` returns the authoritative communication model in `to_dict()` shape and an explicit unavailable reason when the source is missing.
- [ ] `PythonBridgeEdoBridgeModelAdapter` implements `EdoBridgeModelPort` and maps all outcomes to `RegistrySnapshot` without fabricating data.
- [ ] `GraphMlEdoOverviewGraphAdapter` implements `EdoOverviewGraphPort`, parses the `edo-overview_v071.graphml` anchor (nested groups, categories, notes, relation edges) with standard JDK XML, and returns an explicit unavailable reason when the file is missing or malformed.
- [ ] No Kafka client, no model duplication, no writes to EDO state or the anchor file.
- [ ] Adapter tests cover populated/unavailable/malformed/timeout paths using fakes; full Pigeon suite green.
- [ ] Parallel contract maintained: no edits to T01 types/ports/shared `edo_bridge_common.py` or other task files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Depends on:** [[PIGEON-011-T01-edo-bridge-contract-foundation]].
- **Feeds:** [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T07-edo-bridge-desktop-ui]], [[PIGEON-011-T08-docs-degradation-e2e]] (overview composition via `GetEdoBridgeOverviewUseCase`).

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/resources/edobridge/model_bridge.py`; `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/edobridge/PythonBridgeEdoBridgeModelAdapter.java`; `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/edobridge/GraphMlEdoOverviewGraphAdapter.java` (and model-specific helpers if needed); tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** `core/src/regimo_core/registry.py`, `RegistrySnapshot`, `StatusObservationPort`, `FileStatusObservationAdapter`, `EdoBridgeModelPort`, `EdoOverviewGraphPort`, `EdoOverviewGraph`/`EdoOverviewNode`/`EdoOverviewEdge`, `EdoBridgeSupport`, `edo_bridge_common.py`, `TransformationBridgeSupport`, `ProcessRunner`, `application.properties` (`pigeon.status.registry-file`), `core/docs/edo-overview/edo-overview_v071.graphml`, `core/docs/edo-overview/schemas/ygraphml-yed/README.md`.
- **Validation partner:** T03 (impulses) shares the same Python-availability contract; T05 Fuseki/T06 REST/T07 desktop consume only `EdoBridgeOverview` (incl. the anchor as `overviewGraph`).

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-011-edo-bridge]].
- *2026-12-19 — anchor directive:* T02 also owns the read-only GraphML overview anchor adapter (`EdoOverviewGraphPort`) parsing `core/docs/edo-overview/edo-overview_v071.graphml` with standard JDK XML (no Python bridge, no new dependency); path from `AppConfig.EdoBridge.overviewGraphml`; missing/malformed → explicit unavailable.
