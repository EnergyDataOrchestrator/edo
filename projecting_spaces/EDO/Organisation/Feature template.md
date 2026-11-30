---
id: "FEAT-<nnn> — <Short Feature Title>"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[<CFn>]]"
branch: "feat/<short-dashed-slug>"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: YYYY-MM-DD
tags:
  - feature
  - cf/<n>
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-<nnn> — <Short Feature Title>

One or two sentences describing the **shippable capability** this Feature delivers, and why it matters.

## Business Context
> **As a** <role>
> **I want to** <capability>
> **So that** <benefit>

## Git Branch
- **Branch name:** `feat/<short-dashed-slug>`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[<CFn-00<x>]] — <short title>
- [ ] [[<CFn-00<y>]] — <short title>

## Done Means…
This Feature is complete when all its User Stories (and their Task/Subtask cards) are done, merged, and the capability is usable.

## Notes / Decisions
- <cross-story integration notes, branch strategy notes>
