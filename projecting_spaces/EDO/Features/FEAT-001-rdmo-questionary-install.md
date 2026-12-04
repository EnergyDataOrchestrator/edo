---
id: "FEAT-001 — RDMO Questionary Install & Pigeon Catalog Toolchain"
type: feature
status: done               # backlog | active | on-hold | done
epic: "[[CF2]]"
branch: "feat/rdmo-questionary-install"
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-001 — RDMO Questionary Install & Pigeon Catalog Toolchain

One or two sentences describing the **shippable capability** this Feature delivers, and why it matters.

A repeatable, versioned way to **install and update the RDMO standard questionary (rdmo-catalog)** into the local RDMO instance and to load **Pigeon/OEP project questionnaires**, so a researcher can answer the questions needed by the [[maDMP-lightmodel]] and (later) an OEP-compliant dataset description.

## Business Context
> **As a** administrator / researcher
> **I want to** install and update the RDMO question catalog and load project questionnaires via a single command
> **So that** the standard questions are always available when creating a project, and real project data can be imported (e.g. a DOI-derived project XML) without manual `manage.py import` bookkeeping

## Git Branch
- **Branch name:** `feat/rdmo-questionary-install`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF2-001-Pigeon-questionary]] — Create a questionary for RDMO (Pigeon questionary)
- [ ] [[CF2-0011-questionary-workflow]] — Manage a workflow to add/update Questionaries in RDMO

## Current State (honest evaluation)

The Pigeon questionary for RDMO lives under
`components/socket-rdmo/pigeon-questionary/` and is **partially real, partially manual**:

- **Catalog ingredients exist** as `pigeon_attributes.xml`, `pigeon_options.xml`,
  `pigeon_sections.xml`, `pigeon_catalog.xml` plus a Dublin-Core XSD
  (`simpledc20021212.xsd`). These are the *source files* for the questionary.
- **Scripts exist** under `components/socket-rdmo/pigeon-questionary/scripts/`:
  `import_pigeon.py` (imports the four XMLs in order via `call_command('import', …)`),
  `verify_pigeon.py` (queries attributes/options/sections/catalog), plus
  `delete_kit.py` and `display.py`.
- **The add/update workflow is NOT yet automated into `edo-infra`.** It is still a
  manual docker/host procedure (see `workflow_add_update.md` and
  `Artefacts/03_Methods/Add and Update Questionaries in RDMO.md`): import via
  `manage.py import`, verify via SQL/`manage.py shell`, delete via `delete_kit.py`.
- **Acceptance criteria are unmet**: `CF2-001` Scenario 1 (user can select the Pigeon
  questionary at Assay planning) and Scenario 2 (Dataset description via DOI) are
  both unchecked.

> ⚠️ Note: `edo-infra install-questionary` (in `infrastructure/edo_infra/src/
edo_infra/install_questionary.py`) installs the **standard rdmo-catalog**, which is a
> separate concern from the **Pigeon** questionary tracked here. Do not conflate them.

> *2026-11-30 update:* the artifacts are restructured into **per-variant folders**
> (`oep/`, `kit/`, `dublin-core/`, each with `schema/`, `xml/`, `rdmo_mapping.md`) and
> user-facing labels no longer say “Pigeon” (internal codename only, kept in URIs).
> Install/update runs through `rdmo-questionary-tui` / `edo-infra
> install-pigeon-questionary`; see [[CF2-001-T06]].

## Done Means…
This Feature is complete when:
- The Pigeon questionary (attributes/options/sections/catalog) can be installed and
  updated reproducibly — ideally driven by a single `edo-infra` command wired to the
  scripts in `components/socket-rdmo/pigeon-questionary/`.
- A user can actually **select the Pigeon questionary** when describing an Assay
  (CF2-001 Scenario 1) and describe a Dataset by DOI (CF2-001 Scenario 2).
- The related User Story cards [[CF2-001-Pigeon-questionary]] and [[CF2-0011-questionary-workflow]] (and their Task/Subtask cards)
  are done and merged on this branch.

## Notes / Decisions
- The import order (attributes → options → sections → catalog) is a hard dependency;
  keep it intact (`import_pigeon.py` already encodes it).
- The historical workflow is manual docker/host; automating it into `edo-infra` is
  open work, not yet done.
- Reference method description: `Artefacts/03_Methods/Add and Update Questionaries
  in RDMO.md` and `components/socket-rdmo/pigeon-questionary/workflow_add_update.md`.
- *Update 2026-12-02:* done — merged via squash PRs and **shipped in parent `v0.3.0`** ([[REL-003]]); the "open work" automation above landed as `edo-infra install-pigeon-questionary` (infrastructure v0.3.0) delegating to `rdmo-questionary-tui`.
