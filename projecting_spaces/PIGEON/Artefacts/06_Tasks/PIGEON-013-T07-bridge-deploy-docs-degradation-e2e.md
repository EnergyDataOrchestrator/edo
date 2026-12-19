---
id: "PIGEON-013-T07 — Bridge deploy, docs, degradation & end-to-end verification: docker-compose service, Dockerfile, contract/README finalisation, live smoke"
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
  - iframe
  - docker
  - docs
  - e2e
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-013-edo-bridge-iframe-app]]. Wave 2 **integration gate** after T02–T06: deployment (Dockerfile + root compose), docs/contract finalisation, degradation/security verification, end-to-end/live smoke and full cross-validation.

# [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]] — Bridge deploy, docs, degradation & e2e

## Business Context
> **As a** Pigeon/EDO maintainer
> **I want** the bridge web app shipped as a root-compose service with NovaCrate-parity Docker packaging, its iframe contract and run instructions documented, its degradation/security guarantees verified and an end-to-end/live smoke that proves EDO embeds the bridge and the bridge talks to Pigeon's REST API
> **So that** the EDO Bridge can be run, embedded and trusted like NovaCrate, and regressions in origin/message/degradation behaviour are caught by automated and live checks, reusing NovaCrate's Docker packaging, config, documentation structure and iframe test artefacts from the pinned `vendor/novacrate` submodule wherever possible.

## Current state (verified 2026-12-19, code)
- T01 creates `infrastructure/pigeon/bridge-ui/` (Next.js app with `output: "standalone"`, `next.config.mjs`, env/config, iframe schema/helpers, BFF client/stubs) and `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md`; T02–T04 implement the four sections; T05 implements the bridge messenger/mock harness/iframe e2e; T06 implements EDO Vue `edoBridgeUrl`/`TheEdoBridge.vue`/`/bridge` route.
- **NovaCrate deployment precedent:** root `docker-compose.yml` `novacrate` service builds `https://github.com/kit-data-manager/NovaCrate.git#v1.14.2` with build arg `IFRAME_TARGET_ORIGIN: "http://localhost:5173"`, port `"3000:3000"`, `restart: unless-stopped`; NovaCrate `Dockerfile` is multi-stage `node:26-alpine` (`ARG IFRAME_TARGET_ORIGIN`, copies `.next/standalone`, `USER nextjs`, `EXPOSE 3000`, `ENV PORT=3000`, `ENV HOSTNAME="0.0.0.0"`, `CMD ["node", "server.js"]`); `next.config.mjs` maps `IFRAME_TARGET_ORIGIN` → `env.NEXT_PUBLIC_IFRAME_TARGET_ORIGIN`.
- **NovaCrate reuse source:** pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`v1.14.2`; keep read-only, reuse/adapt directly where possible) — reuse/adapt its `Dockerfile`, `.dockerignore`, `next.config.mjs`, `docker-compose*.yml`, `docs/iframe-interface.md`, `docs/deployment.md`, `README.md` and `tests/e2e/iframe-integration.test.ts` for packaging, docs and e2e instead of re-creating them.
- **Root compose current services:** `zookeeper`, `kafka`, `schema-registry`, `socket-ux`, `novacrate`, `novacrate-pigeon` (PIGEON-012 dedicated NovaCrate instance, port `3001`), `bus-view`, `regimo-core-trigger`, `regimo-core-recorder`, `socket-instrument` — **no pigeon service and no bridge service**. Pigeon REST is run natively (default `http://localhost:8091`); compose containers reach host services via `host.docker.internal` on macOS.
- **Pigeon docs:** `infrastructure/pigeon/README.md`, `infrastructure/pigeon/.env.example`, `infrastructure/pigeon/docs/openapi.yaml`, `infrastructure/pigeon/docs/novacrate-iframe-contract.md` exist; [[PIGEON-011-edo-bridge]] / [[PIGEON-011-T08-docs-degradation-e2e]] own the Pigeon backend docs; [[PIGEON-012-novacrate-ro-crate-display]] / [[PIGEON-012-T06-novacrate-docs-degradation-e2e]] are the docs/e2e precedent.
- **EDO docs:** settings documented in `frontend/vue-frontend/src/components/TheSettings.vue` / README where endpoints are listed; EDO dev origin `http://localhost:5173`.
- **Degradation/security principles:** Pigeon starts independently of the bridge/any EDO part; bridge app shows explicit unavailable states with authoritative reasons when Pigeon REST/EDO/Docker/RDMO/Fuseki are absent; no demo/fabricated production data; no browser-exposed token; no wildcard `postMessage` origin; destructive Fuseki operations require confirmation; `consume` display-only.

## Scope
1. **Docker packaging:**
   - add `infrastructure/pigeon/bridge-ui/Dockerfile` mirroring NovaCrate's multi-stage `node:26-alpine` standalone build (`ARG IFRAME_TARGET_ORIGIN`, optional `ARG BASE_PATH`, standalone copy, non-root `nextjs`, `EXPOSE 3000`, `ENV PORT=3000`, `HOSTNAME="0.0.0.0"`, `CMD ["node", "server.js"]`) plus `.dockerignore` as needed; start from/reuse NovaCrate's `vendor/novacrate/Dockerfile`, `vendor/novacrate/.dockerignore` and `vendor/novacrate/next.config.mjs` wherever possible instead of rewriting; ensure the Pigeon REST token is **not** baked into the image/browser bundle (runtime env only).
   - add root `docker-compose.yml` `edo-bridge` service: build context `./infrastructure/pigeon/bridge-ui` (or the agreed repo-relative path), build arg `IFRAME_TARGET_ORIGIN: "http://localhost:5173"`, ports `"3010:3000"`, env for Pigeon REST base (e.g. `PIGEON_API_BASE_URL=http://host.docker.internal:8091` on macOS, documented) and server-side token passthrough (optional/empty by default), `restart: unless-stopped`; follow existing compose comment style; keep all existing services unchanged.
2. **Docs finalisation:**
   - review/finalise `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md` against T05/T06 implementation (messages, JSON-string rule, origin validation, target origin, `READY` gating, context/state schema, mode/lockdown, default URLs/ports, build-time `IFRAME_TARGET_ORIGIN`, degradation, no-demo-data);
   - write `infrastructure/pigeon/bridge-ui/README.md` (stack, scripts, env vars, dev run `PORT=3010 …`, test commands, `IFRAME_TARGET_ORIGIN` rule, BFF token handling, standalone vs iframe modes, degradation);
   - update `infrastructure/pigeon/README.md` and `.env.example` with a pointer to the bridge app/contract and its env vars (`PIGEON_API_BASE_URL`, `PIGEON_API_TOKEN`, `IFRAME_TARGET_ORIGIN`) without duplicating PIGEON-011 backend docs;
   - update EDO frontend documentation/settings help to mention the `edoBridgeUrl` setting and the bridge app requirement (default `http://localhost:3010/bridge/iframe`) plus run instructions (native `npm run dev -- --port 3010` or compose service);
   - document exact run commands for the full flow: Pigeon REST (`PIGEON_API_TOKEN`, port `8091`) + bridge app (`IFRAME_TARGET_ORIGIN=http://localhost:5173`, port `3010`) + EDO Vue dev (`http://localhost:5173`), and the origin alignment requirement.
   - reuse NovaCrate's documentation structure and content patterns from `vendor/novacrate/docs/iframe-interface.md`, `vendor/novacrate/docs/deployment.md` and `vendor/novacrate/README.md` where applicable; document the pinned NovaCrate submodule (`infrastructure/pigeon/vendor/novacrate`, tag `v1.14.2`; `git -C infrastructure/pigeon submodule update --init`) that bridge components are reused from.
3. **Degradation & security verification:**
   - automated tests/evidence: app starts/builds without Pigeon REST/EDO/Docker; sections show explicit unavailable states with reasons (no demo data); destructive Fuseki confirm gate rejects unconfirmed requests; `consume` not triggerable; no arbitrary SPARQL; no `'*'` postMessage origin (grep/static/tests); token absent from browser bundles (build inspection or unit test); missing `IFRAME_TARGET_ORIGIN` in iframe mode fails loudly; Pigeon starts/works independently of the bridge app; reused NovaCrate code is re-branded to the `edo-bridge` contract (no stray `novacrate` source/target identifiers or NovaCrate origin baked into bridge bundles).
4. **End-to-end / live smoke (recorded in Activity Log):**
   - automated Playwright route covering the bridge app + mock parent (and EDO Vue tests from T06) as feasible; verify bridge `typecheck`, unit, `build` (incl. test build with `IFRAME_TARGET_ORIGIN`) and e2e are green;
   - live smoke (manual/scripted, recorded with exact commands/results): start Pigeon REST (or T06 stub if PIGEON-011-T06 not yet landed, recorded explicitly), start bridge app on `3010` with `IFRAME_TARGET_ORIGIN=http://localhost:5173`, start EDO Vue on `5173`; open `/bridge` in EDO → iframe loads → `READY` → context loaded → sections render overview anchor/communication model/impulses/triggers → navigate emits `STATE_CHANGED` → reload/Open standalone work; with bridge app stopped, EDO shows the iframe failure/error state; with Pigeon REST unavailable, bridge shows explicit unavailable reasons; record deviations.
   - if PIGEON-011 REST is not yet available, record which parts were validated against BFF stubs and what remains for a follow-up live run (do not claim live REST validation without it).
5. **Cross-validation gate:** review every acceptance criterion of [[PIGEON-013-edo-bridge-iframe-app]] against the implemented T01–T06 result with recorded evidence; run bridge `typecheck`/unit/`build`/e2e, EDO Vue tests, and `mvn -o -q -f infrastructure/pigeon/pom.xml test` if Pigeon backend files were touched; document known gaps/deviations (e.g. browser-only capabilities, PIGEON-011 dependency, host port mapping) in the Activity Log.
6. **Boundary:** deployment/docs/integration fixes only; no re-implementation of T01–T06 ownership (coordinate minimal integration fixes with the owning agent and record them); do not change existing compose services/behaviour except additive `edo-bridge`; do not disturb nested git repositories; do not claim backend endpoints exist before PIGEON-011-T06 lands.

## Acceptance Criteria
- [ ] Root `docker-compose.yml` contains an additive `edo-bridge` service building `infrastructure/pigeon/bridge-ui` with `IFRAME_TARGET_ORIGIN: "http://localhost:5173"`, mapping `3010:3000`, Pigeon REST base/token env (token server-side only), and a `Dockerfile` mirroring NovaCrate's standalone multi-stage packaging; existing services untouched.
- [ ] `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md` is final and matches T05/T06; `infrastructure/pigeon/bridge-ui/README.md` documents env/run/test/ports/origin/modes/BFF token and degradation; Pigeon README/`.env.example` and EDO settings/docs mention the bridge app/setting with run commands.
- [ ] Degradation/security checks recorded: explicit unavailable states (Pigeon REST/EDO/RDMO/Fuseki absent), no demo data, destructive confirm gate, no arbitrary SPARQL, no `consume` trigger, no `'*'` origin, no browser-exposed token, missing `IFRAME_TARGET_ORIGIN` fails loudly, Pigeon independent of bridge.
- [ ] Bridge app `typecheck`/unit/`build` (incl. `IFRAME_TARGET_ORIGIN` test build)/e2e green; EDO Vue tests green; Pigeon suite green if backend touched.
- [ ] Live smoke recorded with exact commands/results (Pigeon REST or explicitly labelled stubs, bridge app `3010`, EDO Vue `5173`, embed handshake, sections, reload/open standalone, degradation cases); deviations/known gaps documented.
- [ ] NovaCrate packaging/config/docs/test artefacts from the pinned `infrastructure/pigeon/vendor/novacrate` submodule are reused wherever possible; any re-implementation is recorded in this card with the reason.
- [ ] Main card acceptance criteria reviewed and checked with evidence in the Activity Log; coordination rule maintained (T01–T06 scopes respected; integration changes coordinated and recorded).

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-013-edo-bridge-iframe-app]]
- **Depends on:** [[PIGEON-013-T02-bridge-overview-anchor-ui]], [[PIGEON-013-T03-bridge-communication-model-impulses-ui]], [[PIGEON-013-T04-bridge-triggers-ui]], [[PIGEON-013-T05-bridge-iframe-messenger-context]], [[PIGEON-013-T06-edo-vue-bridge-embed]].
- **Coordinates:** [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T08-docs-degradation-e2e]], [[PIGEON-012-T06-novacrate-docs-degradation-e2e]] (docs/e2e precedent), [[PIGEON-002-config-credentials-hygiene]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/bridge-ui/Dockerfile` (+ `.dockerignore`), root `docker-compose.yml` (additive service), `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md` (finalisation), `infrastructure/pigeon/bridge-ui/README.md`, `infrastructure/pigeon/README.md`, `infrastructure/pigeon/.env.example`, EDO frontend docs/settings help touchpoints, e2e/integration test files, this card's Activity Log.
- **References:** root `docker-compose.yml` `novacrate` service; pinned submodule `infrastructure/pigeon/vendor/novacrate` (`https://github.com/kit-data-manager/NovaCrate.git`, tag `v1.14.2`; `git -C infrastructure/pigeon submodule update --init`; keep read-only and reuse where possible) — `Dockerfile`, `.dockerignore`, `next.config.mjs`, `docs/iframe-interface.md`, `docs/deployment.md`, `README.md`, `tests/e2e/iframe-integration.test.ts`; T01–T06 cards and Activity Logs; [[PIGEON-011-edo-bridge]] REST contract; `infrastructure/pigeon/docs/novacrate-iframe-contract.md`; `frontend/vue-frontend/src/components/TheEditor.vue`; `frontend/vue-frontend/README.md`.
- **Validation:** bridge app scripts (`typecheck`, unit, `build`, e2e), EDO Vue tests, Pigeon Maven suite if touched; manual/live smoke with exact commands recorded.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-013-edo-bridge-iframe-app]].
- *2026-12-19 (reuse):* Reuse NovaCrate's Docker packaging, config, docs structure and e2e test artefacts from the pinned `infrastructure/pigeon/vendor/novacrate` submodule wherever possible and record deviations.
- *Open inputs:* T05's messenger/origin findings, T06's parent-side contract/tests, and whether PIGEON-011-T06 REST has landed (or stubs are used) for the live smoke must be pulled into docs and the smoke record here.
