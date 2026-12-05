---
id: Create a questionary for RDMO [[Pigeon questionar]]y
type: user-story
feature: "[[FEAT-001]]"
epic: "[[CF2]]"
status: done
priority: high
assignee: "@me"
created: 2026-06-10
due: 29.01.2027
tags:
  - priority/victory
---

## Business Context
> **As a** Normal User
> **I want to** Answer the questions defined in this artefact to satisfy the information needed by [[maDMP-lightmodel]]
> **So that** The description of my project is sufficient.

---

## Acceptance Criteria
- [x] **Scenario 1:** Successful [[Assay]] planning
	- **Given:** A user has to describe an Assay
	- **When:** At the starting phase of an already described project
	- **Then:** The user can select the [[Pigeon questionary]]
- [x] **Scenario 2:** Successful [[Dataset]] Description
	- **Given:** A user has to republish an existing [[Dataset]]
	- **When:** After having described it on a platform
	- **Then:** The system needs only a [[DOI]]

---

## Technical Context & Resources
- **Design Specifications:** 
- **API Documentation:** 
- **Code branch:** `feature/CF2-001`

## Tasks
> Tasks are separate cards (each visible on the board) referencing this Story.

- [x] [[CF2-001-T01]] — Author the Pigeon domain attributes (`pigeon_attributes.xml`)
- [x] [[CF2-001-T02]] — Author the Pigeon option sets (`pigeon_options.xml`)
- [x] [[CF2-001-T03]] — Author the Pigeon sections + catalog (`pigeon_sections.xml`, `pigeon_catalog.xml`)
- [x] [[CF2-001-T04]] — Ground the questionary in the Dublin-Core schema (`simpledc20021212.xsd`)
- [x] [[CF2-001-T05]] — Scenario verification: Pigeon selectable + Dataset-by-DOI

## Activity Log / Notes
- *2026-06-10:* Started
- *2026-06-10:* Added the file simpledc20021212.xsd as a definition for the dublin core schema.
- *2026-11-30:* **Story done** — all five tasks (T01–T05) done; Scenario 1 confirmed by user via UI click-through on http://127.0.0.1:8000, Scenario 2 verified live via `edo-infra create-project-from-doi` (project #7, DOI 10.5445/IR/1000162908). Both acceptance scenarios met.
- *2026-12-05:* **TUI audit revisit** (textual-tui skill) — `PreviewScreen` now builds its markdown in a worker (`asyncio.to_thread`) behind a loading placeholder; exporter removal off-loads its blocking subprocess like install does (socket-rdmo `2a43bab`). Audit also surfaced and fixed a real bug: `_selected_key` returned the package column while `get_exporter` looks up by exporter key, so install/remove on any real exporter would have raised `KeyError`. 3 headless tests added; suite 332 green. Noted, not changed: the questionary-variants `_do_add`/`_do_remove` still run their `run_in_host` subprocesses on the UI thread (pre-existing pattern, separate concern).

