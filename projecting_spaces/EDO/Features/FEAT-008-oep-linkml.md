---
id: "FEAT-008 — OEP LinkML Map"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF4]]"
branch: "feat/oep-linkml"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/4
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-008 — OEP LinkML Map

Define the LinkML Map that transforms the internal format into the target repository's (OEP) format, so the OEP publishing transformation is automated and validated.

## Business Context
> **As a** system architect
> **I want to** define the LinkML Map for transforming the internal format into the OEP format
> **So that** the OEP publishing transformation is automated and validated

## Git Branch
- **Branch name:** `feat/oep-linkml`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF4-002-OEP-LinkML-Map]] — LinkML Map für OEP-Transformation

## Done Means…
This Feature is complete when the OEP transformation mapping is written and validated: internal-format instances transform correctly into the OEP format and pass validation.

## Notes / Decisions
- Follows feasibility sub-step 11b ([[11_Veroeffentlichung_OEP]]).
- Input to [[FEAT-007]] (OEP Publishing).
