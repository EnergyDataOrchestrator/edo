---
id: "PIGEON-010-T06 — Round-trip crate desktop UI: crate browser, evidence pane, verify and emit off the FX thread"
type: task
priority: medium
assignee: "@me"
status: done
story: "[[PIGEON-010-round-trip-ro-crate]]"
feature: "[[FEAT-018-roundtrip-ro-crate]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/010
  - roundtrip
  - ro-crate
  - desktop
  - javafx
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-010-round-trip-ro-crate]]. Runs in parallel with T02–T05 after T01; write scope is the desktop panel model/view/dialog, FXML/CSS and its tests only.

# [[PIGEON-010-T06-roundtrip-crate-desktop-ui]] — Round-trip crate desktop UI

## Business Context
> **As a** data steward sitting at Pigeon's desktop UI
> **I want** a crate browser showing all round-trip crates with their verdict status, an evidence/provenance pane and guided Verify / Emit actions that never freeze the UI or require EDO parts to be present
> **So that** I can consume crates, inspect their recorded verification results and re-run a round trip without touching files or the REST API.

## Current state (verified 2026-12-19, code)
- Transformation desktop cockpit delivered by PIGEON-006-T06: `presentation/TransformationAdminPanelModel`, `TransformationAdminView`, `TransformationAdminDialog`, `TransformationBackgroundRunner`; toolbar **Transformations** entry in `MainController`/`PigeonApplication`/FXML; actions run off the JavaFX Application Thread; same use cases as REST (no HTTP call from desktop).
- Existing panels follow the exporter-admin trio (`ExporterAdminPanelModel/View/Dialog`). Buttons use the uniform `PigeonButtons` helper from the previous UI polish; icons via `LucideIconLoader`; no transformation crate UI yet.
- T01 defines round-trip domain types/use cases (`ListRoundTripCratesUseCase`, `GetRoundTripCrateDetailUseCase`, `EmitRoundTripCrateUseCase`, `VerifyRoundTripCrateUseCase`) and typed exceptions. T03/T04 adapters will implement the ports; T02 emits crates; desktop depends only on use cases so it can be developed with fakes.
- Desktop contract: no JavaFX Application Thread blocking for emit/verify (they invoke Python/Maven); missing tooling shows an explicit degraded state with reason; Pigeon starts independently of EDO.

## Scope
1. **Panel model** (e.g. `RoundTripCratePanelModel` under `presentation/`):
   - load catalogue via `ListRoundTripCratesUseCase`; expose summaries including broken/non-round-trip states with loud `problem`/reason; unavailable catalogue shows reason and keeps UI usable;
   - select crate → load detail via `GetRoundTripCrateDetailUseCase`; expose recipe metadata (transformation key, created time, engines, params, tool versions, command, manifest, evidence/check list, documented verdict/last verification);
   - actions: `verify()` → `VerifyRoundTripCrateUseCase`; `emit(request)` → `EmitRoundTripCrateUseCase` (key, fixture selection, way selection incl. unavailable `bespoke` shown with reason, optional class derivation); refresh catalogue after emit/verify;
   - in-progress/failure states visible; loud errors with kind/message; preserve selected crate where sensible.
2. **View / dialog** (e.g. `RoundTripCrateView`, `RoundTripCrateDialog` or a tab in the transformation cockpit — choose minimal duplication and follow existing FXML/CSS style):
   - crate list with state badge/verdict and loud error markers; detail/evidence pane (recorded checks, diff entries/paths, hashes/manifest presence, engines/params/tool versions/command); action buttons **Verify** and **Emit round trip** (+ refresh); fixture chooser reusing existing `FixtureChoice` patterns; way selector with unavailable reasons displayed; uniform button sizing via `PigeonButtons`.
   - non-round-trip crates shown clearly as not applicable with reason; broken crates remain visible with loud error; evidence pane shows recorded verification results and diff reports (paths + structured entries) rather than hiding them.
3. **Threading:** every long-running call (list/detail if heavy, verify, emit) runs off the JavaFX Application Thread using `TransformationBackgroundRunner` or an equivalent existing background pattern; UI stays responsive; results applied on FX thread; cancellation/timeout failure shown loudly.
4. **Wiring:** add toolbar/menu entry (or transformation dialog action) in `MainController` / `PigeonApplication` / FXML; keep existing `fx:id`/wire strings expected by `TransformationDesktopWiringTest` intact; add scene/FXML only as needed.
5. **Tests:**
   - `RoundTripCratePanelModelTest` covering catalogue states (available/unavailable, broken, non-round-trip), detail loading, verify verdicts incl. `NOT_REPRODUCIBLE`, emit success/failure, in-progress flags, error mapping — using fake ports/use cases, no real Python/Maven.
   - View/dialog tests where existing patterns allow (e.g. `...ViewTest` with JavaFX toolkit as existing tests do) and wiring test for the new entry; keep existing wiring/desktop tests green.
   - Ensure no test requires real EDO checkout/Maven.

## Acceptance Criteria
- [x] Crate browser lists all crates with verdict/problem states (including broken and non-round-trip), shows detail/evidence/provenance, and offers Verify and Emit actions with explicit unavailable/missing-tooling states.
- [x] Emit/verify run off the JavaFX Application Thread via the existing background-runner pattern; in-progress/failure states visible; UI never freezes.
- [x] Desktop uses the same use cases as REST (no HTTP call to its own REST API); no transformation semantics re-implemented in Java.
- [x] Toolbar/dialog entry wired without breaking existing FXML `fx:id`/wiring; `bespoke` shown unavailable with reason.
- [x] Panel model/view tests added; full Pigeon suite green (no network/Maven requirement in tests).
- [x] Parallel contract maintained: no edits to T01 types/ports/shared primitives beyond additive helpers agreed with T01 owner; no edits to emitter/verifier/catalogue/REST files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-010-round-trip-ro-crate]]
- **Feature / branch:** [[FEAT-018-roundtrip-ro-crate]]
- **Depends on:** [[PIGEON-010-T01-roundtrip-crate-contract-foundation]]; integration with real adapters from T02–T04 and REST from T05 validated in [[PIGEON-010-T07-roundtrip-crate-docs-degradation-e2e]].
- **Feeds:** T07 docs/e2e, T08 auto-emission desktop action.

## Technical Context & Resources
- **Write scope:** new desktop files under `presentation/` (model/view/dialog) + FXML/CSS additions, additive `MainController`/`PigeonApplication` wiring, desktop tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/presentation/`.
- **References:** `TransformationAdminPanelModel/View/Dialog`, `TransformationBackgroundRunner`, `TransformationDesktopWiringTest`, `ExporterAdminPanelModel/View/Dialog`, `PigeonButtons`, `LucideIconLoader`, `FixtureChoice`, `infrastructure/pigeon/README.md` desktop sections.
- **Validation partner:** T05 REST agent confirms shared use cases; T04 catalogue agent confirms summary/detail payload states; T03 verifier agent confirms verdict/diff fields displayed.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-010-round-trip-ro-crate]].
- *2026-12-19:* Implemented T06.
  - New `presentation/RoundTripCrateView`: pure text renderers for catalogue, detail/provenance, verification, emit result and transformation ways; null inputs render explicit placeholders; broken and non-round-trip crates show their problem/verdictReason instead of being hidden.
  - New `presentation/RoundTripCratePanelModel`: headless view model over the same round-trip use cases as REST plus `ListTransformationsUseCase`/`ListTransformationWaysUseCase` for emit key/fixture/way selection; in-progress state via `busy`/`activityText` exposed through `getStatusText()`; loud `SimpleClassName: message` errors; catalogue refreshed after verify/emit with refresh failures reported separately; selection cleared only when an available catalogue no longer contains the selected crate; fixture choices mirrored from `TransformationAdminPanelModel` within the T06 write scope.
  - New `presentation/RoundTripCrateDialog`: JavaFX dialog with **Crates** and **Emit round trip** tabs, actions run off the FX thread via `TransformationBackgroundRunner` on a `pigeon-roundtrip-crates` daemon executor, uniform button sizes and Lucide icons via `PigeonButtons`.
  - Additive wiring: `main_view_pigeon.fxml` button `btnRoundTripCrates` (`Round-trips`), `MainController.onShowRoundTripCrates` + `setRoundTripCrateUseCases`/getters, `PigeonApplication` bean extraction; existing FXML `fx:id`/text strings preserved.
  - Tests: `RoundTripCratePanelModelTest` (40), `RoundTripCrateViewTest` (14), `RoundTripCrateDesktopWiringTest` (3); no JavaFX toolkit, no Python/Maven/network.
  - Validation: `mvn -o -q test` -> 876 tests, 0 failures, 0 errors, 0 skipped (was 807).
  - Decisions: shared use cases with REST (no HTTP from desktop); no changes to T01–T05 files; domain emit results with verdict `failed`/`unavailable` are stored as normal results (not `errorText`), only thrown port exceptions become loud errors.
