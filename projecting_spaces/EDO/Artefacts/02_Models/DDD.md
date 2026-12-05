---
type: design-doc
title: "EDO conforms to Domain-Driven Design — evidence and advantages"
status: draft               # draft | review | accepted
created: 2026-12-05
owner: "@me"
tags:
  - design
  - ddd
related:
  - "[[Context Map]]"
  - "[[REF-001]]"
  - "[[FEAT-015]]"
---

# Why EDO conforms to DDD — and what that buys us

> **One-liner:** EDO is not "a tool that uses some DDD vocabulary" — it is modelled *as* a set of bounded contexts speaking one published language, with the tactical patterns (aggregates, value objects, domain events, repositories) materialised in code and guarded by tests. The DDD audit of 2026-12-05 scored the project **9/10**; the four gaps it found were closed the same day.

Grounded in: [[Context Map]] (strategic design, Phase 0–3), the code in `core/`, `schema/`, `components/`, and the audit + follow-up work of 2026-12-04/05 (regimo-core `fb16a88`–`12cd3e4`, socket-rdmo `b90dd05`).

---

## 1 · Why EDO conforms — the evidence

### 1.1 Strategic design (the patterns DDD is named after)

| DDD concept | Where it lives in EDO | Why it is genuine |
|---|---|---|
| **Domain vision statement** | [[Context Map]] header | One page that says what EDO *is*: the semantic layer that lets knowledge flow — not a list of features. |
| **Subdomain classification** | Context Map §1 | Core (regimo interlingua, transformation registry, communication model) is explicitly separated from supporting (sockets, notifications, projection) and generic (administration, transport). Modelling effort is deliberately spent where the differentiator is. |
| **Bounded contexts** | Context Map §2 — ten contexts, each with a home in the repo and its own language | Contexts are not diagrams-only: each maps to a real module boundary (`schema/ontology/`, `schema/transformations/`, `core/src/regimo_core/{registry,socket,notifications}.py`, `core/src/regimo_core/sync/`, per-socket `socket_wiring.py`, …). |
| **Ubiquitous language** | Context Map §4 glossary | The glossary terms are the *identifiers in code*: socket, ingest map, emit map, notification, projection, transformation, verify status. No parallel "business-speak vs code-speak" dictionaries. |
| **Context map relationships** | Context Map §3 | Upstream/downstream, **published language** (regimo + `madmp-edo.yaml`), **shared kernel** (`MessageHeader` contract), **open host service** (regimo-core as the first registered socket), **anti-corruption layers** (every socket translates its foreign model through declarative linkml-map specs — RDMO answers never leak into the core model). |
| **Submodule = context boundary** | 6 git submodules + root | The physical repo layout enforces what the context map declares: a bounded context cannot silently reach into another one's source tree. |

### 1.2 Tactical design (the code-level patterns)

| DDD building block | Materialisation | Guard |
|---|---|---|
| **Aggregate root: `Transformation`** | `core/src/regimo_core/domain.py` — one registry transformation + its verify history in one consistency boundary; status is *derived*, never set | `TransformationInvariantError` — loud, tested (`test_domain.py`) |
| **Aggregate root: `Socket`** | `core/src/regimo_core/socket.py` — identity + ingest/emit maps + subscriptions in one boundary with a declared → registered lifecycle | registry snapshot consistency enforced in `Socket.handle`/registration |
| **Value objects** | `VerifyProvenance`, `RoundTripRecord` (frozen dataclasses; a malformed crate record cannot reach the aggregate at all), `MessageHeader` | key convention `<source>__to__<target>` enforced at construction |
| **Domain events** | `SyncEvent` (project created/updated/removed), sync-round heartbeat, `TransformationVerified` | every event topic/schema declared in the pub/sub registry before it is published (no off-model wire contracts — tested) |
| **Repositories (ports & adapters)** | `core/src/regimo_core/sync/ports.py` — `GraphStore` (Fuseki satisfies structurally) and `SyncStateRepository` (JSON-file and in-memory adapters); the engine persists only through the port | `test_sync_repository.py` |
| **Registry as SSOT** | pub/sub registry (who talks to whom) + notification registry (what is being said) — both declarative and *load-bearing*: producers resolve their topics from them | consistency test between the two registries |
| **Pure domain** | aggregates are dataclasses with invariants — no I/O, no transport; events carry transitions onto the bus | import graph: `domain.py` imports nothing technical |

### 1.3 The audit trail

- **Audit (2026-12-05): 9/10.** Two real gaps found and fixed immediately: the `TransformationVerified` event was declared but never published (now announced by `crate-verify`), and `edo.crate.v1` was published without being declared in the registry (now on-model).
- **Follow-ups (2026-12-05): the remaining gap closed.** Repository pattern for Fuseki/state persistence, `Transformation.from_dict` now enforces invariants, `RoundTripRecord` value object replaces raw dicts at the aggregate boundary, and the notification registry is wired into production (`publish_maDMP`, `socket_wiring.DMP_TOPIC`).
- All of it is regression-guarded: 118 core tests + 286 socket-rdmo tests, pyright clean.

---

## 2 · What this conformance buys us (the advantages)

1. **The ecosystem can grow without re-architecture.** A new knowledge source (SMS, ORCID, Alex, ORKG, …) is a *socket declaration plus a declarative mapping spec* — an anti-corruption layer on top of unchanged core machinery. The communication model, not code, is the contract; onboarding a participant is configuration, not surgery.
2. **One language everywhere = fewer translation bugs.** Because glossary, code identifiers and wire contracts share terms (`madmp-edo`, `edo.dmp.v1`, verify status), a statement in a design doc maps 1:1 to code and to a Kafka header. The registries make drift *loud* instead of silent.
3. **Persistence is a detail, not a commitment.** With `GraphStore`/`SyncStateRepository` as ports, swapping Fuseki for another triple store (or adding the regimo §6 dual-representation Neo4j index) means writing one adapter — the sync engine, its invariants and its tests are untouched. The in-memory adapter already makes engine tests fast and hermetic.
4. **Correctness is enforced, not hoped for.** Aggregates refuse invalid transitions (`TransformationInvariantError`), value objects validate at construction, and `from_dict` rehydration is as strict as the constructor. Corruption via deserialisation — the classic DDD failure mode — is closed.
5. **Verifiability is part of the model.** The transformation context's language includes *parity* and *re-execution*; the aggregate derives status from evidence, so "this transformation is verified" is always traceable to a concrete crate — and now announced as a domain event instead of polled.
6. **Humans are first-class participants.** socket-ux subscribes and publishes like any service under the same model. The UI needs no bespoke side-channel: the round heartbeat and semantic events *are* the UI's data feed.
7. **Cheap, safe change.** Bounded contexts + submodules keep blast radius small: a change to the socket framework cannot silently break the ontology context; tests localise to the boundary. This is why the DDD refactoring Phases 0–3 could be merged incrementally without a big-bang.
8. **DDD score is maintainable, not a snapshot.** Because conformance lives in tests (registry consistency, invariant loudness, port compliance), it degrades visibly. A future PR that quietly bypasses a repository or publishes off-model fails CI rather than eroding the architecture.

---

## 3 · Where EDO deliberately stops (honesty section)

DDD is a means, not an aesthetic. EDO keeps generic subdomains (instance administration, transport plumbing, release tooling) *thin and commodity* — no aggregate ceremony where CRUD suffices (Context Map §1: "where the best modelling effort goes"). The remaining pragmatic trade-offs are tracked in the audit notes: per-socket consuming-loop wiring (the reactive framework exists, each socket still wires its own loop), and the schema-registry integration in docker-compose is still unused. These are roadmap items, not conformance gaps.

> **Bottom line:** EDO conforms to DDD because the strategic model ([[Context Map]]) and the tactical code tell the *same story* — and because the story is enforced by registries, invariants and tests rather than by convention. The advantage is an ecosystem that stays semantically sound while the number of participants grows.
