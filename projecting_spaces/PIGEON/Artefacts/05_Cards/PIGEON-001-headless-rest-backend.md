---
id: "PIGEON-001 — Headless REST backend: wire PigeonServerApplication as the client API (Phase 1)"
type: task
priority: high
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 1)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - rest
  - api
  - phase-1
---

> **Trigger:** user decision 2026-12-19 ([[Pigeon Context Map]] §9 decision 9): *"REST backend scope — approved"*. Pigeon gets a headless REST backend as a first-class API for other clients, built on the same use cases as the desktop shell. Today `mvn spring-boot:run` launches the JavaFX desktop (`mainClass=PigeonLauncher`) and `spring.main.web-application-type=none` is set globally; `PigeonServerApplication` and `ProjectApiController` exist but the REST server is not wired.

# [[PIGEON-001-headless-rest-backend]] — Headless REST backend (Phase 1)

## Business Context
> **As a** maintainer of Pigeon and its client integrations
> **I want** `PigeonServerApplication` to run as a headless HTTP API on demand
> **So that** other clients (automation, scripts, other UIs, socket integrations) can use the same use cases as the desktop shell out-of-band, without requiring JavaFX or the desktop window.

## Current state (verified 2026-12-19, code at `ffc4058`)
- `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/PigeonServerApplication.java`: `@SpringBootApplication`, `@EnableConfigurationProperties`, `@ComponentScan("edu.kit.iai")`; `main` calls `SpringApplication.run(PigeonServerApplication.class, args)`.
- `infrastructure/pigeon/pom.xml`: `javafx-maven-plugin` `mainClass=edu.kit.iai.PigeonApplication`; `spring-boot-maven-plugin` `mainClass=edu.kit.iai.PigeonLauncher` (JavaFX launcher).
- `infrastructure/pigeon/src/main/resources/application.properties`: `server.port= 8081`; `spring.main.web-application-type=none` globally; stale `pigeon.rdmo.base-url=http://localhost:8484`; hardcoded dev RDMO token (do not copy into docs or logs).
- `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/rest/ProjectApiController.java`: `@RestController @RequestMapping("/api")`, `GET /api/projects` delegating to `FetchProjectsUseCase`; `@CrossOrigin(origins = "http://localhost:5173")` hardcoded.
- Root `docker-compose.yml`: Confluent Schema Registry maps `8081:8081` — port collision; other stack ports include socket-ux `8090`, NovaCrate `3000`, Kafka `9092`.

## Scope
1. **Wire the explicit headless launcher.** Keep the desktop default (`mvn javafx:run` / `PigeonLauncher`) unchanged. Add the Maven profile `headless` (`mvn spring-boot:run -Pheadless`) setting `spring-boot.run.main-class=edu.kit.iai.infrastructure.PigeonServerApplication`; headless runs as a servlet web application (`spring.main.web-application-type=servlet`), desktop stays standalone. Document the exact commands.
2. **Move the web-type override.** Drop `spring.main.web-application-type=none` from global `application.properties`; the desktop `PigeonApplication` pins `WebApplicationType.NONE` in code (or desktop-only properties); the headless profile selects the servlet web application.
3. **Resolve the port conflict (closed by §9 decision 13).** `pigeon.api.port` / `PIGEON_API_PORT`, default `8091`; `pigeon.api.host` / `PIGEON_API_HOST`, default `127.0.0.1`; fail fast with a clear error if binding fails. Do not default to `8081` (Schema Registry) or other reserved ports (`8090`, `8095`, `3000`, `3031`, `9092`, `8080`).
4. **REST API surface (`/api/v1`, same use cases as desktop, no domain logic in controllers — §9 decision 13).**
   - `GET /api/v1/health` → 200 `{status, version, timestamp}` (unauthenticated, no EDO dependency).
   - `GET /api/v1/projects` (`FetchProjectsUseCase`); keep `GET /api/projects` as a deprecated read-only alias in Phase 1.
   - `GET /api/v1/projects/{id}/crate` (`LoadProjectUseCase`, RO-Crate JSON-LD; 404 when unknown).
   - `POST /api/v1/projects/{id}/publish` with the RO-Crate JSON-LD draft (`PublishProjectUseCase`; 200 `PublicationResult`, 422 domain/validation failure, 502 upstream transport failure).
   - Errors as RFC 9457 problem details (`application/problem+json`); `ProjectNotFoundException` → 404, `RdmoApiException` → 502, malformed body → 400.
   - Later phases add Runtime Control / Exporter Admin / Steward Workflow endpoints under the same rules; this card provides the wiring and extension point.
5. **Security & configuration (REST-facing).** Auth: `Authorization: Bearer <token>` against `pigeon.api.token` (env `PIGEON_API_TOKEN`), health exempt; no token on loopback disables auth with a warning; non-loopback binding without a token refuses to start. CORS: `pigeon.api.cors-origins` (env `PIGEON_API_CORS_ORIGINS`), comma-separated allowlist, default empty; remove the hardcoded `@CrossOrigin`. Never store the token in tracked properties. Pigeon stays out-of-band: the REST API joins no bus and does not require socket-ux or any other EDO part. (RDMO/OEP/NovaCrate config and legacy retirement are covered by [[PIGEON-002-config-credentials-hygiene]].)
6. **Tests & docs.** Headless Spring context test; HTTP test for `GET /api/projects` and health; config/port test. Document headless command, env vars, endpoint contract, auth/CORS in `infrastructure/pigeon/README.md` / `docs/`; align or mark as historical the legacy `docs/interfaces.md`.

## Done Means…
- Documented headless invocation (`mvn spring-boot:run -Pheadless`) starts the HTTP server on `pigeon.api.port` (default `8091`, default host `127.0.0.1`); `mvn javafx:run` desktop remains unchanged.
- `/api/v1/health`, `/api/v1/projects`, `/api/v1/projects/{id}/crate` and `/api/v1/projects/{id}/publish` answer over HTTP through the existing use cases; `GET /api/projects` still answers as deprecated alias; baseline API contract (OpenAPI) is documented and tested.
- Bearer-token auth (health exempt), configurable CORS, no hardcoded token; behaviour on loopback vs non-loopback matches decision 13.
- Pigeon still runs independently of socket-ux and any other EDO part; out-of-band.
- `infrastructure/pigeon/README.md` / docs updated with headless usage and configuration.

## Notes / Decisions
- **Decision (2026-12-19, [[Pigeon Context Map]] §9 #9):** REST backend scope approved — headless REST backend as a first-class API for other clients; implementation pending Phase 1.
- **Decision (2026-12-19, §9 #4):** Pigeon is an out-of-band operator and runs independently of socket-ux and any other EDO part; the REST API must not introduce a startup dependency on EDO components.
- Coordinate with the rest of Phase 1 (config hygiene: stale RDMO URL, secrets, port conflict).
- Design details closed by [[Pigeon Context Map]] §9 decision 13 (surface, auth, CORS, port, launcher).
- Coordinate with [[PIGEON-002-config-credentials-hygiene]] for RDMO/OEP/NovaCrate configuration and legacy retirement.
- Never copy the hardcoded RDMO token from `application.properties` into documentation, tests or commits.

## Outcome (2026-12-19)
- Delivered in `infrastructure/pigeon` at commit `71a4f6f` (`feat(pigeon): implement Phase 1-2 cards PIGEON-001..005`, 286 offline tests green): Maven profile `headless` launching `edu.kit.iai.infrastructure.PigeonServerApplication`; `spring.main.web-application-type` pinned per launch (desktop stays `NONE`); `pigeon.api.{host,port,token,cors-origins}` with defaults `127.0.0.1` / `8091`; REST controllers under `presentation/rest/` (`HealthController`, `ProjectApiController`, `RuntimeApiController`, `StatusApiController`, `ExporterApiController`, `VariantApiController`) plus `ApiAuthFilter`, `ApiExceptionHandler`, `ApiProblems`, `ApiWebConfiguration`; `docs/openapi.yaml`. Tests include `HeadlessServerHttpTest`, `RestApiIntegrationTest`, `RestApiLoopbackWithoutTokenTest`, `WebApplicationTypeTest`.

## Traceability
- [[Pigeon Context Map]] §2 row 7, §6 row 7, §7 Phase 1, §9 decisions 4 & 9 · [[Pigeon DDD]] §1.2 (composition root), §1.4 (headless gap), §2 (advantage 2) · `projecting_spaces/PIGEON/README.md` decisions 2 & 7.
- Code: `infrastructure/pigeon/pom.xml`, `src/main/resources/application.properties`, `src/main/java/edu/kit/iai/infrastructure/PigeonServerApplication.java`, `presentation/rest/ProjectApiController.java`, `edu.kit.iai.PigeonLauncher`, `edu.kit.iai.PigeonApplication`, root `docker-compose.yml`.
- Related EDO cards (REST adapters will delegate to these via ports, facade first): [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
