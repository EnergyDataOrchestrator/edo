# columns__to__internal — Columns manifest → EDO internal format

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the transformation logic (linkml-map TransformationSpecification,
rules C1–C5 of the catalogue `../patterns.md`).

## Provenance

* **Origin:** UPL-004 **Stage 2, decision A** — the column half of the
  catalogue compiled into a linkml-map spec. Manifest entries are mapped to
  internal-format `Column` nodes and attached to the matching `dcat:Dataset`
  nodes by the executing tool (rule C6 — matching stays outside the map, same
  pattern as the SMS JSON:API unwrapping).
* **Catalogue:** `../patterns.md` (C1–C5, C6).
* **Promoted:** vault fragment `07_Fragments/scripts/trafos/` →
  `schema/transformations/` (2026-12-01, commit `6dd8658`); migrated into this
  folder layout by **CF2-012-T01-S03** (2026-12-04).

## Engine

`fuseki_proto.agnostic_trip.transform` via its `columns` parameter
(`infrastructure/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py`).

## Verification

Column round-trips are exercised by the CF2-004 scenario runs (see
`dmp__to__internal/README.md`); the manifest→Column mapping is verified by the
same 41/41 round-trip checks on the 2026-11-19 run.

## Related cards

UPL-004 · CF2-004 · CF2-012-T01-S03 (migration)
