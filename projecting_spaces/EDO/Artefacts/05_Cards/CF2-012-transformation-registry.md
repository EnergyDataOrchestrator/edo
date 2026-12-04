---
id: "CF2-012 — Transformation registry: discovery + TUI exposure"
type: user-story
priority: high
assignee: "@me"
status: done
feature: "[[FEAT-015]]"
epic: "[[CF2]]"
created: 2026-12-02
due: 08.12.2026
tags:
  - user-story
  - cf/2
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. **Tasks/Subtasks live in their own cards** (not inline here) — see the **Tasks** section.

# [[CF2-012-transformation-registry]] — Transformation registry: discovery + TUI exposure

## Business Context
> **As a** data steward
> **I want to** the system to recognise linkml-map transformation specifications in the canonical folder structure and list them in the TUIs
> **So that** new transformations are installed by dropping a folder and broken mappings fail loudly instead of silently disappearing

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [ ] **Scenario:** a spec is discovered
  - **Given:** a `transformations/<source>__to__<target>/map.linkml-map.yaml` with `id`, `source_schema`, `target_schema`, `class_derivations`
  - **When:** `discover()` runs (or `rdmo-questionary-tui transforms` / key `t` in the TUI)
  - **Then:** the spec is listed with key, source → target, class count, id, path
- [ ] **Scenario:** a broken spec fails loudly
  - **Given:** a map missing a required key or with empty `class_derivations`
  - **When:** discovery runs
  - **Then:** a `SpecError` naming file + reason is shown (exit code 1 in the CLI); nothing is silently skipped
- [x] **Scenario:** legacy flat specs are recognised
  - **Given:** a `*.linkml-map.yaml` directly in a scanned root (trafos-style)
  - **When:** discovery runs
  - **Then:** it is listed until it migrates (T01-S03)

## Tasks
> ⚠️ Listed here only as **links** to their own cards — do **not** inline task bodies inside the story. Each Task/Subtask is a separate card that appears on the board.

- [ ] [[CF2-012-T01]] — Convention + registry module
- [ ] [[CF2-012-T02]] — Expose the registry in rdmo-questionary-tui (CLI + TUI)
- [ ] [[CF2-012-T03]] — First linkml-map migration: maDMP-export mapping, cost section first
- [ ] [[CF2-012-T04]] — (stretch) Expose the registry in the edo-infra admin TUI

## Technical Context & Resources
- **Feature / branch:** [[FEAT-015]] (`feat/transformation-registry`, socket-rdmo)
- **Epic:** [[CF2]]
- **Files / repos affected:** `transformations/` (parent), `components/socket-rdmo/rdmo-questionary-tui/src/rdmo_questionary_tui/{transform_registry,cli,tui}.py`, later `infrastructure/edo_infra`
- **References:** `transformations/README.md`; trafos specs (CF2-004); CF1-008-T01-S01 audit

## Activity Log / Notes
- *2026-12-02:* Created when decomposing [[FEAT-015]]; registry + CLI + TUI implemented (socket-rdmo `4cb1bb3`); T01-S01/S02 and T02-S01/S02 done, T01-S03 and T03/T04 open.
- *2026-12-06:* **DONE** (board hygiene) — all 14 tasks T01–T04 done (T01-S03 migrations landed under `schema/transformations/`, T03 first linkml-map migration + verify harnesses, T04 edo-infra TUI exposure + registry-based `transform` command). Registry discover 4 specs / 0 errors. [[FEAT-015]] stays **active** — CF2-013 (Mapping TUI M1–M3) still open under it.
