---
id: "FEAT-004 — Pigeon to maDMP Mapping"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF3]]"
branch: "feat/pigeon-madmp-mapping"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/3
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-004 — Pigeon to maDMP Mapping

Define and implement a repeatable procedure that maps a Pigeon questionary's answers into the maDMP-lightmodel, so project data captured in RDMO flows cleanly toward machine-actionable outputs.

## Business Context
> **As a** EDO maintainer / researcher
> **I want to** map the Pigeon questionary answers into the [[maDMP-lightmodel]]
> **So that** project descriptions produced at Assay planning are transformed consistently into the internal data model

## Git Branch
- **Branch name:** `feat/pigeon-madmp-mapping`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF3-001-mapping-procedure]] — Create and implement a Mapping procedure from Pigeon questionary into maDMP-lightmodel

## Done Means…
This Feature is complete when the Pigeon → maDMP-lightmodel mapping procedure is defined, implemented, and verified on example project data.

## Notes / Decisions
- Depends on the Pigeon questionary ([[FEAT-001]]) being installed and selectable.
- Reuses the internal-data-model work captured under [[CF2-002-maDMP-EDO]] where applicable.
