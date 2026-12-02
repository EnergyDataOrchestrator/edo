---
id: LinkML Beschreibungen für DMP, SMS und internes Format
type: user-story
epic: "[[CF1]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-09
due: 15.01.2027
tags:
  - priority/victory
  - feado/05
---

## Business Context
> **As a** System architect
> **I want to** Formally describe the schemas for DMP, SMS and the internal format using LinkML
> **So that** The later transformations are understandable and machine-actionable

---

## Acceptance Criteria
- [x] **Scenario:** Three LinkML schemas created
	- **Given:** DMP, SMS and internal format structures are known
	- **When:** Classes, slots, types and constraints are defined
	- **Then:** Three LinkML `.yaml` schema files exist with documented modelling decisions

---

## Technical Context & Resources
- **Fragment:** [[05_LinkML_Beschreibung]]
- **Tool:** LinkML (Linked Data Modeling Language)
- **Deliverables:** DMP schema, SMS schema, internal format schema (`*.yaml`) + documentation

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 05. Schema definition pending.
- *2026-11-19:* Three standalone LinkML schemas created and SchemaView-validated (DMP 10/41/4, SMS 2/39/0, internal format 14/57/4); JSON Schema artifact generated (18 `$defs`); modelling-decisions doc written (IRI policy fixed, CV strings kept, `sampling_interval` ISO-8601 + `sampling_interval_source` for gap #16). Card due date corrected 15.03.2026 → 15.01.2027 (kanban was authoritative).
- *2026-11-19:* Mermaid ER diagrams generated for all three schemas (`gen-erdiagram` → `*-erd.mmd` + overview note `05_P05_S05_linkml-diagrams.md`, renders natively in Obsidian). To make the diagram generators work, URI-ish slots (`mbox`, `access_url`, `license_ref`, `url`, `website`) changed from `range: Any` to `range: uriorcurie` (matches spec §3.2 xsd:anyURI; `jsonschemagen` accepted `Any` silently, `erdiagramgen`/`dotgen` reject it). Baselines unchanged; JSON Schema artifact regenerated. Pitfalls recorded in modelling-decisions §5. `scripts/sms/device-67.json` updated with full SMS API relationship snapshot.
