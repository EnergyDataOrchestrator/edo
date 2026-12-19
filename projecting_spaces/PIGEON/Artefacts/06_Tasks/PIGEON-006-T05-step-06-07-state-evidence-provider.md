---
id: "PIGEON-006-T05 — Step 06/07 state and evidence provider"
type: task
priority: high
assignee: "@me"
status: done
story: "[[PIGEON-006-steward-workflow-model]]"
feature: "[[FEAT-015-transformation-registry]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/006
  - workflow
  - transformation
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete the mid-way
> transformation slice towards [[PIGEON-006-steward-workflow-model]].

# [[PIGEON-006-T05-step-06-07-state-evidence-provider]] — Step 06/07 state and evidence provider

## Business Context
> **As a** data steward
> **I want** Pigeon to derive the Steward Workflow state of steps **06 · Transformations**
> and **07 · LinkML map** from the authoritative registry, provenance and verification
> evidence, always with a reason
> **So that** these two steps show real, derived state in the workflow without hand-set
> flags, without Pigeon recomputing transformation semantics, and as a reusable base for
> the full [[PIGEON-006-steward-workflow-model]] and the [[PIGEON-008-steward-workflow-dryrun-model-steps]]
> panels.

## Current state (verified 2026-12-19, code)
- No Steward Workflow code exists in Pigeon; steps 01–12 and the reporting legend are
  specified in [[Steward-Workflow-and-Pigeon]] §2 (step 06 · Transformations, step 07 ·
  LinkML map) and [[Pigeon Context Map]] §5.
- Reporting legend ([[PIGEON-006-steward-workflow-model]] scope 1): `✓` done, `▲` partial,
  `✗` not realised, `○` pending, `☐` planned/open — always **with a reason**.
- Facts sources produced by sibling tasks: T01 registry presence/kind/errors and scanned
  roots; T02 mapping-step provenance (untagged steps flagged) and missing folders; T03
  verification verdicts (`passed` | `failed` | `unavailable`) and codegen drift.
- Transformation tree reality 2026-12-19 ([[Transformations-and-Pigeon]] §1.1): linkml-map
  folders `madmp__to__regimo`, `sms__to__regimo`, `doi__to__regimo`, `ror__to__regimo`,
  `pidinst__to__regimo`; java-class `orcid__to__regimo`; scaffolds without a discovered
  descriptor `pigeon__to__rdmo`, `pigeon__to__madmp`, `rdmo__to__madmp` (must show as
  absent, never verified).
- **Open:** gate verification source ([[Steward-Workflow-and-Pigeon]] §6) — the provider
  exposes facts and does not invent a gate decision.

## Scope
1. **Minimal Steward Workflow domain types** in the Steward Workflow bounded context
   ([[Pigeon Context Map]] §2 context 1; proposed package `edu.kit.iai.workflow`) —
   the subset needed for steps 06/07, which [[PIGEON-006-steward-workflow-model]] extends
   and reuses (no duplicate types):
   - `WorkflowStep` (step id 06 / 07 + title).
   - `StepState`: the legend status (`✓` done, `▲` partial, `✗` not realised, `○` pending,
     `☐` planned/open) **plus** an explicit `reason`.
   - `ArtefactRef` (known repository/vault path or identifier).
   - `Evidence` (verdict/result/source).
   - `Gate` (subset; exposes facts only — no gate decision invented here).
2. **Provider** `TransformationStepStateProvider` (a step-state provider for steps 06 and
   07) that derives state **only** from the facts of T01/T02/T03:
   - registry spec presence/kind/errors (T01),
   - untagged mapping steps and missing/legacy maps (T02),
   - verification verdicts and codegen drift (T03).
   - No hand-set state flags. Unknown or unavailable EDO parts yield an explicit reason,
     never a guessed state. Pigeon never recomputes transformation semantics.
3. **Proposed derivation** (to finalise with the user where the workflow is open, see
   [[Transformations-and-Pigeon]] §5):
   - **Step 06 · Transformations:** `✓` when the registered transformations relevant to
     the journey chain are present and their verification verdicts pass; `▲` when specs
     exist but some verification or chain transformations are missing/failing (reason
     names them); `✗` when no transformation artefact/way exists; `○` / `☐` when the
     evidence source is unavailable or planned.
   - **Step 07 · LinkML map:** `✓` when the declarative maps and their verify evidence are
     present and green; `▲` when some map specs are absent or legacy-only/unverified;
     `✗` when no declarative map exists; reason names the missing/failing maps.
   - Supporting demo/parity verdicts are evidence, not a substitute for verification.
4. **No REST endpoint in this card** — PIGEON-006 owns `/api/v1/journeys`; PIGEON-008
   panels consume this provider. SHACL/dry-run verdicts remain PIGEON-008's dry-run/verify
   panel scope.
5. **Tests (fixtures):** all verified → `✓`; missing/legacy maps or a failed verify → `▲`
   or `✗` with a reason naming them; tooling/evidence source unavailable → explicit
   state with reason (never guessed); untagged mapping steps surfaced; scaffolds without
   a descriptor shown as absent, not verified.

## Acceptance Criteria
- [x] `StepState`, `ArtefactRef`, `Evidence` and `Gate` (subset) exist as minimal Steward
      Workflow domain types in the workflow bounded context, ready for
      [[PIGEON-006-steward-workflow-model]] to extend without duplication.
- [x] `TransformationStepStateProvider` derives steps 06 and 07 from T01/T02/T03 facts
      only; each derived state carries an explicit reason (what is present, what is
      missing).
- [x] No hand-set state flags and no recomputed transformation semantics; unknown or
      unavailable EDO parts yield an explicit state + reason, never a guess.
- [x] A missing/legacy map or a failed verification yields `▲`/`✗` with a reason naming
      the offending map; untagged mapping steps are surfaced.
- [x] The provider exposes facts, not gate decisions (gate verification source stays
      open per [[Steward-Workflow-and-Pigeon]] §6).
- [x] No new REST endpoint here (PIGEON-006 owns `/api/v1/journeys`; PIGEON-008 consumes
      the provider). Tests green.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-006-steward-workflow-model]]
- **Feature / branch:** [[FEAT-015-transformation-registry]] (`feat/pigeon-transformations`)
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)
- **Slice plan:** [[Transformations-and-Pigeon]]

## Technical Context & Resources
- **Depends on:** [[PIGEON-006-T01-transformation-registry-facade]] (registry facts);
  consumes [[PIGEON-006-T02-transformation-detail-provenance]] (provenance/untagged) and
  [[PIGEON-006-T03-transformation-verification-evidence]] (verdicts) when present.
- **Files / repos affected:** `infrastructure/pigeon/src/main/java/edu/kit/iai/workflow/StepState.java`,
  `WorkflowStep.java`, `ArtefactRef.java`, `Evidence.java`, `Gate.java`,
  `…/application/usecases/` (or a provider package),
  `…/infrastructure/transformations/TransformationStepStateProvider.java`.
- **References:** [[Steward-Workflow-and-Pigeon]] §2, §5, §6; [[Pigeon Context Map]] §2
  (context 1), §5 (steps 06/07), §7 Phase 3, §9 decision 4;
  `projecting_spaces/EDO/Artefacts/07_Fragments/06` and `07`; [[Transformations-and-Pigeon]]
  §5; [[PIGEON-006-steward-workflow-model]]; [[PIGEON-008-steward-workflow-dryrun-model-steps]].

## Activity Log / Notes
- *2026-12-19:* Created as part of the mid-way transformation management slice towards
  [[PIGEON-006-steward-workflow-model]] ([[Transformations-and-Pigeon]]).
- *2026-12-19:* Implemented in `infrastructure/pigeon`: `edu.kit.iai.workflow`
  (`WorkflowStep`, `StepState`, `ArtefactRef`, `Evidence`, `Gate`) and
  `infrastructure.transformations.TransformationStepFacts` / `TransformationStepReport` /
  `TransformationStepStateProvider`. Derives steps 06 · Transformations and 07 · LinkML map
  from fetched facts only (no gate decisions), with explicit reasons (missing
  verification, mapping detail unavailable, untagged steps); covered by unit/wiring tests.
- *2026-12-19:* Closed as **done**: full Pigeon suite green (`mvn -o -q test`: 527 tests,
  0 failures, 0 errors) including `TransformationStepStateProviderTest` and the wiring
  test; no REST endpoint added, per scope; acceptance criteria verified and checked.
