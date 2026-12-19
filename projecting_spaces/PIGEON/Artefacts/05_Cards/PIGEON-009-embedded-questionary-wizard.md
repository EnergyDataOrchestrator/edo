---
id: "PIGEON-009 — Embedded Questionary Wizard: socket-ux UX bridge reached from Pigeon when present (Phase 3)"
type: task
priority: medium
assignee: "@me"
status: backlog
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - questionary
  - socket-ux
  - ui
  - phase-3
---

> **Trigger:** decisions 7 and 10 ([[Pigeon Context Map]] §9): socket-ux is the UX bridge between EDO and every possible user experience including Pigeon; the Questionary Wizard lives on socket-ux and Pigeon reaches it as an embedded UI when socket-ux is present — while Pigeon must run independently of socket-ux or any other EDO part.

# [[PIGEON-009-embedded-questionary-wizard]] — Embedded Questionary Wizard (Phase 3)

## Business Context
> **As a** data steward
> **I want** the Questionary Wizard embedded in Pigeon whenever socket-ux is running, and a clear message otherwise
> **So that** answering the DMP questionary happens in one place without duplicating wizard UX in Pigeon or moving it out of socket-ux.

## Current state (verified 2026-12-19)
- Decisions recorded: Questionary Wizard is on socket-ux ([[Pigeon Context Map]] §9 decisions 7, 10); Pigeon does not require socket-ux to run (decision 4).
- `infrastructure/pigeon` already uses a WebView (`MainController.setupNova()`) that loads a URL and pushes `postMessage`; no generic embedded-UI mechanism exists yet.
- `rdmo-steward` provides variant/preview/seed/drop-in capabilities (`variants.py`, `preview.py`, `seed.py`, `dropin.py`, `creation.py`) but no wizard UX (see [[PIGEON-005-exporter-questionary-admin]] and [[REF-005-rdmo-steward-as-library]]).
- **Verified 2026-12-19 (code):** the route exists in `frontend/vue-frontend/src/router/index.ts:36-40` — `path: '/questionary'`, `name: 'questionary-wizard'`, `component: QuestionaryWizardView.vue`, `meta: { minRole: 'fellow' }`. `QuestionaryWizardView.vue` is a six-step AMT3 screen: step 1 selects a pigeon Catalog variant (via `listVariants()`), steps 2–5 delegate to RDMO (`window.settings?.rdmoUrl ?? "http://localhost:8000"`), step 6 lists registered transformations read-only via `listTransformations()`. Backend endpoints in `components/socket-ux/src/socket_ux/api.py`: `GET /api/v1/questionary/variants` (line 316, fellow+) and `GET /api/v1/transformations` (line 331, fellow+). `components/socket-ux/src/socket_ux/questionary.py:36` exposes only `list_variants(schema_dir)`.
- **Gap:** no embed mode, no project-id/variant/RDMO-URL context contract, no origin/iframe/auth scheme, no absent-state contract, no wizard state/answer API. Tracked in [[REF-007-questionary-wizard-embed-contract]].
- socket-ux host port in root `docker-compose.yml`: `8090`.

## Scope
1. **Availability detection, out-of-band.** Configurable socket-ux base URL (`pigeon.socket-ux.url`, default `http://localhost:8090`); check availability via a health/endpoint call with short timeouts; never block startup; never require socket-ux.
2. **Embedded UI when present.** Embed the Questionary Wizard from socket-ux in Pigeon (WebView in the desktop shell; for the headless REST backend, expose the wizard URL/context so a client UI can embed it). Pass the minimum context agreed with socket-ux (e.g. project id, questionary variant) and no duplicated wizard logic.
3. **Absent state.** When socket-ux is not reachable, the step panel shows a clear "Questionary Wizard requires socket-ux" state with guidance; all other Pigeon features keep working.
4. **Boundaries.** No wizard UX in Pigeon or `rdmo-steward`; no duplicate exporter installation ([[PIGEON-005-exporter-questionary-admin]] / decision 3); no bus membership (decision 4).
5. **Tests.** Availability detection with mocked HTTP; absent-state view model; contract test for the URL/context parameters.

## Done Means…
- With socket-ux present, the Questionary Wizard is reachable embedded from Pigeon (desktop view / REST-exposed URL).
- Without socket-ux, Pigeon works and shows an explicit absent state.
- socket-ux stays the owner of the wizard; Pigeon only embeds and passes context.
- Tests green; docs updated with the verified endpoint and configuration.

## Notes / Decisions
- **Decision (2026-12-19):** socket-ux is the UX bridge; the Questionary Wizard lives on socket-ux and Pigeon reaches it as an embedded UI when present ([[Pigeon Context Map]] §9 decisions 7, 10).
- **Decision (2026-12-19):** Pigeon runs independently of socket-ux and of any other EDO part ([[Pigeon Context Map]] §9 decision 4).
- **Decision (2026-12-19):** exporter install/remove authority stays `rdmo-steward exporters` ([[Pigeon Context Map]] §9 decision 3); wizard UX is not a place to install exporters.
- Do not put wizard UX into `rdmo-steward` (see [[REF-005-rdmo-steward-as-library]] §Scope item 7).

## Traceability
- [[Pigeon Context Map]] §2 (contexts 1, 3, 7), §3 (optional Open Host Service from socket-ux), §5 (step 02), §7 Phase 3, §9 decisions 3, 4, 7, 10 · [[Pigeon DDD]] §1.1, §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§3.
- EDO strategic design: [[Context Map]] (socket-ux, bounded context 8).
- Related cards: [[PIGEON-005-exporter-questionary-admin]], [[PIGEON-007-steward-workflow-first-slice]], [[REF-005-rdmo-steward-as-library]], [[REF-007-questionary-wizard-embed-contract]], [[CF2-001-Pigeon-questionary]], [[CF2-0011-questionary-workflow]], [[REF-001-Pigeon-questionary]].
- Code/docs: root `docker-compose.yml` (`socket-ux` service, port `8090`), `frontend/vue-frontend/src/router/index.ts:36-40`, `frontend/vue-frontend/src/views/QuestionaryWizardView.vue`, `components/socket-ux/src/socket_ux/api.py:316,331`, `components/socket-ux/src/socket_ux/questionary.py:36`, `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/MainController.java`.
- [[Pigeon-EDO-Dependencies]] §2 (step 02), §5 item 1.
