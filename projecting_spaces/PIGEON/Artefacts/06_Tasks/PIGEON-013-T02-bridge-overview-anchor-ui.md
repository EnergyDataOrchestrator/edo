---
id: "PIGEON-013-T02 — Bridge overview anchor UI: read-only navigable rendering of the EDO overview graph (v071) in the bridge web app"
type: task
priority: medium
assignee: "@me"
status: backlog
story: "[[PIGEON-013-edo-bridge-iframe-app]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2 — EDO Runtime Control follow-up)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/013
  - edo-bridge
  - edo-overview
  - graphml
  - ui
  - web-app
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-013-edo-bridge-iframe-app]]. Wave 1, parallel with T03–T06 after T01; write scope is the overview-anchor section component, its fixtures/tests and card only.

# [[PIGEON-013-T02-bridge-overview-anchor-ui]] — Bridge overview anchor UI

## Business Context
> **As a** data steward or EDO maintainer opening the **EDO Bridge** screen
> **I want** the overview anchor section to render the EDO overview graph (`edo-overview_v071.graphml`, delivered as `EdoBridgeOverview.overviewGraph`) read-only and navigable — top-level groups, nodes by category with notes/descriptions/urls, and relation edges — with explicit unavailable state when the anchor is absent
> **So that** the bridge screen's information architecture, vocabulary and relationships follow the authoritative graph without ever editing it or inventing content, while the section reuses NovaCrate's own UI components and patterns from the pinned `vendor/novacrate` submodule wherever possible.

## Current state (verified 2026-12-19, code)
- T01 creates the Next.js app at `infrastructure/pigeon/bridge-ui/` with NovaCrate-parity design system/primitives, `/bridge/[mode]` routes, shared bridge UI state/hooks and the typed Pigeon REST BFF client (`getOverview()` returning `EdoBridgeOverview` incl. `overviewGraph`, availability and reasons).
- **NovaCrate reuse source:** pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`v1.14.2`) — reuse its `components/ui/*` primitives, theme/tokens, layout patterns, hooks and test setup instead of re-creating them; keep the submodule read-only.
- Overview anchor facts: `core/docs/edo-overview/edo-overview_v071.graphml` — 4 top-level groups (`edo`, `RDMO`, `Platform`, `Publication Object`), 57 nodes incl. 14 group nodes, 60 directed edges; node keys `category`, `notes`, `url`, `description`; edge keys `relation`, `url`, `description`; node labels from yEd `NodeLabel` first line; nested group ids (`n0::n0`, …). Categories include `Notification` (7), `Transformation` (6), `Domain Event` (6), `Facade & Publishing` (5), `Socket` (4), `Socket & Engine` (3), `Bus & Graph store` (3), `Questionary Capture` (3), `Transformation & Mapping` (2), `Data & Storage` (2), `Infrastructure` (1), `External Platform` (1).
- Mapping reference: `core/docs/edo-overview/edo-overview_v071-component-mapping.md` (57 nodes/60 edges mapped to software components).
- [[PIGEON-011-T07-edo-bridge-desktop-ui]] defined the same content contract for the superseded desktop UI: render the anchor from `EdoBridgeOverview.overviewGraph` via the use case, never read/parse/edit the GraphML directly; missing/malformed anchor → explicit unavailable with reason; live sources remain authoritative.
- Pigeon REST: [[PIGEON-011-T06-edo-bridge-rest-api]] (backlog) exposes `GET /api/v1/edo-bridge` with `overviewGraph` read-only; T01 BFF stubs provide fixtures/unavailable until it lands.

## Scope
1. **Overview anchor section component** (e.g. `components/bridge/overview-anchor/*`) rendered inside the bridge shell for both `full` and `iframe` modes:
   - display the four top-level groups and nested groups from `overviewGraph`; nodes grouped by `category` with label, `notes`, `description` and `url`; `relation` edges navigable between nodes/groups (e.g. node detail/relation list); build the section from NovaCrate's own UI primitives/components and layout/theme patterns in `vendor/novacrate` (`components/ui/*`) wherever possible instead of creating lookalike primitives;
   - navigation: expand/collapse groups, select node, show node detail (category, notes, description, url, outgoing/incoming relations), search/filter within the graph where useful; accessible labels/keyboard support consistent with the design system;
   - read-only: no editing of nodes/edges/anchor; no graphml parsing in the app (render only the DTO from the BFF/API);
   - explicit unavailable state with authoritative reason when `overviewGraph` is unavailable/absent/malformed from the API; never substitute demo/fabricated graph content;
   - live-state slots: show authoritative availability/state where the overview DTO provides it, otherwise explicit unavailable/absent with reason (never invent state).
2. **State & context integration:** use T01 shared bridge UI state for selected node/section; expose selection into bridge state so T05's `STATE_CHANGED` emission includes it; consume context/highlight hints from T01 (e.g. focus/highlight node coming from parent `LOAD_CONTEXT`/`UPDATE_CONTEXT`) without persisting transient markers.
3. **Tests:** component/unit tests with fixture `overviewGraph` JSON (render groups/categories/nodes/notes/relations, navigation, selection → state, highlight from context, unavailable state with reason, no demo fallback); keep the app's typecheck/unit/build green. Reuse NovaCrate's testing setup and component-test patterns from `vendor/novacrate` (`jest.config.ts` and existing component tests) where applicable.

## Acceptance Criteria
- [ ] The overview anchor section renders `overviewGraph` read-only and navigable: top-level and nested groups, nodes by `category` with notes/description/url, and `relation` edges; the four top groups (`edo`, `RDMO`, `Platform`, `Publication Object`) are visible.
- [ ] Selection/navigation of nodes and relations updates the shared bridge state and is exposed for `STATE_CHANGED` emission; context/highlight hints from T01 are honoured without persisting transient markers.
- [ ] Missing/unavailable/malformed anchor shows an explicit unavailable state with reason; no demo or fabricated graph content is rendered; the app never parses or edits the GraphML file.
- [ ] UI follows the T01 NovaCrate-parity design system and works in both `full` and `iframe` modes; accessible labels/keyboard interaction present where the design system provides it.
- [ ] Unit tests with fixtures cover groups, categories, notes/urls, relations, navigation, selection→state, highlight, and unavailable states; app typecheck/unit/build green.
- [ ] NovaCrate components/patterns from the pinned `infrastructure/pigeon/vendor/novacrate` submodule are reused wherever possible; any re-implementation is recorded in this card with the reason.
- [ ] Parallel contract maintained: no edits to T01 shared types/config/BFF contract or to T03–T06 files without escalation; no backend/domain changes.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-013-edo-bridge-iframe-app]]
- **Depends on:** [[PIGEON-013-T01-bridge-iframe-app-foundation]].
- **Coordinates:** [[PIGEON-011-T02-communication-model-adapter]] (overview anchor parsing/availability authored in Pigeon), [[PIGEON-013-T05-bridge-iframe-messenger-context]] (state/context hooks), [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]] (e2e).

## Technical Context & Resources
- **Write scope:** new overview-anchor components/helpers/fixtures/tests under `infrastructure/pigeon/bridge-ui/` (e.g. `components/bridge/overview-anchor/`, `lib/bridge/overview-anchor/`, test files), this card's Activity Log.
- **References:** `core/docs/edo-overview/edo-overview_v071.graphml`, `core/docs/edo-overview/edo-overview_v071-component-mapping.md`, [[PIGEON-011-edo-bridge]] §Current state — Anchor diagram, [[PIGEON-011-T07-edo-bridge-desktop-ui]] (content contract), T01 contract/BFF types, T01 design system primitives, pinned submodule `infrastructure/pigeon/vendor/novacrate` (`components/ui/*`, `app/globals.css`, `app/layout.tsx`, `jest.config.ts`; keep read-only and reuse where possible).
- **Validation partner:** T03–T04 sibling sections; T05 confirms state emission; T07 live/e2e smoke.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-013-edo-bridge-iframe-app]].
- *2026-12-19 (reuse):* Reuse NovaCrate components from the pinned `infrastructure/pigeon/vendor/novacrate` submodule wherever possible and record deviations.
