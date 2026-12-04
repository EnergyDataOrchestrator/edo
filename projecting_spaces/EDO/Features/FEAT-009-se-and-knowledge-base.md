---
id: "FEAT-009 — Suggestion Engine and Knowledge Base"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF3]]"
branch: "feat/se-and-knowledge-base"
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/3
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-009 — Suggestion Engine and Knowledge Base

Context-aware metadata suggestions, powered by an internal knowledge base, that guide researchers while editing metadata — so they can accept, modify or reject recommendations instead of filling every field from scratch.

## Business Context
> **As a** researcher / curator / editor
> **I want to** receive context-aware suggestions grounded in an internal knowledge base while editing metadata
> **So that** I fill metadata faster and more consistently (completeness improves, errors drop), while keeping final control over every value

## Git Branch
- **Branch name:** `feat/se-and-knowledge-base`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF3-003-iKG-semantic-layer]] — Internal Knowledge Base (iKG) semantic layer
- [ ] [[CF3-004-suggestion-engine]] — Suggestion Engine: context-aware recommendations + UI interactions

## Done Means…
This Feature is complete when editors see context-aware, knowledge-grounded suggestions in the metadata UI that they can accept / modify / reject, backed by a queryable internal knowledge base that yields complete, validated metadata before export.

## Notes / Decisions
- Filed under [[CF3]] (Easy Metadata Editing); the Knowledge Base grounds the [[CF2]] iKG work ([[CF2]] describes the RO-Crate-based [[iKG]] as the semantic foundation).
- Suggestion workflows mirror the FeadO-derived items in [[CF3]] Phase 2: Options List Generation, Dynamic Context Augmentation, Validation Engine / Completeness, Cross-Reference Validation (ORCiD / PIDINST / ROR).
- Split into two Stories: **CF3-003** builds the Knowledge Base layer; **CF3-004** builds the Suggestion Engine consuming it.
