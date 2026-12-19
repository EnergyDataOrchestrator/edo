---
name: linkml-java-class
description: Author and maintain procedural java-class transformations under schema/transformations/<source>__to__<target>/ when a mapping is not expressible as a linkml-map. Covers the descriptor (map.java-class.yaml), the self-describing plan.yaml contract (REF-013), the Jinja2 template, the generic codegen generator, the shared runner, and the verify script — using schema/transformations/orcid__to__regimo as the reference example.
---

# Author a procedural `java-class` transformation

Goal: implement a mapping that **cannot** be expressed as a declarative
linkml-map as an **installable transformation artifact** — descriptor +
self-describing `plan.yaml` + Jinja2 template rendered into a checked-in Java
class — while keeping every engine (codegen, shared runner, socket) **generic**.
The reference example is `schema/transformations/orcid__to__regimo/`
(ORCID v3.0 public record → regimo `Person`, rules O1–O6, cards REF-012/013).

Only reach for this skill after the declarative attempt (see the
`linkml-map-seed` skill) has been tried and failed, and the failure is recorded
on a card (precedent: REF-011 tried ORCID as a linkml-map; REF-012 introduced
`java-class`; REF-013 moved the remaining business logic out of the generator).

## When a linkml-map is not enough (REF-011 ORCID finding)

Document the actual blocker before choosing `java-class`:

- **Wire keys unreachable as expression variables** — ORCID v3.0 keys are
  hyphenated at every level (`orcid-identifier`, `credit-name`,
  `activities-summary`, `disambiguation-source`); linkml-map expression
  variables are identifiers, so underscore aliases resolve to `None`.
- **Imperative control flow** — name precedence, *first* employment with a
  named organisation, conditional identifier derivation, drop of non-matching
  identifiers. These are ordered `if`/`continue`/`return` operations.
- **Eager evaluation** — `${...} case()` evaluates eagerly, so lazy per-slot
  conditionals that only raise on taken branches are not expressible without
  engine hacks.

If the mapping is plain field/path/conditional mapping, use `linkml-map`
instead. `java-class` is the escape hatch, not the default.

## Repository conventions

Transformation folder: `schema/transformations/<source>__to__<target>/`
(e.g. `orcid__to__regimo/`), carrying exactly one descriptor kind — either
`map.linkml-map.yaml` **or** `map.java-class.yaml`, never both.

Reference layout (`schema/transformations/orcid__to__regimo/`):

| Path | Role |
|---|---|
| `map.java-class.yaml` | Descriptor — `id`, `kind: java-class`, `source_schema`, `target_schema`, `source_class`, `target_class`, `java_class`, `java_source`, `plan`, `template`, `generator`, `build` (`dir`, `pom`, `jar`, `main_class`) |
| `plan.yaml` | Reviewable, **self-describing** source of rules + generator contract |
| `template/<Class>.java.jinja2` | Jinja2 template producing the Java class |
| `java/pom.xml` | Standalone Maven project (Jackson databind, JUnit 5, shade plugin with `mainClass`) building the fat jar |
| `java/src/main/java/.../<Class>.java` | **Generated, checked in** — never hand-edited |
| `java/src/test/java/.../<Class>Test.java` | JUnit test of the rules |
| `verify_<slice>.py` | Slice verification (discovery, contract, generator `--check`, A/B equivalence, loud failures) |
| `README.md` | Provenance: cards/commits, rules, driver responsibilities, how to verify |
| `../patterns_<nick>.md` | Rule/provenance log, same table format as `patterns.md` |

- Descriptor id URI: `https://w3id.org/edo/trafos/<source>-to-<target>`.
- The generated class exposes `Map<String,Object> transform(Map<String,Object>)`
  and a CLI `main` reading **one JSON object on stdin**, writing the mapped JSON
  object on stdout, errors to stderr with exit code 1 (loud, never silent, never
  fabricate).
- **Driver responsibilities stay in the socket**, not the transformation:
  HTTP fetch with injectable transport, identifier normalisation/validation,
  requested-vs-record mismatch verification, `Statement` IRI, name search,
  `Notification` / publish / dry-run. Document them in the descriptor
  description, README and patterns log.

## The self-describing `plan.yaml` contract (REF-013)

The generator carries **no transformation-specific rules**. Everything it needs
must be declared in `plan.yaml`:

```yaml
plan_version: 1                    # must be 1
id: ...                            # plan URI
title: ...
description: |...                  # provenance, why procedural, pointers
source_class: OrcidPublicRecord    # must match descriptor source_class
target_class: Person               # must match descriptor target_class

target_bindings:                   # class -> role -> target slot (validated on target schema)
  Person:
    name: name
    identifier: identifier
    affiliated_with: affiliated_with
  Organization:
    name: name
    identifier: identifier
  Identifier:
    identifier_value: identifier_value
    identifier_type: identifier_type

target_enums:                      # enum -> permitted values + slot binding
  IdentifierTypeEnum:
    permitted: [orcid, ror]
    slot: {class: Identifier, slot: identifier_type}

contract:                          # generic validation + source-path walking
  source_paths:
    - ref: identifier.path
    - ref: affiliation.path
      must_end_on_class: true
    - ref: affiliation.path
      append_refs: [affiliation.organization_key, affiliation.name_key]
      label: plan.affiliation organization/name keys
  required_true:
    - affiliation.first_with_name
  enum_fields:
    identifier.identifier_type: IdentifierTypeEnum
    affiliation.ror.identifier_type: IdentifierTypeEnum

# ...then the actual rule sections (identifier, name, affiliation, ...) with
# stable rule ids (O1–O6) that the verify script and patterns log reference.
```

Contract semantics enforced by `schema/codegen/generate_java_transformation.py`:

- `contract.source_paths[]`: `ref` is a **dotted key into the plan** resolved to a
  concrete path; `append_refs` appends the referenced scalar values as trailing
  path segments; the final path is walked through the **induced slots** of the
  source LinkML class (`SchemaView`) and fails if any key is not a slot;
  `must_end_on_class: true` asserts the path lands on a schema class;
  `label` names the path in error messages.
- `contract.required_true[]`: dotted plan keys whose value must be `true`.
- `contract.enum_fields`: dotted plan key → `target_enums` key; the plan value
  must be a `permitted` value of that enum, the enum must exist on the target
  schema, and the bound slot must have that enum as its range.
- `target_bindings`: every class/role/slot must exist on the target schema.
- Plan scalars must be **non-empty** — but whitespace-only strings such as
  `join_with: " "` are valid; validate with `value == ""`, **not** `.strip()`.

## Template context and filters

The generic generator renders the template (`StrictUndefined`, trailing newline
kept) with:

- `plan` — the parsed plan (templates read their own keys directly, e.g.
  `plan.identifier.path`, `plan.target_bindings.Person.name`);
- provenance/descriptor values: `generator_label`, `descriptor_label`,
  `plan_label`, `plan_sha`, `source_schema_label` / `_id` / `_sha`,
  `target_schema_label` / `_id` / `_sha`, `map_id`, `map_id_expr`, `map_title`,
  `source_class` / `_expr`, `target_class` / `_expr`, `java_package`,
  `java_class_name`.

Filters: `java_string` (Java string literal escaping), `java_string_list`
(Java `List.of(...)`/list of string literals). Use provenance vars in the
generated file header (no timestamps; repo-relative paths + sha256 only).

## Generator (generic)

`schema/codegen/generate_java_transformation.py`:

- discovers `schema/transformations/*/map.java-class.yaml`; `--descriptor <path>`
  selects a single one; no hardcoded default transformation;
- `--check` does not write and fails on drift (unified diff; missing file is
  drift too);
- raises `GenerationError` loudly for descriptor/plan/schema problems;
- deterministic output: re-running with unchanged inputs prints `unchanged`.

```sh
.venv/bin/python schema/codegen/generate_java_transformation.py
.venv/bin/python schema/codegen/generate_java_transformation.py --check
mvn -q -B -f schema/transformations/orcid__to__regimo/java/pom.xml test package
```

## Runtime and discovery

- `rdmo_steward.transform_registry` discovers both kinds
  (`VALID_KINDS = ("linkml-map", "java-class")`); a `java-class` spec requires
  `id`, `source_schema`, `target_schema`, `java_class`, `java_source`.
- `regimo_core.socket.run_transformation(spec_ref, source, roots=[...])`
  dispatches on the descriptor `kind`: `linkml-map` → the linkml-map engine;
  `java-class` → `run_java_class` (builds the fat jar with
  `mvn -q -B -f <pom> -DskipTests package` when missing or stale, runs the CLI
  contract, maps failures to `JavaClassRunError`, a subclass of `MapRunError`).
- `resolve_transformation_path(key, roots=[...])` accepts both artifact kinds.
- Sockets pick the method explicitly: e.g. `ORCIDResolver(method="bespoke" |
  "java-class")`, `impl_kind` on the socket subscription.

## Workflow

1. **Prove and record the declarative failure.** Note on the card which
   linkml-map constructs were attempted and why they fail. Keep the bespoke
   baseline runnable for A/B comparison.
2. **Author the descriptor** `map.java-class.yaml` (all keys above; provenance
   in `description: |`).
3. **Author `plan.yaml`** — metadata + `target_bindings` + `target_enums` +
   `contract` + the rule sections with stable rule ids. Keep all rule values
   here (paths, join strings, guards, error messages, regexes, prefixes),
   never in the generator.
4. **Author the template** reading `plan.*` directly; emit the class contract
   (`transform`, CLI `main`, loud error type) and the path/wildcard helpers.
5. **Add the Maven project** (`pom.xml` with shade plugin `mainClass`, JUnit
   test) and generate the class; commit the generated source.
6. **Write `verify_<slice>.py`** (repo venv, `sys.path` bootstrap like
   `verify_person.py`) covering:
   - `rdmo_steward.transform_registry.discover` clean, spec found with
     `kind == "java-class"`, id, java class;
   - descriptor contract (paths resolve, `plan` schema checks, `build`);
   - generator `--check` invoked **without `--descriptor`** so discovery is
     exercised;
   - generated class markers/contract;
   - rule ids present in `patterns_<nick>.md`;
   - A/B equivalence of the bespoke baseline and the Java-class result on all
     shared fixtures (plus Statement IRI / driver content);
   - loud failures on both methods (missing values, mismatch).
   Exit 0/1 with a loud per-check report (`N/N checks passed`).
7. **Update docs:** `schema/transformations/<folder>/README.md`,
   `patterns_<nick>.md` (rules table + provenance bespoke → plan → generator →
   verify), `schema/transformations/README.md` current list and
   `map.java-class.yaml` convention, and the card outcome.
8. **Commit logically** (artifact + docs + card outcome), never the generated
   file without its plan/template.

## Lessons from REF-012 → REF-013 (follow these)

- **Keep codegen generic.** REF-012 shipped the generator with hardcoded
  `DEFAULT_DESCRIPTOR`, `TARGET_SLOTS`, `IDENTIFIER_TYPE_ENUM`, an ORCID-shaped
  plan grammar and `*_expr` template vars. REF-013 removed all of it: the plan
  is self-describing (`target_bindings`, `target_enums`, `contract`) and the
  generator only interprets the contract generically. A new transformation must
  need **zero** edits under `schema/codegen/`.
- **Refactors must keep generated Java byte-identical.** When moving logic
  between generator and plan, the only acceptable header diff is the
  `plan.yaml` sha256 provenance line (expected because the plan changed).
  Check with `shasum -a 256` before/after and `--check`.
- **Don't bake ORCID-shaped keys into the generator's validator.** Validate
  through the plan's `contract` (dotted refs + `append_refs`) against
  `SchemaView` induced slots — the generic mechanism reused by every future
  procedural map.
- **Whitespace is a valid scalar** (`join_with: " "`): non-empty check is
  `value == ""`.
- **Rule ids are contract.** `verify_person.py` asserts the O1–O6 rule ids at
  fixed plan keys; don't restructure without updating the verify script and
  patterns log.
- **Discovery must be exercised**: `verify_person.py` runs the generator
  `--check` with no `--descriptor` argument.
- **Keep the driver thin.** Fetch, normalisation, mismatch verification,
  Statement IRI, notification/publish stay in the socket; the transformation
  only maps the record (and fails loudly on missing/invalid inputs).
- **A/B the bespoke baseline** on all fixtures and on loud-failure cases; keep
  both methods selectable (`method="bespoke" | "java-class"`).
- **Prefer pattern logs as provenance**: tabular rule rows + a
  bespoke → plan/template → generated class → verify table pointing at the
  verify checks per rule.

## Don'ts

- Don't hand-edit the generated Java class — edit `plan.yaml` or the template
  and regenerate.
- Don't put transformation rules, slot names, enum values, messages or a default
  descriptor in `schema/codegen/`.
- Don't encode driver concerns (fetch, verification, publish) in the template.
- Don't delete the bespoke baseline while slices are in flight.
- Don't rename the descriptor kind: it is always `map.java-class.yaml` with
  `kind: java-class`, and the folder carries exactly one descriptor kind.
