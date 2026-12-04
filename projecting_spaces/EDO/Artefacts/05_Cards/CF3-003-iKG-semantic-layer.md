---
id: "CF3-003 — Internal Knowledge Base (iKG) semantic layer"
type: user-story
priority: high
assignee: "@me"
status: backlog
feature: "[[FEAT-009]]"
epic: "[[CF3]]"
created: 2026-11-30
due: 30.06.2027
tags:
  - user-story
  - cf/3
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. **Tasks/Subtasks live in their own cards** (not inline here) — see the **Tasks** section.

# [[CF3-003-iKG-semantic-layer]] — Internal Knowledge Base (iKG) semantic layer

## Business Context
> **As a** curation engineer
> **I want to** build and query an internal Knowledge Base (`iKG`) with a semantic layer
> **So that** the Suggestion Engine ([[CF3-004-suggestion-engine]]) can ground recommendations in real relationships, rules, terms and scientific context instead of hard-coded lists

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [ ] **Scenario:** iKG built from RO-Crate
  - **Given:** a set of RO-Crate containers describing projects/datasets
  - **When:** the canonicalisation/loading pipeline runs
  - **Then:** an internal Knowledge Base is populated with entities, relationships and provenance
- [ ] **Scenario:** semantic query against the KB
  - **Given:** a partially described dataset (type, context, discipline)
  - **When:** a recommendation query is issued
  - **Then:** the KB returns ranked candidate terms / options grounded in relationships and domain context
- [ ] **Scenario:** external-KG integration
  - **Given:** the KB exists
  - **When:** seeding from external sources (e.g. ORKG / HKG) is enabled
  - **Then:** curated external terms are ingested with provenance

## Tasks
> ⚠️ Listed here only as **links** to their own cards — do **not** inline task bodies inside the story. Each Task/Subtask is a separate card that appears on the board.

- [ ] [[CF3-003-T01]] — Define the iKG data model (RO-Crate based)
- [ ] [[CF3-003-T02]] — Load / canonicalise RO-Crate into the iKG
- [ ] [[CF3-003-T03]] — Ranked semantic query API for recommendations
- [ ] [[CF3-003-T04]] — Seed iKG from external knowledge graphs (ORKG / HKG)

## Technical Context & Resources
- **Feature / branch:** [[FEAT-009]] (`feat/se-and-knowledge-base`)
- **Epic:** [[CF3]]
- **Files / repos affected:** `components/socket-ux` / `socket-ux` backend, `vue-frontend` (iKG query bridge)
- **References:** [[CF2]] (iKG foundation, RO-Crate-based, FeadO §7.2), [[CF3]] (knowledge-grounded recommendations), [[iKG]], CODE_0000_Knowledge base fragment

## Activity Log / Notes
- *2026-11-30:* Story created for the Suggestion Engine + Knowledge Base Feature (FEAT-009).
