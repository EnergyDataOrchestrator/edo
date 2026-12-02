---
id: Internes Format Beschreibung
type: user-story
epic: "[[CF1]]"
status: done
priority: medium
assignee: "@me"
created: 2026-11-09
due: 18.12.2026
tags:
  - priority/republic
  - feado/04
---

## Business Context
> **As a** System architect
> **I want to** Define an internal intermediate data format
> **So that** Information from sources (DMP, SMS) can be captured and transformed into target formats (RDF-Star Graph)

---

## Acceptance Criteria
- [x] **Scenario:** Internal format specification documented
	- **Given:** Sources (DMP via RDMO, SMS) are identified
	- **When:** The intermediate format is designed
	- **Then:** Fields, types, and entity relationships are documented in a specification with example instances

---

## Technical Context & Resources
- **Fragment:** [[04_Internes_Format_Beschreibung]]
- **Considerations:** What from DMP must be mapped? What from SMS? How are links represented? Extensible for high-level example?

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 04. Design of the internal format specification pending.
- *2026-11-19:* Draft v0.1 of the internal format specification created (`scripts/internal-format/04_P04_S04_internal-format-spec.md`): requirements R1–R8 grounded in the maDMP export mapping (DMP side), the SMS device records (CF1-005), and the targets (RO-Crate/JSON-LD/RDF-star); entity model with 14 classes; vocabulary defined (namespace reuse: dcterms/dcat/foaf/prov/sosa/SMS-CV/RDA-maDMP-CV, new `edo:` terms only for MeasurementSeries, SamplingPlan, Contribution, Cost); worked example instance for the Weatherstation scenario combining DMP + SMS. Open decisions documented (role CV, media types, serialization, IRI policy) plus two source gaps (sampling interval, dataset↔sensor link). Due date aligned with kanban (was 28.02.2026).
- *2026-11-19:* Reviewer decisions incorporated (spec v0.2): contribution roles = RDA maDMP contributor-type CV (DataCite types; free-text `role_template` translation deferred to CF2-003), formats = IANA media types (`text/csv`), serialization = JSON-LD-compatible JSON, source for sampling interval/timeframe = RDMO questions or ELN — registered as gap items #16/#17 in `05_P05_S05_madmp-catalog-gaps.md` (catalog immutable). All fragment tasks complete; AC satisfied. Still open: dataset↔sensor link gap registration (decision pending), IRI policy (deferred to CF1-007).
- *2026-11-19:* Closed. Per decision, the RDMO catalog gaps are summarized to be treated in CF2-001 (the action where a new catalog/questionary for RDMO is developed) and CF2-002; the dataset↔sensor link was registered for that purpose as gap item #18 (interim source: SMS device PID). Register #16–#18 → OPEN → treated in CF2.
