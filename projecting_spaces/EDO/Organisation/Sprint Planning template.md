---
type: sprint-plan
sprint: "<Sprint <nn>>"
status: planned              # planned | active | review | done
period: "YYYY-MM-DD → YYYY-MM-DD"
goal: "<One-sentence sprint goal>"
owner: "@me"
created: YYYY-MM-DD
tags:
  - sprint
  - planning
---

> **Template:** Sprint Planning. A process note (not a work card in the Epic → Feature → User Story → Task hierarchy) used to plan one iteration of work. The sprint **selects already-existing cards** from the [[Project Management Kanban]] — it does not create new work. Everything here must link only to existing Epic / Feature / User Story / Task / Subtask cards.

# Sprint <nn> — Planning

**Period:** YYYY-MM-DD → YYYY-MM-DD
**Sprint Goal:** <one sentence — what we commit to deliver>

> Instantiate this file from the **Sprint Planning template** before the sprint starts (e.g. save it as `Sprints/Sprint <nn> Planning.md`), fill in the scope, and update the [[EDO Dashboard]] / [[Project Management Kanban]] as cards move.

---

## 1 · Sprint Goal & Commit
> The single outcome that makes this sprint successful.

- **Goal:** <S.M.A.R.T. statement>
- **Definition of Done (sprint level):**
  - [ ] All <committed> User Stories are `done` on their cards (acceptance criteria ticked)
  - [ ] Every Task / Subtask under those Stories is `done`
  - [ ] Features under work have `status: active` and their branches open on the board
  - [ ] Work reviewed against the [[EDO Dashboard]] and [[Projecting Workflow Guide]]

## 2 · Scope (planned)
> Pull **existing** cards from the backlog into this sprint. Link each card; keep nothing invented here.

### By Epic
- **[[<CFn>]] — <Epic title>**
  - [ ] [[<CFn-00x>]] — <story> **→ [[<FEAT-xxx>]]**
    - [ ] [[<CFn-00x-T01>]] — <task>
    - [ ] [[<CFn-00x-T02>]] — <task>
  - [ ] ...
- **[[<CFn>]] — <Epic title>**
  - [ ] ...

### Estimated velocity
> Rough capacity signal. Recalculate from the last sprint's done count or team agreement.

- **Committed points/stories in scope:** <n>
- **Capacity (team-days):** <n>
- **Buffer for unplanned work:** <n>

## 3 · Out of Scope / Deferred
> Cards consciously pushed to a later sprint so the commitment stays honest.

- [ ] [[<CFn-00y>]] — pushed to sprint <n+1> because <why>
- [ ] ...

## 4 · Risks & Dependencies
- **Risk:** <what> — **Mitigation:** <how> — **Owner:** @<you>
- **Depends on:** [[<feature/story>]] or upstream repo/PR <link to the branch `feat/<slug>`>

## 5 · Daily / Stand-up Checkpoints
> While the sprint is **active**, update progress here or in the card Activity Logs.

| Day | Date | Cards advanced | Blockers / notes |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| ... | | | |

## 6 · End-of-Sprint Review / Retrospective
> Fill in on the **review/done** day.

- **Completed vs committed:** <n> / <n> (+ <n> unplanned)
- **What went well:** <...>
- **What to improve (next sprint action):** <...>
- **Outstanding work carried to sprint <n+1>:** [[<CFn-00x>]]

---

## References
- **Board:** [[Project Management Kanban]] · **Dashboard:** [[EDO Dashboard]] · **Guide:** [[Projecting Workflow Guide]]
- Observability within a sprint: cards currently `in-progress` / `review` are surfaced live on the Dashboard (section *Sprint focus*).
