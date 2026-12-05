---
id: "TOOL-002 — rel-status repo exclusion (--exclude) for non-train submodules"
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
---

> **Follow-up to [[TOOL-001]], pulled in 2026-12-03 (user decision):** `StageHMC` (GhassenMr07/StageHMC, an external study repo) is not part of the EDO release train ([[Release Plan]]) and must not appear in `REL_STATUS.md`.

# [[TOOL-002]] — rel-status: repo exclusion option

## Acceptance Criteria
- [x] `rel-status collect <repo> --exclude <slug-or-path>` (repeatable) skips matching submodules in the report (match on slug or path, case-insensitive)
- [x] Excluded repos are counted and listed as "excluded" in the report footer (visible, not silently dropped)
- [x] Offline unit test covers the filter; report regenerated without `StageHMC`

## Activity Log / Notes
- *2026-12-03:* Implementation completed with evidence:
    - `--exclude` (repeatable, case-insensitive, match on slug or full combined submodule path) plumbed through `cli.py` → `collect_statuses`; exclusion propagates through the whole recursion (was missing on the recursive call — fixed).
    - Excluded repos appear as visible rows `Error: excluded by --exclude (<path>)` in `REL_STATUS.md`, not silently dropped.
    - Tests: two new offline tests (`test_exclude_by_slug_and_path_marks_rows_without_fetching`, `test_exclude_by_submodule_path_case_insensitive`) — the first also asserts no `/releases` fetch happens for excluded repos. Suite: **22 passed, 1 skipped** (opt-in live).
    - `README.md` updated with the `--exclude` usage line.
    - `REL_STATUS.md` regenerated live: `GITHUB_TOKEN=$(gh auth token) uv run rel-status collect EnergyDataOrchestrator/edo --exclude StageHMC -o REL_STATUS.md` → StageHMC row reads `Error: excluded by --exclude (StageHMC)`, all other rows OK.
