---
id: "TOOL-004 — rel-status harmonisation view + release-from-tool"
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

> **Follow-up to [[TOOL-003]], user decision 2026-12-03:** "Tag ahead of release" forever on subrepo rows is not elegant. The train pattern is: harmonise all latest tags to the same `vN.N.N`, then release once on the parent. The tool should show that state and *do* the release.

# [[TOOL-004]] — rel-status: harmonisation view + release action

## Business Context
> **As a** developer on the EDO release train
> **I want to** see the state of latest tags **and** latest revisions (subrepo HEAD vs the parent's recorded submodule pointer), and — when all tags are harmonised to the same `vN.N.N` — release them all from the tool
> **So that** the release cut becomes a single visible, guided step instead of scattered `git tag` / `gh release` incantations.

## Acceptance Criteria
- [ ] Collector resolves per repo: latest tag (TOOL-003), subrepo HEAD revision (short SHA), and the parent's recorded pointer SHA for that submodule (GitHub contents API on the submodule path)
- [ ] Harmonisation summary: target version (parent's latest tag or explicit `--target vN.N.N`); per repo **harmonised?** (latest tag == target) and **pointer in sync?** (parent pointer == subrepo HEAD); overall verdict "ready to release vN.N.N" / blockers listed
- [ ] `REL_STATUS.md` gains a **Harmonisation** section with the same table (misleading "Tag ahead of release" wording replaced by the harmonisation semantics)
- [ ] TUI: binding `h` opens the harmonisation view; when harmonised, a **release action** (guarded: confirmation + `--dry-run` default) creates the parent release via `gh release create vN.N.N`
- [ ] Not harmonised → release action disabled with the blocker list shown
- [ ] Offline unit tests cover the new collector fields, the harmonisation verdict, and the guarded release action (network/gh mocked); README updated
- [ ] Live run against `EnergyDataOrchestrator/edo` verifies the harmonisation section end-to-end

## Parent / Context
- **Follow-up:** [[TOOL-003]] / [[BUG-001]]
- **Epic:** [[CF2]]
- **Train pattern:** tag submodules, release only the parent ([[Release Plan]], REL-004 cut)

## Technical Context & Resources
- **Files / repos affected:** `components/utils/src/rel_status/` (collector, cli, app), `tests/`, `README.md`
- **APIs:** contents API on submodule path returns entry `type: submodule` with `sha` (the recorded pointer); subrepo HEAD via `/repos/{o}/{r}/commits?per_page=1`
- **Release action:** shell out to `gh release create` (gh is the auth boundary; never handle tokens directly)
- **Constraint:** keep the injected-collect_fn testability pattern of the TUI (no network in unit tests)

## Activity Log / Notes
- *2026-12-03:* Card created on user request during the REL-004 close-out; implementation delegated to a background agent (write scope: `components/utils` only) while Sprint 2 round-trip testing proceeds in parallel.
- *2026-12-03:* Implementation completed in-session (agent spawn was cancelled; user chose direct implementation). Evidence:
    - `collector.py`: `fetch_subrepo_head` (`/commits?per_page=1`), `fetch_submodule_pointer` (contents API on the submodule path, `type: submodule` → gitlink sha) — both best effort (failures stay `None`, never error rows); `HarmonisationRow`/`Harmonisation` + `harmonisation_report()` (target = root latest tag or `--target`; unknown data blocks, never a false "ready"); `render_markdown` gains the **Harmonisation** section and harmonisation-aware summary wording (`Harmonised vX — parent release pending` / `Tag drift (latest vX ≠ target vY)`).
    - `release.py` (new): `run_release()` — collect → verdict → refuse with blocker list when not harmonised; `--dry-run` prints the exact `gh release create` command + generated notes without executing; gh is the auth boundary (no tokens handled).
    - `cli.py`: `collect --target`; new subcommand `rel-status release [--target] [--dry-run] [--exclude]`.
    - `app.py`: TUI binding `h` (harmonisation table + verdict), `g` (dry-run preview → confirmation modal → real release), injected `release_fn` (same testability pattern as `collect_fn`).
    - Tests: **43 passed, 1 skipped** (16 new: pointer/HEAD resolution + failure tolerance, harmonisation verdict incl. drift/unknown-data/default-target, release gating + dry-run + gh-failure, notes/wording rendering, CLI/TUI wiring).
    - **Live verification** (`collect --exclude StageHMC`): harmonisation table correct — ontology/socket-rdmo/core `yes`/`yes`; **flagged real drift**: infrastructure pointer `7e1292b` ≠ HEAD `7fb0581` (the PEP 639 license fix landed after the tag) and vue-frontend `v0.2.1`/drift (correctly blocking; it is excluded from R2 via `--exclude`).
    - `README.md`: `--target`, `release` subcommand, `h`/`g` keys, harmonisation semantics documented.
