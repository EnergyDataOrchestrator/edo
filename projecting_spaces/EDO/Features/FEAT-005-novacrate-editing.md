---
id: "FEAT-005 — NovaCrate RO-Crate Editing"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF3]]"
branch: "feat/novacrate-editing"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/3
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-005 — NovaCrate RO-Crate Editing

Let curators load, inspect, enrich and correct an RO Crate in NovaCrate, with a documented return path for the rounds-trip back to the internal format / RDMO.

## Business Context
> **As a** curator / researcher
> **I want to** load an RO Crate into NovaCrate and edit it
> **So that** I can review, enrich and correct metadata while maintaining human oversight

## Git Branch
- **Branch name:** `feat/novacrate-editing`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF3-002-NovaCrate]] — NovaCrate: RO Crate laden, bearbeiten und Rücktransformation

## Done Means…
This Feature is complete when an RO Crate can be imported and edited in NovaCrate and the round-trip back to the internal format / RDMO is documented and analysed.

## Notes / Decisions
- Follows feasibility step 10 ([[10_NovaCrate]]).
- Open questions: import format, editable scope, export/changes flow, versioning.
