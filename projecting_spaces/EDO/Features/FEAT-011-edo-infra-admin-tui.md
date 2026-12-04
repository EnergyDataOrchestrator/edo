---
id: "FEAT-011 — edo-infra Textual Admin TUI"
type: feature
status: done             # backlog | active | on-hold | done
epic: "[[CF2]]"
branch: "feat/edo-infra-admin-tui"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-11-30
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-011 — edo-infra Textual Admin TUI

A **Textual terminal UI inside the `edo-infra` package** (`infrastructure/edo_infra/`, src-layout since the 2026-11-30 restructure) that lets the administrator run the local-instance administration commands interactively instead of memorizing CLI invocations — questionaries, projects, plugins, instance setup.

## Business Context
> **As an** administrator / datasteward
> **I want to** drive the `edo-infra` administration commands from an interactive Textual TUI
> **So that** local RDMO instance administration (install/update/remove questionaries, reset projects, install plugins, rebuild the instance) is discoverable, guided and safe instead of CLI-recall-based

## Git Branch
- **Branch name:** `feat/edo-infra-admin-tui`
- **Base:** `main`
- When committed/merged, delete or archive the branch per the workflow guide.

## Scope (initial, to be decomposed into Stories/Tasks)
- Main view: command palette / menu over the existing click commands
  (`install-pigeon-questionary`, `install-questionary`, `install-exporter`,
  `create-project-from-doi`, `create-project-from-datapackage`, `add-dataset`,
  `reset-projects`, `setup-instance`) with `--rdmo-app` defaulting to
  `infrastructure/Servers/rdmo-app`.
- Questionary management view reusing the FEAT-010 pattern
  (`rdmo_questionary_tui`): list variants + install state, add/remove, preview.
- Destructive actions (`reset-projects`) behind a confirm screen.
- Live output pane streaming the child-process output (two-env pattern).

## Notes / Decisions
- `edo-infra` package stays **click-only** in its declared dependencies for
  standalone installs; `textual` (and `rdmo-questionary-tui`) are wired as
  **extras / lazy imports** (same pattern as `install_pigeon_questionary`).
- Follow the architectural patterns of
  `components/socket-rdmo/rdmo-questionary-tui` (screens, dry-run, injected
  connections for testability) — do not duplicate its ORM payloads.
- Filed under [[CF2]] (the automation workflow [[CF2-0011-questionary-workflow]] lives here); it
  naturally also serves [[CF1]] questionary tasks.
- Out of scope for **Sprint 1** (2026-11-30 → 12-04) — planned for a later
  sprint.

## Done Means…
An administrator can launch the TUI from the edo root env (`uv run edo-infra tui`
or similar), inspect the instance state, run the administration commands
interactively with confirmation gates for destructive ones, and the whole thing
is unit-tested without a live RDMO (injected connections).

## Activity Log / Notes (Feature)
- *2026-11-30:* Card created after the `infrastructure/scripts` →
  `infrastructure/edo_infra` restructure (PR regimo-infrastructure#1, PR edo#4)
  which made `edo_infra` a src-layout package ready to host the TUI.
- *2026-12-06:* **DONE** (board hygiene) — full scope delivered by [[CF2-010-admin-TUI]]
  T01–T04 (12/12 task cards done): questionary management, projects (DOI drop-in,
  datapackage, add-dataset), instance actions with confirm gates, streaming output
  pane; infrastructure commits `cb8c7c7`…`a38ba48`, 42 tests green.
