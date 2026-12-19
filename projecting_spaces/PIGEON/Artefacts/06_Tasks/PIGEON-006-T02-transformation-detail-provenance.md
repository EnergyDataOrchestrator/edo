---
id: "PIGEON-006-T02 — Transformation detail and provenance"
type: task
priority: medium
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

# [[PIGEON-006-T02-transformation-detail-provenance]] — Transformation detail and provenance

## Business Context
> **As a** data steward / reviewer
> **I want** to open one transformation and see its schemas, mapping steps, pattern
> provenance and — for `java-class` — its descriptor, plan, template, generated Java
> and generator provenance
> **So that** the mapping logic, its reviewable artifact and its provenance are visible
> in Pigeon without inspecting files by hand, while EDO remains the authority.

## Current state (verified 2026-12-19, code)
- **Preview:** `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transformation_preview.py`
  — `build_preview(spec_path) -> (source_markdown, target_markdown, steps_markdown)`;
  read-only; loud `TransformationPreviewError`; resolves `source_schema`/`target_schema`
  relative to the spec folder.
- **Mapping steps:** `rdmo_steward/mapping_inspector.py` — `inspect_spec(spec_text) -> list[MappingStep]`
  with `path`, `kind` (`class` | `slot`), `target_class`, `slot_name`, `source`,
  `pattern` (`None` = untagged, loudly surfaced), `description`, `has_slots`;
  loud `MappingInspectorError`.
- **java-class artifacts:** `schema/transformations/orcid__to__regimo/`:
  `map.java-class.yaml` (descriptor keys `id`, `kind: java-class`, `source_schema`,
  `target_schema`, `source_class`, `target_class`, `java_class`, `java_source`,
  `plan`, `template`, `generator`, `build`), self-describing `plan.yaml`
  (`plan_version`, `id`, `source_class`, `target_class`, `contract`,
  `target_bindings`, `target_enums`, rules O1–O6), `template/OrcidToRegimo.java.jinja2`,
  checked-in generated `java/src/main/java/org/edo/transformations/orcid/OrcidToRegimo.java`
  (never hand-edited), Maven `java/pom.xml`, Java tests, `verify_person.py`, `README.md`;
  generator `schema/codegen/generate_java_transformation.py` (`--check` drift mode).
- **linkml-map artifacts:** `map.linkml-map.yaml`, `README.md`, `verify_*.py`; pattern
  logs under `schema/transformations/patterns.md` and `patterns_{doi,ror,pidinst,orcid}.md`.
- **Pigeon:** T01 provides `TransformationRegistryPort` / snapshot; no detail surface
  yet.

## Scope
1. **Extend the port:** `TransformationDetail detail(String key)` (same
   `TransformationRegistryPort` or a companion inspection port), typed
   `TransformationNotFoundException` for an unknown key and
   `TransformationUnavailableException` when tooling is missing.
2. **Domain records:**
   - `TransformationDetail`: spec info, source/target schema outlines (structured or
     markdown), `List<MappingStepInfo> steps` (linkml-map; empty for java-class),
     `ProceduralProvenance procedural` (nullable), artefact references
     (README, verify scripts, pattern logs).
   - `MappingStepInfo`: `path`, `kind`, `targetClass`, `slotName`, `source`, `pattern`
     (nullable), `description`, `hasSlots`.
   - `ProceduralProvenance`: descriptor path, `plan` metadata (path, `plan_version`,
     `id`, `source_class`, `target_class`, contract presence, rule ids), template path,
     generated Java path + sha256, generator path, Maven `build` (`dir`, `pom`, `jar`,
     `main_class`), checked-in/generated flag.
3. **Bridge operation `detail <key>`** on the transformation bridge resource: reads the
   discovered spec folder read-only; for `linkml-map` calls
   `transformation_preview.build_preview` and/or `mapping_inspector.inspect_spec` and
   returns structured JSON (steps + schema outlines + artefact paths); for `java-class`
   parses the descriptor + `plan.yaml` metadata (not re-deriving rules), checks the
   referenced files exist, computes artifact hashes; surfaces library errors loudly as
   structured error JSON (including untagged steps as `pattern: null`, never hidden).
4. **Use case** `GetTransformationDetailUseCase`; **REST**
   `GET /api/v1/transformations/{key}` (200 detail; 404 RFC 9457 problem for unknown
   key; degraded/unavailable explicit per decision 13).
5. **Tests:** fixtures for a linkml-map detail (schema outlines, steps incl. an untagged
   step), a java-class detail (descriptor/plan/template/java/build provenance),
   preview/inspector errors surfaced loudly, unknown key → 404, unavailable tooling;
   REST integration test.

## Acceptance Criteria
- [x] `GET /api/v1/transformations/{key}` returns the detail for every discovered spec
      (keyed as in T01) and links/paths to its canonical artefacts (README, verify
      scripts, pattern logs).
- [x] For `linkml-map`: source/target schema outlines and **all** class/slot
      derivation steps with pattern provenance; steps without a tag are explicitly
      flagged as untagged (no silent drift, CF2-012 rule).
- [x] For `java-class`: descriptor, self-describing plan metadata, template path,
      generated Java path (labelled generated / never hand-edited), Maven build info and
      generator path are shown; runner contract (`run_transformation` → `run_java_class`)
      is documented in the card/README.
- [x] Read-only: Pigeon re-reads/validates nothing semantically; every failure from
      `TransformationPreviewError` / `MappingInspectorError` / missing file becomes a
      loud, typed error.
- [x] Unknown key → 404 problem detail; unavailable tooling → explicit unavailable
      result, Pigeon still starts.
- [x] Tests green; README endpoint list updated.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-006-steward-workflow-model]]
- **Feature / branch:** [[FEAT-015-transformation-registry]] (`feat/pigeon-transformations`)
- **Epic:** Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)
- **Slice plan:** [[Transformations-and-Pigeon]]

## Technical Context & Resources
- **Depends on:** [[PIGEON-006-T01-transformation-registry-facade]] (port, domain records,
  bridge plumbing).
- **Files / repos affected:** `infrastructure/pigeon/src/main/java/edu/kit/iai/application/ports/TransformationDetailPort.java`,
  `…/domain/TransformationDetail.java`, `MappingStepInfo.java`, `ProceduralProvenance.java`,
  `…/application/usecases/GetTransformationDetailUseCase.java`,
  `…/infrastructure/transformations/PythonBridgeTransformationDetailAdapter.java`,
  `infrastructure/pigeon/src/main/resources/transformations/detail_bridge.py`,
  `…/presentation/rest/TransformationDetailApiController.java`.
- **References:** `components/socket-rdmo/rdmo-steward/src/rdmo_steward/{transformation_preview,mapping_inspector}.py`;
  `schema/transformations/README.md`; `schema/codegen/README.md`;
  `schema/transformations/orcid__to__regimo/{README.md,map.java-class.yaml,plan.yaml}`;
  `schema/transformations/patterns*.md`;
  [[REF-011-socket-resolver-linkml-maps]], [[REF-012-procedural-transformation-java-codegen]],
  [[REF-013-business-imperative-movement]], [[CF2-012-transformation-registry]],
  [[CF2-013-mapping-TUI]].

## Activity Log / Notes
- *2026-12-19:* Created as part of the mid-way transformation management slice towards
  [[PIGEON-006-steward-workflow-model]] ([[Transformations-and-Pigeon]]).
- *2026-12-19:* Implemented in `infrastructure/pigeon`: `TransformationDetailPort`,
  `GetTransformationDetailUseCase`, `PythonBridgeTransformationDetailAdapter` and
  `detail_bridge.py` over `rdmo_steward.transformation_preview` /
  `mapping_inspector`; exposed via `GET /api/v1/transformations/{key}` with
  `TransformationDetail` / `MappingStepInfo` / `ProceduralProvenance` (untagged steps
  flagged, java-class descriptor/plan/template/generated Java/build provenance).
- *2026-12-19:* Closed as **done**: full Pigeon suite green (`mvn -o -q test`: 527 tests,
  0 failures, 0 errors) including detail adapter, use-case and REST tests; acceptance
  criteria verified and checked.
