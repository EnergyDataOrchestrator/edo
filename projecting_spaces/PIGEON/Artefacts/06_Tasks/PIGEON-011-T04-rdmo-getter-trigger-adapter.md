---
id: "PIGEON-011-T04 — RDMO getter trigger adapter and bridge (authoritative regimo-core sync)"
type: task
priority: high
assignee: "@me"
status: backlog
story: "[[PIGEON-011-edo-bridge]]"
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2 — EDO Runtime Control follow-up)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pigeon/011
  - edo-bridge
  - rdmo
  - trigger
  - adapter
  - phase-2
---

> **Template:** Task. Concrete technical/design work required to complete [[PIGEON-011-edo-bridge]]. Runs in parallel with T02/T03/T05–T07 after T01; write scope is the RDMO trigger adapter, its one op script and its tests only.

# [[PIGEON-011-T04-rdmo-getter-trigger-adapter]] — RDMO getter trigger adapter and bridge

## Business Context
> **As a** data steward using the EDO Bridge screen or REST API
> **I want** a controlled button/action that triggers the authoritative RDMO pull and reports what changed and any errors
> **So that** I can refresh EDO from RDMO on demand through `regimo-core`'s own sync engine, instead of running CLI commands or duplicating RDMO access in Pigeon.

## Current state (verified 2026-12-19, code)
- Authoritative RDMO pull: `regimo-core sync` (`core/src/regimo_core/cli.py`), using `RDMOClient` (`core/src/regimo_core/lib/rdmo.py`; `DEFAULT_RDMO_URL = "http://localhost:8000"`, endpoints `/api/v1/projects/projects/` and `/api/v1/madmp/projects/{project_id}/`), the sync engine (`core/src/regimo_core/sync/{engine,state,events,transform,skolemize}.py`), and `FusekiStore` (`core/src/regimo_core/lib/fuseki.py`; default `http://localhost:3031`, dataset `projects`). `sync` writes Turtle artefacts, updates Fuseki and publishes change events on `edo.projects.v1` under `regimo-core`'s own configured behaviour.
- Terminology (verified 2026-12-19): no code symbol named `rdmo_getter` exists; this card treats **"RDMO getter"** as the authoritative RDMO pull/get capability (`regimo-core sync` / `RDMOClient`). Pigeon's existing read-only `RdmoApiPort` / `FetchProjectsUseCase` is a distinct client-side RDMO read and must not be conflated with it (if exposed in the UI, label it separately as read-only).
- T01 fixes `RdmoGetterTriggerPort.trigger()` → `RdmoGetterResult`, `TriggerRdmoGetterUseCase.execute()`, the shared `edobridge/edo_bridge_common.py` and the `rdmo_trigger_bridge.py sync` protocol; T04 must not modify T01 types/ports/shared files.

## Scope
1. **Python op script `src/main/resources/edobridge/rdmo_trigger_bridge.py`** (concatenated after `edo_bridge_common.py`, no `from __future__ import annotations`, one JSON object on stdout):
   - `sync [--once] [--edo-root DIR] [--rdmo-url URL] [--fuseki-url URL] [--dataset NAME] [--state-file PATH] [--artifacts-dir PATH]` delegates to the authoritative `regimo-core sync` tooling (invoking the installed/checkout CLI with configured settings; do not re-implement RDMO REST calls, transformations or Fuseki writes). The bridge always runs the one-shot form (`--once`) so a Pigeon action terminates.
   - Returns the T01 result shape: `created`, `updated`, `removed`, `skipped`, `errors`, `durationMs`, `command`, `output` summary; parse the authoritative structured result where available, otherwise map captured output truthfully without inventing counts.
   - Missing Python/EDO checkout or failing `regimo-core sync` → loud failure/unavailable; never report success on non-zero exit; redact tokens/passwords via the shared helper.
   - Any bus publication is `regimo-core`'s own configured behaviour; the bridge/Pigeon never joins the bus.
2. **Java adapter `infrastructure/edobridge/PythonBridgeRdmoGetterTriggerAdapter`** implementing `RdmoGetterTriggerPort`:
   - Builds the bridge command with T01 config (urls/dataset/state/artifacts, timeout, `edoRepoRoot`, secrets via environment only) and parses the result into `RdmoGetterResult`.
   - Maps absent tooling → `EdoBridgeUnavailableException`; non-zero/failed run → `EdoBridgeActionException` with loud message; malformed output/timeout → typed exception; partial errors surfaced in the result.
   - Clearly distinct from `RdmoApiPort`/`FetchProjectsUseCase`; no RDMO HTTP client or transformation logic added to Java.
3. **Tests:** adapter tests with a fake `ProcessRunner` covering successful sync summary, partial errors, non-zero exit, missing tooling, timeout, malformed JSON and secret redaction; Python bridge helper mapping test if the convention allows; no test requires real RDMO/Fuseki/Python. Keep existing suite green.

## Acceptance Criteria
- [ ] `rdmo_trigger_bridge.py` triggers the authoritative one-shot RDMO pull and returns a truthful structured summary (`created`/`updated`/`removed`/`skipped`/errors/duration/command).
- [ ] `PythonBridgeRdmoGetterTriggerAdapter` implements `RdmoGetterTriggerPort`, maps unknown/failed/unavailable cases loudly, and never duplicates RDMO/transformation/Fuseki logic.
- [ ] Pigeon never joins the Kafka bus; tokens/passwords are never logged.
- [ ] Adapter tests cover success/partial/non-zero/unavailable/timeout/malformed paths using fakes; full Pigeon suite green.
- [ ] Parallel contract maintained: no edits to T01 types/ports/shared `edo_bridge_common.py` or other task files; existing `RdmoApiPort`/`FetchProjectsUseCase` behaviour untouched.

## Subtasks
None — scoped as one card.

## Parent / Context
- **Story:** [[PIGEON-011-edo-bridge]]
- **Depends on:** [[PIGEON-011-T01-edo-bridge-contract-foundation]].
- **Feeds:** [[PIGEON-011-T06-edo-bridge-rest-api]], [[PIGEON-011-T07-edo-bridge-desktop-ui]], [[PIGEON-011-T08-docs-degradation-e2e]].

## Technical Context & Resources
- **Write scope:** `infrastructure/pigeon/src/main/resources/edobridge/rdmo_trigger_bridge.py`; `infrastructure/pigeon/src/main/java/edu/kit/iai/infrastructure/edobridge/PythonBridgeRdmoGetterTriggerAdapter.java` (and trigger-specific helper if needed); tests under `infrastructure/pigeon/src/test/java/edu/kit/iai/`.
- **References:** `core/src/regimo_core/cli.py` (`sync`), `core/src/regimo_core/lib/rdmo.py`, `core/src/regimo_core/lib/fuseki.py`, `core/src/regimo_core/sync/*`, `RdmoGetterTriggerPort`, `RdmoGetterResult`, `TriggerRdmoGetterUseCase`, `EdoBridgeSupport`, `edo_bridge_common.py`, `ProcessRunner`, `RdmoApiPort`/`FetchProjectsUseCase` (keep distinct).
- **Validation partner:** T05 Fuseki trigger shares the same bridge failure/redaction contract; T07 desktop shows the result summary.

## Activity Log / Notes
- *2026-12-19:* Card created in the parallel decomposition of [[PIGEON-011-edo-bridge]].
