# schema/codegen — procedural transformation generators

This folder holds the code generators used for transformations that cannot be
expressed declaratively as a linkml-map (see REF-012 in
`projecting_spaces/EDO/Artefacts/05_Cards/REF-012-procedural-transformation-java-codegen.md`).
The first generator is `generate_java_transformation.py`.

## `generate_java_transformation.py`

Generates a Java transformation class from a structured procedural plan, using
the LinkML descriptions of the source and target models for validation.

Inputs (all declared in the transformation's `map.java-class.yaml`):

| Key | Meaning |
|---|---|
| `source_schema`, `target_schema` | LinkML schemas describing source wire format and target regimo class |
| `source_class`, `target_class` | Classes validated against those schemas |
| `plan` | Structured procedural plan (`plan.yaml`) — the reviewable source of the mapping rules |
| `template` | Jinja2 template rendering the Java class |
| `java_class` | Fully qualified Java class name |
| `java_source` | Checked-in generated Java source path |
| `build` | Maven project dir / pom / fat-jar / main class used by the shared runner |

What the generator validates before rendering:

- the descriptor has all required keys and `kind: java-class`;
- the source and target schemas load through `linkml-runtime`'s `SchemaView`,
  the declared source and target classes exist, every plan source path walks
  induced source-class slots, and plan target slots / enum values exist on the
  target class;
- the plan version, rule ids, paths and helper values are well formed.

Rendering is deterministic: no timestamps, repo-relative paths and sha256
provenance only. The generated Java source is **checked in** and must never be
hand-edited — edit `plan.yaml` or the template and regenerate.

### Usage

```sh
# generate (defaults to schema/transformations/orcid__to__regimo/map.java-class.yaml)
.venv/bin/python schema/codegen/generate_java_transformation.py

# verify the checked-in Java source matches plan + template (fails on drift)
.venv/bin/python schema/codegen/generate_java_transformation.py --check

# build + test the generated class
mvn -q -B -f schema/transformations/orcid__to__regimo/java/pom.xml test package
```

The shared runner in `core/src/regimo_core/socket.py` (`run_transformation`
→ `run_java_class`) builds the fat jar on demand through Maven when missing or
stale and invokes the class's CLI (one JSON object on stdin, mapped JSON object
on stdout, loud errors on stderr with exit code 1).
