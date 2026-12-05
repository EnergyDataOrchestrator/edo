---
id: "CF3-001 — Supported mapping editing: a data steward applies the Pattern Catalogue patterns (interactive CLI identifiers)"
type: user-story
epic: "[[CF3]]"
status: done
priority: high
assignee: "@me"
created: 2026-06-10
updated: 2026-12-05
due: 30.04.2027
tags:
  - priority/victory
---

## Business Context
> **As a** data steward
> **I want to** be supported editing mappings
> **So that** I can apply the patterns in the *Pattern Catalogue (Identifiers used by the interactive CLI)* in `schema/transformations/patterns.md`

A mapping is not written freehand: every editing decision on a [[Mapping]] is an
instance of one of the fourteen catalogue patterns — entity/class-level
(`direct-class-mapping`, `class-specialisation`, `class-generalisation`),
property-level (`direct-property-mapping`, `literal-transformation`,
`inverse-property-mapping`, `literal-to-node-promotion`), conditional/guard-based
(`type-conditional`, `value-conditional`, `existence-conditional`) and structural
reconstruction (`flattening`, `nesting`, `reification`, `default-injection`).
The support the data steward gets is the interactive CLI that walks the steward
through these decisions and tags each one with its pattern identifier, so the
mapping stays consistent with the catalogue and reviewable pattern-by-pattern.

---

## Acceptance Criteria
- [x] **Scenario:** Guided editing session
	- **Given:** A data steward opens a mapping (or starts a new one) in the interactive CLI
	- **When:** They work through the mapping decisions
	- **Then:** Each decision is asked for in catalogue terms and tagged with one of the fourteen pattern identifiers from `schema/transformations/patterns.md`
- [x] **Scenario:** Pattern coverage
	- **Given:** A mapping situation fits a pattern of any category (entity/class-level, property-level, conditional/guard-based, structural reconstruction)
	- **When:** The steward selects the corresponding pattern in the CLI
	- **Then:** The CLI collects the inputs that pattern needs (e.g. the value→target lookup table for `literal-to-node-promotion`; schema-compliant defaults for mandatory target attributes in `default-injection`)
- [x] **Scenario:** Consistency with the catalogue
	- **Given:** A mapping produced or edited with the CLI support
	- **When:** The mapping artefact is inspected
	- **Then:** Every transformation step carries its pattern identifier, so the mapping can be reviewed and re-edited pattern-by-pattern against the catalogue

---

## Tasks
> Tasks are separate cards (each visible on the board), linked here. Decomposed 2026-12-05; the **deliverable is the mapping TUI** (building on the [[CF2-013-mapping-TUI]] screens in `rdmo-questionary`).

- [x] [[CF3-001-T01]] — Pattern catalogue as TUI guidance: the 14 identifiers become interactive decision support
	- [x] [[CF3-001-T01-S01]] — Catalogue source of truth: structured representation of the 14 identifiers
	- [x] [[CF3-001-T01-S02]] — Pattern picker: catalogue-driven decision tagging in the edit flow
- [x] [[CF3-001-T02]] — Pattern-driven edit screens: from pattern choice to validated spec change
	- [x] [[CF3-001-T02-S01]] — Per-pattern interview forms (pattern → required inputs)
	- [x] [[CF3-001-T02-S02]] — Pattern → spec fragment emission with loud re-validation
- [x] [[CF3-001-T03]] — Review-by-pattern: inspect and re-edit an existing mapping pattern-by-pattern
	- [x] [[CF3-001-T03-S01]] — Mapping inspector: steps + pattern tags, filter by category
	- [x] [[CF3-001-T03-S02]] — Re-edit via pre-filled interview; legacy-spec initial tagging

## Technical Context & Resources
- Pattern Catalogue with the CLI identifiers: `schema/transformations/patterns.md` (§ *Pattern Catalogue (Identifiers used by the interactive CLI)*)
- Full abstract taxonomy of transformation patterns: `planning/Metadata Crosswalk - Patterns Map.md`
- Transformation registry the edited mappings live in: `schema/transformations/<source>__to__<target>/` (specs discovered by the registry, 4 specs / 0 errors as of 2026-12-05)
- Related machinery: [[FEAT-015]] transformation registry, [[CF2-013-mapping-TUI]] mapping TUI, [[FEAT-017]] declarative per-catalog specs

## Activity Log / Notes
- *2026-06-30:* try the connection to an RDMO instance to get all variables belonging to a project.
- *2026-12-05:* re-edited the card: story sharpened to the data-steward mapping-editing support; acceptance criteria now anchored to the Pattern Catalogue identifiers in `schema/transformations/patterns.md` (replaces the template placeholders).
- *2026-12-05:* decomposed into [[CF3-001-T01]] (+S01–S02), [[CF3-001-T02]] (+S01–S02), [[CF3-001-T03]] (+S01–S02) — deliverable: the mapping TUI. T01 makes the catalogue (`schema/transformations/patterns.md`) the TUI's decision vocabulary; T02 turns pattern choices into validated spec fragments (extends [[CF2-013-T02]]); T03 closes the loop with review-by-pattern and legacy-spec tagging. Dependency: builds on the [[CF2-013-mapping-TUI]] generate/edit screens.
- *2026-12-05:* [[CF3-001-T01]] done (S01+S02): pattern catalogue is structured data + TUI picker (binding `p` on the transformation-registry screen), 296 tests green. Next: [[CF3-001-T02]] per-pattern interviews → spec fragments.
- *2026-12-05:* [[CF3-001-T02]] done (S01+S02): per-pattern interviews + fragment emission with loud re-validation in `rdmo-questionary` (`pattern_interview.py`, `PatternInterviewScreen`); 322 tests green, pyright clean. Next: [[CF3-001-T03]] review-by-pattern.
- *2026-12-05:* [[CF3-001-T03]] done (S01+S02): review-by-pattern in `rdmo-questionary` — mapping inspector (binding `i`, category filters, UNTAGGED highlighting), re-edit via pre-filled interview (binding `r`), tag-only fix for legacy steps (binding `t`); 363 tests green, pyright clean. dmp__to__regimo parses fully untagged, so initial tagging of the legacy mapping is now a TUI walk, not a code change. Story done.
