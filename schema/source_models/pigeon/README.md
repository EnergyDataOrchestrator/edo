# `schema/source_models/pigeon/` — the canonical questionary (source model)

**Pigeon is the canonical EDO questionary.** Its LinkML source schema lives
here:

* `pigeon-schema.yaml` — the pigeon domain (moved here from
  `schema/ontology/_pigeon/`, 2026-12-06 — source models live under
  `schema/source_models/`, not in the ontology submodule). It has a
  deliberately **broad spectrum of attributes**: everything a research-
  project questionary might ask, from coordination and research fields over
  datasets, legal aspects and partners to RDM policies.
* `groundwork/` — the CF3-001 sandbox moved here from the ontology
  submodule (`schema/ontology/_pigeon/`): the legacy `Makefile` (linkml-map
  run, repointed at this schema), the `rdmo-client` notebook groundwork and
  sample `Metadata/` (project values, maDMP outputs). Historical
  experiment material — the canonical artefacts are `pigeon-schema.yaml`
  and the transformations below.

## Attribute families via variants

The concrete questionaries (RDMO projects) rendered from the pigeon domain
are the **variants** in `variants/` (see `variants/README.md`):

| variant       | attribute family within the pigeon domain                    |
|---------------|--------------------------------------------------------------|
| `dublin-core` | simple descriptive metadata (DC core elements)               |
| `kit`         | KIT publication/DMP conventions                              |
| `zenodo`      | repository deposition metadata                               |
| `oep`         | Open Energy Platform conventions                             |

A variant does **not** define its own domain — it selects/assembles a
**category (family) of attributes** within the pigeon domain. New variants
map families onto the same schema; the schema grows, the variants stay
thin.

## Transformations from here

* `../../transformations/pigeon__to__rdmo/` — lift into the **RDMO pivot
  model** (`schema/rdmo_model/`).
* `../../transformations/pigeon__to__madmp/` — direct lift into **maDMP**
  (kept alongside the RDMO route; both must agree on the pigeon semantics).

## Conventions

* Everything in this folder is declarative — LinkML schemas, questionary XML
  artefacts, mapping documents. The install/remove **code** lives in
  `components/socket-rdmo/rdmo-steward` (it resolves this folder by
  convention, like the transformation registry). No transformation logic, no
  variant-specific code here. Variants are questionary XML/option data, not
  schema forks.
* Source models of other sources follow the same pattern:
  `schema/source_models/<source>/` with one LinkML schema per source.
