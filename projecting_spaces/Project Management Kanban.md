---

kanban-plugin: board

---

## EDO — EPICS

- [ ] 🔴 [[CF1]] Access available source of Information
- [ ] 🔵 [[CF2]] Present information in suitable form to system subcomponents
- [ ] 🟢 [[CF3]] Present an easy way to edit metadata for the author
- [ ] 🟡 [[CF4]] Use programming interfaces of target platforms to publish and search metadata


## Features

- [ ] 🔵 [[FEAT-001]] RDMO Questionary Install & Pigeon Catalog Toolchain — ~22% (4/18 subtasks done) · branch `feat/rdmo-questionary-install`
- [ ] 🔴 [[FEAT-002]] Subject Search
- [ ] 🔴 [[FEAT-003]] Complete the maDMP Export
- [ ] 🟢 [[FEAT-004]] Pigeon to maDMP Mapping
- [ ] 🟢 [[FEAT-005]] NovaCrate RO-Crate Editing
- [ ] 🟢 [[FEAT-006]] UI Uplift
- [ ] 🟢 [[FEAT-009]] Suggestion Engine and Knowledge Base
- [ ] 🟡 [[FEAT-007]] OEP Publishing
- [ ] 🟡 [[FEAT-008]] OEP LinkML Map


## CF1 · Backlog


## CF2 · Backlog

- [ ] 🔵 [[CF2-001-T04]] Ground in Dublin-Core schema
	  - [ ] 🔵 [[CF2-001-T04-S01]] Document Pigeon → Dublin-Core mapping
- [ ] 🔵 [[CF2-001-T05]] Scenario verification (Pigeon selectable + Dataset-by-DOI)
	  - [ ] 🔵 [[CF2-001-T05-S01]] Verify Scenario 1 (selectable Pigeon questionary)
	  - [ ] 🔵 [[CF2-001-T05-S02]] Verify Scenario 2 (Dataset description by DOI)
- [ ] 🔵 [[CF2-0011-T03-S02]]
- [ ] 🔵 [[CF2-0011-T04]] Automate add/update into `edo-infra`
	  - [ ] 🔵 [[CF2-0011-T04-S01]] Add an `edo-infra install-pigeon-questionary` command
	  - [ ] 🔵 [[CF2-0011-T04-S02]] Wire import → verify (+optional cleanup) into the command
	  - [ ] 🔵 [[CF2-0011-T04-S03]] Add `--dry-run` / `--verify-only` modes + tests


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


## In Progress

- [ ] 🔵 [[CF2-001-T01]] Author Pigeon domain attributes
- [ ] 🔵 [[CF2-001-T02]] Author Pigeon option sets
- [ ] 🔵 [[CF2-001-T03]] Author Pigeon sections + catalog
	  - [ ] 🔵 [[CF2-001-T03-S01]] Define the section/page/question structure for Assay planning
	  - [ ] 🔵 [[CF2-001-T03-S02]] Wrap sections into pigeon_catalog.xml (Pigeon: OEP Catalog)
- [ ] 🔵 [[CF2-0011-T01]] Automated catalog import (`import_pigeon.py`)
	  - [ ] 🔵 [[CF2-0011-T01-S01]] Port `import_pigeon.py` to current component paths / edo-infra
	  - [ ] 🔵 [[CF2-0011-T01-S02]] Confirm dependency order + idempotency of the import
- [ ] 🔵 [[CF2-0011-T02]] Verify imported components
	  - [ ] 🔵 [[CF2-0011-T02-S01]] Port verify_pigeon.py / display.py to a callable task
	  - [ ] 🔵 [[CF2-0011-T02-S02]] Assert the catalog/pigeon URI + component links after import
- [ ] 🔵 [[CF2-0011-T03]] Clean / replace `kit.edu` terms
	  - [ ] 🔵 [[CF2-0011-T03-S01]] Verify dependency-safe deletion order in delete_kit.py


## Done

- [x] 🔵 [[CF2-001-T01-S01]] Audit `pigeon_attributes.xml` vs question set
- [x] 🔵 [[CF2-001-T01-S02]] Add missing `project/dataset` attributes for OEP
- [x] 🔵 [[CF2-001-T02-S01]] Audit existing option sets
- [x] 🔵 [[CF2-001-T02-S02]] Add missing options to match questions


## Review & Feedback

- [ ] [[REV-001]] 12 — High Level Wiederholung: Skalierbarkeitsanalyse & Lessons Learned
- [ ] Dissertation advisor review & feedback




%% kanban:settings
```
{"kanban-plugin":"board","list-collapse":[false,false,false,false,false,false,false,false,null]}
```
%%
