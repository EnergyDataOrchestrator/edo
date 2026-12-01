---
id: "FEAT-016 — Close the Answered-but-Not-Exported Gap"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF1]]"
branch: "feat/gap-triage"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-12-02
tags:
  - feature
  - cf/1
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-016 — Close the Answered-but-Not-Exported Gap

Triage and close the gaps between the answers captured in RDMO (walkthrough project, Measurement_02) and the values that reach the maDMP export — so every answered question is either represented in the maDMP or explicitly ruled out with a documented reason.

## Business Context

The maDMP export (FEAT-003) is structurally complete and validated (36/36 structural, UI export IDENTICAL). The remaining risk is *semantic completeness*: answers recorded in RDMO that never surface in the exported maDMP. CF1-009 owns the triage of these gaps into decision clusters; this feature tracks their resolution.

## Scope

- Re-run validation to regenerate the candidate-gaps report ([[CF1-009-T01]])
- Triage the gap list into the six decision clusters ([[CF1-009-T02]])
- Decide clusters (a) dates & phases, (b) storage & versioning ([[CF1-009-T02]], [[CF1-009-T03]])
- Decide remaining clusters (costs, licences, security & sensitivity, related assets) ([[CF1-009-T04]], [[CF1-009-T05]])

## Out of Scope

- New mapping mechanisms — the declarative transformation registry ([[FEAT-015]]) provides them.
- The maDMP schema itself (see [[FEAT-003]], done).

## Release

R3 `v0.5.0` — Wed 2026-12-16 (see `EDO/Releases/Release Plan.md`).

## Work Items

| Story | Tasks |
|---|---|
| [[CF1-009]] | [[CF1-009-T01]] … [[CF1-009-T05]] (all backlog) |
