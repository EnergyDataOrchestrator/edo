---
id: Verknüpfung von DMP und SMS
type: user-story
epic: "[[CF2]]"
status: done
priority: medium
assignee: "@me"
created: 2026-11-09
due: 02.04.2027
tags:
  - priority/republic
  - feado/08
---

## Business Context
> **As a** System architect
> **I want to** Decide where and how the DMP and SMS are linked
> **So that** The combined dataset carries the full metadata context (project + sensor)

---

## Acceptance Criteria
- [x] **Scenario:** Linkage strategy documented and exemplified
	- **Given:** Both a DMP and an SMS sensor description exist
	- **When:** The workflow determines the linkage point and technique
	- **Then:** The linkage strategy (reference/merge/annotation) is documented with an example instance

## Decision (2026-11-19)

**Where — in the internal format, as first-class relations (not in NovaCrate, not a source merge).**
The DMP`Dataset` is linked to the SMS `Sensor` by `prov:wasGeneratedBy`; the `Sensor` links to its `MeasuredProperty[]` by `sosa:observes`. Both slots already exist in the internal-format schema (`Dataset.was_generated_by`, `Sensor.observes`, `Dataset.observes`) and in the spec ERD (§2). The source documents (maDMP JSON / SMS JSON:API) are **not** merged — the link lives in the EDO pivot graph only, so DMP and SMS provenance stay separable (R7).

**How — reference (IRI/blank-node), not merge and not annotation.**
`Dataset prov:wasGeneratedBy Sensor` is a reified graph edge (a reference to the Sensor node), not a copying of sensor fields into the Dataset and not a textual annotation. **Join key = the sensor PID (handle).** Today that PID appears twice: (a) machine-readable, as the SMS `Sensor.edo:identifier` (`21.11157/…`, S5), and (b) only as free text `PIDINST: …` in the DMP `dataset/description` (gap register #18, P30). The linkage therefore needs the DMP side of the PID to become machine-readable before it can be **populated and map-able** (see F12).

**Which metadata is linked:** the `Dataset → Sensor` edge, and through `Sensor.sosa:observes`, its full `MeasuredProperty[]` (quantity, unit, range, accuracy, resolution, sampling media, compartment, aggregation, SMS-CV URIs). Optionally `Dataset.realized_as → MeasurementSeries`, which itself `prov:wasGeneratedBy` the Sensor.

**Bidirectional?** Yes in the schema — both `Dataset prov:wasGeneratedBy Sensor` (dataset side) and `Sensor sosa:observes MeasuredProperty` (sensor side) exist. Today only the sensor side is ever emitted (standalone Sensor node); the dataset side is never populated (P30 logs a rule but adds no triple).

**Consequence for F12 (map-ability):** once the DMP carries the sensor PID machine-readably (structured instrument-PID question — new catalog, CF2-001/002 — or an ELN/resolvable PID), the `prov:wasGeneratedBy` slot becomes a normal slot derivation and P30 **moves into the map**. Until then the link is provisioned on the EDO layer / exemplified manually. See fragment `07_Fragments/scripts/internal-format/linkage-strategy.md` and the example instance.

---

## Technical Context & Resources
- **Fragment:** [[08_Verknuempfung_DMP_SMS]]
- **Questions:** Where (internal format / NovaCrate / during transformation)? How (references / merging / annotation)? Which metadata linked? Bidirectional?
- **Linkage point (already modelled in the schema):** `scripts/internal-format/04_P04_S04_internal-format-spec.md` §2 ERD + `scripts/linkml/05_P05_S05_internal-format-schema.yaml` — `Dataset.prov:wasGeneratedBy → Sensor`, `Dataset.sosa:observes → MeasuredProperty`, `Sensor.sosa:observes → MeasuredProperty`, `Dataset.realized_as → MeasurementSeries`.
- **Gap being closed:** register item **#18** (`dataset↔sensor link`), `scripts/dmp/05_P05_S05_madmp-catalog-gaps.md` — today only free-text `PIDINST:` in `dataset/description`; plus catalogue **P30/N6** and finding **F12** in `scripts/trafos/`.
- **Join key:** sensor PID (handle) — SMS `Sensor.edo:identifier` (S5) ⇄ DMP `PIDINST:` (P30).
- **Example reference structure (intended, hand-authored):** `scripts/fuseki-proto/data/sample-project.ttl` shows `Dataset prov:wasGeneratedBy [sosa:Sensor … sosa:observes …]` for the weatherstation.
- **Current deficiency:** `trip.py` P30 branch logs a rule but never adds the `prov:wasGeneratedBy` triple; the Sensor is emitted as a standalone node. Verified 2026-11-19.

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 08. Linkage strategy analysis pending.
- *2026-11-19:* **Decision made (see above):** linkage lives in the **internal format** as **reference** relations (`Dataset prov:wasGeneratedBy Sensor`, `Sensor sosa:observes MeasuredProperty`), join key = sensor PID. Logged F12/P30 consequence: link becomes map-able once the DMP carries the sensor PID machine-readably (CF2-001/002).
- *2026-11-19:* **Deliverables complete — scenario [x].** Wrote fragment `07_Fragments/scripts/internal-format/linkage-strategy.md` and exemplified instance `07_Fragments/scripts/internal-format/linked-instance.example.json` (weatherstation device 67, all five measured properties 157–161, matching handle PID `21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8`). Updated `trafos/patterns.md` P30/N6 + `trafos/README.md` F12 (P30 linkage decision made; S6/P18 subject minting remains open).
- *2026-11-23:* **The linked instance is now generatable.** New `fuseki-proto agnostic-trip instance` command serialises a transform report into the schema-driven JSON-LD linked instance — the example instance is no longer only hand-authored. The `Dataset prov:wasGeneratedBy Sensor` edge is injected into the first dataset when a sensor record is present (SMS extras); project #11 is DMP-only, so its linked instance correctly carries no sensor link.
- *2026-12-19 — Status reconciliation:* AC `[x]`; linkage decision made 2026-11-19. Promoted files: `schema/target_models/regimo/linkage-strategy.md`, the linked example is now at `projecting_spaces/EDO/Artefacts/04_Instantiations/linked-instance.example.json` and `components/socket-ux/tests/data/linked-instance.example.json`; `fuseki-proto agnostic-trip instance` generates the linked instance. Status set to `done`.
