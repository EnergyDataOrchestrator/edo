---
id: "FEAT-014 — Schema-Driven Questionary Generation"
type: feature
status: backlog             # backlog | active | on-hold | done
epic: "[[CF2]]"
branch: "feat/schema-questionary-generation"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-12-01
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-014 — Schema-Driven Questionary Generation

Generate (parts of) the per-variant questionary artifacts **from the target platform schema** instead of hand-authoring them. Today, every variant under `pigeon-questionary/<variant>/` is hand-derived: the RDMO domain attributes/options XML (`xml/`), the catalog/section structure, the prose mapping (`rdmo_mapping.md`) and the DOI mapping (`doi_mapping.yaml`). This feature makes the **schema the single source of truth**: from `schema/` (XSD, JSON Schema or LinkML), a generator derives the RDMO attribute tree, the option sets for enumerations, the mandatory-flag documentation and the `rdmo_mapping.md` skeleton — so a new platform catalog starts as a generated draft that the datasteward refines, not as a blank page.

This is the follow-up capability to [[FEAT-012]] Schema Unification and Term Linking: unification creates the shared term layer; generation uses it so that every unified schema can be *served as an RDMO questionary* without re-authoring.

## Business Context
> **As a** datasteward
> **I want to** point the tooling at a platform schema (e.g. OEP, RADAR, Zenodo, Dublin-Core) and get a draft RDMO questionary (attributes, options, catalog skeleton, mapping documentation, DOI-mapping skeleton) generated from it
> **So that** supporting a new publication target stops being days of hand-crafted XML and stays consistent with the schema whenever the schema evolves

## Git Branch
- **Branch name:** `feat/schema-questionary-generation`
- **Base:** `main` (in `components/socket-rdmo`, submodule; parent gets a pointer bump)
- When committed/merged, delete or archive the branch per the workflow guide.

## User Stories
The Stories that make up this Feature. Each is a card in `Artefacts/05_Cards/`.

- [ ] [[CF2-009-questionary-generation]] — Generate RDMO questionary artifacts from a platform schema

## Done Means…
This Feature is complete when the [[CF2-009-questionary-generation]] story (and its Task/Subtask cards) are done, merged on `feat/schema-questionary-generation`, and a datasteward can run the generator on at least one existing variant's schema (e.g. `kit/schema/RadarElements.xsd`) and obtain artifacts that match — or plausibly improve on — the hand-authored ones (`xml/`, `rdmo_mapping.md`, `doi_mapping.yaml` skeleton), round-tripped through the existing `rdmo-questionary-tui add/preview` machinery onto a running RDMO instance.

## Notes / Decisions
- **Not a linkml-map (yet).** The schema→RDMO-domain direction has no LinkML counterpart for RDMO's catalog structure (pages, question sets, mandatory flags, value types, help texts). The generator is therefore a purpose-built transformation over the schema + a catalog-structure template. LinkML maps stay the planned mechanism for the *publishing* direction ([[FEAT-008]]: internal format → OEP). If the schemas are later unified as LinkML ([[FEAT-012]]), the generator's input layer can be swapped to linkml-maps without changing the RDMO-side emitter.
- **What is generated vs. what stays authored:**
  - *generated:* attribute tree (schema elements → `domain/<path>` attributes, respecting the EDO namespace), option sets from enumerations/restricted values, `rdmo_mapping.md` skeleton (element → attribute table), `doi_mapping.yaml` skeleton (intent → attribute suggestions), mandatory flags as question `mandatory` attributes.
  - *authored (template + steward refinement):* section/page/question wording, catalog structure, pedagogical help texts, intentional non-mappings (documented `note:` entries).
- **Idempotent + diffable:** generation must be re-runnable when the schema changes and produce a diff the steward can review — never silently overwrite hand refinements (same philosophy as the drop-in's no-fabrication and the TUI's no-silent-overwrite).
- **Reuses the proven pipeline:** output lands in the standard per-variant folder structure, so `rdmo-questionary-tui preview / add / remove` and the DOI drop-in work on generated catalogs unchanged.
- Filed under [[CF2]] — "present information in a standardised and suitable format" applies to the *questionary authoring* itself: the schema is the standardised source, the questionary the derived presentation.

## Activity Log / Notes (Feature)
- *2026-12-01:* Feature requested by the user after the architecture review of FEAT-013/CF1-015 ("starting from the oep/kit/zenodo schema we could *generate* a questionary…"). Card created; story [[CF2-009-questionary-generation]] opened. Status: backlog — natural follow-up to [[FEAT-012]] on the release train (candidate R4 / [[REL-006]], to be confirmed at sprint planning).
