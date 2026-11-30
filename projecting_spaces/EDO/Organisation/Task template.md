---
id: "<CFn-<nnn>-T<xx>> — <Short Task Title>"
type: task
priority: high            # high | medium | low
assignee: "@me"
status: backlog           # backlog | in-progress | review | done
story: "[[<CFn-<nnn>>]]"
feature: "[[<FEAT-<nnn>>]]"
epic: "[[<CFn>]]"
created: YYYY-MM-DD
due: DD.MM.YYYY
tags:
  - task
  - cf/<n>
---

> **Template:** Task. Concrete technical/design work required to complete a User Story, typically taking from a few hours to 1–2 days. A Task does **not** deliver standalone user value on its own — it exists to finish a Story.

# [[<CFn-<nnn>-T<xx>>]] — <Short Task Title>

## Business Context
> **As a** <role working on this task>
> **I want to** <concrete piece of work>
> **So that** <the parent story {{<short story name>}} ([[<CFn-<nnn>>]]) can be completed>

## Acceptance Criteria
- [ ] <Done-when condition 1>
- [ ] <Done-when condition 2>
- [ ] <Verification / test / review signal>

## Subtasks
> ⚠️ Subtasks are **separate cards** (each visible on the board), linked here.

- [ ] [[<CFn-<nnn>-T<xx>-S<aa>>]] — <short subtask title>
- [ ] [[<CFn-<nnn>-T<xx>-S<bb>>]] — <short subtask title>

## Parent / Context
- **Story:** [[<CFn-<nnn>>]]
- **Feature / branch:** [[<FEAT-<nnn>>]] (`feat/<slug>`)
- **Epic:** [[<CFn>]]

## Technical Context & Resources
- **Files / repos affected:** <paths>
- **References:** <specs, fragments, commits>

## Activity Log / Notes
- *YYYY-MM-DD:* <entry>
