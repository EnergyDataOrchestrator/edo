# `schema/domains/rdmo/` — the standard RDMO domain (the pivot layer)

This folder holds the **standard RDMO domain** as a LinkML schema — the
pivot every source questionary normalises to, and the source of the maDMP
transformation (see the domain layering doctrine in
`schema/ontology/README.md`):

    questionary (RDMO questions/attributes)
        → RDMO standard domain      ← THIS LAYER
        → maDMP (RDA DMP standard)
        → regimo (the EDO interlingua)

## What belongs here

* `rdmo.linkml.yaml` — the LinkML description of RDMO's own domain model:
  projects, question sets, questions, **attributes** (the RDMO attribute
  tree that gives every answer its identity), options and option sets.
  **Generated, not hand-authored**: it is produced from an RDMO
  `attributes.xml` export by the `domain` subcommands of the
  `rdmo-questionary` tool (`components/socket-rdmo/rdmo-questionary/`,
  see its README).
* `attributes.xml` — the RDMO attributes export that seeds the schema.
  Drop in a real export (e.g. from the upstream RDMO catalog,
  `https://github.com/rdmorganiser/rdmo-catalog/blob/main/rdmorganiser/domain/attributes.xml`)
  and generate the schema with
  `uv run rdmo-questionary domain convert schema/domains/rdmo/attributes.xml`.
  The CLI and TUI accept any export path.

## How it is used

* **Target** of `schema/transformations/pigeon__to__rdmo/` — the canonical
  questionary's lift into the standard domain.
* **Source** of the RDMO → maDMP transformation (to be authored) and, per
  the layering doctrine, the layer every source reaches before maDMP.

## Conventions

Every schema in this folder is a plain LinkML schema; the transformation
itself is **always** a separate `map.linkml-map.yaml` (see
`schema/transformations/README.md`) — no transformation logic may live in
the schema, and no engine may carry schema-specific code.
