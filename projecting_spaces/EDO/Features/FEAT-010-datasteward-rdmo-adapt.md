---
id: "FEAT-010 — Support the Datasteward Adapting RDMO"
type: feature
status: done              # backlog | active | on-hold | done
epic: "[[CF1]]"
branch: "feat/rdmo-questionary-tui"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/1
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-010 — Support the Datasteward Adapting RDMO

A reusable **Python module with a Textual terminal UI** that lets the datasteward inspect, add and remove the EDO questionaries (OEP-suitable, KIT-suitable, Dublin-Core-suitable) on a running RDMO instance, so questionary management no longer depends on ad-hoc `manage.py shell` scripts.

## Business Context
> **As a** datasteward / administrator
> **I want to** add, remove and preview the OEP / KIT / Dublin-Core questionaries on a running RDMO via an interactive terminal tool
> **So that** I can adapt the RDMO catalog reproducibly and safely instead of hand-running `import_pigeon.py` / `verify_pigeon.py` / `delete_kit.py`

## Git Branch
- **Branch name:** `feat/rdmo-questionary-tui`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [x] [[CF1-014-datasteward-TUI]] — Python module + Textual TUI to manage RDMO questionaries

## Done Means…
This Feature is complete when the [[CF1-014-datasteward-TUI]] story (and its Task/Subtask cards) are done, merged on `feat/rdmo-questionary-tui`, and a datasteward can launch a Textual TUI that lists the three questionaries, previews one before adding it, and add/removes them to/from a running RDMO — all covered by tests.

## Notes / Decisions
- Replaces the manual `components/socket-rdmo/pigeon-questionary/scripts/*.py` workflow with a packaged, testable module.
- The import order (attributes → options → sections → catalog) is a hard dependency (already encoded in `import_pigeon.py`); keep it intact in the module.
- The three variants (OEP / KIT publication / Dublin-Core) are assembled from the same underlying XML sources; only the sections/catalog wiring and (for Dublin-Core) the schema grounding differ.
- Filed under [[CF1]] per project convention for these source/questionary tasks.

## Activity Log / Notes (Feature)
- *2026-11-30:* Card created during decomposition; branch `feat/rdmo-questionary-tui` opened from `main` (CF2-T03 merged via PR #2) and FEAT-010 added to the [[Sprint 1 Planning]] — status set to `active`.
- *2026-11-30:* First code landed on the branch (committed + pushed in `components/socket-rdmo`): src-layout `rdmo-questionary-tui` package with Textual TUI, RDMO bridge + ORM payloads, source-XML preview, CLI, and unit tests. Story [[CF1-014-datasteward-TUI]] moved to `in-progress`.
- *2026-11-30:* **Done** — merged to `main` via PR #3 (squash, `c097c36`). All [[CF1-014-datasteward-TUI]] tasks/subtasks done; 30 unit tests green; live add → list → preview → remove round-trip verified on `infrastructure/Servers/rdmo-app`. Decision recorded: `edo-infra install-pigeon-questionary` ([[CF2-0011-T04]]) will delegate to this package.
