# schema/crating — RO-Crate conformance probing

Deliverable for verifying that EDO round-trip RO-Crates
(`schema/transformations/<source>__to__<target>/` + `roundtrip-crate` output,
see `projecting_spaces/EDO/Artefacts/09_ROCrates/README.md`) load with the
**kit-data-manager `ro-crate-java` library** — the engine embedded by the
novacrate viewer.

## Contents

| Path | Purpose |
|---|---|
| `pom.xml` | Maven probe project (`edu.kit.datamanager:ro-crate-java` 2.1.3) |
| `src/main/java/LoadCrate.java` | loads a crate folder and prints root + all data entities |

## Usage

```sh
cd schema/crating
mvn -q compile exec:java -Dexec.args="<absolute path to crate folder>"
```

Exit 0 with `loaded OK` = the crate parses the way novacrate should.
Requires Java 17+ and Maven.

## Maintenance notes

- **Jackson version coupling.** ro-crate-java's public API leaks Jackson types
  (`ObjectNode`) without declaring them as compile-scope dependencies, and its
  code calls methods tied to its build Jackson version (`jacksonVersion` in its
  `build.gradle`, 2.22.4 for v2.1.3). The probe pins the matching
  `jackson-databind` / `jackson-datatype-jsr310` — bump both when upgrading
  ro-crate-java, or runtime fails with `NoSuchMethodError` (e.g.
  `JsonNode.valueStream()`).
- **Context terms only.** Entity properties must be resolvable through the
  RO-Crate 1.1 context (`https://w3id.org/ro/crate/1.1/context`) — ro-crate-java
  warns loudly for unknown attributes ("attribute name X is missing from
  context"). Therefore file entities carry only `name`, `encodingFormat`,
  `contentSize`; the `sha256` hashes live in `provenance/recipe.json`'s
  manifest (executable provenance), not in the metadata graph.
- **Profile URI.** The crate's `conformsTo` points at
  `https://w3id.org/edo/trafos/roundtrip-crate/1.0`. That identifier is
  currently **not registered** at w3id.org (404) — tools that content-negotiate
  profile URIs report "Failed to load profile". Options: register the redirect
  at w3id.org (project decision), or treat the warning as expected until then.
  The recipe's `profile` field is the authoritative identifier; `read_crate`
  also accepts the legacy relative form `edo-roundtrip-crate/1.0`.

## Findings (2026-12-04)

- Fresh round-trip crates (writer ≥ 2026-12-04) load cleanly with
  ro-crate-java 2.1.3: root `Dataset` `./`, 16 data entities (4 `data/`
  sub-datasets + 10 files + `provenance/`), no context warnings.
- novacrate's reported `spec-v1.1/dataEntityFileError`s ("could not find
  corresponding file") are **not** reproducible through ro-crate-java itself —
  the code lives in novacrate's own validation layer. Candidate causes on the
  novacrate side: base-URI resolution against the crate folder without a
  trailing slash (RFC 3986 makes `data/...` resolve against the *parent*), or
  the crate being loaded from the metadata JSON only (no folder access).
  When re-testing in novacrate, load the **crate folder** itself.
