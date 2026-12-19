---
id: "PIGEON-004 — EDO status & socket observability: read-only, out-of-band monitoring (Phase 2)"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - monitoring
  - sockets
  - phase-2
---

> **Trigger:** user directive 2026-12-19 — Pigeon monitors **EDO and its sockets**; decision 4 (out-of-band operator: no bus membership, reads registries/sync state/evidence). Pigeon has no monitoring code yet; the EDO communication model lives in `core/README.md` (pub/sub registry as SSOT, `run_consuming_loop`) and the stack in root `docker-compose.yml`.

# [[PIGEON-004-edo-status-socket-observability]] — EDO status & socket observability (Phase 2)

## Business Context
> **As a** data steward and maintainer
> **I want** a read-only view of which EDO components are running and which sockets/topics are registered and in sync
> **So that** I can tell whether the stack is healthy and where data is stuck — without Pigeon joining the EDO bus.

## Current state (verified 2026-12-19)
- Nothing in Pigeon. Existing observability surfaces: `edo-infra stack` component list (see [[PIGEON-003-runtime-control-facade]]), `fuseki-proto status`/`ping`, root `docker-compose.yml` service/port mapping, `bus-view` on host port `8095`, `socket-ux` on `8090`, Kafka `9092`, Schema Registry `8081`.
- EDO communication model (documented in `core/README.md`, "The generic consuming loop (Phase 2)"): `PubSubRegistry` is the SSOT of the communication model; sockets declare ingest/emit maps; `src/regimo_core/consume.py` provides `run_consuming_loop(socket, bus_client, ...)`; `regimo-core consume --kafka localhost:9092 -v` observes the live feed of socket-ux's five `edo.*` subscriptions.
- The concrete on-disk/serialized form of the registry and any sync-state file are **not verified in this vault yet** — locate and record them at implementation start.

## Scope
1. **Read-only status model.** Components: reuse `RuntimePort` from [[PIGEON-003-runtime-control-facade]] for stack/health state. Sockets: read the pub/sub registry snapshot (communication-model SSOT) — socket id, registered/declared state, ingest/emit topics, schema ids as exposed by the registry. Sync/consumer state and verdict evidence: read where the registry/state surfaces expose it; record the verified location in the card and README.
2. **No bus membership.** Pigeon never publishes to, subscribes on or consumes Kafka topics (decision 4). The live-feed tool `regimo-core consume` remains a separate CLI tool; Pigeon may show availability/instructions but must not run a Kafka consumer inside its own process.
3. **Views and endpoints.** Desktop status dashboard and REST `GET /api/v1/status` (plus socket list), following [[Pigeon Context Map]] §9 decision 13 (problem details, auth).
4. **Degradation.** When EDO parts are absent or not running, every entry is explicitly `unknown`/`absent`; read failures never prevent Pigeon from starting or from using other features.
5. **Tests.** Fixture-based tests for registry/state parsing and absent-service handling.

## Done Means…
- Pigeon shows component state and registered sockets/topics read-only, derived from registry/state/status surfaces.
- No Kafka client or bus participation in Pigeon.
- Absent EDO yields clear "not available" states, never a crash.
- Tests green; documentation names the verified registry/state sources.

## Notes / Decisions
- **Decision (2026-12-19):** out-of-band operator — reads registries/sync state/evidence, invokes authoritative tooling, joins no bus, runs independently of any EDO part ([[Pigeon Context Map]] §9 decision 4).
- **Decision (2026-12-19):** Pigeon draws on EDO's communication model vocabulary (Socket, Registration, Verdict, Dry-run, Notification) without duplicating the model ([[Pigeon Context Map]] §4, [[Pigeon DDD]] §2).
- Never recompute transformation/verification semantics in Pigeon; display verdicts as evidence and link their source.

## Outcome (2026-12-19)
- Delivered in `infrastructure/pigeon` at commit `71a4f6f`: read-only ports `StatusObservationPort` and `SocketUxProbePort`; use cases `GetEdoStatusUseCase`, `ListSocketsUseCase`, `StatusReads`; adapters `FileStatusObservationAdapter` (file/registry snapshot) and `HttpSocketUxProbeAdapter`; `StatusApiController` (`GET /api/v1/status`); domain snapshots (`EdoStatusSnapshot`, `SocketsSnapshot`, `RegistrySnapshot`, `SyncStateSnapshot`, `SocketSpecification`, `SocketStatus`, `SocketUxStatus`, `EvidenceEntry/Snapshot`, `TopicDefinition/Reference/Route`, `SyncedProject`, `VariantPreview`, `VariantsSnapshot`); fixtures under `src/test/resources/status/`. No Kafka/bus membership in Pigeon. Tests: `StatusUseCasesTest`, `FileStatusObservationAdapterTest`, `HttpSocketUxProbeAdapterTest`, `StatusApiIntegrationTest`, `StatusApiDegradedIntegrationTest`, `EdoStatusViewTest`.

## Traceability
- [[Pigeon Context Map]] §2 (contexts 2, 3), §4 (glossary), §6, §7 Phase 2, §9 decision 4 · [[Pigeon DDD]] §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §3.
- EDO strategic design: [[Context Map]] (Communication Model, socket-ux) · `core/README.md` (communication model, consuming loop).
- Related cards: [[PIGEON-003-runtime-control-facade]], [[PIGEON-006-steward-workflow-model]], [[REF-006-fuseki-proto-as-library]].
- Code/docs: root `docker-compose.yml`, `core/README.md`, `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`.
