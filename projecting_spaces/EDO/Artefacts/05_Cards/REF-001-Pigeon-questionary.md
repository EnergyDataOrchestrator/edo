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

> **Purpose:** descriptive (non-work) card — the single place that describes the **Pigeon questionary** clearly: what it is, where it lives, its variants, its attribute model, and its role in EDO. Fill-out card: every `<...>` placeholder is yours to complete; the pre-filled skeleton below was collected from the repo and may be corrected freely.

# REF-001 — The Pigeon Questionary

## 1 · What is the Pigeon?

<One-paragraph plain-language definition. Working hypothesis from the repo: the Pigeon is a **questionary variant for the RDMO instance** used at Assay planning — i.e. a set of RDMO catalogs/questions/optionsets that capture project + dataset metadata in the EDO namespace. Correct/expand:>

<...>

## 2 · Provenance & ownership

- **Origin / who built it:** <...>
- **Where it is developed/maintained:** <repo, repo path, or external home>
- **Versions in use:** <...>
- **License / terms:** <...>

## 3 · The four variants (installed since R1 / [[FEAT-001]])

| Variant | Purpose / target repository | Catalog id | Notes |
|---|---|---|---|
| **OEP** | <...> | <...> | extends the domain with `publication/*`, `instrument/*`, `distribution/*`, `column/*` (per `oep/rdmo_mapping.md`) |
| **KIT/RADAR** | <...> | <...> | <...> |
| **Dublin-Core** | <...> | <...> | flat 15-element Simple DC space (per `dublin-core/rdmo_mapping.md`) |
| **Zenodo** | <...> | <...> | <...> |

- **Standard (EDO) catalog:** <describe the non-Pigeon baseline the variants extend/differ from, if applicable>

## 4 · Attribute model

- **Namespace:** `https://kit.edu/terms/domain/...` (Pigeon/regimo attribute set — per [[CF2-011-Pigeon-RDMO-mapping]]) — <confirm or correct the URI>
- **Key attribute subtrees:** <e.g. `project/dataset/...`, `publication/*`, `instrument/*`, `column/*` — list and say in one line what each captures>
- **Optionsets / controlled vocabularies:** <which exist, where they are defined>
- **Relation to the standard RDMO domain model:** the gap that [[CF2-011-Pigeon-RDMO-mapping]] closes — <describe in your words how Pigeon paths differ from `project.*` / `dataset.*` standard paths>

## 5 · Where it lives in this repo

- **Install/update tooling:** `edo-infra install-pigeon-questionary` + `rdmo-questionary` ([[FEAT-001]])
- **Variant definitions:** <paths, e.g. under `components/socket-rdmo/pigeon-questionary/...`>
- **Mapping documents that reference it:** `pigeon-questionary/dublin-core/`, `pigeon-questionary/oep/` (`rdmo_mapping.md`, `dublin_core_mapping.yaml`), and the [[CF2-011-Pigeon-RDMO-mapping]] mapping artefacts
- **RDMO instance:** `infrastructure/Servers/rdmo-app` — <URL/instance you use>

## 6 · Role in EDO

- Captured at **Assay planning**; answers flow: Pigeon questionary → RDMO answers → maDMP-EDO via [[FEAT-004]] (the repeatable mapping procedure), using the canonical schema layer (`schema/ontology/Models/`) and the transformation registry ([[FEAT-015]]).
- Machine-readable carriers downstream: maDMP-EDO ([[CF2-002-maDMP-EDO]]), OEP LinkML map ([[FEAT-008]]).

## 7 · Open questions / to clarify

- <...>
- <...>

## Activity Log / Notes

- *2026-12-04:* Card created as a fill-out skeleton (user request, Sprint 3 day 1) — to be completed by @me before the [[FEAT-004]] planification proceeds.
