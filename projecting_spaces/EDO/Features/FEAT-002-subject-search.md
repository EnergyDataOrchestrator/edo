---
id: "FEAT-002 — Subject Search"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF1]]"
branch: "feat/subject-search"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/1
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-002 — Subject Search

Enable users to search the EDO data landscape by subject and get an elastic set of candidate datasets to reuse or enrich.

## Business Context
> **As a** member of the public / researcher
> **I want to** find and understand a dataset related to a particular subject
> **So that** I can make an informed decision on that subject and reuse relevant data

## Git Branch
- **Branch name:** `feat/subject-search`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF1-002-Search-subject]] — Implement the Search subject function

## Done Means…
This Feature is complete when its User Story (and its Task/Subtask cards) are done, merged, and the subject-search capability is usable.

## Notes / Decisions
- Built on top of the Databus ([[CF1-001-Databus-broker]], [[CF1-012-Databus-bridge]]) as the ontology-aware source for discoverable metadata.
