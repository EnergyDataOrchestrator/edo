---
id: "PIGEON-006-T01 — Transformation registry facade over rdmo-steward discovery"
type: task
priority: high
assignee: "@me"
status: done
story: "[[PIGEON-006-steward-workflow-model]]"
feature: "[[FEAT-015-transformation-registry]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/006
  - transformation
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete the mid-way
> transformation slice towards [[PIGEON-006-steward-workflow-model]].

# [[PIGEON-006-T01-transformation-registry-facade]] — Transformation registry facade

## Business Context
> **As a** data steward / Pigeon maintainer
> **I want** Pigeon to list every transformation discovered by `rdmo-steward`, with its
> implementation kind (`linkml-map` / `java-class`) and loud spec errors
> **So that** steps 06/07 (and the mid-way transformation slice of
> [[PIGEON-006-steward-workflow-model]]) show authoritative registry state without
> Pigeon re-implementing discovery.

## Current state (verified 2026-12-19, code)
- **Authoritative registry:** `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transform_registry.py`
  — `discover(roots) -> DiscoveryResult(specs, errors)`;
  `TransformSpec(path, id, title, source_schema, target_schema, class_count, kind, java_class)`;
  `SpecError(path, reason)`; `DiscoveryResult.render()`;
  `VALID_KINDS = ("linkml-map", "java-class")`; `ROOTS_ENV_VAR = "EDO_TRANSFORMATIONS_ROOTS"`;
  `default_roots()` scans `schema/transformations` (anchored to the monorepo root when
  CWD-relative lookup fails) plus `EDO_TRANSFORMATIONS_ROOTS`. A malformed spec is a
  loud `SpecError`, never silently dropped.
- **Convention:** `schema/transformations/README.md` — folder layout, discovery
  contract, current transformations.
- **Pigeon has no transformation code yet.** Precedent to mirror in
  `infrastructure/pigeon`:
  - `application/ports/ExporterAdminPort.java` with typed exceptions
    (`ExporterAdminUnavailableException`, `ExporterAdminException`, …).
  - `infrastructure/exporters/PythonBridgeExporterAdminAdapter.java` — a bundled
    classpath Python bridge (`resources/exporters/rdmo_steward_bridge.py`) that
    imports the library API and prints exactly one JSON object; failures are
    structured `{"ok": false, "error": {"kind": ..., "message": ...}}`.
  - `domain/ExporterSnapshot.java` (available / reason / items), `ExporterInfo.java`.
  - `infrastructure/AppConfig.java` (`Exporters` settings via
    `PIGEON_EXPORTERS_PYTHON`, `PIGEON_EXPORTERS_RDMO_APP`,
    `PIGEON_EXPORTERS_UV`, `PIGEON_EXPORTERS_TIMEOUT_SECONDS`).
  - `presentation/rest/ExporterApiController.java` (`@RequestMapping("/api/v1/exporters")`,
    `GET` list, `POST …/{id}/install|remove|verify`), `ApiExceptionHandler` /
    `ApiProblems` (RFC 9457), `ApiAuthFilter`; degraded list returns HTTP 200 with
    `available: false` and a reason.

## Scope
1. **Port** `TransformationRegistryPort` in `application/ports`:
   - `TransformationSnapshot list()` — later tasks extend this port with detail/verify/demo
     operations.
   - Typed exceptions mirroring the exporter admin family (e.g.
     `TransformationAdminException`, `TransformationUnavailableException`).
   - `TransformationSnapshot` records: `available`, `reason`, `List<TransformationSpecInfo> specs`,
     `List<TransformationSpecErrorInfo> errors`, `List<String> scannedRoots` (optional).
   - `TransformationSpecInfo`: `key` (folder/file key), `id`, `title`, `kind`
     (`linkml-map` | `java-class`), `sourceSchema`, `targetSchema`, `classCount`,
     `javaClass` (empty for linkml-map), `path` (absolute path from discovery).
   - `TransformationSpecErrorInfo`: `path`, `reason`.
2. **Adapter** `PythonBridgeTransformationRegistryAdapter` (package
   `edu.kit.iai.infrastructure.transformations`) plus classpath resource
   `resources/transformations/rdmo_steward_transformations_bridge.py`:
   - imports `rdmo_steward.transform_registry`, calls `discover(roots)`, prints one
     JSON object (`ok`, specs, errors, scanned roots); maps `SpecError` loudly; never
     parses map YAML in Java.
   - Configuration via `AppConfig` (`pigeon.transformations.*`, env
     `PIGEON_TRANSFORMATIONS_PYTHON`, `PIGEON_TRANSFORMATIONS_EDO_ROOT`,
     `PIGEON_TRANSFORMATIONS_ROOTS`, `PIGEON_TRANSFORMATIONS_TIMEOUT_SECONDS`), default
     roots `schema/transformations` under the EDO repo root plus any roots passed /
     in `EDO_TRANSFORMATIONS_ROOTS`. Follows the exporter-admin config logging/validation
     style.
   - Bridge puts the checkout source dir (`components/socket-rdmo/rdmo-steward/src`) at
     the front of `sys.path` when `--edo-root` is given (same as
     `rdmo_steward_bridge.py`), and captures library stdout so stdout carries exactly
     one JSON object.
3. **Degradation:** missing/blank Python command, unstartable process, unimportable
   `rdmo_steward`, missing monorepo/tree, timeout → `TransformationSnapshot` with
   `available: false` and an explicit reason on `list()` (never throw, Pigeon starts).
   Malformed specs found by `discover` remain in the snapshot as loud `errors`.
4. **Use case** `ListTransformationsUseCase`; **REST**
   `TransformationApiController` with `GET /api/v1/transformations` (decision 13
   baseline: auth, problem details, degraded HTTP 200 with `available: false`).
5. **Tests:** use-case tests, adapter contract tests with fixed JSON fixtures and
   failure modes (bridge error JSON, non-JSON output, missing Python, timeout), REST
   integration test; existing tests stay green.

## Acceptance Criteria
- [x] `GET /api/v1/transformations` returns every spec discovered by
      `rdmo_steward.transform_registry`, including `kind` (verbatim `linkml-map` /
      `java-class`), `javaClass` (for `java-class`), `classCount` (for `linkml-map`),
      `key`, `id`, `title`, `sourceSchema`, `targetSchema` and `path`.
- [x] Malformed/unsupported specs and missing roots appear as loud `errors`
      (`path` + `reason`); nothing is silently dropped.
- [x] Discovery is delegated exclusively to `rdmo_steward.transform_registry` via the
      bridge; no map-YAML parsing or discovery rules in Java, no transformation logic
      in Pigeon.
- [x] Pigeon starts and the endpoint returns HTTP 200 with `available: false` and an
      explicit reason when Python/rdmo-steward/tree is unavailable.
- [x] Tests green (`mvn test` for the focused tests and the existing suite); config
      vars documented in `infrastructure/pigeon/README.md`.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-006-steward-workflow-model]]
- **Feature / branch:** [[FEAT-015-transformation-registry]] (`feat/pigeon-transformations`)
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)
- **Slice plan:** [[Transformations-and-Pigeon]]

## Technical Context & Resources
- **Files / repos affected:** `infrastructure/pigeon/src/main/java/edu/kit/iai/application/ports/TransformationRegistryPort.java`,
  `…/domain/TransformationSnapshot.java`, `TransformationSpecInfo.java`,
  `TransformationSpecErrorInfo.java`, `…/application/usecases/ListTransformationsUseCase.java`,
  `…/infrastructure/transformations/PythonBridgeTransformationRegistryAdapter.java`,
  `infrastructure/pigeon/src/main/resources/transformations/registry_bridge.py`,
  `…/transformations/bridge_common.py`,
  `…/infrastructure/AppConfig.java`, `…/presentation/rest/TransformationApiController.java`,
  `infrastructure/pigeon/README.md`.
- **References:** `schema/transformations/README.md`;
  `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transform_registry.py`;
  `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/exporters/PythonBridgeExporterAdminAdapter.java`;
  `infrastructure/pigeon/src/main/resources/exporters/rdmo_steward_bridge.py`;
  `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/rest/ExporterApiController.java`;
  [[REF-011-socket-resolver-linkml-maps]], [[REF-012-procedural-transformation-java-codegen]],
  [[REF-013-business-imperative-movement]], [[FEAT-015-transformation-registry]],
  [[Pigeon Context Map]] §9 decision 13.

## Activity Log / Notes
- *2026-12-19:* Created as part of the mid-way transformation management slice towards
  [[PIGEON-006-steward-workflow-model]] ([[Transformations-and-Pigeon]]).
- *2026-12-19:* Implemented in `infrastructure/pigeon`: `TransformationRegistryPort`,
  `ListTransformationsUseCase`, `PythonBridgeTransformationRegistryAdapter` and
  `registry_bridge.py` over `rdmo_steward.transform_registry`; exposed via
  `GET /api/v1/transformations` and documented in `README.md` / `docs/openapi.yaml`
  (`PIGEON_TRANSFORMATIONS_*` config). Degraded snapshot is `available: false` (HTTP 200);
  loud spec errors are reported in `errors`; scaffold folders are never discovered.
- *2026-12-19:* Closed as **done**: full Pigeon suite green (`mvn -o -q test`: 527 tests,
  0 failures, 0 errors) including the transformation registry adapter, use-case and REST
  tests; acceptance criteria verified and checked.
