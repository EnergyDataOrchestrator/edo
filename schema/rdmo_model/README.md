# `schema/rdmo_model/` — the standard RDMO domain (the pivot model)

This folder holds the **standard RDMO domain** as a LinkML schema — the
**pivot** of the EDO model taxonomy (see `schema/README.md`): every source
questionary normalises to it, and the maDMP transformation starts from it:

    source model (questionary)  →  RDMO pivot model  ← THIS MODEL
                                       → maDMP → regimo

## What belongs here

* `rdmo.linkml.yaml` — the LinkML description of RDMO's own domain model:
  projects, question sets, questions, **attributes** (the RDMO attribute
  tree that gives every answer its identity), options and option sets.
  **Generated, not hand-authored** — see provenance below.
* `attributes.xml` — the RDMO attributes export that seeds the schema.
  Drop in a real export (e.g. from the upstream RDMO catalog,
  `https://github.com/rdmorganiser/rdmo-catalog/blob/main/rdmorganiser/domain/attributes.xml`)
  and generate the schema with
  `uv run rdmo-steward model convert schema/rdmo_model/attributes.xml`.
  The CLI and TUI accept any export path.

## Provenance & recreation

`rdmo.linkml.yaml` is generated from `attributes.xml` by the `model convert`
command of the **rdmo-steward** tool (`components/socket-rdmo/rdmo-steward/`,
module `rdmo_steward/rdmo_attributes_to_linkml.py`):

```
cd components/socket-rdmo/rdmo-steward
uv run rdmo-steward model convert schema/rdmo_model/attributes.xml \
    -o schema/rdmo_model/rdmo.linkml.yaml
```

The converter produces a **nested** class hierarchy (properties are shared
generic slots — e.g. `identifier` — assigned to many classes), so classes
may share property names without collision.

## How it is used

* **Target** of `schema/transformations/pigeon__to__rdmo/` — the canonical
  questionary's lift into the standard domain.
* **Source** of the RDMO → maDMP transformation (to be authored) and, per
  the layering, the layer every source reaches before maDMP.

## Conventions

Every schema in this folder is a plain LinkML schema; the transformation
itself is **always** a separate `map.linkml-map.yaml` (see
`schema/transformations/README.md`) — no transformation logic may live in
the schema, and no engine may carry schema-specific code.
