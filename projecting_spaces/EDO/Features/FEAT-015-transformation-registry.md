---
id: "FEAT-015 — Declarative transformation registry (linkml-map-first)"
type: feature
status: active
epic: "[[CF2]]"
branch: "feat/transformation-registry"   # socket-rdmo branch; docs land on parent main
owner: "@me"
created: 2026-12-02
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-015 — Declarative transformation registry (linkml-map-first)

Every EDO transformation is fully described by a **linkml-map** TransformationSpecification living in the canonical `schema/transformations/` tree; the system recognises the specs by convention and exposes them in all TUIs — a new transformation is "installed" by dropping a folder, without code changes.

## Business Context
> **As a** data steward / EDO tool user
> **I want to** find every transformation in one discoverable tree and see it in the TUIs
> **So that** mapping logic is agnostic of the executing scripts, reviewable, and reusable across engines

## Git Branch
- **Branch name:** `feat/transformation-registry` (in `components/socket-rdmo`)
- **Base:** `main`
- Docs/cards/board land on parent `main` directly (docs-only rule).

## User Stories
- [ ] [[CF2-012-transformation-registry]] — Transformation registry: discovery + TUI exposure
- [ ] [[CF2-013-mapping-TUI]] — Mapping TUI: generate, edit and run transformations (renderer vs linkml-map)

## Done Means…
All stories done; the canonical tree documented; registry + `transforms` CLI + TUI view merged; at least one real spec migrated into the tree (T01-S03).

## Notes / Decisions
- **Location decision (2026-12-02):** canonical tree at parent-repo root `transformations/`, sibling of `core/` and `schema/` — transformations span socket-rdmo *and* infrastructure.
- **Location revision (2026-12-03):** per user decision the canonical tree moved **under `schema/`** (`schema/transformations/`) — transformations are schema artefacts (linkml-map specs between schemas), so they belong next to the schemas they relate.
- Registry module is stdlib + PyYAML only (no linkml dependency at discovery time); broken specs surface as loud errors, never silently dropped (doi_plan precedent).
- The provenance specs in `projecting_spaces/.../scripts/trafos/` stay put until T01-S03 migrates them (fuseki-proto references must be updated in the same move).
- T03 migrates the maDMP-export mapping intelligence to linkml-map section by section, starting with the cost section (baseline: the CF1-008-T01-S01 audit, 20 cost leaves).
- *2026-12-04:* Registry hardening shipped in the `v0.4.2` patch cut: discovery is anchored at the monorepo root (CWD-independent), `answers__to__madmp` targets the canonical `schema/ontology/Models/madmp-edo.yaml`.
