---
id: "FEAT-003 — Complete the maDMP Export"
type: feature
status: done              # backlog | active | on-hold | done
epic: "[[CF1]]"
branch: "feat/madmp-export-complete"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/1
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-003 — Complete the maDMP Export

Close the remaining gaps in the maDMP export so the walkthrough's Groups 5 and 6 are fully mapped and validated, yielding a semantically complete machine-actionable DMP.

## Business Context
> **As a** researcher
> **I want to** a complete, semantically accurate maDMP export from RDMO
> **So that** the exported DMP carries the full `cost` block (Group 5) and every answered question is either mapped or explicitly documented as EDO-internal (Group 6)

## Git Branch
- **Branch name:** `feat/madmp-export-complete`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [x] [[CF1-008-maDMP-cost-mapping]] — maDMP Kostenabbildung (Group 5) — T02/T03 done; T01 audit in Review
- [[CF1-009-maDMP-remaining-mapping]] — maDMP Restabbildung (Group 6) — **moved to [[FEAT-016]]** (R3 scope), 2026-12-02

## Done Means…
This Feature is complete when both walkthrough groups are closed: the `cost` block exports correctly and no answered-but-unmapped value remains without a documented decision, all verified via the validator.

## Notes / Decisions
- Builds on the maDMP-exporter plugin and the declarative mapping spec `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml`.
- Validation gate: fresh UI export must be IDENTICAL and show all trace rows OK.
