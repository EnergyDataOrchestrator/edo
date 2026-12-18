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

Also home of the **CF2-006 example crate** promoted from the vault fragment
`07_Fragments/scripts/ro-crate/` (2026-12-19): `cf2-006-weatherstation.crate/`
— an RO-Crate 1.1 generated from the linked DMP+SMS internal-format instance
(weatherstation device 67, five measured properties, CF2-005).

## RO-Crate generation from the EDO internal format (CF2-006)

Card CF2-006. `infrastructure/fuseki-proto/tool/src/fuseki_proto/ro_crate.py`
implements `fuseki-proto crate generate`; it uses the **`rocrate`** library
(`ro-crate-py`, pinned `0.16.0` in the tool's `pyproject.toml`) so
`ro-crate-metadata.json` is spec-conformant by construction.

```bash
.venv/bin/fuseki-proto crate generate            # default input below
.venv/bin/fuseki-proto crate generate --input <instance.jsonld> --out <dir>
```

**Input** (default):
`projecting_spaces/EDO/Artefacts/04_Instantiations/linked-instance.example.json`
— the linked DMP+SMS internal-format instance (weatherstation device 67, five
measured properties) produced as the CF2-005 deliverable.

**Output** (a self-contained crate directory):

| File | Role |
|---|---|
| `ro-crate-metadata.json` | RO-Crate 1.1 metadata file — root `Dataset` (`@id ./`) with `name`, `description`, `datePublished`, `license` (→ a contextual `CreativeWork`), plus the packaged graph as a `File` data entity and the Sensor / MeasuredProperties / contact as contextual entities. |
| `data/project-graph.jsonld` | The packaged internal-format graph (a `File` data entity, `encodingFormat` JSON-LD, `conformsTo` the EDO internal-format schema). |
| `README.md` | Per-crate documentation. |
| `validation-report.json` | The generator's structural self-check (5 checks: root dataset, root required properties, every `File` resolves in-crate, DMP-SMS link reflected, input preserved). |

The generator **zips** the finished crate directory into `<crate-dir>.zip`
(the zip's root is the crate directory, so it can be uploaded/extracted and
validated as-is by nova-crate).

## The example crate

`cf2-006-weatherstation.crate/` is the committed example — a crate for the
linked weatherstation instance. It round-trips through `rocrate`
(`ROCrate(crate_dir)`) and passes the generator's structural self-check
`5/5`.

The generator's `validation-report.json` is only a **structural** self-check.
For full RO-Crate 1.1 spec conformance, load the **whole crate directory** into
an RO-Crate validator — the project uses the nova-crate editor:
<https://novacrate.datamanager.kit.edu/editor> (the editor must be pointed at
the whole directory, not a single `ro-crate-metadata.json` pasted into a form —
RDF-file data entities are only resolvable when the directory is validated as
a crate).

Related: card CF2-006; linkage strategy
`schema/target_models/regimo/linkage-strategy.md` and linked instance
`projecting_spaces/EDO/Artefacts/04_Instantiations/linked-instance.example.json`
(CF2-005); the regimo schema the packaged graph conforms to
`schema/target_models/regimo/regimo-schema.yaml`.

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
