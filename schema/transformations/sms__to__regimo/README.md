# sms__to__regimo — SMS device → regimo

> Re-authored 2026-12-19 under card **REF-008**, restoring the folder that was
> removed 2026-12-06 (its old spec left the SMS JSON:API envelope unwrapping
> to the engine). Renamed from `sms__to__internal` (2026-12-04, DDD Phase 1 —
> spec id `https://w3id.org/edo/trafos/sms-to-regimo`, formerly
> `sms-to-internal`). The target schema is `regimo-schema.yaml` in
> `schema/target_models/regimo/`.

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the transformation logic (linkml-map TransformationSpecification,
rules S1–S16 of the catalogue `../patterns.md`).

## Provenance

* **Origin:** card **CF2-004** — the SMS half of the transformation catalogue
  compiled into a linkml-map spec; the map-driven twin of the hand-coded
  `trip.py` transform (CF2-003).
* **Re-authoring:** card **REF-008** (2026-12-19) — restored the folder
  declaratively (FEAT-015): the JSON:API envelope classes (`SmsBundle`,
  `DeviceDocument`, `DeviceResource`, `DevicePropertyDocument`,
  `DevicePropertyResource`) were added to `sms-source-schema.yaml` and the map
  now addresses the envelope paths itself; the engine-side
  `_prepare_sms_attributes` unwrapping helper was removed.
* **Catalogue:** `../patterns.md` (S1–S16).
* **Promoted:** vault fragment `07_Fragments/scripts/trafos/` →
  `schema/transformations/` (2026-12-01, commit `6dd8658`); migrated into this
  folder layout by **CF2-012-T01-S03** (2026-12-04); removed 2026-12-06
  (engine-side envelope unwrapping violated FEAT-015). The previous spec and
  README are recoverable from git history
  (`git show d72e5d0:schema/transformations/sms__to__regimo/`).

## Engine

`fuseki-proto agnostic-trip`
(`infrastructure/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py`) —
wires the linkml-map `ObjectTransformer` and serialises the result
schema-driven. The executing tool contains no mapping logic beyond the
engine-level responsibilities below.

Engine-level responsibilities (outside the map):

* **S6 sensor IRI:** the Sensor instance IRI
  (`https://sms.atmohub.kit.edu/devices/<data.id>`) is the serializer's
  subject context, built from the JSON:API `data/id`; it cannot be minted as
  a slot inside the map.
* **Graph serialisation:** triples are emitted schema-driven from
  `regimo-schema.yaml` by `GraphSerializer` (including the `sosa:observes`
  blank nodes for the nested `MeasuredProperty` values).
* **S5 manual handle mint** ("mint a handle fallback when the PID is absent")
  is a manual/provenance decision, not implemented declaratively; the map
  omits the Identifier node when `persistent_identifier` is empty.

## Verification

Run from the repo root with the parent `.venv` (linkml-map 0.5.2):

```sh
.venv/bin/python schema/transformations/sms__to__regimo/verify_sensor.py
.venv/bin/python schema/transformations/sms__to__regimo/verify_measured_property.py
```

* **`verify_sensor.py` (slice S1–S6, 31/31 checks):** `discover` clean;
  contract (id, relative schema paths, derivations) valid; the Sensor
  derivation maps `testing/sms/device-67.json` to the expected literals
  (title, model, manufacturer normalisation, sensor_type URI, handle
  identifier); synthetic fallbacks and empty omissions hold; the serializer
  emits the `sosa:Sensor` triples.
* **`verify_measured_property.py` (slice S7–S16, 80/80 checks):** all five
  `testing/sms/device-67-property-*.json` fixtures map to five
  `sosa:observes` MeasuredProperty nodes in input order; S7–S9/S13–S15
  passthrough holds; the air-temperature quantity
  (`…/measuredquantities/4/`) carries the datasheet overrides (−40…+80 °C,
  accuracy `±0.3 K @ 25 °C; ±1.0 K over -40…+80 °C`, resolution 0.1 K) and
  the contradictory SMS range (−80…60) is absent; all other quantities keep
  their SMS values; synthetic S8 fallback and empty-URI omissions hold; the
  serialized graph carries the overridden triples.
* **Full-map equivalence (2026-12-19):** mapping `device-67.json` +
  properties `157–161` in memory through the restored map produces a
  `transformed_sensor` byte-identical to the old CF2-004 report
  (`infrastructure/fuseki-proto/data/agnostic-trip/20261204-191356/agnostic-trip-report.json`).
* **CLI regression:** `.venv/bin/fuseki-proto agnostic-trip transform --out
  /tmp/edo-sms-check` succeeds and emits the regimo graph with the overrides.
* **Discovery:** `rdmo_steward.transform_registry.discover([Path("schema/transformations")])`
  finds `madmp__to__regimo` and `sms__to__regimo` with no errors.

### Intentional differences from CF2-003/004 behaviour

* **S1 (title):** falls back `short_name` → `long_name` → device URI
  (`patterns.md` S1), dropping the `device_type_name` intermediate fallback
  used by `trip.py`/the old map.
* **S8 (measured-quantity title):** falls back `property_name` →
  `property_uri` (`patterns.md` S8); `trip.py` omitted the title when
  `property_name` was empty.
* **S5 (identifier):** omits the Identifier node when `persistent_identifier`
  is empty instead of emitting an empty node; handle minting is manual.
* **S10–S12 overrides** are expressed as `case()` branches keyed on the
  measured-quantity URI (air temperature), equivalent to `trip.py`'s
  `DATASHEET_OVERRIDES` table.
* **Columns:** the sibling `columns__to__regimo` map was removed 2026-12-06
  and is not re-authored here; `agnostic_trip.py` no longer pins a missing
  default for it (pass `--columns-map` explicitly).

### Documented omissions (lost at source)

SMS-CV human-readable names for equipment type, property, unit, sampling
media, compartment and aggregation type are dropped (URIs survive); SMS
`label` and `status` are not carried. See `../patterns.md` S1–S16 "Lost"
notes.

## Related cards

CF2-003 · CF2-004 · CF2-012-T01-S03 (migration) · REF-008 (re-authoring)
