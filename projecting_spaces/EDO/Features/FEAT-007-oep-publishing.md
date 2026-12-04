---
id: "FEAT-007 — OEP Publishing"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF4]]"
branch: "feat/oep-publishing"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/4
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-007 — OEP Publishing

Publish (edited) RO Crates / internal-format records to the Open Energy Platform so research data becomes findable, accessible and reusable across the ecosystem.

## Business Context
> **As a** researcher
> **I want to** publish the (edited) RO Crate / internal format to a target platform (OEP)
> **So that** the research data is findable, accessible and reusable via the broader ecosystem

## Git Branch
- **Branch name:** `feat/oep-publishing`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF4-001-OEP-publication]] — Veröffentlichung im Zielrepository (OEP)

## Done Means…
This Feature is complete when the OEP transformation and publishing process runs and a dataset is published and documented on the OEP.

## Notes / Decisions
- Follows feasibility step 11 ([[11_Veroeffentlichung_OEP]]).
- Depends on the OEP LinkML map ([[FEAT-008]]).
