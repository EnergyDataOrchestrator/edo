---
type: vault-index
title: "PIGEON — Pigeon as EDO's steward interface (vault)"
status: draft               # draft | review | accepted
created: 2026-12-19
owner: "@me"
tags:
  - pigeon
  - vault
  - index
---

# PIGEON — Pigeon as EDO's steward interface

> **One-liner:** This vault holds the strategic design and working documents for turning
> `infrastructure/pigeon` into the **ultimate interface for EDO**: launch EDO, monitor EDO
> and its sockets, manage/install/remove RDMO exporters and questionaries, and let the
> **data steward realise the feasibility workflow** in
> `projecting_spaces/EDO/Artefacts/07_Fragments/` (steps 01–12).

Mirrors the structure of the EDO vault (`projecting_spaces/EDO/`) so documents can move
between the two without reorganisation.

---

## Reading order

1. [[Pigeon Context Map]] — **start here.** Domain vision, subdomain classification, the
   eight bounded contexts, context map, glossary seed, workflow ownership, verified
   implementation status, phased plan, decisions and open questions.
2. [[Pigeon DDD]] — what DDD conformance already exists in Pigeon's code, what the gaps
   are, the advantages, and where Pigeon deliberately stops.
3. [[Steward-Workflow-and-Pigeon]] — the feasibility workflow (steps 01–12) mapped to EDO
   contexts and Pigeon contexts/capabilities, step by step, with a recommended first slice.
4. [[Pigeon-EDO-Dependencies]] — what Pigeon needs from EDO per workflow step (01–12):
   verified state, gaps/failures, cross-cutting dependencies, EDO-side cards REF-007..010,
   report corrections and the workflow-sequencing recommendation.
5. [[Journey-Note-Shape]] — implementation-ready writer specification for a Journey note
   (file name, metadata, section order, golden example, renderer obligations) refining
   [[Pigeon Context Map]] §9 decision 12.
6. [[Robot-Runbooks-and-Pigeon]] — the workflow-sequencing recommendation made concrete:
   Robot Framework as an acceptance/runbook layer (never the state machine), the first three
   server-independent tranches R1–R3, deferred tranches and layout.

Related EDO documents: [[Context Map]] · [[DDD]] · [[00_Index]] ·
[[Pigeon-to-regimo-usability-plan]].

---

## Decisions recorded (2026-12-19)

Full record and open questions: [[Pigeon Context Map]] §9.

| # | Decision |
|---|---|
| 1 | **Exporter authority:** `rdmo-steward exporters` is the single authority for installing/removing RDMO exporters; `edo-infra install-exporter` is retired/redirected. |
| 2 | **Out-of-band operator:** Pigeon is not a bus participant; it reads registries/sync state/evidence and invokes authoritative tooling. It runs independently of socket-ux and of any other EDO part. |
| 3 | **Facade first:** Pigeon calls `edo-infra`, `fuseki-proto`, `rdmo-steward` behind ports; process supervision stays out. CLI→library conversions are tracked in [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]]. |
| 4 | **Journey record:** a Journey lives as vault notes under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/`. |
| 5 | **socket-ux is the UX bridge:** the Questionary Wizard lives on socket-ux; Pigeon reaches it as an embedded UI when socket-ux is present. Pigeon does not require socket-ux or any other EDO part to run. |
| 6 | **NovaCrate integration:** embedded WebView; edits return to the crate over NovaCrate's iFrame interface. |
| 7 | **REST backend scope approved:** Pigeon gets a headless REST backend as a first-class API for other clients (same use cases as the desktop shell); `mvn spring-boot:run` becomes the future headless API after wiring and fixing the `8081` port conflict. |
| 8 | **Vault folder:** `projecting_spaces/PIGEON` accepted. |
| 9 | **Journey record shape:** one note `YYYY-MM-DD_HHMM_Journey-<LL\|HL>-<slug>.md` under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/`, report conventions, monochrome legend; details in [[Pigeon Context Map]] §9 decision 12 and [[Journey-Note-Shape]]. |
| 10 | **REST API baseline:** `/api/v1` (health, projects, crate, publish), bearer token `PIGEON_API_TOKEN` (health exempt), loopback bind by default, configurable CORS, port `8091`, Maven profile `headless`; details in [[Pigeon Context Map]] §9 decision 13. |
| 11 | **Open:** none at strategic level; Phase 3 workflow details remain in [[Steward-Workflow-and-Pigeon]] §6. |

## Vault structure

```
projecting_spaces/PIGEON/
├── README.md                      ← this index
├── Artefacts/
│   ├── 02_Models/
│   │   ├── Pigeon Context Map.md  ← DDD strategic design (Phase 0)
│   │   ├── Pigeon DDD.md          ← DDD conformance: evidence, gaps, advantages
│   │   ├── Pigeon-EDO-Dependencies.md ← Pigeon needs per step + EDO gap cards
│   │   └── Journey-Note-Shape.md  ← writer spec for the Journey note (decision 12)
│   ├── 03_Methods/
│   │   ├── Steward-Workflow-and-Pigeon.md
│   │   └── Robot-Runbooks-and-Pigeon.md ← Robot runbook tranches R1–R3
│   ├── 04_Instantiations/
│   ├── 05_Cards/
│   ├── 06_Tasks/
│   ├── 07_Fragments/
│   ├── 08_Images/
│   └── 09_ROCrates/
├── Features/
├── Organisation/
├── Releases/
└── Sprints/
```

- **`Artefacts/02_Models`** — strategic and tactical design notes.
- **`Artefacts/03_Methods`** — how the steward works EDO through Pigeon.
- **`Artefacts/04_Instantiations`** — concrete instances (later).
- **`Artefacts/05_Cards`** — cards/features of the Pigeon world (see the card table below; Pigeon-relevant EDO cards still live in `projecting_spaces/EDO/Features/`).
- **`Artefacts/06_Tasks`** — task breakdowns (later).
- **`Artefacts/07_Fragments`** — Pigeon-specific fragments (the feasibility fragments
  themselves live in `projecting_spaces/EDO/Artefacts/07_Fragments/`).
- **`Artefacts/08_Images`** — diagrams and figures.
- **`Artefacts/09_ROCrates`** — RO-Crate artefacts of this vault.
- **`Features/`, `Releases/`, `Sprints/`** — Pigeon planning documents.
- **`Organisation/`** — Pigeon cards/projects inherit the shared templates from
  `projecting_spaces/EDO/Organisation/` until Pigeon-specific templates exist.

---

## Status (Phase 0, 2026-12-19)

| Area | State |
|---|---|
| **Strategic design** | Done — [[Pigeon Context Map]] (8 bounded contexts, context map, glossary seed). |
| **DDD conformance note** | Done — [[Pigeon DDD]] (verified against code at `ffc4058`, gaps listed). |
| **Steward workflow mapping** | Done — [[Steward-Workflow-and-Pigeon]] (steps 01–12). |
| **Code reality** | Pigeon's Java code implements fetch RDMO project → map to RO-Crate → edit JSON → publish to OEP, and in commit `71a4f6f` the Phase 1–2 cards (PIGEON-001..005): headless REST backend, config hygiene, Runtime Control facade, EDO status/socket observability and exporter/questionary administration behind ports. Steward Workflow (PIGEON-006..009) is **target**; the authoritative work stays in `infrastructure/edo_infra`, `rdmo-steward` and `fuseki-proto`. |
| **Journey note & runbooks** | Writer spec [[Journey-Note-Shape]] and Robot runbook decision [[Robot-Runbooks-and-Pigeon]] (first tranches R1–R3, server-independent) written 2026-12-19. |
| **Cards and design closed** | Phase 0 design closed 2026-12-19; Phase 1–3 cards written ([[PIGEON-001-headless-rest-backend]] … [[PIGEON-009-embedded-questionary-wizard]]). Phase 1–2 cards PIGEON-001..005 are implemented in `infrastructure/pigeon` commit `71a4f6f` (local, ahead of `origin/main`); Phase 3 cards PIGEON-006..009 are backlog. EDO-side dependencies and gap cards: [[Pigeon-EDO-Dependencies]]. |

---

### Cards (Phase 1–3)

| Card | Phase | Scope |
|---|---|---|
| [[PIGEON-001-headless-rest-backend]] | 1 | Headless REST backend: profile `headless`, port `8091`, `/api/v1` baseline, auth, CORS. |
| [[PIGEON-002-config-credentials-hygiene]] | 1 | Config and secrets via environment, correct RDMO/NovaCrate URLs, retire legacy `service/` and `CrateProject`, docs. |
| [[PIGEON-003-runtime-control-facade]] | 2 | `RuntimePort`: component status and start/stop/restart via `edo-infra` / `fuseki-proto`. |
| [[PIGEON-004-edo-status-socket-observability]] | 2 | Read-only EDO status and socket registry/sync-state observability; no bus membership. |
| [[PIGEON-005-exporter-questionary-admin]] | 2 | `ExporterAdminPort`: exporters (single authority `rdmo-steward exporters`), variants and preview. |
| [[PIGEON-006-steward-workflow-model]] | 3 | Step catalogue 01–12, journeys (LL/HL), gates, evidence, journey note rendering. |
| [[PIGEON-007-steward-workflow-first-slice]] | 3 | Step panels for the implemented path: 02, 09, 10, 11. |
| [[PIGEON-008-steward-workflow-dryrun-model-steps]] | 3 | Step panels for 01, 03–08 and the high-level repeat (12). |
| [[PIGEON-009-embedded-questionary-wizard]] | 3 | Embedded Questionary Wizard from socket-ux when present; Pigeon works without it. |

### EDO dependency gap cards

Tracked in full in [[Pigeon-EDO-Dependencies]] §5; these are EDO-side cards, not Pigeon cards.

| Card | Gap |
|---|---|
| [[REF-007-questionary-wizard-embed-contract]] | Questionary Wizard embed mode + context contract on the socket-ux side. |
| [[REF-008-sms-to-regimo-declarative-map]] | Missing `sms__to__regimo` linkml-map (plus stale default path). |
| [[REF-009-rdmo-to-madmp-map-parity]] | Missing `rdmo__to__madmp` map and parity gate vs `madmp-exporter`. |
| [[REF-010-pid-resolvers-socket-enrichment]] | Real PID resolvers for publication, publisher and founder sockets. |

---

## Code and tooling this vault describes

- **Pigeon application:** `infrastructure/pigeon` (JavaFX + Spring Boot, package `edu.kit.iai`; own git repository).
- **Existing runtime/admin tooling to be surfaced:** `infrastructure/edo_infra` (`stack`, `instance`, `setup_instance`, `install_exporter`, `install_pigeon_questionary`, `install_questionary`, `create-project-from-doi`, `reset-projects`, `add-dataset`, `admin_tui`).
- **Questionary/exporter tooling:** `components/socket-rdmo/rdmo-steward` (`exporters`, `variants`, `preview`, `seed`, `dropin`, `feasibility`, `mapping_inspector`, `socket_wiring`, `cli`, `tui`).
- **UX bridge (optional, consumed when present):** `socket-ux` (EDO bounded context 8) — hosts the Questionary Wizard (embedded UI in Pigeon when present) and is the bridge between EDO and every user experience, including Pigeon; Pigeon never requires it to be running.
- **Semantic/triple-store prototyping:** `infrastructure/fuseki-proto`.
- **Questionary variant model:** `schema/source_models/pigeon/variants/` (`oep`, `kit`, `dublin-core`, `zenodo`).
- **Stack definition:** root `docker-compose.yml`.

---

## Conventions

- **File names.** Strategic notes are prefixed `Pigeon` (`Pigeon Context Map.md`,
  `Pigeon DDD.md`) to avoid duplicate-name ambiguity with the EDO vault's `Context Map.md`
  and `DDD.md` inside the shared `projecting_spaces/.obsidian` vault.
- **Terminology.** Glossary terms and their statuses live in [[Pigeon Context Map]] §4;
  reuse them (`Steward`, `Journey`, `Step`, `Artefact`, `Gate`, `Evidence`, `Component`,
  `Stack`, `Runtime state`, …). Keep the language friction list in mind: say
  *Pigeon (app)* for the cockpit and *pigeon model* for `schema/source_models/pigeon/`.
- **Present vs. target is always labelled.** Every status claim is dated and verified
  against code; target capabilities say so explicitly.
- **Links.** Use Obsidian wikilinks (`[[...]]`); do not alias with a pipe inside tables.
