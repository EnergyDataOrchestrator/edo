---
id: Transformationen von DMP und SMS ins interne Format
type: user-story
epic: "[[CF2]]"
status: in-progress
priority: high
assignee: "@me"
created: 2026-11-09
due: 05.03.2027
tags:
  - priority/victory
  - feado/06
---

## Business Context
> **As a** System architect
> **I want to** Document the transformations from DMP and SMS into the internal format
> **So that** The mapping rules and data conversion are reproducible and edge cases are handled

---

## Acceptance Criteria
- [x] **Scenario:** Transformation rules documented
	- **Given:** Source formats (DMP via RDMO, SMS) and target format (internal) are defined
	- **When:** Mapping rules are captured
	- **Then:** Field-level transformations, edge cases, and handling of missing values are documented
	
- [ ] **Scenario:** The transformed project is stored in the Fuseki triplestore *(open: finding F1 — `hasContact` shape/mapping conflict, see log)*
	- **Given:** The mapping rules from Scenario 1 are available, the DMP export `07_Fragments/scripts/dmp/measurement_02/Measurement_02-13.json` (maDMP for "Measurement_02" with `dmp_id` `urn:uuid:d9e575a1-7ae1-588a-be39-b44574958fa0`, project "Measurement_02", contributors, dataset "bnetza_vorhabenpunkte_bbplg_2" incl. distributions) and the corresponding SMS record are provided, and the Fuseki prototype is running (TDB2 dataset `/projects` on port 3031)
	- **When:** The DMP and SMS records are transformed into the internal format per the documented mapping rules and the resulting instance graph is stored in `/projects` (e.g. `fuseki-proto load <internal-format-graph.ttl>` or `POST /projects/data` with `Content-Type: text/turtle`)
	- **Then:** The project is persisted in the triplestore and retrievable via SPARQL at `/projects/query` with all transformed fields (project title/interval, `dmp_id`, contributors, dataset incl. distributions, and the SMS-side data), and the stored graph validates against the `project-claim-shapes.ttl` SHACL shapes

- [x] **Scenario:** Round-trip via the Fuseki triplestore preserves the data
	- **Given:** The Fuseki prototype from (Jena Fuseki Full on port 3031, TDB2 dataset `/projects`, SHACL shapes `project-claim-shapes.ttl`) is running, and the transformed instance graph is loaded into `/projects`
	- **When:** The project graph stored in the triplestore is dumped back out (e.g. via `/projects/data?graph=default`) and compared with the original DMP and SMS records and with the internal-format instance before loading
	- **Then:** The dumped graph carries the same data as the original DMP and SMS sources (field-level equality, no lost information, missing values handled per the documented mapping rules), and the dump validates against the project-claim SHACL shapes

---

## Technical Context & Resources
- **Fragment:** [[06_Transformationen]]
- **Questions:** Which fields map 1:1? Which need transformation? Any lost information? How are missing values handled?

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 06. Transformation documentation pending.
- *2026-11-19:* Fuseki prototype set up according to `07_Fragments/scripts/fuseki-proto/README.md` (Jena Fuseki Full built from source, datasets `/projects` (TDB2) and `/shapes`, sample `data/sample-project.ttl` loaded, SHACL validation via `pyshacl`). This is the first activity of the card: the round-trip test scenario (dump from the triplestore and verify data equality against the original DMP and SMS) builds on this database.
- *2026-11-19 — Scenario 1 realised (transformation rules documented and applied):*
	- The rule catalogue in `trafos/patterns.md` (P1–P42, S1–S16) was applied **concretely** to the instance `dmp/measurement_02/Measurement_02-13.json` + `sms/device-67.json` + `sms/device-67-property-159-air-temperature.json` by the new script `fuseki-proto/tool/src/fuseki_proto/trip.py` (`fuseki-proto trip transform`). 50 rule applications, every decision and loss recorded in `data/trip/<ts>/trip-report.json`; full realisation documentation in `trafos/README.md` (§4).
	- Role translation (P8): "Responsible for preservation" → `Data Curator`; "Responsible for metadata …" → `Data Curator`; unmapped → default `Other`. The free-text role is lost in the CV translation (documented).
	- Format translation (P34): "CSV and JSON" → `text/csv` + `application/json` (IANA media-type IRIs, following `sample-project.ttl`).
	- Datasheet overrides (S10–S12, authority per CF1-005): SMS range −80…60 rejected → datasheet −40…+80; SMS accuracy/resolution `null` → datasheet "±0.3 K @ 25 °C; ±1.0 K over -40…+80 °C" / 0.1. A negative check asserts the raw SMS values are NOT in the graph.
	- Missing-value handling exercised for real: no `language` → default `eng` (P3); no `contact` → omit (P6); no dataset `type` → omit (P22); no costs → omit (P9).
	- Documented losses (each verified by a negative check): `security_and_privacy` dropped (P28 — no v0.2 target); no machine-readable dataset↔sensor link — this export's dataset description carries no `PIDINST:` fragment, so the SMS sensor is stored as a standalone node (P30, gap #18); funder/grant not carried; SMS-CV and equipment-type *names* dropped (URIs survive).
- *2026-11-19 — Scenario 2 realised (store), one open finding:*
	- `fuseki-proto trip store`: default graph of `/projects` cleared, transformed graph (78 triples) loaded, retrievability confirmed via SPARQL (`/projects/query` → project "Measurement_02", `dmp_id` `urn:uuid:d9e575a1-…`).
	- SHACL validation (pyshacl, `shapes/project-claim-shapes.ttl`) → **1 violation**: `edo:hasContact` `sh:minCount 1` fails because the export has no contact. **Finding F1:** conflict between mapping rule P6 (omit when absent) and `project-claim-shapes.ttl` (contact required). Decision needed: relax the shape vs. guarantee a contact in the RDMO export vs. derive from a contributor. All other constraints conform.
	- **Finding F2 (fixed):** `foaf:PersonShape` types `foaf:mbox` as `xsd:anyURI`; an IRI (and a plain literal) violates the datatype constraint. `trip.py` now emits `mailto:…` as an `xsd:anyURI` typed literal; the same defect in `data/sample-project.ttl` was corrected (the sample now conforms).
	- Findings F1–F7 (incl. documentation inconsistencies: title rule P1 vs. spec §4, `sosa:` namespace `#` vs. `/`, `dcat:format` IRI vs. literal, maDMP `pid_system` string-vs-list) in `trafos/README.md` §6.
- *2026-11-19 — Scenario 3 realised (round trip):*
	- `fuseki-proto trip verify`: `/projects` dumped back out (`roundtrip-dump.ttl`, 6038 bytes), the dump re-uploaded into the named replay graph `<urn:edo:trip:replay>`, and **41 field-level checks** evaluated against BOTH the replay graph (the dump) and the default graph, comparing against values extracted directly from the original DMP and SMS JSON sources.
	- Result: **41/41 passed on both graphs**; triple-count equality store (78) == replay (78). Positive checks cover every mapped DMP and SMS field (title/description/language/interval/dmpId, both contributions incl. roles + mbox, dataset id/title/description/issued/keywords/personal/sensitive/quality assurance/preservation statement, both distributions incl. access URL, formats, pid system, host, license; sensor title/model/manufacturer/type/PID; measured property incl. datasheet override). Negative checks verify the documented losses are indeed absent.
	- Run artifacts: `fuseki-proto/data/trip/20261119-173927/` (`project-graph.ttl`, `roundtrip-dump.ttl`, `trip-report.json`).
- *2026-11-19 — Tooling:* `trip.py` added under `fuseki-proto/tool/src/fuseki_proto/` and wired as `fuseki-proto trip` (transform/store/verify/run) in the maintenance CLI; `pyshacl` installed into the tool venv for the SHACL stage. AC state: scenarios 1 and 3 ✅; scenario 2 open solely due to finding F1 (shape/mapping decision, not a transformation defect).

- *2026-11-19 — F3/F4/F5 closed (spec-vs-catalogue wording harmonisation):*
	- **F3 (title):** spec §4 example and `sample-project.ttl` now use the project title “Measurement_02” (catalogue P1), not the DMP-document title “maDMP for Measurement_02” (`dmp/title`). A note in §4 records the `project/title` vs `dmp/title` distinction; P1 annotated in `trafos/patterns.md`.
	- **F4 (sosa namespace):** `sample-project.ttl` `sosa:` → `http://www.w3.org/ns/sosa/` (slash), matching spec §3.1, the SHACL shapes and trip.py/agnostic_trip.py output. Verified via rdflib: all sosa IRIs expand to the slash form.
	- **F5 (dcat:format encoding):** spec §3.3 and §4 example now document the Media-Type-**IRI** representation `http://purl.org/NET/mediatypes/<type>` (matches `sample-project.ttl` and trip.py); catalogue P34 harmonised (realised as substring → media-type IRI, F10 nuance).
	- Validated: spec §4 JSON block parses (title/format updated); `sample-project.ttl` parses with rdflib (56 triples, all sosa IRIs slash-form). Findings table `trafos/README.md` §6: F3/F4/F5 → Resolved.
- *2026-12-19 — Status reconciliation:* scenarios 1 and 3 are realised (`trip.py`, `fuseki-proto trip verify` 41/41); scenario 2 remains open solely on finding F1 (`edo:hasContact sh:minCount 1` in `infrastructure/fuseki-proto/shapes/project-claim-shapes.ttl` vs the P6 omission; `trip.py` still logs the conflict). Status set to `in-progress`.
