---
id: Manage a workflow to add/update [[Questionar]]ies in [[RDMO]]
type: user-story
feature: "[[FEAT-001]]"
epic: "[[CF2]]"
status: done
priority: high
assignee: "@me"
created: 2026-06-10
due: 05.02.2027
tags:
  - priority/republic
---

## Business Context
> **As a** Super User
> **I want to** Add or Update a questionary on [[RDMO]]
> **So that** the questionary is available for use.

---

## Acceptance Criteria
- [ ] **Scenario:** Successful Automation
	- **Given:** A super user created a new questionary or updated an existing one
	- **When:** 
	- **Then:** 

---

## Technical Context & Resources
- **Design Specifications:
- **API Documentation:**
- **Code branch:** `feature/CF2-001`

## Tasks
> Tasks are separate cards (each visible on the board) referencing this Story.

- [ ] [[CF2-0011-T01]] — Automated catalog import of the Pigeon XMLs (`import_pigeon.py`)
- [ ] [[CF2-0011-T02]] — Verify imported components (`verify_pigeon.py` / `display.py`)
- [ ] [[CF2-0011-T03]] — Clean / replace existing `kit.edu` terms (`delete_kit.py`)
- [ ] [[CF2-0011-T04]] — Automate the add/update workflow into `edo-infra`

## Activity Log / Notes
- *2026-12-04:* Status reconciled to done (board-hygiene sweep): T01–T04 done, superseded by [[FEAT-010]] — story card had lagged its tasks.
- *2026-06-10:* Started.
- *2026-06-15:* The following scripts were created:
	- `delete_kit.py`: to delete all entities having `kit.edu` in their path
	- `display.py`: to display existing catalogs
	- `import_pigeon`: automatise the importing of the pigeon content
	- `verify_pigeon`: displays components of the `kit.edu/terms`
- *2026-06-15:* The following is the syntax to call a python script (on the host) within the docker, from the host:
```bash
> docker exec -w /vol/rdmo-app -i rdc-rdmo python manage.py shell < scripts/verify_pigeon.py  
```
- *2026-06-16:* End. 
