---
id: Definition low level Beispiel (Messreihe)
type: user-story
epic: "[[CF1]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-09
due: 20.11.2026
tags:
  - priority/republic
  - feado/01
---

## Business Context
> **As a** Researcher
> **I want to** Define a small, manageable measurement-series scenario
> **So that** I can validate the entire EDO workflow end-to-end on a realistic but simple test case

---

## Acceptance Criteria
- [x] **Scenario:** Measurement series scenario fully defined
	- **Given:** The EDO workflow needs a concrete test case
	- **When:** A measurement series (e.g. air temperature) is chosen
	- **Then:** The scenario documents the measurement parameters, timeframe, involved systems, and expected outputs

---

## Technical Context & Resources
- **Fragment:** [[01_Definition_low_level_Beispiel]]
- **Scenario:** IAI / Measurement_02 (project 6)
- **Sensor:** https://hdl.handle.net/21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8
- **Parameter:** Air Temperature (°C)
- **Output:** CSV with OEP description

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 01. Szenario partly defined; "Erwartete Outputs dokumentieren" still open.
- *2026-11-19:* Scenario home verified: project 6 "Measurement_02" on the Dockerized RDMO (http://localhost:8484/projects/6/); its answers match the fragment (sensor PIDINST, air temperature, CSV, OEP). Expected outputs documented in the fragment (CSV with 15-minute sampling interval, maDMP export, internal EDO format, RO-Crate, OEP description). "Erwartete Outputs dokumentieren" ticked, fragment status set to completed, due aligned with kanban (end of week).
