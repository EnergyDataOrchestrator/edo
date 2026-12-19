---
id: "CF2-013 — Mapping TUI: generate, edit and run transformations (renderer vs linkml-map)"
type: user-story
priority: high
assignee: "@me"
status: in-progress
feature: "[[FEAT-015]]"
epic: "[[CF2]]"
created: 2026-12-03
due: 16.12.2026
tags:
  - user-story
  - cf/2
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. **Tasks/Subtasks live in their own cards** (not inline here) — see the **Tasks** section.

# [[CF2-013-mapping-TUI]] — Mapping TUI: generate, edit and run transformations (renderer vs linkml-map)

## Business Context
> **As a** data steward
> **I want to** use a TUI to generate, edit and run transformations described in a file like `madmp-export.mapping.yaml` — executed either by the bespoke `renderer.py` or by the linkml-map approach
> **So that** I can compare the two engines' performances while parametrising them differently, and build up a **closed loop** for evolving the maDMP mapping

**The closed loop this story establishes:**

```
schema pair ──generate──▶ mapping file ──edit──▶ mapping file
                              ▲                        │
                              │                    run (engine: bespoke | linkml-map)
                              │                        ▼
                        decision ◀── trace matrix / validation ── maDMP output
                    (map it / keep internal → spec or catalog-gaps register)
```

The first milestone is a **second version of the renderer based on linkml** (linkml-map-backed engine), producing maDMP output identical to the bespoke renderer on the shared seed project — the baseline against which the TUI compares.

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [ ] **Scenario:** generate a mapping draft
	- **Given:** a source schema (e.g. RDMO answers) and a target schema (e.g. `madmp-lightmodel.yaml`)
	- **When:** the TUI generate action runs
	- **Then:** a draft mapping file is produced in the canonical `transformations/<source>__to__<target>/` layout, discoverable by the registry ([[CF2-012-transformation-registry]])
- [ ] **Scenario:** edit with loud validation
	- **Given:** a mapping file (bespoke leaf-spec grammar or linkml-map) open in the TUI editor
	- **When:** the user saves an invalid spec
	- **Then:** a `SpecError` naming file + reason is shown; a valid save is re-validated and reported
- [x] **Scenario:** run with either engine
	- **Given:** the shared seed project's answers and a mapping file
	- **When:** the TUI run action executes with `engine=renderer` or `engine=linkml-map`
	- **Then:** both produce a maDMP document; the linkml-map output is compared against the bespoke output (identical on the seed = milestone M1)
- [ ] **Scenario:** compare performances parametrically
	- **Given:** both engines runnable on the same inputs
	- **When:** the TUI compare action runs over a parameter set (e.g. per-section or per-leaf engine assignment, N repetitions)
	- **Then:** a report shows timing + trace-matrix status per parametrisation, so the data steward can decide per slice which engine carries which section

## Technical Context & Resources
- **Bespoke engine:** `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/renderer.py` + grammar of `data/madmp-export.mapping.yaml` ([[FEAT-017]])
- **linkml-map engine:** the declarative transformation registry ([[FEAT-015]], [[CF2-012-transformation-registry]]); first migration slice is the cost section ([[CF2-012-T03-S01]])
- **Validation/trace:** `traceability.py` trace matrix + structural checks ([[CF1-008-maDMP-cost-mapping]]); seed via the shared test data (`testing/rdmo/`, located by title)
- **TUI:** extends `rdmo-questionary-tui` (TransformsScreen exists — [[CF2-012-T02-S02]])
- **Relationship:** [[FEAT-017]] scopes the per-catalog spec split; this story supplies the tooling loop that drives and verifies it

## Tasks
> Tasks are separate cards (each visible on the board), linked here. Decompose at slotting.

- [x] [[CF2-013-T01]] — linkml-map-backed renderer v2: identical maDMP on the seed (M1)
	- [x] [[CF2-013-T01-S01]] — author `answers__to__madmp` linkml-map spec (seed parity target)
	- [x] [[CF2-013-T01-S02]] — Django-free engine adapter (linkml-map → maDMP document)
	- [x] [[CF2-013-T01-S03]] — M1 verification harness: bespoke vs v2 trace-matrix + byte-identical output on the seed
- [ ] [[CF2-013-T02]] — TUI generate/edit screens with loud spec validation
	- [ ] [[CF2-013-T02-S01]] — generate screen: scaffold a mapping spec from schema/answers
	- [ ] [[CF2-013-T02-S02]] — edit screen: spec editing with loud validation errors
- [ ] [[CF2-013-T03]] — TUI run + compare screens (engine parametrisation, timing + trace report)
	- [ ] [[CF2-013-T03-S01]] — run screen: execute either engine over a spec + seed
	- [ ] [[CF2-013-T03-S02]] — compare screen: parametrised timing + trace-matrix report

## Activity Log / Notes
- *2026-12-03:* Card created from the closed-loop discussion (FEAT-015/FEAT-017/FEAT-016 convergence): rebuild the renderer as a linkml-based v2, wrap both engines in one TUI, compare performances by parametrisation.
- *2026-12-04:* Decomposed into [[CF2-013-T01]] (+S01–S03), [[CF2-013-T02]] (+S01–S02), [[CF2-013-T03]] (+S01–S02); cards committed (`419eeae`) and added to the CF2 backlog. Dependency noted: T01 builds on the registry tree landed by [[CF2-012-T01-S03]] and the cost-section derivations of [[CF2-012-T03-S01]] (no file collision; ordering matters).
- *2026-12-03 (T01 complete):* **Milestone M1 verified** — `verify_m1_parity.py` gate: bespoke ≡ linkml-map v2 on the seed (31 rows), field-level parity over 66 leaf paths / 0 deviations, structural checks 37/37 on BOTH outputs, all documented normalisations identical to the pytest parity suite (S01 spec `4ce1bbc`, S02 adapter `47be501`, S03 harness). The run-with-either-engine scenario above is thereby satisfied at the harness level; the TUI run/compare screens (T03) remain.
- *2026-12-19 — Status reconciliation:* T01 + S01–S03 done (M1 verified); T02/T03 and their subtasks remain backlog. Status set to `in-progress`.
