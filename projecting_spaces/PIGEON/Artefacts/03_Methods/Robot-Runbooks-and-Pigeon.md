---
type: method-doc
title: "Robot runbooks and Pigeon — acceptance layer, not the state machine"
status: accepted
created: 2026-12-19
owner: "@me"
branch: "feat/pigeon-steward-interface"
tags:
  - pigeon
  - workflow
  - robot-framework
  - runbook
  - feasibility
related:
  - "[[Pigeon Context Map]]"
  - "[[Pigeon-EDO-Dependencies]]"
  - "[[Steward-Workflow-and-Pigeon]]"
  - "[[Journey-Note-Shape]]"
  - "[[PIGEON-006-steward-workflow-model]]"
---

# Robot runbooks and Pigeon — acceptance layer, not the state machine

> **One-liner:** This note operationalises the workflow-sequencing recommendation of
> [[Pigeon-EDO-Dependencies]] §7: Robot Framework is an optional, steward-readable
> **acceptance / E2E / runbook layer** that wraps the authoritative EDO tools and Pigeon's
> REST API. It is not Pigeon's runtime, not a workflow state machine and not the state of
> record. This note fixes the first three server-independent runbook tranches (R1–R3), their
> prerequisites, evidence and layout, and lists what is deliberately deferred.

**Normative source.** [[Pigeon-EDO-Dependencies]] §7 (recommendation) and
[[Pigeon Context Map]] §9 decisions 2, 4, 6, 12. If this note and those disagree, they win and
this note is corrected.

**Owner.** [[PIGEON-006-steward-workflow-model]] (workflow model) and the EDO side for the
authoritative actions. A Robot runbook produces **evidence**; Pigeon derives Journey step
state from artefacts and evidence, never from a Robot report as a state store.

---

## 1 · What a runbook is (and is not)

**Is:** a Robot Framework suite under `testing/robot/` that invokes authoritative CLIs
(today) or their library APIs (later, per [[REF-004-edo-infra-as-library]],
[[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]]) and Pigeon's REST
API, asserts the user-visible outcome, and emits a steward-readable log/report as evidence.

**Is not:**

- a workflow engine or state store — Pigeon's Journey state stays derived from artefacts and
  evidence ([[Pigeon Context Map]] §9 decision 12, [[Journey-Note-Shape]]);
- a Pigeon runtime dependency — Pigeon never needs Robot to run;
- a place for transformation logic — keywords stay thin and delegate to the authoritative
  tool; no mapping semantics, no schema logic, no hidden fixtures beyond `testing/`;
- a replacement for `pytest` library-level tests, which stay the primary test layer inside
  `edo-infra`, `rdmo-steward`, `fuseki-proto` and Pigeon.

**Rules for keywords.** One keyword = one user-visible step outcome; it calls the CLI (or,
later, the library use case) with explicit arguments; it fails loudly with the tool's own
error text and exit code; it never masks a non-zero exit; secrets come from environment and
are never written to logs or reports; generated outputs go to a temporary/output directory
and are not committed.

---

## 2 · Decided first tranches (server-independent, deterministic, no secrets)

All three run without the root `docker-compose.yml` stack, without RDMO/Fuseki/NovaCrate
running and without secrets. Verified against the code on 2026-12-19.

| Tranche | Fragment(s) | Authoritative command(s) | Prerequisites | Evidence |
|---|---|---|---|---|
| **R1 — Questionary preview** | 02 (offline subset) | `rdmo-steward preview <variant>`; `rdmo-steward list --dry-run` (payload only) | installed `rdmo-steward`; `schema/source_models/pigeon/variants/` | rendering output per variant; variant inventory |
| **R2 — Schemas and registry** | 04, 05 | `rdmo-steward model convert schema/rdmo_model/attributes.xml -o <tmp>/rdmo.linkml.yaml`; `rdmo-steward transformations -r schema/transformations` | repo checkout; `rdmo-steward`; the schema tree | generated `rdmo.linkml.yaml`; registry listing; schema path existence checks |
| **R3 — Legacy transformation and RO-Crate** | 06, 07 (legacy), 09 | `fuseki-proto trip transform --out <tmp>` (legacy CF2-003 engine, not linkml-map); `fuseki-proto crate generate --out <tmp>/crate` | repo checkout; `fuseki-proto`; default fixtures `testing/madmp/measurement_02/Measurement_02-13.json`, `testing/sms/device-67.json`, `projecting_spaces/EDO/Artefacts/04_Instantiations/linked-instance.example.json` | `trip-report.json` + `project-graph.ttl` assertions; RO-Crate directory, `validation-report.json`, verdict, zip |

Notes that keep the tranches honest:

- **`rdmo-steward preview` does not need an RDMO instance** (it renders the variant from the
  source XML). **`rdmo-steward model convert`** and **`rdmo-steward transformations`** (with
  `-r schema/transformations`) are read-only and offline. **`rdmo-steward drop-in --dry-run`**
  calls `run_feasibility(conn, ...)` and is **not** claimed offline; `exporters list` and
  `seed-project` need an RDMO instance or install state and are deferred.
- **`fuseki-proto trip transform`** is the legacy CF2-003 engine and writes
  `project-graph.ttl` + `trip-report.json`; it does not call Fuseki HTTP.
  **`fuseki-proto agnostic-trip transform`** (the linkml-map route) is **not** in R3: its
  default SMS device/map includes the missing `sms__to__regimo` map and fails until
  [[REF-008-sms-to-regimo-declarative-map]] closes. `store`/`verify` need Fuseki and are
  deferred.
- **`fuseki-proto crate generate`** takes linked internal-format JSON-LD (default
  `linked-instance.example.json`), **not** the TTL emitted by `trip transform`. R3 runs the
  two commands independently; it does **not** claim a `trip transform → crate generate`
  chain.
- R1's variant list and R2's schema paths are asserted against the repository's own
  `schema/source_models/pigeon/variants/` and `schema/transformations/`, so a removed or
  renamed artefact fails the runbook instead of passing silently.

---

## 3 · Deferred tranches (and why)

| Fragment(s) | Deferred because | Unblocked by |
|---|---|---|
| 02 full (seed, drop-in, exporters, install state) | needs RDMO instance / install state; `drop-in --dry-run` exercises feasibility against a connection | root `docker-compose.yml` stack + RDMO running (second tranche) |
| 03 SMS description | declarative `sms__to__regimo` map missing | [[REF-008-sms-to-regimo-declarative-map]] |
| 06/07 linkml-map route, Fuseki `store`/`verify` | `agnostic-trip transform` default needs the SMS map; store/verify need Fuseki | [[REF-008-sms-to-regimo-declarative-map]], running Fuseki |
| 08 Link DMP and SMS | linkage is one-sided (Dataset→Sensor PID); resolvers absent for publication/publisher/founder | [[CF2-005-DMP-SMS-linkage]], [[REF-010-pid-resolvers-socket-enrichment]] |
| 05 (rdmo→madmp parity) | `rdmo__to__madmp` map absent | [[REF-009-rdmo-to-madmp-map-parity]] |
| 10 NovaCrate | needs NovaCrate + embedded WebView roundtrip | [[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-009-embedded-questionary-wizard]] |
| 11 Publish to OEP | needs OEP credentials/endpoint | credentials via environment (later) |
| 12 High-level repeat | depends on an end-to-end low-level journey | after LL end-to-end |

The second tranche (stack up, RDMO/Fuseki running, credentials via environment) and the UI
journey (NovaCrate/socket-ux) are intentionally **not** in the first runbooks; see §5.

---

## 4 · Layout and execution

Proposed layout (created when the first runbook is written; not part of this design note):

```
testing/robot/
├── README.md                     # how to run, tranche → suite mapping, evidence
├── resources/
│   └── edo_keywords.resource     # thin keywords wrapping authoritative CLIs / REST
└── suites/
    ├── r1_questionary_preview.robot
    ├── r2_schemas_and_registry.robot
    └── r3_transformation_and_crate.robot
```

- **Tooling.** Pinned Robot Framework in the dev tooling; run as
  `python -m robot --outputdir <tmp>/robot-out testing/robot/suites/<suite>.robot` (or via a
  small `run_robot.sh` mirroring `00_reporting/build_pdf.sh`). Generated reports/logs are
  build artefacts and are not committed.
- **Libraries.** `Process` (CLI invoke + exit-code/stream assertions), `OperatingSystem`
  (path existence), `RequestsLibrary` for Pigeon REST when it exists; custom Python keyword
  module only where a reusable thin helper is warranted.
- **Restrictions.** No bus membership, no direct database access, no recomputation of
  transformation semantics; assert tool verdicts, not re-derived ones.
- **Evidence mapping.** Each suite's report is the evidence for the corresponding Journey
  step(s) in [[Journey-Note-Shape]] (`Evidenz` bullet) — the tool's own verdict (e.g.
  `trip-report.json`, `validation-report.json`) is cited first; the Robot report is the
  reproducible record of how it was produced.

---

## 5 · Exit criteria for a tranche

A runbook tranche is done when:

1. Its suite runs green from a clean checkout on a machine with only the declared
   prerequisites, with no stack running and no secrets set.
2. A prompt or README explains how a steward runs it and where the report and tool verdict
   land.
3. Its assertions target user-visible outcomes and the authoritative tool's own verdicts —
   no keyword carries domain logic.
4. The corresponding Journey step's `Evidenz` can cite the runbook (and the tool verdict it
   captures) without editing [[Journey-Note-Shape]] conventions.
5. Failure paths are loud: non-zero tool exit or malformed output fails the suite with the
   tool's message, never a green pass on missing input.

---

## 6 · Traceability

- **Decision / recommendation:** [[Pigeon-EDO-Dependencies]] §7 (Robot as acceptance layer,
  not state machine; thin keywords; pin version; pytest for library tests) ·
  [[Pigeon Context Map]] §9 decisions 2 (out-of-band operator), 4 (independent of any EDO
  part), 6 (Journey location), 12 (journey note shape).
- **Workflow mapping:** [[Steward-Workflow-and-Pigeon]] §2 (steps 01–11, 12 high-level) ·
  fragments `projecting_spaces/EDO/Artefacts/07_Fragments/01`–`12`.
- **Journey record:** [[Journey-Note-Shape]] (step sections and evidence bullets) ·
  `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/README.md` ·
  `build_pdf.sh`.
- **Cards:** [[PIGEON-006-steward-workflow-model]] ·
  [[PIGEON-007-steward-workflow-first-slice]] ·
  [[PIGEON-008-steward-workflow-dryrun-model-steps]] ·
  [[REF-004-edo-infra-as-library]] · [[REF-005-rdmo-steward-as-library]] ·
  [[REF-006-fuseki-proto-as-library]] ·
  [[REF-008-sms-to-regimo-declarative-map]] ·
  [[REF-009-rdmo-to-madmp-map-parity]] ·
  [[REF-010-pid-resolvers-socket-enrichment]] · [[CF2-005-DMP-SMS-linkage]].
- **Code anchors (verified 2026-12-19):**
  `components/socket-rdmo/rdmo-steward/src/rdmo_steward/cli.py` (`cmd_preview`,
  `cmd_transformations`, `model convert`),
  `infrastructure/fuseki-proto/tool/src/fuseki_proto/{trip,agnostic_trip,ro_crate,cli}.py`,
  `testing/{rdmo,sms,madmp,ro-crate}`, `schema/transformations/**`,
  `schema/source_models/pigeon/variants/`,
  `projecting_spaces/EDO/Artefacts/04_Instantiations/linked-instance.example.json`.
