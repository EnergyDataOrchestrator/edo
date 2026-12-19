---
id: "PIGEON-007 — Steward Workflow step panels, first slice: steps 02, 09, 10, 11 (Phase 3)"
type: task
priority: medium
assignee: "@me"
status: backlog
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - workflow
  - ui
  - phase-3
---

> **Trigger:** [[Steward-Workflow-and-Pigeon]] §4 recommended first slice and [[Pigeon Context Map]] §7 Phase 3. Start the Steward Workflow panels with the path the code can already reach end to end: step 02 (project capture), step 09 (RO-Crate generation), step 10 (NovaCrate editing), step 11 (publication to OEP), on top of the model from [[PIGEON-006-steward-workflow-model]].

# [[PIGEON-007-steward-workflow-first-slice]] — Steward Workflow panels, first slice (Phase 3)

## Business Context
> **As a** data steward
> **I want** a guided panel per step for the implemented path (02, 09, 10, 11) showing state, reason, artefacts and evidence, with the step action available
> **So that** I can complete one journey end to end in Pigeon and see exactly what is done, what is partial and what is still missing.

## Current state (verified 2026-12-19, code at `ffc4058`)
- No step panels. Desktop `MainController` implements an implicit select → load → edit → publish path.
- Existing building blocks:
  - `FetchProjectsUseCase`, `LoadProjectUseCase`, `PublishProjectUseCase`; `RoCrateMapper`, `RoCrateValidator`, `RoCrateSerializer`; `RdmoApiClient`/`RdmoProjectMapper` (RDMO), `NovaCrateEditorAdapter(TextArea, RoCrateSerializer)`, `OpenEnergyPlatformClient` (`extractUrl` placeholder `/view/latest`).
  - `MainController.setupNova()` loads a URL and pushes `postMessage({target:'novacrate', type:'LOAD_CRATE', metadata:…})`; NovaCrate URL hardcoded ([[PIGEON-002-config-credentials-hygiene]] makes it configurable).
  - Seed/drop-in for step 02 via `rdmo-steward` (`seed.py`, `dropin.py`, `creation.py`) and `edo-infra` (`create_project_from_doi.py`, `create_project_from_datapackage.py`, `reset_projects.py`).
  - REST baseline in [[PIGEON-001-headless-rest-backend]].

## Scope
1. **Reusable step-panel scaffold** showing state + reason + artefact paths + evidence + action (per [[Steward-Workflow-and-Pigeon]] §3 "what realising a step means"), driven by the model from [[PIGEON-006-steward-workflow-model]] and the same use cases over desktop and REST.
2. **Step 02 · DMP creation (Project Capture):** list RDMO projects; create/seed via authoritative tooling (`rdmo-steward` seed/drop-in/creation, `edo-infra` creation commands) as capability adapter; link to the embedded Questionary Wizard when socket-ux is present ([[PIGEON-009-embedded-questionary-wizard]]).
3. **Step 09 · RO-Crate generation:** run the current crate generation and record the divergence from the EDO transformation route as a labelled gap/evidence (tracked by [[FEAT-004-pigeon-madmp-edo]]); no parity claim.
4. **Step 10 · NovaCrate editing:** configurable NovaCrate URL ([[PIGEON-002-config-credentials-hygiene]]), WebView; interim JSON editing + `LOAD_CRATE` push as today. Edits returned over NovaCrate's iFrame interface stays Phase 4 (decision 8).
5. **Step 11 · Publication to OEP:** validate and publish (`PublishProjectUseCase`); replace the `extractUrl` placeholder with real publication URL parsing; credentials from environment; show `PublicationResult` as evidence.
6. **Evidence recording.** Each step's outcome is written as evidence and reflected in the journey note rendered per [[PIGEON-006-steward-workflow-model]].
7. **Tests.** View-model/use-case tests for each step panel; no JavaFX-dependent tests required where avoidable.

## Done Means…
- Step panels for 02, 09, 10 and 11 show state + reason + artefact paths + evidence and invoke their actions through ports/authoritative tooling.
- A low-level journey can be completed end to end in Pigeon and recorded in the journey note.
- Publication returns a real published URL; divergence of step 09 from the EDO route is visible, not hidden.
- Tests green; docs updated.

## Notes / Decisions
- **Decision (2026-12-19):** facade first — capability contexts expose ports or invoke authoritative CLIs; Pigeon never duplicates domain logic ([[Pigeon Context Map]] §9 decision 5).
- **Decision (2026-12-19):** NovaCrate integration is an embedded WebView; edits return over the iFrame interface (Phase 4, [[Pigeon Context Map]] §9 decision 8).
- **Decision (2026-12-19):** Questionary Wizard lives on socket-ux and is embedded when present ([[Pigeon Context Map]] §9 decisions 7, 10).
- **Decision (2026-12-19):** Journey note shape per [[Pigeon Context Map]] §9 decision 12.
- Dependencies: [[PIGEON-002-config-credentials-hygiene]], [[PIGEON-005-exporter-questionary-admin]], [[PIGEON-006-steward-workflow-model]].

## Traceability
- [[Pigeon Context Map]] §2 (Steward Workflow; contexts 4–6), §5 (steps 02, 09, 10, 11), §7 Phase 3, §9 decisions 5, 7, 8, 10, 12 · [[Pigeon DDD]] §1.2, §1.4, §2 · [[Steward-Workflow-and-Pigeon]] §2–§4.
- EDO cards: [[FEAT-004-pigeon-madmp-edo]] · [[FEAT-005-novacrate-editing]] · [[FEAT-007-oep-publishing]] · [[CF2-006-RO-Crate]] · [[CF3-002-NovaCrate]] · [[CF4-001-OEP-publication]] · [[REF-002-ACL-check]].
- Related cards: [[PIGEON-001-headless-rest-backend]], [[PIGEON-006-steward-workflow-model]], [[PIGEON-008-steward-workflow-dryrun-model-steps]], [[PIGEON-009-embedded-questionary-wizard]].
- Code: `infrastructure/pigeon/src/main/java/edu/kit/iai/**` (`application`, `domain`, `infrastructure`, `presentation`).
