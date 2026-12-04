---
id: "CF2-011 — Map the Pigeon/regimo attribute model onto the standard RDMO domain model"
type: user-story
priority: high            # high | medium | low
assignee: "@me"
status: backlog           # backlog | in-progress | review | done
feature: "[[FEAT-012]]"
epic: "[[CF2]]"
created: 2026-12-02
due: 16.12.2026
tags:
  - user-story
  - cf/2
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. **Tasks/Subtasks live in their own cards** (not inline here) — see the **Tasks** section.

# [[CF2-011-Pigeon-RDMO-mapping]] — Map the Pigeon/regimo attribute model onto the standard RDMO domain model

## Business Context
> **As a** EDO maintainer / data steward
> **I want to** an explicit, machine-readable mapping from the Pigeon/regimo attribute set (EDO namespace, `https://kit.edu/terms/domain/...`) onto the **standard RDMO domain model** (`project.*`, `dataset.*`, …)
> **So that** the gap between Pigeon-captured metadata and maDMP is closed at the model level: generic RDMO→maDMP machinery (exporter, [[FEAT-004]]) can consume Pigeon answers without re-deriving the semantics per export — the source (Pigeon) and sink (RDMO standard / maDMP) schemas stay independent yet interoperable via mapping

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [ ] **Scenario:** Mapping artifact exists per variant
  - **Given:** the per-variant folders under `components/socket-rdmo/pigeon-questionary/<variant>/`
  - **When:** the mapping is authored
  - **Then:** each variant folder carries a machine-readable Pigeon→RDMO-standard mapping (sibling of `doi_mapping.yaml`), plus a human-readable rationale (extending `rdmo_mapping.md`)
- [ ] **Scenario:** Coverage is audited and explicit
  - **Given:** the Pigeon attribute inventory (all variants)
  - **When:** it is compared against the RDMO standard attribute tree
  - **Then:** every Pigeon attribute is either mapped to a standard RDMO attribute, marked EDO-internal (with reason), or marked unmapped (open)
- [ ] **Scenario:** Downstream consumes the mapping
  - **Given:** the maDMP exporter / [[FEAT-004]] mapping procedure
  - **When:** a project with Pigeon answers is exported
  - **Then:** the exporter resolves Pigeon attributes through the mapping artifact instead of per-variant ad-hoc logic
- [ ] **Scenario:** Term links preserved
  - **Given:** [[FEAT-012]] term linking (DataCite, DC, OEMetadata, …)
  - **When:** a Pigeon attribute is mapped to a standard RDMO attribute
  - **Then:** the external term links of both ends remain consistent (mapped pairs link to compatible terms)

## Tasks
> ⚠️ Listed here only as **links** to their own cards — do **not** inline task bodies inside the story. Each Task/Subtask is a separate card that appears on the board.

- [ ] [[CF2-011-T01]] — Inventory Pigeon attributes vs. the standard RDMO attribute tree (per variant)
- [ ] [[CF2-011-T02]] — Author the machine-readable Pigeon→RDMO-standard mapping artifacts
- [ ] [[CF2-011-T03]] — Make the maDMP exporter / FEAT-004 consume the mapping

## Technical Context & Resources
- **Feature / branch:** [[FEAT-012]] (`feat/schema-term-unification`)
- **Epic:** [[CF2]]
- **Files / repos affected:** `components/socket-rdmo/pigeon-questionary/<variant>/` (mapping artifacts), maDMP exporter mapping spec (`03_P03_S03_madmp-export.mapping.yaml`), `rdmo_mapping.md` per variant
- **References:** per-variant `rdmo_mapping.md` (current implicit mapping); [[CF2-001-T04]] (Pigeon→Dublin-Core grounding); [[CF1-009-maDMP-remaining-mapping]] (Group 6 EDO-internal decisions — same pattern: mapped / EDO-internal / unmapped)
- **Slot:** R3 / [[REL-005]] — feeds [[FEAT-004]] and, via the unified terms, [[REL-006]] (Knowledge Base)

## Activity Log / Notes
- *2026-12-02:* Story created after the user identified the conceptual gap: the Pigeon attributes live in an EDO namespace and no item maps them onto the standard RDMO domain model; accepted recommendation to file it under [[FEAT-012]] and slot it into R3.
