---
id: "CF2-010 — edo-infra Textual Admin TUI"
type: user-story
priority: high            # high | medium | low
assignee: "@me"
status: done
feature: "[[FEAT-011]]"
epic: "[[CF2]]"
created: 2026-12-02
due: 08.12.2026
tags:
  - user-story
  - cf/2
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. **Tasks/Subtasks live in their own cards** (not inline here) — see the **Tasks** section.

# [[CF2-010-admin-TUI]] — edo-infra Textual Admin TUI

## Business Context
> **As an** administrator / datasteward
> **I want to** drive the `edo-infra` administration commands from an interactive Textual TUI
> **So that** local RDMO instance administration (questionaries, projects, plugins, instance setup) is discoverable, guided and safe instead of CLI-recall-based — and the work already shipped (FEAT-001/010/013 toolchain) becomes visible and operable in one place

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [ ] **Scenario:** TUI launches and lists the instance state
  - **Given:** the edo root env with `edo-infra` installed
  - **When:** the administrator runs `edo-infra tui`
  - **Then:** the main view shows the RDMO instance (`--rdmo-app`, default `infrastructure/Servers/rdmo-app`) and a menu/palette over the existing click commands
- [ ] **Scenario:** Questionary management inside the TUI
  - **Given:** the questionary view is open
  - **When:** the administrator lists, previews, adds or removes a variant
  - **Then:** the existing `rdmo-questionary-tui` machinery is reused (no duplicated ORM payloads), with install state shown
- [ ] **Scenario:** Destructive actions are gated
  - **Given:** the administrator selects `reset-projects` (or similar destructive command)
  - **When:** confirming the action
  - **Then:** a confirm screen precedes execution; non-destructive actions run without it
- [ ] **Scenario:** Command output is visible
  - **Given:** any command is executed from the TUI
  - **When:** the child process runs (two-env pattern)
  - **Then:** its output streams into a visible output pane
- [ ] **Scenario:** Testable without a live RDMO
  - **Given:** the test suite runs
  - **Then:** the TUI logic is unit-tested with injected (fake) connections; headless TUI tests cover the screens

## Tasks
> ⚠️ Listed here only as **links** to their own cards — do **not** inline task bodies inside the story. Each Task/Subtask is a separate card that appears on the board.

- [ ] [[CF2-010-T01]] — Scaffold the Textual app + command palette over the edo-infra CLI
- [ ] [[CF2-010-T02]] — Questionary management view (reuse `rdmo_questionary_tui`)
- [ ] [[CF2-010-T03]] — Projects & instance views with confirm gates
- [ ] [[CF2-010-T04]] — Live output pane + testability

## Technical Context & Resources
- **Feature / branch:** [[FEAT-011]] (`feat/edo-infra-admin-tui`, `infrastructure` repo)
- **Epic:** [[CF2]]
- **Files / repos affected:** `infrastructure/edo_infra/src/edo_infra/` (TUI module), `pyproject.toml` extras
- **References:** [[FEAT-010]] pattern `components/socket-rdmo/rdmo-questionary-tui` (screens, dry-run, injected connections); `install_pigeon_questionary.py` lazy-import pattern; `infrastructure/CHANGELOG.md` v0.3.0 notes

## Activity Log / Notes
- *2026-12-02:* Story created during Sprint 2 planning — [[FEAT-011]] decomposed into T01–T04 so the sprint selects existing cards only.
- *2026-12-06:* **DONE** (board hygiene) — all 12 tasks T01–T04 (+subtasks) done; TUI ships list/preview/add/remove questionaries, projects (DOI drop-in, datapackage, add-dataset), instance actions with confirm gates, streaming output pane; infrastructure commits `cb8c7c7`…`a38ba48`; 42 tests green. [[FEAT-011]] closes with this story.
