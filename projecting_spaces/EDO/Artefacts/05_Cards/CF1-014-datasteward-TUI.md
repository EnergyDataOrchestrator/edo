---
id: "CF1-014 — Datasteward tool: Python module + Textual TUI to manage RDMO questionaries"
type: user-story
priority: medium            # high | medium | low
assignee: "@me"
status: done                  # backlog | in-progress | review | done
feature: "[[FEAT-010]]"
epic: "[[CF1]]"
created: 2026-11-30
due: 25.12.2026
tags:
  - user-story
  - cf/1
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. **Tasks/Subtasks live in their own cards** (not inline here) — see the **Tasks** section.

# [[CF1-014-datasteward-TUI]] — Datasteward tool: Python module + Textual TUI to manage RDMO questionaries

## Business Context
> **As a** datasteward / RDMO administrator
> **I want to** manage the EDO questionaries (OEP-suitable, KIT-suitable, Dublin-Core-suitable) on a running RDMO from an interactive **Textual** terminal app and preview a questionary before adding it
> **So that** adapting RDMO is reproducible, inspectable and safe — instead of running the ad-hoc `components/socket-rdmo/pigeon-questionary/scripts/*.py` by hand (now replaced by this package and removed)

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [x] **Scenario:** Module extracted from the scripts
  - **Given:** the scripts `import_pigeon.py`, `verify_pigeon.py`, `delete_kit.py`, `display.py` under `components/socket-rdmo/pigeon-questionary/scripts/`
  - **When:** they are refactored into a **src-layout** Python package with a public API for import / verify / delete
  - **Then:** the package is installable, importable and callable without duplicating script logic
  - *DONE:* package `rdmo-questionary-tui` implements this; the `scripts/` dir was removed (2026-11-30).
- [x] **Scenario:** Add / remove a questionary on a running RDMO
  - **Given:** a running RDMO instance (via `manage.py shell` or docker exec) and the three variants — OEP-suitable, KIT-suitable, Dublin-Core-suitable
  - **When:** the datasteward adds or removes a variant from the TUI
  - **Then:** the variant is imported (attributes → options → sections → catalog) or safely deleted, idempotently, on the instance
  - *DONE:* variant-scoped add/remove verified live (add→remove round-trip smoke test, T02-S02/T04-S02); now four variants (OEP, KIT, Dublin-Core, Zenodo).
- [x] **Scenario:** Preview before adding
  - **Given:** the TUI is open and a variant is selected
  - **When:** the datasteward opens the preview view
  - **Then:** the questionary's contents (sections/pages/questions/attributes/options) are displayed **before** anything is added to RDMO
  - *DONE:* preview view implemented (T03-S02); also available as `rdmo-questionary-tui preview <variant>`.
- [x] **Scenario:** Testable
  - **Given:** the module is a src-layout package
  - **When:** the test suite runs
  - **Then:** import/verify/delete logic has unit tests (ideally with `--dry-run`), and an integration/smoke test against a running RDMO is documented
  - *DONE:* unit suite green (`pytest -m "not live"`), live smoke tests marker `live` (2 passed); TUI covered by headless tests.

## Tasks
> ⚠️ Listed here only as **links** to their own cards — do **not** inline task bodies inside the story. Each Task/Subtask is a separate card that appears on the board.

- [x] [[CF1-014-T01]] — Refactor the ad-hoc scripts into a src-layout Python package
- [x] [[CF1-014-T02]] — Model the three questionary variants (OEP / KIT / Dublin-Core)
- [x] [[CF1-014-T03]] — Build the Textual TUI (add/remove + preview view)
- [x] [[CF1-014-T04]] — Make the module testable

## Technical Context & Resources
- **Feature / branch:** [[FEAT-010]] (`feat/rdmo-questionary-tui`)
- **Epic:** [[CF1]]
- **Files / repos affected:** `components/socket-rdmo/pigeon-questionary/` (XML sources), `components/socket-rdmo/rdmo-questionary-tui` (src-layout package replacing the removed `scripts/`); target RDMO instance under `infrastructure/Servers/rdmo-app`
- **References:** `components/socket-rdmo/pigeon-questionary/workflow_add_update.md`, `pigeon_catalog.md` (layers); the scripts `import_pigeon.py` / `delete_kit.py` / `verify_pigeon.py` / `display.py` were replaced by `rdmo_questionary_tui.orm_ops` + `preview.py` and **removed**
- **Tooling:** [Textual](https://textual.textualize.io/) for the TUI; `pyproject.toml` src-layout packaging.

## Activity Log / Notes
- *2026-11-30:* Card created during decomposition of [[FEAT-010]].
- *2026-11-30:* Added to the [[Sprint 1 Planning]]; being built on the new branch `feat/rdmo-questionary-tui` (based on `main`, CF2-T03 merged).
- *2026-11-30:* Package scaffolded + committed in `components/socket-rdmo` (commit on `feat/rdmo-questionary-tui`): src-layout package, RdmoConnection bridge, ORM payloads, source-XML preview, Textual TUI, tests. T01-S02 / T02-S01 / T04-S01 done; T01-S01 / T02-S02 / T03-S01 / T03-S02 / T04-S02 in-progress.
- *2026-11-30:* Removed `components/socket-rdmo/pigeon-questionary/scripts/` (all four scripts now fully contained in the package). `orm_ops.inspect_script` now also reports `options`/`optionsets` (mirroring the old `verify_pigeon.py`).
- *2026-11-30:* **Live smoke test (T04-S02) verified** — ran `tests/test_live_rdmo.py -m live` against the real instance under `infrastructure/Servers/rdmo-app` (2 passed). It caught a syntax bug in the generated inspect payload (missing commas after the newly added options/optionsets entries), which was fixed and re-validated both unit (25) and live (2).
- *2026-11-30:* **T03 bugfix** — running `rdmo-questionary-tui tui` raised `AttributeError: 'DataTable' object has no attribute 'get_row_coordinate'` under Textual 8.x. Fixed `_selected_key` to use `cursor_coordinate` + `coordinate_to_cell_key`, added headless `tests/test_tui.py` (2 tests). 27 unit tests pass.
- *2026-12-02:* **Closed.** All T01–T04 done (see task cards); merged in `socket-rdmo` v0.2.0 and shipped in parent `v0.3.0` ([[REL-003]]); scenarios above ticked with evidence.
