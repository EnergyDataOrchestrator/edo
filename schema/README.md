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

## Layout

```
schema/
  README.md                 # this taxonomy
  source_models/            # role: source — one folder per source questionary
    pigeon/                 #   the canonical questionary (schema + variants + groundwork)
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
