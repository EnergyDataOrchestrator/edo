---
type: design-doc
title: "EDO Model Landscape (MDUID planning basis)"
status: draft
created: 2026-12-06
owner: "@me"
tags: [design, mduid, ddd, models]
related:
  - "[[Context Map]]"
  - "[[DDD]]"
  - "[[mduid/abstract_model_trees]]"
---

# EDO Model Landscape — basis for Model-Driven User Interface Development

![EDO model landscape](edo-models-overview.svg)

The picture (`edo-models-overview.svg`, drawn in the style of the EDO
architecture overview `stimage.jpeg` at the repo root) shows **where the
models live and how they feed the UI**. It is the shared map for planning the
next MDUID iteration.

## Reading the picture

| Block | Models | Contribution to MDUID |
|---|---|---|
| **Bounded Contexts & Ubiquitous Language** | `Context Map.md`, `DDD.md` | Supplies the *names* — labels, menu entries, task wording in the UI come from the ubiquitous language, not from engineering terms. |
| **Schema Models** (`schema/`) | source (`pigeon` + variants), pivot (`rdmo`), targets (`maDMP`, `regimo` interlingua) | LinkML slots become **form fields**; class relationships become **steppers/wizards**; enumerations become **selects**. The schemas are the *data* contracts of every screen. |
| **Transformation Models** (`schema/transformations/`) | linkml-map specs, Pattern Catalogue, generic engines | The UI that edits mappings (`rdmo-steward transformations`, `PreviewTransformationScreen`) is itself model-driven: specs are data, patterns are offered choices. |
| **Communication Model** | message contract, pub/sub registry, bus topics | Screens are **subscribers** (live updates) and **publishers** (user actions) — the same model as services; no special UI data path. |
| **Projection & Persistence** (`core/sync`) | JSON-LD + graph index | Read models for catalog/browse screens; queries over regimo.ttl. |
| **UI Models — MDUID** (`mduid/`) | task models, AUI trees, RBAC matrix, FAIR phases | The abstraction chain (Cameleon): Task &#8594; AUI &#8594; CUI &#8594; FUI. Already seeded by `abstract_model_trees.md` (8 AUI models). |
| **Human Socket & UI Runtimes** | vue-frontend, steward TUIs, madmp-exporter, regimo.ttl view | The FUI targets — each abstraction level must be plannable *per runtime*. |

## What the picture means for the next MDUID iteration

1. **Task models first.** Each AUI model in `mduid/abstract_model_trees.md`
   needs an explicit task model traceable to a CF card (CF1–CF4) — the left
   box of the chain is the current gap.
2. **Bind AUI to schemas.** The AUI trees reference abstract widgets; the
   next step is binding them to concrete LinkML slots
   (`schema/source_models`, `schema/rdmo_model`, `schema/target_models`) so
   forms are *generated*, not hand-written.
3. **Bind AUI to the communication model.** Navigation and live sections
   subscribe to bus topics (`edo.*`); the pub/sub registry decides which
   screen sees which event.
4. **RBAC stays in the model.** The role matrix in `mduid/` is the single
   source for visibility/disabled logic in both vue-frontend and the TUIs.
5. **One chain, many runtimes.** Task/AUI levels are runtime-agnostic; only
   CUI/FUI differ per platform (web vs. Textual TUI). Plan accordingly.

## Mermaid equivalent (for quick edits)

```mermaid
graph TD
    BC["Bounded Contexts &amp; Ubiquitous Language<br/>(Context Map · DDD)"] --> F["UI Models — MDUID<br/>(task models · AUI trees · RBAC · FAIR)"]
    E["Schema Models<br/>source pigeon → pivot rdmo → targets maDMP · regimo"] -->|slots → forms| F
    B["Transformation Models<br/>(linkml-map specs · patterns · engines)"] -->|target models| C["Communication Model<br/>(message contract · pub/sub registry · bus)"]
    E -->|schemas| B
    C -->|projections| G["Projection &amp; Persistence<br/>(JSON-LD · graph index)"]
    C -->|events / RPC| D["Human Socket &amp; UI Runtimes<br/>(vue-frontend · steward TUIs · exporter)"]
    F -->|abstract models| I["MDUID chain (Cameleon)<br/>Task → AUI → CUI → FUI"]
    I -.->|rendered| D
```
