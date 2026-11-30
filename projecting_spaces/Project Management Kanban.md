---

kanban-plugin: board

---

## 🗂️ EDO — Project Advancement Board



## Features

- [ ] 🔵 [[FEAT-001]] RDMO Questionary Install & Pigeon Catalog Toolchain — ~22% (4/18 subtasks done) · branch `feat/rdmo-questionary-install`


## CF1 · Backlog

- [ ] 🔴 [[FEAT-002]] Subject Search
	  - [ ] 🔴 [[CF1-002]] Implement the Search subject function
- [ ] 🔴 [[FEAT-003]] Complete the maDMP Export
	  - [ ] 🔴 [[CF1-008]] maDMP Kostenabbildung (Group 5)
	  - [ ] 🔴 [[CF1-009]] maDMP Restabbildung (Group 6)


## CF2 · Backlog

- [ ] 🔵 [[CF2-001-T04]] Ground in Dublin-Core schema
	  - [ ] 🔵 [[CF2-001-T04-S01]] Document Pigeon → Dublin-Core mapping
- [ ] 🔵 [[CF2-001-T05]] Scenario verification (Pigeon selectable + Dataset-by-DOI)
	  - [ ] 🔵 [[CF2-001-T05-S01]]
	  - [ ] 🔵 [[CF2-001-T05-S02]]
- [ ] 🔵 [[CF2-0011-T04]] Automate add/update into `edo-infra`
	  - [ ] 🔵 [[CF2-0011-T04-S01]] Add `edo-infra install-pigeon-questionary` command
	  - [ ] 🔵 [[CF2-0011-T04-S02]] Wire import→verify(+cleanup) into the command
	  - [ ] 🔵 [[CF2-0011-T04-S03]] `--dry-run` / `--verify-only` + tests
- [ ] 🔵 [[CF2-0011-T03-S02]]


## CF3 · Backlog

- [ ] 🟢 [[FEAT-004]] Pigeon to maDMP Mapping
	  - [ ] 🟢 [[CF3-001]] Create and implement a Mapping procedure from Pigeon questionary into maDMP-lightmodel
- [ ] 🟢 [[FEAT-005]] NovaCrate RO-Crate Editing
	  - [ ] 🟢 [[CF3-002]] NovaCrate: RO Crate laden, bearbeiten und Rücktransformation
- [ ] 🟢 [[FEAT-006]] UI Uplift
	  - [ ] 🟢 [[UPL-001]] Optimistische Nebenläufigkeitskontrolle (Revision Tokens, If-Match/409, SSE-Invalidation)
	  - [ ] 🟢 [[UPL-002]] RBAC: Rollen guest/fellow/steward/admin über alle Domains
	  - [ ] 🟢 [[UPL-003]] CCA-Workbench: Datenseeds + NovaCrate-Highlight-Verknüpfung
	  - [ ] 🟢 [[UPL-004]] CCA Spalten- & Zell-Ebene: Seeds, Eigentum & Review-Workflow
- [ ] 🟢 [[FEAT-009]] Suggestion Engine and Knowledge Base
	  - [ ] 🟢 [[CF3-003]] Internal Knowledge Base (iKG) semantic layer
		    - [ ] 🟢 [[CF3-003-T01]] Define the iKG data model (RO-Crate based)
		    - [ ] 🟢 [[CF3-003-T02]] Load / canonicalise RO-Crate into the iKG
		    - [ ] 🟢 [[CF3-003-T03]] Ranked semantic query API for recommendations
		    - [ ] 🟢 [[CF3-003-T04]] Seed iKG from external knowledge graphs (ORKG / HKG)
	  - [ ] 🟢 [[CF3-004]] Suggestion Engine: context-aware recommendations + UI interactions
		    - [ ] 🟢 [[CF3-004-T01]] Options-list generation from iKG + scientific context
		    - [ ] 🟢 [[CF3-004-T02]] Dynamic context augmentation of options lists
		    - [ ] 🟢 [[CF3-004-T03]] Suggestion presentation + accept/modify/reject UI
		    - [ ] 🟢 [[CF3-004-T04]] Validation engine + real-time completeness scoring
		    - [ ] 🟢 [[CF3-004-T05]] Cross-reference validation (ORCiD / PIDINST / ROR)


## CF4 · Backlog

- [ ] 🟡 [[FEAT-007]] OEP Publishing
	  - [ ] 🟡 [[CF4-001]] Veröffentlichung im Zielrepository (OEP)
- [ ] 🟡 [[FEAT-008]] OEP LinkML Map
	  - [ ] 🟡 [[CF4-002]] LinkML Map für OEP-Transformation


## In Progress

- [ ] 🔵 [[CF2-001-T01]] Author Pigeon domain attributes
- [ ] 🔵 [[CF2-001-T02]] Author Pigeon option sets
- [ ] 🔵 [[CF2-001-T03]] Author Pigeon sections + catalog
	  - [ ] 🔵 [[CF2-001-T03-S01]]
	  - [ ] 🔵 [[CF2-001-T03-S02]]
- [ ] 🔵 [[CF2-0011-T01]] Automated catalog import (`import_pigeon.py`)
	  - [ ] 🔵 [[CF2-0011-T01-S01]]
	  - [ ] 🔵 [[CF2-0011-T01-S02]]
- [ ] 🔵 [[CF2-0011-T02]] Verify imported components
	  - [ ] 🔵 [[CF2-0011-T02-S01]]
	  - [ ] 🔵 [[CF2-0011-T02-S02]]
- [ ] 🔵 [[CF2-0011-T03]] Clean / replace `kit.edu` terms
	  - [ ] 🔵 [[CF2-0011-T03-S01]]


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