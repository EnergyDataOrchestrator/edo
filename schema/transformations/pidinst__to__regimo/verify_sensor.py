#!/usr/bin/env python
"""verify_sensor.py — slice verification for the PIDINST Sensor derivation (PI1–PI10).

Card REF-011 (declarative ``pidinst__to__regimo``): compiles the bespoke
``socket-instrument`` PIDINST mapping table (``SERVICE_MAPPINGS`` entries
``kit-sms`` and ``b2inst``) into one linkml-map specification.

Verifies (against ``testing/sockets/pidinst/sms-device.json`` and
``testing/sockets/pidinst/b2inst-record.json`` — the fixture shapes of
``components/socket-instrument/tests/test_instrument_resolver.py``):
  * map discovery/validity via ``rdmo_steward.transform_registry.discover``
  * the map contract (id, relative source/target schema paths resolve,
    the single ``Sensor`` class derivation, README present)
  * PI1–PI9 (KIT SMS shape): title, model, manufacturer, sensor_type (plain
    label "Weather station"), identifier handle; ``serial_number`` and
    ``description`` absent
  * PI2/PI5/PI8/PI10 (B2INST shape): title, manufacturer, sensor_type URI,
    identifier handle; ``model``, ``serial_number`` and ``description`` absent
  * synthetic edge cases: title fallback short_name -> long_name, empty
    values omitted (None), empty B2INST list guard, absent shape both ways
  * the non-None mapped slots match the bespoke socket resolver expectations

Run with the repo venv from the repo root:
  .venv/bin/python schema/transformations/pidinst__to__regimo/verify_sensor.py
Exit 0 = pass, 1 = deviation (loud report).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for _p in (REPO / "components/socket-rdmo/rdmo-steward/src",):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import yaml  # noqa: E402
from linkml_map.transformer.object_transformer import ObjectTransformer  # noqa: E402
from linkml_runtime import SchemaView  # noqa: E402
from rdmo_steward.transform_registry import discover  # noqa: E402

MAP_FILE = HERE / "map.linkml-map.yaml"
SRC_SCHEMA = REPO / "schema/ontology/sockets/socket-instrument/pidinst-schema.yaml"
TGT_SCHEMA = REPO / "schema/target_models/regimo/regimo-schema.yaml"
FIXTURE_DIR = REPO / "testing/sockets/pidinst"
MAP_ID = "https://w3id.org/edo/trafos/pidinst-to-regimo"
HANDLE = "21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8"

EXPECTED_SMS = {
    "title": "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation",
    "model": "FS6002",
    "manufacturer": "FuehlerSysteme eNET International GmbH",
    "sensor_type": "Weather station",
    "identifier": {"identifier_value": HANDLE, "identifier_type": "handle"},
}
EXPECTED_B2INST = {
    "title": "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation - "
             "FuehlerSysteme eNET International GmbH  - FS6002",
    "manufacturer": "FuehlerSysteme eNET International GmbH",
    "sensor_type": "https://sms-cv.helmholtz.cloud/sms/cv/api/v1/"
                   "equipmenttypes/108/",
    "identifier": {"identifier_value": HANDLE, "identifier_type": "handle"},
}

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(ok), detail))


def linkml_transformer() -> ObjectTransformer:
    tr = ObjectTransformer(unrestricted_eval=True)
    tr.source_schemaview = SchemaView(str(SRC_SCHEMA))
    tr.load_transformer_specification(str(MAP_FILE))
    tr.target_schemaview = SchemaView(str(TGT_SCHEMA))
    return tr


def derivation(tr: ObjectTransformer, name: str):
    """Explicit class-derivation picker (the skill's ambiguity lesson)."""
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == name)


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURE_DIR / name).read_text(encoding="utf-8"))


def map_record(tr: ObjectTransformer, record: dict) -> dict:
    return tr.map_object(record, source_type="PidinstRecord",
                         class_derivation=derivation(tr, "Sensor"))


def non_none(sensor: dict) -> dict:
    """The socket resolver omits empty fields; linkml-map keeps None keys."""
    return {k: v for k, v in sensor.items() if v is not None}


def check_discovery_and_contract() -> None:
    spec = yaml.safe_load(MAP_FILE.read_text(encoding="utf-8"))
    if not isinstance(spec, dict):
        raise ValueError(f"{MAP_FILE}: expected a YAML mapping")
    check("contract:id", spec.get("id") == MAP_ID,
          f"id={spec.get('id')!r}")
    for key, target in (("source_schema", SRC_SCHEMA),
                        ("target_schema", TGT_SCHEMA)):
        raw = spec.get(key)
        resolved = (MAP_FILE.parent / raw).resolve() if raw else None
        check(f"contract:{key}",
              resolved == target.resolve(),
              f"{raw!r} -> {resolved} (expected {target.resolve()})")
    derivs = sorted(spec.get("class_derivations") or {})
    check("contract:class_derivations",
          derivs == ["Sensor"],
          f"class derivations={derivs}")
    check("contract:README", (HERE / "README.md").is_file(),
          "provenance README present")

    result = discover([REPO / "schema/transformations"])
    check("discovery:no_errors", not result.errors,
          f"errors={[str(e) for e in result.errors]}")
    found = next((s for s in result.specs if s.key == "pidinst__to__regimo"), None)
    check("discovery:spec_found", found is not None,
          f"keys={[s.key for s in result.specs]}")
    if found is not None:
        check("discovery:spec_id", found.id == MAP_ID, f"id={found.id!r}")
        check("discovery:class_count", found.class_count == 1,
              f"class_count={found.class_count}")
        check("discovery:source_schema",
              "pidinst-schema.yaml" in found.source_schema,
              f"source_schema={found.source_schema!r}")
        check("discovery:target_schema",
              "regimo-schema.yaml" in found.target_schema,
              f"target_schema={found.target_schema!r}")


def check_sms(tr: ObjectTransformer) -> tuple[dict, dict]:
    record = load_fixture("sms-device.json")
    attrs = record["data"]["attributes"]
    sensor = map_record(tr, record)

    # PI1-PI9: expected literals matching the socket resolver test.
    for slot, want in EXPECTED_SMS.items():
        got = sensor.get(slot)
        check(f"SMS:{slot}", got == want, f"want={want!r} got={got!r}")

    # empty source fields are omitted, never invented (socket asserts not in content)
    check("SMS:serial_number_absent", sensor.get("serial_number") is None,
          f"serial_number={sensor.get('serial_number')!r}")
    check("SMS:description_absent", "description" not in sensor,
          f"keys={sorted(sensor)}")
    check("SMS:content_keys",
          set(non_none(sensor)) == {"title", "model", "manufacturer",
                                    "sensor_type", "identifier"},
          f"non-None keys={sorted(non_none(sensor))}")

    # cross-check against the source attrs (guards fixture drift)
    check("SMS:fixture_short_name",
          attrs["short_name"] == EXPECTED_SMS["title"],
          f"short_name={attrs['short_name']!r}")
    check("SMS:fixture_device_type_name",
          attrs["device_type_name"] == EXPECTED_SMS["sensor_type"],
          f"device_type_name={attrs['device_type_name']!r}")
    check("SMS:fixture_identifier",
          attrs["persistent_identifier"]
          == EXPECTED_SMS["identifier"]["identifier_value"],
          f"persistent_identifier={attrs['persistent_identifier']!r}")
    return record, sensor


def check_b2inst(tr: ObjectTransformer) -> tuple[dict, dict]:
    record = load_fixture("b2inst-record.json")
    meta = record["metadata"]
    sensor = map_record(tr, record)

    for slot in ("title", "manufacturer", "sensor_type", "identifier"):
        want = EXPECTED_B2INST[slot]
        got = sensor.get(slot)
        check(f"B2INST:{slot}", got == want, f"want={want!r} got={got!r}")

    check("B2INST:model_absent", sensor.get("model") is None,
          f"model={sensor.get('model')!r}")
    check("B2INST:serial_number_absent", sensor.get("serial_number") is None,
          f"serial_number={sensor.get('serial_number')!r}")
    check("B2INST:description_absent", "description" not in sensor,
          f"keys={sorted(sensor)}")
    check("B2INST:content_keys",
          set(non_none(sensor)) == {"title", "manufacturer", "sensor_type",
                                    "identifier"},
          f"non-None keys={sorted(non_none(sensor))}")

    # cross-check against the source metadata (guards fixture drift)
    check("B2INST:fixture_name", meta["Name"] == EXPECTED_B2INST["title"],
          f"Name={meta['Name']!r}")
    check("B2INST:fixture_manufacturer",
          meta["Manufacturer"][0]["manufacturerName"]
          == EXPECTED_B2INST["manufacturer"],
          f"Manufacturer={meta['Manufacturer']!r}")
    check("B2INST:fixture_sensor_type",
          meta["InstrumentType"][0]["instrumentTypeIdentifier"]
              ["instrumentTypeIdentifierValue"]
          == EXPECTED_B2INST["sensor_type"],
          f"InstrumentType={meta['InstrumentType']!r}")
    check("B2INST:fixture_identifier",
          meta["Identifier"]["identifierValue"]
          == EXPECTED_B2INST["identifier"]["identifier_value"],
          f"Identifier={meta['Identifier']!r}")
    return record, sensor


def check_synthetic(tr: ObjectTransformer, sms_record: dict,
                    b2inst_record: dict) -> None:
    def synthetic_sms(**changes) -> dict:
        doc = copy.deepcopy(sms_record)
        doc["data"]["attributes"].update(changes)
        return map_record(tr, doc)

    def synthetic_b2inst(meta_changes: dict | None = None,
                         remove_meta: tuple[str, ...] = ()) -> dict:
        doc = copy.deepcopy(b2inst_record)
        for key in remove_meta:
            doc["metadata"].pop(key, None)
        if meta_changes:
            doc["metadata"].update(meta_changes)
        return map_record(tr, doc)

    # PI1: SMS title falls back short_name -> long_name.
    s = synthetic_sms(short_name="", long_name="Long Name")
    check("SMS:PI1:fallback_long_name", s.get("title") == "Long Name",
          f"title={s.get('title')!r}")
    # PI1: both empty -> omitted (None), never invented.
    s = synthetic_sms(short_name="", long_name="")
    check("SMS:PI1:both_empty_omitted", s.get("title") is None,
          f"title={s.get('title')!r}")
    # PI1: long_name missing entirely -> null-safe, omitted.
    doc = copy.deepcopy(sms_record)
    doc["data"]["attributes"].pop("long_name", None)
    doc["data"]["attributes"]["short_name"] = ""
    s = map_record(tr, doc)
    check("SMS:PI1:long_name_missing_omitted", s.get("title") is None,
          f"title={s.get('title')!r}")

    # PI3/PI4/PI6/PI7/PI9: empty SMS fields are omitted (None).
    s = synthetic_sms(model="")
    check("SMS:PI3:empty_model_omitted", s.get("model") is None,
          f"model={s.get('model')!r}")
    s = synthetic_sms(manufacturer_name="")
    check("SMS:PI4:empty_manufacturer_omitted",
          s.get("manufacturer") is None,
          f"manufacturer={s.get('manufacturer')!r}")
    s = synthetic_sms(serial_number="SN-1")
    check("SMS:PI6:serial_number_maps", s.get("serial_number") == "SN-1",
          f"serial_number={s.get('serial_number')!r}")
    s = synthetic_sms(serial_number="")
    check("SMS:PI6:empty_serial_number_omitted",
          s.get("serial_number") is None,
          f"serial_number={s.get('serial_number')!r}")
    s = synthetic_sms(device_type_name="")
    check("SMS:PI7:empty_sensor_type_omitted",
          s.get("sensor_type") is None,
          f"sensor_type={s.get('sensor_type')!r}")
    s = synthetic_sms(persistent_identifier="")
    check("SMS:PI9:empty_identifier_omitted", s.get("identifier") is None,
          f"identifier={s.get('identifier')!r}")

    # PI2/PI5/PI8/PI10: empty / missing B2INST fields are omitted (None)
    # and empty lists never raise on indexing.
    s = synthetic_b2inst({"Name": ""})
    check("B2INST:PI2:empty_title_omitted", s.get("title") is None,
          f"title={s.get('title')!r}")
    s = synthetic_b2inst({"Manufacturer": []})
    check("B2INST:PI5:empty_manufacturer_list_omitted",
          s.get("manufacturer") is None,
          f"manufacturer={s.get('manufacturer')!r}")
    s = synthetic_b2inst({"InstrumentType": []})
    check("B2INST:PI8:empty_instrument_type_list_omitted",
          s.get("sensor_type") is None,
          f"sensor_type={s.get('sensor_type')!r}")
    s = synthetic_b2inst({"InstrumentType": [{"instrumentTypeName": "X"}]})
    check("B2INST:PI8:missing_instrument_type_identifier_omitted",
          s.get("sensor_type") is None,
          f"sensor_type={s.get('sensor_type')!r}")
    s = synthetic_b2inst({"Identifier": {"identifierType": "Handle",
                                         "identifierValue": ""}})
    check("B2INST:PI10:empty_identifier_omitted", s.get("identifier") is None,
          f"identifier={s.get('identifier')!r}")
    s = synthetic_b2inst(remove_meta=("Identifier",))
    check("B2INST:PI10:missing_identifier_omitted",
          s.get("identifier") is None,
          f"identifier={s.get('identifier')!r}")

    # PI11: neither shape present -> everything omitted, description absent.
    s = map_record(tr, {})
    check("BOTH:empty_record_all_none",
          all(s.get(k) is None for k in ("title", "model", "manufacturer",
                                         "serial_number", "sensor_type",
                                         "identifier"))
          and "description" not in s,
          f"sensor={s!r}")


def main() -> int:
    check_discovery_and_contract()
    tr = linkml_transformer()
    sms_record, _ = check_sms(tr)
    b2inst_record, _ = check_b2inst(tr)
    check_synthetic(tr, sms_record, b2inst_record)

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("\nFAIL — deviations:")
        for name, _, detail in failed:
            print(f"  - {name}: {detail}")
        return 1
    print("PASS — PIDINST Sensor slice (PI1–PI10) verified against "
          "testing/sockets/pidinst/{sms-device,b2inst-record}.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
