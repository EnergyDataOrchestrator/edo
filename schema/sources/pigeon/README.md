# `schema/sources/pigeon/` — the canonical questionary

**Pigeon is the canonical EDO questionary.** Its LinkML domain schema lives
here:

* `pigeon-schema.yaml` — the pigeon domain (moved here from
  `schema/ontology/_pigeon/Model/`, 2026-12-06 — sources live under
  `schema/sources/`, not in the ontology). It has a deliberately **broad
  spectrum of attributes**: everything a research-project questionary might
  ask, from coordination and research fields over datasets, legal aspects
  and partners to RDM policies.

## Attribute families via variants

The concrete questionaries (RDMO projects) rendered from the pigeon domain
are the **variants** in `components/socket-rdmo/pigeon-questionary/`:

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

* `../../transformations/pigeon__to__rdmo/` — lift into the **standard RDMO
  domain** (`schema/domains/rdmo/`).
* `../../transformations/pigeon__to__madmp/` — direct lift into **maDMP**
  (kept alongside the RDMO route; both must agree on the pigeon semantics).

## Conventions

* The schema in this folder is declarative LinkML only — no transformation
  logic, no variant-specific code. Variants are questionary XML/option
  data, not schema forks.
* Source schemas of other sources follow the same pattern:
  `schema/sources/<source>/` with one LinkML schema per source.
