---
id: "PIGEON-002 — Config, credentials & boundary hygiene: truthful configuration and legacy retirement (Phase 1)"
type: task
priority: high
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 1)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - config
  - security
  - legacy
  - phase-1
---

> **Trigger:** Phase 1 boundary hygiene ([[Pigeon Context Map]] §6–§7, [[Pigeon DDD]] §1.4): configuration in `infrastructure/pigeon` does not match the real stack (stale RDMO URL, tracked dev token, hardcoded NovaCrate URL), a legacy `service/` package bypasses the ports, and `docs/interfaces.md` still describes a Neo4j target.

# [[PIGEON-002-config-credentials-hygiene]] — Config, credentials & boundary hygiene (Phase 1)

## Business Context
> **As a** Pigeon maintainer
> **I want** all environment-specific configuration and secrets outside the tracked sources, real service URLs, and the legacy integration path retired
> **So that** Pigeon runs reproducibly against the real EDO stack, no secret leaks through git, and only the ACL-protected ports remain as integration path.

## Current state (verified 2026-12-19, code at `ffc4058`)
- `infrastructure/pigeon/src/main/resources/application.properties`: `pigeon.rdmo.base-url=http://localhost:8484` (stale — RDMO runs on `:8000`), a tracked dev RDMO token (never reproduce it in docs, cards, tests or commits), `pigeon.oep.base-url=https://openenergy-platform.org`, `pigeon.oep.api-token=your_oep_token_here`, `server.port= 8081` (collides with the Confluent Schema Registry in root `docker-compose.yml`), `spring.main.web-application-type=none` (global), logging configuration.
- `MainController.setupNova()` loads `https://kit.edu` and pushes `postMessage({target:'novacrate', type:'LOAD_CRATE', metadata:…})`; the NovaCrate URL is not configurable.
- Legacy `service/` package: `RDMOService`, `service/orkg/OrkgRestApiQuery`, `oep/OpenAPI.yaml`, `http-client.private.env.json` — a second integration path that bypasses ports/ACL.
- `model/CrateProject` (`saveAsRoCrate`) duplicates `RoCrate`/`Project`.
- `docs/interfaces.md` still sketches a Neo4j "Internal Knowledge Graph" and EDO-Core orchestration.
- Tests: only `FetchProjectsUseCaseTest`.

## Scope
1. **Configuration & secrets via environment.** Move environment-specific values out of tracked properties into environment / gitignored `.env`, with documented property names and defaults: RDMO base URL (default `http://localhost:8000`), RDMO API token, OEP base URL, OEP API token, NovaCrate URL. Spring relaxed binding applies; document the exact environment-variable names (e.g. `PIGEON_RDMO_BASE_URL`) in the README and verify them in a test. Required values missing → clear startup message or explicit degraded behaviour. The repository owner rotates the leaked dev token outside the repo.
2. **NovaCrate URL configurable.** Property (`pigeon.novacrate.url`, default from compose `http://localhost:3000`, documented and overridable); remove the hardcoded `https://kit.edu` load.
3. **Retire the legacy path.** Delete `service/` (`RDMOService`, `OrkgRestApiQuery`, `oep/OpenAPI.yaml`, `http-client.private.env.json`) after verifying no caller remains; delete/retire `model/CrateProject`; confirm no code path reaches RDMO/OEP outside the ports.
4. **Docs alignment.** Rewrite or mark as historical `docs/interfaces.md`; update `infrastructure/pigeon/README.md` to describe the current architecture (ports/use cases, config).
5. **Tests.** Add offline unit tests for mappers, validator, serializer and adapters where feasible; configuration binding tests.
6. **Keep the desktop working.** `mvn javafx:run` still starts and behaves as before.

## Done Means…
- No secret or machine-specific URL in tracked files; documented env/`.env` contract; `.env` gitignored.
- RDMO base URL correct; NovaCrate URL configurable; legacy `service/` and `CrateProject` gone without dangling references.
- Documentation no longer presents the Neo4j target as current.
- Mappers, validator and serializer are unit-tested; build green.

## Notes / Decisions
- **Never copy the tracked dev RDMO token** into documentation, cards, tests or commits.
- **Boundary with [[PIGEON-001-headless-rest-backend]]:** REST-facing config (API port/host, API token, CORS, web application type, Maven profile `headless`) belongs to PIGEON-001; RDMO/OEP/NovaCrate configuration and legacy retirement belong here.
- **Decision (2026-12-19):** Pigeon is an out-of-band operator and runs independently of any other EDO part ([[Pigeon Context Map]] §9 decision 4); configuration must not create startup dependencies on EDO services.
- **Decision (2026-12-19):** NovaCrate integration is an embedded WebView with edits returned over NovaCrate's iFrame interface ([[Pigeon Context Map]] §9 decision 8); the URL wiring is prepared here, the iFrame round-trip is Phase 4.

## Outcome (2026-12-19)
- Delivered in `infrastructure/pigeon` at commit `71a4f6f`: `.env.example` added and `.env`/`.env.local`/`.env.*.local` gitignored; all environment-specific values exposed via `${...}` placeholders in `application.properties` (RDMO base URL/token, OEP URL/token, NovaCrate URL); the legacy `service/` package and `model/CrateProject` removed; `docs/interfaces.md` marked historical; `docs/openapi.yaml` added; mapper/serializer/validator/adapter/client tests (`RdmoProjectMapperTest`, `RoCrateSerializerTest`, `RoCrateValidatorTest`, `RoCrateMapperTest`, `RdmoApiClientTest`, `OpenEnergyPlatformClientTest`, `FetchProjectsUseCaseTest`).

## Traceability
- [[Pigeon Context Map]] §6 (rows Project Capture, RO-Crate Curation, Desktop Shell, Config & Credentials), §7 Phase 1, §9 decisions 4 & 8 · [[Pigeon DDD]] §1.4 (config hygiene, legacy `service/`, `CrateProject`, docs).
- Cards: [[PIGEON-001-headless-rest-backend]], [[PIGEON-007-steward-workflow-first-slice]], [[FEAT-005-novacrate-editing]].
- Code: `infrastructure/pigeon/src/main/resources/application.properties`, `presentation/MainController.java`, `service/`, `model/CrateProject.java`, `docs/interfaces.md`.
