---
id: "CF3-004 — Suggestion Engine: context-aware recommendations + UI interactions"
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

# [[CF3-004-suggestion-engine]] — Suggestion Engine: context-aware recommendations + UI interactions

## Business Context
> **As a** researcher editing metadata
> **I want to** get context-aware suggestions in the metadata UI that I can accept, modify or reject
> **So that** I fill fields faster and more accurately (pre-population, refill, validation) while keeping final control over the value

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [ ] **Scenario:** suggestions generated from RDMO context + iKG
  - **Given:** a partially filled metadata view and RDMO project context
  - **When:** unanswered fields come into focus
  - **Then:** the Suggestion Engine presents ranked options from [[CF3-003-iKG-semantic-layer]] grounded in the project context
- [ ] **Scenario:** accept / modify / reject interaction
  - **Given:** a suggestion is shown next to a field
  - **When:** a user clicks *accept*, edits, or dismisses it
  - **Then:** only the accepted value is written, or the field stays free for manual entry
- [ ] **Scenario:** dynamic context augmentation
  - **Given:** an options list is too sparse/incomplete
  - **When:** the user requests more suggestions or adds context
  - **Then:** the options are augmented on the fly from the KB in <500ms
- [ ] **Scenario:** refinement + validation
  - **Given:** the user has filled more fields
  - **When:** they continue editing
  - **Then:** suggestions refine and a completeness / validation check reports gaps before export

## Tasks
> ⚠️ Listed here only as **links** to their own cards — do **not** inline task bodies inside the story. Each Task/Subtask is a separate card that appears on the board.

- [ ] [[CF3-004-T01]] — Options-list generation from iKG + scientific context
- [ ] [[CF3-004-T02]] — Dynamic context augmentation of options lists
- [ ] [[CF3-004-T03]] — Suggestion presentation + accept/modify/reject UI
- [ ] [[CF3-004-T04]] — Validation engine + real-time completeness scoring
- [ ] [[CF3-004-T05]] — Cross-reference validation (ORCiD / PIDINST / ROR)

## Technical Context & Resources
- **Feature / branch:** [[FEAT-009]] (`feat/se-and-knowledge-base`)
- **Epic:** [[CF3]]
- **Files / repos affected:** `socket-ux` backend (Suggestion Engine), `vue-frontend` (suggestion UI), `socket-ux` databus
- **References:** [[CF3]] (Options List Generation, Dynamic Context Augmentation, Validation Engine, Completeness Optimization, Cross-Reference Validation), FeadO §12.5 / §11.4 patterns, [[CF3-003-iKG-semantic-layer]]

## Activity Log / Notes
- *2026-11-30:* Story created for the Suggestion Engine + Knowledge Base Feature (FEAT-009).
