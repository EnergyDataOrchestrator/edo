# pidinst__to__regimo — PIDINST service record → regimo

> Authored 2026-12-19 under card **REF-011** (socket resolver linkml-maps).
> The spec id is `https://w3id.org/edo/trafos/pidinst-to-regimo`; the target
> schema is `regimo-schema.yaml` in `schema/target_models/regimo/`. The source
> schema is `pidinst-schema.yaml` in
> `schema/ontology/sockets/socket-instrument/` (extended backward-compatibly
> with the envelope classes for both service shapes).

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the mapping logic (one `Sensor` class derivation populated from
the root source class `PidinstRecord`). Rule log:
[`../patterns.md`](../patterns.md) (section "PIDINST → Internes Format",
rules PI1–PI14).

## Provenance

* **Card:** **REF-011** — socket resolver linkml-maps and shared generic map
  runner. Trigger: REF-010 shipped the PID resolvers with interim Python
  mapping tables (`SERVICE_MAPPINGS` in
  `components/socket-instrument/src/socket_instrument/resolver.py`).
* **Bespoke baseline:** `socket_instrument.resolver` — `SERVICE_MAPPINGS`
  entries `kit-sms` (KIT SMS device JSON:API) and `b2inst` (HZDR B2INST
  record), `_first_non_empty` path walk, `_map_fields` omission rule,
  `_verify_identifier`, `resolve`.
* **Fixtures:** `testing/sockets/pidinst/sms-device.json` and
  `testing/sockets/pidinst/b2inst-record.json` reuse the exact shapes from
  `components/socket-instrument/tests/test_instrument_resolver.py`
  (`SMS_DEVICE` / `B2INST_RECORD`) so the verify output matches the socket
  test expectations. (`testing/pidinst/charlie.json` is a 0-byte leftover and
  is not used.)
* **Related cards:** REF-010, REF-011, FEAT-015, CF2-004, CF2-012.

## Input contract

The instrument resolver passes the fetched service record **as-is** as one
`PidinstRecord` object — either:

1. **KIT SMS device JSON:API document** (source classes `SmsDeviceResource` /
   `SmsDeviceAttributes`):

   ```json
   {"data": {"attributes": {
     "short_name": "…", "long_name": "",
     "manufacturer_name": "FuehlerSysteme eNET International GmbH",
     "model": "FS6002", "serial_number": "",
     "device_type_name": "Weather station",
     "description": "", "persistent_identifier": "21.11157/…"}}}
   ```

2. **B2INST record** (source class `B2instMetadata`):

   ```json
   {"id": "yc77c-d6x23",
    "metadata": {
      "Name": "…",
      "Identifier": {"identifierType": "Handle", "identifierValue": "<HANDLE>"},
      "InstrumentType": [{"instrumentTypeName": "Weatherstation",
        "instrumentTypeIdentifier": {
          "instrumentTypeIdentifierType": "URL",
          "instrumentTypeIdentifierValue": "https://sms-cv…/equipmenttypes/108/"}}],
      "Manufacturer": [{"manufacturerName": "FuehlerSysteme eNET International GmbH"}],
      "LandingPage": "https://sms.atmohub.kit.edu/devices/67"}}
   ```

Both envelope slots (`data`, `metadata`) are optional on the root class; each
slot expression selects whichever shape is present with a lazy conditional
(`X if data else Y`). Unknown input keys raise in linkml-map's
`dynamic_object`, so all fixture keys (and the full KIT SMS device payload
keys) are declared as source slots.

## Mapping (regimo `Sensor`)

| Target slot | SMS source (`data/attributes/…`) | B2INST source (`metadata/…`) | Rule |
|---|---|---|---|
| `title` | `short_name`, falling back to `long_name` | `Name` | PI1, PI2 |
| `model` | `model` | *(none)* | PI3 |
| `manufacturer` | `manufacturer_name` | `Manufacturer/0/manufacturerName` | PI4, PI5 |
| `serial_number` | `serial_number` | *(none)* | PI6 |
| `sensor_type` | `device_type_name` (plain label) | `InstrumentType/0/instrumentTypeIdentifier/instrumentTypeIdentifierValue` (URI) | PI7, PI8 |
| `identifier` | `persistent_identifier` | `Identifier/identifierValue` | PI9, PI10 |

Empty source fields (or empty lists) map to `None` — omitted, never invented.
linkml-map's `map_object` keeps keys whose derived value is `None`; a driver
may drop `None`-valued entries when building `Statement.content` (the socket
test's `"…" not in content` assertions correspond to `None`/omitted).

## Driver responsibilities (outside the map)

The map carries only the field mapping. The executing driver
(`socket_instrument.resolver`, later the generic map runner) keeps:

* HTTP fetch via the injectable `Transport`; handle API resolution
  (`https://hdl.handle.net/api/handles/<handle>`); service selection by the
  resolved URL prefix; the B2INST URL prefix → API prefix rewrite
  (`https://b2inst.gwdg.de/records/` → `https://b2inst.gwdg.de/api/records/`).
* **Identifier verification and overwrite:** the source record's persistent
  identifier must match the requested handle (missing or mismatch is a loud
  `ResolverError`); the driver then overwrites `content["identifier"]` with
  the verified requested handle (`{"identifier_value": handle,
  "identifier_type": "handle"}`). The map already produces the same typed
  Identifier shape from the source record.
* Loud `ResolverError` on unresolvable handles / unmapped services.
* Statement IRI `https://hdl.handle.net/<handle>` (`regimo_core.pid`),
  `Notification.emit`, `Socket.publish`/dry-run.

## Documented omissions and known discrepancies

* **`description` is NOT mapped** — the regimo `Sensor` class has no
  `description` slot. The bespoke `SENSOR_SLOTS` lists it, but the fixture and
  real SMS records carry `description: ""` and B2INST carries none; the socket
  tests assert `"description" not in content`.
* **B2INST `instrumentTypeName` label dropped** ("Weatherstation"); only the
  equipment-type URI survives in `sensor_type`.
* **Opaque / unmapped**: B2INST `LandingPage` and `id`; SMS envelope `type`,
  `id`, `links`, `relationships`, `jsonapi`; SMS attributes the resolver never
  reads (status, inventory number, timestamps, flags, owner groups, keywords,
  manufacturer URI, …).
* **Known range discrepancy**: regimo `Sensor.sensor_type` has range
  `uriorcurie`, but the KIT SMS service provides the plain label
  `device_type_name` (`"Weather station"`). The bespoke `kit-sms` mapping
  passes that label through and the socket test expects the plain string;
  linkml-map does not reject it (expr-derived values receive no target-range
  coercion) and the map passes it through verbatim. B2INST provides the URI
  (`…/equipmenttypes/108/`).

## Verification

Run from the repo root with the parent `.venv` (linkml-map 0.5.2):

```sh
.venv/bin/python schema/transformations/pidinst__to__regimo/verify_sensor.py
```

`verify_sensor.py` (Django-free, exit 0/1) checks:

* contract (map id, relative source/target schemas resolve, single `Sensor`
  class derivation, README present);
* discovery (`rdmo_steward.transform_registry.discover([Path("schema/transformations")])`)
  has no errors and finds `pidinst__to__regimo` with the expected id;
* SMS fixture → expected title / model / manufacturer / `sensor_type`
  `"Weather station"` / identifier handle; `serial_number` and `description`
  absent; non-None keys match the socket resolver expectations;
* B2INST fixture → expected title / manufacturer / sensor_type URI /
  identifier handle; `model`, `serial_number` and `description` absent;
  non-None keys match the socket resolver expectations;
* synthetic edge cases: `short_name` → `long_name` fallback, empty fields and
  empty lists omitted (`None`), missing optional attributes, empty record.
