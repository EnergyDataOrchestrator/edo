---
id: "PIGEON-006 — Steward Workflow model: step catalogue, journeys, gates and evidence (Phase 3)"
type: task
priority: high
assignee: "@me"
status: in-progress
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - workflow
  - domain-model
  - phase-3
---

> **Trigger:** user directive 2026-12-19 — Pigeon lets the data steward realise the feasibility workflow 01–12; [[Pigeon Context Map]] §7 Phase 3; [[Steward-Workflow-and-Pigeon]]; journey record shape closed by [[Pigeon Context Map]] §9 decision 12. Pigeon's Steward Workflow context has no code yet.

# [[PIGEON-006-steward-workflow-model]] — Steward Workflow model (Phase 3)

## Business Context
> **As a** data steward and Pigeon maintainer
> **I want** a domain model of the feasibility workflow — steps, journeys, gates, artefacts and evidence
> **So that** step state is derived from real artefacts and evidence with a visible reason, and the workflow can run for both low-level and high-level journeys without hidden state.

## Current state (verified 2026-12-19)
- No Steward Workflow code in Pigeon.
- Specification: fragments 01–12 under `projecting_spaces/EDO/Artefacts/07_Fragments/` (`01_Definition_low_level_Beispiel` … `12_High_Level_Wiederholung`), `00_Index`, and the mapping in [[Steward-Workflow-and-Pigeon]] §2 (steps 01–11 low-level, 12 repeats 01–11 as high-level journey).
- Existing Pigeon behaviour: `MainController` implements an implicit path select → load → edit → publish; no step state, gates, evidence or journeys.
- Journey record shape closed: one note `YYYY-MM-DD_HHMM_Journey-<LL|HL>-<slug>.md` under `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` ([[Pigeon Context Map]] §9 decision 12); concrete writer spec and golden example in [[Journey-Note-Shape]].
- Optional Robot runbook tranches that can supply step evidence are defined in [[Robot-Runbooks-and-Pigeon]].
- Capability ports are delivered by [[PIGEON-003-runtime-control-facade]], [[PIGEON-004-edo-status-socket-observability]], [[PIGEON-005-exporter-questionary-admin]] and the existing Project Capture / RO-Crate Curation / Publication use cases.

## Scope
1. **Domain model (new bounded context Steward Workflow).**
   - `WorkflowStep` catalogue derived from fragments 01–11 plus step 12 (high-level repeat).
   - `Journey` (`level` LL/HL, project reference, linked journeys) and journey lifecycle.
   - `StepState` aligned with the reporting legend (`✓` done, `▲` partial, `✗` not realised, `○` pending, `☐` planned/open) **with a reason** (what is present, what is missing).
   - `ArtefactRef` (known repository/vault path or identifier), `Evidence` (verdict/result/source), `Gate`.
2. **State derivation.** Each step declares a provider that derives its state from artefacts and evidence (file/schema path present, transformation key/verify verdict read from EDO or `rdmo-steward`/`fuseki-proto`, crate path, publication result). No hand-set state flags. Unknown EDO parts yield a state with an explicit reason; Pigeon never recomputes transformation semantics.
3. **Journey record rendering.** Render/update a journey note in the decided shape (decision 12, exact writer spec in [[Journey-Note-Shape]]) for `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` — header, metadata lines, overview table, eleven step sections, gates table, plain paths (no wikilinks, no HTML, no mermaid), monochrome symbols. The note is a record; Pigeon state is never read back from the note.
4. **Application services and REST.** Journey/step queries and actions through use cases; endpoints `/api/v1/journeys` and `/api/v1/journeys/{id}` following [[Pigeon Context Map]] §9 decision 13.
5. **Tests.** Step-state derivation with fixtures per step, gate logic, journey note rendering against the golden fixture from [[Journey-Note-Shape]] §4, REST contract tests.
6. **Open workflow inputs to confirm with the user before closing dependent steps:** entry step (01 vs 02), high-level artefacts, gate verification source, questionary variant per journey, authoring vs viewing for steps 03–05 ([[Steward-Workflow-and-Pigeon]] §6).

## Done Means…
- Steward Workflow domain model with steps, journeys, gates, evidence and reasoned step states exists in code and is tested.
- Step state is derived from artefacts/evidence; no hidden state machine; no transformation semantics duplicated.
- The journey note renders in the decision-12 shape ([[Journey-Note-Shape]]) and can be written to `00_reporting/`.
- Use cases and REST endpoints work; unknown/absent EDO yields explicit reasons.
- Open workflow details that block steps are either confirmed with the user or kept explicitly open.

## Notes / Decisions
- **Decision (2026-12-19):** Journey location `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/` ([[Pigeon Context Map]] §9 decision 6).
- **Decision (2026-12-19):** Journey note shape `YYYY-MM-DD_HHMM_Journey-<LL|HL>-<slug>.md` ([[Pigeon Context Map]] §9 decision 12), written out in [[Journey-Note-Shape]].
- **Decision (2026-12-19):** Robot Framework is an optional acceptance/runbook layer, never the workflow state machine; first server-independent runbooks R1–R3 ([[Robot-Runbooks-and-Pigeon]]).
- **Decision (2026-12-19):** Pigeon is an out-of-band operator, independent of any other EDO part; evidence is read, not recomputed ([[Pigeon Context Map]] §9 decision 4).
- The workflow step catalogue is derived from the fragments; it must not diverge from `07_Fragments/01`–`12`.
- **Mid-way transformation slice (2026-12-19):** the transformation-management capability and the step 06/07 state provider are decomposed by task cards [[PIGEON-006-T01-transformation-registry-facade]], [[PIGEON-006-T02-transformation-detail-provenance]], [[PIGEON-006-T03-transformation-verification-evidence]], [[PIGEON-006-T04-three-transformation-ways-demo]], [[PIGEON-006-T05-step-06-07-state-evidence-provider]] and [[PIGEON-006-T06-transformation-desktop-cockpit]]; plan and rationale in [[Transformations-and-Pigeon]]. T05's domain types are a minimal subset this card extends (no duplicate types).

## Progress (2026-12-19)
- **Mid-way transformation slice delivered** in `infrastructure/pigeon` working tree (uncommitted on top of `71a4f6f`; 527 tests green, `BUILD SUCCESS`): transformation registry facade, detail/provenance, delegated verification + codegen drift, three-ways demo, and `TransformationStepStateProvider` deriving steps 06/07 — tasks [[PIGEON-006-T01-transformation-registry-facade]] … [[PIGEON-006-T06-transformation-desktop-cockpit]] all `done`. Domain types `WorkflowStep`, `StepState`, `ArtefactRef`, `Evidence`, `Gate` exist as the minimal subset this card extends (no duplicate types). REST `/api/v1/transformations*` and the desktop cockpit panel (list/detail/verify/ways-demo) are in place.
- **Still target (remaining scope):** full `WorkflowStep` catalogue 01–12, `Journey` (LL/HL), gates, Journey-note rendering per [[Journey-Note-Shape]], `/api/v1/journeys` endpoints, and the open workflow inputs (entry step, high-level artefacts, gate verification source, questionary variant per journey, authoring vs viewing for steps 03–05). Panels for the remaining steps stay with [[PIGEON-007-steward-workflow-first-slice]] and [[PIGEON-008-steward-workflow-dryrun-model-steps]].
- Code references: `edu.kit.iai.workflow` (workflow types + `TransformationStepStateProvider`), `edu.kit.iai.application.{ports,usecases}` (transformation ports and use cases), `edu.kit.iai.infrastructure.transformations`, `edu.kit.iai.presentation` (`TransformationAdmin*`) and `edu.kit.iai.presentation.rest`; see [[Transformations-and-Pigeon]] §3.

## Traceability
- [[Pigeon Context Map]] §2 (context 1 Steward Workflow), §4 (glossary: Steward, Journey, Step, Artefact, Gate, Evidence), §5 (workflow ownership), §7 Phase 3, §9 decisions 4, 6, 12 · [[Pigeon DDD]] §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §1–§3, §6.
- Fragments: `projecting_spaces/EDO/Artefacts/07_Fragments/01`–`12`, `00_Index`.
- Design notes: [[Journey-Note-Shape]] · [[Robot-Runbooks-and-Pigeon]] · [[Transformations-and-Pigeon]].
- Transformation slice tasks: [[PIGEON-006-T01-transformation-registry-facade]], [[PIGEON-006-T02-transformation-detail-provenance]], [[PIGEON-006-T03-transformation-verification-evidence]], [[PIGEON-006-T04-three-transformation-ways-demo]], [[PIGEON-006-T05-step-06-07-state-evidence-provider]], [[PIGEON-006-T06-transformation-desktop-cockpit]].
- Related cards: [[PIGEON-001-headless-rest-backend]], [[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-008-steward-workflow-dryrun-model-steps]], [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
- Existing EDO cards: [[FEAT-004-pigeon-madmp-edo]] · [[CF2-006-RO-Crate]] · [[CF2-012-transformation-registry]].
