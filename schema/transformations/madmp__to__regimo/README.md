# madmp__to__regimo — maDMP → regimo

> Renamed twice: `dmp__to__internal` → `dmp__to__regimo` (2026-12-04, DDD
> Phase 1 language alignment — regimo is the named interlingua) and
> `dmp__to__regimo` → `madmp__to__regimo` (2026-12-06, domain layering — the
> source layer is the machine-actionable DMP, one link in the chain
> pigeon → RDMO → maDMP → regimo; see `schema/ontology/README.md`). Spec id
> `https://w3id.org/edo/trafos/dmp-to-regimo`, formerly `dmp-to-internal`.
> The target schema is `regimo-schema.yaml` in `schema/ontology/Models/` (formerly
> `05_P05_S05_internal-format-schema.yaml`).

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the transformation logic (linkml-map TransformationSpecification,
rules P1–P47 of the catalogue `../patterns.md`).

## Provenance

* **Origin:** card **CF2-004** ("LinkML Map für Transformation ins interne
  Format") — the catalogue compiled into a linkml-map spec; the map-driven twin
  of the hand-coded `trip.py` transform (CF2-003).
* **Catalogue:** `../patterns.md` (P1–P47), scenario-1 deliverable of CF2-003.
* **Promoted:** vault fragment `07_Fragments/scripts/trafos/` →
  `schema/transformations/` (2026-12-01, commit `6dd8658`); migrated into this
  folder layout by **CF2-012-T01-S03** (2026-12-04).
* **Historical snapshot:** a git-blob-pinned copy lives in the fuseki-proto
  RO-crate at
  `projecting_spaces/EDO/Artefacts/09_ROCrates/05_P05_S05_internal-format-json-schema-crate/references/dmp-to-internal.linkml-map.yaml`
  (do not edit — provenance artefact).

## Engine

`fuseki-proto agnostic-trip`
(`infrastructure/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py`) —
wires the linkml-map `ObjectTransformer` and serialises the result
schema-driven. The executing tool contains no mapping logic.

## Verification

* **2026-11-19, run `agnostic-trip/20261119-182411`:** 41/41 field-level
  round-trip checks passed, 82==82 triples, graph **isomorphic** to the
  hand-coded variant (modulo 4 documented `rdf:type` triples); same SHACL
  verdict as CF2-003 (exactly 1 violation, the documented F1 conflict).
* **2026-11-23:** Person/contact derivation added (P-extensions); DOI-based
  project flows DMP → internal → graph end-to-end (commit `fe4d701`).

## Related cards

CF2-003 · CF2-004 · CF2-012-T01-S03 (migration)
