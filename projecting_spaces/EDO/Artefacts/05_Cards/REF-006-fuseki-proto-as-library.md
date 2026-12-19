---
id: "REF-006 — fuseki-proto as library: lifecycle, data and trip operations behind a public API"
type: task
priority: medium
assignee: "@me"
status: backlog
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2–4; facade first)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - library
  - fuseki
  - triplestore
  - refactoring
---

> **Trigger:** user decisions 2026-12-19 ([[Pigeon Context Map]] §9): "add cards to EDO where CLIs become libraries", "facade first", and Pigeon stays an out-of-band operator. Pigeon's Runtime Control and workflow views should call `fuseki-proto` as a library instead of shelling out to its CLI or parsing Click output.

# [[REF-006-fuseki-proto-as-library]] — `fuseki-proto` as library

## Business Context
> **As a** maintainer of Pigeon's Runtime Control context and workflow views
> **I want** `infrastructure/fuseki-proto/tool/src/fuseki_proto` to expose a stable, typed library API for Fuseki lifecycle and data operations and for the trip/transform helpers
> **So that** Pigeon can start/stop/backup/load/verify and read results in-process behind ports with structured results, while the Click CLI remains a thin wrapper and transformation logic stays in its engines/specs.

## Current state (verified 2026-12-19, code)
- `infrastructure/fuseki-proto/tool/src/fuseki_proto/cli.py`: Click group `cli` with `FusekiContext` and commands `start`, `stop`, `restart`, `status`, `ping`, `backup`, `list-backups`, `restore`, `load`, `wipe`; helpers `_run_compose`, `_clear`, `_upload_to`, `_seed_shapes`, `_confirm_wipe`, `_ts`; uses `click.echo` and `click.ClickException`.
- `docker.py`: compose invocation, container status, HTTP get/upload/update helpers.
- `trip.py`: transform/store/verify/run commands and helpers, including `shacl_validate`.
- `agnostic_trip.py`: `run_map`, `transform`, `linked_instance`, … .
- `ro_crate.py`: RO-Crate helpers.
- Stack definition is in root `docker-compose.yml`.

## Scope
1. Extract a public library API for **lifecycle and data operations** (`start`, `stop`, `restart`, `status`, `ping`, `backup`, `list_backups`, `restore`, `load`, `wipe`) with typed result dataclasses and typed exceptions (e.g. `FusekiProtoError`), independent of Click; `FusekiContext` configuration becomes constructible by callers (compose dir, service, dataset, port, credentials, backups dir).
2. Expose retrieval/verification helpers as libraries: status/ping results, container status, `shacl_validate`, `trip.py` and `agnostic_trip.py` operations (`run_map`, `transform`, `linked_instance`, …), `ro_crate.py` helpers — with structured results, not formatted strings.
3. Keep transformation logic in its engines/specs (`trip.py`, `agnostic_trip.py`, `ro_crate.py`); do not move semantics into Pigeon or CLI code.
4. Make `cli.py` a **thin Click wrapper**: parse options into `FusekiContext`, call the library, format output. Preserve existing command names, flags, confirmation behaviour (`--yes`), output and exit codes.
5. Document the public API in the tool README and add tests for the library API; preserve existing tests.
6. Pigeon side (related): Runtime Control and workflow views call this API when `fuseki-proto` is part of the stack. Pigeon remains out-of-band: it reads verdicts/evidence and never requires Fuseki to be running to start.
7. Out of scope: changing the Fuseki service definition, re-implementing transformation semantics, or making Pigeon a bus participant.

## Done Means…
- A documented, importable library API exists for Fuseki lifecycle/data operations and the trip/transform helpers Pigeon needs; importing it requires no Click and no CLI stdout parsing.
- Programmatic calls get typed results and typed exceptions; CLI output/exit codes and confirmation safeguards are preserved.
- `cli.py` is a thin wrapper over the library; existing tests plus new library-API tests are green.
- README documents the public API and its CLI mapping.
- Pigeon's Runtime Control adapter can start/stop/restart/status a Fuseki component and read verify/evidence results through this API.

## Notes / Decisions
- **Decision (2026-12-19):** facade first — Pigeon wraps authoritative tooling behind ports; process supervision stays out of Pigeon ([[Pigeon Context Map]] §7 Phase 2, §9 decision 5).
- **Decision (2026-12-19):** Pigeon is an out-of-band operator and runs independently of any EDO part ([[Pigeon Context Map]] §9 decision 4); reading Fuseki evidence is optional, not a startup requirement.
- **Decision (2026-12-19):** workflow verdicts/evidence are read, not recomputed in Pigeon (see [[Steward-Workflow-and-Pigeon]] §6).

## Traceability
- [[Pigeon Context Map]] §2 (Runtime Control; semantic core stays in EDO), §5 (steps 06–09 verify/evidence), §6, §7 Phase 2 & 4, §9 decisions 4 & 5 · [[Pigeon DDD]] §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§3.
- Sibling cards: [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]].
- EDO cards: [[CF2-006-RO-Crate]] · [[CF3-002-NovaCrate]] · [[CF2-012-transformation-registry]] · [[CF2-013-mapping-TUI]].
- Code: `infrastructure/fuseki-proto/tool/src/fuseki_proto/{cli,docker,trip,agnostic_trip,ro_crate}.py`, root `docker-compose.yml`.
