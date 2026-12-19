---
id: "REF-007 — Questionary Wizard embed/context contract (socket-ux UX bridge)"
type: task
priority: medium
assignee: "@me"
status: backlog
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; §9 decisions 7 & 10; UX bridge)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - socket-ux
  - questionary
  - contract
  - ui
---

> **Trigger:** user decisions 2026-12-19 ([[Pigeon Context Map]] §9 decisions 7 & 10): "socket-ux is the bridge between edo and every possible user experience including pigeon, so questionary wizard is on socket-ux also" and "Pigeon reaches socket-ux's Questionary Wizard as an embedded UI when socket-ux is present". Verification for [[PIGEON-009-embedded-questionary-wizard]] (2026-12-19) found a wizard route in the frontend and two read-only socket-ux endpoints, but **no embed mode and no context contract**.

# [[REF-007-questionary-wizard-embed-contract]] — Questionary Wizard embed/context contract

## Business Context
> **As a** Pigeon UI developer / data steward
> **I want** an embeddable Questionary Wizard route on the socket-ux side that accepts the minimum project/variant/RDMO context and is documented as a contract
> **So that** Pigeon can embed the wizard when socket-ux is present, socket-ux keeps ownership of the wizard UX, and Pigeon still runs without socket-ux or any other EDO part.

## Current state (verified 2026-12-19, code)
- **Route exists in the frontend**, not in `components/socket-ux` code:
  `frontend/vue-frontend/src/router/index.ts:36-40` —
  `path: '/questionary'`, `name: 'questionary-wizard'`,
  `component: () => import('@/views/QuestionaryWizardView.vue')`,
  `meta: { minRole: 'fellow' }`.
- **Wizard screen** — `frontend/vue-frontend/src/views/QuestionaryWizardView.vue`:
  six-step AMT3 screen; step 1 selects a pigeon Catalog variant and calls `listVariants()`;
  steps 2–5 are an honest delegation panel for RDMO capture
  (`window.settings?.rdmoUrl ?? "http://localhost:8000"`); step 6 lists the registered
  transformations read-only via `listTransformations()`; the screen states that answering
  happens in RDMO and emission is executed by the core.
- **socket-ux endpoints** — `components/socket-ux/src/socket_ux/api.py`:
  - `GET /api/v1/questionary/variants` (line 316, capability `captureQuestionary`, fellow+) —
    one entry per variant under `schema/source_models/pigeon/variants/`.
  - `GET /api/v1/transformations` (line 331, fellow+) — registered transformations
    (`schema/transformations/<source>__to__<target>/`), read-only.
- `components/socket-ux/src/socket_ux/questionary.py:36` exposes only
  `list_variants(schema_dir)` (parses the variant tree). There is **no wizard state or
  answer API**, no project-id/variant/RDMO-URL context parameter, no embed mode
  (chrome-less/iframe), no origin/CORS/CSP `frame-ancestors` scheme, and no
  absent/degraded-state contract.
- Ports in root `docker-compose.yml`: socket-ux host port `8090`; NovaCrate `3000`;
  RDMO `http://host.docker.internal:8000`; Kafka `9092`; Schema Registry `8081`.
- Related existing cards: [[CF2-0011-questionary-workflow]] (add/update workflow, done),
  [[CF2-001-Pigeon-questionary]], [[CF2-011-Pigeon-RDMO-mapping]],
  [[REF-001-Pigeon-questionary]], [[FEAT-001-rdmo-questionary-install]],
  [[FEAT-014-schema-questionary-generation]].

## Scope
1. **Define the embed/context contract** for the Questionary Wizard — route, required and
   optional context (project id, variant key, RDMO base URL, auth role/context), how the
   route is hosted for embedding, iframe/origin policy, and how completion/state is reported
   back to the embedding host. Document the contract so Pigeon can consume it without
   duplicating wizard logic.
2. **Implement the embeddable route** (coordinate `frontend/vue-frontend` as route owner and
   `components/socket-ux` as API owner): support embed mode where appropriate, accept the
   context parameters (no hidden hardcoded `http://localhost:8000` when context supplies the
   RDMO URL; keep a documented development default), and keep the honest RDMO-delegation
   semantics of steps 2–5.
3. **Align socket-ux ownership/documentation** with decisions 7 & 10: document the wizard
   route and its context/API in the socket-ux README; make clear that socket-ux is the UX
   bridge and Pigeon does not own wizard UX.
4. **Absent/degraded state:** specify what Pigeon shows when socket-ux is unreachable; keep
   the wizard optional so Pigeon works independently of socket-ux (decision 4).
5. **Tests:** frontend route/embed/context parsing tests, socket-ux API tests for the
   relevant endpoints, and a contract fixture usable by [[PIGEON-009-embedded-questionary-wizard]].
6. **Out of scope:** a new wizard UX in Pigeon or `rdmo-steward`; changing RDMO capture
   semantics; exporter install/remove (single authority remains `rdmo-steward exporters`,
   decision 3).

## Done Means…
- A documented Questionary Wizard embed/context contract and an implemented embeddable
  route/entry exist on the socket-ux side.
- Pigeon can embed the wizard with project/variant/RDMO context when socket-ux is present,
  with an explicit absent state when it is not.
- Tests are green; socket-ux and frontend docs describe the route, parameters and ownership.
- [[PIGEON-009-embedded-questionary-wizard]] can be implemented against the contract
  without moving wizard UX out of socket-ux.

## Notes / Decisions
- **Decision (2026-12-19, §9 #7):** socket-ux is the UX bridge between EDO and every user
  experience, including Pigeon; the Questionary Wizard lives on socket-ux.
- **Decision (2026-12-19, §9 #10):** Pigeon reaches socket-ux's Questionary Wizard as an
  embedded UI when socket-ux is present.
- **Decision (2026-12-19, §9 #4):** Pigeon is an out-of-band operator and runs independently
  of socket-ux and of any other EDO part; the wizard must never become a startup requirement.
- **Open sub-decision:** the wizard route currently lives in the `frontend/vue-frontend`
  (separate repo/submodule) while the API lives in `components/socket-ux`. The contract must
  name the canonical embed URL/owner explicitly rather than assuming they are one origin.
- Verification of [[PIGEON-009-embedded-questionary-wizard]] failed its "exact wizard
  URL/route and context contract are not yet verified" assumption; this card closes that.

## Traceability
- [[Pigeon Context Map]] §2 (contexts 1, 3, 7), §3 (optional Open Host Service from
  socket-ux), §5 (step 02), §7 Phase 3, §9 decisions 3, 4, 7, 10 ·
  [[Pigeon DDD]] §1.1, §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§3, §6.
- [[Pigeon-EDO-Dependencies]] §2 (step 02), §5 item 1.
- Related cards: [[PIGEON-009-embedded-questionary-wizard]],
  [[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-005-exporter-questionary-admin]],
  [[REF-001-Pigeon-questionary]], [[CF2-0011-questionary-workflow]],
  [[CF2-001-Pigeon-questionary]], [[CF2-011-Pigeon-RDMO-mapping]],
  [[FEAT-001-rdmo-questionary-install]], [[FEAT-014-schema-questionary-generation]].
- EDO strategic design: [[Context Map]] (socket-ux, bounded context 8).
- Code/docs: `frontend/vue-frontend/src/router/index.ts:36-40`,
  `frontend/vue-frontend/src/views/QuestionaryWizardView.vue`,
  `components/socket-ux/src/socket_ux/api.py:316,331`,
  `components/socket-ux/src/socket_ux/questionary.py:36`,
  root `docker-compose.yml` (`socket-ux` port `8090`), socket-ux README.
