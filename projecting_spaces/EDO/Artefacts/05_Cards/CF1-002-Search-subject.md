---
id: Implement the [[Search subject]] function
type: user-story
epic: "[[CF1]]"
status: backlog
priority: high
assignee: "@me"
created: 2026-06-10
due: 25.07.2026
tags:
  - priority/republic
---

## Business Context
> **As a** Member of the public
> **I want to** find and understand a dataset related to a particular subject
> **So that** I can make an informed decision on a particular subject.

---

## Acceptance Criteria
- [ ] **Scenario:** Use a user interface to access to a viable searching experience
	- **Given:** A user has an idea to which subject the data she is searching for belongs to
	- **When:** Every time point: actually searching for data to reuse them, describing own data to be published, Enrichment of an experiment with existing examples, etc.
	- **Then:** The system should leverage searching tools, elastically, to present a collection of possible responses.

---

## Tasks
> Tasks are separate cards (each visible on the board) referencing this Story.

- [ ] [[CF1-002-T01]] — Define subject-search requirements & query model
- [ ] [[CF1-002-T02]] — Implement subject-search backend & query API
- [ ] [[CF1-002-T03]] — Build the subject-search user interface
- [ ] [[CF1-002-T04]] — Validate the subject-search scenario end-to-end

---

## Technical Context & Resources
- **Design Specifications:** 
	- is pigeon able to present such a use case?
	- is python usable to present such a user interface?
- **API Documentation:** `[[Authentication Spec v2]]`
- **Code branch:** `feature/auth-128-jwt`

## Activity Log / Notes
- *2026-06-10:* Hit a minor hitch with cookie expiration matching the JWT lifespan, resolving with backend team.
