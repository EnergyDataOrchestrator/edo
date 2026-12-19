---
id: "PIGEON-006-T03 — Transformation verification and drift evidence"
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
  - verify
  - phase-3
---

> **Template:** Task. Concrete technical/design work required to complete the mid-way
> transformation slice towards [[PIGEON-006-steward-workflow-model]].

# [[PIGEON-006-T03-transformation-verification-evidence]] — Transformation verification and drift evidence

## Business Context
> **As a** data steward / Pigeon maintainer
> **I want** Pigeon to trigger the authoritative verification for a transformation (and
> the `java-class` drift check) and show the verdict with its evidence
> **So that** the steward sees whether a mapping is verified without Pigeon re-computing
> transformation semantics or hiding failures.

## Current state (verified 2026-12-19, code)
- **Authoritative verification entry points:**
  - Per-folder verify scripts in `schema/transformations/<source>__to__<target>/`:
    `verify_publication.py` (DOI), `verify_organization.py` / `verify_funder.py` (ROR),
    `verify_sensor.py` (PIDINST + SMS), `verify_measured_property.py` (SMS),
    `verify_person.py` (ORCID; includes generator `--check` and A/B equivalence;
    54/54 recorded 2026-12-19).
  - Codegen drift: `schema/codegen/generate_java_transformation.py --check`
    (all discovered java-class descriptors; `--descriptor` selects one).
  - Java tests/build for `java-class`:
    `mvn -q -B -f schema/transformations/orcid__to__regimo/java/pom.xml test package`.
  - Socket A/B parity tests live under `components/socket-*/tests/` (bespoke vs
    `linkml-map` / `java-class`); the shared runner is `core/src/regimo_core/socket.py`.
- **Pigeon precedent:** `PythonBridgeExporterAdminAdapter`
  (`exporters verify KEY` bridge op, structured result, `ProcessRunner`,
  `ProcessResult`, `ProcessTimeoutException`, `DefaultProcessRunner`) and
  `AppConfig.Exporters` (python, repo root, uv, timeout).
- **Pigeon:** T01/T02 provide registry + detail; no verification surface yet.

## Scope
1. **Extend the port:** `TransformationVerification verify(String key)` and a
   registry-wide codegen drift operation (e.g. `CodegenDriftReport checkCodegenDrift()`);
   typed `TransformationUnavailableException` / `TransformationActionException`.
2. **Domain records:**
   - `TransformationVerification`: `key`, `kind`, overall `verdict`
     (`passed` | `failed` | `unavailable`), `List<TransformationCheck> checks`,
     `startedAt`/`finishedAt` or `timestamp`.
   - `TransformationCheck`: `name`, `type` (`verify-script` | `codegen-drift` |
     `maven-test`), `command` (invocation string), `exitCode`, `durationMs`,
     `verdict`, `summary` (short human line, e.g. `54/54 checks passed`), `outputExcerpt`
     (bounded), `evidencePath`, `timestamp`.
   - `CodegenDriftReport`: overall verdict + per-descriptor check results (or the raw
     checks).
3. **Bridge operations** on the bundled transformation bridge: run the authoritative
   commands as subprocesses and capture exit code + structured/bounded output:
   - `verify <key>`: discover the transformation folder's `verify_*.py` scripts and run
     each through the configured repo Python (`.venv/bin/python` default or configured
     command); for `java-class` additionally run `generate_java_transformation.py
     --check --descriptor <descriptor>` and `mvn … test package` (Maven only for
     `java-class`, opt-in/documented as slow).
   - `codegen-drift`: run `generate_java_transformation.py --check` across descriptors.
   - Never parse human output to infer success: success/failure comes from the process
     exit code and structured markers; excerpt is display-only evidence.
   - Missing script/tooling → check verdict `unavailable` with explicit reason
     (not failure/ignored).
4. **Execution policy:** never run verification on list; only on explicit user/API
   action; bounded configurable timeouts (`PIGEON_TRANSFORMATIONS_*`: python, venv/uv,
   maven command, verify timeout, Maven timeout); output excerpts bounded; run
   sequentially, no shell interpolation.
5. **Use cases** `VerifyTransformationUseCase` (and drift use case); **REST**
   `POST /api/v1/transformations/{key}/verify` and
   `POST /api/v1/transformations/codegen/verify` (decision 13; 200 with explicit verdict
   like exporter verify; 404 unknown key; degraded explicit).
6. **Tests:** adapter/use-case tests with a stubbed `ProcessRunner` covering pass,
   fail, unavailable, timeout and non-zero exit; verify-script discovery; REST contract
   tests; no real Maven/Python execution in unit tests (tag heavier checks separately).

## Acceptance Criteria
- [x] `POST /api/v1/transformations/{key}/verify` runs the authoritative verify scripts
      for that folder (and `--check` + Maven test for `java-class`) and returns a
      structured verdict with per-check command, exit code, duration, evidence path,
      timestamp and bounded output excerpt.
- [x] `POST /api/v1/transformations/codegen/verify` runs
      `generate_java_transformation.py --check` and reports drift/no-drift per
      descriptor; drift is a loud failure with the descriptor path.
- [x] Missing tooling/venv/Maven/script yields `unavailable` with an explicit reason;
      timeouts are explicit; Pigeon starts and listing still works without any tooling.
- [x] Verdicts come only from the authoritative commands' exit codes/structured
      results; Pigeon computes no mapping semantics and never labels a transformation
      verified without that evidence.
- [x] Verification never runs implicitly on list/detail endpoints; timeouts and
      commands are configurable via `PIGEON_TRANSFORMATIONS_*`.
- [x] Tests green; README documents commands, timeouts and endpoints.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-006-steward-workflow-model]]
- **Feature / branch:** [[FEAT-015-transformation-registry]] (`feat/pigeon-transformations`)
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)
- **Slice plan:** [[Transformations-and-Pigeon]]

## Technical Context & Resources
- **Depends on:** [[PIGEON-006-T01-transformation-registry-facade]].
- **Files / repos affected:** `infrastructure/pigeon/src/main/java/edu/kit/iai/application/ports/TransformationVerificationPort.java`,
  `…/domain/TransformationVerification.java`, `TransformationCheck.java`,
  `CodegenDriftReport.java`, `…/application/usecases/VerifyTransformationUseCase.java`,
  `CheckCodegenDriftUseCase.java`,
  `…/infrastructure/transformations/PythonBridgeTransformationVerificationAdapter.java`,
  `infrastructure/pigeon/src/main/resources/transformations/verify_bridge.py`,
  `…/infrastructure/AppConfig.java`,
  `…/presentation/rest/TransformationVerificationApiController.java`,
  `infrastructure/pigeon/README.md`.
- **References:** `schema/codegen/README.md` (`--check`, `--descriptor`, `mvn test package`);
  `schema/transformations/*/verify_*.py`;
  `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/runtime/{ProcessRunner,DefaultProcessRunner,ProcessResult,ProcessTimeoutException}.java`;
  `infrastructure/pigeon/src/main/java/edu/kit/iai/presentation/rest/ExporterApiController.java` (`/{id}/verify`);
  [[REF-011-socket-resolver-linkml-maps]], [[REF-012-procedural-transformation-java-codegen]],
  [[REF-013-business-imperative-movement]], [[Pigeon-EDO-Dependencies]] §3 (evidence/verdict read contract),
  [[Pigeon Context Map]] §9 decision 4 (evidence is read, not recomputed).

## Activity Log / Notes
- *2026-12-19:* Created as part of the mid-way transformation management slice towards
  [[PIGEON-006-steward-workflow-model]] ([[Transformations-and-Pigeon]]).
- *2026-12-19:* Implemented in `infrastructure/pigeon`: `TransformationVerificationPort`,
  `VerifyTransformationUseCase`, `CheckCodegenDriftUseCase`,
  `PythonBridgeTransformationVerificationAdapter` and `verify_bridge.py` (verify scripts;
  java-class runs codegen `--check` and Maven tests); exposed via
  `POST /api/v1/transformations/{key}/verify` and
  `POST /api/v1/transformations/codegen/verify`. Negative/unavailable verdicts are HTTP
  200 with per-check evidence; drift is a loud `failed` verdict.
- *2026-12-19:* Closed as **done**: full Pigeon suite green (`mvn -o -q test`: 527 tests,
  0 failures, 0 errors) including verification adapter, use-case and REST tests;
  acceptance criteria verified and checked.
