# `schema/` — the model taxonomy

Everything in `schema/` is a **declarative model artefact**: LinkML schemas,
questionary XML, JSON structures, RDF, and the linkml-map specifications that
chain them. **No code lives here** — the tooling that reads, generates and
executes these artefacts lives in the components
(`components/socket-rdmo/rdmo-steward/`, `components/socket-ux/`, …).

## The taxonomy: source → pivot → target

A **model** is a LinkML description of one *attribute space* — the set of
attributes a system can ask about, exchange, or consume. Abstracted from
"an RDMO questionary's domain" (the original meaning), the term now applies
uniformly to every layer. Every model has exactly one **role**:

| role     | meaning                                                              | lives in                |
|----------|----------------------------------------------------------------------|-------------------------|
| `source` | what a questionary asks (its attribute space)                        | `schema/source_models/` |
| `pivot`  | the standard domain everything normalises to (RDMO's attribute tree) | `schema/rdmo_model/`    |
| `target` | what downstream consumers receive (maDMP, regimo)                    | `schema/target_models/` |

The canonical chain (see `projecting_spaces/EDO/Artefacts/03_Methods/maDMP-LinkML-Pipeline.md`):

```
source model (e.g. pigeon)  →  pivot model (rdmo)  →  target model (maDMP)  →  target model (regimo)
```

A model's role is not intrinsic — it is positional in the chain. maDMP is a
*target* of pigeon, and the *source* of the madmp→regimo transformation; the
folders reflect the role the artefact plays for the steward's workflow, and
the chain transformations in `schema/transformations/` connect them
regardless.

## Ubiquitous language — code-side mirror

> Source of truth: `projecting_spaces/EDO/Artefacts/02_Models/Context Map.md` §4.
> This mirror exists so code-side docs, identifiers and docstrings use the same
> terms; keep it in sync whenever the glossary changes. All terms below are
> **accepted** (2026-12-04 strategy session; 2026-12-06 language session).

| Term | Meaning (one line) |
|---|---|
| **Model** | A LinkML description of one *attribute space*; its role (`source`/`pivot`/`target`) is positional in the chain, not intrinsic. |
| **Socket** | An ontology-aware, bidirectional adapter wiring an external knowledge source/sink to EDO via declarative maps — the anti-corruption layer. |
| **regimo** | Resource Energy Graph Interlinked Metadata Ontology — the PID-graph interlingua for energy research artefacts (`schema/target_models/regimo/`). |
| **Interlingua** | regimo in its *role* as the shared middle language every socket translates through. |
| **Catalog** | A Questionary in the terms of RDMO — the structured question/questionset definition of the Questionary Capture context. |
| **Questionary Wizard** | The socket-ux screen for Questionary Capture: select a pigeon variant, answer (or display answers stored in RDMO), choose the publication socket and its emit map. |
| **Statement** | Knowledge expressed in the regimo ontology; the unit of meaning a Notification carries and a Record persists. |
| **Event** | The trigger of a Notification — an occurrence such as a user hitting "Publish" or knowledge on a DOI being found; the core emits the Notification on the bus. |
| **Notification** | A transportable collection of statements (DMP, …) in regimo terms, moved over the bus to trigger actions on subscribed components. |
| **DMP** | A collection of statements defining the plan for an assay, a measurement, or any activity having as result a publishable knowledge — one notification among several. |
| **Record** | A Statement that is persisted (graph store: JSON-LD + graph index); consumed Notifications become Records **immediately** — a Verdict gates release, not persistence. |
| **Verdict** | A data steward's decision on a Notification — approve (emit to regimo) or request revisions; recorded as a bus event. |
| **Facade** | The read-only socket-ux projection over published Records — the browse + detail screens (not the GoF Facade pattern). |
| **Communication Model** | The registry of publishers and subscribers on the bus — who talks to whom about what. |
| **Pub/sub registry** | The Communication Model as code: `core/src/regimo_core/registry.py` (sockets, topics with `schema_id`, publications, subscriptions). |
| **Schema registry** | The Confluent transport plumbing for payload (de)serialisation — *not* the Communication Model. |
| **Ingest map / Emit map** | A socket's inbound (foreign model → regimo) / outbound (regimo → foreign, or event → RPC) declarative linkml-map. |
| **Transformation** | One linkml-map `TransformationSpecification` under `schema/transformations/<source>__to__<target>/` — the unit of mapping logic. |
| **Parity** | The verification invariant: mapped output ≡ expected output (verify harnesses, round-trip crates). |
| **Dry-run** | Executing a linkml-map transformation against sample data without writing to the graph store; the preview primitive of every mapping UI. |
| **Enrichment** | Adding/normalising regimo semantics onto a foreign model at a socket's ingest map. |
| **Socket framework** | The generic socket runtime in the shared kernel: `core/src/regimo_core/socket.py` (identity, lifecycle, reactive dispatch, header derivation). |

The flow these terms describe:

```
Event → core emits Notification (Statements) → bus → subscribers consume
      → Statements become Records immediately → Facade displays them
      → steward Verdict gates release; mappings stay declarative Transformations
```

## Layout

```
schema/
  README.md                 # this taxonomy
  linkml-diagrams.md        # Mermaid ER diagrams for the maDMP, SMS and regimo LinkML schemas
  linkml-modelling-decisions.md # LinkML modelling decisions (CF1-007)
  source_models/            # role: source — one folder per source model
    pigeon/                 #   the canonical questionary (schema + variants + groundwork)
    sms/                    #   SMS device/property source model (schema, ERD)
  rdmo_model/               # role: pivot — the standard RDMO domain (attributes.xml → rdmo.linkml.yaml)
  target_models/            # role: target — one folder per downstream standard
    madmp/                  #   RDA maDMP 1.2 (full model, EDO subset, JSON structures, pre-processing)
    regimo/                 #   the EDO interlingua (schema, JSON, TTL generator, regimo.ttl)
  transformations/          # linkml-map specs chaining model → model (declarative only)
  crating/                  # RO-Crate helper (Java) for transformation provenance crates
  ontology/                 # (retired regimo-ontology submodule — archive note, see its README)
```

## Rules

1. **Every model folder carries a `README.md` with provenance and recreation
   instructions** — how the artefacts were produced and the exact command to
   regenerate them.
2. **Schemas are declarative only.** No transformation logic in a schema, no
   schema-specific code in an engine. A transformation is *always*
   `source LinkML + target LinkML + map.linkml-map.yaml`
   (see `transformations/README.md`, paradigm FEAT-015).
3. **Generated artefacts stay next to their provenance.** If a file is
   generated (e.g. `rdmo.linkml.yaml` from `attributes.xml`), its README
   says how, and the generator lives in a component, not here.
4. **Sources are additive.** A new source questionary is a new folder under
   `source_models/`; it must be transformable into the pivot
   (`rdmo_model`) — that transformation is its entry ticket.
