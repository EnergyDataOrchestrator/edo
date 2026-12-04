---
id: "FEAT-016 — Close the Answered-but-Not-Exported Gap"
type: feature
status: done              # backlog | active | on-hold | done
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
- **Pilot (worked example for [[CF2-013-mapping-TUI]]):** decide clusters (a) dates & phases and (b) storage & versioning, expressing every *mapped* decision as a **linkml-map derivation** in `schema/transformations/answers__to__madmp/` (following the tree conventions landed by [[CF2-012-T01-S03]]); the bespoke `madmp-export.mapping.yaml` stays the baseline until parity ([[CF1-009-T02]])
- Decide remaining clusters (costs, licences, security & sensitivity, related assets) the same way, reusing the CF2-013 tooling once available ([[CF1-009-T03]], [[CF1-009-T04]])
- Verify parity: bespoke renderer output identical, trace matrix clean, no unmapped gap without a decision note ([[CF1-009-T05]])

## Value for CF2-013

Every cluster decision made here produces real content for the `answers__to__madmp` spec that [[CF2-013-T01-S01]] needs (beyond the seed), and the decisions exercise the CF2-013 generate/edit/run loop on genuine mapping questions instead of toy data. Cluster (a)+(b) is the pilot slice: decision → derivation → verification with the existing trace matrix, before the TUI screens exist.

## Out of Scope

- New mapping *mechanisms* — decisions are expressed with the declarative transformation registry ([[FEAT-015]]); no bespoke grammar extensions.
- The maDMP schema itself (see [[FEAT-003]], done).

## Release

R3 `v0.5.0` — Wed 2026-12-16 (see `EDO/Releases/Release Plan.md`).

## Work Items

| Story | Tasks |
|---|---|
| [[CF1-009-maDMP-remaining-mapping]] | [[CF1-009-T01]] … [[CF1-009-T05]] (all done) |

## Activity Log

- *2026-12-04:* Re-planned so the gap decisions directly feed [[CF2-013-mapping-TUI]]: mapped decisions land as linkml-map derivations under `schema/transformations/answers__to__madmp/` (tree conventions from [[CF2-012-T01-S03]]), clusters (a)+(b) as the pilot slice; bespoke `madmp-export.mapping.yaml` remains the baseline until parity ([[CF1-009-T05]]).
- *2026-12-06:* **DONE** (board hygiene) — full scope delivered by [[CF1-009-maDMP-remaining-mapping]] T01–T05 (15/15 task cards done): gap triage into six clusters, register #19–#26 decided, mapped decisions as linkml-map derivations (5 verify harnesses, engine-equality PASS), bespoke baseline applied (renderer/mapping/traceability), live project #14 render IDENTICAL, gaps 49 → 3. Merged via socket-rdmo PR #6 (`87074ca`); the work landed on `feat/madmp-export-complete` (the branch the PR named), `feat/gap-triage` was never opened.
