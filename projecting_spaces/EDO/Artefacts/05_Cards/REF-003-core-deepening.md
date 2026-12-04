---
id: "REF-003 — Core deepening: Transformation aggregate, domain events, notification registry (DDD Phase 3)"
type: task
priority: high
assignee: "@me"
status: done
epic: "DDD refactoring (Context Map §5, Phase 3)"
created: 2026-12-04
due: 05.12.2026
tags:
  - task
  - ddd
  - domain-model
  - transformation
  - bus
---

> **Trigger:** Context Map §5, Phase 3 (core deepening) — *"Aggregates: `Transformation` (spec + verify status + provenance), `Socket` (identity + maps + subscriptions); domain events on the bus; notification registry (DMP first)."* Materialised 2026-12-04; **94 core tests + 281 rdmo-questionary tests green**; end-to-end smoke verified (crate → verify → board shows `parity-identical` + `reproducible: true`).

# [[REF-003-core-deepening]] — Core deepening: `Transformation` aggregate, domain events, notification registry

## Business Context
> **As a** maintainer of the regimo-core shared kernel
> **I want** the semantic layer to model transformations, sockets and notifications as first-class domain objects with loud invariants and bus-native events
> **So that** every bounded context (and the human via socket-ux) shares one verified vocabulary for *what a transformation is, whether it is lossless, and who gets told about it* — instead of ad-hoc dicts passed between drivers.

## What was materialised (all in `core/src/regimo_core/`)

| Unit | File | Language & invariants |
|---|---|---|
| **Transformation aggregate** | `domain.py` | Key invariant `<source>__to__<target>` (`TransformationInvariantError`); `VerifyStatus` enum (`UNVERIFIED` / `PARITY_IDENTICAL` / `PARITY_DEVIATIONS`); `VerifyProvenance` frozen value object; **status is derived from the last provenance, never stored**; `record_roundtrip()` / `record_reexecution()` are loud (use `dataclasses.replace`, no silent field assignment) |
| **Domain event** | `domain_events.py` | `TransformationVerified` on topic `edo.transformations.v1` (declared in the pub/sub registry — `SCHEMA_ID` derived from the registry, single source of truth); best-effort publisher (bus-down degrades to local, never blocks a verify) |
| **Notification registry** | `notifications.py` | `NotificationRegistry` + `NotificationSpec` (`schema_id` + topic). DMP first: `madmp-lightmodel` on `edo.dmp.v1`; extensible for ORCID etc. Distinct from the pub/sub registry: the notification registry answers *what may be announced and how*, the pub/sub registry answers *who talks to whom* |
| **Socket lifecycle** | `socket.py` | `State.DECLARED → REGISTERED` lifecycle, `subscriptions()`, `assert_registered()` (loud), `registry` property — the Socket aggregate completes Phase 3's aggregate pair alongside `Transformation` |

First consumer in socket-rdmo (`2bf110c`'s predecessor `ab08668`):

| Unit | File | What it does |
|---|---|---|
| **Transformation board** | `components/socket-rdmo/rdmo-questionary/src/rdmo_questionary/roundtrip_crate.py` → `transformation_board(crate_home)` | Folds every round-trip crate's `provenance/recipe.json` **plus `data/evidence/parity.json`** into `Transformation` aggregates — the verdict lives in the evidence, never in the recipe; re-execution state is read from `provenance/verification.json` |
| **Verification persistence** | `cli.py::cmd_crate_verify` | Persists `provenance/verification.json` (`{"verdict", "crate", "reasons", "deviation_count"}`) so the board folds re-executions, not just emissions |

## Registry additions
- `edo.transformations.v1` declared in the communication model; `socket-ux` subscribes to all four `edo.*` topics.

## Verdict
Phase 3 code is complete: the semantic layer now owns an aggregate pair (`Transformation`, `Socket`), a bus-native event for verification, and a notification registry with DMP as first citizen. **Vault traceability updated in Context Map §5/§6 (2026-12-04).**

## Follow-ups
- The `Transformation` aggregate currently has no CLI/TUI surface in core — a future `regimo-core transformations` inspection command could reuse `transformation_board`'s folding logic (candidate, not planned).
- ~~`madmp-lightmodel` `schema_id` rename~~ — **done 2026-12-04 (Phase 1)**: the bus `schema_id` is now `madmp-edo` (registry, notifications, tests, vue-frontend contract).
