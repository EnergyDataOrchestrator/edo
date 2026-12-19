---
id: "PIGEON-011-T07 — EDO Bridge desktop UI: overview anchor, communication model, impulses view and trigger controls off the FX thread"
type: task
priority: medium
assignee: "@me"
status: backlog
story: "[[PIGEON-011-edo-bridge]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2 — EDO Runtime Control follow-up)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/011
  - edo-bridge
  - edo-overview
  - graphml
  - desktop
  - javafx
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. Runs in parallel with T02–T06 after T01; write scope is the desktop panel model/view/dialog, FXML/toolbar wiring and its tests only.

# [[PIGEON-011-T07-edo-bridge-desktop-ui]] — EDO Bridge desktop UI

## Business Context
> **As a** data steward sitting at Pigeon's desktop UI
> **I want** a screen titled **EDO Bridge** anchored on the EDO overview diagram (`edo-overview_v071.graphml`) that shows the overview anchor, communication model and regimo-core impulses, and lets me trigger the RDMO getter and Fuseki actions with clear outcomes and confirmation for destructive operations
> **So that** I can understand and operate the EDO bridge from one place without touching CLI/Docker/Compose, while Pigeon stays an out-of-band operator.

## Current state (verified 2026-12-19, code)
- Desktop patterns: `MainController` (`onShowEdoStatus()`, toolbar button `btnEdoStatus`), `EdoStatusView` (read-only text dialog), exporter-admin trio (`ExporterAdminPanelModel/View/Dialog`), `TransformationAdminPanelModel/View/Dialog`, `TransformationBackgroundRunner` (off-FX execution), `PigeonButtons` (uniform button sizing), `LucideIconLoader` over `resources/icons/lucide/`, FXML `main_view_pigeon.fxml`.
- T01 defines `GetEdoBridgeOverviewUseCase`, `TriggerRdmoGetterUseCase`, `TriggerFusekiUseCase`, domain types (`EdoBridgeOverview`, `EdoOverviewGraph`, `EdoOverviewNode`, `EdoOverviewEdge`, `RegimoCoreImpulse`, `RdmoGetterResult`, `FusekiOperation`, `FusekiTriggerRequest`, `FusekiTriggerResult`) and typed exceptions. T02–T05 adapters implement the ports; desktop depends only on the use cases so it can be developed with fakes.
- **Anchor (user directive 2026-12-19):** the **EDO Bridge** screen is anchored on `core/docs/edo-overview/edo-overview_v071.graphml` (yEd GraphML: 4 top-level groups `edo`, `RDMO`, `Platform`, `Publication Object`, 57 nodes incl. 14 groups, 60 edges; node keys `category`/`notes`/`url`/`description`; edge keys `relation`/`url`/`description`). T02 parses it read-only into `EdoBridgeOverview.overviewGraph`; desktop renders it from the use case, never reads the file itself and never edits it.
- Desktop contract: no JavaFX Application Thread blocking for bridge calls; missing tooling shows explicit degraded state with reason; Pigeon starts independently of EDO. REST and desktop share the same use cases (no HTTP call from desktop, decision 13).
- Screen name directive: title exactly **EDO Bridge**.

## Scope
1. **Panel model** (e.g. `EdoBridgePanelModel` under `presentation/`):
   - `loadOverview()` via `GetEdoBridgeOverviewUseCase`: expose the overview anchor (`EdoOverviewGraph`: nested groups, nodes by category with notes/description, `relation` edges, explicit unavailable + reason), communication model (sockets/topics with schema ids/publications/subscriptions, explicit unavailable + reason), impulses list (role/command/service/availability, `consume` marked display-only, cannot be triggered), trigger availability.
   - `triggerRdmoGetter()` → `TriggerRdmoGetterUseCase`: in-progress state, result summary (created/updated/removed/skipped/errors/duration), loud failure detail; refresh overview/sync state after completion.
   - `triggerFuseki(request)` → `TriggerFusekiUseCase`: only after confirmation for destructive `FusekiOperation`s; expose `requiresConfirmation()`/request validation in the model so the view/dialog can prompt before any tooling starts; result showing action, dataset, message/details loudly.
   - `refresh()`; in-progress flags; error mapping by exception type; preserve selected section where sensible.
2. **View / dialog** (e.g. `EdoBridgeView`, `EdoBridgeDialog` or a tab/dialog following the existing FXML/CSS style):
   - screen/title exactly **EDO Bridge**; toolbar button labelled **EDO Bridge** using `LucideIconLoader`/mirrored lucide icons.
   - Sections (anchored on the v071 overview graph): (a) **Overview anchor** — navigable groups (`edo`, `RDMO`, `Platform`, `Publication Object`) and nodes grouped by `category`, node notes/description/url, `relation` edges; live state shown where an authoritative source exists in the overview, otherwise explicit unavailable with reason; read-only; (b) **Communication model** — sockets, topics with `schema_id`, publications, subscriptions; unavailable state with reason; (c) **regimo-core impulses** — `sync`, `consume`, `pid-request`, `pid-record` + `regimo-core-trigger`/`regimo-core-recorder` with role/command/endpoints/availability, `consume` display-only; (d) **Triggers** — RDMO getter button + confirmation/outcome pane; Fuseki operation selector (status/ping/backup/list-backups/restore/load/wipe) with affected dataset shown and an explicit confirmation dialog for destructive actions before execution; outcome/verdict/error shown loudly.
   - Reuse `PigeonButtons` uniform sizes and existing dialog/background-runner conventions; do not add arbitrary SPARQL input.
3. **Threading:** every bridge call (overview load incl. anchor parsing, RDMO trigger, Fuseki trigger) runs off the JavaFX Application Thread using `TransformationBackgroundRunner` or an equivalent existing pattern; results applied on FX thread; UI responsive; timeout/cancellation failures shown loudly.
4. **Wiring:** add toolbar/menu entry in `MainController` / `PigeonApplication` / `main_view_pigeon.fxml` (keep existing `fx:id`/wire strings expected by `TransformationDesktopWiringTest` intact); wire the three T01 use cases via existing dependency-injection/config setter pattern; degrade gracefully when use cases/adapters are null/unavailable.
5. **Tests:**
   - `EdoBridgePanelModelTest`: overview available/unavailable sections incl. anchor graph available/unavailable rendering, impulses incl. display-only `consume`, RDMO trigger success/failure/in-progress, Fuseki trigger each operation incl. destructive confirmation gate, error mapping — using fake use cases/ports, no real Python/RDMO/Fuseki.
   - View/dialog tests where existing patterns allow (JavaFX toolkit as existing tests do) and a wiring test for the new toolbar entry; keep existing wiring/desktop tests green.
   - No test requires a real EDO checkout/Docker/Python.

## Acceptance Criteria
- [ ] A desktop screen titled **EDO Bridge** reachable from a toolbar button **EDO Bridge** displays the overview anchor (from `edo-overview_v071.graphml`), the communication model and regimo-core impulses with truthful availability, and offers RDMO-getter and Fuseki trigger controls with loud outcomes; the anchor is read-only and degrades to explicit unavailable.
- [ ] Destructive Fuseki actions require explicit confirmation in the desktop before any tooling runs; affected dataset is shown.
- [ ] All bridge work runs off the JavaFX Application Thread; in-progress/failure states visible; UI never freezes.
- [ ] Desktop uses the same use cases as REST (no HTTP call to its own REST API); no EDO/RDMO/Fuseki semantics re-implemented in Java; `consume` cannot be triggered from Pigeon.
- [ ] Toolbar/dialog wiring added without breaking existing FXML `fx:id`/wiring tests; panel/model/view tests added; full Pigeon suite green.
- [ ] Parallel contract maintained: no edits to T01 types/ports/shared files beyond additive helpers agreed with T01 owner; no edits to adapters or REST files.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Depends on:** [[PIGEON-011-T01-edo-bridge-contract-foundation]]; integration with real adapters from T02–T05 and REST parity from T06 validated in [[PIGEON-011-T08-docs-degradation-e2e]].
- **Feeds:** T08 docs/e2e.

## Technical Context & Resources
- **Write scope:** new desktop files under `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/` (panel model/view/dialog), additive FXML/CSS additions (`src/main/resources/main_view_pigeon.fxml` and related), additive `MainController`/`PigeonApplication` wiring, desktop tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/presentation/`.
- **Anchor reference:** `core/docs/edo-overview/edo-overview_v071.graphml` (rendered only via `EdoBridgeOverview.overviewGraph` from T01/T02; desktop never parses or edits the file).
- **References:** `MainController` (`onShowEdoStatus`, `btnEdoStatus`), `EdoStatusView`, `TransformationAdminPanelModel/View/Dialog`, `TransformationBackgroundRunner`, `TransformationDesktopWiringTest`, `ExporterAdminPanelModel/View/Dialog`, `PigeonButtons`, `LucideIconLoader`, `FixtureChoice`, `infrastructure/pigeon/README.md` desktop sections, `PigeonApplication` wiring.
- **Validation partner:** T06 REST confirms shared use cases; T02 confirms overview anchor/communication model fields (incl. anchor available/unavailable); T03 confirms impulses; T04/T05 confirm result/error fields displayed.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-011-edo-bridge]].
- *2026-12-19 — anchor directive:* the **EDO Bridge** screen is anchored on `core/docs/edo-overview/edo-overview_v071.graphml`; T07 adds an **Overview anchor** section rendering `EdoBridgeOverview.overviewGraph` read-only (nested groups, categories, notes, relation edges) with explicit unavailable degradation; desktop loads it through the shared use case off the FX thread (no direct file access).
- *2026-12-19 — superseded:* the native JavaFX desktop UI scope of this card is superseded by [[PIGEON-013-edo-bridge-iframe-app]] (the EDO Bridge is delivered as a NovaCrate-parity iframe web app); PIGEON-011 T01–T06/T08 remain the backend foundation. Status unchanged (backlog).
