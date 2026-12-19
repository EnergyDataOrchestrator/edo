---
type: design-doc
title: "Pigeon Context Map — DDD Strategic Design (Phase 0)"
status: draft               # draft | review | accepted
created: 2026-12-19
owner: "@me"
branch: "feat/pigeon-steward-interface"
tags:
  - design
  - ddd
  - context-map
  - pigeon
related:
  - "[[Pigeon DDD]]"
  - "[[Steward-Workflow-and-Pigeon]]"
  - "[[Context Map]]"
  - "[[Pigeon-to-regimo-usability-plan]]"
---

# Pigeon Context Map — DDD Strategic Design (Phase 0)

> **Domain Vision Statement (distilled):** Pigeon is the **data steward's cockpit for EDO**. It is the single interface through which a steward (1) **launches and monitors EDO and its sockets**, (2) **installs, updates and removes RDMO questionaries and exporters**, and (3) **walks a research project through the EDO feasibility workflow** — steps 01–11 for the low-level measurement series and step 12 for the high-level project application. Pigeon is a *facade and orchestrator*: the semantic core (regimo, transformation registry, communication model) stays EDO's source of truth; Pigeon makes it operable by a human.

Grounded in: `infrastructure/pigeon` (code, `docs/interfaces.md`, `docs/activities.md`, `docs/questionary.md`), the 2026-12-19 directive (see §9), the EDO strategic design ([[Context Map]]), the feasibility workflow ([[00_Index]], fragments 01–12), and [[Pigeon-to-regimo-usability-plan]].

> **Reading note — present vs. target.** Pigeon's Java code implements the original slice (*fetch an RDMO project → map it to an RO-Crate → edit JSON → publish to OEP*) plus, in `infrastructure/pigeon` commit `71a4f6f`, the Phase 1–2 capability contexts (headless REST, config hygiene, **Runtime Control**, **Exporter & Questionary Administration**, EDO status/socket observability; cards PIGEON-001..005). The **Steward Workflow** context is in-progress: the transformation slice ([[PIGEON-006-T01-transformation-registry-facade]] … [[PIGEON-006-T06-transformation-desktop-cockpit]], working tree on top of `71a4f6f`, 527 tests green) delivers the transformation registry/detail/verification/ways/demo, the step 06/07 state provider and the desktop cockpit; the full step catalogue 01–12, journeys (LL/HL), gates, Journey-note rendering and `/api/v1/journeys` remain target. Where the target needs EDO's authoritative tooling (`infrastructure/edo_infra`, `rdmo-steward`, `fuseki-proto`), Pigeon calls it behind ports and never re-implements it. Every status claim in §6 is verified against the code of 2026-12-19.

---

## 1 · Subdomain classification

| Type | Subdomain | Rationale |
|---|---|---|
| **Core** | **Steward Workflow** (steps 01–12, gates, evidence, verdicts) | The steward's guided journey is the reason Pigeon exists as a product; no commodity tool knows EDO's feasibility path or its evidence (verify verdicts, parity, crates). |
| **Core** | **EDO Operations & Socket Observability** (launch, monitor, socket health) | Correlating process lifecycle with EDO's own communication model — registered sockets, subscriptions, sync rounds, verify status — is domain-specific; only the process plumbing is generic. |
| **Supporting** | **Exporter & Questionary Administration** | Necessary and specific to RDMO/EDO, but the knowledge (variants, exporter specs) is owned by EDO's Questionary Capture context; Pigeon adds a safe guided shell over `rdmo-steward` / `edo-infra`. |
| **Supporting** | **Project Capture (RDMO)** | Adapter to the RDMO instance; the pivot model already exists (`schema/rdmo_model/rdmo.linkml.yaml`) and the source variants in `schema/source_models/pigeon/variants/`. |
| **Supporting** | **RO-Crate Curation** | Assembly, validation, editing and serialisation of the crate. Today a local mapper; target orchestration of EDO's transformations + NovaCrate. |
| **Supporting** | **Publication** | Validation gate + sink adapters. The sinks themselves belong to EDO's target-platform sockets (CF4); Pigeon only orchestrates the act. |
| **Generic** | Desktop shell / REST presentation (JavaFX, Spring Boot, WebView) | Commodity UI and transport plumbing; no domain language. |
| **Generic** | Configuration & credentials (`application.properties`, `.env`, tokens) | Commodity configuration; must stay thin and must never carry secrets in tracked files. |

> **Where the best modelling effort goes:** **Steward Workflow** and **EDO Operations & Socket Observability**. Everything else stays a deliberately thin, declarative shell over EDO's published models and existing CLIs.

---

## 2 · Bounded contexts

| # | Bounded context | Lives in | Its language | Notes |
|---|---|---|---|---|
| 1 | **Steward Workflow** | Specification: `projecting_spaces/EDO/Artefacts/07_Fragments/` (01–12) · Pigeon code: `edu.kit.iai.workflow` (minimal workflow types `WorkflowStep`, `StepState`, `ArtefactRef`, `Evidence`, `Gate` + `TransformationStepStateProvider` for steps 06/07; full Steward Workflow still target) | journey, step, artefact, deliverable, gate, evidence, verdict, dry-run, workflow run | Composes the other Pigeon contexts through their ports/use cases. The transformation slice (PIGEON-006-T01..T06) derives steps 06/07 from EDO evidence; full step catalogue 01–12, `Journey` (LL/HL), gates, Journey-note rendering and `/api/v1/journeys` remain target ([[PIGEON-006-steward-workflow-model]]). |
| 2 | **EDO Runtime Control** | Today: `infrastructure/edo_infra` (`stack.py`, `instance.py`, `setup_instance.py`, `admin_tui.py`), `infrastructure/fuseki-proto` CLI, root `docker-compose.yml` · Pigeon: `RuntimePort` + `PythonBridgeRuntimeAdapter` (PIGEON-003, `71a4f6f`), `RuntimeApiController` | component, stack, runtime state, health, heartbeat, sync round, socket, registration, subscription, topic, log | Pigeon becomes the operator's facade over the existing authoritative tooling. Socket observability reads the EDO communication model (pub/sub registry) instead of re-implementing it (StatusObservationPort / SocketUxProbePort, PIGEON-004). |
| 3 | **Exporter & Questionary Administration** | Today: `infrastructure/edo_infra/src/edo_infra/install_exporter.py`, `install_pigeon_questionary.py`, `install_questionary.py` · `components/socket-rdmo/rdmo-steward/src/rdmo_steward/{exporters,variants,preview,seed,dropin,cli,tui}.py` · model: `schema/source_models/pigeon/variants/` · Pigeon: `ExporterAdminPort` + `PythonBridgeExporterAdminAdapter` (PIGEON-005, `71a4f6f`), desktop admin panel | exporter, registration, install, remove, preview, questionary, variant, catalog, attribute, option set | **`rdmo-steward exporters` is the single authority** for exporter install/remove (decision 2026-12-19); `edo-infra install-exporter` retires/redirects. The Questionary Wizard UX belongs to socket-ux (see independence note below and §9), not to this install context. |
| 4 | **Project Capture (RDMO)** | `application/ports/RdmoApiPort.java`, `application/usecases/FetchProjectsUseCase.java`, `LoadProjectUseCase.java`, `infrastructure/RdmoApiClient.java`, `RdmoProjectMapper.java`, `domain/Project.java`, `ProjectDetail.java`, `presentation/rest/ProjectApiController.java` | project, project detail, answer, attribute path, status (active) | Read side implemented (list active projects, load detail). Creation/seed/DOI drop-in/answer editing are target; today they live in `edo-infra` and `rdmo-steward`. |
| 5 | **RO-Crate Curation** | `domain/RoCrate.java`, `application/usecases/RoCrateMapper.java`, `RoCrateValidator.java`, `application/ports/EditorPort.java`, `infrastructure/NovaCrateEditorAdapter.java`, `RoCrateSerializer.java`, `model/CrateProject.java` | RO-Crate, metadata record, root data entity, draft, dirty state, validation error, editor | Implemented as a bespoke in-process RDMO → RO-Crate mapping plus JSON text editor and WebView push to NovaCrate. **NovaCrate integration decided:** embedded WebView; edits return to the crate over NovaCrate's iFrame interface (2026-12-19). Target: parity with EDO's internal format / regimo and the generation step 09. |
| 6 | **Publication** | `application/ports/OpenEnergyPlatformPort.java`, `application/usecases/PublishProjectUseCase.java`, `infrastructure/OpenEnergyPlatformClient.java`, `domain/PublicationResult.java`, `service/oep/OpenAPI.yaml` | publication, publication result, target platform (OEP), validation gate | Implemented for OEP via direct HTTP POST; target: publish through EDO's target-platform socket/emit map (CF4, step 11), other sinks behind the same port. |
| 7 | **Desktop Shell & Presentation** (generic) | `PigeonApplication.java`, `PigeonLauncher.java`, `presentation/MainController.java`, `presentation/rest/ProjectApiController.java`, `main_view_pigeon.fxml`, `resources/www/*`, `infrastructure/PigeonServerApplication.java`, `AppConfig.java` | view, controller, window, WebView, REST endpoint | Spring context inside JavaFX; global `spring.main.web-application-type=none`. `PigeonServerApplication` exists, but `spring-boot-maven-plugin` `mainClass` is `PigeonLauncher` and `mvn spring-boot:run` starts the desktop launcher — the headless REST mode is not wired yet; the headless REST backend is decided as the future API for other clients (2026-12-19, see §9), wiring and port fix pending (§6). Pigeon runs independently of socket-ux and any other EDO part. No domain language. |
| 8 | **Configuration & Credentials** (generic) | `src/main/resources/application.properties`, `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/AppConfig.java`, root `.env` (written by `edo-infra`) | configuration key, instance, base URL, API token | Hardcoded dev RDMO token, stale RDMO URL (`:8484`), port conflict (`8081`) — see §6. Secrets belong in environment, not in tracked properties. |

> **Pigeon independence & socket-ux (decision 2026-12-19):** Pigeon runs independently of the presence of any other EDO part (including socket-ux). socket-ux is EDO's bridge between EDO and every possible user experience, including Pigeon; the **Questionary Wizard lives on socket-ux** even when it is only accessible through Pigeon. When socket-ux is present, Pigeon reaches the Questionary Wizard as an embedded UI (decision 2026-12-19).

> **Naming note:** `pigeon` in `schema/source_models/pigeon/` is EDO's **source model / questionary variants** (Context 6 of the EDO map, *Questionary Capture*) — not Pigeon the application. The two are related but distinct contexts (see language frictions in §4).

---

## 3 · Context map (relationships)

```mermaid
graph TD
    subgraph Pigeon ["PIGEON — steward cockpit"]
        WF["1 · Steward Workflow<br/>(steps 01–12, gates, evidence)"]
        RT["2 · EDO Runtime Control<br/>(launch, stack, sockets)"]
        EX["3 · Exporter & Questionary Admin"]
        PC["4 · Project Capture (RDMO)"]
        RC["5 · RO-Crate Curation"]
        PB["6 · Publication"]
        UI["7 · Desktop Shell / REST (generic)"]
    end

    UI --> WF
    UI --> PC
    UI --> RC
    UI --> PB
    UI -.-> SUX

    WF --> RT
    WF --> EX
    WF --> PC
    WF --> RC
    WF --> PB

    RDMO["RDMO instance"]
    OEP["Open Energy Platform"]
    NOVA["NovaCrate"]
    SUX["EDO · socket-ux<br/>(UX bridge, Questionary Wizard)"]
    INFRA["edo-infra / fuseki-proto CLIs"]
    STEW["rdmo-steward (exporters, variants)"]
    CM["EDO · Communication Model<br/>(pub/sub registry, bus)"]
    TR["EDO · Transformation Registry<br/>(linkml-map specs, engines)"]
    QC["EDO · Questionary Capture<br/>(pigeon variants)"]
    REG["EDO · regimo Ontology"]
    PRJ["EDO · Projection & Persistence"]

    PC -- "ACL: RdmoApiPort" --> RDMO
    PB -- "ACL: OpenEnergyPlatformPort" --> OEP
    RC -- "EditorPort" --> NOVA
    RT -- "lifecycle via Open Host Service" --> INFRA
    EX -- "Conformist: install / remove" --> STEW
    STEW -- "ACL: rdmo_bridge" --> RDMO
    RT -- "reads registry & heartbeats (read-only)" --> CM
    RT -- "reads sync state" --> PRJ
    PC -- "variant selection (target)" --> QC
    WF -- "dry-run / verify (target)" --> TR

    RC -- "regimo / maDMP lift (target)" --> REG
    RC -- "generation step 09 (target)" --> TR
    PB -- "target-platform emit map (target)" --> TR
```

Relationship patterns applied:

- **Pigeon ↔ RDMO / OEP / NovaCrate: Anti-Corruption Layer.** The ports (`RdmoApiPort`, `OpenEnergyPlatformPort`, `EditorPort`) are the ACL: foreign payloads never reach the use cases directly; adapters and mappers translate into Pigeon's domain objects (`Project`, `ProjectDetail`, `RoCrate`). NovaCrate is an embedded WebView; edits return to the crate over NovaCrate's iFrame interface (decision 2026-12-19).
- **Pigeon is an independent, out-of-band operator.** Pigeon does not publish to or subscribe on the bus and does not require socket-ux or any other EDO part to be running; it reads registries/sync state/evidence and invokes authoritative tooling. A missing EDO part degrades a capability to “not reachable” rather than blocking Pigeon startup.
- **Pigeon ↔ socket-ux: optional Open Host Service / Conformist.** socket-ux is EDO's bridge between EDO and every possible user experience; the Questionary Wizard belongs to socket-ux (even when surfaced only through Pigeon). When socket-ux is available Pigeon reaches the Questionary Wizard as an embedded UI (decision 2026-12-19); it works without socket-ux.
- **Steward Workflow → capability contexts: Customer / Supplier.** The workflow (customer) specifies what each step needs; the capability contexts (suppliers) expose their use cases/ports as an Open Host Service the workflow composes. Capability contexts never know about the workflow.
- **Runtime Control ↔ existing tooling (`edo-infra`, `fuseki-proto`): Facade first over an Open Host Service / Conformist.** Pigeon does not re-implement lifecycle logic; it calls the authoritative tool behind a port and owns only the status model and presentation. Facade first is decided (2026-12-19); converting the CLIs into libraries is tracked in EDO cards [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
- **Runtime Control → EDO Communication Model: Conformist (read-only).** Socket registrations, topics and subscriptions are read from the pub/sub registry and registry SSOT — never duplicated in Pigeon. Pigeon is out-of-band and never a bus participant.
- **Exporter Administration → `rdmo-steward`: Conformist.** `rdmo-steward exporters` is the single authority for install/remove (decision 2026-12-19); `edo-infra install-exporter` retires/redirects. Questionary variants (`schema/source_models/pigeon/variants/`) and exporter specs are the declared model; Pigeon proposes, previews, executes and reports — it does not own catalog semantics.
- **RO-Crate Curation / Publication → EDO transformations & regimo: target Published Language + ACL.** Target: crates and lifts come from EDO's models/transformations; today's `RoCrateMapper` is a local transcription and a known divergence to close ([[FEAT-004-pigeon-madmp-edo]]).
- **Steward Workflow → vault notes: Published Language (vault).** A Journey lives as a vault note under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (decision 2026-12-19); Pigeon reads/writes the note and links evidence. Pigeon remains out-of-band: it does not publish workflow events or verdicts on the bus.

---

## 4 · Ubiquitous language — glossary seed

| Term | Definition (v1) | Status |
|---|---|---|
| **Pigeon** | The data steward's cockpit application for EDO (`infrastructure/pigeon`): launch/monitor EDO and its sockets, administer RDMO questionaries/exporters, guide the feasibility workflow. | **accepted** (user vision, 2026-12-19; code partially realises it) |
| **Steward** | The person operating EDO through Pigeon: answers questionaries, verifies mappings, curates crates, publishes. Primary user role. | **accepted** (user, 2026-12-19) |
| **Feasibility workflow** | The step catalogue of `projecting_spaces/EDO/Artefacts/07_Fragments/01`–`12`: low-level measurement series (01–11), then high-level project application (12 repeats 01–11). | established |
| **socket-ux** | EDO's bridge between EDO and every possible user experience, including Pigeon; owns the Questionary Wizard even when it is only reachable through Pigeon. Pigeon can run without socket-ux. | accepted (user, 2026-12-19) |
| **Questionary Wizard** | The questionary-editing UX living on socket-ux (not in Pigeon's domain); Pigeon reaches it as an embedded UI when socket-ux is available (decided 2026-12-19). | accepted (division, 2026-12-19) |
| **Steward Workflow** | Pigeon's guided realisation of the feasibility workflow: steps with prerequisites, artefacts, gates and evidence. | proposed |
| **Journey** | One traversal of the feasibility workflow for one concrete project (e.g. the Weatherstation low-level example, or the high-level project application). Recorded as a vault note under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/`. | proposed; location accepted (2026-12-19) |
| **Step** | One numbered feasibility fragment (01–12) with an owning EDO context, required artefacts and a gate. | proposed |
| **Artefact** | A concrete produced or consumed document/model (questionary answers, SMS description, schema, linkml-map, RO-Crate, report) at its vault/repo path. | proposed |
| **Deliverable** | The required outcome of a step, as listed in the fragment's *Deliverables* section. | proposed |
| **Gate** | The condition a step must satisfy before the workflow marks it done (e.g. required artefacts exist, verify verdict is green). | proposed |
| **Evidence** | Traceable proof that a gate is met: verify verdict, round-trip crate, parity file, report. | proposed |
| **Verdict** | A steward's decision on a Notification — approve (emit to regimo) or request revisions; recorded as a bus event in EDO. Pigeon is out-of-band and does not publish verdicts on the bus; it records them in the Journey note/evidence. | established (EDO glossary); Pigeon handling decided (2026-12-19) |
| **Dry-run** | Executing a transformation/mapping against sample data without writing to the graph store — the preview primitive. | established (EDO glossary) |
| **Project** | In Pigeon: an RDMO project as domain object (`Project`), the central entity worked on. Not EDO's sync `ProjectState`. | established (code) |
| **Project detail** | The full RDMO attribute answers of one `Project` (`ProjectDetail`, `rdmoFields`). | established (code) |
| **Answer / attribute path** | One RDMO answer keyed by attribute path (e.g. `project/dataset/description`). | established (RDMO/docs) |
| **Questionary variant** | A pigeon-variant catalog under `schema/source_models/pigeon/variants/` (`oep`, `kit`, `dublin-core`, `zenodo`) defining questions/questionsets for a target platform. | established |
| **Catalog** | A Questionary in RDMO terms — the structured question/questionset definition. | established (EDO glossary) |
| **Exporter** | An RDMO plugin that exports answers (e.g. the maDMP exporter), installed/removed through Exporter Administration. | established |
| **Exporter registration** | The installer marker and registration wiring in the RDMO instance; install/remove must be idempotent. | established (`install_exporter.py`) |
| **Component** | One runtime part of EDO Pigeon can observe or control: docker compose services (bus, schema registry, socket-ux, novacrate, …), Fuseki, RDMO runserver, socket CLIs. | proposed |
| **Stack** | The ordered set of EDO components on one instance (`edo-infra stack`). | proposed (term from `edo_infra`) |
| **Runtime state** | `running` / `stopped` / `unhealthy` / `unknown` of a Component. | proposed |
| **Health** | Liveness/readiness signal of a Component (HTTP health endpoint, process presence, sync round). | proposed |
| **Socket** | An ontology-aware, bidirectional adapter wiring an external knowledge source/sink to EDO (ingest/emit maps, registration, subscription). | established (EDO glossary) |
| **Registration / Subscription** | A socket's declaration in the pub/sub registry — exactly what Pigeon's socket monitoring visualises. | established (EDO glossary) |
| **Topic** | A declared conversation channel bound to a `schema_id` in the EDO Communication Model. | established (EDO glossary) |
| **Heartbeat / sync round** | The periodic sync signal showing EDO core is alive and when it last projected. | established (EDO docs) |
| **RO-Crate** | Research Object Crate (RO-Crate 1.1 JSON-LD) assembled from the project's metadata; the curation object. | established |
| **Metadata record** | The JSON-LD graph of a crate (`RoCrate.getMetadataGraph()`), edited by the steward. | established (code) |
| **Editor** | The editing surface behind `EditorPort`; today the JavaFX JSON text area plus embedded NovaCrate WebView push. **Decided:** embedded WebView is the NovaCrate surface; edits return to the crate over NovaCrate's iFrame interface. | established (code); target decided (2026-12-19) |
| **Dirty state** | The crate's unsaved-changes flag (`RoCrate.hasUnsavedChanges()`). | established (code) |
| **Publication** | Sending a validated crate to a target platform; result is a `PublicationResult` (success, message, URL). | established (code) |
| **Target platform** | OEP today; Zenodo and other repositories later (CF4). | established |
| **Port / Adapter** | Hexagonal boundary: `application/ports` interfaces implemented by `infrastructure` adapters. | established (code) |
| **Use case** | Application service orchestrating ports: `FetchProjectsUseCase`, `LoadProjectUseCase`, `PublishProjectUseCase`. | established (code) |
| **Legacy service** | The pre-hexagonal `service` package (`RDMOService`, ORKG, OEP OpenAPI) that bypasses ports — migration debt. | established (code) |

**Language frictions to retire (candidates, not decisions):**

- **"Pigeon" is overloaded:** the application (`infrastructure/pigeon`) versus the EDO source model `pigeon` (`schema/source_models/pigeon/`, transformations `pigeon__to__madmp` / `pigeon__to__rdmo`). Say *Pigeon (app)* for the cockpit and *pigeon model* for the source model.
- **"editor":** `EditorPort` is currently implemented by `NovaCrateEditorAdapter` over a JavaFX `TextArea`; the embedded WebView is only pushed `LOAD_CRATE` messages (`postMessage`). Don't call this "NovaCrate editing" until the WebView is the editing surface.
- **"exporter":** RDMO exporter (maDMP exporter plugin inside RDMO) versus EDO's target-platform publish socket — different things.
- **"project":** RDMO `Project` (Pigeon domain) versus the leftover `CrateProject` record in `model/` — pick one, retire the other.
- **"monitoring":** component runtime health (process/HTTP) versus socket conversation health (registry, subscriptions, last sync round) — keep the two levels named.

---

## 5 · Feasibility workflow ownership (steps 01–12)

Compact ownership map; the step-by-step steward journey is in [[Steward-Workflow-and-Pigeon]].

| Step | Feasibility fragment | Domain work owned by (EDO) | Pigeon context | Pigeon today |
|---|---|---|---|---|
| 01 | [[01_Definition_low_level_Beispiel]] | Steward Workflow | Steward Workflow | ○ target |
| 02 | [[02_DMP_Erstellung]] | Questionary Capture · Notifications (DMP) | Exporter Admin · Project Capture | ◐ via `edo-infra` / `rdmo-steward` CLIs |
| 03 | [[03_SMS_Beschreibung]] | Socket Framework (`socket-sms`) | Steward Workflow | ○ target |
| 04 | [[04_Internes_Format_Beschreibung]] | regimo Ontology | Steward Workflow (model view) | ○ target |
| 05 | [[05_LinkML_Beschreibung]] | regimo Ontology · schema source models | Steward Workflow (model view) | ○ target |
| 06 | [[06_Transformationen]] | Transformation & Mapping | Steward Workflow (dry-run) | ◐ registry/detail/verification/ways + step 06 state provider (T01–T05) · dry-run panel pending PIGEON-008 |
| 07 | [[07_LinkML_Map]] | Transformation & Mapping | Steward Workflow (verify/dry-run) | ◐ linkml-map provenance/verification + step 07 state provider (T02–T05) · SHACL/dry-run panel pending PIGEON-008 |
| 08 | [[08_Verknuempfung_DMP_SMS]] | Transformation & Mapping | Steward Workflow | ○ target |
| 09 | [[09_Generierung_RO_Crate]] | Transformation & Mapping · regimo | RO-Crate Curation | ◐ bespoke `RoCrateMapper` exists, not the EDO route |
| 10 | [[10_NovaCrate]] | socket-ux · Editor | RO-Crate Curation | ◐ JSON editor + WebView push; NovaCrate URL not configured |
| 11 | [[11_Veroeffentlichung_OEP]] | Publication sockets (CF4) | Publication | ✓ direct OEP client exists (provisional) |
| 12 | [[12_High_Level_Wiederholung]] | Steward Workflow | Steward Workflow (second journey) | ○ target |

Legend: ✓ implemented in Pigeon · ◐ available via CLI/partially · ○ target.

---

## 6 · Implementation status — verified against the code (2026-12-19)

| Bounded context | Implemented today (evidence) | Gap / target |
|---|---|---|
| **1 · Steward Workflow** | Transformation slice (PIGEON-006-T01..T06, `infrastructure/pigeon` working tree on top of `71a4f6f`, 527 tests green): registry facade (`/api/v1/transformations`), detail/provenance, delegated verification + codegen drift, three-ways demo, `TransformationStepStateProvider` deriving steps 06/07, desktop transformation cockpit; minimal workflow types `WorkflowStep`, `StepState`, `ArtefactRef`, `Evidence`, `Gate` (`edu.kit.iai.workflow`). | Full `WorkflowStep` catalogue 01–12, `Journey` (LL/HL), gates, Journey-note rendering ([[Journey-Note-Shape]]), `/api/v1/journeys`; compose the capability contexts in step panels ([[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-008-steward-workflow-dryrun-model-steps]]). |
| **2 · EDO Runtime Control** | `RuntimePort` + `PythonBridgeRuntimeAdapter`, `RuntimeApiController` (PIGEON-003, `71a4f6f`); read-only EDO status + socket observability via `StatusObservationPort` / `SocketUxProbePort` (PIGEON-004). Existing authoritative tooling: `edo-infra stack`, `fuseki-proto` CLI, `admin_tui`. | Socket health/sync dashboard over the pub/sub registry + sync state; supervision stays out of Pigeon until CLI→library conversions land ([[REF-004-edo-infra-as-library]], [[REF-006-fuseki-proto-as-library]]). |
| **3 · Exporter & Questionary Admin** | `ExporterAdminPort` + `PythonBridgeExporterAdminAdapter` (delegates to `rdmo-steward exporters` / `variants` / `preview`), `ExporterApiController`, `VariantApiController`, desktop admin panel (PIGEON-005, `71a4f6f`). | Further exporter/variant orchestration stays delegated to `rdmo-steward`; `edo-infra install-exporter` retires/redirects. |
| **4 · Project Capture** | `RdmoApiClient` GET `/api/v1/projects/projects/` and `/{id}/` with `Token` auth; `FetchProjectsUseCase` filters active + sorts by title; `ProjectApiController` `GET /api/v1/projects`; RDMO base URL/token via environment (PIGEON-002). | Project creation/seed/DOI drop-in/answer editing. |
| **5 · RO-Crate Curation** | `RoCrateMapper` builds RO-Crate 1.1 JSON-LD from `ProjectDetail`; `RoCrateValidator`; `RoCrateSerializer`; JSON text editing via `NovaCrateEditorAdapter` (TextArea) + WebView `postMessage` (`type: LOAD_CRATE`); NovaCrate URL configurable via `PIGEON_NOVACRATE_URL` (PIGEON-002). | Align with EDO internal format/regimo/maDMP (step 09); NovaCrate embedded WebView + iFrame edit return still open; domain still exposes Jackson `JsonNode`. |
| **6 · Publication** | `PublishProjectUseCase` validates then `OpenEnergyPlatformClient` POST `{oep.base}/api/v0/metadata/publications/` with `Token` from environment (PIGEON-002); `POST /api/v1/projects/{id}/publish`. | Real publication URL parsing (`extractUrl` placeholder); target-platform socket/emit map (CF4). |
| **7 · Desktop Shell** | JavaFX `PigeonApplication` boots Spring; `main_view_pigeon.fxml`; `MainController`; headless REST backend wired via Maven profile `headless` on `pigeon.api.port` default `8091` (`/api/v1`, bearer auth, configurable CORS; PIGEON-001, `71a4f6f`); legacy `service` package retired (PIGEON-002); transformation cockpit (PIGEON-006-T06). | Remaining Steward Workflow panels and `/api/v1/journeys`. |
| **8 · Config & Credentials** | Environment/`.env` configuration with placeholders (`PIGEON_RDMO_*`, `PIGEON_OEP_*`, `PIGEON_NOVACRATE_URL`, `PIGEON_API_*`), RDMO base URL fixed to `:8000`, port conflict resolved to `8091`; no secrets in tracked properties (PIGEON-002, `71a4f6f`). | None material; keep secrets out of tracked files. |

---

## 7 · Phased refactoring plan

- **Phase 0 — this document (vault + context map + glossary).** No code moves.
- **Phase 1 — Boundary hygiene (low risk, concrete gaps).** *(Done in `71a4f6f`, PIGEON-001/002.)* Retire the legacy `service` package behind ports (or delete if unused); move secrets out of `application.properties` (env/`.env`); fix `pigeon.rdmo.base-url` to the real RDMO port; resolve the `server.port` conflict and wire the headless REST backend as the future API for other clients (decided 2026-12-19; dedicated launcher/profile with `spring.main.web-application-type=servlet`); make the NovaCrate URL configurable; retire `CrateProject`. Cards: [[PIGEON-001-headless-rest-backend]], [[PIGEON-002-config-credentials-hygiene]].
- **Phase 2 — Runtime Control & Exporter Administration.** *(Done in `71a4f6f`, PIGEON-003/004/005.)* Facade first: introduce ports (`RuntimePort`, `ExporterAdminPort`) with adapters wrapping `edo-infra` / `fuseki-proto` / `rdmo-steward`; expose component status and socket registrations/subscriptions (read from the pub/sub registry, read-only, out-of-band). `rdmo-steward exporters` is the exporter-install authority (decision 2026-12-19); retire/redirect `edo-infra install-exporter`. CLI-to-library follow-ups are tracked in [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]]. Cards: [[PIGEON-003-runtime-control-facade]], [[PIGEON-004-edo-status-socket-observability]], [[PIGEON-005-exporter-questionary-admin]].
- **Phase 3 — Steward Workflow.** *(In-progress: transformation slice T01–T06 delivered in working tree on top of `71a4f6f`.)* Model the step catalogue (from `07_Fragments`), journeys, gates and evidence; build each step panel on the capability contexts; start with the implemented path (02/04/09–11) then dry-run/verify (06/07), linkage (08), SMS (03), model views (04/05). A Journey lives as a vault note under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (decision 2026-12-19). Questionary Wizard UX is reached from socket-ux as an embedded UI when present (decided 2026-12-19). Cards: [[PIGEON-006-steward-workflow-model]], [[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-008-steward-workflow-dryrun-model-steps]], [[PIGEON-009-embedded-questionary-wizard]].
- **Phase 4 — Alignment with the EDO core.** Publish through target-platform emit maps; generate crates via the EDO transformation chain instead of `RoCrateMapper` (or prove parity); keep Pigeon an out-of-band operator (read registries/verdicts/sync state, invoke authoritative tooling/transformations, record journeys in vault notes — no bus membership). Embed socket-ux's Questionary Wizard when present and return NovaCrate edits over the iFrame interface.

---

## 8 · Traceability

- **User directive (2026-12-19):** Pigeon is the ultimate interface for launching EDO, monitoring EDO and its sockets, managing/installing/removing RDMO exporters, and letting the data steward realise the feasibility workflow 01–11.
- **Code anchors:** `infrastructure/pigeon/src/main/java/edu/kit/iai/` (`application/{ports,usecases}`, `domain`, `infrastructure`, `presentation`, `service` legacy) · `infrastructure/pigeon/docs/{interfaces,activities,questionary}.md` · `src/main/resources/application.properties`.
- **Existing tooling mapped to target contexts:** `infrastructure/edo_infra` (`stack.py`, `admin_tui.py`, `install_exporter.py`, `install_pigeon_questionary.py`, `instance.py`, `setup_instance.py`) · `components/socket-rdmo/rdmo-steward` (`exporters.py`, `variants.py`, `preview.py`, `seed.py`, `dropin.py`, `cli.py`, `tui.py`) · `infrastructure/fuseki-proto` · root `docker-compose.yml`.
- **EDO strategic context:** [[Context Map]] (bounded contexts 1–10, especially 2 Transformation & Mapping, 3 Communication Model, 5 Notifications, 6 Questionary Capture, 8 socket-ux) · [[DDD]].
- **Workflow & plans:** [[00_Index]] · fragments 01–12 · [[Pigeon-to-regimo-usability-plan]] · [[Steward-Workflow-and-Pigeon]] · [[Pigeon-EDO-Dependencies]] · [[Journey-Note-Shape]] · [[Robot-Runbooks-and-Pigeon]] · Journey notes under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (see its README).
- **Cards:** [[FEAT-004-pigeon-madmp-edo]] · [[FEAT-005-novacrate-editing]] · [[FEAT-007-oep-publishing]] · [[FEAT-011-edo-infra-admin-tui]] · [[FEAT-013-doi-dropin-tui]] · [[CF2-001-Pigeon-questionary]] · [[CF2-011-Pigeon-RDMO-mapping]] · [[REF-001-Pigeon-questionary]] · [[CF1-011-edo-infra]] · [[CF2-010-admin-TUI]] · [[CF1-014-datasteward-TUI]] · [[CF1-015-DOI-drop-in]] · [[CF2-006-RO-Crate]] · [[CF2-013-mapping-TUI]] · [[CF3-002-NovaCrate]] · [[CF4-001-OEP-publication]] · [[REF-004-edo-infra-as-library]] · [[REF-005-rdmo-steward-as-library]] · [[REF-006-fuseki-proto-as-library]] · [[REF-007-questionary-wizard-embed-contract]] · [[REF-008-sms-to-regimo-declarative-map]] · [[REF-009-rdmo-to-madmp-map-parity]] · [[REF-010-pid-resolvers-socket-enrichment]] · [[PIGEON-001-headless-rest-backend]] · [[PIGEON-002-config-credentials-hygiene]] · [[PIGEON-003-runtime-control-facade]] · [[PIGEON-004-edo-status-socket-observability]] · [[PIGEON-005-exporter-questionary-admin]] · [[PIGEON-006-steward-workflow-model]] · [[PIGEON-007-steward-workflow-first-slice]] · [[PIGEON-008-steward-workflow-dryrun-model-steps]] · [[PIGEON-009-embedded-questionary-wizard]].

---

## 9 · Decisions (2026-12-19) & open questions

**Decisions** (user, 2026-12-19 unless noted)

1. **Pigeon's role** — Pigeon is the ultimate interface for (a) launching EDO, (b) monitoring EDO and its sockets, (c) managing/installing/removing RDMO exporters, and (d) the data steward's realisation of the feasibility workflow 01–11 (12 = repeat). — **accepted** (user, 2026-12-19).
2. **Strategic design lives in its own vault** — `projecting_spaces/PIGEON/`, mirroring the EDO vault structure; this Context Map is Phase 0. — **accepted** (user, 2026-12-19).
3. **Single authority for exporter install/remove** — **`rdmo-steward exporters`**. `edo-infra install-exporter` is retired/redirected. — **accepted** (user, 2026-12-19).
4. **Pigeon is an out-of-band operator** — Pigeon does not publish to or subscribe on the EDO bus; it reads registries/sync state/evidence and invokes authoritative tooling. Pigeon can live independently of the presence of any other part of EDO (no runtime requirement on socket-ux or other components). — **accepted** (user, 2026-12-19).
5. **Runtime control is facade first** — Pigeon calls the existing authoritative tooling (`edo-infra`, `fuseki-proto`, `rdmo-steward`) behind ports; process supervision stays out of Pigeon. CLI-to-library conversions are tracked in EDO cards [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]]. — **accepted** (user, 2026-12-19).
6. **Journey location** — A Journey lives as vault notes under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/`. — **accepted** (user, 2026-12-19).
7. **socket-ux is the UX bridge; Questionary Wizard lives on socket-ux** — socket-ux is the bridge between EDO and every possible user experience, including Pigeon. The Questionary Wizard is on socket-ux, even if it is only accessible in Pigeon. Pigeon does not need socket-ux (or any other EDO part) to be running. — **accepted** (user, 2026-12-19).
8. **NovaCrate integration** — embedded WebView in Pigeon; edits return to the crate over NovaCrate's iFrame interface. — **accepted** (user, 2026-12-19).
9. **REST backend scope — approved** — Pigeon gets a headless REST backend as a first-class API for other clients, built on the same use cases as the desktop shell. `PigeonServerApplication` is the entry point; `mvn spring-boot:run` (via an explicit headless launcher/profile) becomes the future headless API once wired with `spring.main.web-application-type=servlet` and a port that does not collide with the Confluent Schema Registry (`8081`). — **accepted** (user, 2026-12-19); implementation pending (Phase 1).
10. **Pigeon reaches socket-ux's Questionary Wizard as an embedded UI** when socket-ux is present. — **accepted** (user, 2026-12-19).
11. **Vault folder name** — `projecting_spaces/PIGEON` accepted (matches `EDO`/`KFRM`). — **accepted** (user, 2026-12-19).
12. **Journey record shape** — a Journey is **one Markdown note** in `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/`, named `YYYY-MM-DD_HHMM_Journey-<LL|HL>-<slug>.md` (`LL` = low-level measurement-series journey, `HL` = high-level project-application journey, `<slug>` = lowercase project slug). The timestamp is the creation moment; the note is a living record edited in place (unlike dated reports, which stay frozen) and follows the reporting conventions, so `build_pdf.sh` converts it unchanged. Shape: `# Journey <LL|HL> — <project title>`, bold metadata lines (`**Erstellt:**`, `**Level:**`, `**Projekt:** <title> (<RDMO project id>)`, `**Basis:** <fragment paths>`), then `---`; a `## Overview` table (one row per step, status + evidence); one `## <NN> · <step>` section per step (`Status`, `Artefakt`, `Evidenz`); a closing `## Gates` table. An `HL` note names its `LL` journeys; an `LL` note may name its parent `HL` note. Artefacts stay at canonical repository paths and are linked, not copied. The reporting legend applies (✓ abgeschlossen, ▲ teilweise, ✗ nicht realisiert, ○ ausstehend, ☐ offen/geplant). The note is the human record; Pigeon derives live step state from artefacts/evidence and never reads the note as its state store. Concrete writer spec, golden example and renderer obligations: [[Journey-Note-Shape]]. — **closed** (design close-out 2026-12-19).
13. **REST API baseline — surface, auth, CORS, port, launcher** — base path `/api/v1`; `GET /api/projects` remains a deprecated read-only alias during Phase 1.
    - **Surface (Phase 1):** `GET /api/v1/health` → 200 `{status, version, timestamp}` (unauthenticated, no EDO dependency); `GET /api/v1/projects` (`FetchProjectsUseCase`); `GET /api/v1/projects/{id}/crate` (`LoadProjectUseCase`, RO-Crate JSON-LD); `POST /api/v1/projects/{id}/publish` with the RO-Crate JSON-LD draft (`PublishProjectUseCase`; 200 `PublicationResult`, 422 on domain/validation failure). Phase 2/3 endpoints (`/api/v1/runtime/…`, `/api/v1/status`, `/api/v1/exporters/…`, `/api/v1/journeys/…`) follow the same rules. Controllers only translate HTTP ↔ use cases.
    - **Errors:** RFC 9457 problem details (`application/problem+json`); `ProjectNotFoundException` → 404, `RdmoApiException` → 502, malformed body → 400, validation/publication failure → 422.
    - **Auth:** `Authorization: Bearer <token>` against `pigeon.api.token` (env `PIGEON_API_TOKEN`); only `GET /api/v1/health` is exempt. Bind `127.0.0.1` by default (`pigeon.api.host`); binding a non-loopback address without a token refuses to start; loopback without a token disables auth with a startup warning. No per-user roles in Phase 1.
    - **CORS:** `pigeon.api.cors-origins` (env `PIGEON_API_CORS_ORIGINS`), comma-separated allowlist; default empty = no cross-origin browser access; the hardcoded `@CrossOrigin` is removed.
    - **Port:** `pigeon.api.port` (env `PIGEON_API_PORT`), default `8091`; occupied/reserved host ports to avoid: `8081` Schema Registry, `8090` socket-ux, `8095` bus-view, `3000` NovaCrate, `3031` Fuseki, `9092` Kafka, `8080` generic.
    - **Launcher:** Maven profile `headless` for `mvn spring-boot:run -Pheadless` → `spring-boot.run.main-class=edu.kit.iai.infrastructure.PigeonServerApplication`, with `spring.main.web-application-type=servlet`; the global `web-application-type=none` is dropped and the desktop `PigeonApplication` pins `WebApplicationType.NONE` in code. — **closed** (design close-out 2026-12-19).

**Open questions (not yet decided)**

- **None at strategic level.** Steward-workflow details still open for Phase 3 are recorded in [[Steward-Workflow-and-Pigeon]] §6: entry step (01 vs 02), high-level artefacts, gate verification source, questionary variant per journey, authoring vs viewing for steps 03–05.

**Implementation details to settle in Phase 1**

- OpenAPI document and exact JSON field names for the Phase 1 endpoints (deliverable of [[PIGEON-001-headless-rest-backend]]).
