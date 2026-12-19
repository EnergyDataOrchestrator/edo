# PIDINST → Internes Format (regimo) — rule log

> **Scope:** the PIDINST instrument knowledge sources resolved by
> `socket-instrument` (`kit-sms` KIT SMS device JSON:API and `b2inst` HZDR
> B2INST record), compiled into the linkml-map transformation
> `schema/transformations/pidinst__to__regimo/` under card **REF-011**
> (rule ids `PI1`…`PI14`). This is the PIDINST companion log to
> `patterns.md` (which carries the P/S/C rule tables); authoring it was
> deliberate, keeping `patterns.md` untouched in this slice.

## Sensor class (from PIDINST service records)

Source: the record fetched as-is by `socket_instrument.resolver.PIDINSTResolver`
— either the KIT SMS device JSON:API document (`data/attributes/…`) or the
B2INST record (`metadata/…`). Target: regimo `Sensor`
(`schema/target_models/regimo/regimo-schema.yaml`). Node notation in the
Source column follows the bespoke `SERVICE_MAPPINGS` `/`-joined paths.

| # | Source (PIDINST) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| PI1 | `kit-sms` · `data/attributes/short_name` → fallback `data/attributes/long_name` | Sensor `dcterms:title` (`title`) | `direct-property-mapping` (Property-Level) + fallback | 1:1 | omit (None when both empty; `data` absent selects B2INST) |
| PI2 | `b2inst` · `metadata/Name` | Sensor `dcterms:title` (`title`) | `direct-property-mapping` (Property-Level) | 1:1 | omit (None when empty) |
| PI3 | `kit-sms` · `data/attributes/model` | Sensor `model` | `direct-property-mapping` | 1:1 | omit (B2INST carries no model) |
| PI4 | `kit-sms` · `data/attributes/manufacturer_name` | Sensor `manufacturer` | `direct-property-mapping` | 1:1 | omit |
| PI5 | `b2inst` · `metadata/Manufacturer/0/manufacturerName` | Sensor `manufacturer` | `direct-property-mapping` (list indexing) | 1:1 | omit (empty `Manufacturer` list guarded) |
| PI6 | `kit-sms` · `data/attributes/serial_number` | Sensor `serial_number` | `direct-property-mapping` | 1:1 | omit (fixture value empty) |
| PI7 | `kit-sms` · `data/attributes/device_type_name` | Sensor `sensor_type` | `direct-property-mapping` (plain label; **range discrepancy** vs `uriorcurie`, see caveats) | 1:1 | omit |
| PI8 | `b2inst` · `metadata/InstrumentType/0/instrumentTypeIdentifier/instrumentTypeIdentifierValue` | Sensor `sensor_type` | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | omit; `instrumentTypeName` label dropped |
| PI9 | `kit-sms` · `data/attributes/persistent_identifier` | Sensor `identifier` → **Identifier** node (`identifier_value`, `identifier_type: handle`) | `nesting` + `default-injection` (type `handle`) | 1:1 | omit (None when empty); driver verifies/overwrites handle |
| PI10 | `b2inst` · `metadata/Identifier/identifierValue` | Sensor `identifier` → **Identifier** node (`identifier_value`, `identifier_type: handle`) | `nesting` + `default-injection` (type `handle`) | 1:1 | omit (None when empty); driver verifies/overwrites handle |
| PI11 | record shape dispatch: `data` present → SMS; otherwise `metadata` → B2INST | all Sensor slots | `conditional-shape-selection` (lazy `X if data else Y`) | n/a | None (empty record → all slots omitted) |
| PI12 | driver-verified requested handle (after source identifier check) | Sensor `identifier` (typed node overwritten by driver) | driver-side `identifier-verification` + overwrite (not in the map) | 1:1 | loud `ResolverError` (missing/mismatch) |
| PI13 | SMS `data/attributes/description` (B2INST none) | *(none — regimo `Sensor` has no `description` slot)* | documented omission | n/a | omitted by design |
| PI14 | empty source value (`""` / absent / empty list) | all mapped slots | map-side omission (`… or None`, guarded list indexing) | n/a | omitted (None), never invented |

> **Caveats / Lost (Sensor):** regimo `Sensor.sensor_type` has range
> `uriorcurie`, but the KIT SMS service provides a plain label
> (`device_type_name` = `"Weather station"`); the bespoke `kit-sms` mapping
> passes it through and the socket test expects the plain string, so the map
> does not invent a URI (linkml-map applies no target-range coercion to
> expr-derived values; the B2INST shape does provide the equipment-type URI).
> `description` is not mapped because the target class has no such slot (the
> bespoke `SENSOR_SLOTS` lists it; fixture/real records are empty and the
> socket tests assert it absent). B2INST `instrumentTypeName` label,
> `LandingPage`, B2INST `id`, SMS envelope `type`/`id`/`links`/`relationships`/
> `jsonapi`, and SMS attributes the resolver never reads (status, inventory
> number, timestamps, flags, owner groups, keywords, manufacturer URI) are not
> carried.

## Provenance trace (bespoke → linkml-map → verify)

Bespoke baseline: `components/socket-instrument/src/socket_instrument/resolver.py`
(`SERVICE_MAPPINGS`, `_first_non_empty`, `_map_fields`, `_verify_identifier`,
`resolve`). Map: `schema/transformations/pidinst__to__regimo/map.linkml-map.yaml`
(one class derivation `Sensor`, populated_from `PidinstRecord`). Verify:
`schema/transformations/pidinst__to__regimo/verify_sensor.py`.

| Rule | Bespoke baseline (`SERVICE_MAPPINGS` / resolver) | Map derivation (`class_derivations.Sensor.slot_derivations`) | Verify check(s) |
|---|---|---|---|
| PI1 | `kit-sms` `fields["title"] = ["data/attributes/short_name", "data/attributes/long_name"]` (`_first_non_empty`) | `title` (SMS branch) | `SMS:title`, `SMS:PI1:fallback_long_name`, `SMS:PI1:both_empty_omitted`, `SMS:PI1:long_name_missing_omitted` |
| PI2 | `b2inst` `fields["title"] = ["metadata/Name"]` | `title` (B2INST branch) | `B2INST:title`, `B2INST:PI2:empty_title_omitted` |
| PI3 | `kit-sms` `fields["model"] = ["data/attributes/model"]` | `model` | `SMS:model`, `SMS:PI3:empty_model_omitted` |
| PI4 | `kit-sms` `fields["manufacturer"] = ["data/attributes/manufacturer_name"]` | `manufacturer` (SMS branch) | `SMS:manufacturer`, `SMS:PI4:empty_manufacturer_omitted` |
| PI5 | `b2inst` `fields["manufacturer"] = ["metadata/Manufacturer/0/manufacturerName"]` | `manufacturer` (B2INST branch) | `B2INST:manufacturer`, `B2INST:PI5:empty_manufacturer_list_omitted` |
| PI6 | `kit-sms` `fields["serial_number"] = ["data/attributes/serial_number"]` | `serial_number` | `SMS:serial_number_absent`, `SMS:PI6:serial_number_maps`, `SMS:PI6:empty_serial_number_omitted`, `B2INST:serial_number_absent` |
| PI7 | `kit-sms` `fields["sensor_type"] = ["data/attributes/device_type_name"]` | `sensor_type` (SMS branch) | `SMS:sensor_type`, `SMS:PI7:empty_sensor_type_omitted` |
| PI8 | `b2inst` `fields["sensor_type"] = ["metadata/InstrumentType/0/instrumentTypeIdentifier/instrumentTypeIdentifierValue"]` | `sensor_type` (B2INST branch) | `B2INST:sensor_type`, `B2INST:PI8:empty_instrument_type_list_omitted`, `B2INST:PI8:missing_instrument_type_identifier_omitted` |
| PI9 | `kit-sms` `identifier_path="data/attributes/persistent_identifier"` (`_verify_identifier`) + `content["identifier"]` | `identifier` (SMS branch) | `SMS:identifier`, `SMS:PI9:empty_identifier_omitted` |
| PI10 | `b2inst` `identifier_path="metadata/Identifier/identifierValue"` (`_verify_identifier`) + `content["identifier"]` | `identifier` (B2INST branch) | `B2INST:identifier`, `B2INST:PI10:empty_identifier_omitted`, `B2INST:PI10:missing_identifier_omitted` |
| PI11 | `_mapping_for(url)` selects `kit-sms` vs `b2inst` by URL prefix (driver) | all slot `expr`s: `X if data else Y` | `SMS:*`, `B2INST:*`, `BOTH:empty_record_all_none` |
| PI12 | `resolve()`: `_verify_identifier` then `content["identifier"] = {"identifier_value": handle, "identifier_type": "handle"}`; `instrument_iri(handle)`; loud `ResolverError` | not in map (map produces the same Identifier shape from the source PID) | `SMS:identifier`, `B2INST:identifier`, `SMS:content_keys`, `B2INST:content_keys` |
| PI13 | `SENSOR_SLOTS` includes `"description"`; `kit-sms` `fields["description"] = ["data/attributes/description"]`; real records empty; tests assert `"description" not in content` | mapped slots omit `description` (no regimo slot) | `SMS:description_absent`, `B2INST:description_absent`, `BOTH:empty_record_all_none` |
| PI14 | `_map_fields`: `if value not in (None, ""): content[slot] = value` | every slot `expr`: `… or None` / guarded indexing | `SMS:serial_number_absent`, `SMS:PI1:both_empty_omitted`, `SMS:PI3/PI4/PI7/PI9:*empty*`, `B2INST:PI2/PI5/PI8/PI10:*`, `BOTH:empty_record_all_none` |

## Driver-side responsibilities (not in the map)

HTTP fetch (`Transport`), handle API resolution, service selection by URL
prefix, B2INST `api_prefix` rewrite (`/records/<id>` → `/api/records/<id>`),
source-handle verification and overwrite, loud `ResolverError`,
`Notification.emit`, `Socket.publish`, and the statement IRI
`https://hdl.handle.net/<handle>`.

## Documented omissions

* `description` — no regimo `Sensor` slot (PI13).
* B2INST `metadata.InstrumentType[0].instrumentTypeName` — human label
  dropped; `sensor_type` takes the URI (PI8).
* Opaque/unmapped keys: B2INST `LandingPage`, B2INST `id`; SMS envelope
  `type`/`id`/`links`/`relationships`/`jsonapi`; SMS attributes not read by
  the resolver (status, inventory number, timestamps, flags, owner groups,
  keywords, manufacturer URI).
* `sensor_type` plain label vs `uriorcurie` range discrepancy (PI7) —
  documented caveat; no fabricated URI.

## Related cards

REF-010 · REF-011 · FEAT-015 · CF2-004 · CF2-012.
