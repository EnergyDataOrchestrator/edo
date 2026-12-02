---
id: NovaCrate - RO Crate laden, bearbeiten und Rücktransformation
type: user-story
epic: "[[CF3]]"
status: backlog
priority: high
assignee: "@me"
created: 2026-11-09
due: 14.05.2027
tags:
  - priority/victory
  - feado/10
---

## Business Context
> **As a** Curator / researcher
> **I want to** Load an RO Crate into NovaCrate and edit it
> **So that** I can review, enrich and correct metadata while maintaining human oversight

---

## Acceptance Criteria
- [ ] **Scenario 1:** RO Crate imported and edited in NovaCrate
	- **Given:** A generated RO Crate
	- **When:** It is loaded into NovaCrate
	- **Then:** Metadata can be enriched/corrected interactively
- [ ] **Scenario 2:** Round-trip analysed
	- **Given:** Changes were made in NovaCrate
	- **When:** Export and propagation are considered
	- **Then:** A documented return path to the internal format / RDMO is established and analysed

---

## Technical Context & Resources
- **Fragment:** [[10_NovaCrate]]
- **Questions:** How is the RO Crate loaded? What edits are possible? How are changes exported? Can changes flow back into internal format / RDMO? Versioning?
- **Deliverables:** NovaCrate workflow documentation + edited RO Crate example + round-trip analysis

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 10. NovaCrate integration pending.
