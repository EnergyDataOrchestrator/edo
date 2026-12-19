---
type: design-doc
title: "Pigeon → EDO dependencies — what Pigeon needs from EDO (verified 2026-12-19)"
status: draft               # draft | review | accepted
created: 2026-12-19
owner: "@me"
branch: "feat/pigeon-steward-interface"
tags:
  - design
  - pigeon
  - edo
  - dependencies
  - workflow
  - feasibility
related:
  - "[[Pigeon Context Map]]"
  - "[[Pigeon DDD]]"
  - "[[Steward-Workflow-and-Pigeon]]"
  - "[[Pigeon-to-regimo-usability-plan]]"
  - "[[00_Index]]"
---

# Pigeon → EDO dependencies

> **One-liner:** This note records, step by step (feasibility fragments 01–12), what Pigeon's Steward Workflow needs from EDO — which EDO authority owns the work, what contract or artefact Pigeon must consume, what is **verified to exist today**, and which gaps/failures have their own EDO cards so the EDO side can be advanced.

Grounded in: the code at the current checkout (2026-12-19), the consolidated status report
`projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md`
(its open items §"Offene Posten", lines 365–377), the fragments 01–12 and
`projecting_spaces/EDO/Artefacts/03_Methods/Pigeon-to-regimo-usability-plan.md`.

> **Reading note — present vs. target.** Every state claim below is dated and was checked
> against code or schema files on 2026-12-19. Target capabilities are named as target; they
> are never presented as existing. Where the 2026-12-18 report is stale, §6 corrects it.

> **Status update (2026-12-19, later in the day) — supersedes the step 03/06/07 rows below.**
> - **`sms__to__regimo` now exists** as a declarative linkml-map folder with verify scripts
>   (`schema/transformations/sms__to__regimo/`, REF-008 done) — the *absent* claims below and
>   in §6 are historical.
> - **Transformation slice delivered in Pigeon** ([[PIGEON-006-T01-transformation-registry-facade]]
>   … [[PIGEON-006-T06-transformation-desktop-cockpit]], `infrastructure/pigeon` working tree,
>   527 tests): registry/detail/verification/ways-demo and the step 06/07 state provider —
>   rows 06/07 are no longer *CLI-only* for Pigeon's read path; dry-run/SHACL panels remain
>   [[PIGEON-008-steward-workflow-dryrun-model-steps]].
> - **PID resolvers landed** (REF-010 done) and **socket transformations are parameterised**
>   (bespoke / linkml-map / java-class; REF-011/REF-012/REF-013), with the groups in
>   `schema/transformations/`; step 03's resolver-gap note is historical.
> - See [[Transformations-and-Pigeon]] §8 for the delivered state.

**Legend (monochrome, same meaning as the reporting convention):**
`✓` available and verified · `◐` partial / CLI-only / present-with-gap · `✗` missing, failing or blocking · `☐` planned / open decision.

---

## 1 · Dependency direction and principles

Pigeon **depends on EDO**; EDO never depends on Pigeon. Pigeon is an out-of-band operator
([[Pigeon Context Map]] §9 decisions 4–5): it may run with no EDO part running, and it must
never become a bus participant or a second home for domain logic.

Concretely, Pigeon consumes four kinds of things from EDO:

1. **Authoritative actions** — `edo-infra`, `rdmo-steward`, `fuseki-proto` as CLIs today,
   as library APIs after [[REF-004-edo-infra-as-library]],
   [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
2. **HTTP / iframe contracts** — socket-ux (`http://localhost:8090`, root `docker-compose.yml`),
   the frontend route, NovaCrate (port `3000`), when those components are present.
3. **Read-only evidence** — transformation verdicts, verification results, registries,
   sync state, crate state. Pigeon reads and displays them; it never recomputes
   transformation semantics ([[Steward-Workflow-and-Pigeon]] §3, §6).
4. **Schema and model paths** — `schema/...`, `testing/...`, fragments and vault notes,
   which the workflow views link to rather than copy.

A dependency is a **gap/failure** when the EDO side cannot yet satisfy a step's contract.
Each such gap gets an EDO card; existing cards are not duplicated.

---

## 2 · Step-by-step dependency matrix (fragments 01–12)

| Step | EDO authority / capability | Contract or artefact Pigeon needs | State | Gap / failure | Card(s) |
|---|---|---|---|---|---|
| 01 · Definition | Steward Workflow; a definition note | Vault note path; no EDO machinery | ✓ fragments exist; no step-01 artefact in repo; entry step 01 vs 02 still open | Entry-step decision (not a code failure) | [[PIGEON-006-steward-workflow-model]], [[PIGEON-008-steward-workflow-dryrun-model-steps]] |
| 02 · DMP creation | Questionary Capture; `rdmo-steward` (`exporters`, `variants`, `preview`, `seed`, `dropin`) · `edo-infra` (`stack`, `install_pigeon_questionary`, `create-project-from-doi`, `reset-projects`) | RDMO project id; questionary variant; exporter install/remove; embedded Questionary Wizard from socket-ux when present | ◐ CLIs exist; frontend route `/questionary` exists; no embed/context contract | Embeddable wizard route/context contract → [[REF-007-questionary-wizard-embed-contract]]; CLI→library for `edo-infra`/`rdmo-steward` | [[REF-007-questionary-wizard-embed-contract]], [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]], [[PIGEON-005-exporter-questionary-admin]], [[PIGEON-009-embedded-questionary-wizard]], [[CF2-0011-questionary-workflow]], [[CF2-001-Pigeon-questionary]], [[CF2-011-Pigeon-RDMO-mapping]], [[REF-001-Pigeon-questionary]], [[FEAT-001-rdmo-questionary-install]], [[FEAT-014-schema-questionary-generation]] |
| 03 · SMS description | Socket Framework (`socket-sms`); SMS source model | SMS schema path; sample SMS records; declarative SMS→regimo map; PID enrichment | ◐ `schema/source_models/sms/sms-source-schema.yaml` and `testing/sms/device-67*.json` exist; `sms__to__regimo` map is **absent**; resolver gap on enrichment sockets | Declarative SMS source map → [[REF-008-sms-to-regimo-declarative-map]]; PID resolvers → [[REF-010-pid-resolvers-socket-enrichment]] | [[REF-008-sms-to-regimo-declarative-map]], [[REF-010-pid-resolvers-socket-enrichment]], [[CF1-005-SMS-sensor-description]], [[CF1-007-LinkML-descriptions]], [[CF1-010-SMS-device-properties]], [[CF2-003-DMP-SMS-regimo]], [[CF2-004-LinkML-Map]], [[FEAT-015-transformation-registry]] |
| 04 · Internal format | regimo Ontology | regimo schema paths (`regimo-schema.yaml`, `internal-format-spec.md`, `linkage-strategy.md`) | ✓ exists in `schema/target_models/regimo/` | None for Pigeon's view/link surface | — |
| 05 · LinkML schemas | regimo Ontology · schema source models | Schema paths for pigeon, RDMO, maDMP and regimo; mapping spec refs | ◐ source/target schemas exist; chain maps partly missing (`pigeon__to__rdmo` reserved, `rdmo__to__madmp` scaffold only, `pigeon__to__madmp` legacy only); `madmp__to__regimo` verified | `rdmo__to__madmp` map + parity → [[REF-009-rdmo-to-madmp-map-parity]]; companion `pigeon__to__rdmo`/`pigeon__to__madmp` still open in the usability plan (no new card) | [[REF-009-rdmo-to-madmp-map-parity]], [[CF1-007-LinkML-descriptions]], [[CF2-011-Pigeon-RDMO-mapping]], [[FEAT-015-transformation-registry]], [[FEAT-017-madmp-mapping-specs]] |
| 06 · Transformations | Transformation & Mapping; `rdmo-steward` `preview`/`mapping_inspector`/`transformation_preview`/`transform_registry`; `fuseki-proto` `run_map`/`shacl_validate` | Structured dry-run/verify result (verdict + evidence); registry listing | ◐ logic exists via CLIs; structured library results missing; some maps missing | CLI→library for `rdmo-steward`/`fuseki-proto`; SMS map; `rdmo→madmp` map | [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]], [[REF-008-sms-to-regimo-declarative-map]], [[REF-009-rdmo-to-madmp-map-parity]], [[CF2-004-LinkML-Map]], [[CF2-012-transformation-registry]], [[CF2-013-mapping-TUI]], [[CF3-001-mapping-procedure]], [[FEAT-015-transformation-registry]] |
| 07 · LinkML map | Transformation & Mapping; `schema/transformations/<source>__to__<target>/map.linkml-map.yaml`; registry discovery `rdmo_steward.transform_registry.discover(roots)`; `fuseki-proto agnostic-trip`; SHACL validation | Map specs, operation verdicts, SHACL result and evidence paths; Pigeon reads, never recomputes | ◐ `madmp__to__regimo` verified (isomorphic graph, 41/41 checks); other chain maps missing; `agnostic_trip.py` and `schema/transformations/agnostic-trip.md` still name removed maps | Maps → REF-008/REF-009; stale defaults/docs part of REF-008; structured verdict contract via REF-005/REF-006; gate verification source open in [[Steward-Workflow-and-Pigeon]] §6 | [[REF-008-sms-to-regimo-declarative-map]], [[REF-009-rdmo-to-madmp-map-parity]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]], [[CF2-004-LinkML-Map]], [[CF2-012-transformation-registry]], [[CF2-013-mapping-TUI]] |
| 08 · Link DMP and SMS | Transformation & Mapping; `schema/target_models/regimo/linkage-strategy.md`; PID enrichment sockets (`socket-publication`, `socket-publisher`, `socket-founder`, `socket-instrument`) | Linked DMP/SMS artefacts and linkage evidence; resolved PID statements | ◐ linkage one-sided Dataset→Sensor PID (`CF2-005`); `socket-instrument` has a real `PIDINSTResolver`; publication/publisher/founder raise `NotImplementedError` when no resolver is wired | PID resolvers for publication (DataCite DOI), publisher (ORCID+ROR), founder (ROR) → [[REF-010-pid-resolvers-socket-enrichment]]; linkage gap stays in [[CF2-005-DMP-SMS-linkage]] | [[CF2-005-DMP-SMS-linkage]], [[REF-010-pid-resolvers-socket-enrichment]] |
| 09 · RO-Crate generation | Transformation & Mapping · regimo; RO-Crate route ([[CF2-006-RO-Crate]], [[CF2-014-round-trip-RO-Crate]]) | RO-Crate 1.1 from regimo; crate path; divergence evidence | ◐ EDO crate route exists; Pigeon's `RoCrateMapper` is a bespoke path, not the EDO route | Divergence is tracked in [[PIGEON-007-steward-workflow-first-slice]] / [[FEAT-004-pigeon-madmp-edo]]; no new card | [[PIGEON-007-steward-workflow-first-slice]], [[CF2-006-RO-Crate]], [[CF2-014-round-trip-RO-Crate]], [[FEAT-004-pigeon-madmp-edo]] |
| 10 · NovaCrate editing | socket-ux Editor; NovaCrate; RO-Crate Curation | `GET`/`PUT /api/v1/projects/{pid}/crate` (OCC); Fuseki graph `urn:edo:crate:<pid>`; `edo.crate.v1` `crate.committed`; NovaCrate iFrame contract (`LOAD_CRATE`, `UPDATE_CRATE`, `GET_CRATE`; `READY`, `CRATE_CHANGED`, `GET_CRATE_RESPONSE`) | ◐ crate session/commit and iFrame contract exist; **no return path** from a committed crate edit back to regimo records / RDMO answers (report open #1) | Return channel covered by existing cards; Pigeon wires configurable NovaCrate URL/WebView | [[PIGEON-002-config-credentials-hygiene]], [[PIGEON-007-steward-workflow-first-slice]], [[CF3-002-NovaCrate]], [[FEAT-005-novacrate-editing]], [[CF2-014-round-trip-RO-Crate]], [[UPL-001-optimistic-concurrency]] |
| 11 · Publish to OEP | Publication sockets (CF4) | OEMetadata rendering map and deposit path/auth; publication result URL | ✗ no `regimo__to__oep` map, no OEMetadata renderer, no deposit socket verified in EDO; Pigeon has only a provisional direct OEP client (`extractUrl` placeholder `/view/latest`) | Covered by existing OEP cards; Pigeon's provisional path is in [[PIGEON-007-steward-workflow-first-slice]] | [[PIGEON-007-steward-workflow-first-slice]], [[CF4-001-OEP-publication]], [[CF4-002-OEP-LinkML-Map]], [[FEAT-007-oep-publishing]], [[FEAT-008-oep-linkml]] |
| 12 · High-level repeat | Steward Workflow | Second journey (`HL`) linked to its `LL` journeys; distinct artefact set; low/high comparison | ◐ pipeline is generic (82 projects in ~25 s, report §"High-Level-Wiederholung"), but steps 9–11 were not repeated for an HL example; high-level run is open | Existing card [[REV-001-scalability-review]]; Pigeon models HL as a second journey | [[REV-001-scalability-review]], [[PIGEON-006-steward-workflow-model]], [[PIGEON-008-steward-workflow-dryrun-model-steps]] |

---

## 3 · Cross-cutting dependencies

| Dependency | State | Card / owner | Note for Pigeon |
|---|---|---|---|
| `edo-infra` CLI → library API | ☐ backlog | [[REF-004-edo-infra-as-library]] | Pigeon's Runtime Control calls it behind `RuntimePort`; no process supervision in Pigeon. |
| `rdmo-steward` CLI → library API | ☐ backlog | [[REF-005-rdmo-steward-as-library]] | Exporter/questionary admin and mapping preview/verify. |
| `fuseki-proto` CLI → library API | ☐ backlog | [[REF-006-fuseki-proto-as-library]] | Trip/transform/verify helpers and Fuseki lifecycle behind a typed API. |
| Questionary Wizard embed + context contract | ✗ missing | [[REF-007-questionary-wizard-embed-contract]] | Decided 7/10 say socket-ux owns the wizard; verified code has a route but no embed/context contract. |
| Declarative SMS source map (`sms__to__regimo`) | ✗ missing | [[REF-008-sms-to-regimo-declarative-map]] | Schema and sample records exist; map was removed 2026-12-06 and must be re-authored inside linkml-map. |
| `rdmo__to__madmp` map + parity gate | ✗ missing | [[REF-009-rdmo-to-madmp-map-parity]] | Folder has only a README; parity partner is `components/socket-rdmo/madmp-exporter`. |
| PID resolvers in enrichment sockets | ✗ missing (except instrument) | [[REF-010-pid-resolvers-socket-enrichment]] | `socket-instrument` has a real resolver; publication/publisher/founder still raise `NotImplementedError`. |
| Evidence/verdict read contract | ◐ partial | [[PIGEON-008-steward-workflow-dryrun-model-steps]], [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]] | Pigeon reads and displays verdicts; it never recomputes semantics. Gate verification source is still open ([[Steward-Workflow-and-Pigeon]] §6). |
| Registries / sync-state observability | ◐ present, read-only consumption target | [[PIGEON-004-edo-status-socket-observability]] | Out-of-band read; no bus membership. |
| NovaCrate return channel | ◐ existing cards | [[CF3-002-NovaCrate]], [[FEAT-005-novacrate-editing]], [[CF2-014-round-trip-RO-Crate]], [[UPL-001-optimistic-concurrency]] | Report open #1; no new card (already covered). |
| OEP publication | ✗ existing cards | [[CF4-001-OEP-publication]], [[CF4-002-OEP-LinkML-Map]], [[FEAT-007-oep-publishing]], [[FEAT-008-oep-linkml]] | Report open #2; no new card (already covered). |
| High-level repeat | ☐ planned | [[REV-001-scalability-review]] | Report open #6; no new card (already covered). |
| Storage / archiving strategy | ☐ open decision | — (report open #8, study checkbox 2 never ticked) | Not a Pigeon blocker; belongs on the EDO side. |

---

## 4 · What is already available (verified 2026-12-19)

- **Schema corpus** — `schema/source_models/pigeon/` (variants `oep`, `kit`, `dublin-core`,
  `schema/source_models/sms/sms-source-schema.yaml` (plus sample SMS records under
  `testing/sms/device-67*.json`), `schema/rdmo_model/rdmo.linkml.yaml`,
  `schema/target_models/madmp/madmp-edo.yaml`, `schema/target_models/regimo/regimo-schema.yaml`
  (+ `internal-format-spec.md`, `linkage-strategy.md`), `testing/rdmo/project-measurement-02/`.
- **Verified transformation** — `schema/transformations/madmp__to__regimo/map.linkml-map.yaml`
  (isomorphic graph, 41/41 checks per `schema/transformations/agnostic-trip.md` and the report).
- **Authoritative tooling** — `rdmo-steward` capabilities (`exporters`, `variants`, `preview`,
  `seed`, `dropin`, `feasibility`, `mapping_inspector`, `transformation_preview`,
  `transform_registry`, `tui`) and `fuseki-proto` (`trip`, `agnostic-trip`, `run_map`,
  `shacl_validate`, `ro_crate.py`).
- **UX bridge endpoints** — `components/socket-ux/src/socket_ux/api.py`:
  `GET /api/v1/projects` (line 210), `GET /api/v1/questionary/variants` (line 316, fellow+),
  `GET /api/v1/transformations` (line 331, fellow+),
  `GET /api/v1/projects/{pid}/values` (line 360),
  `GET`/`PUT /api/v1/projects/{pid}/crate` (lines 378 / 427),
  `GET /api/v1/events` (line 553), bus diagnostics under `/api/v1/bus/...`.
- **Crate commit + OCC** — `PUT /api/v1/projects/{pid}/crate` commits under optimistic
  concurrency to named Fuseki graph `urn:edo:crate:<pid>` and emits `edo.crate.v1`
  (`crate.committed`); the NovaCrate iframe contract exists in
  `frontend/vue-frontend/src/components/TheEditor.vue`.
- **Real resolver pattern** — `components/socket-instrument/src/socket_instrument/resolver.py:115`
  (`PIDINSTResolver`), wired in `cli.py:54`.
- **Frontend wizard route** — `frontend/vue-frontend/src/router/index.ts:36-40`:
  `/questionary`, name `questionary-wizard`, component `QuestionaryWizardView.vue`, `minRole: fellow`.

---

## 5 · What is missing, failing or mismatched (verified 2026-12-19)

These are the verified gaps that got their own EDO cards:

1. **Questionary Wizard has no embed/context contract** — route `/questionary` exists in the
   frontend; steps 2–5 delegate to RDMO (`window.settings?.rdmoUrl ?? "http://localhost:8000"`);
   steps 1 and 6 call socket-ux's `GET /api/v1/questionary/variants` and
   `GET /api/v1/transformations`; `components/socket-ux/src/socket_ux/questionary.py:36`
   only exposes `list_variants(schema_dir)`. There is no project-id/variant/RDMO-URL context
   contract, no embed mode, no origin/iframe/auth scheme, and no absent-state contract.
   → [[REF-007-questionary-wizard-embed-contract]]; update [[PIGEON-009-embedded-questionary-wizard]].
2. **`sms__to__regimo` map is missing** — `schema/source_models/sms/sms-source-schema.yaml`
   and `testing/sms/device-67*.json` exist, but `schema/transformations/README.md:39-47`
   records the 2026-12-06 removal of `sms__to__regimo` (SMS JSON:API envelope unwrapping
   was done by the engine). Meanwhile
   `infrastructure/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py:114-120` still sets
   `SMS_MAP_DEFAULT = SCHEMA_TRAFO_DIR / "sms__to__regimo" / "map.linkml-map.yaml"`, uses it
   as the `transform()` default (lines 364–368) and as `--sms-map` default (lines 517–519);
   the docstring (lines 10–16) still names rules S1–S16. The doc
   `schema/transformations/agnostic-trip.md` has the same stale names. The S1–S16 catalogue
   is still in `schema/transformations/patterns.md` (lines 180ff).
   → [[REF-008-sms-to-regimo-declarative-map]].
3. **`rdmo__to__madmp` map is missing and parity is undecided** — the folder has only
   `README.md` ("Status: to be authored"); the required `map.linkml-map.yaml` is absent.
   The parity partner is `components/socket-rdmo/madmp-exporter/` (declarative
   `madmp-export.mapping.yaml`); the parity verdict feeds the `Transformation` aggregate and
   `TransformationVerified` event. The usability plan decision (decision 2) is parallel +
   parity gate. Companion `pigeon__to__rdmo` (reserved, README only) and
   `pigeon__to__madmp` (README + `legacy-pigeon-to-madmp.linkml-map.yaml` only, re-author)
   are also open — tracked in the usability plan Phase 2 and [[CF2-011-Pigeon-RDMO-mapping]];
   they are **not** silently covered by REF-009.
   → [[REF-009-rdmo-to-madmp-map-parity]].
4. **PID resolvers missing in three sockets** — `socket-publication`
   (`socket_wiring.py:68-70`, DataCite DOI), `socket-publisher`
   (`socket_wiring.py:70-72`, ORCID + ROR), `socket-founder`
   (`socket_wiring.py:71-73`, ROR) raise `NotImplementedError` when no resolver is wired.
   `socket-instrument` already has a real `PIDINSTResolver` (`resolver.py:115`,
   `cli.py:54`) and is a pattern, not a gap. [[CF3-004-suggestion-engine]] is UI
   cross-reference validation, not resolver implementation — not a duplicate.
   → [[REF-010-pid-resolvers-socket-enrichment]].

Already covered by existing cards, so **no new card**:

- NovaCrate return channel → [[CF3-002-NovaCrate]], [[FEAT-005-novacrate-editing]], [[CF2-014-round-trip-RO-Crate]], [[UPL-001-optimistic-concurrency]].
- OEP publication → [[CF4-001-OEP-publication]], [[CF4-002-OEP-LinkML-Map]], [[FEAT-007-oep-publishing]], [[FEAT-008-oep-linkml]].
- High-level repeat → [[REV-001-scalability-review]].
- SHACL conflict F1 → already **closed** 2026-11-23 by [[CF2-007-hasContact-SHACL]] option 2 (candidate-list fallback; shape stays `sh:minCount 1`). The 2026-12-18 report still lists it as open — do not create a card.

---

## 6 · Corrections to the 2026-12-18 report and older references

- **F1 is already closed.** The report's open item #7 (`hasContact` `sh:minCount 1`) is
  stale: [[CF2-007-hasContact-SHACL]] records the 2026-11-23 decision (option 2,
  candidate-list fallback in the maDMP exporter; shape not relaxed).
- **SMS source schema exists.** Report line 176 says the old `sms-source-schema.yaml` was
  removed with `sms__to__regimo`; in the current tree
  `schema/source_models/sms/sms-source-schema.yaml` exists (and `testing/sms/` holds the
  sample records). What is missing is the **map**, not the schema.
- **Instrument resolver is real.** Report line 354 groups all sockets as "Resolver noch
  `NotImplementedError`"; `socket-instrument` has a real `PIDINSTResolver`
  (`resolver.py:115`, `cli.py:54`). The resolvers still missing are publication, publisher
  and founder.
- **Old `07_Fragments/scripts/...` paths** (report lines 128, 247, 263; also older card
  prose) are historical. Canonical locations are now under `schema/` and `testing/`
  (e.g. `schema/source_models/sms/sms-source-schema.yaml`, `testing/sms/`,
  `testing/rdmo/project-measurement-02/`).
- **`rdmo__to__madmp` folder exists** (README scaffold only) even though the usability
  plan (2026-12-06) said "missing folder entirely".

---

## 7 · Workflow sequencing / orchestration — recommendation

The user asked whether a workflow sequencer (Robot Framework) should be used. Recommendation:

- **Do not make Robot Framework the workflow state machine of record.** Pigeon's Journey
  state must stay derived from artefacts and evidence ([[PIGEON-006-steward-workflow-model]],
  [[Pigeon Context Map]] §9 decision 12); EDO tools own the authoritative actions and
  verdicts. A sequencer must not become a second state store.
- **For the EDO feasibility workflow itself**, prefer thin Python orchestration over the
  authoritative libraries/use cases (`edo_infra`, `rdmo_steward`, `fuseki_proto`) plus
  explicit verdict/evidence records. Avoid a heavy engine (Prefect/Dagster/Airflow/Temporal/
  Argo) until real scheduling, retry or observability needs exist.
- **Robot Framework is a good acceptance/E2E layer**, not the runtime engine: keywords
  wrapping `edo-infra`, `rdmo-steward`, `fuseki-proto` and Pigeon's REST API, run as a
  steward-readable runbook per step/journey (Process/RequestsLibrary/custom keywords),
  producing reports as evidence. Use it when human-readable runbooks and CI acceptance
  matter; plain Python/pytest covers library-level sequencing. Pin the version and keep
  keywords thin. The concrete first server-independent runbook tranches (R1–R3), deferred
  tranches and layout are in [[Robot-Runbooks-and-Pigeon]].

---

## 8 · Traceability

- **Strategic design:** [[Pigeon Context Map]] §2, §5, §6, §7, §9 · [[Pigeon DDD]] ·
  [[Steward-Workflow-and-Pigeon]] §2–§4, §6 · [[Journey-Note-Shape]] ·
  [[Robot-Runbooks-and-Pigeon]].
- **EDO side:** [[00_Index]] · fragments 01–12 ·
  `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md`
  · [[Pigeon-to-regimo-usability-plan]] · `schema/transformations/README.md` ·
  `schema/transformations/agnostic-trip.md` · `schema/transformations/patterns.md`.
- **New EDO gap cards:** [[REF-007-questionary-wizard-embed-contract]] ·
  [[REF-008-sms-to-regimo-declarative-map]] ·
  [[REF-009-rdmo-to-madmp-map-parity]] ·
  [[REF-010-pid-resolvers-socket-enrichment]].
- **Related existing cards:** [[REF-004-edo-infra-as-library]] ·
  [[REF-005-rdmo-steward-as-library]] · [[REF-006-fuseki-proto-as-library]] ·
  [[PIGEON-009-embedded-questionary-wizard]] · [[PIGEON-008-steward-workflow-dryrun-model-steps]] ·
  [[PIGEON-007-steward-workflow-first-slice]] · [[CF2-004-LinkML-Map]] ·
  [[CF2-012-transformation-registry]] · [[CF2-014-round-trip-RO-Crate]] ·
  [[CF3-002-NovaCrate]] · [[CF4-001-OEP-publication]] · [[CF4-002-OEP-LinkML-Map]] ·
  [[FEAT-004-pigeon-madmp-edo]] · [[FEAT-005-novacrate-editing]] ·
  [[FEAT-007-oep-publishing]] · [[FEAT-008-oep-linkml]] ·
  [[FEAT-015-transformation-registry]] · [[FEAT-017-madmp-mapping-specs]] ·
  [[REV-001-scalability-review]] · [[CF2-005-DMP-SMS-linkage]] ·
  [[CF2-007-hasContact-SHACL]].
- **Code anchors:** `schema/source_models/{pigeon,sms}`, `schema/rdmo_model/rdmo.linkml.yaml`,
  `schema/target_models/{madmp,regimo}`, `schema/transformations/**`,
  `components/socket-rdmo/rdmo-steward/src/rdmo_steward/**`,
  `components/socket-rdmo/madmp-exporter/**`,
  `infrastructure/fuseki-proto/tool/src/fuseki_proto/{trip,agnostic_trip,ro_crate}.py`,
  `components/socket-ux/src/socket_ux/{api,questionary}.py`,
  `frontend/vue-frontend/src/router/index.ts`,
  `frontend/vue-frontend/src/views/QuestionaryWizardView.vue`,
  `frontend/vue-frontend/src/components/TheEditor.vue`,
  `components/socket-{publication,publisher,founder,instrument}/src/**/socket_wiring.py`
  and `components/socket-instrument/src/socket_instrument/{resolver,cli}.py`.
