---

kanban-plugin: board

---

## Backlog (unscoped)

- [ ] [[REV-001-scalability-review]] 12 — High Level Wiederholung: Skalierbarkeitsanalyse & Lessons Learned


## EDO — EPICS

- [ ] 🔴 [[CF1]] Access available source of Information
- [ ] 🔵 [[CF2]] Present information in suitable form to system subcomponents
- [ ] 🟢 [[CF3]] Present an easy way to edit metadata for the author
- [ ] 🟡 [[CF4]] Use programming interfaces of target platforms to publish and search metadata


## Releases

- [x] **R1 `v0.3.0` — Wed 2026-12-02** — Foundation: [[FEAT-001]] (+ [[FEAT-010]]) · [[REL-003]] ✅ shipped
- [x] **R2 `v0.4.0` — shipped Wed 2026-12-03** — Admin & export: [[FEAT-011]], [[FEAT-003]], [[FEAT-013]], [[FEAT-015]] (registry slice), [[FEAT-018]] (round-trip RO-Crate) · [[REL-004]] ✅ shipped · patch `v0.4.2` shipped Thu 2026-12-04 (crate composer/zip/copy, canonical ontology models, rel-status TOOL-003/004)
- [ ] **R3 `v0.5.0` — Mon 2026-12-07** *(pulled forward from Wed 12-16)* — Semantic layer: [[FEAT-004]], [[FEAT-012]], [[FEAT-016]], [[FEAT-017]] · [[REL-005]]
- [ ] 🔵 [[FEAT-018]] Round-Trip RO-Crate (self-sufficient reproducible provenance) — **active** · T01+T02 shipped in `v0.4.0`, composer/zip/copy in `v0.4.2` · [[CF2-014-round-trip-RO-Crate]] T03 (auto-emission) open · crate home `Artefacts/09_ROCrates/` · branch `feat/roundtrip-ro-crate`
- [ ] **R4 `v0.6.0` — Wed 2026-12-23** — Assistance & curation *(holiday-slim)*: [[FEAT-009]], [[FEAT-005]], [[FEAT-014]] · [[REL-006]]
- [ ] **R5 `v0.7.0` — Wed 2026-12-30** — Workbench & discovery *(holiday-slim)*: [[FEAT-006]], [[FEAT-002]] · [[REL-007]]
- [ ] **R6 `v0.8.0` — Wed 2027-01-06** — Publishing capstone: [[FEAT-007]], [[FEAT-008]] · [[REL-008]]


## Features

- [x] 🔵 [[FEAT-001]] RDMO Questionary Install & Pigeon Catalog Toolchain — 100% (27/27 subtasks done) · Scenario 1 + 2 verified · shipped in `v0.3.0` · branch `feat/rdmo-questionary-install` (merged)
- [ ] 🔴 [[FEAT-002]] Subject Search
- [x] 🔴 [[FEAT-003]] Complete the maDMP Export — done · shipped via socket-rdmo PR #4 (squash-merged `1e55527`) · story [[CF1-008-maDMP-cost-mapping]] done · gap triage done via [[FEAT-016]] (PR #6) · branch `feat/madmp-export-complete` (merged)
- [ ] 🟢 [[FEAT-004]] Pigeon to maDMP Mapping
- [ ] 🟢 [[FEAT-005]] NovaCrate RO-Crate Editing
- [ ] 🟢 [[FEAT-006]] UI Uplift
- [ ] 🟢 [[FEAT-009]] Suggestion Engine and Knowledge Base
- [ ] 🟡 [[FEAT-007]] OEP Publishing
- [ ] 🟡 [[FEAT-008]] OEP LinkML Map
- [x] 🔴 [[FEAT-010]] Support the Datasteward Adapting RDMO — done · merged via PR #3 (`c097c36`)
- [ ] 🔵 [[FEAT-012]] Schema Unification and Term Linking — R3 · story [[CF2-011-Pigeon-RDMO-mapping]] (Pigeon→RDMO-standard mapping) · branch `feat/schema-term-unification`
- [ ] 🔵 [[FEAT-014]] Schema-Driven Questionary Generation — backlog · follow-up to [[FEAT-012]] · branch `feat/schema-questionary-generation`
- [x] 🔴 [[FEAT-013]] DOI Drop-in via the Questionary TUI — done (R2 / [[REL-004]]) · T01–T05 done · branch `feat/doi-dropin-tui`
- [x] 🔴 [[FEAT-011]] edo-infra Textual Admin TUI — done · story [[CF2-010-admin-TUI]] T01–T04 (12/12) · questionary mgmt, projects (DOI drop-in), instance actions + confirm gates, streaming output · infrastructure `cb8c7c7`…`a38ba48` · branch `feat/edo-infra-admin-tui`
- [x] 🔴 [[FEAT-015]] Declarative Transformation Registry (linkml-map-first) — done · story [[CF2-012-transformation-registry]] T01–T04 (14/14) · registry discover 4 specs / 0 errors · socket-rdmo `4cb1bb3` · [[CF2-013-mapping-TUI]] (Mapping TUI M1–M3) still open under it · branch `feat/transformation-registry`
- [x] 🔴 [[FEAT-016]] Close the Answered-but-Not-Exported Gap — done · story [[CF1-009-maDMP-remaining-mapping]] T01–T05 (15/15) · register #19–#26 decided, 5 linkml-map harnesses engine-equality PASS, live #14 IDENTICAL, gaps 49 → 3 · merged via socket-rdmo PR #6 (`87074ca`)
- [ ] 🔵 [[FEAT-017]] Catalog-Agnostic Declarative maDMP Mapping — R3 candidate · per-catalog specs, coverage closure, traceability gate, linkml-map path · branch `feat/madmp-mapping-specs`
- [ ] 🔵 [[FEAT-019]] Declarative Forward + Inverse Transformations (Lossless Round Trip) — backlog · one linkml-map per transformation + its inverse, round trip (forward → inverse → compare) proves losslessness/structure preservation · branch `feat/inverse-transformations`


## CF1 · Backlog

- [ ] 🔴 [[CF1-002-T01]] Define subject-search requirements & query model
	  - [ ] 🔴 [[CF1-002-T01-S01]] Restate search flows + tooling decision (Pigeon/Python)
	  - [ ] 🔴 [[CF1-002-T01-S02]] Define the ontology-aware query/index model over the databus
- [ ] 🔴 [[CF1-002-T02]] Implement subject-search backend & query API
	  - [ ] 🔴 [[CF1-002-T02-S01]] Expose the subject-search query API over the databus
	  - [ ] 🔴 [[CF1-002-T02-S02]] Add subject ranking + auth (JWT, spec v2) + missing-source fallback
- [ ] 🔴 [[CF1-002-T03]] Build the subject-search user interface
	  - [ ] 🔴 [[CF1-002-T03-S01]] Search input + elastic candidate-dataset result listing
	  - [ ] 🔴 [[CF1-002-T03-S02]] Link results to reuse / describe / enrich entry points
- [ ] 🔴 [[CF1-002-T04]] Validate the subject-search scenario end-to-end
	- [ ] 🔴 [[CF1-002-T04-S01]] Run the search flows against populated candidate data


## CF2 · Backlog

- [ ] 🔵 [[CF2-011-T01]] Inventory Pigeon attributes vs. the standard RDMO attribute tree (per variant)
	- [ ] 🔵 [[CF2-011-T01-S01]] Extract the Pigeon attribute inventory (per variant) from the XML sources
	- [ ] 🔵 [[CF2-011-T01-S02]] Match against the RDMO standard attribute tree; classify mapped / EDO-internal / unmapped
- [ ] 🔵 [[CF2-011-T02]] Author the machine-readable Pigeon→RDMO-standard mapping artifacts
	- [ ] 🔵 [[CF2-011-T02-S01]] Define the mapping file format + loader conventions
	- [ ] 🔵 [[CF2-011-T02-S02]] Author the per-variant mapping files + update `rdmo_mapping.md`
- [ ] 🔵 [[CF2-011-T03]] Make the maDMP exporter / FEAT-004 consume the mapping
	- [ ] 🔵 [[CF2-011-T03-S01]] Wire the loader into the exporter mapping spec / renderer
	- [ ] 🔵 [[CF2-011-T03-S02]] Verify end-to-end export of a Pigeon project (live smoke) + document EDO-internal decisions
- [ ] 🔵 [[CF2-009-questionary-generation]] Generate RDMO questionary artifacts from a platform schema ([[FEAT-014]])
- [ ] 🔵 [[CF2-013-mapping-TUI]] Mapping TUI — generate/edit/run mappings (bespoke renderer vs linkml-map), parametrised performance comparison; M1 = linkml-map renderer v2 identical on the seed · *in-progress* · story card ([[CF2-013-mapping-TUI]])
- [ ] 🔵 [[CF2-013-T02]] TUI generate/edit screens with loud spec validation
	- [ ] 🔵 [[CF2-013-T02-S01]] Generate screen: scaffold a mapping spec from schema/answers
	- [ ] 🔵 [[CF2-013-T02-S02]] Edit screen: spec editing with loud validation errors
- [ ] 🔵 [[CF2-013-T03]] TUI run + compare screens (engine parametrisation, timing + trace report)
	- [ ] 🔵 [[CF2-013-T03-S01]] Run screen: execute either engine over a spec + seed
	- [ ] 🔵 [[CF2-013-T03-S02]] Compare screen: parametrised timing + trace-matrix report
- [ ] 🔵 [[CF2-014-round-trip-RO-Crate]] Round-trip RO-Crate: emit, consume and verify transformation reproducibility ([[FEAT-018]]) · *in-progress* · T01+T02 done · story card ([[CF2-014-round-trip-RO-Crate]])
- [ ] 🔵 [[CF2-014-T03]] Emission on every round trip + docs/tests *(stretch)*
	- [ ] 🔵 [[CF2-014-T03-S01]] Auto-emit from the run/compare path + store one example crate
	- [ ] 🔵 [[CF2-014-T03-S02]] Documentation + regression tests (reproducibility round-trip test)


## CF3 · Backlog

- [ ] 🟢 [[CF3-003-T01]] Define the iKG data model (RO-Crate based)
	  - [ ] 🟢 [[CF3-003-T01-S01]] Specify entities / relationships from RO-Crate
	  - [ ] 🟢 [[CF3-003-T01-S02]] Specify provenance + semantic rules layer
- [ ] 🟢 [[CF3-003-T02]] Load / canonicalise RO-Crate into the iKG
	  - [ ] 🟢 [[CF3-003-T02-S01]] Implement RO-Crate → iKG ingestion pipeline
	  - [ ] 🟢 [[CF3-003-T02-S02]] Incremental update + provenance retention + tests
- [ ] 🟢 [[CF3-003-T03]] Ranked semantic query API for recommendations
- [ ] 🟢 [[CF3-003-T04]] Seed iKG from external knowledge graphs (ORKG / HKG)
- [ ] 🟢 [[CF3-004-T01]] Options-list generation from iKG + scientific context
- [ ] 🟢 [[CF3-004-T02]] Dynamic context augmentation of options lists
- [ ] 🟢 [[CF3-004-T03]] Suggestion presentation + accept/modify/reject UI
	  - [ ] 🟢 [[CF3-004-T03-S01]] Wire Suggestion Engine output into the metadata UI
	  - [ ] 🟢 [[CF3-004-T03-S02]] Implement accept / modify / reject interaction + refinement
- [ ] 🟢 [[CF3-004-T04]] Validation engine + real-time completeness scoring
	  - [ ] 🟢 [[CF3-004-T04-S01]] Completeness scoring + per-step feedback
	  - [ ] 🟢 [[CF3-004-T04-S02]] Value-format / mandatory-field validation rules
- [ ] 🟢 [[CF3-004-T05]] Cross-reference validation (ORCiD / PIDINST / ROR)


## CF4 · Backlog

- [ ] 
- [ ] 🟡 [[CF4-001-T01]] Research OEP requirements (format, mandatory metadata, auth, API)
	  - [ ] 🟡 [[CF4-001-T01-S01]] Investigate OEP format + mandatory metadata
	  - [ ] 🟡 [[CF4-001-T01-S02]] Resolve OEP authentication + publication API
- [ ] 🟡 [[CF4-001-T02]] Define internal-format → OEP transformation & publishing process
	  - [ ] 🟡 [[CF4-001-T02-S01]] Specify transformation steps using the [[FEAT-008]] LinkML map
	  - [ ] 🟡 [[CF4-001-T02-S02]] Document the end-to-end publishing workflow
- [ ] 🟡 [[CF4-001-T03]] Implement the OEP publishing client (API + auth)
	  - [ ] 🟡 [[CF4-001-T03-S01]] Implement the API client with authentication
	  - [ ] 🟡 [[CF4-001-T03-S02]] Publish call + error handling / retries
- [ ] 🟡 [[CF4-001-T04]] Execute + document the test publication
	  - [ ] 🟡 [[CF4-001-T04-S01]] Test-publish a sample object to OEP
	  - [ ] 🟡 [[CF4-001-T04-S02]] Document the result on OEP (screenshots, links)
- [ ] 🟡 [[CF4-002-T01]] Determine the OEP target schema & required fields
	  - [ ] 🟡 [[CF4-002-T01-S01]] Research the OEP schema + required fields
	  - [ ] 🟡 [[CF4-002-T01-S02]] Inventory internal-format fields → OEP field mapping
- [ ] 🟡 [[CF4-002-T02]] Write the LinkML Map internal-format → OEP
	  - [ ] 🟡 [[CF4-002-T02-S01]] Author the LinkML Map file
	  - [ ] 🟡 [[CF4-002-T02-S02]] Align the internal-format source referencing with the map
- [ ] 🟡 [[CF4-002-T03]] Test & validate the map on instance data
	  - [ ] 🟡 [[CF4-002-T03-S01]] Transform test instances through the map
	  - [ ] 🟡 [[CF4-002-T03-S02]] Run validation + iterate until instances conform


## PIGEON — Steward Interface

- [x] 🔵 [[PIGEON-001-headless-rest-backend]] Headless REST backend (Phase 1) — done (infrastructure/pigeon `71a4f6f`)
- [x] 🔵 [[PIGEON-002-config-credentials-hygiene]] Config, credentials & boundary hygiene (Phase 1) — done (`71a4f6f`)
- [x] 🔵 [[PIGEON-003-runtime-control-facade]] Runtime Control facade (Phase 2) — done (`71a4f6f`)
- [x] 🔵 [[PIGEON-004-edo-status-socket-observability]] EDO status & socket observability (Phase 2) — done (`71a4f6f`)
- [x] 🔵 [[PIGEON-005-exporter-questionary-admin]] Exporter & Questionary Admin facade (Phase 2) — done (`71a4f6f`)
- [ ] 🔵 [[PIGEON-006-steward-workflow-model]] Steward workflow model — *in-progress* · transformation slice T01–T06 done (`infrastructure/pigeon` working tree, 527 tests) · remaining: journeys, gates, step catalogue 01–12, note rendering, `/api/v1/journeys` · story card ([[PIGEON-006-steward-workflow-model]])
	- [x] 🔵 [[PIGEON-006-T01-transformation-registry-facade]] Transformation registry facade — done
	- [x] 🔵 [[PIGEON-006-T02-transformation-detail-provenance]] Transformation detail + provenance — done
	- [x] 🔵 [[PIGEON-006-T03-transformation-verification-evidence]] Transformation verification + evidence — done
	- [x] 🔵 [[PIGEON-006-T04-three-transformation-ways-demo]] Three transformation ways + fixture demo — done
	- [x] 🔵 [[PIGEON-006-T05-step-06-07-state-evidence-provider]] Step 06/07 state evidence provider — done
	- [x] 🔵 [[PIGEON-006-T06-transformation-desktop-cockpit]] Transformation desktop cockpit — done
- [ ] 🔵 [[PIGEON-007-steward-workflow-first-slice]] Steward workflow first slice — backlog
- [ ] 🔵 [[PIGEON-008-steward-workflow-dryrun-model-steps]] Steward workflow dry-run model steps — backlog
- [ ] 🔵 [[PIGEON-009-embedded-questionary-wizard]] Embedded questionary wizard — backlog
- [ ] 🔵 [[PIGEON-010-round-trip-ro-crate]] Round-trip RO-Crate — backlog
- [ ] 🔵 [[PIGEON-011-edo-bridge]] EDO Bridge (communication model, regimo-core impulses, RDMO getter/Fuseki triggers) — backlog
	- [ ] 🔵 [[PIGEON-011-T01-edo-bridge-contract-foundation]] EDO Bridge contract & foundation (serial) — backlog
	- [ ] 🔵 [[PIGEON-011-T02-communication-model-adapter]] Communication model & overview anchor adapters — backlog
	- [ ] 🔵 [[PIGEON-011-T03-regimo-core-impulses-adapter]] regimo-core impulses adapter & bridge — backlog
	- [ ] 🔵 [[PIGEON-011-T04-rdmo-getter-trigger-adapter]] RDMO getter trigger adapter & bridge — backlog
	- [ ] 🔵 [[PIGEON-011-T05-fuseki-trigger-adapter]] Fuseki trigger adapter & bridge — backlog
	- [ ] 🔵 [[PIGEON-011-T06-edo-bridge-rest-api]] EDO Bridge REST API — backlog
	- [ ] 🔵 [[PIGEON-011-T07-edo-bridge-desktop-ui]] EDO Bridge desktop UI (anchored on overview graph) — backlog
	- [ ] 🔵 [[PIGEON-011-T08-docs-degradation-e2e]] EDO Bridge docs, degradation & e2e — backlog
- [ ] 🔵 [[PIGEON-012-novacrate-ro-crate-display]] NovaCrate RO-Crate display via running NovaCrate (Vue iframe parity) — backlog
	- [ ] 🔵 [[PIGEON-012-T01-novacrate-display-contract-foundation]] NovaCrate display contract foundation (serial) — backlog
	- [ ] 🔵 [[PIGEON-012-T02-novacrate-availability-embed-config]] NovaCrate availability & embed config adapter — backlog
	- [ ] 🔵 [[PIGEON-012-T03-novacrate-webview-bridge-host]] NovaCrate WebView host & iframe bridge — backlog
	- [ ] 🔵 [[PIGEON-012-T04-desktop-crate-display-integration]] Desktop RO-Crate display integration — backlog
	- [ ] 🔵 [[PIGEON-012-T05-novacrate-embed-rest-descriptor]] NovaCrate embed descriptor REST API — backlog
	- [ ] 🔵 [[PIGEON-012-T06-novacrate-docs-degradation-e2e]] NovaCrate docs, degradation & e2e — backlog
- [ ] 🔵 [[PIGEON-013-edo-bridge-iframe-app]] EDO Bridge as iframe web app (NovaCrate-parity look & feel, EDO embedding) — backlog
	- [ ] 🔵 [[PIGEON-013-T01-bridge-iframe-app-foundation]] Bridge iframe app foundation (serial) — backlog
	- [ ] 🔵 [[PIGEON-013-T02-bridge-overview-anchor-ui]] Bridge overview anchor UI — backlog
	- [ ] 🔵 [[PIGEON-013-T03-bridge-communication-model-impulses-ui]] Bridge communication model + regimo-core impulses UI — backlog
	- [ ] 🔵 [[PIGEON-013-T04-bridge-triggers-ui]] Bridge triggers UI — backlog
	- [ ] 🔵 [[PIGEON-013-T05-bridge-iframe-messenger-context]] Bridge iframe messenger + context/state handling — backlog
	- [ ] 🔵 [[PIGEON-013-T06-edo-vue-bridge-embed]] EDO Vue bridge embed — backlog
	- [ ] 🔵 [[PIGEON-013-T07-bridge-deploy-docs-degradation-e2e]] Bridge deploy, docs, degradation & e2e — backlog
- [ ] 🔵 [[BUG-002]] Pigeon transformation screen: show Fuseki-bound Turtle triples on one screen (remove dead Ways button, merge tabs) — open


## REF · Pigeon→EDO dependencies

- [ ] 🔵 [[REF-001-Pigeon-questionary]] Pigeon questionary — draft (reference card)
- [ ] 🔵 [[REF-004-edo-infra-as-library]] edo-infra as library — in-progress
- [ ] 🔵 [[REF-005-rdmo-steward-as-library]] rdmo-steward as library — in-progress
- [ ] 🔵 [[REF-006-fuseki-proto-as-library]] fuseki-proto as library — backlog
- [ ] 🔵 [[REF-007-questionary-wizard-embed-contract]] Questionary wizard embed contract — backlog
- [x] 🔴 [[REF-008-sms-to-regimo-declarative-map]] SMS → regimo declarative map — done
- [ ] 🔵 [[REF-009-rdmo-to-madmp-map-parity]] RDMO → maDMP map parity — backlog · blocked on path decision ([[REF-014-rdmo-to-madmp-declarative-feasibility]])
- [x] 🔴 [[REF-010-pid-resolvers-socket-enrichment]] Real PID resolvers for enrichment sockets — done
- [ ] 🔵 [[REF-011-socket-resolver-linkml-maps]] Socket resolver linkml-maps & shared runner — in-progress
- [x] 🔴 [[REF-012-procedural-transformation-java-codegen]] Procedural transformation plans as Java classes — done
- [x] 🔴 [[REF-013-business-imperative-movement]] Business-imperative movement into plan.yaml — done
- [x] 🔴 [[REF-014-rdmo-to-madmp-declarative-feasibility]] rdmo__to__madmp declarative feasibility finding — done


## In Progress



## Done

- [x] 🔴 [[REF-002-ACL-check]] ACL check — done
- [x] 🔴 [[REF-003-core-deepening]] Core deepening — done
- [x] 🔵 [[CF2-014-T01]] RO-Crate profile + writer for round trips — done (T01+T02, `feat/roundtrip-ro-crate`)
	- [x] 🔵 [[CF2-014-T01-S01]] Define the crate profile + folder/naming convention (`09_ROCrates/README.md`)
	- [x] 🔵 [[CF2-014-T01-S02]] Implement the crate writer reusing the harness components
- [x] 🔵 [[CF2-014-T02]] TUI consumption: verify reproducibility from a crate — done
	- [x] 🔵 [[CF2-014-T02-S01]] Crate reader + re-execution verifier (loud verdict + diff)
	- [x] 🔵 [[CF2-014-T02-S02]] Crate browser screen: list, evidence pane, guided re-run
- [x] 🔴 [[CF2-013-T01]] linkml-map-backed renderer v2: identical maDMP on the seed (M1)
	  — done (2026-12-03, `feat/mapping-tui`: S01 spec `4ce1bbc` + S02 adapter `47be501` + S03 gate — all subtasks in Done; M1 VERIFIED via `verify_m1_parity.py`)
	- [x] 🔴 [[CF2-013-T01-S03]] M1 verification harness: bespoke ≡ v2 on the seed (compare harness + structural gate)
	  — done (2026-12-03, `feat/mapping-tui`: `verify_m1_parity.py` — field-level recursive diff, 66 leaf paths, 0 deviations; structural checks 37/37 BOTH engines; M1 toggled on [[CF2-013-mapping-TUI]]; harness family 10/10 PASS)
	- [x] 🔴 [[CF2-013-T01-S02]] Django-free engine adapter (linkml-map → maDMP document)
	  — done (2026-12-02, `feat/mapping-tui` `47be501`: `assemble_document()` full-document assembly from derivations + bundled-mapping specs; `SECTION_DERIVATIONS` covers all 11 bespoke sections (dmp_id driver-only); metadata wire-form fix `standard` → `metadata_standard_id`; documented gaps (person contributor_id, certified_with #12/#25); 31 pytest + 9/9 harnesses + pyright clean)
	- [x] 🔴 [[CF2-013-T01-S01]] Author `answers__to__madmp` linkml-map spec (seed parity target; absorbs remaining-section derivations, on demand)
	  — done (2026-12-07, `feat/mapping-tui` `4ce1bbc`: all remaining bespoke sections absorbed as row-level derivations + driver assembly; 9/9 harnesses PASS, discover 4/0)
- [x] 🔵 [[CF2-010-T02]] Questionary management view (reuse `rdmo_questionary_tui`) — done (list/preview/add/remove on the FEAT-010 machinery, injectable connection for tests; 35 tests, pyright 0/0, infrastructure `eae7a83`)
	- [x] 🔵 [[CF2-010-T02-S01]] Variant list + install state (reuse inspect/list machinery) — done (`variant_states()` on `orm_ops.inspect_script`; `QuestionaryScreen` refresh via thread worker + `call_from_thread`; pilot test, infrastructure `eae7a83`)
	- [x] 🔵 [[CF2-010-T02-S02]] Preview + add/remove actions wired to the package API — done (`preview_text()` reuses `preview.preview_variant`; add/remove on `orm_ops` payloads via `run_in_host`; remove behind the reusable confirm gate, results in the output pane; infrastructure `eae7a83`)
- [x] 🔵 [[CF2-010-T03]] Projects & instance views with confirm gates *(stretch, Sprint 2)* — done (S01 `ProjectScreen` + S02 confirm gates; infrastructure `c3bd67f`+`5f7aa9f`)
	- [x] 🔵 [[CF2-010-T03-S01]] Project actions (DOI with catalog picker + feasibility reuse, datapackage, add-dataset) — done (`ProjectScreen`, `p`: DOI input + installed-catalog RadioSet + `c` feasibility check + create-when-FEASIBLE on the FEAT-013 machinery; datapackage/add-dataset run via the palette option forms; 40 tests, infrastructure `c3bd67f`)
- [x] 🔵 [[CF2-010-T01]] Scaffold the Textual app + command palette over the edo-infra CLI — done (S01 via [[CF2-012-T04]] + `tui` extra; S02 palette: click-introspected catalog, auto-generated option form, `python -m edo_infra` worker subprocess, output screen; 27 tests, infrastructure `cb8c7c7`+`062608d`)
	- [x] 🔵 [[CF2-010-T01-S01]] Scaffold the TUI app + `tui` entry point + textual extra (lazy import) — done (delivered by [[CF2-012-T04]] + extra completion: `EdoAdminApp` in `admin_tui_app.py`, `edo-infra tui`, `textual` now the `tui` optional-dependency with loud exit-2 error when missing; 23 tests)
- [x] 🔵 [[CF2-010-T04]] Live output pane + testability *(stretch, Sprint 2)* — done (streaming pane + chip + cancel, offline test gate; 42 passed, infrastructure `74c2af7`+`a38ba48`)
	- [x] 🔵 [[CF2-010-T04-S01]] Streaming output pane + exit-status surface (two-env pattern) — done (OutputScreen streaming mode: lines appended live from the palette worker, chip RUNNING/OK/FAILED/CANCELLED, `x` cancels the running child; infrastructure `74c2af7`)
	- [x] 🔵 [[CF2-010-T04-S02]] Unit tests with injected connections + headless TUI tests — done (reconciled: FakeConn coverage from the T02/T03 commits + headless pilots in test_admin_tui.py; `live` marker registered, `pytest -m "not live"` green; infrastructure `a38ba48`)
- [x] 🔵 [[CF2-012-T03]] Transformation abstraction: bespoke + linkml-map engines (extend, don't transform; cost slice migrated) — done (S01–S05; socket-rdmo `5befbf9`, `0f339ef`+`22ac3ea`, `702ae61`, `4e15c69`)
- [x] 🔴 [[CF1-009-T05]] Apply mapping decisions + verify parity (bespoke baseline vs `answers__to__madmp` derivations) — done · bespoke renderer/mapping/traceability carry all T02–T04 decisions; 5/5 harnesses engine-equality PASS, live #14 IDENTICAL, gaps 49 → 3 (merged via socket-rdmo PR #6 `87074ca`)
	- [x] 🔴 [[CF1-009-T05-S01]] Apply mapping-spec edits (canonical `madmp-export.mapping.yaml`) — done (4 sources + `certified_with` `default: ''`; #25 resolved — yesno widget has no option URI, option-map impossible)
	- [x] 🔴 [[CF1-009-T05-S02]] Verify fresh UI export IDENTICAL + derivation parity; register EDO-internal decisions — done (live plugin render == offline render.json; gaps 49 → 3; register #25 re-worded + changelog 2026-12-06)
- [x] 🔴 [[CF1-009-T04]] Decide clusters (e) people & funders, (f) sharing & legal — done (18/18 decided via the [[CF2-013-mapping-TUI]] decision→derivation→verification loop per the `linkml-map-seed` skill: **5 mapped** — `funder/{id,name}` + `coordination/name` (person) confirmed **already exported** by the bespoke mapping (trace-coverage artifacts, trace fix in T05); `sharing/repository` → after-distribution `host.title` **fallback** candidate behind `preservation/repository` (`Host` derivation extended, slice 5 + `verify_repository_host.py` PASS, `verify_host.py` filter updated same-iteration, `discover` clean); `preservation/certification` KEEP-MAPPED (option-map `0`→empty fix in T05) — and **13 EDO-internal** (register #26); register #24/#25; triage (e)/(f) annotated; all 5 harnesses + `discover` green)
	- [x] 🔴 [[CF1-009-T04-S01]] Cluster (e) people & funders: mapped or EDO-internal — done (bespoke probe: funder + coordination person already exported — gap list was a trace-coverage artifact; 3 EDO-internal)
	- [x] 🔴 [[CF1-009-T04-S02]] Cluster (f) sharing & legal: mapped or EDO-internal — done (sharing/repository MAPPED → Host fallback; certification KEEP-MAPPED w/ T05 option-map fix; 10 EDO-internal)
- [x] 🔴 [[CF1-009-T03]] Decide clusters (c) reuse & usage, (d) metadata & quality — done (17/17 decided via the [[CF2-013-mapping-TUI]] decision→derivation→verification loop per the `linkml-map-seed` skill: 3 **mapped** rows — `dataset/uri` → after-distribution `access_url` (`AccessUrl` + `verify_access_url.py`), `metadata/standards` collection → `dataset.metadata[*].standard` (`MetadataStandard` + `verify_metadata.py`, target schema extended with optional `Metadata` block) — and 14 **EDO-internal** (register #23); register #21–#23; triage (c)/(d) annotated; all 4 harnesses + `discover` green)
	- [x] 🔴 [[CF1-009-T03-S01]] Cluster (c) reuse & usage: mapped or EDO-internal — done (dataset/uri MAPPED → AccessUrl; 8 EDO-internal)
	- [x] 🔴 [[CF1-009-T03-S02]] Cluster (d) metadata & quality: mapped or EDO-internal — done (metadata/standards MAPPED → MetadataStandard ×2; 6 EDO-internal)
- [x] 🔴 [[CF1-009-T02]] Decide clusters (a) dates & phases, (b) storage & versioning — done (pilot for CF2-013: 14/14 values decided — 1 **mapped**: `storage/type` → during-distribution `host.title` as the linkml-map `Host` derivation in `schema/transformations/answers__to__madmp/` + `verify_host.py` PASS, `verify_cost.py` regression PASS, registry `discover` clean; 13 **EDO-internal** (register #20); gap register #19/#20 in `madmp-exporter/docs/catalog-gaps.md`; triage annotated)
	- [x] 🔴 [[CF1-009-T02-S01]] Cluster (a) dates & phases: mapped or EDO-internal — done (8/8 EDO-internal: 6 process dates, archiving date, deletion; alternatives declined by user)
	- [x] 🔴 [[CF1-009-T02-S02]] Cluster (b) storage & versioning: mapped or EDO-internal — done (storage/type MAPPED → Host derivation; versioning×3, software_documentation, size/volume EDO-internal)
- [x] 🔴 [[CF1-009-T01]] Re-generate & review the answered-but-not-exported gap list — done (report writer re-implemented as `render_report()` + opt-in `RDMO_REPORT_DIR` artifact writer in the exporter test suite; regenerated against the current catalog + mapping in archived-answers mode: 49 answered-but-not-exported values, 24/24 structural checks; triage in `cluster-triage.md`: (a) 8, (b) 6, (c) 9, (d) 8, (e) 6, (f) 12)
	- [x] 🔴 [[CF1-009-T01-S01]] Re-run validation to regenerate the candidate-gaps report — done (`validation-report.md` + `render.json` + `ground-truth-answers.json` regenerated; offline 76 passed, live 7 passed)
	- [x] 🔴 [[CF1-009-T01-S02]] Triage the gap list into the six decision clusters — done (`cluster-triage.md`, partition complete 49/49; one gap MAPPED-BUT-MISSING-IN-OUTPUT: `preservation/certification` — option-map entry needed)
- [x] 🔵 [[CF2-010-T03-S02]] Confirm gates for destructive commands — done (infrastructure `5f7aa9f`: reusable `ConfirmScreen` ModalScreen[bool] — command help + destructive warning, y runs / n·esc cancels, decision via push_screen callback with wait_for_dismiss=False; `OptionsScreen.action_run` routes reset-projects + setup-instance through the gate; cancel path blocks with no worker started, confirm path runs setup-instance --dry-run end-to-end; 29 tests, pyright 0/0)
- [x] 🔵 [[CF2-010-T01-S02]] Command palette over the existing click commands — done (infrastructure `062608d`: catalog generated by click-group introspection so new commands are auto-discoverable, option form auto-generated from click params with real defaults (`--rdmo-app` pre-filled), destructive commands flagged, execution via `python -m edo_infra` (new `__main__.py`) in a worker subprocess, OutputScreen with argv/exit-code/stdout/stderr; 27 tests incl. end-to-end pilot dry-run; pyright 0/0)
- [x] 🔵 [[CF2-012-T04]] Expose the registry in the edo-infra admin TUI — done (infrastructure `feat/registry-admin-tui`: logic layer `admin_tui.py` + Textual `EdoAdminApp` (`admin_tui_app.py`, separate module — CLI/tests never import textual), `edo-infra tui` command with `--root`, registry listed over canonical roots with loud error rows, detail pane on select/highlight, `r` re-scan / `q` quit, exit 2 when `rdmo_questionary_tui` missing; textual 8.2.8 pitfalls honoured — `RowHighlighted` event, own `_row_keys` list, in-place detail update; 22 tests incl. Textual pilot smoke, diagnostics 0/0; duplicate-discovery fix: fuseki-proto `inputs/trafos` copies replaced by symlinks to the canonical `schema/transformations` tree, newer dmp spec (P43–P47) synced back — registry now 4 specs / 0 errors)
- [x] 🔵 [[CF2-012-T03-S02]] Abstract `Transformation` base + bespoke interpreter (existing YAML = engine #1) — done (`transformation.py` in the exporter package, socket-rdmo `5befbf9`: ABC + zero-change bespoke interpreter wrapping `MaDMPRenderer`, engine registry + spec-kind-sniffing `from_file()`, loud error taxonomy; 11 mock tests, suite 74 passed; linkml-map engine registers from the outer env in S03)
- [x] 🔵 [[CF2-012-T03-S03]] linkml-map interpreter (registry spec → runtime execution) — done (`transformation_linkml.py` in the TUI, socket-rdmo `0f339ef`: ObjectTransformer engine #2 behind the S02 ABC, registry-validated from_spec, driver-side unanswered/non-cost filter, `SECTION_CAPABILITIES` with explicit fallback to `from_bundled()` (exporter `22ac3ea`), `transform_report()` attribution; 11 tests — cost parity 18/18 ground truth + 20-leaf synthetic units; TUI 181, exporter 75 passed; TUI now depends on the exporter, outer env only)
- [x] 🔵 [[CF2-012-T03-S04]] Runtime engine selection + parametrisation — done (`transformation_run.py` in the TUI, socket-rdmo `702ae61`: `EngineParams` (engine/sections/`apply_currency_cv`) carried identically through both engines, `resolve_engine()` one factory dispatch with loud mismatch/unavailable errors, `resolve_spec()` path-or-registry-key, `run()`/`run_report()` with attribution; CLI `transform-run` as thin wrapper — TUI screens (CF2-013-T03) call the same functions; CV-on → identical documents, CV-off = the evaluation signal; fixed cwd-dependent `from_spec` path comparison; 16 tests, suite 197 passed)
- [x] 🔵 [[CF2-012-T03-S05]] Headless evaluation harness: parity matrix + timing — done (`transformation_eval.py` + CLI `transform-eval` in the TUI, socket-rdmo single commit: `EvalCase`/`EvalSource`/`EvalReport` frozen dataclasses (JSON-serialisable), `default_cases()` auto-appends the bundled bespoke baseline for a single linkml spec, `evaluate()` resolves + warms engines ONCE before timings, pairwise parity per source with path-level deviation detail (cap 10, report shows 5) + presence-mismatch deviations, `normalize()` = S01 CV-equivalence semantics (out-of-CV currency codes dropped, stable-key sort), wall-clock min/mean over repeats; tests 12 — including a genuine engine deviation via a tweaked bespoke-mapping copy; suite 209 passed, `verify_cost.py` regression guard PASS; feeds [[CF2-013-T03-S02]])
- [x] 🔵 [[CF2-012-T03-S01]] Cost section derivations (answers → maDMP) — done (linkml-map Cost derivation equivalent to bespoke `get_cost`: 18/18 ground truth + synthetic units PASS; registry-visible; unanswered/currency handling documented as driver capability; target schema patched, infrastructure `f0e54e7`)
- [x] 🔴 [[CF1-008-T01]] Verify cost mapping + renderer cover all `project/costs/**` items — done (reconciled: audit found 20 leaves not 18 → spec fix `db69cfe`; verified via T03, 36/36 structural)
	- [x] 🔴 [[CF1-008-T01-S01]] Audit the `dmp/cost` mapping entries vs the catalog cost questions
	- [x] 🔴 [[CF1-008-T01-S02]] Confirm `get_cost()` render + validator emit/check cost when answered
- [x] 🔴 [[CF1-004-T02]] Extend the exporter for socket integration (retro) — HTTP API + funding, commits `2d6e330`/`0ba0ee7`
	- [x] 🔴 [[CF1-004-T02-S01]] Expose the maDMP export over the RDMO HTTP API
	- [x] 🔴 [[CF1-004-T02-S02]] Export `dmp/funding` from the RDMO funder answers
- [x] 🔵 [[CF2-012-T02]] Expose the registry in rdmo-questionary-tui (CLI + TUI) — done (CLI `transforms` subcommand + TUI TransformsScreen; merged via socket-rdmo PR #5)
	- [x] 🔵 [[CF2-012-T02-S01]] CLI `transforms` subcommand with roots handling
	- [x] 🔵 [[CF2-012-T02-S02]] TUI registry view (TransformsScreen)
- [x] 🔵 [[CF2-012-T01]] Convention + registry module — done (S01/S02/S03; module merged via socket-rdmo PR #5)
	- [x] 🔵 [[CF2-012-T01-S01]] Write the `transformations/` convention README
	- [x] 🔵 [[CF2-012-T01-S02]] Implement TransformSpec/discover() with loud-error validation + tests
	- [x] 🔵 [[CF2-012-T01-S03]] Migrate the three trafos specs into the tree (update fuseki-proto references) — done (tree + fuseki-proto mirror rewired; specs verified through the linkml-map engine)
- [x] 🔴 [[CF1-008-T02]] Decide & answer the cost questions in RDMO project #14 (re-imported Measurement_02) — done (18 cost leaves answered; personnel in PM, non-personnel in Euro; "no costs" path exercised)
	- [x] 🔴 [[CF1-008-T02-S01]] Answer each cost item with an amount (value + currency)
	- [x] 🔴 [[CF1-008-T02-S02]] Mark explicit "no costs" items as `0` for decided-omitted cases
	- [x] 🔴 [[CF1-008-T02-S03]] Document the one-off headless import script (import_xml_once.py)
- [x] 🔴 [[CF1-008-T03]] Re-export + validate cost + close register gap #13 — done (fresh UI export IDENTICAL, 36/36 structural; register item #13 closed)
	- [x] 🔴 [[CF1-008-T03-S01]] Validate fresh UI export: `dmp/cost[0..17]` trace rows OK, IDENTICAL
	- [x] 🔴 [[CF1-008-T03-S02]] Close gap-register item #13 + mark walkthrough Group 5 done
- [x] 🔴 [[CF1-014-T05]] Install/de-install *-exporter plugins from the TUI — auto-detected ``components/socket-rdmo/*-exporter`` (``[tool.edo-exporter]``); ``exporters list/install/remove`` + TUI ``x``; live round-trip verified
	- [x] 🔴 [[CF1-014-T05-S01]] Implement `exporters.py` + CLI `exporters` + TUI `x` ExportersScreen (22 mock tests)
	- [x] 🔴 [[CF1-014-T05-S02]] Document the exporter convention and entry points
- [x] 🔴 [[CF1-015-T06]] Seed a shared test project from the TUI/CLI — `s` in the TUI / `seed-project` CLI, reuses `testing/rdmo/seed_project.py` (single source); EXISTS path live-verified (#14 by title)
	- [x] 🔴 [[CF1-015-T06-S01]] Implement `seed.py` + CLI `seed-project` + TUI `s` action (10 mock tests)
	- [x] 🔴 [[CF1-015-T06-S02]] Document seed entry points (testing/README, TUI README)
- [x] 🔴 [[CF1-015-T04]] Create the project and verify end-to-end — drop-in creation verified live per catalog (oep/dc/kit); nothing relies on pre-existing instance state (locating is by title, seeds are instantiable)
	  - [x] 🔴 [[CF1-015-T04-S01]] Project creation on the selected catalog (values, owner, XML export)
	  - [x] 🔴 [[CF1-015-T04-S02]] Unit tests for plan / mapping / feasibility / creation (127 passed)
	  - [x] 🔴 [[CF1-015-T04-S03]] Live verification: Semantico DOI into ≥2 catalogs + one infeasible case
- [x] 🔵 [[CF2-001-T01]] Author Pigeon domain attributes
	  - [x] 🔵 [[CF2-001-T01-S01]] Audit `pigeon_attributes.xml` vs question set
	  - [x] 🔵 [[CF2-001-T01-S02]] Add missing `project/dataset` attributes for OEP
- [x] 🔵 [[CF2-001-T02]] Author Pigeon option sets
	  - [x] 🔵 [[CF2-001-T02-S01]] Audit existing option sets
	  - [x] 🔵 [[CF2-001-T02-S02]] Add missing options to match questions
- [x] 🔵 [[CF2-001-T03]] Author Pigeon sections + catalog
	  - [x] 🔵 [[CF2-001-T03-S01]] Define the section/page/question structure for Assay planning
	  - [x] 🔵 [[CF2-001-T03-S02]] Wrap sections into pigeon_catalog.xml (Pigeon: OEP Catalog)
- [x] 🔵 [[CF2-001-T04]] Ground in Dublin-Core schema
	  - [x] 🔵 [[CF2-001-T04-S01]] Document Pigeon → Dublin-Core mapping
- [x] 🔵 [[CF2-001-T05]] Scenario verification (Pigeon selectable + Dataset-by-DOI) — Scenario 1 confirmed by user (UI), Scenario 2 verified live (DOI → project #7)
	  - [x] 🔵 [[CF2-001-T05-S01]] Verify Scenario 1 (selectable Pigeon questionary)
	  - [x] 🔵 [[CF2-001-T05-S02]] Verify Scenario 2 (Dataset description by DOI)
- [x] 🔵 [[CF2-001-T06]] Restructure the questionary artifacts into per-variant folders
	  - [x] 🔵 [[CF2-001-T06-S01]] Per-variant folder structure (schema / xml / rdmo_mapping.md)
	  - [x] 🔵 [[CF2-001-T06-S02]] rdmo-questionary-tui per-variant XML resolution + de-Pigeoned labels
	  - [x] 🔵 [[CF2-001-T06-S03]] Live verification (add/list round-trip on the instance)
- [x] 🔵 [[CF2-001-T07]] Ask the OEP Iron & Bronze metadata in the OEP Catalog
	  - [x] 🔵 [[CF2-001-T07-S01]] Ground the OEP variant in the OEMetadata schema (Iron & Bronze XML artifacts + docs)
	  - [x] 🔵 [[CF2-001-T07-S02]] Recursive preview rendering with required/optional markers (CLI, TUI, tests)
	  - [x] 🔵 [[CF2-001-T07-S03]] Live verification: oep remove/add round-trip incl. nested questionsets
- [x] 🔵 [[CF2-001-T08]] Ask the Zenodo deposit metadata in the Zenodo Deposit Catalog
	  - [x] 🔵 [[CF2-001-T08-S01]] Ground the Zenodo variant in the deposit metadata docs (XML artifacts + mapping docs)
	  - [x] 🔵 [[CF2-001-T08-S02]] Register the zenodo variant in the TUI with preview rendering and tests
	  - [x] 🔵 [[CF2-001-T08-S03]] Live verification: zenodo add/remove round-trip incl. attribute-URI derivation fix
- [x] 🔵 [[CF2-0011-T01]] Automated catalog import (`import_pigeon.py`) — superseded by FEAT-010
	  - [x] 🔵 [[CF2-0011-T01-S01]] Port `import_pigeon.py` to current component paths / edo-infra
	  - [x] 🔵 [[CF2-0011-T01-S02]] Confirm dependency order + idempotency of the import
- [x] 🔵 [[CF2-0011-T02]] Verify imported components — superseded by FEAT-010
	  - [x] 🔵 [[CF2-0011-T02-S01]] Port verify_pigeon.py / display.py to a callable task
	  - [x] 🔵 [[CF2-0011-T02-S02]] Assert the catalog/pigeon URI + component links after import
- [x] 🔵 [[CF2-0011-T03]] Clean / replace `kit.edu` terms — superseded by FEAT-010
	- [x] 🔵 [[CF2-0011-T03-S01]] Verify dependency-safe deletion order in delete_kit.py
	- [x] 🔵 [[CF2-0011-T03-S02]] Wire cleanup into the re-import workflow (deviation: dropped as pre-step — idempotent import; opt-in removal via `rdmo-questionary-tui remove`)
- [x] 🔵 [[CF2-0011-T04]] Automate add/update into `edo-infra` — delegates to `rdmo-questionary-tui`
	- [x] 🔵 [[CF2-0011-T04-S01]] Add an `edo-infra install-pigeon-questionary` command
	- [x] 🔵 [[CF2-0011-T04-S02]] Wire import → verify (+optional cleanup) into the command (cleanup omitted — idempotent import)
	- [x] 🔵 [[CF2-0011-T04-S03]] Add `--dry-run` / `--verify-only` modes + tests (13 unit tests green; live `--verify-only` smoke: OEP INSTALLED)
- [x] 🔴 [[CF1-014-T01]] Refactor the ad-hoc scripts into a src-layout Python package
	  - [x] 🔴 [[CF1-014-T01-S01]] Extract import/verify/delete/display operations from the scripts into a package API
	  - [x] 🔴 [[CF1-014-T01-S02]] Scaffold the src-layout package (pyproject, package dir, entry points, RDMO-connection abstraction)
- [x] 🔴 [[CF1-014-T02]] Model the three questionary variants (OEP / KIT / Dublin-Core)
	  - [x] 🔴 [[CF1-014-T02-S01]] Define each variant's XML file set + URI namespace and its add/remove procedure
	  - [x] 🔴 [[CF1-014-T02-S02]] Implement idempotent add + safe delete per variant against a running RDMO
- [x] 🔴 [[CF1-014-T03]] Build the Textual TUI (add/remove + preview view)
	  - [x] 🔴 [[CF1-014-T03-S01]] Main TUI view: list variants + add/remove actions
	  - [x] 🔴 [[CF1-014-T03-S02]] Preview view: display a questionary before it is added to RDMO (deviation: add offered from main view via `Enter`, not inside preview)
- [x] 🔴 [[CF1-014-T04]] Make the module testable
	  - [x] 🔴 [[CF1-014-T04-S01]] Unit tests for package logic (import/verify/delete, variants, dry-run)
	  - [x] 🔴 [[CF1-014-T04-S02]] TUI tests + documented integration/smoke test against a running RDMO
- [x] 🔴 [[CF1-015-T01]] Port the DOI value-plan into the TUI package (catalog-agnostic)
	  - [x] 🔴 [[CF1-015-T01-S01]] Move/copy DataCite fetch + extract + value-plan into the TUI package (`doi_plan.py`, offline mode)
	  - [x] 🔴 [[CF1-015-T01-S02]] Per-variant mapping table (plan intent → catalog attributes/questions/options) — grounded in each variant's `xml/attributes.xml`
- [x] 🔴 [[CF1-015-T02]] Feasibility evaluation of the drop-in — done (live smoke: all four catalogs FEASIBLE, read-only; verdict rules with documented deviations in T02-S02)
	  - [x] 🔴 [[CF1-015-T02-S01]] Resolve the plan against the selected catalog → coverage report
	  - [x] 🔴 [[CF1-015-T02-S02]] Feasibility verdict (thresholds) + not-feasible report
- [x] 🔴 [[CF1-015-T05]] Catalog-agnostic DOI drop-in: per-catalog mapping files — done (mapping moved from hardcoded tables to declarative `doi_mapping.yaml` per variant folder)
	  - [x] 🔴 [[CF1-015-T05-S01]] Define and document the `doi_mapping.yaml` format
	  - [x] 🔴 [[CF1-015-T05-S02]] Author `doi_mapping.yaml` for oep, kit, dublin-core, zenodo
	  - [x] 🔴 [[CF1-015-T05-S03]] Load the mapping from the per-variant file in `doi_plan.py`
- [x] 🔴 [[CF1-015-T03]] Drop-in UX in CLI + TUI — done (new `dropin.py`; CLI `add-project` exit codes 0/2/1; TUI `DropinScreen` on `d` with catalog picker + feasibility preview; creation step ships with T04 — documented deviation; live smoke read-only: oep 9 / zenodo 12 writable, FEASIBLE)
	  - [x] 🔴 [[CF1-015-T03-S01]] CLI `add-project` command with feasibility-only dry-run
	  - [x] 🔴 [[CF1-015-T03-S02]] TUI DOI drop-in screen (catalog picker, feasibility preview, confirm-create)
- [x] 🟣 DDD refactoring — Phases 0–3 complete (branch `refactor/ddd`, 2026-12-04)
	  — Phase 0 Context Map (§1–§7 incl. glossary + 6 decisions) · Phase 1 language alignment · Phase 2 boundary enforcement: pub/sub registry + Socket framework in `regimo-core`, socket provenance in round-trip crates, ACL audit verified ([[REF-002-ACL-check]], AST guard 27 checks), Context Map fold-in · Phase 3 core deepening: `Transformation` aggregate + `TransformationVerified` event + notification registry + socket lifecycle + transformation board ([[REF-003-core-deepening]]; 94 core + 281 rdmo-questionary tests green)
	- [x] 🟣 Component rename: `rdmo-questionary-tui` → `rdmo-questionary` (directory, distribution, primary command; TUI = `rdmo-questionary tui`; legacy command kept as deprecated alias) — command convention "one distribution = one component = one command; TUIs are subcommands" applied project-wide (also `rel-status tui`); command map added to the root README
	- [x] 🟣 Merge `refactor/ddd` → `main` in all 6 repos (no-ff merge commits, no tags — tags stay with the REL-005 release train)
- [x] 🟣 [[CF1-016-T01]] Reactive sockets: handler dispatch / RPC — done (`Socket.handle(topic, payload)` dispatches to the ingest map's handler, loud on unregistered/unknown/handler-less wiring; `Socket.handles()` fluent attachment pre-registration; declarative `socket-sms` identity proves registry generality; 105 core tests green, branch `feat/reactive-sockets`)


## Review & Feedback

- [ ] Dissertation advisor review & feedback




%% kanban:settings
```
{"kanban-plugin":"board","list-collapse":[true,true,true,true,true,true,true,true,true,true,true,false,true]}
```
%%