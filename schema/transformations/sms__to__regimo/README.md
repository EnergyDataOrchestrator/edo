# sms__to__regimo — SMS device → regimo

> Renamed from `sms__to__internal` (2026-12-04, DDD Phase 1 — spec id
> `https://w3id.org/edo/trafos/sms-to-regimo`, formerly `sms-to-internal`).
> The target schema is `regimo-schema.yaml` in `schema/ontology/Models/` (formerly
> `05_P05_S05_internal-format-schema.yaml`).

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the transformation logic (linkml-map TransformationSpecification,
rules S1–S16 of the catalogue `../patterns.md`).

## Provenance

* **Origin:** card **CF2-004** — the SMS half of the transformation catalogue
  compiled into a linkml-map spec; the map-driven twin of the hand-coded
  `trip.py` transform (CF2-003). SMS JSON:API unwrapping stays outside the map
  (executing-tool concern, same pattern as rule C6).
* **Catalogue:** `../patterns.md` (S1–S16).
* **Promoted:** vault fragment `07_Fragments/scripts/trafos/` →
  `schema/transformations/` (2026-12-01, commit `6dd8658`); migrated into this
  folder layout by **CF2-012-T01-S03** (2026-12-04).
* **Historical snapshot:** a git-blob-pinned copy lives in the fuseki-proto
  RO-crate at
  `schema/ontology/Docs/provenance/05_P05_S05_internal-format-json-schema-crate/references/sms-to-internal.linkml-map.yaml`
  (do not edit — provenance artefact).

## Engine

`fuseki-proto agnostic-trip`
(`infrastructure/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py`) —
wires the linkml-map `ObjectTransformer` and serialises the result
schema-driven.

## Verification

* **2026-11-19, run `agnostic-trip/20261119-182411`:** 41/41 field-level
  round-trip checks passed, 82==82 triples, graph **isomorphic** to the
  hand-coded variant; same SHACL verdict as CF2-003 (1 documented F1
  violation).

## Related cards

CF2-003 · CF2-004 · CF2-012-T01-S03 (migration)
