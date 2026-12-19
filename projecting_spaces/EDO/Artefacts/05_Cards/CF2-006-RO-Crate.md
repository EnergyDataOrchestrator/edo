---
id: Generierung RO Crate aus internem Format
type: user-story
epic: "[[CF2]]"
status: in-progress
priority: high
assignee: "@me"
created: 2026-11-09
due: 16.04.2027
tags:
  - priority/victory
  - feado/09
---

## Business Context
> **As a** Researcher
> **I want to** Generate a RO Crate from the internal format
> **So that** The research data can be packaged with its metadata per a standardised format

---

## Acceptance Criteria
- [ ] **Scenario:** RO Crate generated and validated
	- **Given:** The internal format contains linked DMP and SMS data
	- **When:** The generator runs
	- **Then:** A valid RO Crate is produced per the RO Crate specification

---

## Technical Context & Resources
- **Fragment:** [[09_Generierung_RO_Crate]]
- **Specification:** RO Crate (Research Object Crate) 1.1
- **Library:** `rocrate` (`ro-crate-py`, pinned 0.16.0 in `tool/pyproject.toml`)
- **Deliverables:** RO Crate generator (`tool/src/fuseki_proto/ro_crate.py`, command `fuseki-proto crate generate`) + example crate (`scripts/ro-crate/cf2-006-weatherstation.crate/`) + validation report (`validation-report.json` + structural self-check)

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 09. RO Crate generation pending.
- *2026-11-19:* **Generator implemented.** `ro_crate.py` (command `fuseki-proto crate generate`) builds a self-contained RO-Crate 1.1 from the linked DMP+SMS internal-format instance, using the `rocrate` library (pinned 0.16.0) so the metadata is spec-conformant by construction. Registered in `cli.py`; `rocrate>=0.16.0` added to `tool/pyproject.toml`; documented in `tool/README.md` and `scripts/ro-crate/README.md`.
- *2026-11-19:* **Example crate produced.** `scripts/ro-crate/cf2-006-weatherstation.crate/` for the linked weatherstation instance (device 67, five measured properties; input `internal-format/linked-instance.example.json`, CF2-005). It round-trips through `rocrate` and passes the generator's structural self-check 5/5 (root dataset, root required properties, every File resolves in-crate, DMP-SMS link reflected, input preserved).
- *2026-11-19:* **External spec validation pending** — load the whole crate directory into the nova-crate editor (<https://novacrate.datamanager.kit.edu/editor>) against RO-Crate 1.1.
- *2026-11-23:* **First crate from a real RDMO project.** Project #11 ("Semantico – Toolchain for literature classification", DOI-based) ran the full chain: maDMP export (with CF2-007 contact fallback) → sync transform (`transform_madmp`, DMP-only, no SMS device) → `fuseki-proto agnostic-trip instance` (linked-instance JSON) → `fuseki-proto crate generate`. Output: `data/regimo-core/crate-11/` (+ `.zip`). Root metadata: `creator` → Person "Mohamed Anis Koubaa" (from the contact), `funder` → HMC (`https://helmholtz-metadaten.de/about-hmc`); two datasets carried through. Structural self-check **3/5**: the two FAILs are **faithful** — (a) no license answered in RDMO for this project (no license in the maDMP → none in the crate), (b) no SMS sensor record for this DMP-only project (the DMP↔SMS link stays empty). AC stays unchecked: it requires linked DMP+SMS data and the external nova-crate validation.
- *2026-12-19 — Status reconciliation:* generator implemented 2026-11-19 (`infrastructure/fuseki-proto/tool/src/fuseki_proto/ro_crate.py`, command `fuseki-proto crate generate`), example crate produced; AC remains unchecked pending external nova-crate validation (and a linked DMP+SMS crate, see the two faithful FAILs above). Status set to `in-progress`.
