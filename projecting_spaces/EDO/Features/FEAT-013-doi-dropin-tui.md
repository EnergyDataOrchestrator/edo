---
id: "FEAT-013 — DOI Drop-in: Add an RDMO Project from a DOI via the Questionary TUI"
type: feature
status: done               # backlog | active | on-hold | done
epic: "[[CF1]]"
branch: "feat/doi-dropin-tui"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/1
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-013 — DOI Drop-in: Add an RDMO Project from a DOI via the Questionary TUI

Extend the `rdmo-questionary-tui` package ([[FEAT-010]]) with a **project-from-DOI drop-in**: the user picks one of the currently installed catalogs (OEP / KIT / Dublin-Core / Zenodo variants), supplies a DOI, and the tool **evaluates whether the drop-in is feasible** (how much of the DataCite metadata can be mapped onto the selected catalog's attributes / questions / options) before actually creating the project in that catalog.

## Business Context
> **As a** researcher or datasteward
> **I want to** add a project to RDMO from just a DOI, choosing the catalog it should live in, with the system telling me first whether that drop-in is feasible
> **So that** republishing an already-described dataset ([[CF2-001-Pigeon-questionary]] Scenario 2) works for *every* questionary we ship, not only the RDMO standard questionary

## Git Branch
- **Branch name:** `feat/doi-dropin-tui`
- **Base:** `main` (in `components/socket-rdmo`, submodule; parent gets a pointer bump)
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF1-015-DOI-drop-in]] — DOI drop-in with catalog selection and feasibility check in the questionary TUI

## Done Means…
This Feature is complete when the [[CF1-015-DOI-drop-in]] story (and its Task/Subtask cards) are done, merged on `feat/doi-dropin-tui`, and a user can select one of the installed catalogs in the TUI/CLI, supply a DOI, receive a feasibility report (mapped / unmapped values per catalog), and — if feasible — the project is created in that catalog with the DOI-derived values and exported as RDMO XML. Covered by unit tests and a live round-trip on `infrastructure/Servers/rdmo-app`.

## Notes / Decisions
- Builds on the proven DOI flow of `edo-infra create-project-from-doi` (`infrastructure/edo_infra/src/edo_infra/doi_project.py`): DataCite fetch → value plan → attribute/question/option resolution → project + values → XML export. That flow currently hard-targets the RDMO standard questionary and resolves against "first catalog" by default — the drop-in makes the **catalog an explicit, user-selected choice** and the resolution an explicit **feasibility verdict**.
- Feasibility = per-entry resolution against the selected catalog (attribute exists, question exists in *that* catalog, option resolvable) summarised as a coverage report; verdict thresholds to be defined in [[CF1-015-T02]] (e.g. all mandatory questions covered, option misses listed). "Not feasible" must produce an actionable report, not just a failure.
- The TUI talks to RDMO via the existing bridge (`rdmo_bridge.py` → `orm_ops.py` payloads in the instance env); the DOI fetch needs network access in the instance child or an offline `--doi-json` path (already proven by `doi_project.py`).
- No fabricated answers (CF1-013 convention): values the DOI metadata doesn't carry stay open.
- Filed under [[CF1]] — external information source (DataCite) made available to RDMO via the datasteward tooling.

## Activity Log / Notes (Feature)
- *2026-11-30:* Feature requested by the user ("add a project from a DOI to the rdmo via the TUI, user selects one of the present catalogs, system evaluates feasibility, then drops in"). Card created; decomposed into story [[CF1-015-DOI-drop-in]] + tasks T01–T04. Status: backlog (candidate for the post-R1 sprint / R2 train).
- *2026-11-30:* Slotted into the release train: **R2 / [[REL-004]]** (`v0.4.0`, Wed 2026-12-09) per user decision. Status → active; branch `feat/doi-dropin-tui` opened in `components/socket-rdmo`; work starts on [[CF1-015-T01]].
- *2026-11-30:* **T01 + T02 done** — `doi_plan.py` (DataCite fetch/extract, intent-based value plan, fixture) and the feasibility evaluation (`orm_ops.feasibility_script` + `feasibility.py`: coverage report, verdict rules with documented deviations, `render()`); live smoke on `infrastructure/Servers/rdmo-app`: all four catalogs read-only FEASIBLE (oep 9 / kit 10 / zenodo 12 / dublin-core 2 writable values, open items listed). Suite 89 passed.
- *2026-11-30:* **T05 added + done (user decision)** — the DOI→catalog serialisation is now **declarative and catalog-agnostic**: each variant folder carries its own `doi_mapping.yaml` (documented format in `pigeon-questionary/README.md`), loaded by `doi_plan.load_doi_mapping`; the hardcoded `VARIANT_MAPPINGS` tables are gone. Adding a catalog's DOI capability = adding one mapping file, no Python change.
- *2026-12-02:* **Done.** T03/T04 finished, PR #3 squash-merged (`a1960d2`); shipped in parent `v0.3.0` ([[REL-003]]) — a release ahead of its planned R2 slot.
