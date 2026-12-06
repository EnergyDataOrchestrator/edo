# 09_ROCrates — Round-Trip Crates ([[FEAT-018]] / [[CF2-014-round-trip-RO-Crate]])

Home of the **round-trip RO-Crates**: one self-sufficient, re-executable provenance package per transformation round trip (bespoke vs linkml-map engine runs over the seed, [[CF2-013-mapping-TUI]]).

## Folder naming convention (structured + unique)

```
YYYYMMDD-HHMMSS-<source-stem>__to__<target-stem>/
```

- Timestamp = crate creation time (UTC) — sortable, collision-free per second.
- `<source>__to__<target>` mirrors the transformation folder convention of `schema/transformations/` ([[CF2-012-transformation-registry]]).

Example: `20261207-101500-answers__to__madmp/`

Also home of the **historical provenance crate** promoted from
`schema/ontology/Docs/provenance/` (2026-12-06): `05_P05_S05_internal-format-json-schema-crate/`
(+ `.zip`) — the JSON-Schema→LinkML pipeline snapshot behind the regimo
schema (git-blob-pinned reference copies; do not edit).

## Crate contents (minimal RO-Crate profile)

| Path in crate | Entity | Notes |
|---|---|---|
| `ro-crate-metadata.json` | metadata root | RO-Crate 1.1 metadata file (`@graph` with the descriptor + root `Dataset` entity `./`, conformsTo: RO-Crate 1.1 + `https://w3id.org/edo/trafos/roundtrip-crate/1.0`) |
| `data/inputs/` | inputs | seed answers + source/target schemas, each recorded with `sha256` + relative path |
| `data/spec/` | spec(s) | mapping spec file(s) exactly as run (bespoke and/or linkml-map) |
| `data/outputs/` | outputs | produced maDMP document(s) per engine |
| `data/evidence/` | evidence | verification results (trace rows, structural checks, parity diff) — same components the tests use |
| `provenance/recipe.json` | recipe | engines, parameters (per-section assignment, repetitions), tool versions, command — the executable provenance |

Conformance probing against kit-data-manager `ro-crate-java` (the library
novacrate embeds): see `schema/crating/README.md` in the repo root
(`mvn -q compile exec:java -Dexec.args="<crate folder>"` from `schema/crating`).

## Self-sufficiency rule

Re-execution depends **only on crate contents** — never on repo state. The verifier ([[CF2-014-T02-S01]]) must succeed on a crate copied anywhere; failure modes are loud and actionable (missing input, hash mismatch, engine unavailable).

Profile definition of record: [[CF2-014-T01-S01]] (this README is updated as the profile evolves).
