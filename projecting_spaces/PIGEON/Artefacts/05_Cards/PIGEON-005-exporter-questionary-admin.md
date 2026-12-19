---
id: "PIGEON-005 — Exporter & Questionary Admin facade: single authority via rdmo-steward exporters (Phase 2)"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2; facade first)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - exporter
  - rdmo
  - facade
  - phase-2
---

> **Trigger:** user directive 2026-12-19 — Pigeon manages/installs/removes RDMO exporters and questionaries; decision 3 (`rdmo-steward exporters` is the single authority; `edo-infra install-exporter` retires/redirects) and decision 7 (Questionary Wizard lives on socket-ux). Pigeon's Exporter & Questionary Admin context has no code yet.

# [[PIGEON-005-exporter-questionary-admin]] — Exporter & Questionary Admin facade (Phase 2)

## Business Context
> **As a** data steward working in Pigeon
> **I want** to see, install, remove and verify RDMO exporters and inspect pigeon questionary variants from one Pigeon panel
> **So that** the DMP/questionary setup for the feasibility workflow is operable in the cockpit while `rdmo-steward` stays the single authority.

## Current state (verified 2026-12-19, code)
- Nothing in Pigeon's Exporter & Questionary Admin context.
- `components/socket-rdmo/rdmo-steward/src/rdmo_steward/`:
  - `exporters.py`: `ExporterSpec`, `discover_exporters()`, `get_exporter()`, `is_installed()`, `write_registration()`, `strip_registration()`, `install_exporter()`, `remove_exporter()`, `verify()`.
  - `variants.py`: `QuestionaryVariant`, `all_variants()`, `get_variant()`; `preview.py`: `preview_variant()` and preview dataclasses.
  - `seed.py`: `seed_project()`/`SeedResult`; `dropin.py`, `creation.py`, `feasibility.py`; `cli.py` argparse commands `exporters`, `list`, `preview`, `add`, `remove`, `seed-project`, `drop-in`, `model convert|tui`.
- `infrastructure/edo_infra/src/edo_infra/`: `install_exporter.py` (to retire/redirect), `install_pigeon_questionary.py`, `install_questionary.py`.
- Pigeon variants live in `schema/source_models/pigeon/variants/` (`oep`, `kit`, `dublin-core`, `zenodo`).
- ACL: RDMO Django ORM stays behind `rdmo_bridge.py` ([[REF-002-ACL-check]]).

## Scope
1. **`ExporterAdminPort` in Pigeon** (`application/ports`): list exporters with install/verify state, install, remove, verify; list pigeon variants and preview a variant; project seed/drop-in operations needed by the steward workflow; typed results and typed exceptions (`ExporterAdminException`).
2. **Adapter, facade first.** Delegate to `rdmo-steward`'s library API when [[REF-005-rdmo-steward-as-library]] lands; until then invoke its CLI without scraping display text. No second exporter installation implementation; `edo-infra install-exporter` is retired or redirected to the single authority.
3. **Surfaces.** Desktop admin panel and REST endpoints `GET /api/v1/exporters`, `POST /api/v1/exporters/{id}/install|remove`, `GET /api/v1/variants`, `GET /api/v1/variants/{id}/preview` (same problem-details/auth rules as [[Pigeon Context Map]] §9 decision 13).
4. **No wizard UX here.** The Questionary Wizard lives on socket-ux and is reached as an embedded UI when socket-ux is present ([[PIGEON-009-embedded-questionary-wizard]]); `rdmo-steward`/Pigeon do not re-implement wizard UX.
5. **Degradation.** With RDMO down, admin views show unavailable state and actions fail explicitly; Pigeon still starts.
6. **Tests.** Adapter tests with fixtures; use-case and REST contract tests; ACL boundary unaffected.

## Done Means…
- Pigeon lists/installs/removes/verifies exporters and previews variants through `rdmo-steward`, with structured results.
- `rdmo-steward exporters` remains the single authority; no duplicate exporter installer remains.
- Desktop and REST expose the same use cases; absence of RDMO is handled explicitly.
- Tests green; README/docs updated.

## Notes / Decisions
- **Decision (2026-12-19):** exporter install/remove authority = `rdmo-steward exporters`; `edo-infra install-exporter` retires/redirects ([[Pigeon Context Map]] §9 decision 3).
- **Decision (2026-12-19):** facade first; CLI→library conversions tracked in [[REF-004-edo-infra-as-library]], [[REF-005-rdmo-steward-as-library]] ([[Pigeon Context Map]] §7 Phase 2, §9 decision 5).
- **Decision (2026-12-19):** Questionary Wizard lives on socket-ux; Pigeon embeds it only when socket-ux is present ([[Pigeon Context Map]] §9 decisions 7 & 10).
- **Decision (2026-12-19):** Pigeon is out-of-band and independent of any EDO part ([[Pigeon Context Map]] §9 decision 4).

## Outcome (2026-12-19)
- Delivered in `infrastructure/pigeon` at commit `71a4f6f`: `ExporterAdminPort` + typed `ExporterAdminException` hierarchy; use cases `ListExportersUseCase`, `InstallExporterUseCase`, `RemoveExporterUseCase`, `VerifyExporterUseCase`, `ListVariantsUseCase`, `PreviewVariantUseCase`, `SeedProjectUseCase`, `DropInUseCase`; adapter `PythonBridgeExporterAdminAdapter` backed by `resources/exporters/rdmo_steward_bridge.py`; `ExporterApiController` (`GET /api/v1/exporters`, `POST /api/v1/exporters/{id}/install|remove`) and `VariantApiController` (`GET /api/v1/variants`, `GET /api/v1/variants/{id}/preview`); desktop `ExporterAdminPanelModel`, `ExporterAdminView`, `ExporterAdminDialog`, `LucideIconLoader` with `resources/icons/lucide/` and its `README.md`; Questionary Wizard UX left on socket-ux (not implemented here). Tests: `ExporterAdminUseCasesTest`, `PythonBridgeExporterAdminAdapterTest`, `ExporterApiIntegrationTest`, `VariantApiIntegrationTest`, `ExporterAdminPanelModelTest`, `ExporterAdminViewTest`, `LucideIconLoaderTest`.

## Traceability
- [[Pigeon Context Map]] §2 (context 3 Exporter & Questionary Admin, context 4 Project Capture), §5 (step 02), §6, §7 Phase 2, §9 decisions 3, 4, 5, 7, 10 · [[Pigeon DDD]] §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§3.
- EDO cards: [[REF-005-rdmo-steward-as-library]] · [[REF-004-edo-infra-as-library]] · [[REF-002-ACL-check]] · [[CF2-001-Pigeon-questionary]] · [[CF2-011-Pigeon-RDMO-mapping]] · [[CF2-010-admin-TUI]] · [[CF1-015-DOI-drop-in]].
- Related cards: [[PIGEON-003-runtime-control-facade]], [[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-009-embedded-questionary-wizard]].
- Code: `components/socket-rdmo/rdmo-steward/src/rdmo_steward/*`, `infrastructure/edo_infra/src/edo_infra/{install_exporter,install_pigeon_questionary,install_questionary}.py`, `schema/source_models/pigeon/variants/`.
