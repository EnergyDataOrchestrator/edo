---
id: "FEAT-018 — Round-Trip RO-Crate: Self-Sufficient Reproducible Provenance"
type: feature
status: active             # backlog | active | on-hold | done — T01+T02 shipped in v0.4.0, composer/zip/copy in v0.4.2; T03 (auto-emission) open
epic: "[[CF2]]"
branch: "feat/roundtrip-ro-crate"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-12-02
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-018 — Round-Trip RO-Crate: Self-Sufficient Reproducible Provenance

Every transformation **round trip** (run a mapping spec with one or both engines, compare/verify the outputs) produces an **RO-Crate** that is **self-sufficient**: it carries its inputs, the spec, the engine parameters, the outputs and the verification evidence — and the provenance inside it is **executable**: the TUI can consume the crate, re-run the round trip from its contents, and deliver a **reproducibility verdict**.

## Business Context
> **As a** researcher
> **I want to** have a round trip of a transformation in a self-sufficient RO-Crate
> **So that** I can reproduce the round trip and evaluate the qualitative aspects of the transformation

## What a crate contains (profile sketch)

| Entity | Content |
|---|---|
| Inputs | source answers/seed + both schemas, each with `sha256` + relative path |
| Spec | the mapping spec file(s) as run (bespoke and/or linkml-map), with hash |
| Context | engine(s), parameters (per-section assignment, repetitions), tool versions, host identity |
| Outputs | the produced maDMP document(s) (per engine), with hashes |
| Evidence | verification results (trace-matrix status, structural checks, parity diff) — the same components the tests use |
| Provenance | a re-executable recipe (command/params) — the crate describes *how it was made* so the TUI can make it again |

## Consumption & retraceability
- **Crate browser in the TUI** (reuses the [[FEAT-015]] registry screen machinery and the headless test components): list crates, display the evidence pane, guide a **re-run** with one binding.
- **Re-execution verifier:** reload inputs + spec from the crate, re-run the recorded engines/parameters, compare against the recorded outputs → loud `REPRODUCIBLE` / `NOT REPRODUCIBLE` verdict with a diff report.
- **Home:** `projecting_spaces/EDO/Artefacts/09_ROCrates/` — folder names structured and unique: `YYYYMMDD-HHMMSS-<source>__to__<target>`.

## Scope of this Feature

1. **Crate profile + writer** — define the minimal RO-Crate profile for round trips and implement the writer, reusing the existing harness components (seed loader, traceability structural checks, parity compare) instead of re-implementing them.
2. **TUI consumption** — crate browser + re-execution verifier in `rdmo-questionary-tui`, displaying the evidence and guiding the retrace.
3. **Emission everywhere** — every round trip (harness *and* TUI run/compare path, [[CF2-013-T03]]) emits a crate automatically; one stored example crate demonstrates the loop end-to-end.

## Constraints & Provenance

- Reuse, don't re-implement: the verification evidence comes from the same components the tests use (`traceability.py` structural checks, parity/trace harnesses under `schema/transformations/answers__to__madmp/`).
- The crate is **plain data** (JSON-LD + files) — no lock-in; readable without the TUI.
- Loud errors: a crate that cannot be re-executed must say *why* (missing input, hash mismatch, engine unavailable), never fail silently.

## Release

**Rides R2 `v0.4.0` — Wed 2026-12-09** ([[REL-004]]): pulled into Sprint 2 on user decision — the reproducibility evidence is exactly what the [[CF2-013-mapping-TUI]] engine-comparison work needs to be trustworthy. Scope is T01+T02 first; T03 (auto-emission) is stretch.

## Work Items

| Story                                                    | Tasks                                                                                                                                                                                           |
| -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [[CF2-014-round-trip-RO-Crate]] — Round-trip RO-Crate: emit, consume, verify | [[CF2-014-T01]] crate profile + writer (+S01/S02) · [[CF2-014-T02]] TUI consumption + reproducibility verdict (+S01/S02) · [[CF2-014-T03]] emission on every round trip + docs/tests (+S01/S02) |

## Activity Log / Notes
- *2026-12-04:* Composer (`n` binding), zip emission and copyable output shipped in the `v0.4.2` patch cut; [[CF2-014-T03]] remains open for auto-emission on every round-trip path.
