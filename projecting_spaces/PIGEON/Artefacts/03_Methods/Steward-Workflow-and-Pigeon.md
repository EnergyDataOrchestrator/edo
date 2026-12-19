---
type: method-doc
title: "Steward Workflow and Pigeon — realising the feasibility workflow 01–12"
status: draft               # draft | review | accepted
created: 2026-12-19
owner: "@me"
branch: "feat/pigeon-steward-interface"
tags:
  - pigeon
  - workflow
  - feasibility
  - steward
related:
  - "[[Pigeon Context Map]]"
  - "[[Pigeon DDD]]"
  - "[[00_Index]]"
  - "[[Pigeon-to-regimo-usability-plan]]"
---

# Steward Workflow and Pigeon — realising the feasibility workflow 01–12

> **One-liner:** Pigeon is the steward's tool for *realising* the feasibility workflow documented in `projecting_spaces/EDO/Artefacts/07_Fragments/` — steps 01–11 for the low-level measurement series, step 12 for the high-level project application (repeating 01–11). This note maps each step to the EDO context that owns the domain work and to the Pigeon context/capability that should make it operable by a steward.

Grounded in: [[00_Index]] (Aktionsplan) and fragments 01–12; [[Pigeon Context Map]] (contexts 1–8); [[Pigeon DDD]]; current tooling in `infrastructure/edo_infra`, `components/socket-rdmo/rdmo-steward`, `infrastructure/fuseki-proto`, and `infrastructure/pigeon`.

> **Reading note — present vs. target.** The step catalogue is **established** (the fragments exist). The *Steward Workflow* context in Pigeon is **proposed** and has no code yet. The "Today" column reports what exists on 2026-12-19, using the legend below.

---

## 1 · The journey at a glance

```mermaid
graph TD
    S01["01 Definition<br/>low-level example"]
    S02["02 DMP creation<br/>RDMO questionary"]
    S03["03 SMS description"]
    S04["04 Internal format description"]
    S05["05 LinkML schemas"]
    S06["06 Transformations"]
    S07["07 LinkML map"]
    S08["08 Link DMP and SMS"]
    S09["09 RO-Crate generation"]
    S10["10 NovaCrate editing"]
    S11["11 Publish to OEP"]
    S12["12 High-level repeat<br/>steps 01 to 11 again"]

    S01 --> S02 --> S03 --> S04 --> S05 --> S06 --> S07 --> S08 --> S09 --> S10 --> S11
    S11 -.-> S12
    S12 -.-> S01
```

- **Low-level journey:** steps 01–11, one measurement series (the Weatherstation example).
- **High-level journey:** step 12 repeats 01–11 for a project application (high-level DMP).
- **Journey** = one traversal for one concrete project. Two journeys of the same workflow run side by side.
- **Journey record (decided 2026-12-19):** a Journey is recorded as vault notes under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (see its README); the exact writer specification is [[Journey-Note-Shape]]. Pigeon stays out-of-band and works without socket-ux or any other EDO part.
- **Acceptance runbooks:** Robot Framework is an optional runbook/acceptance layer, never the workflow state machine; first server-independent tranches R1–R3 (fragments 02 offline, 04/05, 06/07 legacy + 09) are in [[Robot-Runbooks-and-Pigeon]].

---

## 2 · Step-by-step ownership map

Legend for "Pigeon today": **✓ in Pigeon** · **◐ via CLI/partially** · **○ target**.

Fragments: [[01_Definition_low_level_Beispiel]] · [[02_DMP_Erstellung]] · [[03_SMS_Beschreibung]] · [[04_Internes_Format_Beschreibung]] · [[05_LinkML_Beschreibung]] · [[06_Transformationen]] · [[07_LinkML_Map]] · [[08_Verknuempfung_DMP_SMS]] · [[09_Generierung_RO_Crate]] · [[10_NovaCrate]] · [[11_Veroeffentlichung_OEP]] · [[12_High_Level_Wiederholung]].

| Step | What the steward must achieve | EDO owning context | Pigeon context · capability | Pigeon today |
|---|---|---|---|---|
| 01 · Definition | Define a small, bounded low-level scenario (measurement series) that the whole cycle will run on. | Steward Workflow | Steward Workflow · journey/setup view (artefact: a short definition note) | ○ target |
| 02 · DMP creation | Install/select the pigeon questionary variant, answer it in RDMO, arrive at an RDMO project to work on. | Questionary Capture · Notifications (DMP) | Exporter & Questionary Admin · Project Capture | ◐ `edo-infra install-pigeon-questionary`, `create-project-from-doi`; `rdmo-steward` `variants`/`seed`/`dropin`/`tui`. Exporter install authority: `rdmo-steward exporters` (decided 2026-12-19); Questionary Wizard UX lives on socket-ux and is embedded in Pigeon when socket-ux is present (decided 2026-12-19) |
| 03 · SMS description | Describe the sensor/measurement system (SMS) declaratively. | Socket Framework (`socket-sms`) | Steward Workflow · step panel (artefact view / template) | ○ target |
| 04 · Internal format description | Describe EDO's internal format (regimo/pivot model) at working level. | regimo Ontology | Steward Workflow · model view | ○ target |
| 05 · LinkML schemas | Provide LinkML descriptions for DMP, SMS and the internal format. | regimo Ontology · schema source models | Steward Workflow · model view (show + link to schema repo paths) | ○ target |
| 06 · Transformations | Describe how DMP and SMS are transformed into the internal format. | Transformation & Mapping | Steward Workflow · transformation overview (dry-run capable) | ○ target; logic already exercised in `rdmo-steward` |
| 07 · LinkML map | Provide and verify the linkml-map spec for the transformation into the internal format. | Transformation & Mapping | Steward Workflow · verify/dry-run view | ○ target; `rdmo-steward` `preview` / `mapping_inspector` |
| 08 · Link DMP and SMS | Link the DMP and SMS artefacts (records) into one coherent model. | Transformation & Mapping | Steward Workflow · step panel | ○ target |
| 09 · RO-Crate generation | Generate an RO-Crate from the internal format. | Transformation & Mapping · regimo | RO-Crate Curation · generation | ◐ bespoke `RoCrateMapper` exists, not the EDO route |
| 10 · NovaCrate | Load the RO-Crate into NovaCrate and edit it with the steward. | socket-ux · Editor | RO-Crate Curation · editing roundtrip | ◐ JSON editor + WebView `LOAD_CRATE` push; NovaCrate URL not configured. Decided 2026-12-19: embedded WebView, edits return to the crate over NovaCrate's iFrame interface (URL/contract wiring pending) |
| 11 · Publish to OEP | Publish the edited RO-Crate to the target repository (OEP). | Publication sockets (CF4) | Publication · validate + publish | ✓ direct OEP client (`OpenEnergyPlatformClient`), provisional (`extractUrl` stub) |
| 12 · High-level repeat | Repeat 01–11 for the high-level project application. | Steward Workflow | Steward Workflow · second journey | ○ target |

---

## 3 · What "realising a step" means for Pigeon

A step is not "done" by showing a button. For each step, Pigeon's capability must:

1. **Show the state and the reason.** Derive the step state from artefacts and evidence, not from a hand-set flag: done / partial / open / missing, with the reason (what is present, what is missing). The steward must see *why* a step is open.
2. **Show the artefacts and evidence at known paths.** Every step names its deliverables and where they live — vault note path, schema path, transformation key, generated crate path, verify verdict. The view links to them.
3. **Do the action through a port, or invoke the authoritative CLI.** Pigeon never duplicates domain logic. **Facade first** (decided 2026-12-19): either a capability context exposes a port/use case, or the step invokes `edo-infra` / `fuseki-proto` / `rdmo-steward` as the authority and presents its result. CLI-to-library conversions are tracked in [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]]; exporter install/remove authority is `rdmo-steward exporters`.
4. **Record evidence.** A step's outcome is traceable: a verify verdict, a round-trip crate, a parity result, a generated report. Evidence is what a gate checks later.
5. **Support both journey levels.** A `Journey` is parameterised by level (low-level measurement series vs high-level project application); the same step catalogue runs twice with distinct artefacts. Step 12 instantiates the second journey. A Journey is recorded as vault notes under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (decided 2026-12-19; writer spec [[Journey-Note-Shape]]).
6. **Stay out-of-band and independent.** Pigeon is an out-of-band operator: no bus membership, reads registries/sync state/verdict evidence, invokes authoritative tooling. It runs without socket-ux or any other EDO part; socket-ux is the UX bridge and its Questionary Wizard is embedded in Pigeon as an embedded UI when socket-ux is present (decided 2026-12-19).

### Non-goals

- Pigeon does not re-implement regimo, the transformation registry, the pub/sub registry, the graph store, or RDMO questionary/exporter semantics.
- Pigeon does not own a second exporter-install implementation; the single authority is `rdmo-steward exporters`, and `edo-infra install-exporter` is retired/redirected (decided 2026-12-19, [[Pigeon Context Map]] §9).
- Pigeon does not own Questionary Wizard UX; it lives on socket-ux and is embedded when socket-ux is present; Pigeon must not require socket-ux to run (decided 2026-12-19).
- Pigeon does not require the steward to understand wire contracts; it may *show* topics/registrations and verdicts, but it composes the EDO contexts.
- Pigeon does not create a parallel workflow state machine that diverges from the fragments; the step catalogue is derived from `07_Fragments/01`–`12`.

---

## 4 · Recommended first slice

Start with an end-to-end path the code can already reach, so the Steward Workflow skeleton is proven on real steps before adding breadth:

1. **Step 02 (Project Capture):** pick/create the RDMO project for the seed measurement series (exists: `FetchProjectsUseCase`, `LoadProjectUseCase`; creation/seed via `edo-infra` / `rdmo-steward` as authority).
2. **Step 09 (RO-Crate Curation):** generate a draft crate (today `RoCrateMapper`; mark the divergence from the EDO route as evidence/gap).
3. **Step 10 (RO-Crate Curation):** edit the crate; make the NovaCrate URL configurable; embedded WebView with edits over the NovaCrate iFrame interface is decided (2026-12-19), URL/contract wiring pending.
4. **Step 11 (Publication):** validate and publish to OEP; fix `extractUrl` and move credentials to environment.
5. Then add **06/07** as dry-run/verify views (logic exists in `rdmo-steward`), **08** linkage, **03** SMS, and **04/05** model views.
6. Finally instantiate **step 12** as a second journey once the low-level journey runs end to end.

Cross-cutting from the first day: step state derived from artefacts/evidence, the "show state + reason" panel (every later step reuses it), and recording the Journey as vault notes under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (decided 2026-12-19; writer spec [[Journey-Note-Shape]]). For step evidence, the server-independent Robot runbook tranches in [[Robot-Runbooks-and-Pigeon]] can be used without the stack running.

---

## 5 · Traceability

- **Workflow specification:** [[00_Index]] · fragments 01–12 under `projecting_spaces/EDO/Artefacts/07_Fragments/` · `projecting_spaces/EDO/Artefacts/07_Fragments/Machbarkeitstudie.txt` and `.pages` · Journey notes live under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` (see its README).
- **Strategic design:** [[Pigeon Context Map]] (ownership table §5, implementation status §6, phases §7, decisions §9) · [[Pigeon DDD]].
- **EDO side:** [[Context Map]] (bounded contexts 1–10) · [[DDD]] · [[Pigeon-to-regimo-usability-plan]].
- **Implementation anchors in Pigeon (2026-12-19):** `edu.kit.iai.application.usecases.{FetchProjectsUseCase,LoadProjectUseCase,PublishProjectUseCase}`, `application.ports.{RdmoApiPort,EditorPort,OpenEnergyPlatformPort}`, `domain.{Project,ProjectDetail,RoCrate,PublicationResult}`, `infrastructure.{RdmoApiClient,RdmoProjectMapper,NovaCrateEditorAdapter,OpenEnergyPlatformClient}`, `presentation.MainController`.
- **Authoritative tooling per step (today):** `infrastructure/edo_infra` (`stack`, `install-exporter`, `install_pigeon_questionary`, `install_questionary`, `create-project-from-doi`, `reset-projects`, `add-dataset`, `admin_tui`) · `components/socket-rdmo/rdmo-steward` (`exporters`, `variants`, `preview`, `seed`, `dropin`, `feasibility`, `mapping_inspector`, `socket_wiring`, `cli`, `tui`) · `infrastructure/fuseki-proto` CLI · root `docker-compose.yml`.
- **Cards:** [[FEAT-004-pigeon-madmp-edo]] · [[FEAT-005-novacrate-editing]] · [[FEAT-007-oep-publishing]] · [[FEAT-011-edo-infra-admin-tui]] · [[FEAT-013-doi-dropin-tui]] · [[CF2-001-Pigeon-questionary]] · [[CF2-011-Pigeon-RDMO-mapping]] · [[REF-001-Pigeon-questionary]] · [[CF2-006-RO-Crate]] · [[CF3-002-NovaCrate]] · [[CF4-001-OEP-publication]] · [[CF2-014-round-trip-RO-Crate]] · [[REF-004-edo-infra-as-library]] · [[REF-005-rdmo-steward-as-library]] · [[REF-006-fuseki-proto-as-library]].

---

## 6 · Open points (to decide with the user)

**Resolved (2026-12-19, [[Pigeon Context Map]] §9):** exporter-install authority = `rdmo-steward exporters`; Pigeon is an out-of-band operator independent of any other EDO part; facade first with CLI-to-library cards [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]]; REST backend scope approved with the baseline surface, auth, CORS, port and launcher closed ([[Pigeon Context Map]] §9 decision 13); Journey lives as vault notes under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` with the note shape closed (decision 12: one note `YYYY-MM-DD_HHMM_Journey-<LL|HL>-<slug>.md`); Questionary Wizard lives on socket-ux and Pigeon reaches it as an embedded UI when socket-ux is present; NovaCrate integration is an embedded WebView with edits returned over the NovaCrate iFrame interface; vault folder name `PIGEON` accepted.

**Still open**

- **Entry step.** Does a Journey start at **01** (definition note) or **02** (DMP creation)? Step 01 currently has no artefact in the repo; proposed: allow step 01 to be satisfied by a linked vault note, but the first implemented slice starts at 02.
- **High-level artefacts.** Step 12 reuses the 01–11 catalogue but needs a distinct artefact set (project application DMP, its SMS/schema if any). Decide whether the journey level is a first-class property of every artefact record.
- **Gate verification source.** When a gate says "verify verdict is green", is that read from the transformation registry/verify output (EDO) or checked locally by Pigeon? Proposed: read EDO's verdict as evidence; never recompute transformation semantics in Pigeon.
- **Questionary variant per journey.** Which pigeon variant (OEP, KIT, Dublin Core, Zenodo) applies is driven by the target platform chosen for step 11 — decide where the steward picks it (step 02 vs step 11).
- **Authoring vs viewing for steps 03–05.** Model/schema authoring lives in the schema repository; proposed: Pigeon shows and links first, editing later only if the schema context exposes a safe surface.
