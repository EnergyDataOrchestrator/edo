---
type: method-doc
title: "Pigeon-to-regimo usability plan — questionary, transformations and PID sources"
status: draft               # draft | review | accepted
created: 2026-12-06
owner: "@me"
tags:
  - pigeon
  - rdmo
  - madmp
  - regimo
  - pid
  - plan
related:
  - "[[maDMP-LinkML-Pipeline]]"
  - "[[CF2-011-Pigeon-RDMO-mapping]]"
  - "[[CF1-015-DOI-drop-in]]"
  - "[[Context Map]]"
---

# Pigeon-to-regimo usability plan

> **One-liner:** make the steward's chain *usable end to end* on the seed
> project — capture answers with the pigeon questionary, lift them through
> the RDMO pivot into maDMP, land them as regimo **Records** — and let the
> user exploit **persistent-identifier sources** (Handle.net, ORCID, DOI,
> PIDINST/SMS/B2INST) as bus sockets triggered by Notifications.

---

## 1 · Goal and running example

**Goal:** a data steward can, in one session, take a questionary's answers
and walk them down the declared chain until the regimo records exist in the
graph store — with every link declarative (linkml-map), every engine
schema-agnostic, and every PID lookup a bus conversation.

**Running example — the seed project** (`testing/rdmo/project-measurement-02/`,
"Active power generation through a photovoltaic installation in February
2023", RDMO project #14, 31 answers): its answers are already stored against
**standard RDMO attribute paths** (`project/coordination/name`,
`project/dataset/description`, `project/costs/*`, `project/schedule/*`).
PID knowledge to gather for it:

* **DOI** `10.5445/IR/1000162908` (KIT publication — the DOIs already in
  `testing/rdmo/doi-*.project.xml`),
* **ORCID** of the contact/contributor persons,
* **Handle** of the dataset (or the project), minted/resolved via Handle.net,
* **PIDINST** (`sms`/`b2inst`) of the instrument (`project/dataset/instrument/*`
  family in the pigeon variants).

---

## 2 · Where we stand (verified 2026-12-06)

| Stage | Artefact | Status |
|---|---|---|
| Questionary variants | `schema/source_models/pigeon/variants/{oep,kit,dublin-core,zenodo}` (xml + `doi_mapping.yaml` + `rdmo_mapping.md`) | **usable** — `rdmo-steward add/preview/remove`, DOI drop-in (FEAT-013) |
| Seed project | `testing/rdmo/project-measurement-02/` + `seed_project.py` | **usable** — idempotent seed, ground-truth answers dumped |
| RDMO pivot model | `schema/rdmo_model/rdmo.linkml.yaml` (generated from `attributes.xml`) | **exists** |
| maDMP model | `schema/target_models/madmp/madmp-edo.yaml` (EDO subset of RDA 1.2) | **exists** |
| regimo interlingua | `schema/target_models/regimo/regimo-schema.yaml` (+ `.ttl`) | **exists** |
| maDMP → regimo map | `schema/transformations/madmp__to__regimo/map.linkml-map.yaml` (P1–P47) | **verified** (isomorphic graph, 41/41 checks) |
| pigeon → RDMO map | `schema/transformations/pigeon__to__rdmo/` | **reserved — map to be authored** |
| pigeon → maDMP map | `schema/transformations/pigeon__to__madmp/` | **legacy baseline only — map to be re-authored** |
| RDMO → maDMP map | — | **missing folder entirely** (inside RDMO the bespoke-but-declarative `madmp-exporter` renders it; outside, nothing) |
| answers → domain instance | `groundwork/Metadata/project_values_nested.json` (legacy shape) | **no declarative spec** |
| Records on the bus | `regimo_core.records` / `regimo_core.notifications` aggregates, `regimo-core consume` | **aggregates accepted 2026-12-06; consuming wiring not yet fed by the pipeline** |

## 3 · The plan (phases)

```mermaid
flowchart TD
    subgraph P1["Phase 1 — answers in (capture)"]
        A1["answers → rdmo.linkml instance<br/>(declarative spec answers__to__rdmo<br/>or re-use of the set/path shape)"]
    end
    subgraph P2["Phase 2 — the declarative chain"]
        B1["pigeon__to__rdmo<br/>(linkml-map, seed via linkml-map-seed)"]
        B2["rdmo__to__madmp<br/>(new folder; parity with<br/>madmp-exporter renderer)"]
        B3["madmp__to__regimo ✅"]
    end
    subgraph P3["Phase 3 — records (the §7.7 flow)"]
        C1["socket-rdmo emits maDMP on edo.dmp.v1"]
        C2["consumer: mark_consumed →<br/>records_from_notification →<br/>RecordRepository"]
    end
    subgraph P4["Phase 4 — PID source sockets"]
        D1["PID request Notification<br/>(Questionary Wizard)"]
        D2["DOI / ORCID / Handle / PIDINST sockets<br/>(FEAT-013 generalized)"]
        D3["statements back on the bus →<br/>answers + records"]
    end
    P1 --> P2 --> P3 --> P4
```

### Phase 1 — answers in: RDMO answers → domain instance

The seed answers (`attribute`, `set_prefix`, `set_index`, `value` tuples)
become a typed instance of the pivot model. The transform is *structural*
(paths → nested objects per the class tree of `rdmo.linkml.yaml`); it must be
expressed declaratively (a linkml-map or a shape contract the map consumes),
not as bespoke Python — precedent: the retired `answers__to__madmp` taught us
that driver assembly knowledge must live in the map (FEAT-015 paradigm).

* Deliverable: declarative **answers → pivot-instance** spec + verify script
  (ground-truth answers → nested instance, parity against
  `project_values_nested.json` semantics).
* Validation: the seed project's 31 answers round-trip losslessly.

### Phase 2 — the declarative transformation chain

1. **`pigeon__to__rdmo`** — author the reserved map
   (`schema/transformations/pigeon__to__rdmo/map.linkml-map.yaml`,
   source `pigeon-schema.yaml` → target `rdmo.linkml.yaml`) using the
   **linkml-map-seed** procedure: seed from the per-variant `rdmo_mapping.md`
   rationales, extend per slice with verify scripts. Covers the *whole*
   pigeon domain (families, not per-variant subsets).
2. **`rdmo__to__madmp`** — new folder `schema/transformations/rdmo__to__madmp/`:
   `map.linkml-map.yaml` (`rdmo.linkml.yaml` → `madmp-edo.yaml`). This is the
   link the chain *names* but the repo *lacks*. The **parity partner** is the
   in-RDMO `madmp-exporter` (declarative mapping spec `madmp-export.mapping.yaml`):
   the map must reproduce the exporter's rendered maDMP for the seed project
   (parity verdict feeds the `Transformation` aggregate).
3. **`pigeon__to__madmp`** — re-author the direct lift from the legacy
   baseline (`legacy-pigeon-to-madmp.linkml-map.yaml`), kept as the
   cross-check that both routes agree on pigeon semantics.
4. **`madmp__to__regimo`** — exists and is verified; only re-verification
   after upstream maps change.

Validation gate per map: round-trip crate + parity (`Transformation`
aggregate records the verdicts; `TransformationVerified` events announce them).

### Phase 3 — records: the consumed side of the pipeline

Wire the consuming loop to the real §7.7 flow (replacing the bootstrap
observing handlers from the Phase-2 work):

* socket-rdmo publishes the maDMP payload on `edo.dmp.v1`
  (`roundtrip_socket()` already declares the emit map),
* the consumer builds a **`Notification`** (`kind="dmp"`, statements from the
  regimo lift), `mark_consumed()` → `records_from_notification()` →
  `RecordRepository` — persistence immediate, steward Verdict gates release.

* Deliverable: `socket-rdmo`'s ingest map + handler in
  `rdmo_steward/socket_wiring.py` driven by `run_consuming_loop`; records for
  the seed project visible in the steward TUI.

### Phase 4 — PID source sockets (FEAT-013 generalized)

The DOI drop-in already proved the pattern: **declarative per-variant
mapping tables + one generic engine** (`doi_plan.py`). Generalize it from
"DOI → answers" to "**PID source socket** → knowledge":

* **Communication model** (registry + notification registry): a PID *request*
  Notification (e.g. kind `pid-request` on a topic such as
  `edo.pid.request.v1`) carries what is known (name, kind of PID sought,
  project/dataset context); each PID socket subscribes, resolves against its
  authority, and emits a **Notification with Statements** back
  (kind `pid`, e.g. on `edo.pid.v1`) — consumed statements become Records
  and/or answers (per-variant mapping tables, as today).
* **Sockets** (each a `Socket` declaration + ingest/emit maps + per-variant
  mapping table, zero bespoke logic):
  * **DOI/DataCite** — first (existing `doi_plan` machinery),
  * **ORCID** — person/contributor disambiguation (`project/coordination/*`),
  * **Handle** — dataset/project handles,
  * **PIDINST** — instrument PIDs via SMS/B2INST (`project/dataset/instrument/*`).
* **Questionary Wizard** integration: the wizard (Abstract Model Tree 3)
  emits the PID request with what the user already typed; resolved knowledge
  pre-fills answers (no fabricated answers — empty stays open, CF1-013 rule).

Validation: for the seed project, DOI `10.5445/IR/1000162908` resolves into
publication answers and records; ORCID of the contact resolves into
contributor statements; the PIDINST lookup returns "not resolvable" *loudly*
(no fabrication).

## 4 · Traceability to cards

| Plan item | Card |
|---|---|
| pigeon → RDMO map | [[CF2-011-Pigeon-RDMO-mapping]] (T01 inventory, T02 artifacts, T03 exporter consumes) |
| maDMP chain + exporter parity | [[CF2-002-maDMP-EDO]], [[CF2-004-LinkML-Map]] |
| PID sources | [[CF1-015-DOI-drop-in]] (prototype), new story for ORCID/Handle/PIDINST |
| Records flow | Context Map §7.7, Phase-3 aggregates (decision §7.8) |
| Wizard integration | Questionary Wizard (Abstract Model Tree 3), [[CF2-001-Pigeon-questionary]] |

## 5 · Decisions (answered 2026-12-06 by the steward)

1. **Pipeline entry = an RDMO project** whose questions were answered
   according to a **pigeon-variant catalog**. The attributes flow through the
   pipeline as defined (pigeon answers → RDMO pivot → maDMP → regimo
   Records). The existing seed projects (`project-measurement-02`, the
   `doi-*.project.xml` examples) are *not* pigeon-projects — the canonical
   pigeon seed still has to be fabricated (the steward offers to answer
   questions) or merged out of the existing examples
   (`testing/rdmo/doi-10.5445-ir-1000162908.pigeon-catalog.project.xml` is a
   starting point). **Open: merge existing examples vs. fabricate fresh.**
2. **`rdmo__to__madmp` lives in parallel to the `madmp-exporter`** — both
   stay, with a parity gate (exporter inside the RDMO instance, declarative
   map outside).
3. **Bus before topics.** The bus (infrastructure, materialised through
   `docker-compose.yml`) is restored and verified first; the communication
   model / topic design is only discussed afterwards.
4. **Sockets to realise now** (names as decreed; each with an ontology under
   `schema/ontology/`):
   * **socket-publication** — DOI enrichment,
   * **socket-publisher** — ORCID *and* ROR enrichment,
   * **socket-founder** — ROR (funder) enrichment,
   * **socket-instrument** — PIDINST (SMS / B2INST) enrichment.
   Handle.net remains a named example of a PID source (future socket);
   it is not in this first batch. Topic names (`edo.pid.request.v1` /
   `edo.pid.v1`) stay *proposals* until the bus/topics are designed.
5. **PID priority:** DOI machinery exists partially — a DOI can already
   *persist* a project on the RDMO side (FEAT-013 drop-in); the goal is
   **interactive enrichment** of a project from a DOI knowledge server, which
   does not exist yet. DataCite REST is public; ORCID public API is
   reachable; ROR is public; SMS/B2INST need instance credentials (to be
   provided when socket-instrument is built).

---

## 6 · Activity log

- *2026-12-06:* plan drafted after the user's directive (pigeon usable,
  chain to regimo records, PID sources as notification-triggered sockets);
  `rdmo__to__madmp` folder scaffolded as the chain's missing link.
- *2026-12-06 (later):* steward answered §5 — §5 renamed to *Decisions*;
  pipeline entry fixed to a pigeon-variant RDMO project; exporter parity
  gate accepted; bus restore prioritised over topics; socket batch fixed to
  socket-publication (DOI), socket-publisher (ORCID+ROR), socket-founder
  (ROR), socket-instrument (PIDINST), each with its own ontology under
  `schema/ontology/`. Bus restore verified: `docker-compose.yml` present at
  repo root (identical to 4ace373), stack up, core live Kafka test green.
- *2026-12-06 (later):* first socket batch scaffolded —
  `components/socket-{publication,publisher,founder,instrument}` (identity
  declarations through the `regimo_core.socket.Socket` framework; topic maps
  pending the PID conversation design) with ontologies committed in the
  `schema/ontology` submodule (`sockets/…`, all five LinkML stubs compile).
- *2026-12-06 (later):* steward accepted the two PID topics; the PID
  conversation landed in core (`edo.pid.request.v1` request kind +
  `edo.pid.v1` knowledge kind, socket-ux bootstrap now mirrors the registry
  SSOT) and the four sockets' **reactions** are wired through the engine in
  core (`run_consuming_loop`): request in → resolver → regimo statements out
  (resolvers pending, loud `NotImplementedError` until then).
- *2026-12-06 (later):* pigeon seed merged (decision: merge, not fabricate) —
  `testing/rdmo/pigeon-seed/pigeon-seed.project.xml`: one pigeon-catalog
  project, 4 datasets (Semantico in all four variant families, two Zenodo
  publications, PV Measurement 02), provenance per value in `external_id`,
  regenerable via `merge_examples.py`; instantiable through
  `testing/rdmo/seed_project.py`.
- *2026-12-06 (later):* post-restart verification + first full sync round
  after the schema restructuration. RDMO (`:8000`, 83 projects), Fuseki
  (`:3031/projects`, healthy) and the bus stack (zookeeper/kafka/
  schema-registry/socket-ux/novacrate) all up. Two stale-path defects
  surfaced and fixed: `fuseki_proto` still pointed at the dissolved
  `schema/ontology/Models/` + `dmp__to__regimo` locations (infrastructure
  `ae02eed`), and the `madmp__to__regimo` map lacked a `Cost` class
  derivation, which skipped every project carrying a cost entry (umbrella
  regimo-core sync --once` then created **all 82 RDMO projects
  as records** — including the pigeon seed (project 16) — Fuseki `/projects`
  grew 221 -> 1098 triples.
- *2026-12-07:* **PIDINST enrichment round (project 16, KIT AtmoHub weather
  station).** The oep variant's instrument family gained the enrichment
  slots (name, manufacturer, model, serial_number, sensor_type, location,
  description — askable questions, the write-back places for the acquired
  knowledge). Core side: `RDMOClient.get_values`, PID discovery over the
  project values (attribute-URI suffix table, default
  `…/instrument/pidinst`), `regimo-core pid-request` emitting the request
  notifications on `edo.pid.request.v1`, and `regimo-core pid-record`
  consuming `edo.pid.v1` — reactions are marked consumed, become Records
  (Context Map §7.7) and are serialized into Fuseki with the
  regimo-schema-driven `GraphSerializer` (class inferred from the instance
  keys, loud on nonconforming payloads). Socket side: the **resolver landed**
  (`socket-instrument.resolver.PIDINSTResolver`) — handle.net REST API →
  resolved URL → declarative `SERVICE_MAPPINGS` table (kit-sms first:
  SMS device record → regimo `Sensor` slots; the record's
  `persistent_identifier` must repeat the requested handle), reaction emits
  the `pid` Notification; `socket-instrument consume` drives the loop.
  Suits: core 183 tests, socket-instrument 16 tests green.
