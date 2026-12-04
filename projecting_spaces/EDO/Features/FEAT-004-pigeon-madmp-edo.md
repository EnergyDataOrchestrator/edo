---
id: "FEAT-004 — Pigeon answers → maDMP statements (madmp-edo)"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF3]]"
branch: "feat/pigeon-madmp-edo"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/3
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-004 — Pigeon answers → maDMP statements (`madmp-edo`)

Define and implement a repeatable procedure that maps a Pigeon questionary's answers into the **maDMP statement collection** — the canonical DMP knowledge form `madmp-edo` (`schema/ontology/Models/madmp-edo.yaml`) — so project data captured in RDMO flows cleanly toward machine-actionable outputs.

## Business Context
> **As a** EDO maintainer / researcher
> **I want to** map the Pigeon questionary answers into the maDMP statement collection (`madmp-edo`)
> **So that** project descriptions produced at Assay planning are transformed consistently into a transportable DMP knowledge form — *not* the internal representation: per the Context Map, a DMP is a collection of statements, and the internal interlingua is **regimo** (downstream `dmp__to__regimo`, out of scope here)

## Git Branch
- **Branch name:** `feat/pigeon-madmp-edo`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF3-001-mapping-procedure]] — Create and implement a Mapping procedure from Pigeon questionary into maDMP statements (`madmp-edo`)

## Done Means…
This Feature is complete when the Pigeon answers → `madmp-edo` statements mapping procedure is defined, implemented, and verified on example project data (engine-equality PASS via the `verify_*.py` harness convention, parity recorded in a round-trip crate).

## Notes / Decisions
- Depends on the Pigeon questionary ([[FEAT-001]]) being installed and selectable.
- Reuses the internal-data-model work captured under [[CF2-002-maDMP-EDO]] where applicable.
- *2026-12-04:* Terminology aligned with the DDD refactoring — target is the **maDMP statement collection `madmp-edo`** (canonical model `schema/ontology/Models/madmp-edo.yaml`), not the retired "maDMP-lightmodel" and not the internal representation. The natural continuation towards the interlingua is the existing `dmp__to__regimo` transformation (separate work, not in this Feature's scope). Branch renamed `feat/pigeon-madmp-mapping` → `feat/pigeon-madmp-edo` (branch did not exist yet).
