---
id: "CF2-009 — Generate RDMO questionary artifacts from a platform schema"
type: user-story
status: backlog             # backlog | in-progress | review | done
assignee: "@me"
epic: "[[CF2]]"
feature: "[[FEAT-014]]"
branch: "feat/schema-questionary-generation"
owner: "@me"
created: 2026-12-01
tags:
  - story
  - cf/2
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a sprint (INVEST). Follows the template under `Organisation/`.

# CF2-009 — Generate RDMO questionary artifacts from a platform schema

## Business Context
> **As a** datasteward
> **I want to** run a generator over a platform schema (XSD / JSON Schema / LinkML) and get the per-variant RDMO artifacts as a reviewable draft
> **So that** new publication-target catalogs are derived from the schema's single source of truth instead of hand-crafted, and schema changes propagate as reviewable diffs

## Acceptance Criteria
- [ ] Generator runs on at least one existing variant's schema (e.g. `kit/schema/RadarElements.xsd`) and produces: attribute-tree XML, option sets from enumerations, `rdmo_mapping.md` skeleton, `doi_mapping.yaml` skeleton
- [ ] Output respects the EDO domain namespace and the per-variant folder structure, so `rdmo-questionary-tui preview / add / remove` work unchanged on generated artifacts
- [ ] Regeneration is idempotent and produces a reviewable diff; hand refinements are never silently overwritten (e.g. generated files are clearly marked / placed in a `generated/` overlay or carry generation headers)
- [ ] Documented in `pigeon-questionary/README.md` (how to generate, what is generated vs. authored)
- [ ] Unit tests cover the schema→artifact transformation (no live instance needed); suite stays green with `pytest -m "not live"`

## Tasks
> Tasks are separate cards under `Artefacts/06_Tasks/`, decomposed when the story enters a sprint.

- [ ] *(to be decomposed at sprint planning — suggested: T01 schema-parsing layer per format; T02 attribute/option emission; T03 catalog skeleton template + steward-refinement workflow; T04 idempotent regeneration + diff; T05 docs + live round-trip)*

## Parent / Context
- **Feature / branch:** [[FEAT-014]] (`feat/schema-questionary-generation`)
- **Epic:** [[CF2]]
- **Follow-up to:** [[FEAT-012]] Schema Unification and Term Linking
- **Related:** [[FEAT-010]] (rdmo-questionary-tui machinery this plugs into), [[FEAT-008]] (LinkML map, opposite direction)

## Activity Log / Notes
- *2026-12-01:* Story created during the FEAT-014 card drafting (user-approved follow-up to the FEAT-013 architecture review). Backlog; decomposition happens at sprint planning.
