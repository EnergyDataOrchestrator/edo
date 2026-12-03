---
id: "TOOL-001 — Release-status collector (GitHub releases + submodules) as a TUI"
type: task
priority: medium
assignee: "@me"
status: done
epic: "[[CF2]]"
created: 2026-12-03
due: 03.12.2026
tags:
  - task
  - tooling
  - tui
---

> **Template:** Task. Pulled in unplanned on 2026-12-03 (user request, "wait" during the Sprint 2 compressed schedule). Tracked as a pull-in on the sprint it lands in; does not displace the sprint commitment.

# [[TOOL-001]] — Release-status collector as a TUI

## Business Context
> **As a** release manager (@me)
> **I want to** collect the GitHub release status of a repository and all its (nested) submodules in one command/TUI
> **So that** a release train ([[Release Plan]]) can be checked against reality — every submodule's latest tag — before cutting a release (e.g. [[REL-004]] `v0.4.0`).

The collector logic (GitHub REST `/releases` + `.gitmodules` traversal, recursive, optional drafts) is **provided**; the work is packaging it as a src-layout tool under `components/utils` and exposing it as a **Textual TUI** consistent with the realised TUIs ([[FEAT-010]] `rdmo-questionary-tui`, [[FEAT-011]] edo-infra admin TUI — same screen/test conventions).

## Acceptance Criteria
- [x] **Scenario:** CLI collection *(verified live: `rel-status collect EnergyDataOrchestrator/regimo-infrastructure` → `REL_STATUS.md` with summary + detail tables, `v0.2.0` found)*
	- **Given:** a GitHub repo URL or `owner/repo` and (optionally) a token via env `GITHUB_TOKEN`/`GH_TOKEN`
	- **When:** `rel-status collect <repo>` runs
	- **Then:** `REL_STATUS.md` is written with summary table (role/path, latest release, published, total, status) + per-repo detailed release tables
- [x] **Scenario:** TUI collection *(headless pilot tests: collect populates status table + detail pane, `w` writes the report)*
	- **Given:** the TUI is started (`rel-status-tui` / `python -m rel_status`)
	- **When:** a repo is entered and collection triggered
	- **Then:** repositories (root + submodules, recursive) are listed with latest release/status; a detail pane shows all releases of the selected repo; an action writes `REL_STATUS.md` with a loud confirmation
- [x] **Scenario:** graceful degradation *(unit tests: HTTP 404 on the root + non-GitHub submodule URL → per-row errors, collection continues; injected collect function keeps tests offline)*

## Technical Context & Resources
- **Home:** `components/utils/` (parent-repo directory, not a submodule) — src-layout `src/rel_status/`
- **Provided logic (basis):** `collect_statuses`, `fetch_releases`, `fetch_gitmodules`, `parse_gitmodules`, `parse_github_slug`, `render_markdown` (verbatim from the user's script, 2026-12-03)
- **TUI pattern to mirror:** `rdmo-questionary-tui` (Textual ≥0.80, entry point, pytest `-m live` convention; injected connections over subprocess where tests need isolation)
- **Output:** `REL_STATUS.md` (default CWD; path overridable)

## Tasks
- [x] [[TOOL-001-T01]] — Package the collector logic (src-layout `rel_status` + CLI `rel-status collect`)
- [x] [[TOOL-001-T02]] — Textual TUI (`rel-status-tui`): repo input, status table, release detail, write action
- [x] [[TOOL-001-T03]] — Tests (offline unit tests for parsing/rendering/traversal; TUI pilot smoke) + README

## Activity Log / Notes
- *2026-12-03:* Card created from the user's pull-in ("wait — I need a tool under components/utils … exposing it in form of a tui"). Collector logic provided verbatim; implementation started.
- *2026-12-03:* **Implemented** (`components/utils`, package `rel-status` 0.1.0): src-layout `src/rel_status/` (`collector.py` — the provided logic verbatim minus the argparse main, which moved to `cli.py`; `app.py` — Textual TUI with status table / release detail pane / `r` collect (worker thread) / `w` write; `__main__.py` for `python -m rel_status`); entry points `rel-status` + `rel-status-tui`. TUI pattern mirrors the realised TUIs (injected collect function for offline headless tests, like the edo-infra admin TUI's injected connections). **Two deviations from the provided script, both exposed by the tests:** (1) the `visited` check now runs *before* the releases fetch — the original emitted a duplicate row (and re-fetched releases) for repeated repos (diamond dependency/loops); (2) `parse_github_slug`'s HTTPS regex is anchored to `github.com` hosts — the original accepted any host (e.g. `https://gitlab.com/org/repo` parsed as a GitHub slug). **Verification:** 20 offline unit + pilot tests pass (1 live test skipped, opt-in `EDO_LIVE_GITHUB=1`); live CLI smoke against GitHub found `regimo-infrastructure` `v0.2.0`.
