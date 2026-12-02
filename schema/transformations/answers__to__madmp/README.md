# answers__to__madmp — RDMO answers → maDMP

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the transformation logic. **First migration slice (CF2-012-T03-S01):
the cost section** — the 20 audited cost leaves (CF1-008-T01-S01) expressed as
linkml-map derivations.

## Why the folder carries a source schema

[`answers-source-schema.yaml`](answers-source-schema.yaml) is the **source
contract of this transformation**: one row per RDMO answer keyed by attribute
path, exactly what the exporter's value provider
(`MaDMPRenderer.provider`: `get_value → .text / .value / .unit / .option`)
hands over. It is deliberately minimal and lives next to the map — the fuller
upstream schema with semantic slots (`01_P01_S01_rdmo-answers-schema.yaml`,
fuseki-proto inputs) is a different abstraction layer.

Target: the canonical maDMP schema
(`infrastructure/fuseki-proto/inputs/linkml/05_P05_S05_madmp-schema.yaml`);
its `Cost` class was extended with the two real maDMP 1.2 fields
(`description`, `currency_code`) for this slice — backward-compatible,
optional.

## Provenance

* **Origin:** CF2-012-T03-S01 (2026-12-04); bespoke baseline:
  `components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/`
  (`renderer.get_cost` + the cost list in `data/madmp-export.mapping.yaml`).
* **Feeds:** [[CF2-013-T01]] (renderer v2 / M1), [[CF1-009-T02]] (pilot cluster
  derivations follow this pattern).

## Engine capability notes (driver responsibilities)

Same pattern as rule C6 / the SMS JSON:API unwrap in CF2-004 — these stay
outside the map:

1. **Unanswered-row filtering** — the bespoke `get_cost` returns `None` and the
   driver skips it. The spec maps `text=None → value=None`; the driver filters
   falsy rows before transformation.
2. **Currency-CV membership** — the spec emits the raw first-3-uppercase of
   the unit (`Euro → EUR`); membership in the ISO 4217 CV
   (`options.currency_codes` of the bespoke mapping) is applied by the driver
   until the options section migrates (CF2-012-T03-S02).
3. **linkml-map `case()` evaluates branch values eagerly** — a raising branch
   poisons the whole expression; therefore the value coercion uses lazy
   conditional expressions (`int(text) if … else …`) instead of `case()` for
   the raising branches.

## Verification

[`verify_cost.py`](verify_cost.py) — Django-free harness (parent `.venv`),
compares the linkml-map output against the bespoke `get_cost` on the shared
ground truth (`testing/rdmo/project-measurement-02/ground-truth-answers.json`,
18 answered + 2 unanswered leaves) plus synthetic unit rows (`Euro`, `hours`)
for the description/currency path.

Run:

```
.venv/bin/python schema/transformations/answers__to__madmp/verify_cost.py
```

## Related cards

CF2-012-T03 · CF2-012-T03-S01 · CF1-008-T01-S01 (cost audit) · CF2-013 (TUI loop)
