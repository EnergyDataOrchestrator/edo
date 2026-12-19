---
id: "REF-008 — SMS → regimo declarative linkml-map (re-authoring the removed SMS source map)"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; feasibility steps 03/06/07)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - transformation
  - linkml-map
  - sms
  - declarative
---

> **Trigger:** feasibility report open item #4 — "**SMS-Wiederanbindung als deklarative Quelle** (sms linkml-map)" (`projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md` line 372) and the verified absence of `schema/transformations/sms__to__regimo/map.linkml-map.yaml`. The SMS source schema and sample records exist; the declarative map does not, while code and docs still point at its default path.

# [[REF-008-sms-to-regimo-declarative-map]] — SMS → regimo declarative linkml-map

## Business Context
> **As a** Pigeon workflow user / EDO maintainer
> **I want** `schema/transformations/sms__to__regimo/map.linkml-map.yaml` authored declaratively from the SMS source schema to regimo
> **So that** feasibility steps 03/06/07 can transform SMS device/property records into regimo again without bespoke engine logic, and Pigeon can show a real map/verdict instead of a missing default path.

## Current state (verified 2026-12-19, code)
- **Source side exists:**
  - `schema/source_models/sms/sms-source-schema.yaml` (hand-authored SMS device/property LinkML schema, CF1-007), `sms-erd.mmd`, `README.md` (includes the scenario sensor FS6002, device 67, properties 157–161).
  - Sample SMS records: `testing/sms/device-67.json` and `testing/sms/device-67-property-{157,158,159,160,161}-*.json`.
  - Rule catalogue: `schema/transformations/patterns.md` still carries the SMS → internal-format rules **S1–S16** (section "SMS → Internes Format", around line 180ff).
- **Map is missing:**
  - `schema/transformations/` currently contains only `madmp__to__regimo/`, `pigeon__to__rdmo/`, `pigeon__to__madmp/`, `rdmo__to__madmp/`; there is no `sms__to__regimo/` folder.
  - `schema/transformations/README.md:39-47` records that `sms__to__regimo` was **removed 2026-12-06** because its spec carried transformation knowledge outside linkml/linkml-map (SMS JSON:API envelope unwrapping was done by the engine); the knowledge is to be re-expressed inside the maps of the chain.
- **Stale references to the removed map:**
  - `infrastructure/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py:114-120`:
    `SMS_MAP_DEFAULT = SCHEMA_TRAFO_DIR / "sms__to__regimo" / "map.linkml-map.yaml"`,
    `COLUMNS_MAP_DEFAULT = SCHEMA_TRAFO_DIR / "columns__to__regimo" / "map.linkml-map.yaml"`;
    module docstring (lines 10–16) names the `sms__to__regimo` map and rules S1–S16;
    `transform()` uses `SMS_MAP_DEFAULT` as default (lines 364–368);
    the CLI option `--sms-map` defaults to `str(SMS_MAP_DEFAULT)` (lines 517–519).
  - `schema/transformations/agnostic-trip.md` still lists `sms__to__regimo/map.linkml-map.yaml` (and `columns__to__regimo/map.linkml-map.yaml`) among the map files.
- **Related cards:** [[CF1-005-SMS-sensor-description]], [[CF1-007-LinkML-descriptions]], [[CF1-010-SMS-device-properties]], [[CF2-003-DMP-SMS-regimo]], [[CF2-004-LinkML-Map]], [[CF2-005-DMP-SMS-linkage]] (one-sided Dataset→Sensor PID; internal-format join key sensor PID), [[FEAT-015-transformation-registry]].

## Scope
1. **Author the map** `schema/transformations/sms__to__regimo/map.linkml-map.yaml` with
   `source_schema = ../../source_models/sms/sms-source-schema.yaml` and
   `target_schema = ../../target_models/regimo/regimo-schema.yaml`, following the
   **linkml-map-seed** procedure and the S1–S16 rules in `patterns.md`.
2. **Keep all logic inside the map** (FEAT-015 paradigm): JSON:API envelope unwrapping,
   device → Sensor, `device_properties[]` → `sosa:observes` MeasuredProperty, URI passthrough
   for CV terms, datasheet overrides where SMS is null/contradictory (e.g. range −40…+80 °C,
   accuracy ±0.3 K, resolution 0.1 K), and documented omissions. If the engine cannot express
   something, reshape the schema or use map expressions — **no bespoke driver**.
3. **Verify per slice** against `testing/sms/device-67*.json` with seed/verify scripts;
   record the verdict/evidence and any intentional differences from the earlier CF2-003/004
   behaviour.
4. **Resolve the stale references:** make `agnostic_trip.py` defaults/docstring agree with
   the restored map (or no longer name a missing file); resolve or explicitly track the
   sibling stale `columns__to__regimo` default; update
   `schema/transformations/agnostic-trip.md`.
5. **Document provenance** in `schema/transformations/sms__to__regimo/README.md` (cards,
   engine, verification) and update `schema/transformations/README.md` current-transformations
   list.
6. **Tests** for map discovery/validity and verify scripts; preserve existing tests.
7. **Out of scope:** re-authoring `columns__to__regimo` (unless decided separately), changing
   the S1–S16 catalogue semantics, changing the SMS source schema beyond what declarative
   mapping requires.

## Done Means…
- `schema/transformations/sms__to__regimo/map.linkml-map.yaml` exists, is discovered by
  `rdmo_steward.transform_registry.discover`, and transforms the sample SMS records into
  regimo with a recorded verify verdict.
- Transformation logic lives in the map (no engine-side envelope unwrapping or bespoke
  driver); schema/doc changes are documented.
- Stale defaults/doc references in `agnostic_trip.py` and `agnostic-trip.md` are corrected
  or explicitly tracked.
- Tests/verify scripts green; `schema/transformations/README.md` and the folder README
  updated.

## Notes / Decisions
- **Decision (2026-12-04, FEAT-015):** every transformation is fully described by a
  linkml-map TransformationSpecification; engines are generic drivers.
- **Decision (2026-12-06):** the old `sms__to__regimo` spec was removed because envelope
  unwrapping lived in the engine; the knowledge is re-expressed inside maps of the chain.
- The report notes the SMS datasets were conserved and the pattern exists — the gap is the
  declarative map, not the source data.

## Outcome (2026-12-19)
- Delivered (commit `76d01bd`): `schema/transformations/sms__to__regimo/` restored declaratively — `map.linkml-map.yaml` (rules S1–S16), `README.md`, `verify_sensor.py`, `verify_measured_property.py`. The JSON:API envelope classes (`SmsBundle`, `DeviceDocument`, `DeviceResource`, `DevicePropertyDocument`, `DevicePropertyResource`) were added to `schema/source_models/sms/sms-source-schema.yaml`, so the map addresses the envelope paths itself and the engine-side `_prepare_sms_attributes` unwrapping helper was removed.
- Verified: `verify_sensor.py` 31/31 checks; `verify_measured_property.py` 80/80 checks; full-map equivalence to the old CF2-004 report (`device-67.json` + properties 157–161); `rdmo_steward.transform_registry.discover` clean for `madmp__to__regimo` + `sms__to__regimo`.
- Follow-ups: `agnostic_trip.py` (infrastructure `329c673`) now resolves the restored default and no longer pins a missing `columns__to__regimo` default; `schema/transformations/README.md` current-transformations list updated. S5 (handle minting) remains manual/provenance, S6 (sensor IRI) remains serializer subject context — documented in the folder README.

## Traceability
- Report: `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md`
  open items #4 (line 372) and "Alte Pfade" (lines 128, 247, 263).
- [[Pigeon-EDO-Dependencies]] §2 (steps 03, 06, 07), §5 item 2.
- [[Steward-Workflow-and-Pigeon]] §2 (steps 03, 06, 07).
- Cards: [[CF2-003-DMP-SMS-regimo]], [[CF2-004-LinkML-Map]],
  [[CF2-005-DMP-SMS-linkage]], [[CF1-005-SMS-sensor-description]],
  [[CF1-007-LinkML-descriptions]], [[CF1-010-SMS-device-properties]],
  [[FEAT-015-transformation-registry]].
- Code/docs: `schema/source_models/sms/**`, `testing/sms/**`,
  `schema/transformations/README.md`, `schema/transformations/patterns.md`,
  `schema/transformations/agnostic-trip.md`,
  `infrastructure/fuseki-proto/tool/src/fuseki_proto/agnostic_trip.py:10-16,114-120,364-368,517-519`,
  `schema/target_models/regimo/linkage-strategy.md`.
