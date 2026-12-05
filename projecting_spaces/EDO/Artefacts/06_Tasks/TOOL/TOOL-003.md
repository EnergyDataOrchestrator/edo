---
id: "TOOL-003 — rel-status: show latest tag alongside latest release"
type: task
priority: high
assignee: "@me"
status: done
epic: "[[CF2]]"
created: 2026-12-03
due: 03.12.2026
tags:
  - task
  - tooling
---

> **Fix for [[BUG-001]], found during the REL-004 cut (2026-12-03):** the release train tags submodules and creates release objects only on the parent (`EnergyDataOrchestrator/edo`). `rel-status` must reflect that reality.

# [[TOOL-003]] — rel-status: latest tag alongside latest release

## Business Context
> **As a** release manager on the EDO train
> **I want to** `rel-status` to show each repo's latest **tag** next to its latest release object
> **So that** `REL_STATUS.md` shows the true train state (tagged `v0.4.0`, release `v0.2.1`) instead of silently reporting the old release ([[BUG-001]]).

## Acceptance Criteria
- [ ] Collector fetches `/repos/{owner}/{repo}/tags` (paginated) and exposes the latest tag per repo in `RepoStatus`
- [ ] Summary table gains a `Latest Tag` column (and marks tag/release mismatch, e.g. `v0.4.0` tag vs `v0.2.1` release)
- [ ] Detailed section lists recent tags per repo (or notes "tag-only repo" when no release object exists)
- [ ] Offline unit tests cover the new fetch and rendering; live run regenerates `REL_STATUS.md` showing `v0.4.0` tags
- [ ] `README.md` documents the new output columns

## Parent / Context
- **Bug:** [[BUG-001]]
- **Sibling tasks:** [[TOOL-001]] (collector), [[TOOL-002]] (--exclude)
- **Epic:** [[CF2]]

## Technical Context & Resources
- **Files / repos affected:** `components/utils/src/rel_status/collector.py`, `cli.py`, `README.md`, `tests/`
- **API:** `GET /repos/{owner}/{repo}/tags?per_page=100&page=n` (same `github_get_json` helper; commit sha + name per entry)
- **Note:** tag ordering — the API returns tags sorted by… (verify live; do not assume recency, sort by name if needed or take sha from `refs/tags` listing)

## Activity Log / Notes
- *2026-12-03:* Implementation completed with evidence:
    - `collector.py`: `RepoStatus.tags`, paginated `fetch_tags` (`/repos/{owner}/{repo}/tags`, best effort — a failing tags fetch never becomes a repo error), semver-aware `latest_tag()` (`v0.10.0 > v0.9.0`, non-numeric tags last).
    - Renderer: summary gains **Latest Tag** column; statuses `Tag ahead of release` / `Tag only (no release)`; detailed section lists each repo's tags (latest first, top 15).
    - TUI (`app.py`): status table mirrors the new column/statuses; detail pane title shows tag count + latest tag.
    - CLI + TUI: default repo **`EnergyDataOrchestrator/edo`** (`rel-status collect` with no args; TUI input pre-filled).
    - Tests: **27 passed, 1 skipped** (4 new collector tests + `test_cli.py` default-repo test).
    - Live run: `GITHUB_TOKEN=$(gh auth token) uv run rel-status collect --exclude StageHMC` → `REL_STATUS.md` regenerated (14:49 UTC): root + 4 subrepos show **Latest Tag `v0.4.0`** with `Tag ahead of release` (release objects pending — the step-6 `gh release create`), vue-frontend `v0.2.1`/OK (excluded from R2, correct).
    - `README.md` updated (default repo + usage line).
- [[BUG-001]] closed by this task: the train pattern "tag submodules, release only the parent" is now representable.
