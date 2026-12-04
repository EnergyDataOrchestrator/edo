---
id: "FEAT-017 — Catalog-Agnostic Declarative maDMP Mapping"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF2]]"
branch: "feat/madmp-mapping-specs"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-12-02
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-017 — Catalog-Agnostic Declarative maDMP Mapping

Adapting the maDMP export to any RDMO catalog — the EDO standard catalog, KIT/RADAR, OEP, Zenodo, Dublin-Core — is **pure declarative spec-editing, verified by traceability, with zero Python changes**.

## Business Context
> **As a** data steward
> **I want to** adapt the maDMP export to a new (or changed) catalog by editing one declarative mapping spec
> **So that** the maDMP documents stay valid and semantically complete as catalogs evolve, without touching exporter code

The capability already exists in embryonic form: `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml` (372 lines) is the **declarative brain of the maDMP exporter** — implementing the EDO principle *"intelligence in YAML, generic driver"*. `renderer.py` is a generic engine that knows a small leaf-spec grammar; everything domain-specific (attribute paths, option translations, templates, defaults) is data in the spec. It answers one question: **"How do I build a valid maDMP 1.2 document out of RDMO answers?"**

## The leaf-spec grammar (as implemented)

| Spec kind | Meaning | Example |
|---|---|---|
| `{attribute, extract}` | read an RDMO answer; `extract` = `text` \| `list` \| `bool` \| `timestamp` \| `value` \| `items_list` \| `value_list` | `project/dataset/quality_assurance → items_list` |
| `{attribute, options, default}` | translate an RDMO option URI into a maDMP controlled-vocabulary term | `dataset_sharing_options/69 → open` |
| `{project_field}` | read a field of the Project model itself | `project_field: title` |
| `{template}` | render a template string | `title: "maDMP for {project.title}"` |
| `{generated}` / `{fixed}` | mint or fix a value | `dmp_id = uuid5("rdmo:project:<pk>")`, `funding_status: granted` |
| person specs | `base_attribute` (+ suffix overrides; **list = fallback candidates**) | contact: `[project/data_management, project/coordination]` |

## What it maps today

- **`options:`** — RDMO option URI-paths → maDMP CVs (data access `open/shared/closed`, currencies, PID systems, funder-id types)
- **`dmp:`** — title/created/modified, contact, contributor (person specs + role templates), cost (all 20 `project/costs/**` leaves — [[CF1-008-maDMP-cost-mapping]]), minted `dmp_id`, funding, language, project (start/end/title/description)
- **`dataset:`** — one maDMP dataset per element of the `project/dataset/id` set: description, quality assurance, dataset_id fallback, format, distribution (access URL, license, data access CV), security/privacy

## Scope of this Feature

1. **Per-catalog mapping specs** — split the single bundled spec into one spec per catalog variant (standard, oep, kit, zenodo, dc), selected by the project's catalog — mirroring the per-variant mapping-file pattern of [[FEAT-013]] (`doi_plan.py` loads per-variant mapping files).
2. **Spec coverage closure** — land the [[FEAT-016]] decisions here: every "map it" verdict = a new/extended spec entry; every "keep internal" verdict = a note in `docs/catalog-gaps.md`.
3. **Traceability-verified adaptation** — every spec change is proven by the traceability matrix (`traceability.py`): trace rows OK, structural checks pass, fresh UI export IDENTICAL.
4. **linkml-map migration path** — the grammar re-expresses as declarative linkml-map rules under [[FEAT-015]] (CF2-012-T03 migrates the maDMP-export mapping, cost section first), so mappings become engine-agnostic and reusable beyond the exporter.

## Constraints & Provenance

- The bundled spec is the **single source of truth** (vault seed `07_Fragments/scripts/dmp/03_P03_S03_madmp-export.mapping.yaml` deleted 2026-12-03 after promotion).
- Provenance-stamped: the spec header cites card [[CF1-004-RDMO-DMP-creation]] and the verified catalog state; section comments carry the gap-register item numbers (#6, #13…) that motivated its shape.
- Change rule: **catalog change → spec change only.** If KIT/OEP/Zenodo answers land on different attribute paths, extend or adjust the spec — no Python.

## Release

Candidate for **R3 `v0.5.0` — Wed 2026-12-16** (semantic layer; alongside [[FEAT-004]], [[FEAT-012]], [[FEAT-016]]) — scope to be confirmed at Sprint 3 planning.

## Work Items

| Story | Tasks |
|---|---|
| *(to be derived at slotting)* | per-catalog spec split, spec-coverage closure, traceability gate, linkml-map migration slice |
