---
type: sprint-plan
sprint: "Sprint 2"
status: done                # planned | active | review | done — closed 2026-12-04 (cut shipped + patch v0.4.2)
period: "2026-12-02 → 2026-12-03"   # pulled forward — closes 2026-12-03 (user decision, see addendum 3)
goal: "Ship R2 (v0.4.0): make the done work visible — the edo-infra admin TUI surfaces the toolchain, the maDMP export becomes semantically complete, and the merged DOI drop-in rides the release"
owner: "@me"
created: 2026-12-02
tags:
  - sprint
  - planning
  - cf/1
  - cf/2
related:
  - "[[FEAT-011]]"
  - "[[FEAT-003]]"
  - "[[FEAT-013]]"
  - "[[FEAT-015]]"
  - "[[REL-004]]"
---

# Sprint 2 — Planning

**Period:** 2026-12-02 → 2026-12-08 (release cut **Wed 2026-12-09**, [[REL-004]] / `v0.4.0`)
**Sprint Goal:** **Make the work done so far visible.** [[FEAT-011]] (edo-infra Textual Admin TUI) puts the shipped toolchain (questionaries, projects, plugins — [[FEAT-001]]/[[FEAT-010]]/[[FEAT-013]]) on one interactive surface; [[FEAT-003]] closes the maDMP export so the exported DMP is semantically complete; the already-merged [[FEAT-013]] rides the release.

> **Sizing honesty:** two features in one week for one person is tight (same warning as Sprint 1). **Must-have:** [[FEAT-003]] complete (both walkthrough groups closed) — it is the R2 user-visible semantic deliverable. [[FEAT-011]] T01+T02 (TUI scaffold + questionary view) is the second commitment; T03/T04 are stretch and roll to Sprint 3 if capacity drops. The cut rule applies: ship Wednesday whatever reached Done.
>
> **Addendum (2026-12-02, day 1):** [[FEAT-015]] (transformation registry/abstraction) was pulled into the sprint unplanned — see section 2. This consumes the time budgeted for [[FEAT-011]] T01+T02; the sprint goal is at risk and the cut order below applies from day 2 onward.
>
> **Addendum (re-plan, pull-in #2, user decision):** [[FEAT-018]] (round-trip RO-Crate) joins the sprint — every transformation round trip gets a **self-sufficient, re-executable RO-Crate** so the researcher can reproduce it and evaluate the transformation's qualitative aspects. Story [[CF2-014-round-trip-RO-Crate]]: **T01+T02 are the commitment** (profile/writer + TUI consumption with reproducibility verdict); **T03 (auto-emission) is stretch** and rolls per the cut order. It rides R2 ([[REL-004]]) — the evidence layer is exactly what the [[CF2-013-mapping-TUI]] engine-comparison loop needs to be trustworthy.
>
> **Addendum (re-plan, pull-forward, 2026-12-03, user decision):** the sprint **closes today (12-03)** instead of 12-08. The remaining commitment — [[CF2-014-round-trip-RO-Crate]] T01+T02 and the [[REL-004]] cut — is compressed into today (execution order below). [[CF2-014-T03]] stays stretch and rolls to Sprint 3. Sprint 3 starts the same day and will be planified against the **Abstract Model Trees** (`02_Models/mduid/abstract_model_trees.md`, MDUID AUI models), with the UI **reusing the realised TUI components** ([[FEAT-010]] `rdmo-questionary-tui`, [[FEAT-011]] edo-infra admin TUI) — the AUI level is deliberately platform-independent, so the trees concretize onto that machinery. The [[REL-004]] cut moves from Wed 12-09 to today; the weekly Wednesday cadence re-anchors at R3 (12-16).

---

## 1 · Sprint Goal & Commit

- **Goal:** Ship R2 `v0.4.0` on Wed 2026-12-09 with (a) the edo-infra admin TUI usable for questionary + project administration, (b) a maDMP export where Groups 5 & 6 are fully mapped and validated, (c) [[FEAT-013]]'s DOI drop-in (already merged) released, and (d) round-trip RO-Crates ([[FEAT-018]] / [[CF2-014-round-trip-RO-Crate]], pull-in) as the reproducible evidence layer for the transformation loop.
- **Definition of Done (sprint level):**
  - [x] [[CF1-008-maDMP-cost-mapping]] and [[CF1-009-maDMP-remaining-mapping]] stories `done` (acceptance criteria ticked) — Groups 5 & 6 closed ✅ (CF1-009 closed 2026-12-06: T01–T05 done, merged via socket-rdmo PR #6 `87074ca`)
  - [x] [[CF2-010-admin-TUI]] T01–T02 (TUI scaffold + questionary view) `done` — T02 closed 2026-12-05 (infrastructure `eae7a83`); T03/T04 done or explicitly rolled
  - [x] Fresh UI maDMP export IDENTICAL with all trace rows OK (validator) — live project #14 render IDENTICAL, gaps 49 → 3 ([[CF1-009-T05-S02]])
  - [x] Features [[FEAT-011]]/[[FEAT-003]] `status: active` with branches open; merged by sprint end — both fully delivered (FEAT-011 T01–T04) and shipped in `v0.4.0`
  - [x] [[REL-004]] cut: tags, CHANGELOGs (parent + infrastructure + socket-rdmo), board ✅, [[EDO Dashboard]] — cut shipped 2026-12-03; **patch `v0.4.2` followed on 2026-12-04** (crate composer/zip/copy, canonical ontology models, rel-status TOOL-003/004, diagnostics hygiene)

### Branch & Feature state
- [[FEAT-003]]: branch `feat/madmp-export-complete` (socket-rdmo) — to be opened.
- [[FEAT-011]]: branch `feat/edo-infra-admin-tui` (infrastructure) — to be opened.
- [[FEAT-013]]: already merged (PR #3) — no branch work, only release bookkeeping.

---

## 2 · Scope (planned)

> Pull existing cards from the backlog. Sequence reflects dependencies (cost mapping first, then cluster decisions, then mapping edits; TUI scaffold in parallel).

### Story [[CF1-008-maDMP-cost-mapping]] — maDMP Kostenabbildung (Group 5) **→ [[FEAT-003]]** ✅ done 2026-12-01
- [x] [[CF1-008-T01]] — Verify cost mapping + renderer cover all 18 `project/costs/**` items
	- [x] [[CF1-008-T01-S01]] — Audit the `dmp/cost` mapping entries vs the 18 cost questions
	- [x] [[CF1-008-T01-S02]] — Confirm `get_cost()` render + validator emit/check cost when answered
- [x] [[CF1-008-T02]] — Decide & answer the cost questions in RDMO project **#14** (re-imported Measurement_02)
	- [x] [[CF1-008-T02-S01]] — Answer each cost item with an amount (value + currency)
	- [x] [[CF1-008-T02-S02]] — Mark explicit "no costs" items as `0` for decided-omitted cases
- [x] [[CF1-008-T03]] — Re-export + validate cost + close register gap #13
	- [x] [[CF1-008-T03-S01]] — Validate fresh UI export: `dmp/cost[0..17]` trace rows OK, IDENTICAL
	- [x] [[CF1-008-T03-S02]] — Close gap-register item #13 + mark walkthrough Group 5 done

### Story [[CF1-009-maDMP-remaining-mapping]] — maDMP Restabbildung (Group 6) **→ [[FEAT-016]]** *(re-planned 2026-12-04/05; ✅ DONE 2026-12-06)*
> **Re-plan note:** the six decision clusters are re-scoped so the work directly feeds [[CF2-013-mapping-TUI]] (semantic layer): every “map it” decision for an answered-but-unmapped value = a new/extended entry in `madmp-export.mapping.yaml` (or a linkml-map derivation via the [[CF2-012-T03]] engines); every “keep internal” decision = a note in the catalog-gaps doc. See the re-plan commit `6a76a9d`. Cards stay `backlog` until the transformation work (S04/S05) provides the evaluation harness to verify the decisions against. *(2026-12-06: story closed — all decisions registered, bespoke baseline applied, 5/5 linkml-map harnesses engine-equality PASS, live project #14 render IDENTICAL, gaps 49 → 3; merged via socket-rdmo PR #6 `87074ca`.)*
- [x] [[CF1-009-T01]] — Re-generate & review the answered-but-not-exported gap list
	- [x] [[CF1-009-T01-S01]] — Re-run validation to regenerate the candidate-gaps report
	- [x] [[CF1-009-T01-S02]] — Triage the gap list into the six decision clusters
- [x] [[CF1-009-T02]] — Decide clusters (a) dates & phases, (b) storage & versioning
- [x] [[CF1-009-T03]] — Decide clusters (c) reuse & usage, (d) metadata & quality
- [x] [[CF1-009-T04]] — Decide clusters (e) people & funders, (f) sharing & legal
- [x] [[CF1-009-T05]] — Apply mapping decisions + verify no unmapped gap remains
	- [x] [[CF1-009-T05-S01]] — Apply mapping-spec edits (canonical `madmp-export.mapping.yaml`)
	- [x] [[CF1-009-T05-S02]] — Verify fresh UI export IDENTICAL; register EDO-internal decisions

### Story [[CF2-010-admin-TUI]] — edo-infra Textual Admin TUI **→ [[FEAT-011]]** *(branch `feat/edo-infra-admin-tui` open; T01+T02 committed)*
- [x] [[CF2-010-T01]] — Scaffold the Textual app + command palette over the edo-infra CLI — done (S01 via [[CF2-012-T04]] + `tui` extra, infrastructure `cb8c7c7`; S02 click-introspected palette + option form + `python -m edo_infra` subprocess worker, `062608d`)
	- [x] [[CF2-010-T01-S01]] — Scaffold the TUI app + `tui` entry point + textual extra (lazy import)
	- [x] [[CF2-010-T01-S02]] — Command palette/menu over the existing click commands
- [x] [[CF2-010-T02]] — Questionary management view (reuse `rdmo_questionary_tui`) — done 2026-12-05 (infrastructure `eae7a83`): list/preview/add/remove on the FEAT-010 machinery, injectable connection for tests; 35 tests, pyright 0/0
	- [x] [[CF2-010-T02-S01]] — Variant list + install state (reuse inspect/list machinery)
	- [x] [[CF2-010-T02-S02]] — Preview + add/remove actions wired to the package API
- [x] [[CF2-010-T03]] — Projects & instance views with confirm gates *(stretch)* — done (S01 `ProjectScreen` DOI/catalog-picker/feasibility/create, `c3bd67f`; S02 confirm gates, `5f7aa9f`)
	- [x] [[CF2-010-T03-S01]] — Project actions (DOI with catalog picker + feasibility reuse, datapackage, add-dataset)
	- [x] [[CF2-010-T03-S02]] — Instance actions + confirm screens for destructive commands
- [x] [[CF2-010-T04]] — Live output pane + testability *(stretch)* — done (S01 streaming pane + chip + cancel, `74c2af7`; S02 injected-connection tests + `-m "not live"` gate reconciled, `a38ba48`)
	- [x] [[CF2-010-T04-S01]] — Streaming output pane + exit-status surface
	- [x] [[CF2-010-T04-S02]] — Unit tests with injected connections + headless TUI tests

### Pulled in unplanned — Story [[CF2-012-transformation-registry]] — Transformation abstraction **→ [[FEAT-015]]**
> Pulled in on day 1: the linkml-map methodology is **added alongside** the bespoke engine (user decision: *extend, don't transform*), so both engines stay runnable and comparable — the evaluation harness (S05) is exactly the tool [[CF1-009-maDMP-remaining-mapping]] needs to verify mapping decisions. Registry base ([[CF2-012-T01]]/[[CF2-012-T02]]) merged as socket-rdmo PR #5 (`40e3d53`).

- [x] [[CF2-012-T01]] + [[CF2-012-T02]] — registry + TUI/CLI exposure — done (PR #5)
- [x] [[CF2-012-T03-S01]] — cost derivations, parity harness PASS (infrastructure `f0e54e7`)
- [x] [[CF2-012-T03-S02]] — `Transformation` ABC + bespoke engine #1 (socket-rdmo `5befbf9`)
- [x] [[CF2-012-T03-S03]] — linkml-map engine #2, cost parity 18/18 + synthetic units (socket-rdmo `22ac3ea` + `0f339ef`, parent `f01c5aa`)
- [x] [[CF2-012-T03-S04]] — runtime engine selection + parametrisation — done 2026-12-05 (`transform-run`, socket-rdmo `702ae61`, parent `0f09fba`)
- [x] [[CF2-012-T03-S05]] — headless evaluation harness (parity matrix + timing) — **the [[CF1-009-maDMP-remaining-mapping]] verification tool** — done (card done; superseded in practice by the five `verify_*.py` harnesses under `schema/transformations/answers__to__madmp/`, engine-equality semantics)
- [ ] [[CF2-012-T04]] — expose the registry in the edo-infra admin TUI *(stretch, pairs with [[CF2-010-admin-TUI]])*

### Pulled in unplanned (#2) — Story [[CF2-014-round-trip-RO-Crate]] — Round-trip RO-Crate **→ [[FEAT-018]]** *(branch `feat/roundtrip-ro-crate`; crate home `Artefacts/09_ROCrates/`)*
> Pulled in on user decision (re-plan): the reproducibility evidence layer for the [[CF2-013-mapping-TUI]] engine-comparison loop. Every round trip emits an RO-Crate carrying inputs (hashed), spec, engine parameters, outputs and verification evidence — reusing the test-harness components; the TUI consumes a crate and re-runs the recorded round trip for a loud `REPRODUCIBLE` / `NOT REPRODUCIBLE` verdict.

- [x] [[CF2-014-T01]] — RO-Crate profile + writer for round trips — done 2026-12-03, shipped in `v0.4.0`
	- [x] [[CF2-014-T01-S01]] — Define the crate profile + folder/naming convention (`09_ROCrates/README.md`)
	- [x] [[CF2-014-T01-S02]] — Implement the crate writer reusing the harness components
- [x] [[CF2-014-T02]] — TUI consumption: verify reproducibility from a crate — done 2026-12-03, shipped in `v0.4.0`
	- [x] [[CF2-014-T02-S01]] — Crate reader + re-execution verifier (loud verdict + diff)
	- [x] [[CF2-014-T02-S02]] — Crate browser screen: list, evidence pane, guided re-run
- [ ] [[CF2-014-T03]] — Emission on every round trip + docs/tests *(stretch — rolls to Sprint 3; partially delivered ahead of itself in `v0.4.2`: composer (`n` binding), zip emission and copyable output shipped 2026-12-04; auto-emission from the run/compare path + example crate + regression tests remain)*
	- [ ] [[CF2-014-T03-S01]] — Auto-emit from the run/compare path + store one example crate
	- [ ] [[CF2-014-T03-S02]] — Documentation + regression tests (reproducibility round-trip test)

### Rides the release (no sprint work)
- [x] [[FEAT-013]] / [[CF1-015-DOI-drop-in]] — DOI drop-in: merged (PR #3) and shipped in `v0.3.0`; released as part of R2 per the [[Release Plan]].

### Estimated velocity
> Single person ("@me"), full-time this week.

- **Committed cards in scope:** 4 Stories · 15 Tasks · 22 Subtasks *(re-plan adds [[CF2-014-round-trip-RO-Crate]]: +1 story, +3 tasks, +6 subtasks)*
- **Capacity:** ~5 working days (12-03 → 12-08; 12-02 is planning day)
- **Buffer for unplanned work (validator surprises, RDMO instance state):** ~0.5 day

---

### Compressed schedule — Thu 12-03 (pull-forward re-plan)
> Replaces the remaining rows of the daily plan below. Ordered, with exit signals.

| Order | Work | Exit signal |
|---|---|---|
| 1 | [[CF2-014-T01-S01]] — crate profile + folder/naming convention (`09_ROCrates/README.md`) | Profile documented; naming `YYYYMMDD-HHMMSS-<source>__to__<target>` fixed |
| 2 | [[CF2-014-T01-S02]] — crate writer (reuse harness components: seed loader, traceability structural checks, parity compare) | One crate written from the fixture round trip; inputs hashed, spec/params/outputs/evidence present |
| 3 | [[CF2-014-T02-S01]] — crate reader + re-execution verifier (loud `REPRODUCIBLE` / `NOT REPRODUCIBLE` + diff) | Verifier re-runs the recorded round trip from a moved crate; verdict + diff report |
| 4 | [[CF2-014-T02-S02]] — crate browser screen (list, evidence pane, guided re-run) reusing the TUI machinery ([[CF2-012-T02-S02]] registry screen, [[CF2-013-mapping-TUI]] run/compare screens) | Browser lists crates with verdicts; guided re-run works headless-tested |
| 5 | [[REL-004]] cut (checklist in the release card): merge PRs, sync submodule pointers, tag `v0.4.0`, CHANGELOGs, board/dashboard ✅ | `v0.4.0` tagged; [[REL-004]] → `shipped` ✅ done 2026-12-03 — plus unplanned patch `v0.4.2` cut 2026-12-04 (all five submodules harmonised, root released first then submodules, `REL_STATUS.md` verdict ready) |
| 6 | Board/dashboard reconciliation + sprint file closed (status → done, retrospective) | Sprint 2 `done` ✅ 2026-12-04; Sprint 3 planification same day — cut re-anchored: [[REL-005]] **Mon 2026-12-07** (user decision, pulled forward from Wed 12-16) |

**Constraints carried over:** [[CF2-014-T02]] depends on T01 (the verifier + browser consume the writer's crate format); reuse — never re-implement — the harness components; tests stay in the `-m "not live"` gate convention ([[CF2-010-T04-S02]]).

---

### Daily plan — original sequence (superseded by the compressed schedule above, 12-03)

| Day | Focus | Deliverable / exit signal |
|---|---|---|
| **Tue 12-02** | **Plan + open branches.** Activate the sprint; open `feat/madmp-export-complete` (socket-rdmo) and `feat/edo-infra-admin-tui` (infrastructure); start [[CF1-008-T01]] audit. | Branches open; T01-S01 audit notes |
| **Wed 12-03** | **Group 5 (costs) — pulled forward, done Tue 12-01 evening.** [[CF1-008-T02]] answered the 18 cost questions on project **#14** (re-imported Measurement_02; project #4 was lost in the instance rebuild); [[CF1-008-T03]] validated + closed gap #13. | `dmp/cost[0..17]` trace rows OK, IDENTICAL; Group 5 closed ✅ |
| **Thu 12-04** | **Group 6 triage + clusters a/b.** [[CF1-009-T01]] gap list + triage; [[CF1-009-T02]] decide dates/phases, storage/versioning. | Six-cluster decision table started; clusters a+b decided |
| **Fri 12-05** | **Clusters c–f + FEAT-011 scaffold.** [[CF1-009-T03]]/[[CF1-009-T04]] decisions; [[CF2-010-T01]] TUI scaffold + palette. | All six clusters decided; `edo-infra tui` launches with palette |
| **Mon 12-07** | **Apply mappings.** [[CF1-009-T05]] mapping edits + IDENTICAL verification ✅ done early (12-06, socket-rdmo `5d502ea` → PR #6 merged `87074ca`; gaps 49 → 3); [[CF2-010-T02]] questionary view ✅ done early (12-05, `eae7a83`) — if capacity allows, start the [[CF2-010-T03-S01]] stretch. | No unmapped gap remains; questionary list/preview/add/remove works from the TUI ✅ |
| **Tue 12-08** | **Stretch + cut prep + pull-in.** [[CF2-014-round-trip-RO-Crate]] T01 (profile + writer) then T02 (TUI consumption + verdict) — the re-plan commitment; [[CF2-010-T03]]/[[CF2-010-T04]] tail work if capacity allows; else roll. CHANGELOGs, REL-004 pre-flight, board/dashboard reconciliation. | [[CF2-014-T01]]+[[CF2-014-T02]] done or written roll notes; release ready |

**Dependency notes**
- [[CF1-009-T05]] (apply mappings) **cannot start** before the six cluster decisions (T02–T04); the validator gate (IDENTICAL, all rows OK) is the closing criterion for both stories.
- [[CF2-010-T02]] depends on [[CF2-010-T01]]; reuse — do **not** duplicate — the `rdmo_questionary_tui` machinery (package stays click-only; `textual` as extra/lazy import).
- [[FEAT-011]] work happens in `infrastructure`, [[FEAT-003]] in `socket-rdmo` — disjoint repos, so the two features can interleave without rebase conflicts.
- [[CF2-014-T01]] precedes [[CF2-014-T02]] (verifier + browser consume the writer's crate format). [[CF2-014-T03]] depends on [[CF2-013-T03]] (it hooks emission into the run/compare paths) — emission is therefore stretch; T01+T02 are self-contained on the fixture round trip.
- [[CF2-014-round-trip-RO-Crate]] reuses — never re-implements — the harness components (seed loader, traceability structural checks, parity compare) and the `TransformsScreen` TUI machinery.
- **Cut order (updated):** stretch first — 1. [[CF2-014-T03]] auto-emission → roll; 2. [[CF2-010-T04]] → basic output; 3. [[CF2-010-T03]] → roll to Sprint 3; [[FEAT-003]] is never cut. [[CF2-014-round-trip-RO-Crate]] T01+T02 sit at the same priority tier as [[CF2-013-T02]]/T03 (the R2 registry slice).

---

## 3 · Out of Scope / Deferred

- [ ] [[CF2-009-questionary-generation]] / [[FEAT-014]] schema-driven questionary generation — R4 ([[REL-006]])
- [ ] [[FEAT-012]] schema/term unification — R3 ([[REL-005]])
- [ ] [[CF2-002-maDMP-EDO]] maDMP-lightmodel internal data model — later sprint
- [ ] Project-level TUI niceties beyond [[CF2-010-T03]] scope (e.g. project editing) — not planned

**If scope is too large for the week, cut order (stretch first):**
1. [[CF2-010-T04]] output pane/testability niceties → ship the working TUI with basic output
2. [[CF2-010-T03]] project/instance views → roll to Sprint 3
3. [[CF2-010-T02]] → last resort: ship T01 only and document; [[FEAT-003]] is never cut — it is the R2 deliverable

---

## 4 · Risks & Dependencies

- **Risk:** two features in one week for one person — **Mitigation:** must-have = [[FEAT-003]]; FEAT-011 T01+T02 second; cut order above; slip rule per [[Release Plan]] — **Owner:** @me
- **Risk:** cost answers in project #4 may be incomplete/inconsistent (data quality, not code) — **Mitigation:** T02-S02's explicit `0` convention for decided-omitted items; document decisions in the card log — **Owner:** @me
- **Risk:** validator "IDENTICAL" gate fails on unrelated drift from the v0.3.0 pointer changes — **Mitigation:** re-baseline comparison right after T01-S02, before cluster work — **Owner:** @me
- **Depends on:** RDMO instance reachable (`infrastructure/Servers/rdmo-app`); maDMP exporter plugin installed; mapping spec `madmp-export.mapping.yaml` current
- **Visibility commitment:** each finished card updates its Activity Log the same day, so the [[EDO Dashboard]] *Sprint focus* shows live progress — that is part of the sprint goal.

---

## 5 · Daily / Stand-up Checkpoints
> Update while **active**. Keep the [[EDO Dashboard]] *Sprint focus* section as your live signal.

| Day | Date | Cards advanced | Blockers / notes |
|---|---|---|---|
| 1 | 12-02 | Sprint planned + activated; [[CF2-010-admin-TUI]] + T01–T04 (+S01/S02) cards created from [[FEAT-011]] decomposition; branches opened + pushed: `feat/madmp-export-complete` (socket-rdmo), `feat/edo-infra-admin-tui` (infrastructure); [[FEAT-003]]/[[FEAT-011]] → active. **Unplanned pull-in [[FEAT-015]]:** PR #5 merged (registry + exposure); [[CF2-012-T03-S01]] cost derivations + parity harness (infra `f0e54e7`); S02 ABC + bespoke engine (socket-rdmo `5befbf9`, parent `e31e6db`); re-plan of T03 (`6a76a9d`); S03 linkml-map engine + from_bundled + parity tests (socket-rdmo `22ac3ea`/`0f339ef`, parent `f01c5aa`); board-hygiene sweep (`d7f993e`) + dashboard boundary fix (`24d0877`) | [[FEAT-011]] not yet started — capacity moved to [[FEAT-015]]; cut order likely triggered |
| 2 | 12-03 | **Re-plan (pull-forward) decided:** sprint closes today; [[CF2-014-round-trip-RO-Crate]] T01+T02 + [[REL-004]] cut compressed into 12-03 (compressed schedule added); T03 rolls to Sprint 3; [[REL-004]] release date moved 12-09 → 12-03, cadence re-anchors at R3 (12-16); Sprint 3 to be planified against [[abstract_model_trees]] with TUI-component reuse | execution of the compressed schedule starts now |
| 3 | 12-04 | **Patch cut `v0.4.2`** (off-train, user decision): round-trip crate composer + zip + copyable output (socket-rdmo `0ddb2e0`/`087bea1`); canonical ontology models `schema/ontology/Models/madmp-edo.yaml` + merged pigeon-to-madmp mapping; `schema/crating` RO-Crate probe deliverable; rel-status TOOL-003/004 (harmonisation view + guarded gh release); FEAT-019 planning card; all five submodules tagged/released `v0.4.2`, vue-frontend `uplift` ff-merged to `main`; [[FEAT-019]] card created — **a round trip = transformation + inverse, lossless & structure-preserving (misunderstanding resolved)**; project diagnostics 25+4 → 0/0 (rel-status into uv workspace + pytest-asyncio dev group + test patches); vault/board/guide sync; [[REL-004]] → shipped; Sprint 2 closed | single-person release train executed end-to-end; next: Sprint 3 planification |
| 4 | 12-05 | [[CF2-012-T03]] **closed**: S04 runtime engine selection + parametrisation (socket-rdmo `702ae61`, parent `0f09fba`, suite 197); S05 headless evaluation harness `transform-eval` — parity matrix + timings, CV-equivalence semantics generalised from S01 (socket-rdmo `4e15c69`); S05/T03 cards → done, board Done lines added; diagnostics hygiene: all 65 pyright errors project-wide fixed (renderer `dmp: dict[str, Any]`, resolve_identifier None-guard, YAML-load isinstance narrowing in verify_cost/linkml/eval, linkml_runtime prefixes cast, fakes-import carve-outs), 0 errors / 0 warnings; TUI 209 + exporter 75 passed, verify_cost regression guard PASS. **Later that day — [[FEAT-011]]/[[CF2-010-T02]] done**: questionary management view reusing the FEAT-010 machinery (`questionary_view.py` + `QuestionaryScreen`/`PreviewScreen`, injectable connection, shared `tests/conftest.py`); 35 tests, pyright 0/0; infrastructure `eae7a83`, vault `6aac56a` | second sprint commitment (T01+T02) now met early — T03/T04 stretch remains |
| 5 | 12-07 | [[CF2-012-T04]] **implemented** (stretch): `edo-infra tui` — registry browser over the canonical roots (logic layer `admin_tui.py` + Textual `EdoAdminApp` in `admin_tui_app.py`, `--root` overrides, loud error rows, detail pane, `r`/`q` bindings, exit 2 when `rdmo_questionary_tui` missing); 22 tests incl. Textual pilot smoke, diagnostics 0/0; duplicate-discovery fix — fuseki-proto `inputs/trafos` copies symlinked to the canonical `schema/transformations` tree, newer dmp spec (P43–P47) synced back (parent), registry now 4 specs / 0 errors; T04 card + board done-lines + README `tui` command. **[[FEAT-011]] stretch completed**: T03-S01 `ProjectScreen` (DOI + catalog picker + feasibility, infrastructure `c3bd67f`), T04-S01 streaming output pane + cancel (`74c2af7`), T04-S02 offline test gate reconciled (`a38ba48`) — all four CF2-010 tasks done, suite 42, pyright 0/0 | [[FEAT-011]] scope fully delivered (T01–T04) — PR train next |
| 6 | 12-08 | | |

---

## 6 · End-of-Sprint Review / Retrospective
> Filled 2026-12-04 (review day moved to the patch-cut day; cut was pulled forward to 12-03).

- **Completed vs committed:** committed scope fully delivered — [[CF1-008-maDMP-cost-mapping]] ✅, [[CF1-009-maDMP-remaining-mapping]] ✅ (12-06), [[CF2-010-admin-TUI]] T01–T04 ✅ (stretch included), [[CF2-012-transformation-registry]] T01–T03+S05 ✅ (S04 12-05, T04 stretch 12-07), [[CF2-014-round-trip-RO-Crate]] T01+T02 ✅ — plus 2 unplanned pull-ins ([[FEAT-015]] registry, [[FEAT-018]]) and the `v0.4.2` patch cut (composer/zip/copy, canonical ontology, rel-status TOOL-003/004)
- **FEAT-003 Done-Means met?:** yes — Groups 5 & 6 closed, fresh UI export IDENTICAL, gap register 49 → 3
- **FEAT-011 shipped to which T-level:** T01–T04 (full scope, stretch included) — shipped in `v0.4.0`
- **What went well:** the cut-order discipline held under two unplanned pull-ins; harness reuse made [[CF2-014-round-trip-RO-Crate]] T01+T02 a same-day delivery; the single-person release train (tag → parent release → submodule releases → harmonisation report) ran end-to-end twice in two days; diagnostics hygiene kept at 0/0
- **What to improve (next sprint action):** auto-emission ([[CF2-014-T03]]) still hooks nothing into the run/compare paths — wire it instead of emitting only from the composer; the inverse-transformation question must be planned properly (**[[FEAT-019]]**: round trip = transformation + inverse, proving losslessness/structure preservation — the 2026-12-04 misunderstanding, captured as a feature card for a future sprint, no decomposition yet); keep `REL_STATUS.md` regenerated as part of every cut (it caught the vue-frontend drift)
- **Outstanding work carried to sprint 3:** [[CF2-014-T03]] (auto-emission + docs/tests); [[FEAT-019]] planification slot; registry-in-admin-TUI ([[CF2-012-T04]] delivered 12-07, so none left from [[FEAT-015]])

---

## References
- **Board:** [[Project Management Kanban]] · **Dashboard:** [[EDO Dashboard]] · **Guide:** [[Projecting Workflow Guide]] · **Release:** [[REL-004]] / [[Release Plan]]
- **Features:** [[FEAT-011]] · [[FEAT-003]] · [[FEAT-018]] (pull-in) · (rides release: [[FEAT-013]])
- **Working copies:** `infrastructure/edo_infra/src/edo_infra/` (FEAT-011), `components/socket-rdmo/` (FEAT-003)
- Observable: cards currently `in-progress` / `review` are surfaced live on the Dashboard (*Sprint focus*).
