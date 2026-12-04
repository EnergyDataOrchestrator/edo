---
id: maDMP Restabbildung (Group 6)
type: user-story
epic: "[[CF1]]"
status: done
priority: medium
assignee: "@me"
created: 2026-11-19
due: 22.01.2027
tags:
  - feado/02
  - madmp/walkthrough
---

## Business Context
> **As a** Researcher
> **I want to** decide for every answered RDMO question whether it appears in the maDMP export or stays EDO-internal
> **So that** the export is semantically complete without inventing maDMP slots, and the walkthrough's last group is closed

---

## Acceptance Criteria
- [ ] **Scenario:** Every answered-but-unmapped value has a documented decision
	- **Given:** The "answered but not exported (candidate gaps)" list of `validation-report.md` (currently **49** values, growing as the UI walkthrough answers more questions)
	- **When:** Each cluster below is decided — mapped into an existing maDMP slot (extend `03_P03_S03_madmp-export.mapping.yaml`) or accepted as EDO-internal (documented in the gap register / report)
	- **Then:** The validation report shows no "no mapping spec" gap without a decision note
- [ ] **Scenario:** Cluster decisions recorded
	- **Given:** The clusters: (a) dates & phases (`data_collection/…`, `data_cleansing_*`, `data_analysis_*`, `data_archiving_date`, `deletion`), (b) storage & versioning (`storage/type`, `versioning_*`, `software_documentation`), (c) reuse & usage (`dataset/uri` reuse URL, `reuse_scenario*`, `usage_*`, `interoperability`), (d) metadata & quality (`metadata/{scope,standards,mappings}`, `reproducibility`, `creation_methods`), (e) people & funders (`coordination/name`, `funder/{id,name,rdm_policy}`, `preservation/responsible_person/name`), (f) sharing & legal (`sharing/repository`, `preservation/embargo_period`, `legal_aspects/**`, `pids/yesno`)
	- **When:** The walkthrough goes cluster by cluster
	- **Then:** Mapped clusters are verified via the validator (fresh UI export, IDENTICAL + trace rows OK)

---

## Technical Context & Resources
- **Origin:** maDMP walkthrough (CF1-004), Group 6 — postponed out of the 2026-11-19 session (Groups 1–4 verified, Group 5 → [[CF1-008-maDMP-cost-mapping]])
- **Gap list source:** `projecting_spaces/EDO/Artefacts/07_Fragments/scripts/dmp/measurement_02/validation-report.md` → "Answered but not exported (candidate gaps)"
- **Baseline mapping spec (bespoke):** `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml` (single source of truth; the vault seed `03_P03_S03_madmp-export.mapping.yaml` was deleted 2026-12-03)
- **Target (re-plan 2026-12-04):** mapped decisions land as linkml-map derivations in `schema/transformations/answers__to__madmp/` — tree conventions from [[CF2-012-T01-S03]]; bespoke YAML stays the baseline until parity is verified
- **Validator:** `04_P04_S04_validate-export.py --project 4 --ui-json <fresh UI export>` (absolute path)
- **Register:** `05_P05_S05_madmp-catalog-gaps.md` (new register items where maDMP has no fitting slot)
- **Known notes:** maDMP 1.2 has no archiving-date slot (candidates: `distribution/security_and_privacy`, `host/backup_*`, or EDO-internal); `project/dataset/uri` is the reuse-source URL (q119) — candidate for reuse metadata, distinct from q92 `storage/uri` (access_url)

---

## Tasks
> Tasks are separate cards (each visible on the board) referencing this Story.

- [x] [[CF1-009-T01]] — Re-generate & review the answered-but-not-exported gap list
- [ ] [[CF1-009-T02]] — Decide clusters (a) dates & phases, (b) storage & versioning *(pilot: decisions as linkml-map derivations — worked example for CF2-013)*
- [ ] [[CF1-009-T03]] — Decide clusters (c) reuse & usage, (d) metadata & quality
- [ ] [[CF1-009-T04]] — Decide clusters (e) people & funders, (f) sharing & legal
- [ ] [[CF1-009-T05]] — Apply mapping decisions (bespoke baseline + linkml-map derivations) + verify parity

## Activity Log / Notes
- *2026-11-19:* Card created from the maDMP walkthrough — Group 6 (mapping decisions) postponed with this card. State at creation: 49 answered-but-unmapped values across 6 clusters; Groups 1–4 verified IDENTICAL/OK, Group 5 tracked in [[CF1-008-maDMP-cost-mapping]].
- *2026-12-04:* Re-planned (feature [[FEAT-016]]): mapped cluster decisions land as linkml-map derivations in `schema/transformations/answers__to__madmp/` (tree conventions from [[CF2-012-T01-S03]]), so the work directly feeds [[CF2-013-T01-S01]] and exercises the CF2-013 loop on real mapping questions. Cluster (a)+(b) = pilot slice ([[CF1-009-T02]]). Bespoke YAML remains the baseline until [[CF1-009-T05]] verifies parity.
- *2026-12-02:* T01 done. Gap list regenerated against the current catalog + mapping (archived-answers mode; walkthrough project answers live in the vault): **49** answered-but-not-exported values, 24/24 structural checks. Triage in `cluster-triage.md`: (a) 8, (b) 6 → [[CF1-009-T02]]; (c) 9, (d) 8 → [[CF1-009-T03]]; (e) 6, (f) 12 → [[CF1-009-T04]]. One gap is MAPPED-BUT-MISSING-IN-OUTPUT (`preservation/certification` — option-map entry needed, rides with (f)).
