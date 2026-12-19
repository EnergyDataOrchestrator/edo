---
id: "PIGEON-012-T02 — NovaCrate embed configuration and availability adapter (normalisation, origin, out-of-band probe)"
type: task
priority: high
assignee: "@me"
status: done
story: "[[PIGEON-012-novacrate-ro-crate-display]]"
feature: "[[FEAT-005-novacrate-editing]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3–4)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/012
  - novacrate
  - availability
  - config
  - adapter
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-012-novacrate-ro-crate-display]]. Runs in parallel with T03–T05 after T01; write scope is the new `infrastructure/novacrate` adapter package and its tests only.

# [[PIGEON-012-T02-novacrate-availability-embed-config]] — NovaCrate embed config and availability adapter

## Business Context
> **As a** Pigeon user / maintainer
> **I want** Pigeon to resolve the exact NovaCrate iframe URL, origin and external editor URL from configuration, and probe out-of-band whether a real NovaCrate instance is running, with a clear reason when it is not
> **So that** the desktop and REST surfaces can embed the running instance reliably and degrade explicitly when NovaCrate is absent — without blocking Pigeon startup or faking a crate display.

## Current state (verified 2026-12-19, code)
- T01 defines `NovaCrateEmbedDescriptor`, `NovaCrateAvailability`, `NovaCrateEmbedPort.resolve()`, `GetNovaCrateEmbedUseCase`, URL normalisation rules and `AppConfig.NovaCrate` keys (`url` default `http://localhost:3000/editor/iframe/entities`, `probeTimeoutMs`, optional `parentOrigin`); no adapter exists yet.
- Vue default configured URL: `frontend/vue-frontend/src/lib/settings.ts` `http://localhost:3000/editor/iframe/entities`; external editor URL is derived by replacing `/editor/iframe.*` with `/editor` (`TheEditor.vue` `openExternal`).
- Root `docker-compose.yml` exposes self-hosted NovaCrate on host port `3000` (build `kit-data-manager/NovaCrate#v1.14.2`, `IFRAME_TARGET_ORIGIN: "http://localhost:5173"`); the official hosted instance disables iframe integration.
- Pigeon is out-of-band and must start without NovaCrate ([[Pigeon Context Map]] §9 decision 4); the adapter must use short timeouts and no auth/state mutation; callers (T03/T04/T05) ensure probes do not run on the JavaFX Application Thread.

## Scope
1. **Adapter (`edu.kit.iai.infrastructure.novacrate.NovaCrateEmbedAdapter` or similar) implementing `NovaCrateEmbedPort`:**
   - Inject/read `AppConfig.NovaCrate`; normalize the configured URL using T01 rules (bare `http://localhost:3000` → `http://localhost:3000/editor/iframe/entities`; explicit path preserved; derive crate origin and external editor URL; propagate optional `parentOrigin`).
   - Bounded out-of-band HTTP availability probe with the configured timeout (connection + request timeout; no retries that multiply the timeout; no auth; no mutation): perform a GET (or documented equivalent) against the normalized iframe URL/origin, treat a 2xx response as available, and classify unreachable/timeout/DNS/HTTP non-2xx/malformed URL as unavailable with a structured, human-readable reason naming the probed URL and failure kind. Configuration reaches the adapter already validated by the existing fail-fast startup validation (`AppConfig`/`AppConfigTest.shouldFailFastOnBlankNovaCrateUrl`); malformed input passed directly to the adapter defensively returns `available=false` + loud reason (adapter never throws), without changing startup behaviour.
   - Never silently substitute defaults or report available without a successful probe; never infer availability from a cached value without clearly marking/expiring it (keep it simple: probe per `resolve()`; document).
   - Adapter is synchronous with a hard bound; document that callers must invoke it off the JavaFX Application Thread.
2. **Tests (`src/test/java/edu/kit/iai/infrastructure/novacrate/`):**
   - URL normalisation/origin/external-URL cases (bare origin, explicit iframe path, trailing slash, invalid/blank URL, custom port, optional parent origin).
   - Availability cases using a local JDK `HttpServer` bound to loopback ephemeral port: 200 available, non-2xx unavailable (status in reason), connection refused/unreachable, timeout (slow handler exceeding configured timeout), invalid config reason; assert adapter never throws for absent/unreachable instance and always returns a reason; assert probe stays within the timeout bound.
   - No external network, Docker or running NovaCrate required; tests deterministic and fast.
3. **Boundary:** no edits to T01 types/config, no UI/REST files, no changes to `MainController`/FXML/adapters; no HTTP calls into EDO/socket-ux; no mutation.

## Acceptance Criteria
- [x] `NovaCrateEmbedAdapter` implements `NovaCrateEmbedPort` using T01 domain types/config and satisfies the normalisation/origin/external-URL contract.
- [x] Out-of-band probe is bounded, explicit and safe: reachable → available; absent/unreachable/timeout/non-2xx → `available=false` with a loud reason; malformed input defensively unavailable; adapter never throws and existing configured-URL fail-fast startup validation is unchanged.
- [x] Tests with a local stub HTTP server cover happy/unavailable/timeout/error cases and normalisation; no Docker/external network needed.
- [x] Parallel contract maintained: only the new `infrastructure/novacrate` package and its tests are changed; T01 files are not modified.
- [x] `mvn -o -q -f infrastructure/pigeon/pom.xml test` is green.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-012-novacrate-ro-crate-display]]
- **Feature / branch:** [[FEAT-005-novacrate-editing]]
- **Depends on:** [[PIGEON-012-T01-novacrate-display-contract-foundation]].
- **Feeds:** [[PIGEON-012-T03-novacrate-webview-bridge-host]], [[PIGEON-012-T04-desktop-crate-display-integration]], [[PIGEON-012-T05-novacrate-embed-rest-descriptor]], [[PIGEON-012-T06-novacrate-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** new `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/novacrate/**` (adapter and any small helper), new tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/infrastructure/novacrate/**`.
- **References:** T01 `NovaCrateEmbedDescriptor`/`NovaCrateAvailability`/`NovaCrateEmbedPort`, `AppConfig.NovaCrate`, `application.properties` NovaCrate keys, `frontend/vue-frontend/src/lib/settings.ts`, `frontend/vue-frontend/src/components/TheEditor.vue` (`openExternal`), root `docker-compose.yml` `novacrate` service, existing adapter patterns under `infrastructure/` (e.g. `PythonBridge*Adapter`, `RdmoApiClient` HTTP style), [[Pigeon Context Map]] §9 decisions 4, 13.
- **Validation partner:** T03/T04/T05 consume the descriptor; T06 records live smoke and docs. If T01's normalisation rules are ambiguous, escalate to the T01 owner rather than diverging.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-012-novacrate-ro-crate-display]].
- *2026-12-19 — implemented:* `infrastructure/novacrate/NovaCrateEmbedAdapter.java` (`@Component implements NovaCrateEmbedPort`; `@Autowired NovaCrateEmbedAdapter(AppConfig)` reads `AppConfig.NovaCrate` and creates a `JdkHttpFetcher` whose connect timeout equals the effective probe timeout; package-private test constructor `(HttpFetcher, String configuredUrl, String parentOrigin, Duration probeTimeout, Clock)`). `resolve()` normalises via T01 (`normalizeIframeUrl`/`normalizeParentOrigin`); invalid configured URL or invalid parent origin returns `NovaCrateEmbedDescriptor.invalid(...)` with an explicit `available=false` reason and never calls the fetcher. Otherwise one bounded `GET` on the normalized iframe URL (`Accept: text/html,application/xhtml+xml,*/*;q=0.8`, no auth, `Redirect.NEVER`): 2xx → `NovaCrateAvailability.available(iframeUrl, checkedAt)`; non-2xx/timeout/connect-refused/DNS/IO/runtime/interruption/null response → `unavailable` with reason naming the probed URL; probes on every call (no cache); never throws for absence/unreachability/malformed input; `checkedAt` is ISO-8601 from `Clock`.
  - `NovaCrateEmbedAdapterTest`: 14 offline tests with loopback JDK `HttpServer` (bare-origin normalisation, explicit path + parent-origin propagation, 503 non-2xx, 302 redirect not followed, connection refused, bounded slow-response timeout, malformed/blank URL without fetch, invalid parent origin without fetch, null response, timeout argument + non-positive default fallback, IO/runtime failure, interrupt-flag restoration). All green; no Docker/external network.
