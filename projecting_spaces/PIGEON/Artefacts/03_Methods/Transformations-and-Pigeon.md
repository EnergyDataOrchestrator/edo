---
type: design-doc
title: "Transformations and Pigeon — management, demonstration and step 06/07 evidence"
status: draft
created: 2026-12-19
owner: "@me"
tags:
  - pigeon
  - transformations
  - workflow
  - phase-3
---

# Transformations and Pigeon

> **One-liner:** Pigeon makes EDO's three transformation ways — **bespoke**,
> **linkml-map** and **java-class** — visible, verifiable and demonstrable for the
> steward, and derives the **Steward Workflow** states for steps **06 · Transformations**
> and **07 · LinkML map** from the authoritative registry and verification evidence.
> This is the mid-way slice towards [[PIGEON-006-steward-workflow-model]].

> **Trigger:** transformations are now documented in
> [[REF-011-socket-resolver-linkml-maps]] (declarative maps + shared generic runner +
> socket parameterisation), [[REF-012-procedural-transformation-java-codegen]]
> (`java-class` artifact kind + generator + runner) and
> [[REF-013-business-imperative-movement]] (generic generator + self-describing
> `plan.yaml`). User directive 2026-12-19: plan their management and demonstration in
> Pigeon as a mid-way step toward PIGEON-006.

---

## 1 · What exists on the EDO side (verified 2026-12-19, code)

### 1.1 The three transformation ways

| Way | Where the mapping logic lives | Discovered by | Executed by | Verification |
|---|---|---|---|---|
| **bespoke** | interim Python tables in socket resolvers (`components/socket-*/src/socket_*/resolver.py`: `DATACITE_MAPPING`, `ORCID_MAPPING`, `ROR_MAPPING`, `ROR_FUNDER_MAPPING`, `PIDINSTResolver.SERVICE_MAPPINGS`) | **not** in `schema/transformations/**`; no registry entry — a selectable branch/oracle inside each resolver (`method="bespoke"`) | the resolver's own mapping code (no generic runner) | socket A/B tests + per-map verify scripts; kept as oracle per REF-011 |
| **linkml-map** | `schema/transformations/<source>__to__<target>/map.linkml-map.yaml` (+ `README.md`, `verify_*.py`, pattern log) | `rdmo_steward.transform_registry.discover` (`kind: linkml-map`) | `regimo_core.socket.run_map` via `run_transformation` (linkml-map `ObjectTransformer`) | per-folder `verify_*.py`, `patterns_*.md` provenance, A/B socket tests |
| **java-class** | `schema/transformations/orcid__to__regimo/`: `map.java-class.yaml` descriptor, self-describing `plan.yaml`, `template/OrcidToRegimo.java.jinja2`, checked-in generated Java + Maven project + Java tests, `verify_person.py` | `rdmo_steward.transform_registry.discover` (`kind: java-class`, `java_class`) | `regimo_core.socket.run_java_class` via `run_transformation` (Maven fat jar built on demand; JSON stdin/stdout CLI) | `generate_java_transformation.py --check` (drift), `verify_person.py`, Maven `test package` |

Current folders (verified 2026-12-19 from the tree):

- **Declarative `linkml-map`:** `madmp__to__regimo`, `sms__to__regimo` (re-authored
  2026-12-19 under REF-008; `verify_sensor.py` / `verify_measured_property.py`),
  `doi__to__regimo`, `ror__to__regimo`, `pidinst__to__regimo`
  (`verify_publication.py`, `verify_organization.py` / `verify_funder.py`,
  `verify_sensor.py`).
- **Procedural `java-class`:** `orcid__to__regimo` (`map.java-class.yaml`,
  `plan.yaml`, `template/`, `java/`, `verify_person.py`).
- **Scaffolds without a discovered descriptor:** `pigeon__to__rdmo` (README only),
  `pigeon__to__madmp` (README + `legacy-pigeon-to-madmp.linkml-map.yaml` — not the
  canonical `map.*` file), `rdmo__to__madmp` (README only). `transform_registry`
  does **not** discover them — Pigeon must show them as absent, not as verified.
- **Correction to [[Pigeon-EDO-Dependencies]]** (also dated 2026-12-19): it still
  records `sms__to__regimo` as missing; the folder and verify scripts are present as
  of this writing. Check the tree before quoting either note.

### 1.2 Authoritative contracts Pigeon consumes

- **Registry:** `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transform_registry.py`
  — `discover(roots) -> DiscoveryResult(specs, errors)`,
  `TransformSpec(path, id, title, source_schema, target_schema, class_count, kind, java_class)`,
  `SpecError(path, reason)`, `render()`, `VALID_KINDS = ("linkml-map", "java-class")`,
  `EDO_TRANSFORMATIONS_ROOTS`. Malformed specs are loud `SpecError`s, never dropped.
- **Preview & clause provenance:** `rdmo_steward.transformation_preview.build_preview(spec_path)`
  returns `(source_markdown, target_markdown, steps_markdown)`;
  `rdmo_steward.mapping_inspector.inspect_spec(spec_text)` returns `MappingStep`
  records with `pattern` (`None` = untagged, flagged loudly); errors
  `TransformationPreviewError`, `MappingInspectorError`.
- **Codegen:** `schema/codegen/generate_java_transformation.py` discovers
  `schema/transformations/*/map.java-class.yaml`; `--check` fails on drift;
  `--descriptor` selects one; generic under REF-013 — no transformation rules in
  `schema/codegen`.
- **Runner:** `core/src/regimo_core/socket.py` — `resolve_map_path`, `run_map`,
  `run_java_class`, `run_transformation` (kind-dispatching); `EmitMap`/`IngestMap`
  carry `impl_kind` and `spec_ref`; `Socket.declaration()` exposes both per map.
- **Socket wiring:** all four resolver sockets accept an explicit method
  (`doi_method` / `ror_method` / `orcid_method` / `pidinst_method`: `bespoke`
  default, declared kind as alternative). The wiring sets `spec_ref` and
  `impl_kind` **only** when the declared branch is chosen: a bespoke declaration
  has `spec_ref=""` with the dataclass default `impl_kind="linkml-map"`, so
  **Pigeon must key on `spec_ref` (and the chosen method), never on the default
  `impl_kind` alone.**

---

## 2 · Pigeon's role and boundaries

- **Out-of-band operator** ([[Pigeon Context Map]] §9 decision 4): Pigeon reads the
  registry and evidence, invokes authoritative tooling and displays results; it is
  not a bus participant and never recomputes transformation semantics (FEAT-015).
- **Facade first** (decision 5): adapters delegate to `rdmo-steward`
  (`transform_registry`, `transformation_preview`, `mapping_inspector`, verify
  scripts), `schema/codegen` and `regimo_core.socket`. Until
  [[REF-005-rdmo-steward-as-library]] / [[REF-006-fuseki-proto-as-library]] land,
  Pigeon uses its established pattern: a bundled classpath Python bridge that
  imports library APIs and prints exactly one JSON object (precedent:
  `PythonBridgeExporterAdminAdapter` + `resources/exporters/rdmo_steward_bridge.py`).
- **Reads, never recomputes:** verification verdicts come from exit codes/structured
  output of the authoritative scripts and generators; Pigeon stores no hand-set
  state flags.
- **Degrades explicitly:** missing Python/venv/repo/Maven yields an explicit
  `available: false` / `unavailable` result with a reason; Pigeon still starts and
  other features keep working.
- **Presentation:** the same use cases serve REST and desktop; controllers only
  translate HTTP ↔ use cases (decision 13 baseline: `/api/v1`, bearer auth, CORS,
  loopback bind, port `8091`, RFC 9457 problem details).

---

## 3 · Capability slice (mid-way to PIGEON-006)

| Task | Capability | Primary artefacts |
|---|---|---|
| [[PIGEON-006-T01-transformation-registry-facade]] | Registry listing with kinds + loud errors; `GET /api/v1/transformations` | `TransformationRegistryPort`, bridge adapter, `TransformationSnapshot`, `ListTransformationsUseCase`, `TransformationApiController` |
| [[PIGEON-006-T02-transformation-detail-provenance]] | Detail/provenance: schema outlines, mapping steps + pattern provenance, plan/template/java/generator provenance; `GET /api/v1/transformations/{key}` | `TransformationDetail`, `MappingStepInfo`, bridge op |
| [[PIGEON-006-T03-transformation-verification-evidence]] | Delegated verification (verify scripts, codegen `--check`, Maven tests) returning verdict + evidence; `POST /api/v1/transformations/{key}/verify` | `TransformationVerification`, `TransformationCheck`, `VerifyTransformationUseCase` |
| [[PIGEON-006-T04-three-transformation-ways-demo]] | Side-by-side ways + fixture demo through the shared runner; `GET .../{key}/ways`, `POST .../{key}/demo` | `TransformationWays`, `TransformationDemoResult`, `RunTransformationDemoUseCase` |
| [[PIGEON-006-T05-step-06-07-state-evidence-provider]] | Step 06/07 `StepState` + reason + artefacts/evidence from the facts above; base workflow types subset | `StepState`, `ArtefactRef`, `Evidence`, `Gate` (subset), `TransformationStepStateProvider` |
| [[PIGEON-006-T06-transformation-desktop-cockpit]] | Desktop panel for list/detail/verify/ways-demo; docs; end-to-end tests | JavaFX panel model/view, README |

**Dependency order:** T01 → {T02, T03, T04, T05} → T06. T02–T05 can run in
parallel after T01; T05 consumes T03 verdicts when present.

**Target package:** Steward Workflow bounded context ([[Pigeon Context Map]] §2
context 1; proposed `edu.kit.iai.workflow`), ports in
`edu.kit.iai.application.ports`, adapters in
`edu.kit.iai.infrastructure.transformations` (proposed), REST controller in
`edu.kit.iai.presentation.rest`, desktop in `edu.kit.iai.presentation`.

---

## 4 · Demonstrating the three ways

- For a selected transformation key, Pigeon shows the ways that exist: bespoke
  branch (resolver source reference + mapping-table presence — interim oracle),
  declarative map (if `map.linkml-map.yaml` exists), procedural plan (if
  `map.java-class.yaml` exists).
- A demo runs **one explicitly selected fixture** (demo/dry-run only — no bus
  emit, publish or notification) through the **authoritative shared runner**
  (`regimo_core.socket.run_transformation` → `run_map` / `run_java_class`, with an
  explicit `class_derivation` where the map has several) and returns the produced
  regimo output with way, duration and loud error. The bespoke branch, when only
  reachable through resolver internals, is shown by its rule-table/provenance
  reference plus the recorded A/B parity verdict — Pigeon never invents a second
  executor.
- A demo result is evidence for the steward (fixture path, way, output, timestamp);
  it is not a new transformation and does not alter the registry. If a way is
  missing, the reason is explicit (e.g. "no bespoke branch for `sms__to__regimo`",
  "no `map.java-class.yaml`").
- Practical constraints: a `java-class` demo triggers the Maven build on demand
  (slow; bounded timeout; only on explicit user action — never on list);
  `linkml-map` needs linkml-map in the repo venv; the bespoke branch needs socket
  resolver modules on `sys.path`; missing tooling is reported explicitly.

---

## 5 · Step 06 / 07 state derivation (input for PIGEON-006)

- Steps derived from fragments 06 · Transformations and 07 · LinkML map
  ([[Steward-Workflow-and-Pigeon]] §2); reporting legend `✓` done, `▲` partial,
  `✗` not realised, `○` pending, `☐` planned/open — always **with a reason**
  (PIGEON-006 scope 1–2).
- Facts read: registry spec presence/kind/errors from T01; verification verdicts
  from T03 (which checks passed/failed/unavailable); untagged mapping steps and
  missing pattern provenance from T02; missing transformation folders from the
  registry gaps; demo/parity verdicts are supporting evidence, not a substitute
  for verification.
- Derivation is Pigeon's explicit, tested domain logic in the Steward Workflow
  context, based only on read EDO evidence; no hand-set flags; unknown/unavailable
  facts yield an explicit reason (never guessed).
- Proposed mapping (to finalise in T05 with the user where the workflow is open):
  - **Step 06 · Transformations:** `✓` when the registered transformations
    relevant to the journey chain are present and their verification verdicts
    pass; `▲` when specs exist but some verification or chain transformations are
    missing/failing (the reason names them); `✗` when no transformation
    artefact/way exists; `○` / `☐` when the evidence source is unavailable or
    planned.
  - **Step 07 · LinkML map:** `✓` when the declarative maps and their verify
    evidence are present and green; `▲` when some map specs are absent or
    legacy-only/unverified; `✗` when no declarative map exists; explicit reason.
    SHACL/dry-run verdicts remain **PIGEON-008**'s dry-run/verify panel scope.
- **Open:** gate verification source ([[Steward-Workflow-and-Pigeon]] §6) — the
  provider exposes facts; it does not invent a gate decision. Entry step,
  high-level artefacts and the other open workflow inputs remain PIGEON-006/008
  concerns.

---

## 6 · Relation to existing cards (avoiding duplication)

- [[PIGEON-006-steward-workflow-model]] — parent: owns the full Steward Workflow
  domain model, journeys, gates, note rendering and `/api/v1/journeys`. This slice
  supplies its transformation-management capability and the step 06/07 state
  provider; T05's domain types are a minimal subset that PIGEON-006 extends
  (coordinate so no duplicate types arise).
- [[PIGEON-008-steward-workflow-dryrun-model-steps]] — scope item 2 owns
  dry-run/verify panels and `fuseki-proto` `run_map` / `shacl_validate` delegation
  for steps 06/07. This slice does **not** replace that: it owns the registry,
  provenance, delegated verification and three-ways demonstration (management) and
  provides the state provider. PIGEON-008 panels consume these use cases and add
  SHACL/graph dry-runs.
- [[PIGEON-007-steward-workflow-first-slice]] and
  [[PIGEON-009-embedded-questionary-wizard]] — unaffected.
- EDO side: [[REF-011-socket-resolver-linkml-maps]],
  [[REF-012-procedural-transformation-java-codegen]],
  [[REF-013-business-imperative-movement]]; library conversions
  [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].

---

## 7 · Open points

- Should Pigeon expose a small read-only "ways catalogue" (key → bespoke resolver
  module/symbol) in the bridge, or leave bespoke demonstration to
  `rdmo-steward`/socket tests? (T04)
- Verify command/timeout policy for Maven (`java-class`), and whether deep
  verification is opt-in per key or registry-wide; default timeout values
  (`PIGEON_TRANSFORMATIONS_*`).
- Exact derivation rules/legend for step 06 vs 07 (especially when chain maps are
  missing and how much becomes a gate); gate verification source still open.
- Whether the `pigeon__to__rdmo` / `pigeon__to__madmp` / `rdmo__to__madmp` gaps
  link to [[REF-009-rdmo-to-madmp-map-parity]] /
  [[CF2-011-Pigeon-RDMO-mapping]] (no new EDO cards here).
- Fixture selection for the demo: which fixture roots are canonical
  (`testing/**`, per-folder verify-script fixtures) and how to label them as
  present vs target.

---

## 8 · Delivery status (2026-12-19)

- **All six task cards are `done`** ([[PIGEON-006-T01-transformation-registry-facade]] … [[PIGEON-006-T06-transformation-desktop-cockpit]]) in the `infrastructure/pigeon` working tree on top of `71a4f6f` (uncommitted); `infrastructure/pigeon` offline suite green: 527 tests, 0 failures, `BUILD SUCCESS`.
- **Delivered in code:** transformation ports/use cases/adapters (`TransformationRegistryPort`, `TransformationDetailPort`, `TransformationVerificationPort`, `TransformationWaysDemoPort`, `PythonBridge*Adapter`, `TransformationBridgeSupport`), REST controllers under `/api/v1/transformations*`, desktop cockpit (`TransformationAdminPanelModel/View/Dialog`, `TransformationBackgroundRunner`, toolbar Transformations entry), minimal workflow types in `edu.kit.iai.workflow` (`WorkflowStep`, `StepState`, `ArtefactRef`, `Evidence`, `Gate`) and `TransformationStepStateProvider` (`TransformationStepFacts`, `TransformationStepReport`).
- **Open points resolved by delivery:** the read-only ways catalogue is exposed through the bridge (`T04`); timeouts and tooling are configurable via `PIGEON_TRANSFORMATIONS_*` (`TIMEOUT_SECONDS`, `VERIFY_TIMEOUT_SECONDS`, `MAVEN_TIMEOUT_SECONDS`, `DEMO_TIMEOUT_SECONDS`, `PYTHON`, `EDO_REPO_ROOT`, `ROOTS`, `MAVEN`, `FIXTURE_ROOTS`, `FIXTURE_FOLDER`); fixture roots default to `testing`.
- **Still open:** exact step 06/07 derivation legend and gate verification source ([[Steward-Workflow-and-Pigeon]] §6); the `pigeon__to__*` / `rdmo__to__madmp` gap-card linkage; the remaining [[PIGEON-006-steward-workflow-model]] scope (full step catalogue, journeys, gates, Journey-note rendering, `/api/v1/journeys`).

---

## 9 · Traceability

- [[Pigeon Context Map]] §2 (context 1 Steward Workflow), §5 (steps 06/07), §7
  Phase 3, §9 decisions 4, 5, 13 · [[Pigeon DDD]] ·
  [[Steward-Workflow-and-Pigeon]] §2–§3, §6 · [[Journey-Note-Shape]] ·
  [[Pigeon-EDO-Dependencies]] §2–§3 (with the `sms__to__regimo` correction
  above).
- Cards: [[PIGEON-006-steward-workflow-model]],
  [[PIGEON-008-steward-workflow-dryrun-model-steps]],
  [[REF-011-socket-resolver-linkml-maps]],
  [[REF-012-procedural-transformation-java-codegen]],
  [[REF-013-business-imperative-movement]],
  [[FEAT-015-transformation-registry]],
  [[CF2-012-transformation-registry]], [[CF2-013-mapping-TUI]].
- Code: `schema/transformations/**`,
  `schema/codegen/generate_java_transformation.py`,
  `components/socket-rdmo/rdmo-steward/src/rdmo_steward/{transform_registry,transformation_preview,mapping_inspector}.py`,
  `core/src/regimo_core/socket.py`,
  `components/socket-{publication,publisher,founder,instrument}/src/socket_*/{resolver,socket_wiring}.py`,
  `infrastructure/pigeon/src/main/java/edu/kit/iai/**`.
