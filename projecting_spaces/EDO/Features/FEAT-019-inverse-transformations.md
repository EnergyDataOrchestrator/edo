---
id: "FEAT-019 — Declarative Forward + Inverse Transformations (Lossless Round Trip)"
type: feature
status: backlog            # backlog | active | on-hold | done
epic: "[[CF2]]"
branch: "feat/inverse-transformations"   # ⚠️ the git branch this Feature is developed on
owner: "@me"
created: 2026-12-04
tags:
  - feature
  - cf/2
---

> **Template:** Feature. A shippable user capability spanning several User Stories. **Names the git branch** (`feat/<slug>`) that all its Stories + Task cards are developed on.

# FEAT-019 — Declarative Forward + Inverse Transformations (Lossless Round Trip)

Every transformation (e.g. [[CF2-014-round-trip-RO-Crate]]'s `answers__to__madmp` in `schema/transformations/`) is described by **one linkml-map file** that contains the **complete logic** to run the transformation when invoked by an engine such as `components/socket-rdmo/rdmo-questionary-tui/src/rdmo_questionary_tui/transformation_linkml.py`. Additionally, the **inverse transformation** is described in its own linkml-map file, mapping back from the target schema to the original answers — executable by the **same engine, or a similar one**.

With a forward map and its inverse in place, a **round trip** becomes directly executable and evaluable: apply the transformation, then apply its inverse, and compare the result with the original answers. This makes it easy to verify that the transformation is **lossless** and **structure preserving** — the round trip itself is the test.

## Business Context
> **As a** data steward / EDO tool user
> **I want to** run any transformation and its inverse, both fully described as linkml-maps, through the same engine
> **So that** I can prove by a round trip (transformation → inverse → compare) that no data is lost and the structure is preserved

## Scope
- Each transformation directory under `schema/transformations/<source>__to__<target>/` carries the complete forward logic in one linkml-map file.
- Each such transformation has a corresponding **inverse** map (`<target>__to__<source>`) described in the same declarative way, returning to the original answers.
- Both directions are executable by the existing engine (`transformation_linkml.py`) or a similar engine — no bespoke Python per transformation.
- Round-trip evaluation (forward → inverse → diff against the ground-truth answers) becomes a first-class, repeatable check.

**Explicitly out of scope here:** decomposition into stories/tasks — to be planned in the usual FEAT → stories → tasks flow when this feature enters a sprint.

## Done Means…
A transformation can be run forward and backward purely from its linkml-map files via the engine, and a round trip over the ground-truth answers demonstrates losslessness and structure preservation (parity report shows no deviations).

## Notes / Decisions
- **Origin (2026-12-04):** a misunderstanding took place concerning round trips — a round trip is the application of a transformation procedure **and its inverse** to validate that the transformation is lossless and structure containing. This feature plans that properly for future sprints.
- Builds on [[FEAT-015]] (declarative transformation registry, linkml-map-first) and [[FEAT-018]] (round-trip RO-Crate emission/provenance).
- Current state: `answers__to__madmp` has a forward map; no inverse map exists yet, and the current parity check compares two engines (bespoke renderer vs linkml-map) rather than transformation vs inverse.
- *2026-12-04:* Card included in the `v0.4.2` patch cut as a planning deliverable (backlog; no decomposition by user instruction).

## Parent / Context
- **Epic:** [[CF2]]
- **Related:** [[FEAT-015]], [[FEAT-018]]
