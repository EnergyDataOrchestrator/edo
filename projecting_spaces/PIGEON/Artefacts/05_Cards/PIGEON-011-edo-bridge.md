---
id: "PIGEON-011 — EDO Bridge: communication model, regimo-core impulses and RDMO/Fuseki triggers (Phase 2)"
type: task
priority: medium
assignee: "@me"
status: backlog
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
  - regimo-core
  - rdmo
  - fuseki
  - ui
  - phase-2
---

> **Trigger:** user directive 2026-12-19 — add a Pigeon screen named **EDO Bridge** that displays EDO's communication model and the impulses of `regimo-core`, and offers a controlled way to trigger both systems: the RDMO getter and Fuseki. The screen extends Pigeon's EDO Runtime Control context ([[PIGEON-003-runtime-control-facade]], [[PIGEON-004-edo-status-socket-observability]]) and must respect [[Pigeon Context Map]] §9 decisions 4 (out-of-band operator, no bus membership), 5 (facade first) and 13 (REST baseline). The screen is anchored on the EDO overview graph `core/docs/edo-overview/edo-overview_v071.graphml` (user directive 2026-12-19).

# [[PIGEON-011-edo-bridge]] — EDO Bridge

## Business Context
> **As a** data steward or EDO maintainer
> **I want** one screen called **EDO Bridge** that shows how EDO's sockets, topics and regimo-core entry points connect, and lets me trigger an RDMO pull/get and a Fuseki operation when I need to
> **So that** I can understand and operate the bridge between RDMO, `regimo-core` and Fuseki from Pigeon without inspecting the code, Docker Compose or Kafka by hand — while Pigeon remains an out-of-band operator.

## Current state (verified 2026-12-19, code)

### Pigeon already has the underlying observation and runtime building blocks
- **Runtime facade (PIGEON-003):** `RuntimePort` + `PythonBridgeRuntimeAdapter` backed by `infrastructure/pigeon/src/main/resources/runtime/edo_infra_bridge.py`, delegating component discovery/start/stop/restart to `edo_infra.stack`; REST `RuntimeApiController` (`/api/v1/runtime/components`).
- **Read-only status (PIGEON-004):** `StatusObservationPort`, `FileStatusObservationAdapter` (reads the pub/sub registry snapshot in `PubSubRegistry.to_dict()` shape, sync state and evidence artefacts), `SocketUxProbePort`, `GetEdoStatusUseCase`, `ListSocketsUseCase`, `EdoStatusView`; `MainController.onShowEdoStatus()` opens a text dialog titled "EDO Status"; REST `GET /api/v1/status` and `GET /api/v1/status/sockets`.
- **Desktop pattern (PIGEON-006):** panel model + view/dialog with off-FX background work (`TransformationAdminPanelModel`, `TransformationAdminView`, `TransformationAdminDialog`, `TransformationBackgroundRunner`) and `LucideIconLoader` over the mirrored `resources/icons/lucide/` collection.
- **Configuration:** `infrastructure/pigeon/src/main/resources/application.properties` already defines `pigeon.status.*` paths (`registry-file`, `sync-state-file`, `sync-artifacts-dir`, `evidence-dirs`, `socket-ux-url`, timeouts) and `pigeon.transformations.*` bridge settings.
- **Gap:** there is no single **EDO Bridge** screen, no overview of regimo-core's entry points/impulses, and no Pigeon use case, REST endpoint or desktop action that triggers an RDMO getter or a Fuseki operation. `EdoStatusView` is read-only text and does not trigger anything.

### Communication model — authoritative source
- **SSOT:** `core/src/regimo_core/registry.py` — `PubSubRegistry` with `SocketSpec`, `TopicSpec`, `Publication`, `Subscription`; `to_dict()` / `from_dict()` provide a JSON-serialisable snapshot (handlers omitted); `communication_model()` declares the current model:
  - **Sockets (3):** `regimo-core` (shared engine: RDMO pull, transform, Fuseki store, events), `socket-ux` (ontology-aware API for the front end), `socket-sms` (declarative-only SMS adapter; routes not yet declared).
  - **Topics (7):** `edo.projects.v1` (schema `edo.projects.v1`), `edo.sync.v1` (schema `edo.sync.v1`), `edo.dmp.v1` (schema `madmp-edo`), `edo.transformations.v1` (schema `edo.transformations.v1`), `edo.crate.v1` (schema `ro-crate-1.1`), `edo.pid.request.v1` (schema `edo.pid.request.v1`), `edo.pid.v1` (schema `regimo`).
  - **Publications:** `regimo-core` → `edo.projects.v1`, `edo.sync.v1`; `socket-ux` → `edo.crate.v1`.
  - **Subscriptions:** `socket-ux` subscribes to all seven `edo.*` topics.
- **Documentation:** `core/README.md` describes the communication model, the RDMO sync engine and the generic consuming loop; `core/src/regimo_core/consume.py` exposes `run_consuming_loop(socket, bus_client, ...)`.
- **Existing Pigeon snapshot:** `FileStatusObservationAdapter` reads `pigeon.status.registry-file` (default `data/regimo-core/registry.json`) in `to_dict()` shape and reports `available=false` with a reason when absent. PIGEON-011 must consume this authoritative model, not duplicate it or introduce a Kafka client.

### Anchor diagram — EDO overview graph (v071)
- **Anchor file:** `core/docs/edo-overview/edo-overview_v071.graphml` (yEd 3.25 GraphML, validated against the local patched schema `core/docs/edo-overview/schemas/ygraphml-yed/`). Read-only reference material; Pigeon never writes it.
- **Structure (verified 2026-12-19):** 4 top-level groups (`edo`, `RDMO`, `Platform`, `Publication Object`), 57 nodes incl. 14 group nodes, 60 directed edges; node data keys `category`, `notes`, `url`, `description`; edge data keys `relation`, `url`, `description`; node display labels from yEd `NodeLabel` (first line); nested group ids (`n0::n0`, …).
- **Categories used in the graph:** `Notification` (7), `Transformation` (6), `Domain Event` (6), `Facade & Publishing` (5), `Socket` (4), `Socket & Engine` (3), `Bus & Graph store` (3), `Questionary Capture` (3), `Transformation & Mapping` (2), `Data & Storage` (2), `Infrastructure` (1), `External Platform` (1).
- **Content covered:** sockets (`socket-instrument`, `socket-publisher`, `socket-oep`, `socket-publication`, `socket-founder`, `socket-ux`), `regimo-core engine`/`core trigger`, shared Socket framework, Bus/Kafka + Communication Model, linkml-map Transformations and ingest/emit maps, Fuseki graph store + `fuseki-proto` infrastructure, NovaCrate iframe, Facade (`vue-frontend`), domain events (PIDINST, ROR organisation/funder, ORCID agent, DataCite DOI, maDMP distribution), RDMO capture and the OEP platform.
- **Role:** the **EDO Bridge** screen uses this graph as its anchor — its groups, categories, relations and notes define the screen's information architecture, vocabulary and overview relationships. Live declarations and state still come from authoritative sources (registry, CLI, compose, status artefacts); the anchor never overrides them, and differences/missing live evidence are shown explicitly.

### Impulses of regimo-core — authoritative entry points
- **CLI (`core/src/regimo_core/cli.py`, Click group `regimo-core`):**
  - `sync` — pulls RDMO (project list via `RDMOClient`, maDMPs via export-plugin endpoint), transforms/skolemises, writes Turtle artifacts, updates Fuseki `/projects` default graph (upsert / closure delete / full-replace fallback), and publishes change events on `edo.projects.v1`; supports `--once` / `--loop`, `--interval`, `--kafka`, `--state-file`, `--artifacts-dir`, `--rdmo-url`, `--token`, `--fuseki-url`, `--dataset`, `--fuseki-user`, `--fuseki-password`, `-v` (env-backed defaults). Example: `regimo-core sync --once --kafka localhost:9092 -v`.
  - `consume` — generic consuming loop for a declared socket (default `socket-ux`), using declared ingest topics from the communication model; options `--kafka`, `--group-id`, `--max-events`, `-v`.
  - `pid-request` — scans RDMO project values for PID-bearing answers and emits PID requests on `edo.pid.request.v1`; dry-run when `--kafka` is omitted; used by root compose service `regimo-core-trigger` (`regimo-core pid-request --poll-seconds 24 -v`).
  - `pid-record` — consumes PID reactions on `edo.pid.v1` and records statements into Fuseki; used by root compose service `regimo-core-recorder` (`regimo-core pid-record -v`).
- **Supporting engine modules:** `core/src/regimo_core/sync/{engine,state,events,transform,skolemize}.py`; `SyncEngine`, `SyncResult`, `SyncState`; `optional_bus_publisher` for events.
- **Defaults/endpoints:** `core/src/regimo_core/lib/rdmo.py` `RDMOClient`, `DEFAULT_RDMO_URL = "http://localhost:8000"`, endpoints `/api/v1/projects/projects/` and `/api/v1/madmp/projects/{project_id}/`; `core/src/regimo_core/lib/fuseki.py` `FusekiStore`, `DEFAULT_FUSEKI_URL = "http://localhost:3031"`, `DEFAULT_DATASET = "projects"`, `DEFAULT_USER = "admin"`, `DEFAULT_PASSWORD = "edo-proto"`, endpoints `/{dataset}/{data,update,query}`.
- **Stack context:** root `docker-compose.yml` includes `zookeeper`, `kafka` (`9092`), `schema-registry` (`8081`), `socket-ux` (`8090`), `novacrate` (`3000`), `bus-view` (`8095`), `regimo-core-trigger`, `regimo-core-recorder`, `socket-instrument`. **Fuseki is not in root compose:** it lives in `infrastructure/fuseki-proto/docker-compose.yml` on host port `3031`.
- **Fuseki tooling:** `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py` provides `start`, `stop`, `restart`, `status`, `ping`, `backup`, `list-backups`, `restore`, `load`, `wipe`, plus `trip`, `agnostic-trip`, `crate`.
- **Terminology (verified 2026-12-19):** no code symbol or file named `rdmo_getter` exists in the repository. In this card **“RDMO getter”** means the RDMO pull/get capability: the authoritative `regimo-core sync` / `RDMOClient` path (which also updates Fuseki), with Pigeon's existing read-only `RdmoApiPort` / `FetchProjectsUseCase` as a distinct client-side RDMO read. **“Impulses of regimo-core”** means its operational entry points/triggers (the four CLI commands and the compose services above), not a separate bus protocol entity. If the user intends a different component by either term, confirm before implementation rather than inventing one.

## Scope
1. **EDO Bridge screen (desktop).** Add a screen explicitly titled **EDO Bridge** (e.g. `EdoBridgeView`/dialog reachable from a main-toolbar **EDO Bridge** button; consistent with the PIGEON-006 dialog pattern and existing `LucideIconLoader`). It is anchored on the EDO overview graph `core/docs/edo-overview/edo-overview_v071.graphml` and has four read-only/control sections:
   - **Overview anchor:** render the anchor graph's structures — top-level groups, nodes by `category`, documented `notes`, and `relation` edges — as the navigable overview of EDO's bridge; where an authoritative live source exists, show its state/availability; otherwise show explicit unavailable/absent with reason. Never edit or duplicate the anchor; read-only; direct GraphML parse in Java (no Python needed).
   - **Communication model:** render the authoritative snapshot from `regimo_core.registry.communication_model()` / `PubSubRegistry.to_dict()` (or the existing `StatusObservationPort` registry snapshot when configured): sockets, topics with `schema_id`, publications and subscriptions, plus explicit available/unavailable source/reason. Never duplicate or edit the model; no Kafka client.
   - **regimo-core impulses:** list `sync`, `consume`, `pid-request`, `pid-record` and related compose services (`regimo-core-trigger`, `regimo-core-recorder`) with role, authoritative command/service, configuration/endpoints, and observable availability/state (reuse PIGEON-003 RuntimePort / PIGEON-004 status where possible, including last sync-round/state evidence). Display-only for `consume`; Pigeon must not start a Kafka consumer itself.
   - **Triggers:** plain-language controls for the two systems (see item 3), showing target, scope, confirmation where needed, and the resulting structured outcome/verdict/error.
2. **Ports, use cases and adapters (facade first).** Model the bridge behind Pigeon ports/use cases (e.g. overview read — communication model, impulses and the EDO overview anchor — plus RDMO-getter trigger and Fuseki trigger; exact type names fixed in implementation), reusing `StatusObservationPort`/`RuntimePort` where suitable. Add narrow Python-bridge operations behind a port for authoritative tooling; delegate to `regimo-core` / `fuseki-proto` (or `RDMOClient`/`FusekiStore` through their tooling) instead of re-implementing RDMO REST, transformation, Fuseki HTTP/SPARQL, Docker or compose logic. All triggers run off the JavaFX Application Thread with timeouts and typed failures; no silent fallback.
3. **Controlled triggers for both systems.**
   - **RDMO getter:** trigger the authoritative RDMO pull (`regimo-core sync --once` with configured RDMO/Fuseki/state/artifact settings; expose a clear summary of created/updated/removed/skipped and any errors). If the intended action is only Pigeon's existing read-only RDMO project fetch (`FetchProjectsUseCase`), expose that as a separately labelled read-only action rather than conflating it with the engine sync. Any bus publication remains `regimo-core`'s own configured behaviour; Pigeon itself never joins the bus (decision 4).
   - **Fuseki:** trigger Fuseki operations through `fuseki-proto` CLI / authoritative `FusekiStore` behaviour behind a port; at minimum status/ping, plus explicitly exposed store actions (e.g. backup/load/restore/wipe where configured). Destructive actions (`wipe`, `restore`, clearing/replacing data) require explicit confirmation in desktop and an equivalent explicit confirmation contract in REST; show the affected dataset and outcome loudly. No arbitrary SPARQL mutation UI in Pigeon.
4. **REST surface.** Expose the same use cases under `/api/v1` (e.g. `GET /api/v1/edo-bridge` for model + impulses + availability, `POST /api/v1/edo-bridge/triggers/rdmo-getter`, `POST /api/v1/edo-bridge/triggers/fuseki`; exact paths/JSON fixed in implementation) following the [[Pigeon Context Map]] §9 decision 13 baseline: bearer auth, RFC 9457 problem details, CORS allowlist, shared use cases with the desktop shell (no desktop-to-REST HTTP calls).
5. **Degradation and independence.** Pigeon starts and all other features work when Python, the EDO checkout, Docker, RDMO or Fuseki are absent. Each bridge section reports explicit `unavailable`/`absent` state with the authoritative reason; triggers are disabled or fail loudly (never silently succeed or mutate state). Pigeon remains independent of socket-ux and every EDO part (decision 4).
6. **Tests and docs.** Fixture-based registry/model and GraphML-anchor parsing tests; bridge adapter/use-case tests with stubbed authoritative tooling (including absent/failed/timeout cases); REST contract tests; desktop view-model tests including trigger confirmation and off-FX execution; docs/config updated in `infrastructure/pigeon/README.md`, `.env.example`, `docs/openapi.yaml` naming the verified source paths, endpoints and degradation contract.

## Task decomposition (parallel friendly)

T01 is the **serial foundation** (domain/ports/use cases/config/shared Python bridge protocol). Once T01 lands, **T02–T07 are independent and can run in parallel** by separate agents on disjoint files, each validating its own adapter/script/REST/UI surface against the T01 contract. T08 integrates docs/degradation/e2e after the implementation tasks.

| Task | Deliverable (disjoint write scope) | Depends on | Wave |
|---|---|---|---|
| [[PIGEON-011-T01-edo-bridge-contract-foundation]] | Domain types (incl. `EdoOverviewGraph`), ports (incl. `EdoOverviewGraphPort`), use cases, `AppConfig.EdoBridge` (incl. `overviewGraphml`), shared `edobridge/edo_bridge_common.py` and bridge protocol contract; unit tests with fake ports. | — | 0 (serial) |
| [[PIGEON-011-T02-communication-model-adapter]] | `model_bridge.py` + `PythonBridgeEdoBridgeModelAdapter` + `GraphMlEdoOverviewGraphAdapter` + tests: authoritative communication model as `RegistrySnapshot` and the EDO overview anchor graph (v071). | T01 | 1 (parallel) |
| [[PIGEON-011-T03-regimo-core-impulses-adapter]] | `impulses_bridge.py` + `PythonBridgeEdoBridgeImpulsesAdapter` + tests: `regimo-core` CLI impulses and compose services; `consume` display-only. | T01 | 1 (parallel) |
| [[PIGEON-011-T04-rdmo-getter-trigger-adapter]] | `rdmo_trigger_bridge.py` + RDMO getter trigger adapter + tests: one-shot authoritative `regimo-core sync` and structured summary. | T01 | 1 (parallel) |
| [[PIGEON-011-T05-fuseki-trigger-adapter]] | `fuseki_trigger_bridge.py` + Fuseki trigger adapter + tests: status/ping/backup/restore/load/wipe with confirmation gate. | T01 | 1 (parallel) |
| [[PIGEON-011-T06-edo-bridge-rest-api]] | REST controller/DTOs/tests under `/api/v1/edo-bridge` over T01 use cases, auth/CORS/problem mapping, OpenAPI fragment. | T01 | 1 (parallel) |
| [[PIGEON-011-T07-edo-bridge-desktop-ui]] | Desktop **EDO Bridge** panel model/view/dialog anchored on the overview graph, FXML/toolbar wiring, trigger controls off the FX thread + tests. | T01 | 1 (parallel) |
| [[PIGEON-011-T08-docs-degradation-e2e]] | README/.env/openapi docs (incl. anchor path/config), degradation guarantees, integration/e2e tests and end-to-end validation. | T02–T07 | 2 (integration gate) |

Cross-validation rule (agent workflow): parallel agents validate each other's work against the T01 contract before T08 integration; T08 is the final gate that runs the full Pigeon suite and the end-to-end bridge flow. Parallel agents must not modify T01 types/ports/shared `edo_bridge_common.py` (or each other's adapter scripts/REST/desktop files) without escalating.

## Done Means…
- A desktop screen named **EDO Bridge** (and the equivalent `/api/v1/edo-bridge` REST surface) displays the current communication model — sockets, topics/schema ids, publications, subscriptions — from the authoritative regimo-core registry snapshot, with an explicit unavailable state when the evidence is absent.
- The **EDO Bridge** screen (and REST overview) presents the EDO overview anchored on `core/docs/edo-overview/edo-overview_v071.graphml` — groups, categories, nodes, notes and `relation` edges — with an explicit unavailable state when the anchor file is absent; the anchor stays read-only and live sources remain authoritative.
- The screen lists regimo-core's impulses (`sync`, `consume`, `pid-request`, `pid-record`) and their related stack services with truthful availability/state; `consume` is never run as a Pigeon bus consumer.
- The user can trigger an RDMO getter (authoritative `regimo-core sync --once` / defined read path) and a Fuseki operation from the screen and REST, with the affected dataset/operation and result shown; long-running work never blocks the FX thread; destructive Fuseki actions require confirmation.
- Pigeon reuses `RuntimePort`/`StatusObservationPort` and authoritative tooling behind ports, duplicates neither the communication model nor RDMO/Fuseki logic, and never joins the Kafka bus.
- Missing Python/EDO/Docker/RDMO/Fuseki yields explicit unavailable states and never prevents Pigeon startup; tests green and docs updated.

## Notes / Decisions
- **Decision (2026-12-19):** the screen name is **EDO Bridge** (title exactly "EDO Bridge"), per the user directive; it extends PIGEON-004's read-only status rather than replacing the existing EDO Status view.
- **Decision (2026-12-19):** communication model is read from `core/src/regimo_core/registry.py` (`communication_model()` / `PubSubRegistry.to_dict()`) or the existing PIGEON-004 registry snapshot; EDO remains the SSOT and Pigeon never duplicates or publishes the model ([[Pigeon Context Map]] §3, §9 decision 4).
- **Decision (2026-12-19):** out-of-band operator — Pigeon never creates a Kafka client, never subscribes/publishes on the bus and does not run `regimo-core consume` inside its process (decision 4). Triggering `regimo-core sync` invokes authoritative tooling; any events it emits are regimo-core's action under its own configuration.
- **Decision (2026-12-19):** facade first — delegate to `regimo-core` and `fuseki-proto`/`FusekiStore` behind ports/bridges; no Docker/compose, RDMO REST, transformation or Fuseki HTTP/SPARQL logic in Pigeon (decision 5; conversions tracked in [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]]).
- **Terminology note (2026-12-19):** “RDMO getter” has no literal symbol in the repo; this card treats it as the RDMO pull/get capability (`regimo-core sync` / `RDMOClient`) and keeps Pigeon's existing `RdmoApiPort` project fetch distinct. “Impulses” are regimo-core's CLI entry points/services listed in Current state. Confirm before implementation if a different component is meant.
- **Decision (2026-12-19):** destructive Fuseki actions require explicit confirmation and loud reporting; long-running triggers run through the background-runner pattern and shared use cases with REST (decision 13).
- **Decision (2026-12-19):** the **EDO Bridge** screen is anchored on the EDO overview graph `core/docs/edo-overview/edo-overview_v071.graphml` (yEd GraphML; 4 top groups, 57 nodes incl. 14 groups, 60 relation edges; node `category`/`notes`/`url`/`description`, edge `relation`/`url`/`description`). The screen's overview information architecture and vocabulary follow the graph; the file is read-only (path configurable via `PIGEON_EDO_BRIDGE_OVERVIEW_GRAPHML`, default `<edoRepoRoot>/core/docs/edo-overview/edo-overview_v071.graphml`), and live state/declarations still come from the authoritative sources (registry, CLI, compose, status). Missing/malformed anchor → explicit unavailable with reason.

## Traceability
- [[Pigeon Context Map]] §2 (context 2 · EDO Runtime Control), §3 (Runtime Control → tooling / communication model relationships), §4 (glossary: socket, topic, registration, subscription), §6 (implementation status), §7 Phase 2, §9 decisions 4, 5, 13 · [[Pigeon DDD]] · [[Pigeon-EDO-Dependencies]].
- EDO strategic design: [[Context Map]] (Communication Model, socket-ux, regimo-core) · `core/README.md` (RDMO sync engine, generic consuming loop).
- Anchor graph: `core/docs/edo-overview/edo-overview_v071.graphml` (yEd 3.25; patched local schema `core/docs/edo-overview/schemas/ygraphml-yed/README.md`).
- Related cards: [[PIGEON-001-headless-rest-backend]], [[PIGEON-003-runtime-control-facade]], [[PIGEON-004-edo-status-socket-observability]], [[PIGEON-006-steward-workflow-model]], [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
- Code/docs: `core/src/regimo_core/registry.py`, `core/src/regimo_core/cli.py`, `core/src/regimo_core/consume.py`, `core/src/regimo_core/sync/{engine,state,events,transform,skolemize}.py`, `core/src/regimo_core/lib/{rdmo,fuseki,bus}.py`, `core/README.md`, root `docker-compose.yml` (`regimo-core-trigger`, `regimo-core-recorder`, `socket-ux`, `bus-view`, `kafka`, `schema-registry`), `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`, `infrastructure/fuseki-proto/docker-compose.yml`, `infrastructure/pigeon/src/main/resources/runtime/edo_infra_bridge.py`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/status/*`, `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/{MainController,EdoStatusView,TransformationAdminPanelModel,TransformationBackgroundRunner}.java`, `infrastructure/pigeon/src/main/resources/application.properties`.
