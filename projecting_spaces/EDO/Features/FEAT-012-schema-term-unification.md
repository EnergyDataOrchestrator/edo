---
id: "FEAT-012 — Schema Unification and Term Linking"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF2]]"
branch: "feat/schema-term-unification"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-012 — Schema Unification and Term Linking

A capability that lets the **data steward unify some or all of the schemas
present in the system** (e.g. the per-variant RDMO questionaries, the
maDMP export schema, publication-target schemas) **and link their elements
to existent terms** (from ontologies / vocabularies / shared element sets),
so that heterogeneous schemas become interoperable through an explicit,
curated semantic mapping instead of ad-hoc per-export transformations.

## Business Context
> **As a** data steward
> **I want to** unify some or all present schemas and link their elements to existent terms
> **So that** the same concept is expressed identically across schemas and metadata can be transformed semantically — not just structurally — between sources and sinks

## Git Branch
- **Branch name:** `feat/schema-term-unification`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.
> To be decomposed with the data steward when the feature is pulled into a sprint.

- [ ] <story> — Inspect/compare the schemas present in the system and select the subset to unify
- [ ] <story> — Create and maintain term links between unified schema elements and existent terms
- [ ] <story> — Apply the unified mapping so downstream components (exporters, SE/KB) consume the linked terms
- [ ] [[CF2-011-Pigeon-RDMO-mapping]] — Map the Pigeon/regimo attribute model onto the standard RDMO domain model (decomposed: T01–T03)

## Done Means…
This Feature is complete when all its User Stories (and their Task/Subtask cards) are done, merged on `feat/schema-term-unification`, and the data steward can unify selected schemas and link their elements to existent terms with the result usable by downstream EDO components.

## Notes / Decisions
- Filed under [[CF2]]: “present information in suitable form” is exactly the semantic-transformation core function — source and sink schemas known and independent yet interoperable **via mapping**.
- Builds directly on the per-variant questionary artifacts (`components/socket-rdmo/pigeon-questionary/*/schema/` + `rdmo_mapping.md`), which already document each variant’s schema and its RDMO-domain mapping.
- Relates to (does not replace): [[FEAT-004]] Pigeon→maDMP mapping (a concrete export mapping), [[FEAT-008]] OEP LinkML map, [[FEAT-009]] SE + Knowledge Base (the KB is a consumer of the unified terms).
- *2026-12-02:* [[CF2-011-Pigeon-RDMO-mapping]] added (user-identified gap): the Pigeon/regimo attribute set must be mapped onto the **standard RDMO domain model** so Pigeon metadata flows into maDMP at the model level; CF2-011-T03 makes the exporter/[[FEAT-004]] consume that mapping. Slotted into R3 / [[REL-005]] (this feature's release).
- Term sources to consider: ontologies/vocabularies already in use per variant (e.g. DataCite, Dublin Core, OEMetadata, RADAR elements, Zenodo deposit fields).
