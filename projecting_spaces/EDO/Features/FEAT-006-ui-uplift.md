---
id: "FEAT-006 — UI Uplift"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF3]]"
branch: "feat/ui-uplift"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/3
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-006 — UI Uplift

Modernise the CCA (data-editing) workbench: safe concurrent editing, role-based access control, and seed/highlight linking — so metadata editing in the UI is robust, permitted and well-connected.

## Business Context
> **As a** steward / curator / editor
> **I want to** a reliable, role-aware CCA editing workbench in the UI
> **So that** edits are saved safely under concurrency, access is controlled by role, and seeds/NovaCrate highlights are linked to the right cells

## Git Branch
- **Branch name:** `feat/ui-uplift`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[UPL-001-optimistic-concurrency]] — Optimistische Nebenläufigkeitskontrolle (Revision Tokens, If-Match/409, SSE-Invalidation)
- [ ] [[UPL-002-RBAC]] — RBAC: Rollen guest/fellow/steward/admin über alle Domains
- [ ] [[UPL-003-CCA-workbench]] — CCA-Workbench: Datenseeds + NovaCrate-Highlight-Verknüpfung
- [ ] [[UPL-004-CCA-cell-level]] — CCA Spalten- & Zell-Ebene: Seeds, Eigentum & Review-Workflow

## Done Means…
This Feature is complete when the CCA workbench offers optimistic concurrency control, role-based access, and seed/highlight linking across column and cell levels.

## Notes / Decisions
- Filed under [[CF3]] (Easy Metadata Editing); focuses on the `socket-ux` / `vue-frontend` UI.
- UPL-001 touches the databus/SSE layer; UPL-002 introduces RBAC across domains.
