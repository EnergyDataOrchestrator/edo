---
id: "CF2-014 — Round-trip RO-Crate: emit, consume and verify transformation reproducibility"
type: user-story
priority: high
assignee: "@me"
status: in-progress
feature: "[[FEAT-018]]"
epic: "[[CF2]]"
created: 2026-12-02
due: 08.12.2026
tags:
  - user-story
  - cf/2
---

> **Template:** User Story. A small slice of user-facing functionality deliverable within a single sprint. **Tasks/Subtasks live in their own cards** (not inline here) — see the **Tasks** section.

# [[CF2-014-round-trip-RO-Crate]] — Round-trip RO-Crate: emit, consume and verify transformation reproducibility

## Business Context
> **As a** researcher
> **I want to** have a round trip of a transformation in a self-sufficient RO-Crate
> **So that** I can reproduce the round trip and evaluate the qualitative aspects of the transformation

Every round trip — run a mapping spec with engine `bespoke` and/or `linkml-map` over the seed answers and compare the outputs ([[CF2-013-mapping-TUI]]) — is wrapped into an RO-Crate under `projecting_spaces/EDO/Artefacts/09_ROCrates/`. The crate is **self-sufficient** (inputs + spec + params + outputs + evidence) and its provenance is **executable**: the TUI consumes the crate and re-runs the recorded round trip to verify reproducibility.

## Acceptance Criteria
> Given/When/Then scenarios. Toggle checkboxes as they are met.

- [x] **Scenario:** a crate is emitted per round trip
	- **Given:** a round trip runs (harness or TUI run/compare over a spec + seed)
	- **When:** the run completes
	- **Then:** a uniquely named crate folder `YYYYMMDD-HHMMSS-<source>__to__<target>` exists under `Artefacts/09_ROCrates/`, containing inputs (hashed), spec, parameters, outputs and the verification evidence — done via `rdmo-questionary-tui roundtrip-crate` ([[CF2-014-T01-S02]]; auto-emission from the run/compare paths stays [[CF2-014-T03]] stretch)
- [x] **Scenario:** the crate is self-sufficient and reproducible
	- **Given:** a crate folder, copied/moved anywhere (no repo state assumed)
	- **When:** the re-execution verifier runs over it
	- **Then:** the recorded engines/parameters re-run from the crate's own inputs and spec, the fresh outputs match the recorded ones, and a loud verdict (`REPRODUCIBLE`) with a diff report is produced — or a loud, actionable failure (`NOT REPRODUCIBLE` + reason) — done, `verify_crate` + `crate-verify` ([[CF2-014-T02-S01]]), proven on a moved crate
- [x] **Scenario:** the TUI guides consumption and retrace
	- **Given:** crates exist under `09_ROCrates/`
	- **When:** the crate browser opens in the TUI
	- **Then:** crates are listed with verdict status, the evidence pane displays the recorded verification results (reusing the test harness components), and a guided action re-runs the round trip from the highlighted crate — done, `CrateBrowserScreen` (key `c` in the app, `v` = verify; [[CF2-014-T02-S02]])

## Technical Context & Resources
- **Feature / branch:** [[FEAT-018]] (`feat/roundtrip-ro-crate`)
- **Epic:** [[CF2]]
- **Files / repos affected:** `components/socket-rdmo/rdmo-questionary-tui/` (writer, verifier, TUI screens), `projecting_spaces/EDO/Artefacts/09_ROCrates/` (crate home)
- **References:** round-trip machinery of [[CF2-013-mapping-TUI]] (run/compare screens T03, `verify_m1_parity.py`, harnesses under `schema/transformations/answers__to__madmp/`); `traceability.py` structural checks; registry screen machinery ([[CF2-012-T02-S02]]); RO-Crate 1.1 minimal profile
- **Relationship:** supplies the trustworthy evidence layer for the [[CF2-013-mapping-TUI]] engine-comparison loop and later for [[FEAT-005]] (NovaCrate editing) and [[FEAT-017]] (spec evolution traceability)

## Tasks
> Tasks are separate cards (each visible on the board), linked here.

- [x] [[CF2-014-T01]] — RO-Crate profile + writer for round trips
	- [x] [[CF2-014-T01-S01]] — Define the crate profile + folder/naming convention (`09_ROCrates/README.md`)
	- [x] [[CF2-014-T01-S02]] — Implement the crate writer reusing the harness components
- [x] [[CF2-014-T02]] — TUI consumption: verify reproducibility from a crate
	- [x] [[CF2-014-T02-S01]] — Crate reader + re-execution verifier (loud verdict + diff)
	- [x] [[CF2-014-T02-S02]] — Crate browser screen: list, evidence pane, guided re-run
- [ ] [[CF2-014-T03]] — Emission on every round trip + docs/tests *(stretch)*
	- [ ] [[CF2-014-T03-S01]] — Auto-emit from the run/compare path + store one example crate
	- [ ] [[CF2-014-T03-S02]] — Documentation + regression tests (reproducibility round-trip test)

## Activity Log / Notes
- *2026-12-02:* Card created from the FEAT-018 decomposition; sprint 2 re-planned to include it (user decision: run within this sprint).
- *2026-12-03:* **T01+T02 done** (sprint pull-forward, compressed schedule): branch `feat/roundtrip-ro-crate` open (socket-rdmo); crate profile of record in `09_ROCrates/README.md`; writer/verifier in `roundtrip_crate.py` (reuses `transformation_run`, `transformation_eval`, exporter `validation`); CLI `roundtrip-crate` + `crate-verify`; `CrateBrowserScreen` (app key `c`, guided re-run `v`). Suite 243 passed (was 234); live smoke: emit → verify → REPRODUCIBLE. [[CF2-014-T03]] (auto-emission + example crate in the vault) stays stretch → Sprint 3 per cut order.
- *2026-12-19 — Status reconciliation:* T01/T02 + S01/S02 done; T03 + subtasks (stretch) remain open. Status normalised from `active` to `in-progress`.
