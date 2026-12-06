---
id: "REF-001 — The Pigeon Questionary (description card)"
type: reference            # reference | user-story | feature | task | bug | tool
status: draft              # draft | review | done
epic: "[[CF1]]"
owner: "@me"
created: 2026-12-04
tags:
- reference
- pigeon
- rdmo
---

> **Purpose:** Descriptive (non-work) card — the single place that describes the **Pigeon questionary** clearly: what it is, where it lives, its variants, its attribute model, and its role in EDO.

# REF-001 — The Pigeon Questionary

## 1 · What is Pigeon?

Pigeon is a **questionary variant for the RDMO instance** used during assay planning—a set of RDMO catalogues, questions, and option sets that capture project and dataset metadata in the EDO namespace.

It asks targeted questions to gather sufficient metadata for a rich publication, and supports persistent identifiers where applicable.

## 2 · Provenance & Ownership

- **Origin / author:** Created by the data steward, starting from the schema of the target publication platform.
- **Repository:** `EnergyDataOrchestrator/regimo-ontology` on GitHub.
- **Versions in use:** All active versions.
- **Licence / terms:** CC-BY.

## 3 · The Four Variants (Installed since R1 / [[FEAT-001]])

| Variant | Purpose / Target Repository | Catalog ID | Notes |
|---|---|---|---|
| **OEP** | Prepare a publication on the Open Energy Platform | `Pigeon` | Extends the domain with `publication/*`, `instrument/*`, `distribution/*`, and `column/*` (per `oep/rdmo_mapping.md`). |
| **Dublin-Core** | Basic identification | `Pigeon` | Flat 15-element Simple Dublin Core space (per `dublin-core/rdmo_mapping.md`). |
| **KIT/RADAR** | KITopen | `Pigeon` | Triggers and follows a publication workflow. |
| **Zenodo** | Zenodo-like repositories | `Pigeon` | Handles DOI registration/updates dynamically. |

## 4 · Attribute Model

- **Namespace:** `https://kit.edu/terms/domain/...` (Pigeon/regimo attribute set — per [[CF2-011-Pigeon-RDMO-mapping]]).
- **Key attribute subtrees:** `project/dataset/...`, `publication/*`, `instrument/*`, `column/*`.
- **Option sets / controlled vocabularies:** Open Energy Ontology (OEO).
- **Relation to the standard RDMO domain model:** Bridges the domain gap addressed by [[CF2-011-Pigeon-RDMO-mapping]].

## 5 · Where It Lives in the Repository

- **Install / update tooling:** `edo-infra install-pigeon-questionary` and `rdmo-steward` ([[FEAT-001]]).
- **Variant definitions:** `<paths, e.g. under components/socket-rdmo/pigeon-questionary/...>`
- **Mapping documents referencing it:** `pigeon-questionary/dublin-core/`, `pigeon-questionary/oep/` (`rdmo_mapping.md`, `dublin_core_mapping.yaml`), and the [[CF2-011-Pigeon-RDMO-mapping]] mapping artefacts.
- **RDMO instance:** `infrastructure/Servers/rdmo-app` — `<URL/instance you use>`

## 6 · Role in EDO

- Captured during **assay planning**; answers flow: Pigeon questionary → RDMO answers → maDMP-EDO via [[FEAT-004]] (the repeatable mapping procedure), using the canonical schema layer (`schema/source_models/`, `schema/rdmo_model/`, `schema/target_models/`) and the transformation registry ([[FEAT-015]]).
- Downstream machine-readable carriers: maDMP-EDO ([[CF2-002-maDMP-EDO]]) and OEP LinkML map ([[FEAT-008]]).

## 7 · Open Questions / To Clarify

- How to make Pigeon more flexible.
- What capabilities or behaviours should be specific to Pigeon.

## Activity Log / Notes

- *2026-12-04:* Card created as a fill-out skeleton (user request, Sprint 3 day 1) — to be completed by `@me` before [[FEAT-004]] planning proceeds.
