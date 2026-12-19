---
id: "PIGEON-006-T06 — Transformation desktop cockpit, docs and end-to-end"
type: task
priority: medium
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
  - transformation
  - desktop
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete the mid-way
> transformation slice towards [[PIGEON-006-steward-workflow-model]].

# [[PIGEON-006-T06-transformation-desktop-cockpit]] — Transformation desktop cockpit, docs and end-to-end

## Business Context
> **As a** data steward sitting at Pigeon's desktop UI
> **I want** a transformation cockpit that lists transformations, shows their detail and
> provenance, runs verification, shows the three ways and runs a fixture demo — using the
> same use cases as the REST API
> **So that** transformation management and demonstration are operable visually in Pigeon
> without touching files by hand, and long-running checks never freeze the UI.

## Current state (verified 2026-12-19, code)
- **Desktop precedent:** `presentation/ExporterAdminPanelModel.java`,
  `ExporterAdminView.java`, `ExporterAdminDialog.java` (toolbar **Exporters** button in
  `MainController.onShowExporterAdmin`) — a panel model delegating to the same use cases as
  `ExporterApiController`. No transformation surface in the desktop UI yet.
- **Use cases / REST delivered by T01–T05:** registry list, detail/provenance, verification,
  ways and demo, plus the `TransformationStepStateProvider` for steps 06/07.
- **Tooling constraints:** verification and demo invoke authoritative Python/Maven tooling
  (bounded timeouts; a `java-class` demo triggers the Maven build on demand); these must
  not run on the JavaFX Application Thread.
- Pigeon remains an out-of-band operator: desktop uses the use cases directly (no HTTP
  call back into its own REST API), degrades explicitly when tooling is unavailable, and
  still starts without any EDO part.

## Scope
1. **Panel model / view / dialog** mirroring the exporter-admin trio
   (`TransformationAdminPanelModel` / `TransformationAdminView` / `TransformationAdminDialog`
   or names aligned to the transformation domain):
   - **List:** every discovered transformation with its kind badge (`linkml-map` /
     `java-class`) and loud spec errors (`path` + `reason`).
   - **Detail / provenance:** schema outlines, mapping steps + pattern provenance (untagged
     steps flagged), and for `java-class` the descriptor/plan/template/java/build
     provenance.
   - **Verify:** explicit action that runs the authoritative verification and shows verdict
     + per-check evidence (command, exit code, duration, evidence path, excerpt).
   - **Ways + demo:** show the three ways for a key and run one explicit fixture through the
     authoritative runner, showing output, duration and loud error.
   - **Steps 06/07 state:** show the derived `StepState` + reason (and gate facts) from
     `TransformationStepStateProvider`.
2. **Threading:** long-running verify and demo actions run off the JavaFX Application
   Thread (following the existing Pigeon background-task pattern); in-progress and failure
   states are visibly indicated; the UI stays responsive.
3. **Same use cases as REST** — no HTTP call from desktop; controllers and desktop share
   the use cases (decision 13 baseline).
4. **Degradation:** missing Python/venv/Maven/tree is shown as an explicit unavailable
   state with its reason; Pigeon still starts and other panels keep working.
5. **Docs:** update `infrastructure/pigeon/README.md` — the `PIGEON_TRANSFORMATIONS_*`
   config variables, the new REST endpoints, the bridge scripts, degradation behaviour, and
   the verify commands/timeouts (including that a `java-class` verify/demo triggers Maven
   on demand).
6. **End-to-end tests** (adapter/use-case flow with a stubbed runner for verify/demo) and
   keep the existing suite green.

## Acceptance Criteria
- [x] A desktop transformation panel/dialog lists transformations with kind badges and
      loud errors, opens detail/provenance, triggers verify with verdict + evidence, shows
      the ways and runs a fixture demo, and shows the derived step 06/07 state + reason.
- [x] The panel uses the same use cases as the REST API (no HTTP from desktop).
- [x] Verify and demo run off the JavaFX Application Thread; in-progress and failure states
      are visible; the UI never freezes.
- [x] Missing tooling shows an explicit degraded state with its reason; Pigeon still
      starts.
- [x] `infrastructure/pigeon/README.md` documents the `PIGEON_TRANSFORMATIONS_*` variables,
      endpoints, bridge scripts, degradation and verify commands/timeouts.
- [x] End-to-end tests added; the existing test suite is green.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-006-steward-workflow-model]]
- **Feature / branch:** [[FEAT-015-transformation-registry]] (`feat/pigeon-transformations`)
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)
- **Slice plan:** [[Transformations-and-Pigeon]]

## Technical Context & Resources
- **Depends on:** T01–T05 ([[PIGEON-006-T01-transformation-registry-facade]],
  [[PIGEON-006-T02-transformation-detail-provenance]],
  [[PIGEON-006-T03-transformation-verification-evidence]],
  [[PIGEON-006-T04-three-transformation-ways-demo]],
  [[PIGEON-006-T05-step-06-07-state-evidence-provider]]).
- **Files / repos affected:** `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/TransformationAdminPanelModel.java`,
  `TransformationAdminView.java`, `TransformationAdminDialog.java`, `MainController.java`,
  `infrastructure/pigeon/README.md`, desktop/e2e tests under `src/test/java/edu/kit/iai/`.
- **References:** `presentation/ExporterAdminPanelModel.java`, `ExporterAdminView.java`,
  `ExporterAdminDialog.java`; `src/test/java/edu/kit/iai/presentation/ExporterAdminPanelModelTest.java`,
  `ExporterAdminViewTest.java`; `MainController.onShowExporterAdmin`;
  [[Transformations-and-Pigeon]] §3, §4; [[Pigeon Context Map]] §9 decision 13.

## Activity Log / Notes
- *2026-12-19:* Created as part of the mid-way transformation management slice towards
  [[PIGEON-006-steward-workflow-model]] ([[Transformations-and-Pigeon]]).
- *2026-12-19:* Implemented in `infrastructure/pigeon`: `TransformationAdminPanelModel`,
  `TransformationAdminView`, `TransformationAdminDialog`, `TransformationBackgroundRunner`,
  toolbar **Transformations** button (`MainController` / `PigeonApplication` /
  `main_view_pigeon.fxml`). Shares the REST use cases; actions run off the JavaFX
  Application Thread; step 06/07 report auto-fetches missing linkml-map details and adds
  demo verdicts as supporting evidence. Docs (`README.md`, `.env.example`,
  `docs/openapi.yaml`) updated; full suite passes (527 tests, 0 failures).
- *2026-12-19:* Closed as **done**: full Pigeon suite green (`mvn -o -q test`: 527 tests,
  0 failures, 0 errors) including `TransformationAdminPanelModelTest` (29),
  `TransformationAdminViewTest` (18), `TransformationBackgroundRunnerTest` (6) and
  `TransformationDesktopWiringTest` (3). `MainController` finalised with clean `mvn -o -q
  -DskipTests compile` and editor diagnostics; acceptance criteria verified and checked.
