---
type: design-doc
title: "EDO Context Map — DDD Strategic Design (Phase 0)"
status: draft               # draft | review | accepted
created: 2026-12-04
owner: "@me"
branch: "refactor/ddd"
tags:
  - design
  - ddd
  - context-map
related:
  - "[[FEAT-015]]"
  - "[[FEAT-017]]"
  - "[[FEAT-019]]"
  - "[[CF2-011-Pigeon-RDMO-mapping]]"
  - "[[REF-001]]"
---

# EDO Context Map — DDD Strategic Design (Phase 0)

> **Domain Vision Statement (one page, distilled):** EDO is the **semantic layer that lets knowledge flow** between research-software components and human users in the energy domain. External systems (RDMO, SMS, ORCID, Alex, …) are wired to EDO through **sockets**; every socket speaks the **regimo** interlingua via declarative **linkml-map transformations**; the **bus** carries notifications between publishers and subscribers — services and humans alike. EDO's value is not any single artefact it produces, but that it makes communication *semantically sound* as the ecosystem grows.

Grounded in: `core/docs/regimo/regimo_resource_energy_graph_interlinked_metadata_ontology.md` (regimo), the workspace layout (6 submodules + root), and the 2026-12-04 strategy conversation (user decisions recorded in §7).

---

## 1 · Subdomain classification

| Type | Subdomain                                                                          | Rationale |
|---|------------------------------------------------------------------------------------|---|
| **Core** | **regimo interlingua** (`schema/target_models/regimo/`, `core/docs/…ontology.md`)       | The shared middle language every socket translates through. FAIR/PID-graph based. Not commodity — this *is* the differentiator. |
| **Core** | **Transformation registry** (`schema/transformations/`, linkml-map engines)        | "Intelligence in YAML, generic driver." The repeatable, verifiable mapping machinery (inlets/outlets, parity harnesses). |
| **Core** | **Communication Model** (the bus + the **registry of publishers and subscribers**) | The future of EDO is a *cloud of services* communicating with each other and with the user interface (via socket-ux). The pub/sub registry is the model of that conversation — not plumbing. |
| **Supporting** | **Socket framework** (wiring, event reaction, RPC dispatch, enrichment)            | The generic half of sockets (registration, lifecycle). The *per-socket semantics* are declarative (core), the framework is supporting. |
| **Supporting** | **Notification** (DMP et al.)                                                      | A **DMP is a collection of statements defining the plan for an assay, a measurement, or any activity having as result a publishable knowledge** — one transportable statement collection among several, *not* the internal representation. Notifications move over the bus **to trigger actions on subscribed components**. Others will follow. |
| **Supporting** | **Individual sockets** (rdmo, sms, orcid, alex, orkg, etc)                         | One adapter per external knowledge source/sink; each is a thin declarative effort on top of the core machinery. |
| **Supporting** | **Projection & persistence** (core/sync, fuseki, LPG)                              | Dual-representation persistence per the regimo doc (JSON-LD + graph index). Necessary, well-understood. |
| **Supporting** | **socket-ux** (the human socket)                                                   | The user interface participates in the *same* communication model — the human is a publisher/subscriber via a socket. |
| **Generic** | Instance administration (`infrastructure/edo_infra`)                               | Commodity ops: install, setup, projects. |
| **Generic** | Release tooling (`components/utils` rel-status)                                    | Dev tooling; buy-grade quality bar. |
| **Generic** | Bus transport mechanics (kafka plumbing, `lib/bus.py` transport)                   | The *model* above is core; the transport underneath is commodity. |

> **Where the best modeling effort goes:** regimo + transformations + the communication model. Sockets, DMP, projection stay deliberately simple and declarative.

---

## 2 · Bounded contexts

| # | Bounded context | Lives in | Its language | Notes |
|---|---|---|---|---|
| 1 | **regimo Ontology** | `schema/ontology/` (+ `core/docs` as the prose source) | ResearchActivity, Dataset, Software, Instrument, PhysicalSample, VocabularyTerm, Publication, Person, Organization; PID, concept-vs-version PID, edge semantics (DataCite/PROV-O) | Published language. Single source of truth established 2026-12-04 (`madmp-edo.yaml` etc. under `Models/`). |
| 2 | **Transformation & Mapping** | `schema/transformations/<source>__to__<target>/` + engines (`transformation_linkml.py`, `transformation_madmp.py`, exporter driver) | transformation, linkml-map spec, class derivation, driver assembly, parity, verify harness | The registry (FEAT-015) discovers specs by convention; engines are generic drivers. |
| 3 | **Communication Model** | `core/src/regimo_core/interfaces/` (message contract), bus, **pub/sub registry** (`core/src/regimo_core/registry.py` — materialised 2026-12-04) | MessageHeader (socket_id, schema_id, ontology_uri, lineage, timestamp), publisher, subscriber, event, topic | Shared-kernel *contract* for all contexts; its registry model is core. Distinct from the Confluent schema-registry (see glossary). |
| 4 | **Socket Framework** | `core/src/regimo_core/socket.py` (extracted 2026-12-04 from ad-hoc paths) + per-socket declarations (e.g. `components/socket-rdmo/…/socket_wiring.py`) | socket, wire, enrichment, event reaction, remote procedure call, ingest map, emit map, `spec_ref`, `handle` | Each external system gets a socket declaration + declarative maps; framework handles wiring, registration, header derivation. Reactive dispatch/RPC materialised 2026-12-04 (`Socket.handle` — [[CF1-016-T01]]); consuming-loop wiring per socket is the remaining per-socket work. |
| 5 | **Notifications** | `madmp-exporter/`, DMP schemas | dmp, statement, assay plan, measurement plan, publishable knowledge form | DMP first citizen; the context owns statement-collection semantics, not the interlingua. |
| 6 | **Questionary Capture** | `schema/source_models/pigeon/` (variant data), `rdmo-steward` (install/remove code, seed, bridge) | variant, catalog, questionary, answers, optionset | Ingest-map-side source for RDMO; feeds sockets via transformations. |
| 7 | **Projection & Persistence** | `core/src/regimo_core/sync/`, fuseki/Neo4j inputs | projection, skolemization, state, graph index | Implements regimo §6 dual representation. |
| 8 | **socket-ux / UI** | `frontend/vue-frontend`, TUIs | (inherits the communication model) | The human participant; subscribes/publishes like any service. |
| 9 | **Instance Administration** | `infrastructure/edo_infra/` | instance, install, datapackage, DOI drop-in | Generic; keep thin. |
| 10 | **Release Tooling** | `components/utils/` | tag, pointer, harmonisation, release train | Generic. |

---

## 3 · Context map (relationships)

```mermaid
graph TD
    subgraph Core ["CORE — semantic layer"]
        REG["1 · regimo Ontology<br/>(published language)"]
        TRA["2 · Transformation Registry<br/>(linkml-map specs + engines)"]
        COM["3 · Communication Model<br/>(bus + pub/sub registry)"]
        SOC["4 · Socket Framework"]
    end
    NOT["5 · Notifications (DMP…)"]
    QC["6 · Questionary Capture"]
    PRJ["7 · Projection & Persistence"]
    UX["8 · socket-ux / UI"]
    ADM["9 · Instance Administration"]
    REL["10 · Release Tooling"]

    RDMO["RDMO"] -- ACL --> SOC
    SMS["SMS"] -- ACL --> SOC
    ORC["ORCID"] -- ACL --> SOC
    ALEX["Alex"] -- ACL --> SOC
    ORKG["ORKG"] -- ACL --> SOC

    SOC -- "ingest map: foreign model → regimo<br/>(linkml-map, enrichment)" --> REG
    REG -- "emit map: regimo → foreign / event → RPC" --> SOC
    TRA -- "realises the maps" --> SOC
    TRA -- "targets / sources" --> REG
    NOT -- "statements expressed in regimo terms" --> REG
    NOT -- "published as events" --> COM
    COM <--> SOC
    COM <--> UX
    QC -- "answers → regimo (ingest map)" --> TRA
    PRJ -- "projects regimo" --> REG
    ADM -.-> QC
    REL -.-> COM
```

Relationship patterns applied:

- **Sockets ↔ external systems: Anti-Corruption Layer.** The linkml-map ingest map *is* the ACL — foreign models never leak past the map. (This makes FEAT-019's forward+inverse-pair rule the ACL's correctness proof: round trip = losslessness = no corruption.)
- **regimo ↔ everyone: Published Language.** Canonical LinkML models under `schema/target_models/regimo/`; the bus header's `ontology_uri` already points at it.
- **Communication Model ↔ all: Shared Kernel.** The `MessageHeader` contract is small and explicitly governed (the vue-frontend `HEADER_CONTRACT` documents it independently — a good sign). As of Phase 2 the shared kernel also carries the pub/sub registry (`registry.py`) and the socket framework (`socket.py`) — the parts every socket context needs to participate in the conversation.
- **Questionary Capture → Transformation: Conformist.** Answers adopt the answers-source-schema contract; no separate translation needed.
- **Notifications → regimo: Conformist.** DMP statements must be expressible in regimo terms (assay/measurement/publishable-form statements).

---

## 4 · Ubiquitous language — glossary seed

| Term | Definition (v1) | Status |
|---|---|---|
| **Socket** | An ontology-aware, bidirectional adapter wiring an external knowledge source/sink to EDO: inbound it enriches/normalises a foreign model into regimo (ACL); outbound it reacts to bus events and drives remote procedures on the external system. | **accepted** (user, 2026-12-04) |
| **regimo** | Resource Energy Graph Interlinked Metadata Ontology — the PID-graph interlingua for energy research artefacts. | **accepted** (user, 2026-12-04) |
| **Interlingua** | Synonym-in-context for regimo when speaking about its *role* (the shared middle language). | accepted |
| **DMP** | A collection of statements defining the plan for an assay, a measurement, or any activity having as result a publishable knowledge. One notification among several — *not* the internal representation. | **accepted** (user, 2026-12-04) |
| **Notification** | A transportable collection of domain statements (DMP, …) expressed in regimo terms and moved over the bus, **in order to trigger actions on subscribed components**. An **Event** triggers its emission; the core emits it. A Notification carries **Statements**. | **accepted** (user definition, 2026-12-06) — replaces the earlier "knowledge form" proposal |
| **Event** | The trigger of a Notification: an occurrence in the system or its environment — a user hits "Publish", knowledge on a DOI is found, etc. The core responds by emitting a Notification on the bus, so that other components consume it. | **accepted** (user definition, 2026-12-06) |
| **Communication Model** | The registry of publishers and subscribers on the bus — the model of who talks to whom about what. | **accepted** (user, 2026-12-04) |
| **Publisher / Subscriber** | Endpoints registered on the bus; services *and* humans (via socket-ux). | accepted in principle |
| **socket-ux** | The user interface's socket — the human participant in the communication model. | accepted in principle |
| **Ingest map** | A socket's inbound linkml-map: foreign model → regimo (ingestion). | **accepted** (user, 2026-12-04 — preferred over "inlet") |
| **Emit map** | A socket's outbound linkml-map: regimo → foreign model, or event → remote procedure (publishing). | **accepted** (user, 2026-12-04 — preferred over "outlet") |
| **Transformation** | One linkml-map TransformationSpecification in `schema/transformations/<source>__to__<target>/`; the unit of mapping logic. | accepted (FEAT-015) |
| **Parity** | The verification invariant: mapped output ≡ bespoke/expected output (verify harnesses, M1 gate). | established |
| **Enrichment** | The act of adding/normalising regimo semantics onto a foreign model at a socket's ingest map. | proposed |
| **Pub/sub registry** | The declarative communication model as code: `core/src/regimo_core/registry.py` — sockets, topics (each bound to a `schema_id`), publications, subscriptions. Loud on undeclared topics; serialisable for browsers/tests. Materialised 2026-12-04 (Phase 2). | **accepted** |
| **Schema registry** | The Confluent infrastructure component in `docker-compose.yml` — payload (de)serialisation and versioning at the transport level. **Not** the communication model: the pub/sub registry is the *model* of the conversation; the schema registry is plumbing underneath it. Distinction recorded 2026-12-04. | accepted |
| **Socket framework** | The generic socket runtime in the shared kernel: `core/src/regimo_core/socket.py` — identity (`SocketSpec`) + declarative ingest/emit maps (each optionally naming a transformation `spec_ref`), registration against the pub/sub registry, header derivation on publish, reactive dispatch on ingest (`Socket.handle` → the ingest map's handler — a remote procedure call on the external system behind the socket). Per-socket semantics stay declarative. | **accepted** (materialised 2026-12-04; reactive half [[CF1-016-T01]]) |

| **Statement** | Knowledge expressed in the regimo ontology. The unit of meaning a Notification carries and a Record persists. | **accepted** (user definition, 2026-12-06) |
| **Record** | A Statement that is persisted (graph store: JSON-LD + graph index). What the Facade screens display; what a Notification's statements become once persisted — **immediately upon consumption**, not gated by review. | **accepted** (user definition, 2026-12-06; introduced by the Abstract Model Trees) |
| **Catalog** | A Questionary in the terms of RDMO — the structured question/questionset definition of the Questionary Capture context. | **accepted** (user definition, 2026-12-06) |
| **Facade** | The read-only socket-ux projection over published Records — the browse + detail screens. Not the GoF Facade pattern: the human-facing read side of EDO. | **accepted** (user naming, 2026-12-06; concept proposed by the Abstract Model Trees) |
| **Questionary Wizard** | The socket-ux screen for Questionary Capture: select a pigeon variant, answer (or display answers stored in RDMO), choose the publication socket and its emit map. | **accepted** (user definition, 2026-12-06) |
| **Verdict** | A data steward's decision on a Notification — approve (emit to regimo) or request revisions; recorded as a bus event. | **accepted** (user, kept as drafted, 2026-12-06) |
| **Dry-run** | Executing a linkml-map transformation against sample data without writing to the graph store; the preview primitive of every mapping UI. | **accepted** (user, kept as drafted, 2026-12-06) |

Language frictions to retire in Phase 1 (candidates, not decisions):
- "maDMP-lightmodel" / "madmp-edo" / "maDMP" used interchangeably → after Phase 0: **madmp-edo.yaml = the LinkML form of the DMP knowledge form**; ~~`madmp-lightmodel` remains only as the bus `schema_id` until renamed~~ **resolved 2026-12-04 (Phase 1)**: the bus `schema_id` is now **`madmp-edo`** everywhere (registry, notifications, tests, vue-frontend contract); historical feasibility-study artefacts under `07_Fragments/scripts/dmp/` keep the old name as records.
- ~~"dmp__to__internal" / "columns__to__internal" — "internal" is nameless~~ **resolved 2026-12-04 (Phase 1)**: renamed to `columns__to__regimo` / `dmp__to__regimo` / `sms__to__regimo` in `schema/transformations/`.
- "socket" in code (`socket_id`) vs prose — keep the term, tighten the definition (done above).

---

## 5 · Phased refactoring plan

- **Phase 0 — this document.** Context map + glossary seed + user validation. No code moves.
- **Phase 1 — Language alignment (low risk, ✅ done 2026-12-04).** `*__to__internal` → `*__to__regimo` (renamed in `schema/transformations/`, provenance READMEs kept); bus `schema_id` `madmp-lightmodel` → `madmp-edo` (registry SSOT, notifications, message contract docstring, tests, vue-frontend header-contract comment; prototype mirror renamed `madmp-edo.yaml`); docs adopt the glossary; historical feasibility-study artefacts (`07_Fragments/scripts/dmp/`) keep the old names as records. REF-001 fill-out (Pigeon vocabulary → context 6) still with @me.
- **Phase 2 — Boundary enforcement.** Materialise the **pub/sub registry** (communication model) as code in `regimo_core` (decided 2026-12-04; ✅ done); extract the Socket Framework (wiring/subscription/RPC) from today's ad-hoc paths (`roundtrip_madmp.py`, TUI drivers) (✅ done 2026-12-04 — `regimo_core/socket.py`, socket provenance in the round-trip crate); reactive dispatch/RPC completed 2026-12-04 ([[CF1-016-T01]], `Socket.handle` + declarative `socket-sms` identity); ACL check: RDMO Django ORM stays behind `rdmo_bridge.py` (✅ verified 2026-12-04, no leakage — [[REF-002-ACL-check]], guarded by `test_acl_boundary.py`). **Re-verified 2026-12-06**: 118 core tests + 28 ACL guards green. **Consuming loop closed 2026-12-06**: the driving half is now generic — `regimo_core/consume.py` (`run_consuming_loop`: subscribe to declared ingests, poll, dispatch via `Socket.handle`; loud by default, `on_error` for long-running consumers) with `regimo-core consume` as first real consumer (bootstrap socket-ux declaration, observing handlers on the five `edo.*` topics). **Still open**: `socket-sms` remains declarative-only (intentional until the SMS adapter work); socket-ux's real projection logic replaces the observing bootstrap handlers when the Facade consumes in production.
- **Phase 3 — Core deepening (✅ done 2026-12-04, [[REF-003-core-deepening]]).** Aggregates: `Transformation` (spec + verify status + provenance) in `core/src/regimo_core/domain.py`, `Socket` lifecycle completed in `socket.py`; domain events on the bus (`TransformationVerified` on `edo.transformations.v1`); notification registry (`notifications.py`, DMP first on `edo.dmp.v1`); first consumer: the transformation board in socket-rdmo folds round-trip crate evidence into `Transformation` aggregates. **Aggregate inventory accepted interactively 2026-12-06** (decision §7.8): `Transformation` + `Socket` confirmed as the living roots; the pub/sub registry is a *declarative document*, not an aggregate; `Notification` and `Record` materialised as roots (`notifications.py` / `records.py`); `Verdict` is a value object on the record; sync `ProjectState` stays infrastructure (supporting, not domain language).

Each phase = vault cards + commits on `refactor/ddd`; nothing merges to `main` without the phase's parity/tests green (TOOL-005 recipe governs the branch dance).

---

## 6 · Traceability

- User strategy decisions recorded 2026-12-04 (this conversation): core = semantic layer as communication enabler; socket = living concept (definition above); regimo = interlingua (keep the name); DMP = statement collection / knowledge form; bus = central (cloud of services + socket-ux); communication model = pub/sub registry.
- Related cards: [[FEAT-015]] (registry), [[FEAT-017]] (declarative maDMP mapping), [[FEAT-019]] (forward+inverse transformations = the ACL round-trip proof), [[CF2-011-Pigeon-RDMO-mapping]] (Pigeon→RDMO-standard mapping), [[REF-001]] (Pigeon description), [[TOOL-005]] (branching recipe), [[REF-002-ACL-check]] (ACL check — RDMO Django ORM behind `rdmo_bridge`, verified 2026-12-04).
- Phase-2 materialisation (2026-12-04): pub/sub registry `core/src/regimo_core/registry.py` (+ `core/tests/test_registry.py`) · Socket framework `core/src/regimo_core/socket.py` (+ `core/tests/test_socket.py`) · first socket declaration `components/socket-rdmo/…/socket_wiring.py` · socket provenance in round-trip crates (`provenance/recipe.json` → `socket`) · ACL guard `components/socket-rdmo/rdmo-steward/tests/test_acl_boundary.py` (component renamed `rdmo-steward`, 2026-12-06).
- Phase-3 materialisation (2026-12-04): `Transformation` aggregate `core/src/regimo_core/domain.py` (+ `core/tests/test_domain.py`) · `TransformationVerified` event `core/src/regimo_core/domain_events.py` · notification registry `core/src/regimo_core/notifications.py` · socket lifecycle `State.DECLARED/REGISTERED` in `core/src/regimo_core/socket.py` · transformation board `components/socket-rdmo/rdmo-steward/src/rdmo_steward/roundtrip_crate.py` (`transformation_board`, verdict folded from `data/evidence/parity.json`) · re-execution persistence `provenance/verification.json` ([[REF-003-core-deepening]]).
- Phase-2 closing entry (2026-12-06): generic consuming loop `core/src/regimo_core/consume.py` (+ `core/tests/test_consume.py`) · CLI consumer `regimo-core consume` (`core/src/regimo_core/cli.py`) · bootstrap socket-ux declaration `socket_ux_socket()` with observing handlers on the five `edo.*` topics · registry re-declaration made idempotent for identical specs (declarative model rebuilds) · validation: 133 core tests + 320 steward tests green.
- Phase-3 aggregate inventory (2026-12-06): `Notification` aggregate `core/src/regimo_core/notifications.py` (+ `tests/test_notifications.py`) — lifecycle `emitted → consumed → recorded`, `Statement` value object (regimo IRI + content) · `Record` aggregate + `Verdict` value object + `RecordRepository`/`InMemoryRecordRepository` `core/src/regimo_core/records.py` (+ `tests/test_records.py`) — `records_from_notification()` encodes decision §7.7 · validation: 162 core tests green.
- Declarative restructure (2026-12-06): `schema/` re-layered into `sources/` / `domains/` / `transformations/`; the Phase-1-renamed specs `columns__to__regimo`, `dmp__to__regimo`, `sms__to__regimo` were **retired** with their bespoke (non-declarative) mapping knowledge — the canonical tree now carries only `madmp__to__regimo`, `pigeon__to__madmp` and `pigeon__to__rdmo` (reserved). The questionary variant data moved from `components/socket-rdmo/pigeon-questionary/` into the declarative source layer at `schema/sources/pigeon/variants/` (context 6 above updated); the install/remove code stays in `rdmo-questionary`, which resolves the variant folders by convention.
- Model-role restructuration (2026-12-06, DDD): `schema/` re-organised by **model role** into `source_models/` / `rdmo_model/` (pivot) / `target_models/` (madmp, regimo) — the term *domain* (an RDMO questionary's attribute list) is abstracted to *model*, applicable to source, pivot and target alike (taxonomy: `schema/README.md`). The ontology submodule (`schema/ontology/`) no longer holds models — its artefacts moved to the role folders (maDMP + regimo) and `schema/source_models/pigeon/groundwork/`; the steward tool package was renamed to ubiquitous language: `rdmo-questionary` → `rdmo-steward` (commands `domain`→`model`, `add-project`→`drop-in`, `transforms`→`transformations`); the pigeon variants now resolve at `schema/source_models/pigeon/variants/`.
- Code anchors: `core/docs/regimo/regimo_resource_energy_graph_interlinked_metadata_ontology.md` · `schema/target_models/` · `schema/transformations/` · `core/src/regimo_core/` (interfaces, registry, socket, domain, notifications, sync) · `components/socket-rdmo/rdmo-steward/` · `components/utils/lib/kafka/roundtrip_madmp.py` (first socket-wired publish).

---

## 7 · Decisions (2026-12-04)

1. **Ingest map / Emit map** are the names for a socket's two declarative directions — **decided** (user preferred over inlet/outlet).
2. **Notification** as the umbrella term for DMP-like statement collections — introduced by the user's edit; **confirm as final** (last open language decision).
3. **Pub/sub registry lives in `regimo_core`** — **decided**; no separate module when the registry materialises.
4. **`regimo` is the rename nickname for `*__to__internal` transformations** — **decided** (Phase 1 target: `dmp__to__regimo`, `columns__to__regimo`, …).
5. **The pub/sub registry is the communication model; the Confluent schema-registry is transport plumbing** — decided (glossary distinction recorded 2026-12-04): payload (de)serialisation/versioning stays with the schema-registry; *who publishes what where* is declared in the pub/sub registry in `regimo_core`.
6. **Socket provenance belongs in the round-trip crate** — decided (2026-12-04, WP2): `provenance/recipe.json` records which socket performed the round trip and on which topic its result is emitted (absent in pre-WP2 crates).
7. **Consumed Notifications persist immediately** — decided (2026-12-06): a consumed Notification's Statements become Records at once (graph store); a steward **Verdict** gates release/visibility and further emission, not persistence.
8. **Aggregate inventory of the core domain** — accepted interactively (2026-12-06): (1) `Transformation` and `Socket` confirmed as the living aggregate roots as designed; (2) the pub/sub registry (Communication Model) is a **declarative document, not an aggregate** — its entries are value objects, the `Socket` is the aggregate that registers into it; (3) **Notification** materialised as an aggregate root (lifecycle `emitted → consumed → recorded`, `Statement` value object); (4) **Record** materialised as an aggregate root (identity = the statement's regimo IRI, provenance = notification id, `Verdict` as a **value object** decorating it); (5) sync `ProjectState` stays **infrastructure** (supporting subdomain bookkeeping, not domain language).
