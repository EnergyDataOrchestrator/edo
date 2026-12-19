---
id: "PIGEON-013-T01 — Bridge iframe app foundation: Next.js scaffold, NovaCrate-parity design system, mode routes, iframe message schema + contract, Pigeon REST BFF client"
type: task
priority: high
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
  - novacrate-parity
  - web-app
  - nextjs
  - foundation
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-013-edo-bridge-iframe-app]]. Wave 0 **serial foundation** for the bridge Next.js app: scaffold, NovaCrate-parity design system, mode routes, iframe message schema + contract, config/env, typed Pigeon REST BFF client/stubs and shared context/state types. Runs before T02–T06; write scope is the new app foundation and its contract doc only.

# [[PIGEON-013-T01-bridge-iframe-app-foundation]] — Bridge iframe app foundation

## Business Context
> **As a** developer building the EDO Bridge as an iframe web app in parallel with other agents
> **I want** a self-hosted Next.js app scaffold at `infrastructure/pigeon/bridge-ui/` with NovaCrate's stack/design system, `/bridge/[mode]` routes, the bridge iFrame interface v1 schema and contract of record, and a typed server-side client to Pigeon's PIGEON-011 REST API
> **So that** T02–T06 can implement the bridge sections, iframe messaging and EDO embedding in parallel against a stable, contract-first foundation, and the app looks and behaves like NovaCrate by reusing NovaCrate's own source from the pinned `vendor/novacrate` submodule wherever possible instead of rebuilding it from scratch.

## Current state (verified 2026-12-19, code)
- **No bridge app exists:** `infrastructure/pigeon` is a Maven/Java 21 Spring Boot 3.2.3 + JavaFX project; `find infrastructure/pigeon/src -iname '*edo*bridge*'` only finds `src/main/resources/runtime/edo_infra_bridge.py`. There is no Next.js app, no `bridge-ui/`, no `edo-bridge-iframe-contract.md`.
- **NovaCrate v1.14.2 reference** — pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`https://github.com/kit-data-manager/NovaCrate.git` at tag `v1.14.2`; run `git -C infrastructure/pigeon submodule update --init` if empty; treat it as a read-only reference and reuse its files/components wherever possible): Next.js App Router (`next ^16.3.0`), React `^19.1.0`, TypeScript, Tailwind v4 (`tailwindcss 4.3.3`), `lucide-react`, `next-themes`, `sonner`, `zod` (`zod/mini`). `next.config.mjs` uses `output: "standalone"`, `BASE_PATH`/`NEXT_PUBLIC_BASE_PATH`, `env.NEXT_PUBLIC_IFRAME_TARGET_ORIGIN` from `IFRAME_TARGET_ORIGIN`, `images: { unoptimized: true }`. `app/globals.css`: `@import 'tailwindcss'`, `@custom-variant dark (&:is(.dark *))`, `@theme inline` tokens (`--background`, `--foreground`, `--primary`, `--success`, `--radius`, …) + light/`.dark` HSL variables. `app/layout.tsx`: Inter via `next/font/google`, `ThemeProvider attribute="class" enableSystem`, `TooltipProvider`, `Toaster`. `components/ui/*`: Radix-based primitives (alert, badge, button, dialog, dropdown-menu, input, label, popover, select, tabs, tooltip, resizable, skeleton, sonner, switch, table, textarea, …).
- **NovaCrate mode routing:** `app/editor/[mode]/layout.tsx` has `generateStaticParams() { return [{ mode: "full" }, { mode: "iframe" }] }`; `app/editor/layout.tsx` extracts the mode segment; `components/providers/in-editor.tsx` renders `{mode === "iframe" && <IFrameMessenger />}`; `lib/hooks/hooks.ts` `useIsEmbedded()` checks `/editor/(full|iframe)/`. `lib/persistence/iframe/iframe-messages.ts` has `zod/mini` discriminated unions for incoming (`target: "novacrate"`) and outgoing (`source: "novacrate"`) messages; `components/iframe-messenger.tsx` validates `e.origin === targetOrigin` on incoming and posts with `getTargetOrigin()` (never `'*'`), sends `READY` once with `packageJson.version` and `messageInterfaceVersion: 1`.
- **Pigeon REST dependency ([[PIGEON-011-edo-bridge]]):** backlog. Planned endpoints (PIGEON-011-T06): `GET /api/v1/edo-bridge`, `POST /api/v1/edo-bridge/triggers/rdmo-getter`, `POST /api/v1/edo-bridge/triggers/fuseki`; bearer auth `PIGEON_API_TOKEN`; default port `8091`; RFC 9457 problem details; CORS allowlist. T01 DTO shapes: `EdoBridgeOverview`, `EdoOverviewGraph` (`overviewGraph`), `RegistrySnapshot`, `RegimoCoreImpulse`, `RdmoGetterResult`, `FusekiTriggerRequest` (`operation`, backup name/load path/dataset, `confirmDestructive`), `FusekiTriggerResult`; `FusekiOperation` includes `STATUS`, `PING`, `BACKUP`, `LIST_BACKUPS`, `RESTORE`, `LOAD`, `WIPE`.
- **Anchor contract:** `core/docs/edo-overview/edo-overview_v071.graphml` (4 top groups `edo`, `RDMO`, `Platform`, `Publication Object`; 57 nodes incl. 14 groups; 60 directed edges; node keys `category`/`notes`/`url`/`description`; edge keys `relation`/`url`/`description`; read-only). The app renders `overviewGraph` from the API, never parses the file itself.
- **Contract doc precedent:** `infrastructure/pigeon/docs/novacrate-iframe-contract.md` (created by PIGEON-012-T01) documents messages, origin validation, highlight/echo rules and degradation.
- **Repository caution:** `infrastructure/pigeon` is a nested git repository (`git@gitlab.kit.edu:kit/iai/it4edm/pigeon.git`); another agent is active there. Add files only; do not disturb unrelated work.

## Scope
1. **App scaffold** at `infrastructure/pigeon/bridge-ui/` (package name fixed here, e.g. `edo-bridge-ui`):
   - Next.js App Router + React 19 + TypeScript (strict) + Tailwind CSS v4; dependencies mirroring NovaCrate's relevant set (`lucide-react`, `next-themes`, `sonner`, `zod`, Radix primitives needed by the bridge sections); scripts for `dev`, `build`, `start`, `typecheck`, `test:unit`, `test:e2e`, lint. Reuse NovaCrate's own build/config scaffolding from `vendor/novacrate` where possible (`next.config.mjs`, `package.json` dependency versions/scripts, `.npmrc`, tsconfig/eslint settings) and record any deliberate deviation.
   - `next.config.mjs` with `output: "standalone"`, optional `BASE_PATH`/`NEXT_PUBLIC_BASE_PATH`, `env.NEXT_PUBLIC_IFRAME_TARGET_ORIGIN` from `IFRAME_TARGET_ORIGIN`, `images: { unoptimized: true }`.
   - `.env.example` documenting `IFRAME_TARGET_ORIGIN`, `BASE_PATH`, `PIGEON_API_BASE_URL` (default `http://localhost:8091`), server-only `PIGEON_API_TOKEN`, optional timeouts; a server-only config module that refuses to expose the token to the browser; app port convention documented (native dev `3010`, container `3000`).
2. **NovaCrate-parity design system built by reuse:** start from `app/globals.css` (Tailwind v4 import, `@custom-variant dark`, token theme + light/`.dark` variables, NovaCrate palette/radius), `app/layout.tsx` (Inter, `ThemeProvider`, `TooltipProvider`, `Toaster`), `components/ui/*` and the shared `cn` util in `vendor/novacrate` and reuse/adapt them directly instead of re-creating primitives; provide the primitives required by T02–T04 (alert, badge, button, card, dialog, dropdown-menu, input, label, select, skeleton, table, tabs, tooltip, sonner, switch as needed) and record any component that had to be written from scratch.
3. **Mode routing like NovaCrate:** `/bridge` standalone/full page and `/bridge/[mode]/...` routes with `generateStaticParams` returning `full` and `iframe` (e.g. `app/bridge/[mode]/page.tsx`, `app/bridge/[mode]/layout.tsx`); `useIsEmbedded()`-equivalent hook reading `/bridge/(full|iframe)/`; layout shell that hides navigation/sidebar in `iframe` mode; root `/bridge` redirects/serves full mode. Reusable BridgeShell/placeholder showing the four section slots so T02–T04 can slot in. Base this on NovaCrate's `app/editor/[mode]/layout.tsx`, `app/editor/layout.tsx`, `lib/hooks/hooks.ts` (`useIsEmbedded`) and provider layout from `vendor/novacrate`, reusing them where the route/shell semantics match.
4. **Bridge iFrame interface v1 schema + contract:**
   - Start from NovaCrate's `lib/persistence/iframe/iframe-messages.ts` and `components/iframe-messenger.tsx` in `vendor/novacrate` (zod/mini discriminated unions, explicit target origin, origin validation, `READY`-once) and reuse/adapt them for the bridge contract: `lib/iframe/iframe-messages.ts` (or equivalent) with zod discriminated unions for incoming `{ target: "edo-bridge", type: "LOAD_CONTEXT", context: string }`, `{ target: "edo-bridge", type: "UPDATE_CONTEXT", context: string }` and outgoing `{ source: "edo-bridge", type: "READY", bridgeVersion: string, messageInterfaceVersion: 1 }`, `{ source: "edo-bridge", type: "STATE_CHANGED", state: string }`.
   - Shared context/state TypeScript types and helpers: clean context/state serialization, transient-marker stripping, identical-echo suppression (mirroring the NovaCrate/Vue highlight/echo rules), target-origin resolution from `NEXT_PUBLIC_IFRAME_TARGET_ORIGIN` (fail loudly when missing in iframe mode).
   - Contract of record `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md` (mirroring `novacrate-iframe-contract.md`): messages table, JSON-string payload rule, origin/source validation, `READY` gating, mode/lockdown, context/state schema, default URLs/ports, build-time `IFRAME_TARGET_ORIGIN`, degradation and no-demo-data rule.
5. **Typed Pigeon REST BFF client:**
   - Server-side typed client and Next route handlers (BFF) that call Pigeon's `/api/v1/edo-bridge` endpoints with `PIGEON_API_BASE_URL` + bearer `PIGEON_API_TOKEN` (server only, never in browser bundles), bounded timeouts, response parsing against domain DTO types mirroring PIGEON-011-T01/T06, and RFC 9457 problem mapping to typed errors.
   - Explicit typed stubs/degraded results when `PIGEON_API_BASE_URL` is unset/unreachable: `available: false` + authoritative reason; never fabricated/demo production data.
   - Client methods needed by sections: `getOverview()` (overview anchor graph, communication model, impulses, trigger availability), `triggerRdmoGetter()`, `triggerFuseki(request)` (`confirmDestructive` gate surfaced), each returning typed available/unavailable/error results. Unit tests with mocked fetch; no real network.
6. **Shared bridge UI state:** context provider + hooks holding parent context (active project/crate/selection/highlight hints, clean JSON string) and bridge-owned state (active section, selected overview node, last trigger outcome) with a single `STATE_CHANGED` emission hook point for T05; focus/highlight input hook for T02–T04. No demo data seeded.
7. **Tests:** unit tests for message schemas, origin/target-origin resolution, context/state helpers (strip/echo), BFF client success/unavailable/problem mapping; typecheck, unit and `build` green without network/Docker/EDO; placeholder route tests for full/iframe modes. Reuse NovaCrate's test setup and iframe fixtures from `vendor/novacrate` (`jest.config.ts`, `app/test/iframe/page.test.tsx`, `tests/e2e/iframe-integration.test.ts`) where the bridge contract matches.

## Acceptance Criteria
- [ ] `infrastructure/pigeon/bridge-ui/` builds as a standalone Next.js app (typecheck + unit + `build` green) with NovaCrate-parity stack/design tokens/UI primitives/layout/fonts/theme/toasts.
- [ ] `/bridge` and `/bridge/[mode]` routes exist for `full` and `iframe` modes (static params), iframe mode shell has no navigation, and a `useIsEmbedded`-equivalent hook is available to T02–T06.
- [ ] `lib/iframe/iframe-messages.ts` defines zod discriminated unions and shared helpers for `READY`, `STATE_CHANGED`, `LOAD_CONTEXT`, `UPDATE_CONTEXT` with JSON-string payloads, strict origin handling and explicit target origin (no wildcard); `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md` documents the full v1 contract.
- [ ] Typed server-side BFF client/route handlers target `GET /api/v1/edo-bridge`, `POST /api/v1/edo-bridge/triggers/rdmo-getter`, `POST /api/v1/edo-bridge/triggers/fuseki` with server-only `PIGEON_API_TOKEN`, bounded timeouts, problem mapping, and explicit unavailable stubs; browser bundles contain no token.
- [ ] Shared context/state provider + types expose selection/highlight hooks for T02–T04 and a `STATE_CHANGED` emission hook for T05; no demo/fabricated production data.
- [ ] `.env.example` and app README/config notes document env vars, ports (`3010` dev / `3000` container), `IFRAME_TARGET_ORIGIN` default `http://localhost:5173` and run commands.
- [ ] NovaCrate source from the pinned `infrastructure/pigeon/vendor/novacrate` submodule is reused wherever possible (build/config scaffolding, design tokens and UI primitives, mode routing/`useIsEmbedded`, iframe message schema and messenger, test harness); any re-implementation is recorded here with the reason.
- [ ] Parallel contract maintained: T02–T06 files not created/edited beyond placeholder slots; changes to shared contracts after T01 must be coordinated and recorded in this card.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-013-edo-bridge-iframe-app]]
- **Depends on:** none for the scaffold; PIGEON-011 REST contract ([[PIGEON-011-T01-edo-bridge-contract-foundation]], [[PIGEON-011-T06-edo-bridge-rest-api]]) is mirrored as DTO types and stubbed until it lands.
- **Feeds:** [[PIGEON-013-T02-bridge-overview-anchor-ui]], [[PIGEON-013-T03-bridge-communication-model-impulses-ui]], [[PIGEON-013-T04-bridge-triggers-ui]], [[PIGEON-013-T05-bridge-iframe-messenger-context]], [[PIGEON-013-T06-edo-vue-bridge-embed]], [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** new `infrastructure/pigeon/bridge-ui/` scaffold (package/config/app shell/design system/ui primitives/iframe schema/shared state/BFF client/stubs/unit tests) and new `infrastructure/pigeon/docs/edo-bridge-iframe-contract.md`.
- **References:** NovaCrate `v1.14.2` — pinned git submodule `infrastructure/pigeon/vendor/novacrate` (`https://github.com/kit-data-manager/NovaCrate.git`, tag `v1.14.2`; `git -C infrastructure/pigeon submodule update --init`, keep read-only and reuse components directly where possible) — `next.config.mjs`, `package.json`, `Dockerfile`, `app/layout.tsx`, `app/globals.css`, `app/editor/[mode]/layout.tsx`, `app/editor/layout.tsx`, `components/providers/{in-editor,persistence-provider}.tsx`, `components/iframe-messenger.tsx`, `lib/persistence/iframe/iframe-messages.ts`, `lib/hooks/hooks.ts`, `components/ui/*`, `jest.config.ts`, `app/test/iframe/page.test.tsx`, `tests/e2e/iframe-integration.test.ts`; `infrastructure/pigeon/docs/novacrate-iframe-contract.md`; [[PIGEON-011-edo-bridge]] / [[PIGEON-011-T01-edo-bridge-contract-foundation]] / [[PIGEON-011-T06-edo-bridge-rest-api]]; `core/docs/edo-overview/edo-overview_v071.graphml`; `core/docs/edo-overview/edo-overview_v071-component-mapping.md`; `infrastructure/pigeon/README.md` / `.env.example`; root `docker-compose.yml` `novacrate` service.
- **Validation partner:** all of T02–T06 consume this contract; T07 finalises docs/deployment and runs the integration gate.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-013-edo-bridge-iframe-app]].
- *2026-12-19 (reuse):* NovaCrate `v1.14.2` is pinned as the `infrastructure/pigeon/vendor/novacrate` git submodule; reuse its software components wherever possible and record deviations.
