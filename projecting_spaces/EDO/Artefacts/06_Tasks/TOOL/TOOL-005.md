---
id: "TOOL-005 — Cross-repo branching recipe (root + all submodules)"
type: task
priority: medium
assignee: "@me"
status: backlog
epic: "[[CF2]]"
created: 2026-12-04
due: 07.12.2026
tags:
  - task
  - tooling
  - git
---

> **Trigger:** start of the DDD design refactoring (2026-12-04, user decision). The workspace is a root repo plus 6 submodules; any cross-cutting effort (branch, tag, release) must touch **all repos in lockstep**. The recipe below is the branching half — a candidate for `components/utils/README.md` next to the rel-status tooling ([[TOOL-003]], [[TOOL-004]]), which already treats the repos as one release unit.

# [[TOOL-005]] — Cross-repo branching recipe

## Business Context
> **As a** developer on the EDO workspace
> **I want to** create (and later close) one named branch across the root repo and **all 6 submodules at once**
> **So that** a cross-cutting effort like the DDD refactoring starts from a synchronised state — no repo left on `main` while the others carry the branch.

## The recipe (as verified 2026-12-04)

Workspace layout at recipe time (post-`v0.4.2`):

| Repo | Path | State |
|---|---|---|
| root | `edo-fresh` (main) | clean |
| socket-rdmo | `components/socket-rdmo` | `d3d9e33` (v0.4.2 + 1) |
| core | `core` | `78ac1fd` (v0.4.2) |
| vue-frontend | `frontend/vue-frontend` | `89a63d1` (v0.4.2) |
| infrastructure | `infrastructure` | `1d68e02` (v0.4.2) |
| ontology | `schema/ontology` | `8ae99fd` (v0.4.2) |

**1 · Create + push everywhere** (branch name is one decision made once — vault convention says feature branches are named by their card, `feat/<slug>`; a refactoring effort may use `refactor/<slug>`):

```sh
cd /Users/ot2661/Documents/01_dev/edo-fresh

# root repo
git checkout -b refactor/ddd
git push -u origin refactor/ddd

# all submodules in one go — runs inside each submodule working tree
git submodule foreach 'git checkout -b refactor/ddd && git push -u origin refactor/ddd'
```

**2 · Verify:**

```sh
git branch --show-current
git submodule foreach 'echo "$displaypath -> $(git branch --show-current)"'
```

**3 · Closing the effort (mirror image):** merge each branch to `main`, push, then delete — root first or submodules first, but always *all* of them:

```sh
git submodule foreach 'git checkout main && git merge --ff-only refactor/ddd && git push origin main && git branch -d refactor/ddd && git push origin --delete refactor/ddd'
# then the root repo, last (it records the submodule pointers):
git checkout main && git merge --ff-only refactor/ddd && git add components/socket-rdmo core frontend/vue-frontend infrastructure schema/ontology
GIT_EDITOR=true git commit -m "chore: bump submodule pointers after refactor/ddd merge" && git push origin main
git branch -d refactor/ddd && git push origin --delete refactor/ddd
```

## Acceptance Criteria
- [ ] Recipe documented in `components/utils/README.md` (branching section next to the rel-status docs), including the closing/merge mirror image
- [ ] Recipe executed for the DDD refactoring branch (all 7 repos on the same branch, verified output captured in this card's Activity Log)
- [ ] Note in the README that branch naming follows the vault convention (`feat/<slug>` for feature cards; `refactor/<slug>` for design refactorings)
- [ ] Optional (stretch): a `rel-status` companion subcommand or documented shell snippet that reports the current branch per repo — the same lockstep visibility the tool gives tags/pointers

## Parent / Context
- **Epic:** [[CF2]] · **Tooling line:** [[TOOL-003]], [[TOOL-004]]
- **Relates to:** the DDD design refactoring (user decision 2026-12-04); [[Release Plan]] lockstep pattern (same repos, tag/release instead of branch)

## Technical Context & Resources
- `git submodule foreach` runs in each registered submodule working tree — exactly the 6 repos listed above
- Untracked files (e.g. test fixtures, `09_ROCrates/` artefacts) travel with the working tree on branch switches — no special handling
- `core` **is** a registered submodule (confirmed via `git submodule status` 2026-12-04)

## Activity Log / Notes
- *2026-12-04:* Card created on user request at the start of the DDD refactoring; recipe verified against the workspace state listed above. README documentation pending.
