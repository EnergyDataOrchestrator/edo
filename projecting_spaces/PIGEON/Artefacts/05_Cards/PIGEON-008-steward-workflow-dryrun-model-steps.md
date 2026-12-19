---
id: "PIGEON-008 — Steward Workflow panels, dry-run, verify and model steps: 01, 03–08, 12 (Phase 3)"
type: task
priority: medium
assignee: "@me"
status: backlog
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - workflow
  - verify
  - phase-3
---

> **Trigger:** [[Pigeon Context Map]] §7 Phase 3 — after the first slice, add the dry-run/verify steps (06/07), linkage (08), SMS (03), model views (04/05), step 01 and instantiate the high-level second journey (12). Logic exists in `rdmo-steward` and `fuseki-proto`; Pigeon shows state and delegates.

# [[PIGEON-008-steward-workflow-dryrun-model-steps]] — Steward Workflow panels, dry-run, verify and model steps (Phase 3)

## Business Context
> **As a** data steward
> **I want** step panels for the semantic and model steps (01, 03–08, 12) that show state, reason, artefacts and EDO verdicts, and let me trigger dry-runs/verification
> **So that** the full feasibility workflow is operable in Pigeon while transformation semantics and schema authoring remain in the EDO/schema contexts.

## Current state (verified 2026-12-19, code)
- No step panels. Capability logic exists in:
  - `components/socket-rdmo/rdmo-steward/src/rdmo_steward/`: `preview.py` (`preview_variant`), `mapping_inspector.py`, `transformation_preview.py`, `transform_registry.py`, `transform_scaffold.py`, `feasibility.py`, `pattern_catalogue.py`, `pattern_interview.py`, `model_tui.py`, `rdmo_attributes_to_linkml.py`; CLI commands `preview`, `seed-project`, `drop-in`, `model convert|tui`.
  - `infrastructure/fuseki-proto/tool/src/fuseki_proto/`: `trip.py` (`shacl_validate`), `agnostic_trip.py` (`run_map`, `transform`, `linked_instance`), `ro_crate.py`.
  - Schema/model artefacts under `schema/` (source models, transformations, target models), fragments 03–08 and 12 under `projecting_spaces/EDO/Artefacts/07_Fragments/`.
- Remaining open workflow inputs in [[Steward-Workflow-and-Pigeon]] §6: entry step (01 vs 02), high-level artefacts, gate verification source, questionary variant per journey, authoring vs viewing for steps 03–05.
- EDO-side dependencies for these steps are tracked in [[Pigeon-EDO-Dependencies]]: missing SMS declarative map ([[REF-008-sms-to-regimo-declarative-map]]), missing `rdmo__to__madmp` map + parity gate ([[REF-009-rdmo-to-madmp-map-parity]]), missing PID resolvers for enrichment ([[REF-010-pid-resolvers-socket-enrichment]]); library conversions [[REF-005-rdmo-steward-as-library]] / [[REF-006-fuseki-proto-as-library]].

## Scope
1. **Step 01 · Definition:** link/create the definition note (vault path) as the first artefact; confirm with the user whether a journey starts at 01 or 02 before marking it a gate.
2. **Steps 06/07 · Transformations and LinkML map:** dry-run/verify panels delegating to `rdmo-steward` (`preview`, `mapping_inspector`, `transformation_preview`, `transform_registry`) and/or `fuseki-proto` (`run_map`, `shacl_validate`); display the EDO verdict as evidence (read, never recomputed). DSL/dry-run results and verdict source paths are shown.
3. **Step 08 · Link DMP and SMS:** panel showing the linked DMP/SMS artefacts and linkage evidence.
4. **Steps 03 SMS description and 04/05 internal format & LinkML schemas:** view-and-link surface for the schema/model paths; authoring stays in the schema repository (editing only if the schema context exposes a safe surface — confirm with the user). Show variants/columns where the pigeon OEP variant applies.
5. **Step 12 · High-level repeat:** instantiate a second journey (`HL`) using the model from [[PIGEON-006-steward-workflow-model]], linking its low-level journeys; distinct artefact set.
6. **Evidence in the journey note** per decision 12; state + reason from the model.
7. **Tests.** Fixture-based tests for step-state derivation and panel view-models; dry-run/verify delegation tested against stubs.

## Done Means…
- Panels for 01, 03–08 and 12 show state + reason + artefacts + evidence, and trigger dry-run/verify through the authorities.
- Verdicts are read from EDO/schema tooling and displayed, never recomputed in Pigeon.
- Step 12 instantiates a high-level journey with linked low-level journeys.
- Remaining workflow open points that block a panel are confirmed with the user or explicitly left open.
- Tests green; docs updated.

## Notes / Decisions
- **Decision (2026-12-19):** Pigeon is an out-of-band operator; it reads registries/verdicts/evidence and invokes authoritative tooling ([[Pigeon Context Map]] §9 decision 4).
- **Decision (2026-12-19):** facade first — use the library APIs when [[REF-005-rdmo-steward-as-library]] / [[REF-006-fuseki-proto-as-library]] land; no transformation logic in Pigeon ([[Pigeon Context Map]] §9 decision 5).
- **Decision (2026-12-19):** Journey record shape per [[Pigeon Context Map]] §9 decision 12.
- **Still open (confirm with user):** entry step 01 vs 02; high-level artefacts; gate verification source; questionary variant per journey; authoring vs viewing for steps 03–05 ([[Steward-Workflow-and-Pigeon]] §6).
- **Scope relationship (2026-12-19):** the mid-way transformation slice ([[Transformations-and-Pigeon]]) delivers registry/provenance/verification/ways-demo and the step 06/07 state provider ([[PIGEON-006-T01-transformation-registry-facade]] … [[PIGEON-006-T06-transformation-desktop-cockpit]]). Scope item 2's dry-run/verify panels **consume** those use cases/provider and add the SHACL/graph dry-runs (`fuseki-proto` `run_map` / `shacl_validate`); they do not duplicate transformation management.

## Traceability
- [[Pigeon Context Map]] §2 (Steward Workflow; contexts 2–4), §5 (steps 01, 03–08, 12), §7 Phase 3, §9 decisions 4, 5, 12 · [[Pigeon DDD]] §1.4, §3 · [[Steward-Workflow-and-Pigeon]] §2–§4, §6.
- EDO cards: [[REF-005-rdmo-steward-as-library]] · [[REF-006-fuseki-proto-as-library]] · [[REF-008-sms-to-regimo-declarative-map]] · [[REF-009-rdmo-to-madmp-map-parity]] · [[REF-010-pid-resolvers-socket-enrichment]] · [[CF2-011-Pigeon-RDMO-mapping]] · [[CF2-012-transformation-registry]] · [[CF2-013-mapping-TUI]].
- [[Pigeon-EDO-Dependencies]] §2 (steps 01, 03–08, 12), §5.
- Related cards: [[PIGEON-006-steward-workflow-model]], [[PIGEON-007-steward-workflow-first-slice]], [[PIGEON-003-runtime-control-facade]], [[PIGEON-004-edo-status-socket-observability]], [[Transformations-and-Pigeon]].
- Transformation slice tasks (supply the step 06/07 management + state provider): [[PIGEON-006-T01-transformation-registry-facade]], [[PIGEON-006-T02-transformation-detail-provenance]], [[PIGEON-006-T03-transformation-verification-evidence]], [[PIGEON-006-T04-three-transformation-ways-demo]], [[PIGEON-006-T05-step-06-07-state-evidence-provider]], [[PIGEON-006-T06-transformation-desktop-cockpit]].
- Code: `components/socket-rdmo/rdmo-steward/src/rdmo_steward/{preview,mapping_inspector,transformation_preview,transform_registry,transform_scaffold,feasibility,pattern_catalogue,pattern_interview,model_tui,rdmo_attributes_to_linkml}.py`, `infrastructure/fuseki-proto/tool/src/fuseki_proto/{trip,agnostic_trip,ro_crate}.py`, `schema/**`.
