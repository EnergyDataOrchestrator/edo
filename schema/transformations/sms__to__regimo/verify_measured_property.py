#!/usr/bin/env python
"""verify_measured_property.py — slice verification for the MeasuredProperty
derivation (S7–S16).

Card REF-008 (declarative ``sms__to__regimo``): the map carries the whole
SMS -> regimo transformation, including the JSON:API envelope unwrapping and
the datasheet overrides (S10–S12).

Verifies (against ``testing/sms/device-67-property-{157..161}-*.json``):
  * map discovery/validity via ``rdmo_steward.transform_registry.discover``
  * S16: each ``device_properties[]`` document becomes one ``sosa:observes``
    MeasuredProperty (5 fixtures, input order preserved); an empty property
    list maps to no observes
  * S7–S9, S13–S15: URI/literal passthrough (measured quantity, title,
    unit, sampling media, compartment, aggregation type)
  * S10–S12: datasheet overrides for the air-temperature quantity
    (``…/measuredquantities/4/``: −40…+80 °C, accuracy ±0.3 K text,
    resolution 0.1 K) supersede the contradictory/null SMS record; every
    other quantity keeps its SMS values unchanged
  * synthetic S8 fallback: empty ``property_name`` falls back to
    ``property_uri`` (intentional difference to trip.py)
  * synthetic empty-value omission (S9/S13/S14/S15 -> None)
  * serializer evidence: the emitted regimo graph carries the overridden
    triples for the air-temperature node

Run with the repo venv from the repo root:
  .venv/bin/python schema/transformations/sms__to__regimo/verify_measured_property.py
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
AIR_TEMP_URI = "https://sms-cv.helmholtz.cloud/sms/cv/api/v1/measuredquantities/4/"
AIR_TEMP_ACCURACY = "±0.3 K @ 25 °C; ±1.0 K over -40…+80 °C"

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


def load_properties() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(SMS_DIR.glob("device-67-property-*.json"))]


def map_sensor(tr: ObjectTransformer, device: dict, properties: list[dict]) -> dict:
    return tr.map_object({"device": device, "device_properties": properties},
                         source_type="SmsBundle",
                         class_derivation=derivation(tr, "Sensor"))


def map_property(tr: ObjectTransformer, doc: dict) -> dict:
    return tr.map_object(doc, source_type="DevicePropertyDocument",
                         class_derivation=derivation(tr, "MeasuredProperty"))


def check_discovery_and_contract() -> None:
    spec = yaml.safe_load(MAP_FILE.read_text(encoding="utf-8"))
    if not isinstance(spec, dict):
        raise ValueError(f"{MAP_FILE}: expected a YAML mapping")
    check("contract:id", spec.get("id") == MAP_ID, f"id={spec.get('id')!r}")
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
        check("discovery:class_count", found.class_count == 2,
              f"class_count={found.class_count}")


def main() -> int:
    check_discovery_and_contract()

    device = load_device()
    props = load_properties()
    check("S16:fixture_count", len(props) == 5,
          f"property documents={len(props)}")
    tr = linkml_transformer()
    sensor = map_sensor(tr, device, props)
    observes = sensor.get("observes") or []
    check("S16:observes_count", len(observes) == 5,
          f"observes={len(observes)}")

    # S16: order preserved — one MeasuredProperty per input document.
    got_uris = [o.get("measured_quantity") for o in observes]
    want_uris = [p["data"]["attributes"]["property_uri"] for p in props]
    check("S16:order_preserved", got_uris == want_uris,
          f"got={got_uris}")

    for doc, out in zip(props, observes):
        attrs = doc["data"]["attributes"]
        uri = attrs["property_uri"]
        name = attrs["property_name"] or uri
        tag = Path(uri.rstrip("/")).name

        # S7–S9, S13–S15 passthrough.
        expected = {
            "measured_quantity": uri,
            "measured_quantity_name": name,
            "unit": attrs["unit_uri"] or None,
            "sampling_media": attrs["sampling_media_uri"] or None,
            "compartment": attrs["compartment_uri"] or None,
            "aggregation_type": attrs["aggregation_type_uri"] or None,
        }
        for slot, want in expected.items():
            check(f"S:{tag}:{slot}", out.get(slot) == want,
                  f"want={want!r} got={out.get(slot)!r}")

        # S10–S12: datasheet overrides only for air temperature.
        if uri == AIR_TEMP_URI:
            want_range = {
                "measuring_range_min": -40.0,
                "measuring_range_max": 80.0,
                "accuracy": AIR_TEMP_ACCURACY,
                "resolution": 0.1,
            }
        else:
            want_range = {
                "measuring_range_min": attrs["measuring_range_min"],
                "measuring_range_max": attrs["measuring_range_max"],
                "accuracy": attrs["accuracy"],
                "resolution": attrs["resolution"],
            }
        for slot, want in want_range.items():
            check(f"S10-12:{tag}:{slot}", out.get(slot) == want,
                  f"want={want!r} got={out.get(slot)!r}")

    # S10–S12 explicit override evidence for the air-temperature fixture.
    air_docs = [p for p in props
                if p["data"]["attributes"]["property_uri"] == AIR_TEMP_URI]
    check("S10-12:air_temp_fixture_present", len(air_docs) == 1,
          f"found={len(air_docs)}")
    air_raw = air_docs[0]["data"]["attributes"]
    air_out = next(o for o in observes
                   if o.get("measured_quantity") == AIR_TEMP_URI)
    check("S10-12:raw_sms_contradicts",
          air_raw["measuring_range_min"] == -80.0
          and air_raw["measuring_range_max"] == 60.0,
          f"raw SMS range={air_raw['measuring_range_min']}…{air_raw['measuring_range_max']}")
    check("S10-12:raw_sms_nulls",
          air_raw["accuracy"] is None and air_raw["resolution"] is None,
          f"raw accuracy={air_raw['accuracy']!r} resolution={air_raw['resolution']!r}")
    check("S10-12:override_range",
          air_out.get("measuring_range_min") == -40.0
          and air_out.get("measuring_range_max") == 80.0,
          f"out range={air_out.get('measuring_range_min')}…{air_out.get('measuring_range_max')}")
    check("S10-12:raw_values_absent",
          air_out.get("measuring_range_min") not in (-80.0, 60.0)
          and air_out.get("measuring_range_max") not in (-80.0, 60.0),
          "contradictory -80/60 SMS range not carried")
    check("S11:override_accuracy",
          air_out.get("accuracy") == AIR_TEMP_ACCURACY,
          f"accuracy={air_out.get('accuracy')!r}")
    check("S12:override_resolution",
          air_out.get("resolution") == 0.1,
          f"resolution={air_out.get('resolution')!r}")

    # S16: empty property list -> omitted (no observes).
    empty_sensor = map_sensor(tr, device, [])
    check("S16:empty_list_omitted", not empty_sensor.get("observes"),
          f"observes={empty_sensor.get('observes')!r}")

    # Synthetic S8 fallback: property_name <- property_uri.
    base = next(p for p in props if p["data"]["attributes"]["property_uri"]
                == "https://sms-cv.helmholtz.cloud/sms/cv/api/v1/measuredquantities/172/")
    s8 = copy.deepcopy(base)
    s8["data"]["attributes"]["property_name"] = ""
    out = map_property(tr, s8)
    uri = base["data"]["attributes"]["property_uri"]
    check("S8:fallback_property_uri",
          out.get("measured_quantity_name") == uri,
          f"measured_quantity_name={out.get('measured_quantity_name')!r}")

    # Synthetic passthrough for a non-overridden quantity with explicit
    # accuracy/resolution: the override must be keyed to the air-temp URI only.
    other = copy.deepcopy(base)
    other["data"]["attributes"]["accuracy"] = "±1 %"
    other["data"]["attributes"]["resolution"] = 0.5
    out = map_property(tr, other)
    check("S10-12:override_uri_scoped",
          out.get("accuracy") == "±1 %" and out.get("resolution") == 0.5,
          f"accuracy={out.get('accuracy')!r} resolution={out.get('resolution')!r}")

    # Synthetic S9/S13/S14/S15 empty URIs omitted.
    blank = copy.deepcopy(base)
    for key in ("unit_uri", "sampling_media_uri", "compartment_uri",
                "aggregation_type_uri"):
        blank["data"]["attributes"][key] = ""
    out = map_property(tr, blank)
    for slot in ("unit", "sampling_media", "compartment", "aggregation_type"):
        check(f"S:empty_{slot}_omitted", out.get(slot) is None,
              f"{slot}={out.get(slot)!r}")

    # Serializer evidence: air-temperature node carries the override triples.
    sensor_iri = f"{SMS_DEVICE_BASE}{device['data']['id']}"
    ser = GraphSerializer(SchemaView(str(INTERNAL_SCHEMA)))
    ser.serialize("Sensor", sensor, iri(sensor_iri), None)
    stmts = ser.g._stmts
    observes_stmts = stmts.get(iri(sensor_iri), [])
    check("S16:observes_triples",
          sum(1 for p, _ in observes_stmts if p == "sosa:observes") == 5,
          "five sosa:observes triples on the Sensor")
    air_nodes = [subj for subj, triples in stmts.items()
                 if ("smscv:measuredQuantity", iri(AIR_TEMP_URI)) in triples]
    check("S:air_temp_node_present", len(air_nodes) == 1,
          f"air-temp nodes={air_nodes}")
    if air_nodes:
        air_triples = stmts[air_nodes[0]]
        want_triples = [
            ("a", "sosa:ObservableProperty"),
            ("edo:measuringRangeMin", '"-40.0"^^xsd:decimal'),
            ("edo:measuringRangeMax", '"80.0"^^xsd:decimal'),
            ("edo:accuracy", f'"{AIR_TEMP_ACCURACY}"'),
            ("edo:resolution", '"0.1"^^xsd:decimal'),
        ]
        for pred, obj in want_triples:
            check(f"graph:{pred}", (pred, obj) in air_triples,
                  f"{pred}={[o for p, o in air_triples if p == pred]}")

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("\nFAIL — deviations:")
        for name, _, detail in failed:
            print(f"  - {name}: {detail}")
        return 1
    print("PASS — MeasuredProperty slice (S7–S16) verified against "
          "testing/sms/device-67-property-*.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
