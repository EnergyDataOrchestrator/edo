---
type: design-doc
title: "Pigeon conforms to Domain-Driven Design — evidence, advantages and gaps"
status: draft               # draft | review | accepted
created: 2026-12-19
owner: "@me"
branch: "feat/pigeon-steward-interface"
tags:
  - design
  - ddd
  - pigeon
related:
  - "[[Pigeon Context Map]]"
  - "[[Steward-Workflow-and-Pigeon]]"
  - "[[DDD]]"
  - "[[Context Map]]"
---

# Pigeon conforms to Domain-Driven Design — evidence, advantages and gaps

> **One-liner:** Pigeon's existing code already has the *shape* of a hexagonal, DDD-lite application — ports and adapters around a small immutable domain, use cases as application services — but it is a **starter domain**, not a finished one. The strategic design ([[Pigeon Context Map]]) supplies the missing bounded contexts; this note records honestly what is evidence already and what is gap.

Grounded in: `infrastructure/pigeon` (code of 2026-12-19), the strategic design in [[Pigeon Context Map]], EDO's own conformance note [[DDD]], and the EDO glossary in [[Context Map]].

> **Reading note — present vs. target.** Sections 1.1 and 1.2 cite only what exists in the code or in the accepted strategic design. Section 1.4 lists gaps without softening them. Section 3 states where Pigeon deliberately stops.

---

## 1 · Why Pigeon conforms — the evidence

### 1.1 Strategic design

| DDD concept | Where it lives in Pigeon | Why it is genuine |
|---|---|---|
| **Domain vision statement** | [[Pigeon Context Map]] header | One paragraph says what Pigeon *is*: the data steward's cockpit for EDO (launch/monitor EDO and its sockets, administer RDMO questionaries/exporters, walk the feasibility workflow 01–12). |
| **Subdomain classification** | Context Map §1 | Two **core** subdomains (Steward Workflow; EDO Operations & Socket Observability), four **supporting** (Exporter & Questionary Admin; Project Capture; RO-Crate Curation; Publication), two **generic** (Desktop shell; Configuration). Modelling effort is deliberately spent on the core. |
| **Bounded contexts** | Context Map §2 — eight contexts, each with a code or tooling home and its own language | Contexts map to real package/module boundaries (`application/ports`, `application/usecases`, `domain`, `infrastructure`, `presentation`) or to external authoritative tools (`infrastructure/edo_infra`, `rdmo-steward`, `fuseki-proto`). Runtime Control and Exporter & Questionary Admin now have code behind ports (`RuntimePort`, `ExporterAdminPort`; PIGEON-003/005, `71a4f6f`), and Steward Workflow has the transformation slice (PIGEON-006-T01..T06) with minimal workflow types in `edu.kit.iai.workflow`; the remaining Steward Workflow depth is explicitly marked *target* — not faked. |
| **Ubiquitous language** | Context Map §4 glossary seed | Identifiers in code are the glossary terms: `Project`, `ProjectDetail`, `RoCrate`, `PublicationResult`, `RdmoApiPort`, `EditorPort`, `OpenEnergyPlatformPort`, `MarkDirty` semantics (`hasUnsavedChanges`). Language frictions are listed for retirement ("Pigeon" app vs `pigeon` model; "editor"; "project"). |
| **Context map relationships** | Context Map §3 | **Anti-Corruption Layers** to RDMO/OEP/NovaCrate (the ports), **Customer/Supplier** from Steward Workflow to capability contexts, **Conformist** to `rdmo-steward` (exporter/variant authority) and to the EDO Communication Model (pub/sub registry read-only, never duplicated), **out-of-band operator** towards the EDO contexts (no bus membership: reads registries/sync state/evidence, invokes authoritative tooling), **optional Open Host Service** from socket-ux for the Questionary Wizard (embedded UI when present), and **facade first** — Pigeon runs independently of the presence of any other EDO part. |
| **Own repository boundary** | `infrastructure/pigeon` is its own git repository (`gitlab.kit.edu/…/pigeon`) | A bounded context's physical boundary matches its declared boundary: Pigeon cannot silently reach into EDO core code; it talks to it through CLIs, HTTP ports and EDO's declared models. |

### 1.2 Tactical design

| DDD building block | Materialisation (`edu.kit.iai`) | Guard / note |
|---|---|---|
| **Ports (domain-facing interfaces)** | `application/ports/RdmoApiPort` (`fetchActiveProjects`, `fetchProjectDetail`), `EditorPort` (`openInEditor`, `getEditedCrate`, `hasValidContent`), `OpenEnergyPlatformPort` (`publish` → `PublicationResult`); typed failures `ProjectNotFoundException`, `RdmoApiException` | Foreign payloads never reach use cases directly; exceptions are part of the port contract. |
| **Adapters** | `infrastructure/RdmoApiClient` (GET `{rdmo.base}/api/v1/projects/projects/` and `/{id}/`, `Authorization: Token <token>`), `RdmoProjectMapper`, `NovaCrateEditorAdapter(TextArea, RoCrateSerializer)`, `RoCrateSerializer` (Jackson), `OpenEnergyPlatformClient` (POST `{oep.base}/api/v0/metadata/publications/`) | One adapter per foreign system; mapper isolates field naming (RDMO attribute paths → `rdmoFields`). Target for editing (decided 2026-12-19): embedded WebView with edits returned over NovaCrate's iFrame interface. |
| **Application services (use cases)** | `FetchProjectsUseCase` (filters active, sorts by title), `LoadProjectUseCase` (detail → crate), `PublishProjectUseCase` (validate → publish) | Use cases orchestrate ports and domain objects; no transport or UI types in signatures. |
| **Domain validation** | `RoCrateValidator` — validates a crate before publication | Publication gate lives in the domain/application layer, not in the controller. |
| **Immutable value-like objects** | `Project` (id, title, description, status, metadata; `isActive()`; builder), `ProjectDetail` (id, title, `rdmoFields`), `PublicationResult` (`Map.copyOf` collections) | Immutability + builders keep construction explicit; state cannot be mutated after leaving the use case. |
| **Mutable entity by design** | `RoCrate` (`projectId`, mutable `metadataGraph` as Jackson `JsonNode`, `markDirty` / `clearDirtyFlag` / `hasUnsavedChanges`) | Mutation is intentional: the crate is the steward's working draft; the **dirty state** is domain state, not UI state. |
| **Composition root** | `PigeonApplication` boots Spring, loads `main_view_pigeon.fxml`, wires `MainController.setUseCases(...)`; headless REST runs via the Maven profile `headless` (`edu.kit.iai.infrastructure.PigeonServerApplication`, `spring.main.web-application-type=servlet` pinned per launch) on `pigeon.api.port` default `8091` (PIGEON-001, `71a4f6f`; desktop stays `NONE`) | Dependencies are injected at startup; the controller receives use cases rather than constructing adapters. Headless REST baseline closed in Context Map §9 decision 13 and delivered by [[PIGEON-001-headless-rest-backend]]. |
| **Thin presentation** | `presentation/MainController` (`initialize`, `setupNova`, `onProjectSelected`, `onRefreshProjects`, `onPublishRequested`), `presentation/rest/ProjectApiController` (`@RequestMapping("/api")`, `GET /projects`) | Controller translates UI/HTTP ↔ use-case calls; no domain decisions. |
| **Test** | `FetchProjectsUseCaseTest` plus the Phase 1–2 and transformation-slice suites (527 offline tests green in the `infrastructure/pigeon` working tree; headless, REST, ports/adapters and the PIGEON-006-T01..T06 transformation slice) | The use-case rule (active-filter + title-sort) stays pinned; structural and domain tests now guard the newer ports and the derived step 06/07 state. |

### 1.3 The audit trail (honest, 2026-12-19)

- **What was verified:** package layout, port signatures, use-case names, domain classes, adapter behaviour, `application.properties` values, controller wiring, and the single test — all read from the checked-out code at `ffc4058` (clean).
- **What was *not* found:** no aggregate invariants beyond `RoCrateValidator`, no domain events, no repository abstraction for the crate, no tests for adapters/mappers/validator, and at this baseline no code for three of the eight bounded contexts (addressed since by PIGEON-001..005 in `71a4f6f` and the PIGEON-006 transformation slice — see the status note in §1.4).

### 1.4 Gaps and debts (should be closed in Phase 1–4, see Context Map §7)

| Gap | Evidence | Consequence |
|---|---|---|
| **Jackson leaks into the domain** | `RoCrate.metadataGraph` is a `JsonNode` | Domain is coupled to a serialisation library; swapping format or adding invariants on the graph needs care. Target: a domain metadata graph or validated value object. |
| **Bespoke mapping diverges from EDO's declarative paradigm** | `RoCrateMapper` is an in-process transcription; EDO builds crates through linkml-map transformations (step 09, [[FEAT-004-pigeon-madmp-edo]]) | Drift risk whenever maDMP/regimo change; must be replaced by or proven at parity with the EDO route. |
| **Legacy `service/` package bypasses ports** | `RDMOService`, `orkg/OrkgRestApiQuery`, `oep/OpenAPI.yaml`, `http-client.private.env.json` | Second, inconsistent integration path; can reach the network without an ACL. Retire behind ports or delete if unused. |
| **Anemic starter domain** | Domain objects are mostly data + builder; business rules live in use cases/mappers | Fine while small; invariant-rich behaviour (crate completeness, publication eligibility) belongs on the aggregate. |
| **Config hygiene** | `pigeon.rdmo.base-url=http://localhost:8484` (stale — RDMO runs on `:8000`), `server.port=8081` collides with the Confluent Schema Registry in root `docker-compose.yml`, hardcoded dev token in tracked `application.properties` | Misconfigured instances and leaked secrets; move to environment/`.env` written by `edo-infra`. |
| **Headless (REST) mode is not wired** | `PigeonServerApplication` exists, but `spring-boot-maven-plugin` `mainClass` is `PigeonLauncher` (JavaFX) and `application.properties` sets `spring.main.web-application-type=none` globally; `server.port=8081` collides with the Confluent Schema Registry in root `docker-compose.yml` | `mvn spring-boot:run` does not start the REST server today; the only endpoint is `GET /api/projects`. The headless REST backend is decided as the future API for other clients (2026-12-19, Context Map §9); baseline surface, auth, port and launcher are closed in §9 decision 13; implementation is pending ([[PIGEON-001-headless-rest-backend]]). |
| **`EditorPort` is not NovaCrate editing yet** | `NovaCrateEditorAdapter` edits a JavaFX `TextArea`; `MainController.setupNova()` loads `https://kit.edu` and only receives `postMessage({target:'novacrate', type:'LOAD_CRATE', metadata:…})`; NovaCrate URL is not configurable | The name promises more than the code does; step 10 remains partial. Target decided (2026-12-19): embedded WebView, edits returned to the crate over NovaCrate's iFrame interface; URL and iFrame contract wiring still open. |
| **Documentation describes a legacy target** | `docs/interfaces.md` still sketches a Neo4j "Internal Knowledge Graph" and EDO-Core orchestration; actual EDO target is regimo + Fuseki + communication model | Readers can be misled; align docs with [[Context Map]] or mark as historical. |
| **Thin tests** | Only `FetchProjectsUseCaseTest` | Mappers, validator, adapters, controller wiring are unguarded; a DDD score claim would be premature. |
| **Leftover model** | `model/CrateProject` record (`saveAsRoCrate`) | Duplicate of `RoCrate`/`Project`; retire. |

> **Status note (2026-12-19, after Phase 1–2 at `71a4f6f` and the PIGEON-006 transformation slice).** Closed: *Legacy `service/` package* and *Leftover model* (`service/` and `CrateProject` retired; PIGEON-002), *Config hygiene* (env/`.env` placeholders, RDMO URL fixed, port `8091`; PIGEON-002), *Headless (REST) mode* (profile `headless`, `/api/v1`; PIGEON-001), *Thin tests* (527 offline tests). Partially addressed: *`EditorPort` / NovaCrate* (URL configurable via `PIGEON_NOVACRATE_URL`; embedded WebView/iFrame return still open), *Documentation describes a legacy target* (PIGEON-002 docs; check before quoting old notes). Still open: *Jackson leaks into the domain*, *Bespoke mapping diverges from EDO's declarative paradigm*, *Anemic starter domain*. The Steward Workflow context has its first slice (steps 06/07 derived through `TransformationStepStateProvider`); the full catalogue, journeys and gates remain target.

---

## 2 · What this conformance buys us (the advantages)

1. **New sources and sinks are adapters, not surgeries.** A second target platform (Zenodo) or a different RDMO base is a new implementation of `OpenEnergyPlatformPort` / a config change — use cases and the editor stay untouched.
2. **One backend, several interfaces.** JavaFX desktop and the Spring REST controller (`ProjectApiController`) are built on the same use cases (the REST controller exists; the headless REST backend is decided as the future API for other clients, 2026-12-19); the future Steward Workflow panels, CLI or web UI can join without duplicating logic.
3. **The workflow composes capabilities instead of re-implementing them.** When Steward Workflow owns steps 01–12, each step calls a capability context's use case/port or the authoritative CLI; EDO's domain logic stays in EDO.
4. **One language across Pigeon and EDO.** Reusing EDO's glossary (Socket, Registration, Verdict, Dry-run, Notification, Transformation, Verdict) means design notes, Pigeon identifiers and EDO registry vocabulary agree; the Context Map §4 frictions make remaining mismatches visible.
5. **Bounded blast radius.** Eight bounded contexts and physical boundaries (own git repo, ports, CLIs) keep changes local: a UI change cannot corrupt mapping logic; a mapping change cannot break RDMO transport.
6. **Incremental evolution is viable.** The existing code is already hexagonal enough that Phase 1 (config/legacy cleanup) and Phase 2 (runtime/exporter ports) are additive, not rewrites.
7. **Honesty is maintainable.** Because present-vs-target is recorded per context (§6 of the Context Map) and this gap table exists, the design cannot quietly claim conformance it does not have.
8. **Out-of-band and independently runnable.** Pigeon participates in no EDO bus and requires neither socket-ux nor any other EDO part to be running (decided 2026-12-19); it observes state and invokes authoritative tooling, and reaches UX surfaces such as socket-ux's Questionary Wizard as an embedded UI only when they are present.

---

## 3 · Where Pigeon deliberately stops

Pigeon is an **orchestrator and operator cockpit, not a second semantic core**:

- **No re-implementation of EDO's semantic core.** Transformations, the transformation registry, the pub/sub registry, the graph store (Fuseki/regimo) and catalog/questionary semantics remain owned by EDO's bounded contexts. Pigeon reads the registries and invokes the authoritative tooling / transformations (target: through published ports), and shows the results.
- **No duplicate exporter-install authority.** Pigeon surfaces one flow and delegates to `rdmo-steward exporters` — the single authority decided 2026-12-19; `edo-infra install-exporter` is retired/redirected (Context Map §9), not grown a third time.
- **No process supervision initially (facade first, decided 2026-12-19).** Runtime Control is a facade over `edo-infra`/`fuseki-proto`/docker compose behind ports; only if those CLIs become libraries should supervision move into Pigeon. The CLI-to-library conversions are tracked in [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
- **No generic-subdomain ceremony.** The Desktop Shell and Configuration contexts stay thin: FXML controllers, Spring wiring, properties/env. No aggregates or domain events for plumbing.
- **No bus membership (out-of-band operator, decided 2026-12-19).** Pigeon publishes to and subscribes on no EDO topic; it reads registries/sync state/verdict evidence and invokes authoritative tooling. It runs independently of socket-ux and of any other EDO part; the Questionary Wizard lives on socket-ux and is embedded as a UI only when socket-ux is present.
- **No invented workflow state machine.** Step/gate/evidence semantics are derived from artefacts and evidence, never hand-set: the transformation slice already derives steps 06/07 through `TransformationStepStateProvider` with a reason and evidence (PIGEON-006-T05); the full step catalogue 01–12, journeys (LL/HL) and gates are implemented with the same discipline (invariants, tests) as the Steward Workflow context grows. A Journey is recorded as a vault note under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (decided 2026-12-19), not as hidden state.

> **Bottom line:** Pigeon conforms to DDD *in structure* (strategic context map + hexagonal tactical design in code) and *in intent* (one language with EDO, orchestrator not core). It does **not** yet conform in depth — the domain is partly anemic, a JSON library leaks into the domain, and the Steward Workflow context is still a partial slice (transformation slice T01–T06 delivered; full catalogue/journeys/gates target). The gap is narrowing: Phase 1–2 (`71a4f6f`) delivered the Runtime Control and Exporter Admin contexts behind ports plus headless REST and config hygiene, and the 527-test suite now guards them; closing the rest remains additive work behind existing ports, not a re-architecture.
