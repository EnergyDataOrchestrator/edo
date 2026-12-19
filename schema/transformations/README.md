# schema/transformations/ — the EDO transformation registry

**Paradigm (FEAT-015):** every EDO transformation is a **declarative,
installable artifact** discovered by convention. The default artifact kind is
still a **linkml-map TransformationSpecification** (`map.linkml-map.yaml`):
all mapping intelligence lives in the map files below, and the executing
engines (TUIs, the maDMP exporter driver, future publish pipelines) are
*generic drivers*. A new transformation is "installed" by **dropping a folder
into this tree**; the system recognises it by convention and exposes it in
every TUI (e.g. `rdmo-steward-tui transformations`, key `t`), with no code
change.

**Second artifact kind — procedural `java-class` (REF-012):** when a mapping
is not expressible as a linkml-map (the ORCID v3.0 attempt under REF-011:
hyphenated keys unreachable as linkml-map expression variables, eager
`case()`, imperative control flow), the folder carries a
`map.java-class.yaml` descriptor plus a structured `plan.yaml` and Jinja2
template that `schema/codegen/generate_java_transformation.py` renders into a
checked-in Java class (validated against the source/target LinkML schemas).
The transformation logic stays declarative and installable; only the generic
runner differs (`regimo_core.socket.run_java_class` built Maven jar, invoked
through `run_transformation` dispatch). FEAT-015 is preserved: installable
artifact + generic engine, no mapping logic in the driver.

## Layout

```
schema/transformations/
  README.md                          # this convention
  patterns.md                        # rule catalogue (P/S/C) behind the specs
  patterns_<nick>.md                 # temporary per-slice rule logs (merged later)
  <source>__to__<target>/            # one folder per transformation
    map.linkml-map.yaml              # THE declarative specification (default kind)
    OR map.java-class.yaml           # procedural java-class descriptor (REF-012)
    plan.yaml + template/ + java/    # java-class artifacts (plan, template, checked-in Java)
    README.md                        # provenance: cards, engine, verification
    verify_*.py                      # slice verify scripts
```

Naming rules:

* Folder name: `<source>__to__<target>` (double underscore), lower-kebab
  schema nicknames, e.g. `answers__to__madmp`, `dmp__to__regimo`.
* The declarative specification file is **always** `map.linkml-map.yaml`; the
  procedural descriptor is **always** `map.java-class.yaml` — never renamed.
* A folder carries exactly one of the two descriptor kinds.
* `source_schema` / `target_schema` inside the spec point at the canonical
  LinkML schemas (repo paths or URIs).

### `map.java-class.yaml` convention (REF-012)

Required keys: `id`, `kind: java-class`, `source_schema`, `target_schema`,
`java_class`, `java_source`; optional/declared: `source_class`,
`target_class`, `plan`, `template`, `generator`, `build` (`dir`, `pom`,
`jar`, `main_class`). `java_source` is **generated and checked in; never
hand-edited** — edit `plan.yaml` or the template and regenerate with
`schema/codegen/generate_java_transformation.py` (`--check` fails on drift).
The generator is **generic** (REF-013): it discovers `map.java-class.yaml`
descriptors and validates/renders the **self-describing** `plan.yaml`
(`target_bindings`, `target_enums`, `contract.source_paths`/`required_true`/
`enum_fields`) against the LinkML schemas — no transformation rules live in
`schema/codegen` (see `schema/codegen/README.md`).
The generated class exposes `transform(Map)` and a CLI `main` reading one
JSON object on stdin and writing the mapped JSON object on stdout; the
shared runner builds the jar on demand and maps failures to a loud
`JavaClassRunError`. Driver responsibilities (fetch, identifier
verification/mismatch, Statement IRI, notification/publish) stay in the
socket, unchanged.

Current transformations (domain layering — questionary → RDMO → maDMP →
regimo, see `schema/README.md`):

* `madmp__to__regimo` (CF2-004, P1–P47; renamed from `dmp__to__regimo`,
  2026-12-06) — maDMP → regimo, fully declarative (no driver knowledge).
* `sms__to__regimo` (CF2-004, S1–S16; re-authored 2026-12-19 under REF-008)
  — SMS device/property JSON:API records → regimo, fully declarative: the
  JSON:API envelope is addressed inside the map via the envelope classes in
  `schema/source_models/sms/sms-source-schema.yaml`; verified by
  `verify_sensor.py` (S1–S6) and `verify_measured_property.py` (S7–S16).
* `doi__to__regimo` (REF-011) — DataCite DOI JSON:API → regimo
  `Publication`; rules D1–D2 in `patterns.md`; verified by
  `verify_publication.py`.
* `ror__to__regimo` (REF-011) — ROR v2 record → regimo `Organization` /
  `Funder`; rules R1–R4 in `patterns.md`; verified by
  `verify_organization.py` / `verify_funder.py`.
* `pidinst__to__regimo` (REF-011) — PIDINST service record (KIT SMS JSON:API
  / B2INST) → regimo `Sensor`; rules PI1–PI14 in `patterns.md`;
  verified by `verify_sensor.py`.
* `orcid__to__regimo` (REF-012) — ORCID v3.0 public record → regimo
  `Person`; **procedural `java-class`** (the declarative attempt failed,
  see `patterns_orcid.md`); rules O1–O6 in `patterns_orcid.md`; generated
  class `org.edo.transformations.orcid.OrcidToRegimo`; verified by
  `verify_person.py`.
* `pigeon__to__rdmo` — pigeon → standard RDMO domain. **To be authored.**
* `pigeon__to__madmp` — pigeon → maDMP. **To be re-authored declaratively**
  (legacy baseline in the folder).
* `rdmo__to__madmp` — standard RDMO domain → maDMP. **Blocked, not
  authored:** the declarative feasibility finding (2026-12-19, REF-014,
  `rdmo__to__madmp/README.md`) puts it in the same class as ORCID (no
  answer-store source schema, imperative presence rules, engine gaps,
  target-schema divergences). Path decision (answer-envelope source schema
  + procedural `java-class`, or hybrid) is open (REF-009).

Removed 2026-12-06 — their specs carried transformation knowledge *outside*
linkml/linkml-map (driver assembly, engine-level adaptation), which violates
the FEAT-015 paradigm; recoverable from git history, and their knowledge is
to be re-expressed inside the maps of the chain above:

* `answers__to__madmp` (driver assembly concerns; bespoke
  `transformation_madmp.py` + `verify_*.py`)
* `columns__to__regimo` (rule C6 node matching done by the executing tool;
  not re-authored — `agnostic_trip.py` no longer pins a default, pass
  `--columns-map` explicitly)

(2026-12-19: `sms__to__regimo` restored declaratively under REF-008.)

(Legacy note: renamed from `*__to__internal` 2026-12-04, DDD Phase 1 —
`regimo` is the named interlingua; the target schema file
`regimo-schema.yaml` in `schema/target_models/regimo/`.)

## Legacy flat specs

Retired 2026-12-04 (CF2-012-T01-S03): the three founding specs now live in
their `<source>__to__<target>/` folders. The legacy rule (a `*.linkml-map.yaml`
file placed directly in a scanned root is also recognised, trafos-style) is
kept in the discovery contract for tolerance, but **no canonical spec lives
flat** anymore; new transformations must use the folder layout.

## Discovery contract

`rdmo_steward.transform_registry.discover(roots)`:

1. scans each root for `**/map.linkml-map.yaml`, `**/map.java-class.yaml`,
   then the legacy flat `*.linkml-map.yaml`;
2. validates each candidate — linkml-map: required keys `id`,
   `source_schema`, `target_schema`, non-empty `class_derivations`;
   java-class: `kind: java-class`, `id`, `source_schema`, `target_schema`,
   `java_class`, `java_source`; unknown `kind` is loud;
3. returns valid specs **and loud errors** — a malformed spec never silently
   disappears; it shows up as `ERROR <path>` in every TUI. Each `TransformSpec`
   exposes `kind` (`linkml-map` | `java-class`) and `java_class`.

Roots scanned by default: this folder plus anything listed in the
`EDO_TRANSFORMATIONS_ROOTS` environment variable (`os.pathsep`-separated).
The CLI accepts repeatable `--root` to override.

## Executing a transformation

The registry only *finds* specs. Execution is the job of the generic runner in
`core/src/regimo_core/socket.py`: `run_transformation` dispatches on the
descriptor kind (`linkml-map` → linkml-map ObjectTransformer, e.g. as used by
`agnostic-trip`, CF2-004; `java-class` → the generated Maven jar). Each spec's
folder README records which engine realises it and its verification status.
Socket declarations expose the selected method through `impl_kind`.

Sockets are parameterised (`bespoke`, `linkml-map`, `java-class`), but the
**default is derived from the transformation folder** under
`schema/transformations/<spec_ref>/` — never from a hardcoded default:
`map.linkml-map.yaml` present → `linkml-map`; else only
`map.java-class.yaml` present → `java-class`; when both exist,
`linkml-map` wins. `bespoke` is never chosen implicitly and stays explicitly
selectable via `method="bespoke"` (REF-011 Wave 2).

## Related cards

* FEAT-015 — Declarative transformation registry (linkml-map-first)
* CF2-012 — registry story (discovery + TUI exposure)
* CF2-004 — the provenance of the first three linkml-map specs
