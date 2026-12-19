---
id: "REF-004 — edo-infra as library: runtime and admin operations behind a public API (DDD facade first)"
type: task
priority: medium
assignee: "@me"
status: in-progress
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2; facade first)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - library
  - edo-infra
  - refactoring
---

> **Trigger:** user decisions 2026-12-19 ([[Pigeon Context Map]] §9): "add cards to EDO where CLIs become libraries", "facade first", and "`rdmo-steward exporters` is the single authority for exporter install/remove". Pigeon's target Runtime Control and Exporter Admin contexts should import `edo_infra` as a library instead of shelling out to its CLI or scraping display strings.

# [[REF-004-edo-infra-as-library]] — `edo-infra` as library

## Business Context
> **As a** maintainer of Pigeon's Runtime Control and Exporter Admin contexts
> **I want** `infrastructure/edo_infra` to expose a stable, typed library API for stack control and instance/admin operations
> **So that** Pigeon (and any other client) can invoke EDO operations in-process behind ports, without parsing CLI output, while the Click CLI stays a thin wrapper.

## Current state (verified 2026-12-19, code)
- Package layout: `infrastructure/edo_infra/src/edo_infra/` — `cli.py` (Click commands `tui`, `stack list/stop/start/restart`, …), `commands.py`, `stack.py` (`Component` dataclass, `discover()`, `find()`, `classify_container()`, `compose_target()`, `stop/start/restart()`, `_host_pids()`, `_compose()`), `instance.py`, `setup_instance.py`, `install_exporter.py`, `install_pigeon_questionary.py`, `install_questionary.py`, `create_project_from_doi.py`, `create_project_from_datapackage.py`, `reset_projects.py`, `add_dataset.py`, `write_columns_manifest.py`, `admin_tui.py`, `admin_tui_app.py`, `project_view.py`, `questionary_view.py`, `paths.py`.
- Library-ish functions already exist in `stack.py`, but the module raises `click.ClickException` and prints via `click.echo` from inside stack operations; other modules mix display and logic the same way. `stop/start/restart` return `str` display text.
- `install_exporter.py` duplicates exporter installation; it is superseded by the user decision of 2026-12-19.

## Scope
1. Define a public library API (module surface + documented types) for:
   - **Stack / Runtime:** `discover()`, `find()`, `start()`, `stop()`, `restart()`, status classification (`classify_container`, `compose_target`, host process info).
   - **Instance / set-up:** `instance`, `setup_instance`, questionary installation, project creation (DOI, data package), `reset_projects`, `add_dataset`, `write_columns_manifest` as needed by Pigeon.
   - **Admin views:** `admin_tui_app`, `project_view`, `questionary_view` data accessors where other callers use them.
2. Make results structured: typed result dataclasses / enums (component state, action outcome) and typed exceptions (`EdoInfraError` hierarchy) instead of display strings and `click.ClickException` for programmatic errors. Keep human-readable rendering in `cli.py` / the TUI.
3. Keep the Click CLI (`cli.py`) a **thin wrapper**: parse args, call library functions, format output.
4. **Retire/redirect `install_exporter.py`:** exporter install/remove authority is `rdmo-steward exporters` ([[REF-005-rdmo-steward-as-library]]); `edo-infra install-exporter` either delegates or is removed with references updated.
5. Document the public surface in `infrastructure/edo_infra/README.md` (public API vs internal) and add tests for the library API (not only the CLI).
6. Pigeon side (related): `RuntimePort` / `ExporterAdminPort` adapters call this API; Pigeon never inlines commands or parses CLI text.

## Done Means…
- A documented, importable `edo_infra` library API covers the operations Pigeon needs for runtime control, instance management and admin views; no `click` import is required to use it.
- Programmatic calls get structured results and typed exceptions; CLI output formatting stays in `cli.py` / `admin_tui*`.
- `install_exporter.py` is retired/redirected to `rdmo-steward exporters`; no duplicate exporter authority remains.
- CLI behaviour is preserved (smoke-checked) and tests cover the new library API.
- `infrastructure/edo_infra/README.md` documents the public API and its CLI mapping.

## Notes / Decisions
- **Decision (2026-12-19):** facade first — Pigeon wraps the existing authoritative tooling behind ports before any move of supervision into Pigeon ([[Pigeon Context Map]] §7 Phase 2, §9 decision 5).
- **Decision (2026-12-19):** exporter install/remove authority = `rdmo-steward exporters`; `edo-infra install-exporter` retires/redirects (§9 decision 3).
- Out of scope: moving process supervision into Pigeon, re-implementing Docker Compose logic, changing the stack definition in root `docker-compose.yml`.
- Keep `click` in the CLI layer only; tests should import the library directly.

## Progress (2026-12-19)
- **Done:** `infrastructure` commit `1400b86` (`feat(edo-infra): redirect install-exporter to rdmo-steward authority`): `edo_infra/install_exporter.py` is now a thin, deprecated redirect that delegates every action to the `rdmo_steward.exporters` library API — no second exporter installer implementation remains (`install_exporter.py` docstring records the authority decision).
- **Still open:** `edo_infra/stack.py` still imports `click` (`raise click.ClickException`, `click.echo`) — no `EdoInfraError` hierarchy or structured result types yet; `infrastructure/edo_infra/README.md` lacks a documented public API vs internal section; library-API tests not yet added. Done Means not yet met.

## Traceability
- [[Pigeon Context Map]] §2 (Runtime Control, Exporter Admin), §6 (present status), §7 Phase 2, §9 decisions 3 & 5 · [[Pigeon DDD]] §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§3.
- Sibling cards: [[REF-005-rdmo-steward-as-library]], [[REF-006-fuseki-proto-as-library]].
- EDO cards: [[CF1-011-edo-infra]], [[CF1-014-datasteward-TUI]], [[FEAT-011-edo-infra-admin-tui]].
- Code: `infrastructure/edo_infra/src/edo_infra/{cli,commands,stack,install_exporter,...}.py`.
