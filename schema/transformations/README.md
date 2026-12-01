# schema/transformations/ — the EDO transformation registry

**Paradigm (FEAT-015):** every EDO transformation is **fully described by a
linkml-map TransformationSpecification**. The executing engines (TUIs, the
maDMP exporter driver, future publish pipelines) are *generic drivers* — all
mapping intelligence lives in the map files below. A new transformation is
"installed" by **dropping a folder into this tree**; the system recognises it
by convention and exposes it in every TUI (e.g. `rdmo-questionary-tui
transforms`, key `t`), with no code change.

## Layout

```
schema/transformations/
  README.md                          # this convention
  <source>__to__<target>/            # one folder per transformation
    map.linkml-map.yaml              # THE specification — all mapping logic
    README.md                        # provenance: cards, engine, verification
```

Naming rules:

* Folder name: `<source>__to__<target>` (double underscore), lower-kebab
  schema nicknames, e.g. `answers__to__madmp`, `madmp__to__internal`.
* The specification file is **always** `map.linkml-map.yaml` — never renamed.
* `source_schema` / `target_schema` inside the spec point at the canonical
  LinkML schemas (repo paths or URIs).

## Legacy flat specs

Until a spec migrates (CF2-012-T01-S03), a `*.linkml-map.yaml` file placed
**directly** in a scanned root is also recognised (trafos-style). The registry
lists it, but the target state is one folder per transformation.

## Discovery contract

`rdmo_questionary_tui.transform_registry.discover(roots)`:

1. scans each root for `**/map.linkml-map.yaml`, then `*.linkml-map.yaml`;
2. validates each candidate (required keys `id`, `source_schema`,
   `target_schema`, non-empty `class_derivations`);
3. returns valid specs **and loud errors** — a malformed spec never silently
   disappears; it shows up as `ERROR <path>` in every TUI.

Roots scanned by default: this folder plus anything listed in the
`EDO_TRANSFORMATIONS_ROOTS` environment variable (`os.pathsep`-separated).
The CLI accepts repeatable `--root` to override.

## Executing a transformation

The registry only *finds* specs. Execution is the job of a linkml-map engine
(e.g. the ObjectTransformer used by `agnostic-trip`, CF2-004). Each spec's
folder README records which engine realises it and its verification status.

## Related cards

* FEAT-015 — Declarative transformation registry (linkml-map-first)
* CF2-012 — registry story (discovery + TUI exposure)
* CF2-004 — the provenance of the first three linkml-map specs
