# `schema/target_models/regimo/` — the regimo interlingua (target model)

**regimo is the EDO interlingua**: all DMPs converge here, and downstream
consumers (socket-ux, the graph store, the bus) only ever see regimo. It is
the final target model of the chain
`source → rdmo pivot → maDMP → regimo`.

## Contents

| file | what it is | provenance |
|------|------------|------------|
| `regimo-schema.yaml` | the regimo LinkML schema — **canonical**, hand-authored | hand-edited; the single source of truth for the interlingua |
| `regimo-schema.md` | human-readable description of the schema (embedded mermaid class diagram) | hand-authored companion doc |
| `regimo-schema.mmd` | the mermaid source extracted from `regimo-schema.md` (single diagram source) | extracted from `regimo-schema.md` |
| `regimo-schema.png` | rendered diagram, 2569 × 1477 px (regenerate: `curl -H "Content-Type: text/plain" --data-binary @regimo-schema.mmd https://kroki.io/mermaid/png > regimo-schema.png`, or via mermaid-cli) | generated from `regimo-schema.mmd` |
| `regimo-erd.mmd` | Mermaid ER diagram generated from `regimo-schema.yaml` | generated; see `schema/linkml-diagrams.md` |
| `internal-format-spec.md` | internal-format specification v0.2 (CF1-006) | hand-authored schema spec |
| `linkage-strategy.md` | DMP–SMS linkage strategy (CF2-005) | hand-authored decision doc |
| `regimo-schema.json` | JSON Schema serialisation | generated from `regimo-schema.yaml` (linkml JSON Schema generator) |
| `regimo.ttl` | RDF/Turtle serialisation of the schema | **generated** by `Translation-Bindings/generate_regimo_ttl.py` — see below |
| `Translation-Bindings/generate_regimo_ttl.py` | generator script (LinkML RDF generator + Turtle self-check) | hand-authored |

## Recreating `regimo.ttl`

`regimo.ttl` is `regimo-schema.yaml` serialised as RDF/Turtle via the
LinkML RDF generator. It is the artefact the runtime mounts make real:
socket-ux mounts this folder (`ONTOLOGY_PATH` points at `regimo.ttl`) and
derives its `ontology_uri` message header from it, so "ontology-aware
socket" is literally true.

Regenerate after editing `regimo-schema.yaml` (deterministic for a given
schema + linkml version; the embedded `linkml:generation_date` changes per
run):

    python Translation-Bindings/generate_regimo_ttl.py

(linkml must be importable, e.g. from an environment with the
fuseki-proto tool's `agnostic` extra.) The script self-checks that the
output parses as Turtle before exiting 0.

## How it is used

* **Target** of `schema/transformations/madmp__to__regimo/` (CF2-004 rules
  P1–P47) — the spec's `target_schema` points at `regimo-schema.yaml` here.
* **Runtime**: socket-ux derives `ontology_uri` from `regimo.ttl`;
  the Fuseki graph store ingests regimo records semantically enriched
  against it (see `projecting_spaces/EDO/Artefacts/03_Methods/maDMP-LinkML-Pipeline.md`).
