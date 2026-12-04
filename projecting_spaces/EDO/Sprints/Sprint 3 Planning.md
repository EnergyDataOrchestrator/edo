---
type: sprint-plan
sprint: "Sprint 3"
status: planned              # planned | active | review | done
period: "2026-12-04 → 2026-12-07"
goal: "Cut R3 (v0.5.0) on Mon 2026-12-07: the semantic layer — the first end-to-end RDMO→maDMP data flow (Pigeon answers→madmp-edo statements mapping) plus the unified term/scheme layer it needs"
owner: "@me"
created: 2026-12-04
tags:
  - sprint
  - planning
  - cf/2
related:
  - "[[FEAT-004]]"
  - "[[FEAT-012]]"
  - "[[FEAT-018]]"
  - "[[FEAT-019]]"
  - "[[REL-005]]"
---

> **Template:** Sprint Planning. A process note (not a work card in the Epic → Feature → User Story → Task hierarchy) used to plan one iteration of work. The sprint **selects already-existing cards** from the [[Project Management Kanban]] — it does not create new work. Everything here must link only to existing Epic / Feature / User Story / Task / Subtask cards.

# Sprint 3 — Planning

**Period:** 2026-12-04 → 2026-12-07 (release cut **Mon 2026-12-07**, [[REL-005]] / `v0.5.0` — pulled forward from Wed 12-16, user decision at Sprint 2 close-out)
**Sprint Goal:** **Ship the semantic layer.** [[FEAT-004]] (Pigeon answers→madmp-edo statements mapping) delivers the first end-to-end RDMO→maDMP data flow; [[FEAT-012]] (schema unification + term linking, via [[CF2-011-Pigeon-RDMO-mapping]]) feeds it the machine-readable attribute mapping onto the standard RDMO domain model. The carried-in [[CF2-014-T03]] (auto-emission) closes [[FEAT-018]].

> **Re-anchor note (2026-12-04):** Sprint 2 closed 2026-12-03 (pull-forward) and the `v0.4.2` patch cut shipped 2026-12-04. The weekly Wednesday cadence is re-anchored: **R3 cuts Mon 2026-12-07** (user decision). Scope below must respect the two-sprint-of-lessons rule from Sprint 1/2 sizing: **must-have = [[FEAT-004]] decomposition + the [[CF2-011-Pigeon-RDMO-mapping]] mapping artefacts**; [[FEAT-012]]'s curation UX rolls if capacity drops. Cut rule applies: ship Monday whatever reached Done.

---

## 1 · Sprint Goal & Commit

- **Goal:** Ship R3 `v0.5.0` on Mon 2026-12-07 with (a) the Pigeon answers→madmp-edo statements mapping as a repeatable procedure driven by the canonical schema layer, (b) the [[CF2-011-Pigeon-RDMO-mapping]] per-variant mapping artefacts onto the standard RDMO domain model, and (c) [[CF2-014-T03]]'s auto-emission so every round-trip path produces a crate.
- **Definition of Done (sprint level):**
  - [ ] The [[CF2-011-Pigeon-RDMO-mapping]] mapping artefacts exist machine-readable per variant and are consumed by the exporter / [[FEAT-004]] path
  - [ ] [[FEAT-004]] decomposed into Story/Task cards and at least its first tranche `done` (engine-equality PASS via the `verify_*.py` harness convention)
  - [ ] [[CF2-014-T03]] `done` — round-trip emission hooked into the run/compare paths, one example crate stored, regression test green
  - [ ] [[REL-005]] cut: tags, CHANGELOGs, submodule pointers synced, board ✅, [[EDO Dashboard]], `REL_STATUS.md` regenerated (verdict ready)

## 2 · Scope (planned)
> Pull **existing** cards from the backlog into this sprint. Link each card; keep nothing invented here.

### By Epic
- **[[CF2]] — Present information in suitable form**
  - [ ] [[CF2-011-Pigeon-RDMO-mapping]] — Map the Pigeon/regimo attribute model onto the standard RDMO domain model **→ [[FEAT-012]]** *(slot R3/[[REL-005]]; feeds [[FEAT-004]] and the exporter)*
    - [ ] [[CF2-011-T03]] — exporter / [[FEAT-004]] consumes the mapping (the R3-relevant slice; T01/T02 per card)
  - [ ] [[CF2-014-T03]] — Emission on every round trip + docs/tests **→ [[FEAT-018]]** *(carried from Sprint 2; composer/zip/copy already shipped in `v0.4.2`)*
    - [ ] [[CF2-014-T03-S01]] — Auto-emit from the run/compare path + store one example crate
    - [ ] [[CF2-014-T03-S02]] — Documentation + regression tests (reproducibility round-trip test)
- **[[CF2]] — Pigeon answers→madmp-edo statements mapping**
  - [ ] [[CF2-013-mapping-TUI]] remaining mapping-TUI slices that [[FEAT-004]] depends on (M-slices still open under [[FEAT-015]])
- **[[FEAT-004]] — Pigeon to maDMP Mapping**
  - [ ] Decomposition sprint-limited: derive Story/Task cards from the existing mapping work ([[FEAT-017]]'s declarative per-catalog specs are R3 candidates — scope with the user before pulling cards)

### Reuse directives (from the Sprint 2 addendum)
- The UI work **reuses the realised TUI components** ([[FEAT-010]] `rdmo-questionary-tui`, [[FEAT-011]] edo-infra admin TUI) — the AUI level of the Abstract Model Trees is deliberately platform-independent and concretizes onto that machinery.
- Schema work targets the **canonical single source of truth**: `schema/ontology/Models/` (established 2026-12-04); transformations under `schema/transformations/` reference it.

### Estimated velocity
> Single person ("@me"), compressed window (4 calendar days incl. the cut).

- **Committed cards in scope:** 1 story slice ([[CF2-011-Pigeon-RDMO-mapping]]) + 1 task ([[CF2-014-T03]] + 2 subtasks) + [[FEAT-004]] decomposition
- **Capacity:** ~3 working days (12-04 → 12-07, cut Monday)
- **Buffer for unplanned work:** ~0.25 day — the window is tight; cut order below applies

**Cut order (stretch first):** 1. [[FEAT-012]] curation UX beyond [[CF2-011-Pigeon-RDMO-mapping]] → roll to Sprint 4; 2. [[CF2-013-mapping-TUI]] remaining M-slices not needed by [[FEAT-004]] → roll; 3. [[CF2-014-T03-S02]] docs → shrink to the regression test only; [[CF2-011-Pigeon-RDMO-mapping]] artefacts are never cut — they are the R3 semantic deliverable.

## 3 · Out of Scope / Deferred
> Cards consciously pushed to a later sprint so the commitment stays honest.

- [ ] [[FEAT-019]] — Declarative Forward + Inverse Transformations (lossless round trip) — **planification slot only** (user instruction 2026-12-04: planned for future sprints, **no decomposition in this sprint**; carries the resolved round-trip misunderstanding: a round trip = transformation procedure + its inverse, validating losslessness and structure preservation)
- [ ] [[CF2-002-maDMP-EDO]] maDMP (`madmp-edo`) statement collection — historical internal-data-model card, superseded by regimo as the interlingua — later sprint
- [ ] [[FEAT-014]] schema-driven questionary generation — R4 ([[REL-006]])
- [ ] [[FEAT-016]] remainder (3 residual gaps) — carry with the register, not a sprint commitment

## 4 · Risks & Dependencies
- **Risk:** four-day window after a two-day release hustle — **Mitigation:** must-have = [[CF2-011-Pigeon-RDMO-mapping]] mapping artefacts + [[CF2-014-T03]]; cut order above; ship Monday whatever reached Done — **Owner:** @me
- **Risk:** [[FEAT-004]] is undecomposed at sprint start — **Mitigation:** decomposition is part of day 1; only pull cards that map existing artefacts ([[CF2-011-Pigeon-RDMO-mapping]], [[FEAT-017]] specs) — **Owner:** @me
- **Depends on:** canonical ontology models (`schema/ontology/Models/madmp-edo.yaml`); registry specs discoverable (4 specs / 0 errors); RDMO instance reachable (`infrastructure/Servers/rdmo-app`)
- **Visibility commitment:** each finished card updates its Activity Log the same day, so the [[EDO Dashboard]] *Sprint focus* shows live progress.

## 5 · Daily / Stand-up Checkpoints
> While the sprint is **active**, update progress here or in the card Activity Logs.

| Day | Date | Cards advanced | Blockers / notes |
|---|---|---|---|
| 1 | 12-04 | Sprint 2 closed; sprint planned + activated; [[REL-005]] date re-anchor 12-16 → 12-07 (user decision) | [[FEAT-004]] decomposition starts tomorrow |
| 2 | 12-05 | | |
| 3 | 12-06 | | |
| 4 | 12-07 | | [[REL-005]] cut day — checklist in the release card |

## 6 · End-of-Sprint Review / Retrospective
> Fill in on the **review/done** day (Mon 12-07, after the cut).

- **Completed vs committed:** <n> / <n> (+ <n> unplanned)
- **What went well:** <...>
- **What to improve (next sprint action):** <...>
- **Outstanding work carried to sprint 4:** <[[FEAT-019]] decomposition? [[CF2-013-mapping-TUI]] M-slices? or none>

---

## References
- **Board:** [[Project Management Kanban]] · **Dashboard:** [[EDO Dashboard]] · **Guide:** [[Projecting Workflow Guide]] · **Release:** [[REL-005]] / [[Release Plan]]
- **Features:** [[FEAT-004]] · [[FEAT-012]] ([[CF2-011-Pigeon-RDMO-mapping]]) · [[FEAT-018]] ([[CF2-014-T03]]) · planification slot: [[FEAT-019]]
- **Working copies:** `schema/ontology/` (canonical models), `components/socket-rdmo/` (mapping TUI + exporter), `schema/transformations/answers__to__madmp/` (harnesses)
- Observable: cards currently `in-progress` / `review` are surfaced live on the Dashboard (*Sprint focus*).
