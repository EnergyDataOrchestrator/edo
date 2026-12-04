---
type: sprint-plan
sprint: "Sprint 1"
status: done                # planned | active | review | done — closed 2026-12-02 (early, with the REL-003 cut)
period: "2026-11-30 → 2026-12-04"
goal: "Finish FEAT-001 — install & wire the Pigeon questionary into RDMO reproducibly"
owner: "@me"
created: 2026-11-30
tags:
  - sprint
  - planning
  - cf/2
related:
  - "[[FEAT-001]]"
  - "[[FEAT-010]]"
---

# Sprint 1 — Planning

**Period:** 2026-11-30 → 2026-12-04
**Sprint Goal:** Deliver **[[FEAT-001]] (RDMO Questionary Install & Pigeon Catalog Toolchain)** — the Pigeon questionary is installable/updatable repeatably and a user can select it at Assay planning and describe a Dataset by DOI.

> **Sizing honesty:** this sprint attempts to finish an entire **Feature** (2 Stories, 9 Tasks, ~16 Subtasks) alone in one week. That is large for a single-person sprint. The plan below sequences the work and marks the **must-have** completion path vs. the stretch items. If mid-week the velocity doesn't fit, the highest-value outcome is **CF2-001 Scenario 1 (Pigeon selectable)** + a working `edo-infra install-pigeon-questionary` command.

---

## 1 · Sprint Goal & Commit

- **Goal:** Finish FEAT-001 end-to-end: Pigeon questionary (attributes+options+sections+catalog) installable & updatable via one `edo-infra` command, house terms cleaned, and Scenario 1 + Scenario 2 verified on the RDMO instance.
- **Definition of Done (sprint level):**
- [x] All Task/Subtask cards in scope are `done`, their acceptance criteria ticked *(27/27 subtasks done — reconciled on the board 2026-11-30)*
  - [x] [[CF2-001-Pigeon-questionary]] Scenario 1 (Pigeon questionary **selectable** at Assay planning) verified *(confirmed by user via UI click-through, 2026-12-01)*
  - [x] [[CF2-001-Pigeon-questionary]] Scenario 2 (Dataset description **by DOI**) verified *(live: `edo-infra create-project-from-doi` → project #7, 2026-12-01 — not de-scoped)*
  - [x] `edo-infra install-pigeon-questionary` exists, idempotent, with `--dry-run`/`--verify-only` *(13 unit tests, live `--verify-only` smoke INSTALLED)*
  - [x] Merged on `feat/rdmo-questionary-install` → [[FEAT-001]] set to `done` in frontmatter and on the [[Project Management Kanban]] *(CF2-T03 via PR #2; infrastructure install command merged and tagged `v0.3.0`)*
  - [x] Cards moved + [[EDO Dashboard]] reflects the new statuses *(board hygiene sweep 2026-11-30)*

### Branch & Feature state
- **Branch:** `feat/rdmo-questionary-install` (base `main`) — exists, re-pointed onto the refactor commit `78d1f37`. **Merged** (CF2-T03 via PR #2; install command merged on the infrastructure side, tagged `v0.3.0`). Per the workflow guide the branch can now be archived.
- [[FEAT-001]] `status: done` on the board hub — 100% (27/27 subtasks), both scenarios verified, shipped in [[REL-003]] `v0.3.0` (2026-12-02).

---

## 2 · Scope (planned)

> Pull existing cards from the backlog/active work. Sequence reflects hard dependencies (authoring → verify → install/automate → verify scenarios).

### Story [[CF2-001-Pigeon-questionary]] — Create the Pigeon questionary
- [x] [[CF2-001-T01]] *Author domain attributes* — **done**
	- [x] [[CF2-001-T01-S01]] Audit `pigeon_attributes.xml` vs question set — **done**
	- [x] [[CF2-001-T01-S02]] Add missing `project/dataset` attributes for OEP — **done**
- [x] [[CF2-001-T02]] *Author option sets* — **done**
	- [x] [[CF2-001-T02-S01]] Audit existing option sets — **done**
	- [x] [[CF2-001-T02-S02]] Add missing options to match questions — **done**
- [x] [[CF2-001-T03]] *Author sections + catalog* — **done** (merged via PR #2)
	- [x] [[CF2-001-T03-S01]] Define the section/page/question structure for Assay planning — **done**
	- [x] [[CF2-001-T03-S02]] Wrap sections into pigeon_catalog.xml (Pigeon: OEP Catalog) — **done**
- [x] [[CF2-001-T04]] *Ground in Dublin-Core schema* — **done** (closed with the story 2026-11-30; the mapping doc lives in the package: `pigeon-questionary/dublin-core/rdmo_mapping.md` + `dublin-core/schema/README.md`)
  - [x] [[CF2-001-T04-S01]] Document Pigeon → Dublin-Core mapping — **done**
- [x] [[CF2-001-T05]] *Scenario verification (Pigeon selectable + Dataset-by-DOI)* — **done**
  - [x] [[CF2-001-T05-S01]] — **done**
  - [x] [[CF2-001-T05-S02]] — **done**

### Story [[CF2-0011-questionary-workflow]] — Manage workflow to add/update questionaries
- [x] [[CF2-0011-T01]] *Automated catalog import (`import_pigeon.py`)* — **done** (superseded by [[FEAT-010]])
	- [x] [[CF2-0011-T01-S01]] — **done** (superseded: logic lives in `rdmo-questionary-tui` `orm_ops.import_script`)
	- [x] [[CF2-0011-T01-S02]] — **done** (superseded: order + idempotency covered in the package)
- [x] [[CF2-0011-T02]] *Verify imported components* — **done** (superseded by [[FEAT-010]])
	- [x] [[CF2-0011-T02-S01]] — **done** (superseded: `inspect_script` + `list`/`preview` CLI)
	- [x] [[CF2-0011-T02-S02]] — **done** (superseded: URI/link assertions live in the inspect script)
- [x] [[CF2-0011-T03]] *Clean / replace `kit.edu` terms* — **done** (superseded by [[FEAT-010]])
	- [x] [[CF2-0011-T03-S01]] — **done** (superseded: variant-scoped `remove_script` with ancestor-aware GC)
	- [ ] [[CF2-0011-T03-S02]] — **absorbed by [[CF2-0011-T04-S02]]** (stays open there)
- [x] [[CF2-0011-T04]] *Automate add/update into `edo-infra`* — **done** — **delegates to `rdmo-questionary-tui`** (`orm_ops.import_script`/`inspect_script`/`remove_script` via `HostRdmoConnection`); `--dry-run`/`--verify-only` per S03
	- [x] [[CF2-0011-T04-S01]] Add `edo-infra install-pigeon-questionary` command — **done**
	- [x] [[CF2-0011-T04-S02]] Wire import→verify(+cleanup) into the command — **done** (cleanup deliberately omitted: idempotent import; removal via `rdmo-questionary-tui remove`)
	- [x] [[CF2-0011-T04-S03]] `--dry-run` / `--verify-only` + tests — **done** (13 unit tests green, live `--verify-only` smoke INSTALLED)

### Feature [[FEAT-010]] — Support the Datasteward Adapting RDMO
> Added to the sprint plan **2026-11-30** after the [[FEAT-001]] CF2-T03 work was merged to `main`. New branch `feat/rdmo-questionary-tui` based on `main`. Files: `components/socket-rdmo/pigeon-questionary/scripts/` → new **src-layout Python module + Textual TUI**.

### Story [[CF1-014-datasteward-TUI]] — Datasteward tool: Python module + Textual TUI to manage RDMO questionaries
- [x] [[CF1-014-T01]] *Refactor the ad-hoc scripts into a src-layout Python package* — **done**
	- [x] [[CF1-014-T01-S01]] Extract import/verify/delete/display operations into a package API — **done**
	- [x] [[CF1-014-T01-S02]] Scaffold src-layout package (pyproject, entry points, RDMO-connection abstraction) — **done**
- [x] [[CF1-014-T02]] *Model the three questionary variants (OEP / KIT / Dublin-Core)* — **done**
	- [x] [[CF1-014-T02-S01]] Define each variant's file set + URI namespace + add/remove procedure — **done**
	- [x] [[CF1-014-T02-S02]] Implement idempotent add + safe delete per variant — **done** (KIT/DC are catalog-only no-ops over the shared XML; documented in the variants docstring)
- [x] [[CF1-014-T03]] *Build the Textual TUI (add/remove + preview view)* — **done**
	- [x] [[CF1-014-T03-S01]] Main TUI view: list variants + add/remove actions — **done**
	- [x] [[CF1-014-T03-S02]] Preview view: display a questionary before it is added — **done** (deviation: add offered from main view via `Enter`, not inside preview)
- [x] [[CF1-014-T04]] *Make the module testable* — **done**
	- [x] [[CF1-014-T04-S01]] Unit tests (import/verify/delete, variants, dry-run) — **done** (30 unit tests green)
	- [x] [[CF1-014-T04-S02]] TUI tests + documented integration/smoke test — **done** (3 live tests; add → list → preview → remove round-trip verified on the instance)

### Estimated velocity
> Single person ("@me"), full-time on this feature this week.

- **Committed cards in scope:** 2 Stories · 9 Tasks · ~16 Subtasks (+ **[[FEAT-010]] / [[CF1-014-datasteward-TUI]]**: 1 Story · 4 Tasks · 8 Subtasks, added 2026-11-30 — see Scope § [[FEAT-010]])
- **Capacity:** ~5 working days
- **Buffer for unplanned work (RDMO/DOI/cleanup surprises):** ~0.75 day

---

### Daily plan — proposed sequence (dependency-ordered)

| Day | Focus | Deliverable / exit signal |
|---|---|---|
| **Mon 11-30** | **Close the authoring long-tail.** Finish T01–T03 subtasks: complete the attributes/options/sections/catalog so `import_pigeon.py` runs clean on a clean DB. | `pigeon_attributes/options/sections/catalog.xml` complete; `import_pigeon.py` imports with **0 errors** |
| **Tue 12-01** | **Workflow & housekeeping.** Finish CF2-0011-T01/T02/T03 (import→verify→clean `kit.edu`). Confirm `verify_pigeon.py` shows a coherent tree. | `verify_pigeon.py` lists the Pigeon components; `delete_kit.py` removes legacy `kit.edu` terms cleanly |
| **Wed 12-02** | **Automation.** Build CF2-0011-T04: `edo-infra install-pigeon-questionary` mirroring `install_questionary.py`, wired into `cli.py`, idempotent + `--dry-run`/`--verify-only`. | Command works on the RDMO instance; subtasks S01–S03 done |
| **Thu 12-03** | **Dublin-Core grounding + Scenario 1.** Finish CF2-001-T04 (mapping doc) and verify **CF2-001 Scenario 1** — user can select the Pigeon questionary at Assay planning. | Mapping doc done; Scenario 1 AC ticked on [[CF2-001-Pigeon-questionary]] |
| **Fri 12-04** | **Scenario 2 + close-out.** Verify Dataset-description-by-DOI (CF2-001 Scenario 2) or de-scope explicitly; merge to `main`; tick Feature Done-Means; set [[FEAT-001]] `done`; move cards to Done; review against [[EDO Dashboard]]. | Everything in scope done **or** a written de-scope note; Feature merged |

**Dependency notes**
- CF2-001-T05 (verification) **cannot start** until T01–T03 authoring + install are green.
- Scenario 2 (by DOI) is the **most uncertain** — it touches the exporter/DOI flow and CF2-0011-T04; if it stalls, keep Scenario 1 as the sprint's must-have.
- Keep the import order **attributes → options → sections → catalog** intact (`import_pigeon.py` encodes it). Do **not** conflate the Pigeon catalog with the standard `edo-infra install-questionary` (rdmo-catalog) — separate concern.

---

## 3 · Out of Scope / Deferred
> Conscious pushes so this week's commitment stays honest.

- [ ] [[CF2-002-maDMP-EDO]] maDMP-lightmodel internal data model — deferred to a later sprint (≠ questionary install)
- [ ] [[FEAT-011]] edo-infra Textual Admin TUI — deferred to a later sprint (card: [[FEAT-011]])
- [ ] Standard rdmo-catalog automation refactor — unrelated to Pigeon; only reused as a **pattern**
- [ ] Any Dataset-by-DOI export integrations beyond Scenario 2 verification

**If scope is too large for the week, cut order (stretch first):**
1. CF2-0011-T04 `--verify-only`/`--dry-run` niceties → ship the plain command
2. CF2-001-T04 Dublin-Core mapping → capture as a follow-up task if Scenario 2 depends on it late

---

## 4 · Risks & Dependencies
- **Risk:** Scenario 2 (Dataset-by-DOI) is high-uncertainty and may not fit one week — **Mitigation:** treat Scenario 1 as the must-have; de-scope Scenario 2 with a written note if needed — **Owner:** @me
- **Risk:** RDMO instance state / leftover `kit.edu` data breaks imports — **Mitigation:** clean-DB import test early (Mon), `verify_pigeon.py` as the health check — **Owner:** @me
- **Depends on:** `components/socket-rdmo/pigeon-questionary/` XML sources + scripts exist; RDMO instance + docker reachable; RDMO standard questionary installed (so the instance serves the base catalog)
- **Pattern to mirror:** `infrastructure/edo_infra/src/edo_infra/install_questionary.py` → CLI group `edo_infra/cli.py`

Ensure RDMO on this machine is the one under `infrastructure/Servers/rdmo-app`.

---

## 5 · Daily / Stand-up Checkpoints
> Update while **active**. Keep the [[EDO Dashboard]] *Sprint focus* section as your live signal.

| Day | Date | Cards advanced | Blockers / notes |
|---|---|---|---|
| 1 | 11-30 | Sprint activated (status: planned → active); `main` pushed; `feat/rdmo-questionary-install` re-pointed to `78d1f37` | |
| 1 | 11-30 | CF2-T03 (**[[FEAT-001]]**) merged to `main` via PR #2; created branch `feat/rdmo-questionary-tui` for **[[FEAT-010]]** (CF1: Datasteward TUI) and added its tasks to this plan | |
| 1 | 11-30 | **[[FEAT-010]]** first code landed on `feat/rdmo-questionary-tui` (committed + pushed in `components/socket-rdmo`): src-layout `rdmo-questionary-tui` package, Textual TUI, RDMO bridge + ORM payloads, source-XML preview, CLI, unit tests (25 passing). T01-S02 / T02-S01 / T04-S01 **done**; rest **in-progress**. [[CF1-014-datasteward-TUI]] → in-progress | live RDMO validation (T02-S02 / T04-S02) not yet run |
| 1 | 11-30 | **[[FEAT-010]] merged to `main` via PR #3** (squash `c097c36`); board hygiene: CF1-014 + CF2-001-T01..T03 + CF2-0011-T01..T03 cards flipped to `done`, board columns reconciled; decision recorded — `edo-infra install-pigeon-questionary` ([[CF2-0011-T04]]) delegates to `rdmo-questionary-tui` | |
| 1 | 11-30 | **CF2-0011-T04 done**: `edo-infra install-pigeon-questionary` implemented — delegates to `rdmo-questionary-tui` (`orm_ops` payloads via `HostRdmoConnection`); `--variant/--dry-run/--verify-only`; 13 unit tests green; live `--verify-only` smoke: OEP INSTALLED. **Restructure:** `infrastructure/scripts` → `infrastructure/edo_infra` (src-layout, own tests, future admin-TUI home) | submodule on `feat/install-pigeon-questionary` (not yet merged) |
| 2 | 12-01 | Release train planned: [[REL-003]]..[[REL-008]] cards + [[Release Plan]] (weekly Wednesdays, R1 = `v0.3.0` on 12-02); [[FEAT-012]] Schema Unification and Term Linking created (CF2, backlog); **CF2-001-T05 Scenario 2 verified live** — `edo-infra create-project-from-doi --doi 10.5445/IR/1000162908` → project #7 (21 values, OEP catalog); T05-S02 → review, T05 → in-progress; T04 third AC closed | Scenario 1 UI click-through pending human confirmation ([[CF2-001-T05-S01]] in review) |
| 2 | 12-01 | **T05 Scenario 1 confirmed by user** (UI click-through on http://127.0.0.1:8000); T05/S01/S02 → done; story [[CF2-001-Pigeon-questionary]] → done; FEAT-001 subtask count reconciled on the board (27/27 done) | FEAT-001 Done-Means fully met — REL-003 cut pending |
| 3 | 12-02 | **Sprint closed early.** [[REL-003]] `v0.3.0` cut and shipped (tag `d90c8d4` on infrastructure `main`; release checklist ✅ in [[REL-003]]). All sprint-1 scope was already done by 12-01; the freed capacity went to Sprint 2, which started its planning day on 12-02. | — |
| 4 | 12-03 | — (sprint closed; capacity in Sprint 2) | — |
| 5 | 12-04 | — (sprint closed; capacity in Sprint 2) | — |

---

## 6 · End-of-Sprint Review / Retrospective
> Filled 2026-12-03 when the sprint file was closed out.

- **Completed vs committed:** 3 / 2 stories (committed 2 + pull-in [[FEAT-010]]/[[CF1-014-datasteward-TUI]]) · 13 / 9 tasks · 27 / ~24 subtasks — **all done, nothing rolled**
- **FEAT-001 Done-Means met?:** yes — Scenario 1 *and* Scenario 2 verified (nothing de-scoped); shipped in [[REL-003]] `v0.3.0` on 2026-12-02
- **What went well:** the mid-sprint pull-in of [[FEAT-010]] replaced the ad-hoc Pigeon scripts with a proper src-layout package + Textual TUI instead of piling on more scripts; both verification scenarios were confirmed live on the instance by 12-01, a day ahead of plan
- **What to improve (next sprint action):** the sizing-honesty warning was justified — the original 2-story commitment plus the FEAT-010 pull-in only fit because the authoring long-tail was already finished at sprint start; keep pull-ins priced against the cut order (Sprint 2 hit the same dynamic twice and had to re-plan, see its planning file)
- **Outstanding work carried to sprint 2:** none from the committed scope — [[CF2-002-maDMP-EDO]] stays a conscious deferral (out of scope here), and CF2-0011-T03-S02 remains absorbed by CF2-0011-T04-S02 (documented decision, not open work)

---

## References
- **Board:** [[Project Management Kanban]] · **Dashboard:** [[EDO Dashboard]] · **Guide:** [[Projecting Workflow Guide]]
- **Feature:** [[FEAT-001]] · **Stories:** [[CF2-001-Pigeon-questionary]], [[CF2-0011-questionary-workflow]]
- **Working copies:** `components/socket-rdmo/pigeon-questionary/`, `infrastructure/edo_infra/src/edo_infra/`
- Observable: cards currently `in-progress` / `review` are surfaced live on the Dashboard (*Sprint focus*).
