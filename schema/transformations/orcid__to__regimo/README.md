# orcid__to__regimo — ORCID public record → regimo Person (procedural)

> Authored 2026-12-19 under cards **REF-012** (procedural java-class
> transformation kind) and **REF-011** (socket resolver parameterisation).
> The replacement for the interim bespoke ORCID mapping in
> `components/socket-publisher/src/socket_publisher/resolver.py`
> (`ORCID_MAPPING`, `_map_fields`, `_map_affiliation`, `_affiliation_ror`;
> REF-010 output). Target schema:
> `schema/target_models/regimo/regimo-schema.yaml` (`Person`,
> `Organization`, `Identifier`).

**Why procedural.** The declarative linkml-map attempt for ORCID failed under
REF-011 (2026-12-19): the ORCID v3.0 public API payload has hyphenated keys at
every level (`orcid-identifier`, `credit-name`, `activities-summary`,
`disambiguation-source`) which are unreachable as linkml-map expression
variables (underscore aliases resolve to `None`), and the rules are imperative
control flow — name precedence, first employment with a named organisation,
conditional ROR identifier derivation, non-ROR drop. `case()` evaluates
eagerly, so lazy slot-level conditionals are not expressible either.

REF-012 therefore introduces the second transformation artifact kind
**`java-class`**: a structured plan + Jinja2 template are validated against
the LinkML schemas and rendered into a checked-in Java class, executed
through the shared runner in `regimo_core.socket`. FEAT-015 is preserved: the
transformation logic stays a declarative, installable artifact (descriptor +
plan + template), and the engine is a generic runner that dispatches on the
descriptor kind.

## Artifacts

| Path | Role |
|---|---|
| `map.java-class.yaml` | Transformation descriptor — kind `java-class`, id `https://w3id.org/edo/trafos/orcid-to-regimo`, schemas, java class, plan/template/build pointers. Discovered/validated by `rdmo_steward.transform_registry` alongside `map.linkml-map.yaml`. |
| `plan.yaml` | Self-describing source of the procedural rules O1–O6 (paths, join, guards, errors, ROR regex/prefixes) plus the generator contract (`target_bindings`, `target_enums`, `contract`). Editing it requires regenerating the Java class. |
| `template/OrcidToRegimo.java.jinja2` | Jinja2 code template rendering the plan into Java. |
| `java/pom.xml` | Standalone Maven project (Jackson databind, JUnit 5) building `target/orcid-to-regimo.jar`. |
| `java/src/main/java/org/edo/transformations/orcid/OrcidToRegimo.java` | **Generated** class — checked in, never hand-edited; `--check` fails on drift. |
| `java/src/test/java/.../OrcidToRegimoTest.java` | JUnit test of the generated class (rules O1–O6). |
| `../../codegen/generate_java_transformation.py` | Generic generator (REF-013): discovers `map.java-class.yaml` descriptors, validates the self-describing plan against the source/target LinkML schemas and renders the class (`--check` drift mode). Contains no ORCID-specific rules. |
| `verify_person.py` | Slice verification (discovery, contract, generator `--check`, A/B equivalence, loud failures). |
| `../patterns_orcid.md` | Rule log and provenance table (temporary, merged into `patterns.md` later). |

Generator: `schema/codegen/generate_java_transformation.py` (see
`schema/codegen/README.md`).

## Rules (compiled)

* **O1 `identifier`** — `orcid-identifier/path` → `Person.identifier`
  (`identifier_type: orcid`); missing → loud `TransformationException`
  ("no persistent identifier").
* **O2 `name` precedence** — `person/name/credit-name/value`, else
  `given-names` + `" "` + `family-name`.
* **O3 missing-name error** — no credit name and no given/family name →
  loud error ("no name").
* **O4 `affiliated_with`** — first
  `activities-summary/employments/affiliation-group/*/summaries/*/employment-summary`
  with a non-empty `organization/name`; name-only when no ROR.
* **O5 ROR derivation** — `disambiguated-organization` when
  `disambiguation-source == "ROR"` or identifier contains `ror.org/`;
  strip prefixes (`https://ror.org/`, `http://ror.org/`, `ror.org/`,
  `ror:`), lowercase, must match `^0[a-z0-9]{8}$`, `identifier_type: ror`.
* **O6 non-ROR drop** — Ringgold / non-ROR disambiguated identifiers are
  dropped; the affiliation keeps its name without `identifier`.

## Driver responsibilities (outside the transformation)

* HTTP fetch of `https://pub.orcid.org/v3.0/<orcid>` with injectable
  transport.
* ORCID iD normalisation (`normalize_orcid`) and validation.
* Requested-vs-record identifier verification (`_verify_identifier`):
  missing identifier / mismatch raise loud `ResolverError`; overwrites
  the emitted `identifier.identifier_value` with the verified requested
  ORCID.
* `Statement` IRI `https://orcid.org/<orcid>`.
* Name search / ambiguity handling (`resolve_name`).
* Loud `ResolverError` mapping of transformation failures.
* `Notification` / `Socket.publish` / dry-run, unchanged from REF-010.

## Socket selection

`ORCIDResolver(transport=..., method="bespoke" | "java-class")` in
`components/socket-publisher/src/socket_publisher/resolver.py`.

The default is derived from this transformation folder: because
`map.java-class.yaml` is present, `java-class` is selected without passing a
method. `bespoke` is explicitly selectable only (for A/B).

* `java-class` (default here) — verifies the identifier, then calls
  `regimo_core.socket.run_transformation("orcid__to__regimo", record,
  roots=[...])`; `PublisherResolver(..., orcid_method=...)` forwards the
  choice; `socket_wiring.publisher_socket(orcid_method=...)` registers the
  ingest with `impl_kind="java-class"`.
* `bespoke` — REF-010 mapping tables (kept runnable for A/B).

`run_transformation` dispatches on the descriptor kind: `linkml-map` (the
linkml-map engine) or `java-class` (runs the built jar; builds it with
`mvn -q -B -f <pom> -DskipTests package` when missing or stale).

## Fixtures and verification

Fixtures: `testing/sockets/orcid/`:

* `orcid-record-ringgold.json` — Ringgold-only affiliation (O4, O6).
* `orcid-record-ror.json` — ROR affiliation `04t5xt781` (O4, O5).
* `orcid-record-credit-name.json` — credit-name precedence (O2), no
  affiliation.
* `orcid-record-no-name.json` — missing name (O3).

```sh
.venv/bin/python schema/codegen/generate_java_transformation.py --check
.venv/bin/python schema/transformations/orcid__to__regimo/verify_person.py
mvn -q -B -f schema/transformations/orcid__to__regimo/java/pom.xml test
```

`verify_person.py` checks discovery (clean, spec kind `java-class`, id, java
class), descriptor contract, plan rule ids O1–O6, generator `--check`,
resolved transformation path, patterns log rows, A/B equivalence of the
bespoke and Java-class contents on all shared fixtures (including Statement
IRI and driver content), and loud failures (missing name, missing
identifier, identifier mismatch) on both methods.
