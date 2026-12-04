---
type: release-plan
status: active
cadence: "weekly, Wednesdays"
first-release: 2026-12-02
owner: "@me"
created: 2026-11-30
tags:
  - release
  - planning
related:
  - "[[Project Management Kanban]]"
  - "[[Sprint 1 Planning]]"
---

# EDO Release Plan — Weekly Wednesday Releases

**Cadence:** one release every **Wednesday**, starting **Wed 2026-12-02**, until all features are covered.
**Prior releases:** [[REL-001]] `v0.1.0` and [[REL-002]] `v0.2.0` already shipped on 2026-11-23 — the train below therefore starts at `v0.3.0`.
**Coverage:** 13 features total — [[FEAT-010]] is already done/merged and rides along in R1; the remaining **12 features** are bundled into **6 releases** (R1–R6).

> **Sizing honesty:** bundles are a *plan*, not a commitment. Each Wednesday release ships whatever its bundle's features have reached Definition-of-Done by the cut; anything unfinished rolls to the next release (see *Slip rule*). The two holiday releases (R4, R5) are intentionally slim.

---

## Release train

| Release | Date (Wed) | Proposed tag | Card | Features | Theme / user-visible outcome |
|---|---|---|---|---|---|
| **R1** | **2026-12-02** ✅ **shipped** | `v0.3.0` | [[REL-003]] | [[FEAT-001]] (+ [[FEAT-010]] already merged) | **Foundation.** The four questionary variants (OEP, KIT/RADAR, Dublin-Core, Zenodo) are installable/updatable on a running RDMO via `edo-infra install-pigeon-questionary` + the `rdmo-questionary-tui`; Pigeon selectable at Assay planning (Scenario 1); Dataset-by-DOI verified or de-scoped. |
| **R2** | **2026-12-03** *(pulled forward from 12-09, sprint re-plan)* | `v0.4.0` | [[REL-004]] | [[FEAT-011]], [[FEAT-003]], [[FEAT-013]], [[FEAT-015]] (registry slice), [[FEAT-018]] (round-trip RO-Crate) | **Admin & export.** Administrator runs local-instance administration (questionaries, projects, plugins, instance setup) interactively in the `edo-infra` Textual TUI; maDMP export is semantically complete (Groups 5 & 6 mapped/validated); a DOI can be dropped into a user-selected installed catalog after a feasibility check; every transformation round trip is packaged into a self-sufficient, re-executable RO-Crate ([[FEAT-018]]). |
| **R3** | **2026-12-16** | `v0.5.0` | [[REL-005]] | [[FEAT-004]], [[FEAT-012]], [[FEAT-016]], [[FEAT-017]] | **Semantic layer.** Repeatable Pigeon answers→madmp-edo statements mapping (first end-to-end RDMO→maDMP data flow); data steward can unify schemas and link their elements to existent terms; the Pigeon/regimo attribute model is mapped onto the standard RDMO domain model ([[CF2-011-Pigeon-RDMO-mapping]]) so Pigeon metadata flows into maDMP at the model level. |
| **R4** | **2026-12-23** | `v0.6.0` | [[REL-006]] | [[FEAT-009]], [[FEAT-005]], [[FEAT-014]] | **Assistance & curation** *(holiday-slim)*. Suggestion Engine + Knowledge Base consume the R3 unified terms to suggest metadata while editing; curators load/inspect/enrich/correct an RO-Crate in NovaCrate with a documented round-trip; schema-driven questionary generation turns the unified schemas into installable RDMO questionaries. |
| **R5** | **2026-12-30** | `v0.7.0` | [[REL-007]] | [[FEAT-006]], [[FEAT-002]] | **Workbench & discovery** *(holiday-slim)*. CCA data-editing workbench modernised (safe concurrent editing, RBAC, seed/highlight linking); subject search returns an elastic candidate-dataset set to reuse or enrich. |
| **R6** | **2027-01-06** | `v0.8.0` | [[REL-008]] | [[FEAT-007]], [[FEAT-008]] | **Publishing capstone.** OEP LinkML map transforms the internal format into the OEP target format (automated + validated); (edited) RO-Crates/records publish to the Open Energy Platform — end-to-end findable/reusable. |

After R6 all features are covered; the train continues only for new features or follow-up releases (e.g. `v0.7.x` fixes).

---

## Dependency logic (why this order)

```mermaid
graph TD
    R1[R1 12-02<br/>FEAT-001 questionary toolchain] --> R2[R2 12-09<br/>FEAT-011 admin TUI + FEAT-003 maDMP export + FEAT-013 DOI drop-in]
    R1 --> R3[R3 12-16<br/>FEAT-004 Pigeon-maDMP mapping + FEAT-012 schema/term unification + CF2-011 Pigeon→RDMO-standard mapping]
    R3 --> R4[R4 12-23<br/>FEAT-009 SE + KB + FEAT-005 NovaCrate editing + FEAT-014 questionary generation]
    R4 --> R5[R5 12-30<br/>FEAT-006 UI uplift + FEAT-002 subject search]
    R3 --> R6[R6 01-06<br/>FEAT-008 OEP LinkML map + FEAT-007 OEP publishing]
    R5 --> R6
```

- **R1 → everything:** questionaries are the metadata source for mapping, suggestions and publishing.
- **R3 before R4:** the Knowledge Base ([[FEAT-009]]) consumes the unified, term-linked schemas from [[FEAT-012]]; schema-driven questionary generation ([[FEAT-014]]) likewise consumes the FEAT-012 unified schemas as its input.
- **R3 & R5 before R6:** OEP publishing ([[FEAT-007]]/[[FEAT-008]]) needs the mapping (R3) and the edited/workbench records (R4/R5) to publish something meaningful.
- [[FEAT-011]] early (R2) because it operationalises the R1 toolchain for administrators before feature work scales up.

## Branch strategy per release

- One feature branch per **Feature** (`feat/<slug>` named on the feature card), as established; each feature merges to `main` via squash PR.
- A **release cut** = tag on parent `main` on the release Wednesday (e.g. `v0.2.0`), after the bundle's PRs are merged and the submodule pointers are synced.
- Submodule releases follow the parent: socket-rdmo tags move with its pointer bumps (pattern: `v0.1.0` already exists there).

## Slip rule & cut discipline

- **Cut is Wednesday**, whatever is done is shipped; unfinished features roll right (bundle shifts one week, later bundles keep their Wednesdays unless collisions accumulate).
- **Holiday releases (R4, R5):** if capacity drops, ship the single highest-value feature of the bundle and roll the other; do not skip the Wednesday.
- If a release Wednesday has **nothing** new (bundle not started), skip the tag and note it in this plan — no empty releases.
- Per-feature "must-have vs stretch" is decided in the sprint planning for the sprint covering that release (see [[Sprint 1 Planning]] as the pattern).

## Risks

- **Single-person velocity** (as flagged in Sprint 1): bundles of 2 features/week assume the R1 authoring tail stays closed. Mitigation: the slip rule; FEAT-011/012-style TUI features are deliberately placed where they reuse existing machinery.
- **Holiday weeks (12-21→01-04):** R4/R5 are slim by design; if both slip, R6 may move to 01-13 and the train re-anchors there.
- **Scenario 2 (Dataset-by-DOI) uncertainty:** de-scoping it from R1 is acceptable per the Sprint 1 plan; it then lands in R2/R3 via [[FEAT-003]]/[[FEAT-004]].

## Bookkeeping per release

- [ ] Tag parent `main` (`v0.x.0`) on the release Wednesday
- [ ] Update this table (status column: shipped / rolled)
- [ ] Update [[Project Management Kanban]] feature rows (✅) and the [[EDO Dashboard]]
- [ ] CHANGELOG entry per repo touched
