---
id: "REF-005 — rdmo-steward as library: exporters, variants, preview, seed and drop-in behind a public API"
type: task
priority: medium
assignee: "@me"
status: in-progress
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 2–3; facade first)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - library
  - rdmo-steward
  - exporter
  - refactoring
---

> **Trigger:** user decisions 2026-12-19 ([[Pigeon Context Map]] §9): `rdmo-steward exporters` is the single authority for exporter install/remove; "add cards to EDO where CLIs become libraries"; facade first; the Questionary Wizard lives on socket-ux. Pigeon's Exporter & Questionary Admin and Project Capture contexts should use `rdmo-steward` as a library.

# [[REF-005-rdmo-steward-as-library]] — `rdmo-steward` as library

## Business Context
> **As a** maintainer of Pigeon's Exporter & Questionary Admin and Project Capture contexts
> **I want** `components/socket-rdmo/rdmo-steward` to expose a stable, documented library API for exporters, questionary variants/preview and project seed/drop-in/creation
> **So that** Pigeon can invoke these capabilities in-process behind ports with structured results, while `rdmo-steward` stays the single exporter authority and its CLI becomes a thin wrapper.

## Current state (verified 2026-12-19, code)
- Package `components/socket-rdmo/rdmo-steward/src/rdmo_steward/`:
  - `exporters.py`: `ExporterSpec`, `discover_exporters()`, `get_exporter()`, `registration_lines()`, `is_installed()`, `write_registration()`, `strip_registration()`, `install_package()`, `verify()`, `install_exporter()`, `remove_exporter()`.
  - `variants.py`: `QuestionaryVariant`, `all_variants()`, `get_variant()`.
  - `preview.py`: `QuestionPreview`, `QuestionSetPreview`, `PagePreview`, `SectionPreview`, `CatalogPreview`, `preview_variant()`, `build_index()`.
  - `seed.py`: `SeedResult`, `seed_payload()`, `parse_seed()`, `seed_project()`.
  - `cli.py`: argparse `build_parser()` / `main()`; commands `cmd_list`, `cmd_add`, `cmd_remove`, `cmd_preview`, `cmd_drop_in`, `cmd_seed_project`, `cmd_transformations`, `cmd_exporters`, `cmd_tui`, `cmd_model_convert`, `cmd_model_tui`; commands print text and return ints.
  - Supporting modules: `dropin.py`, `feasibility.py`, `creation.py`, `rdmo_bridge.py`, `orm_ops.py`, `mapping_inspector.py`, `socket_wiring.py`, `transform_registry.py`, `transform_scaffold.py`, `transformation_preview.py`, `pattern_catalogue.py`, `pattern_interview.py`, `doi_plan.py`, `model_tui.py`, `rdmo_attributes_to_linkml.py`, `tui.py`.
- README documents the CLI: `rdmo-steward exporters list/install/remove`, `list`, `preview`, `add`, `remove`, `seed-project`, `drop-in`, `model convert|tui`.
- ACL constraint: RDMO Django ORM stays behind `rdmo_bridge.py` ([[REF-002-ACL-check]]); the library API must not leak Django imports into the outer-env import surface.

## Scope
1. Define/document the public library API for the capabilities Pigeon uses:
   - **Exporters (single authority):** `discover_exporters`, `get_exporter`, `install_exporter`, `remove_exporter`, `verify`, `is_installed` — structured `ExporterSpec` plus typed result/exception types instead of strings.
   - **Variants & preview:** `all_variants`, `get_variant`, `preview_variant` (dataclasses already present) as a documented stable API.
   - **Seed / drop-in / creation:** `seed_project` (`SeedResult`), `dropin`, `creation`, `feasibility` — structured results and errors; preserve idempotence and dry-run behaviour.
   - **Transformations / model:** `transform_registry`, `transform_scaffold`, `mapping_inspector`, `model convert|tui` entry points where clients need them.
2. Define typed exceptions (e.g. `RdmoStewardError` hierarchy) and result dataclasses; keep printing/formatting in `cli.py` and `tui.py`.
3. Keep `cli.py` thin: argparse parsing, call library, print. Preserve existing CLI commands, output contracts and exit codes.
4. Preserve the two-env ACL: no Django/`rdmo.*` imports in the outer-env surface; `tests/test_acl_boundary.py` stays green; any ORM access goes through `rdmo_bridge.py` payloads returning structured JSON.
5. **Authority:** `exporters` is the single authority for install/remove; Pigeon ([[REF-004-edo-infra-as-library]]) and `edo-infra install-exporter` delegate to this API. No second exporter implementation may remain.
6. Document the public API surface in `components/socket-rdmo/rdmo-steward/README.md` and add tests for the library API alongside the existing suite.
7. Out of scope: the **Questionary Wizard UX** — it lives on socket-ux (decision 2026-12-19), not in `rdmo-steward`.

## Done Means…
- A documented library API exists for exporters, variants/preview, seed/drop-in/creation and transform/model operations used by Pigeon; the CLI is a thin wrapper over it.
- Programmatic callers get typed results/errors; no CLI stdout parsing is needed; `cli.py` output and exit codes are preserved.
- `rdmo-steward exporters` remains the single exporter install/remove authority; `edo-infra install-exporter` delegates/retires.
- ACL boundary test (`test_acl_boundary.py`) and existing rdmo-steward tests stay green; new tests cover the library API.
- README documents the library API and its CLI mapping.

## Notes / Decisions
- **Decision (2026-12-19):** exporter install/remove authority = `rdmo-steward exporters` ([[Pigeon Context Map]] §9 decision 3).
- **Decision (2026-12-19):** facade first; CLI→library conversions tracked in REF cards ([[Pigeon Context Map]] §7 Phase 2, §9 decision 5).
- **Decision (2026-12-19):** Questionary Wizard lives on socket-ux; Pigeon reaches it only when socket-ux is present (§9 decision 7). Do not move wizard UX into `rdmo-steward`.
- Idempotence, dry-run, preview semantics and existing CLI text contracts must be preserved.

## Progress (2026-12-19)
- **Done:** most capability modules already expose library functions (`exporters.py`, `variants.py`, `preview.py`, `seed.py`, `dropin.py`, `creation.py`, `feasibility.py`); the `edo-infra install-exporter` redirect to `rdmo_steward.exporters` landed (infrastructure commit `1400b86`, see [[REF-004-edo-infra-as-library]]).
- **Still open:** scattered module-specific exception classes exist (`RdmoAttributesError`, `PatternCatalogueError`, `MappingInspectorError`, `ScaffoldError`, `PatternInterviewError`, `SpecError`, `TransformationPreviewError`) but there is no unified `RdmoStewardError` hierarchy; `README.md` does not yet document a public library API vs CLI mapping; `cli.py` still contains logic/printing; library-API tests not yet added. Done Means not yet met.

## Traceability
- [[Pigeon Context Map]] §2 (Exporter & Questionary Admin, Project Capture), §5 (steps 02, 06/07, 09), §6, §7 Phase 2–3, §9 decisions 3, 5, 7 · [[Pigeon DDD]] §1.2–1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§3.
- Sibling cards: [[REF-004-edo-infra-as-library]], [[REF-006-fuseki-proto-as-library]].
- EDO cards: [[REF-002-ACL-check]] · [[CF2-001-Pigeon-questionary]] · [[CF2-011-Pigeon-RDMO-mapping]] · [[CF2-013-mapping-TUI]] · [[CF1-015-DOI-drop-in]] · [[CF2-010-admin-TUI]].
- Code: `components/socket-rdmo/rdmo-steward/src/rdmo_steward/*`, `README.md`, `tests/test_acl_boundary.py`.
