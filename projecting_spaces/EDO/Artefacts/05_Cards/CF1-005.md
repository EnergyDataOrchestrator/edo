---
id: SMS Beschreibung eines Sensors
type: user-story
epic: "[[CF1]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-09
due: 11.12.2026
tags:
  - priority/republic
  - feado/03
---

## Business Context
> **As a** Researcher
> **I want to** Formally describe the scenario sensor using SMS
> **So that** The sensor properties and measurement data are machine-interpretable

---

## Acceptance Criteria
- [x] **Scenario:** Sensor formally described in SMS format
	- **Given:** The scenario uses a specific sensor (link in scenario)
	- **When:** Sensor properties, parameters, unit and accuracy are documented
	- **Then:** A formal SMS-format sensor description exists for machine interpretation

---

## Technical Context & Resources
- **Fragment:** [[03_SMS_Beschreibung]]
- **Tool:** SMS — Helmholtz Sensor Management System (KIT AtmoHub instance)
- **SMS API:** https://sms.atmohub.kit.edu/backend/api/v1/devices/67
- **Sensor:** https://hdl.handle.net/21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8
- **Parameter:** Air Temperature (°C)

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 03. Sensor identified and parameters defined; SMS schema research and formal description pending.
- *2026-11-19:* SMS identified as the Helmholtz Sensor Management System — the sensor is already registered there as device 67 (KIT AtmoHub) and referenced via B2INST instrument PID from the handle. Sensor properties documented from the SMS API (device record + device property 159, air temperature, unit °C). Accuracy/resolution not filled in SMS — extracted from the FS6002 datasheet (SMS attachment 395): range −40…+80 °C, accuracy ±0.3 K @ 25 °C (±1.0 K full range), resolution 0.1 K. ⚠️ Discrepancy found: SMS measuring range (−80…60 °C) contradicts the datasheet; datasheet taken as authority, SMS correction recommended. Deliverables in `07_Fragments/scripts/sms/`; fragment status set to completed.
