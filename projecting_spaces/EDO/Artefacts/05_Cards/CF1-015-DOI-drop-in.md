---
id: "DOI drop-in: add a project from a DOI with catalog choice and feasibility check"
type: user-story
feature: "[[FEAT-013]]"
epic: "[[CF1]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-30
due: 09.02.2027
tags:
  - story
  - cf/1
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. Follows INVEST; acceptance criteria in Given/When/Then.

# [[CF1-015-DOI-drop-in]] — DOI drop-in with catalog selection and feasibility check

## Business Context
> **As a** researcher / datasteward
> **I want to** add an RDMO project from a DOI into **one of the installed catalogs** (OEP / KIT / Dublin-Core / Zenodo), chosen by me, after the system **evaluates the feasibility** of that drop-in
> **So that** a dataset already described on a platform can be re-described under the questionary that fits its publication target — not only the RDMO standard questionary

---

## Acceptance Criteria
- [ ] **Scenario 1:** Feasible drop-in
	- **Given:** A running RDMO instance with at least one installed variant catalog
	- **When:** The user selects a catalog, enters a DOI, and the feasibility evaluation passes
	- **Then:** The project is created in the selected catalog with the DOI-derived values and an RDMO XML export is produced
- [ ] **Scenario 2:** Infeasible drop-in
	- **Given:** The selected catalog cannot take the DOI metadata (missing attributes / questions / options)
	- **When:** The user selects that catalog and enters the DOI
	- **Then:** The drop-in is **not** performed and the user receives a per-entry report showing what mapped and what is missing
- [ ] The feasibility report distinguishes mapped values, unmapped values and option misses per catalog entry

---

## Parent / Context
- **Feature / branch:** [[FEAT-013]] (`feat/doi-dropin-tui`)
- **Epic:** [[CF1]]
- **Prior art:** `edo-infra create-project-from-doi` (`infrastructure/edo_infra/src/edo_infra/doi_project.py`) — proven against the RDMO standard questionary; verified live as [[CF2-001-T05-S02]] (project #7, DOI `10.5445/IR/1000162908`)
- **TUI package:** `components/socket-rdmo/rdmo-questionary-tui` ([[FEAT-010]], `rdmo_bridge.py` / `orm_ops.py`)

## Tasks
> Tasks are separate cards (each visible on the board) referencing this Story.

- [ ] [[CF1-015-T01]] — Port the DOI value-plan into the TUI package (catalog-agnostic)
- [ ] [[CF1-015-T02]] — Feasibility evaluation of the drop-in
- [ ] [[CF1-015-T03]] — Drop-in UX in CLI + TUI
- [ ] [[CF1-015-T04]] — Create the project and verify end-to-end
- [ ] [[CF1-015-T05]] — Catalog-agnostic DOI drop-in: per-catalog mapping files

## Activity Log / Notes
- *2026-12-04:* Status reconciled to done (board-hygiene sweep): T01–T06 all done, drop-in verified live per catalog — story card had lagged its tasks.
- *2026-11-30:* Created from the user's feature request; decomposed into tasks T01–T04.
- *2026-11-30:* T05 added at the user's request — DOI→catalog serialisation moves to per-catalog mapping files (`doi_mapping.yaml`).
