---
id: "PIGEON-001 — Headless REST backend: wire PigeonServerApplication as the client API (Phase 1)"
type: task
priority: high
assignee: "@me"
status: backlog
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
1. **Wire an explicit headless mode.** Keep the desktop default (`mvn javafx:run` / `PigeonLauncher`) unchanged. Add a headless entry — a Maven profile (e.g. `-Pheadless` with `spring-boot.run.main-class=edu.kit.iai.infrastructure.PigeonServerApplication` and `spring-boot.run.arguments=--spring.main.web-application-type=servlet`) or a dedicated launcher class (`PigeonHeadlessLauncher` setting `WebApplicationType.SERVLET`). Document the exact command; target: `mvn spring-boot:run` starts the headless API after wiring.
2. **Move the web-type override.** Remove `spring.main.web-application-type=none` from global `application.properties` into desktop-specific configuration/launcher, so the headless mode is a servlet web application (embedded Tomcat) and the desktop stays standalone.
3. **Resolve the port conflict.** Make the server port configurable via property/environment (`PIGEON_API_PORT` / `SERVER_PORT`); default outside reserved ports (not `8081`; avoid `8080`, `8090`, `3000`); document the chosen default and any compose changes.
4. **REST API surface (same use cases as desktop, no domain logic in controllers).**
   - Keep/verify `GET /api/projects`.
   - Add the minimal client-useful endpoints for existing desktop use cases (`LoadProjectUseCase`, `PublishProjectUseCase`) and a health/status endpoint; define the baseline contract (paths, JSON, error mapping).
   - Later phases (2–3) add Runtime Control / Exporter Admin / Steward Workflow endpoints on the same ports/use cases; this card provides the wiring and extension point.
5. **Security & configuration.** Move secrets out of tracked properties (env/`.env`); make CORS configurable (not hardcoded to `http://localhost:5173`); decide and document authentication for non-local clients (e.g. bearer/API key). Pigeon stays out-of-band: the REST API joins no bus and does not require socket-ux or any other EDO part.
6. **Tests & docs.** Headless Spring context test; HTTP test for `GET /api/projects` and health; config/port test. Document headless command, env vars, endpoint contract, auth/CORS in `infrastructure/pigeon/README.md` / `docs/`; align or mark as historical the legacy `docs/interfaces.md`.

## Done Means…
- Documented headless invocation (`mvn spring-boot:run` via profile/launcher) starts the HTTP server on a configurable non-conflicting port; `mvn javafx:run` desktop remains unchanged.
- `GET /api/projects` and a health/status endpoint answer over HTTP through the existing use cases; baseline API contract is documented and tested.
- No hardcoded token, configurable CORS, auth decision documented.
- Pigeon still runs independently of socket-ux and any other EDO part; out-of-band.
- `infrastructure/pigeon/README.md` / docs updated with headless usage and configuration.

## Notes / Decisions
- **Decision (2026-12-19, [[Pigeon Context Map]] §9 #9):** REST backend scope approved — headless REST backend as a first-class API for other clients; implementation pending Phase 1.
- **Decision (2026-12-19, §9 #4):** Pigeon is an out-of-band operator and runs independently of socket-ux and any other EDO part; the REST API must not introduce a startup dependency on EDO components.
- Coordinate with the rest of Phase 1 (config hygiene: stale RDMO URL, secrets, port conflict).
- Open implementation details are listed in [[Pigeon Context Map]] §9: launcher/profile choice, port allocation, REST surface beyond `GET /api/projects`, authentication/CORS for non-local clients.
- Never copy the hardcoded RDMO token from `application.properties` into documentation, tests or commits.

## Traceability
- [[Pigeon Context Map]] §2 row 7, §6 row 7, §7 Phase 1, §9 decisions 4 & 9 · [[Pigeon DDD]] §1.2 (composition root), §1.4 (headless gap), §2 (advantage 2) · `projecting_spaces/PIGEON/README.md` decisions 2 & 7.
- Code: `infrastructure/pigeon/pom.xml`, `src/main/resources/application.properties`, `src/main/java/edu/kit/iai/infrastructure/PigeonServerApplication.java`, `presentation/rest/ProjectApiController.java`, `edu.kit.iai.PigeonLauncher`, `edu.kit.iai.PigeonApplication`, root `docker-compose.yml`.
- Related EDO cards (REST adapters will delegate to these via ports, facade first): [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
