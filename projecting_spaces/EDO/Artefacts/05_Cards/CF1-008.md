---
id: maDMP Kostenabbildung (Group 5)
type: user-story
epic: "[[CF1]]"
status: done
priority: medium
assignee: "@me"
created: 2026-11-19
due: 08.01.2027
tags:
  - feado/02
  - madmp/walkthrough
---

## Business Context
> **As a** Researcher
> **I want to** document the cost situation of my data management in the maDMP
> **So that** the exported DMP carries a complete `cost` block (maDMP 1.2) and Group 5 of the maDMP walkthrough is closed

---

## Acceptance Criteria
- [x] **Scenario:** Cost entries exported
	- **Given:** The 18 `project/costs/**` questions in the RDMO catalog (personal / non-personal costs for data collection, storage, metadata & interoperability, PID curation, anonymization, security, IPR, …)
	- **When:** Each cost item is decided — answered with an amount **or** explicitly `0` ("no costs")
	- **Then:** The maDMP export renders the `cost` entries with `value` + `currency` (personnel items carry unit PM with description "in PM", non-personnel items carry `currency_code: EUR`)
- [x] **Scenario:** Decision traceable (gap register #13)
	- **Given:** Register item #13 ("decide per cost item whether an answer or an explicit 'no costs' is exported")
	- **When:** The decisions are made (idempotent script) for project **#14** (re-imported Measurement_02 walkthrough project)
	- **Then:** The validation report shows all 18 `dmp/cost[*]` trace rows **OK** and the walkthrough Group 5 is closed

---

## Technical Context & Resources
- **Origin:** maDMP walkthrough (CF1-004), Group 5 — postponed out of the 2026-11-19 session to keep the walkthrough moving
- **RDMO paths:** `project/costs/**` (18 attributes: `data_collection`, `data_storage`, `metadata`, `pid`, `sensitive_data/{anonymization,security}`, `ipr`, … each with `personnel` / `non_personnel`)
- **maDMP target:** `dmp/cost[*]` with `title` (from the mapping spec, e.g. "Personal costs for PID curation"), `value`, `currency`
- **Mapping spec:** `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml` (canonical, bundled; the vault seed `07_Fragments/scripts/dmp/03_P03_S03_madmp-export.mapping.yaml` was deleted 2026-12-03 after promotion)
- **Validation:** live tests `tests/test_live_trace.py` (former standalone script `04_P04_S04_validate-export.py`, ported and deleted 2026-12-03); trace rows `dmp/cost[0..17]`
- **Register:** `components/socket-rdmo/madmp-exporter/docs/catalog-gaps.md` item #13

---

## Tasks
> Tasks are separate cards (each visible on the board) referencing this Story.

- [x] [[CF1-008-T01]] — Verify cost mapping + renderer cover all 18 `project/costs/**` items
- [x] [[CF1-008-T02]] — Decide & answer the cost questions in RDMO project #14 (re-imported Measurement_02)
- [x] [[CF1-008-T03]] — Re-export + validate cost + close register gap #13

## Activity Log / Notes
- *2026-11-19:* Card created from the maDMP walkthrough — Group 5 (costs) postponed with this card. All 18 `project/costs/**` questions unanswered in project #4; `cost` correctly omitted from the export so far. Walkthrough continues with Group 6 (mapping decisions for answered-but-unmapped values).
- *2026-12-01:* **Done.** Project #4 was lost in the instance rebuild; the walkthrough XML was re-imported headlessly as project **#14** and all 18 cost leaves answered + validated (`dmp/cost` trace rows OK, UI export vs. offline render IDENTICAL, structural 36/36). Gap register #13 RESOLVED. New candidate gap from the same run: `project/dataset/sharing/conditions` option not in any option map. Walkthrough Group 6 (option-map decisions) remains open.
