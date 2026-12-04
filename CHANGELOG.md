# Changelog

All notable changes to the EDO umbrella repository are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/); versioning: SemVer.

## [0.4.3] - 2026-12-04

DDD refactoring train merged to `main` (Phases 0–3, all submodules) + reactive sockets.

### Changed
- **Command convention unified** — one distribution = one component = one command; interactive TUIs are subcommands, never `-tui` suffixed binaries. `components/socket-rdmo/rdmo-questionary-tui` is renamed to `components/socket-rdmo/rdmo-questionary` (distribution + command); the TUI is `rdmo-questionary tui`. The legacy `rdmo-questionary-tui` command is kept as a deprecated alias and will be removed in a later release. `rel-status` gains the `tui` subcommand (`rel-status-tui` stays as deprecated alias). Command map added to the root README.
- **DDD Phase 1 language alignment complete** — bus `schema_id` `madmp-lightmodel` → `madmp-edo` (breaking wire-contract change, declared in regimo-core); prototype mirror renamed `madmp-edo.yaml`; docs adopt the glossary; `*__to__internal` transformations already renamed `*__to__regimo`. Historical feasibility-study artefacts under `07_Fragments/scripts/dmp/` keep the old names as records. REF-002/REF-003 moved from `06_Tasks/` to `05_Cards/` (descriptive cards, like REF-001).
- **DDD refactoring merged to `main` in all 6 repos** (no-ff merge commits, no tags — tags stay with the release train): bounded contexts, pub/sub registry, Socket framework, Transformation aggregate + `TransformationVerified` event, notification registry, canonical ontology SSOT (`schema/ontology`), Fuseki prototype consolidation (`inputs/` promoted to `schema/ontology` + `prototype/`).

### Added
- **Reactive socket dispatch** (regimo-core): `Socket.handle(topic, payload)` dispatches incoming bus events to the ingest map's handler — loud on mis-wiring, transport-free; `Socket.handles()` fluent attachment pre-registration; declarative `socket-sms` identity in the communication model ([[CF1-016-T01]]).
- Vault: `CF1-016-T01` reactive-socket card + `CF1-016-T02` backlog decomposition (first consuming loop on `Socket.handle`); FEAT-004 retargeted to **Pigeon answers → maDMP statements (`madmp-edo`)**; Context Map/Kanban fold-ins.

## [0.4.2] - 2026-12-04

REL-004 patch cut (off-train): round-trip crate workbench + canonical ontology models.

### Added
- Choice-driven round-trip crate composer in the `rdmo-questionary-tui` (transformation/seed/destination by selection, live preview, crate browser, copyable result); round-trip crates are zipped on emission.
- `schema/crating` — RO-Crate 1.1 profile probe (ro-crate-java) as the project deliverable for crate validation.
- [[FEAT-019]] planning card: declarative forward + inverse transformations (lossless round trip).
- rel-status harmonisation view + guarded `gh` release action (TOOL-003/TOOL-004).

### Changed
- Single source of truth for the maDMP schema: `schema/ontology/Models/madmp-edo.yaml`; transformations reference the canonical path; discovery anchored at the monorepo root.

### Component releases
- All five submodules harmonised at `v0.4.2`: `socket-rdmo` (composer/zip), `regimo-ontology` (canonical models), `regimo-core`, `regimo-infrastructure`, `vue-frontend` (content-neutral, vue cut on `uplift`).

## [0.3.0] - 2026-12-02

R1 Foundation (REL-003) — the EDO questionary toolchain is usable end-to-end on a running RDMO.

### Added
- Questionary variants OEP, KIT/RADAR, Dublin-Core and Zenodo, each in a standardised per-variant folder (`schema/`, `xml/`, `rdmo_mapping.md`, `doi_mapping.yaml`), installable/removable on a running RDMO via `edo-infra install-pigeon-questionary` and the `rdmo-questionary-tui` (preview/add/remove/list, Textual TUI).
- DOI drop-in ([[FEAT-013]]): resolve a DOI, evaluate per-catalog feasibility and create an RDMO project with catalog-mapped answers — declarative `doi_mapping.yaml` per variant, TUI + CLI surface.
- [[FEAT-010]] Support the Datasteward Adapting RDMO — questionary variant restructuring, variant-scoped removal, live round-trip smoke tests.
- Scenario 1 (Pigeon selectable at Assay planning) verified in the UI; Scenario 2 (Dataset-by-DOI) delivered via [[FEAT-013]] in the same release.

### Component releases
- `socket-rdmo` v0.2.0 (questionary toolchain + DOI drop-in), `regimo-infrastructure` v0.3.0 (`edo_infra` src-layout package, `install-pigeon-questionary`, DOI fixtures); `regimo-core`, `vue-frontend`, `ontology` unchanged at v0.2.0/v0.1.0.

## [0.2.0] - 2026-11-23

The observable-bus release (CF1-012 + CF1-013).

### Added
- socket-ux databus REST bridge (`/api/v1/bus/*`: topics, messages, status, SSE events) backed by per-topic ring buffers (CF1-012).
- Cards [[CF1-012]] (observable bus — closed), [[CF1-013]] (no-demo-data UI — closed), [[CF2-008]] (semantic search & grouping over bus messages).

### Verified for this release
- Live chain through the Vite proxy: Kafka messages from a sync round visible in the UI tracker/Bus drawer; `sync.round` heartbeat on `edo.sync.v1` drives the last-sync chip.
- Empty-RDMO behaviour: engine forgets and wipes artifacts when RDMO is empty, aborts untouched when unreachable; UI shows faithful empty states.
- Test suites green: 45 socket-ux bridge tests, 34 core sync tests; `pnpm type-check`/`pnpm lint` clean.

### Component releases
- `regimo-core` v0.2.0, `regimo-infrastructure` v0.2.0, `vue-frontend` v0.2.0 (see their CHANGELOGs); `socket-rdmo` and `ontology` unchanged at v0.1.0.

## [0.1.0] - 2026-11-23

First umbrella release — first verified end-to-end chain.

### Added
- Umbrella repository pinning the component repositories as Git submodules: `schema/ontology`, `core`, `components/socket-rdmo`, `infrastructure`, `frontend/vue-frontend`.
- Root uv workspace and docker-compose orchestration (Kafka broker, semantic layer, Fuseki; restart policies).
- `projecting_spaces/` Obsidian vault: project cards (CF1–CF4, REV), kanban board, artefacts (models, methods, fragments).

### Verified for this release
- RDMO maDMP export (project 11 "Semantico", DOI-based) → regimo-core sync engine → Fuseki `/projects` graph (SHACL-conformant, 0 violations) → Kafka `edo.projects.v1` → RO-Crate with creator and funder.
- Test suites green: 53 exporter mock tests, 32 core tests; sync re-run digest-stable ("no changes").
