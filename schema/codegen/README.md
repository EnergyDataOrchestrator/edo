# schema/codegen — procedural transformation generators

This folder holds the code generators used for transformations that cannot be
expressed declaratively as a linkml-map (see REF-012 in
`projecting_spaces/EDO/Artefacts/05_Cards/REF-012-procedural-transformation-java-codegen.md`
and REF-013 in
`projecting_spaces/EDO/Artefacts/05_Cards/REF-013-business-imperative-movement.md`).
The generator is **generic** — it carries no transformation-specific rules; all
procedural logic lives in the transformation artifact itself (descriptor +
self-describing `plan.yaml` + Jinja2 template).

## `generate_java_transformation.py`

Generates Java transformation classes from structured procedural plans, using
the LinkML descriptions of the source and target models for validation.

### Descriptor discovery

The generator discovers every transformation descriptor matching
`schema/transformations/*/map.java-class.yaml` (the convention from
`schema/transformations/README.md`). A single descriptor can be selected
explicitly with `--descriptor <path>`. There is no hardcoded default
transformation.

### Inputs (all declared in the transformation's `map.java-class.yaml`)

| Key | Meaning |
|---|---|
| `source_schema`, `target_schema` | LinkML schemas describing source wire format and target regimo class |
| `source_class`, `target_class` | Classes validated against those schemas |
| `plan` | Self-describing procedural plan (`plan.yaml`) — the reviewable source of the mapping rules and the generator's validation contract |
| `template` | Jinja2 template rendering the Java class |
| `java_class` | Fully qualified Java class name |
| `java_source` | Checked-in generated Java source path |
| `build` | Maven project dir / pom / fat-jar / main class used by the shared runner |

### The self-describing `plan.yaml` contract

The plan declares everything the generic generator needs, so no transformation
rules live in `schema/codegen`:

- **Metadata:** `plan_version`, `id`, `title`, `description`, `source_class`,
  `target_class` and the rule sections themselves.
- **`target_bindings`:** class → role → target slot name maps used by the
  template and validated against the target LinkML schema (class existence and
  induced slots), e.g. `Person: {name: name, identifier: identifier, ...}`.
- **`target_enums`:** enum name → `{permitted: [...], slot: {class, slot}}`;
  validated so the enum exists on the target schema, the named slot has that
  enum range, and every `permitted` value is one of the enum's permissible
  values.
- **`contract`:** validation constraints interpreted generically against the
  plan and the source schema:
  - `source_paths`: entries `{ref: <dotted plan key>, append_refs: [<dotted
    plan keys>], must_end_on_class: bool, label: str}` — resolved to concrete
    source paths and walked through the induced source-class slots via
    `SchemaView`;
  - `required_true`: dotted plan keys whose value must be `true`;
  - `enum_fields`: `{<dotted plan key>: <target_enums key>}` — the plan value
    must be a permitted value of the referenced enum.

### What the generator validates before rendering

- the descriptor has all required keys and `kind: java-class`;
- the source and target schemas load through `linkml-runtime`'s `SchemaView`,
  the declared source and target classes exist;
- the plan metadata (`plan_version`, `id`, `source_class`, `target_class`,
  `contract`) is present and well formed;
- every `contract.source_paths` entry resolves to an existing path through the
  source-class slots; `target_bindings` slots and `target_enums` exist on the
  target schema; `required_true` / `enum_fields` constraints hold;
- plan scalar values are non-empty (whitespace-only strings such as
  `join_with: " "` are valid).

### Rendering

Rendering is deterministic: no timestamps, repo-relative paths and sha256
provenance only. The Jinja2 template receives:

- `plan` — the parsed plan document (templates access their own keys, e.g.
  `plan.identifier.path`);
- provenance/descriptor values (`descriptor_rel`, `plan_rel`, `plan_sha256`,
  `source_schema_rel`, `source_schema_id`, `source_schema_sha256`, …,
  `java_class`, `generator_rel`, `rules_note`).

A `java_string` filter (Java string literal escaping) and `java_string_list`
filter (Java list of string literals) are available to templates.

The generated Java source is **checked in** and must never be hand-edited —
edit `plan.yaml` or the template and regenerate.

### Usage

```sh
# regenerate every discovered java-class transformation
.venv/bin/python schema/codegen/generate_java_transformation.py

# verify checked-in Java sources match plan + template (fails on drift)
.venv/bin/python schema/codegen/generate_java_transformation.py --check

# operate on a single descriptor
.venv/bin/python schema/codegen/generate_java_transformation.py --check \
  --descriptor schema/transformations/orcid__to__regimo/map.java-class.yaml

# build + test a generated class
mvn -q -B -f schema/transformations/orcid__to__regimo/java/pom.xml test package
```

The shared runner in `core/src/regimo_core/socket.py` (`run_transformation`
→ `run_java_class`) builds the fat jar on demand through Maven when missing or
stale and invokes the class's CLI (one JSON object on stdin, mapped JSON object
on stdout, loud errors on stderr with exit code 1).

## Adding a new procedural transformation

Drop a folder `schema/transformations/<source>__to__<target>/` with
`map.java-class.yaml`, a self-describing `plan.yaml`, a `template/`, and the
Maven project/checked-in Java. No edit to `schema/codegen` is required.
