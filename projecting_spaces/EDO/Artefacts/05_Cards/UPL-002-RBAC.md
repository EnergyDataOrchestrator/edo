---
id: UI Uplift ● RBAC — Rollen guest/fellow/steward/admin über alle Domains
type: user-story
epic: "[[CF3]]"
status: backlog
priority: medium
assignee: "@me"
created: 2026-11-23
due: 12.02.2027
tags:
  - ui-uplift
  - socket-ux
  - auth
---

## Business Context
> **As a** system administrator of an edo deployment
> **I want to** the UI (vue-frontend and EdoClient) to distinguish the four roles guest / fellow / steward / admin with a single capability matrix
> **So that** read-only observers see everything but cannot mutate, contributors draft annotations, stewards confirm and publish, and only admins touch system diagnostics — consistently in both clients and mirrored by server-side enforcement

Created from the **vue-frontend uplift planning** (`frontend/vue-frontend/docs/uplift/PLAN.md`, **Phase 6**; specification `docs/uplift/SPEC-bounded-contexts-and-ui.md` §RBAC matrix). **Current state (verified):** the frontend has a three-value `AppMode` (`normal | debug | admin` in `lib/settings.ts`, used by the router `beforeEach` gate for `/transform` and `/databus`) — developer *modes*, not organizational *roles*. The AppBar already shows a mode badge with the placeholder title "RBAC roles arrive with uplift Phase 6" (Phase 0).

**Decision (2026-11-23, accepted):** staged role transport — (C) interim local setting now (Phase 6a, *done*), (B) socket-ux `EDO_ROLE` per-instance role + `GET /api/v1/whoami` / `403 {required_role}` as the first real server-side enforcement (Phase 6b), (A) OIDC/JWT claim as the documented multi-user target. The role is *data in one reactive store* (`settings.ts`); only the source is swapped by later stages — the capability gating in `capabilities.ts` stays unchanged. Sub-decision: default `steward` in dev/local profiles, `guest` in production.

---

## Plan

1. **Decide the role transport.** Options, in preference order: (a) socket-ux returns the resolved role with an authenticated request (session/header based, mirror of server-side enforcement); (b) OIDC/JWT claim carried by the infrastructure (regimo-infrastructure); (c) interim local setting (replaces `AppMode`, clearly labelled as not secured). Record the decision and the socket-ux contract in this card before implementation.
2. **Single capability map.** `frontend/vue-frontend/src/lib/capabilities.ts`: one map encoding the spec's RBAC matrix (read all views; trigger ADP sync → steward+; author CCA drafts → fellow+; accept CCA mappings → steward+; run SHACL checks → fellow+; deposit/publish → steward+; system diagnostics → admin). Views consume only this map — no scattered role checks.
3. **Roles replace modes in the shell.** `settings.ts`/auth plumbing switches from `AppMode` to the four roles; the router `beforeEach` becomes a role gate with an *explanatory* disabled/redirect state (tooltip or message naming the required role) instead of a silent redirect. The developer-only views (`/transform`, `/databus`) keep their mode-style gating as an orthogonal concern.
4. **Wire the known capability points.** The surfaces that already exist: manual sync trigger (ADP view — needs the socket-ux/core endpoint, PLAN §4 #5), SHACL runs and NovaCrate editing (FEP), bus/system diagnostics (Bus drawer / Databus view → admin/steward read-only). CCA acceptance points are added with Phase 3 ([[CF2-008-semantic-search]] domain work).
5. **Server-side is the real gate.** Every UI capability gated by a role must correspond to an enforced restriction in socket-ux (or the calling socket) — the UI matrix is UX, not security. Endpoints answer `403` with the required role.
6. **Qt parity.** The same matrix mirrored in `EdoClient` (role-based access control is already a stated Qt-client concept); implemented in the Qt repository, aligned here.

## Decision Proposal — Role Transport (Step 1)

*Status: proposed 2026-11-23, **accepted 2026-11-23** (staged C → B → A).* Grounded in the verified state of the repo: **no auth infrastructure exists** — no reverse proxy or identity provider in `infrastructure/`, socket-ux has no auth concept at all (only server-side Fuseki basic-auth), and the Qt client already ships a purely client-side `RoleRegistry` (`guest_viewer / research_fellow / data_steward / admin`, selected via `--role` / `EDO_ROLE` env).

| Option | Mechanism | Security | Effort | SSE fit | Deployment fit today |
|---|---|---|---|---|---|
| **A — OIDC/JWT claim** | IdP (e.g. Keycloak) + reverse proxy; socket-ux validates the token, role from claim | Real, per-user | High — new infrastructure component, TLS, dev-loop friction | ⚠️ `EventSource` cannot send `Authorization` headers → cookie session or query-param token needed for `/events` | Overkill: edo currently runs as a single-user research prototype |
| **B — socket-ux per-instance role** | `EDO_ROLE` env on the socket-ux deployment; every request is served under that role, mutations above it get `403` naming the required role | Real server-side enforcement, but per-instance, not per-user | Low — one settings field + a check helper + tests | ✅ no headers needed | Fits: mirrors the Qt client's existing `EDO_ROLE` pattern; one role ceiling per instance is acceptable for single-steward deployments |
| **C — interim local setting** | Role chosen in the frontend settings store, replacing `AppMode` | None — client-side only, labelled "not secured" | Minimal | n/a | Unblocks all UI gating work immediately |

**Recommendation: staged — C now, B as the first real enforcement, A as the documented target.**

1. **Now (Phase 6a, option C):** replace `AppMode` with the four roles in the settings store and build everything against the single `capabilities.ts` map. Architectural key: the role is *data in one reactive store*; where it comes from is a swappable source. Gating code written now stays valid for A and B unchanged.
2. **Next (Phase 6b, option B):** add `EDO_ROLE` (default `guest` for safety? — decision below) to socket-ux `config.py`; each mutating endpoint checks the capability against the instance role and answers `403 {required_role}`. This delivers the "server-side is the real gate" invariant without new infrastructure and keeps web + Qt clients symmetric (both configure a role the same way). The frontend consumes it via a small `GET /api/v1/whoami → {role}` and shows a banner when the UI role and the server role disagree (UI can only *narrow*, never widen).
3. **Later (option A):** when edo is deployed multi-user (a stated goal of the FEP publication workflow), introduce OIDC behind the reverse proxy and validate JWTs in socket-ux; role resolution then switches from `EDO_ROLE` to the token claim. The SSE header limitation is the one place where the transport genuinely changes (cookie-based session for `/events`) — noted now so the endpoint contract isn't designed against it.

**Sub-decision within B:** default role for unconfigured instances. Proposal: default `steward` in local/dev compose (preserves today's frictionless single-user behaviour) but default `guest` in the production profile — configurable, the safe default depends on the deployment profile, not the code.

**Rejected as a standalone:** socket-ux-managed user accounts (homemade auth — strictly worse than A, without A's interoperability); per-user roles without an IdP (no trustworthy credential source exists).

---

## Acceptance Criteria
- [ ] **Scenario:** Guest is read-only
	- **Given:** The UI session resolves to role `guest`
	- **When:** Any domain workspace is opened
	- **Then:** All mutation controls (sync trigger, editor mutations, deposit) are hidden or disabled with an explanatory tooltip; all read views render normally
- [ ] **Scenario:** Steward-only capability
	- **Given:** Role `fellow` with a project open
	- **When:** The ADP workspace is displayed
	- **Then:** The sync trigger is disabled with a tooltip naming the required role `steward`; with role `steward` it is enabled (once the trigger endpoint exists)
- [x] **Scenario:** Server-side mirror
	- **Given:** A request attempting a steward-only operation
	- **When:** It is sent without steward privileges
	- **Then:** The backend answers `403` naming the required role — the UI gate is never the only enforcement
- [x] **Scenario:** Single source of truth
	- **Given:** The capability matrix in `capabilities.ts`
	- **When:** A new domain view is added
	- **Then:** Its gating is expressed only through that map (grep proves no scattered `role ===` checks in views)

## Technical Context & Resources
- **Specification:** `frontend/vue-frontend/docs/uplift/SPEC-bounded-contexts-and-ui.md` §RBAC (capability matrix), §UI shell (role badge); `docs/uplift/PLAN.md` Phase 6 + §4 blocker #4.
- **Frontend anchors:** `lib/settings.ts` (`AppMode`, `settingsState`), `src/router/index.ts` (`beforeEach` mode gate), `components/AppBar.vue` (mode badge placeholder from Phase 0), `components/TheDomainRail.vue`.
- **socket-ux anchors:** `api.py` (per-endpoint role checks once transport is decided), `config.py` (auth settings).
- **Related:** [[UPL-001-optimistic-concurrency]] (OCC — mutations being gated are exactly the writes OCC protects), [[CF1-012-Databus-bridge]] (bus diagnostics visibility), [[CF2-008-semantic-search]] (CCA surfaces where fellow/steward split matters most).
- **Deployment context:** regimo-infrastructure owns the reverse proxy / auth layer if OIDC is chosen.

## Activity Log / Notes
- *2026-11-23:* Card created from the vue-frontend uplift planning session (branch `uplift`, PLAN.md Phase 6). The AppBar role-badge placeholder shipped in Phase 0 already points here. Transport decision (step 1) is the gating blocker — everything else is mechanical once it is made.
- *2026-11-23:* **Decision proposal drafted (step 1, status: proposed).** Verified repo state first: no auth infrastructure exists (no proxy/IdP in `infrastructure/`, no auth in socket-ux), and the Qt client already runs a client-side `RoleRegistry` with `EDO_ROLE`. Recommendation: staged — (C) local setting now as a swappable role *source*, (B) socket-ux `EDO_ROLE` per-instance role with `403 {required_role}` + `GET /api/v1/whoami` as the first real server-side enforcement (mirrors the Qt pattern), (A) OIDC/JWT as documented target for multi-user deployments — with the `EventSource`-cannot-send-headers constraint recorded for the SSE contract. Sub-decision proposed: role default per deployment profile (`steward` in dev, `guest` in prod). Awaiting decision.
- *2026-11-23:* **Decision accepted — staged recommendation (C → B → A).**
	**Phase 6a (option C) implemented** in the vue-frontend on the `uplift` branch:
	`lib/capabilities.ts` (the RBAC matrix as the single capability map — `Role`,
	`can()`, `roleMeets()`, `ROLE_LABELS`/`ROLE_HINTS`); `settings.ts` replaces
	`AppMode` with the four roles, default `steward` in dev per the sub-decision;
	the router `beforeEach` is a role gate landing on an explanatory
	`/restricted` state (required role + requested path, no silent redirect);
	AppBar shows the active role with the interim nature in the tooltip;
	Settings swaps mode → role with a "not secured" warning; developer views
	keep their own route meta (`/transform` → admin, `/databus` → steward,
	read-only); the FEP deposit tooltip names the blocking role. Verified:
	`pnpm type-check` / `lint` / `build` green; AC 4 (single source of truth)
	checked off the grep evidence. **Open for 6b:** socket-ux `EDO_ROLE` +
	`whoami` (AC 3 server-side mirror); guest read-only is partial (deposit is
	gated, the NovaCrate iframe is not — needs a read-only editor mode or a
	steward-only crate tab, AC 1); the sync trigger still does not exist
	(AC 2 pending the endpoint, PLAN §4 #5).
- *2026-11-23:* **Phase 6b (option B) implemented** — socket-ux is now the
	server-side gate: `auth.py` (capability matrix mirroring `capabilities.ts`,
	`require_capability()` answering `403 {code, capability, required_role,
	instance_role}`); `EDO_ROLE` in `config.py` (code default `guest` — safe;
	dev compose sets `steward` per the sub-decision); `GET /api/v1/whoami`
	(role + capability list); `/api/v1/bus/*` GET/SSE gated to
	`viewDiagnostics` (steward+), publish to `manageSystem` (admin); unknown
	`EDO_ROLE` values fail fast at startup. Frontend (`uplift` branch):
	`lib/serverRole.ts` + `whoami()` client, `can()`/`currentRole()` narrowed
	to the effective role (local ∧ server — UI can only narrow),
	disagreement banner in `App.vue`, Bus button hidden below
	`viewDiagnostics` (AppBar + DomainRail), Settings shows the server role
	with a re-check. Verified live (spare port, `EDO_ROLE=fellow`): whoami
	correct, bus endpoints 403 naming `steward`, reads 200; socket-ux pytest
	56 passed; frontend type-check/lint/build green. **Known interim
	consequence:** the ADP sync heartbeat reads via the bus bridge
	(`recentMessages(edo.sync.v1)`), so below steward it now degrades to its
	empty state until a project-scoped sync-status endpoint exists (PLAN §4
	#5). **Still open:** Qt parity (EdoClient), CCA acceptance points
	(Phase 3), AC 1 fully (NovaCrate iframe is not guest-gated yet).
