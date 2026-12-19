#!/usr/bin/env python
"""verify_sensor.py — slice verification for the Sensor derivation (S1–S6).

Card REF-008 (declarative ``sms__to__regimo``): the map must carry the whole
SMS -> regimo transformation, including the JSON:API envelope unwrapping.

Verifies (against ``testing/sms/device-67.json``):
  * map discovery/validity via ``rdmo_steward.transform_registry.discover``
  * the map contract (id, relative source/target schema paths resolve,
    Sensor + MeasuredProperty class derivations)
  * S1–S5: the Sensor derivation maps the JSON:API device document to the
    expected regimo Sensor fields (title, model, manufacturer, sensor_type,
    identifier)
  * S6: the serializer (engine-level subject context) mints the sensor IRI
    from the JSON:API ``data/id`` and emits the sosa:Sensor triples
  * synthetic edge cases: S1 fallbacks (long_name -> device URI; the
    ``device_type_name`` fallback of trip.py is intentionally NOT used),
    S2/S3/S4/S5 empty-value omission.

Run with the repo venv from the repo root:
  .venv/bin/python schema/transformations/sms__to__regimo/verify_sensor.py
Exit 0 = pass, 1 = deviation (loud report).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for _p in (REPO / "components/socket-rdmo/rdmo-steward/src",
           REPO / "infrastructure/fuseki-proto/tool/src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import yaml  # noqa: E402
from linkml_map.transformer.object_transformer import ObjectTransformer  # noqa: E402
from linkml_runtime import SchemaView  # noqa: E402
from rdmo_steward.transform_registry import discover  # noqa: E402

from fuseki_proto.agnostic_trip import (  # noqa: E402
    SMS_DEVICE_BASE,
    GraphSerializer,
    INTERNAL_SCHEMA,
    iri,
)

MAP_FILE = HERE / "map.linkml-map.yaml"
SRC_SCHEMA = REPO / "schema/source_models/sms/sms-source-schema.yaml"
TGT_SCHEMA = REPO / "schema/target_models/regimo/regimo-schema.yaml"
SMS_DIR = REPO / "testing/sms"
MAP_ID = "https://w3id.org/edo/trafos/sms-to-regimo"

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


def load_device() -> dict:
    return json.loads((SMS_DIR / "device-67.json").read_text(encoding="utf-8"))


def map_sensor(tr: ObjectTransformer, device: dict, properties: list[dict]) -> dict:
    return tr.map_object({"device": device, "device_properties": properties},
                         source_type="SmsBundle",
                         class_derivation=derivation(tr, "Sensor"))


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
          derivs == ["MeasuredProperty", "Sensor"],
          f"class derivations={derivs}")
    check("contract:README", (HERE / "README.md").is_file(),
          "provenance README present")

    result = discover([REPO / "schema/transformations"])
    check("discovery:no_errors", not result.errors,
          f"errors={[str(e) for e in result.errors]}")
    found = next((s for s in result.specs if s.key == "sms__to__regimo"), None)
    check("discovery:spec_found", found is not None,
          f"keys={[s.key for s in result.specs]}")
    if found is not None:
        check("discovery:spec_id", found.id == MAP_ID, f"id={found.id!r}")
        check("discovery:class_count", found.class_count == 2,
              f"class_count={found.class_count}")
        check("discovery:source_schema",
              "sms-source-schema.yaml" in found.source_schema,
              f"source_schema={found.source_schema!r}")
        check("discovery:target_schema",
              "regimo-schema.yaml" in found.target_schema,
              f"target_schema={found.target_schema!r}")


def main() -> int:
    check_discovery_and_contract()

    device = load_device()
    attrs = device["data"]["attributes"]
    tr = linkml_transformer()
    sensor = map_sensor(tr, device, [])

    # S1–S5: expected literals from the fixture (and the CF2-004 report).
    expected = {
        "title": "KIT-CN-IAI-Bau445-Weather-Station-Weatherstation",
        "model": "FS6002",
        "manufacturer": "FuehlerSysteme eNET International GmbH",
        "sensor_type": "https://sms-cv.helmholtz.cloud/sms/cv/api/v1/equipmenttypes/54/",
        "identifier": {
            "identifier_value": "21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8",
            "identifier_type": "handle",
        },
    }
    for slot, want in expected.items():
        got = sensor.get(slot)
        check(f"S:{slot}", got == want, f"want={want!r} got={got!r}")

    # cross-check against the source attrs (guards fixture drift)
    check("S1:short_name", attrs["short_name"] == expected["title"],
          f"short_name={attrs['short_name']!r}")
    check("S3:manufacturer_normalised",
          attrs["manufacturer_name"] != expected["manufacturer"]
          and attrs["manufacturer_name"].strip() == expected["manufacturer"],
          f"source={attrs['manufacturer_name']!r}")
    check("S4:sensor_type_passthrough",
          attrs["device_type_uri"] == expected["sensor_type"],
          f"source={attrs['device_type_uri']!r}")
    check("S5:identifier_passthrough",
          attrs["persistent_identifier"] == expected["identifier"]["identifier_value"],
          f"source={attrs['persistent_identifier']!r}")

    # S6: serializer subject context (engine-level, outside the map).
    sensor_iri = f"{SMS_DEVICE_BASE}{device['data']['id']}"
    check("S6:sensor_iri", sensor_iri == "https://sms.atmohub.kit.edu/devices/67",
          f"iri={sensor_iri}")
    ser = GraphSerializer(SchemaView(str(INTERNAL_SCHEMA)))
    ser.serialize("Sensor", sensor, iri(sensor_iri), None)
    stmts = ser.g._stmts.get(iri(sensor_iri), [])
    check("S6:rdf_type", ("a", "sosa:Sensor") in stmts, f"stmts={stmts[:3]}")
    check("S6:title_triple",
          ("dcterms:title", f'"{expected["title"]}"') in stmts,
          f"title stmts={[s for s in stmts if s[0] == 'dcterms:title']}")
    check("S6:type_triple",
          ("dcterms:type", iri(expected["sensor_type"])) in stmts,
          f"type stmts={[s for s in stmts if s[0] == 'dcterms:type']}")
    check("S6:identifier_triple",
          any(pred == "edo:identifier" for pred, _ in stmts),
          f"identifier stmts={[s for s in stmts if s[0] == 'edo:identifier']}")

    # Synthetic S1 fallbacks and empty-value omissions.
    def synthetic(**changes) -> dict:
        doc = copy.deepcopy(device)
        doc["data"]["attributes"].update(changes)
        return map_sensor(tr, doc, [])

    s = synthetic(short_name="", long_name="Long Name")
    check("S1:fallback_long_name", s.get("title") == "Long Name",
          f"title={s.get('title')!r}")
    s = synthetic(short_name="", long_name="",
                  device_type_name="Weather station")
    device_uri = f"{SMS_DEVICE_BASE}{device['data']['id']}"
    check("S1:fallback_device_uri_not_device_type_name",
          s.get("title") == device_uri,
          f"title={s.get('title')!r} (expected the device URI, NOT "
          "'Weather station' — intentional difference to trip.py)")
    s = synthetic(model="")
    check("S2:empty_model_omitted", s.get("model") is None,
          f"model={s.get('model')!r}")
    s = synthetic(manufacturer_name="")
    check("S3:empty_manufacturer_omitted", s.get("manufacturer") is None,
          f"manufacturer={s.get('manufacturer')!r}")
    s = synthetic(device_type_uri="")
    check("S4:empty_sensor_type_omitted", s.get("sensor_type") is None,
          f"sensor_type={s.get('sensor_type')!r}")
    s = synthetic(persistent_identifier="")
    check("S5:empty_identifier_omitted", s.get("identifier") is None,
          f"identifier={s.get('identifier')!r}")

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("\nFAIL — deviations:")
        for name, _, detail in failed:
            print(f"  - {name}: {detail}")
        return 1
    print("PASS — Sensor slice (S1–S6) verified against testing/sms/device-67.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
