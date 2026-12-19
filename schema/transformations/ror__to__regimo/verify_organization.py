#!/usr/bin/env python
"""verify_organization.py — slice verification for the Organization derivation (R1–R4).

Card REF-011 (declarative ``ror__to__regimo``): the ROR v2 → regimo mapping
that replaces the interim bespoke ``ROR_MAPPING`` table
(components/socket-publisher/src/socket_publisher/resolver.py) and
``ROR_FUNDER_MAPPING`` (components/socket-founder/src/socket_founder/
resolver.py).

Verifies:
  * map discovery/validity via ``rdmo_steward.transform_registry.discover``
  * the map contract (id, relative source/target schema paths resolve,
    Organization + Funder class derivations, provenance README present)
  * R1–R4: mapping ``testing/sockets/ror/ror-record-funder.json`` with an
    explicit ``class_derivation=derivation(tr, "Organization")`` produces
    ``{"name": "Deutsche Forschungsgemeinschaft",
    "identifier": {"identifier_value": "018mejw64",
    "identifier_type": "ror"}}``
  * R1 (ror_display) wins even though the acronym is the first names[] entry
  * R2 label fallback (``ror-record-label-only.json``)
  * R3 first-name fallback (``ror-record-minimal.json``)
  * synthetic empty/absent names -> ``name`` is None
  * a non-funder record maps to the same shape — the funder ``types`` filter
    is a documented driver concern (``required_types=("funder",)`` in
    socket-founder, not in the map)

Driver responsibilities are outside the map: HTTP fetch, identifier
normalisation/verification (and overwriting ``content["identifier"]`` with
the verified bare id), name-search/ambiguity handling, funder type filtering,
loud ``ResolverError`` and the Statement IRI ``https://ror.org/<id>``.

Run with the repo venv from the repo root:
  .venv/bin/python schema/transformations/ror__to__regimo/verify_organization.py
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
SRC_SCHEMA = (
    REPO
    / "schema/ontology/sockets/socket-publisher/ror-organization-schema.yaml"
)
TGT_SCHEMA = REPO / "schema/target_models/regimo/regimo-schema.yaml"
ROR_DIR = REPO / "testing/sockets/ror"
MAP_ID = "https://w3id.org/edo/trafos/ror-to-regimo"

ROR_ID = "018mejw64"
ROR_NAME = "Deutsche Forschungsgemeinschaft"
EXPECTED = {
    "name": ROR_NAME,
    "identifier": {"identifier_value": ROR_ID, "identifier_type": "ror"},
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


def load_record(filename: str) -> dict:
    return json.loads((ROR_DIR / filename).read_text(encoding="utf-8"))


def map_record(tr: ObjectTransformer, record: dict, derivation_name: str) -> dict:
    return tr.map_object(record,
                         source_type="RorRecord",
                         class_derivation=derivation(tr, derivation_name))


def check_discovery_and_contract() -> None:
    spec = yaml.safe_load(MAP_FILE.read_text(encoding="utf-8"))
    if not isinstance(spec, dict):
        raise ValueError(f"{MAP_FILE}: expected a YAML mapping")
    check("contract:id", spec.get("id") == MAP_ID, f"id={spec.get('id')!r}")
    for key, target in (("source_schema", SRC_SCHEMA),
                        ("target_schema", TGT_SCHEMA)):
        raw = spec.get(key)
        resolved = (MAP_FILE.parent / raw).resolve() if raw else None
        check(f"contract:{key}",
              resolved == target.resolve(),
              f"{raw!r} -> {resolved} (expected {target.resolve()})")
    derivs = sorted(spec.get("class_derivations") or {})
    check("contract:class_derivations",
          derivs == ["Funder", "Organization"],
          f"class derivations={derivs}")
    check("contract:README", (HERE / "README.md").is_file(),
          "provenance README present")

    sv = SchemaView(str(SRC_SCHEMA))
    check("contract:source_has_RorRecord",
          "RorRecord" in sv.all_classes(),
          f"classes={sorted(sv.all_classes())}")
    check("contract:source_has_RorName",
          "RorName" in sv.all_classes(),
          f"classes={sorted(sv.all_classes())}")

    raw_text = MAP_FILE.read_text(encoding="utf-8")
    check("contract:documents_driver_funder_filter",
          'required_types=("funder",)' in raw_text,
          "funder types filter documented as driver concern")
    check("contract:documents_omitted_fields",
          all(field in raw_text
              for field in ("aliases", "country", "website", "grant_symbol")),
          "omitted fields documented")

    result = discover([REPO / "schema/transformations"])
    check("discovery:no_errors", not result.errors,
          f"errors={[str(e) for e in result.errors]}")
    found = next((s for s in result.specs if s.key == "ror__to__regimo"), None)
    check("discovery:spec_found", found is not None,
          f"keys={[s.key for s in result.specs]}")
    if found is not None:
        check("discovery:spec_id", found.id == MAP_ID, f"id={found.id!r}")
        check("discovery:class_count", found.class_count == 2,
              f"class_count={found.class_count}")
        check("discovery:source_schema",
              "ror-organization-schema.yaml" in found.source_schema,
              f"source_schema={found.source_schema!r}")
        check("discovery:target_schema",
              "regimo-schema.yaml" in found.target_schema,
              f"target_schema={found.target_schema!r}")


def main() -> int:
    check_discovery_and_contract()

    tr = linkml_transformer()
    funder_record = load_record("ror-record-funder.json")

    # Fixture drift guard: acronym is FIRST, ror_display is SECOND.
    names = funder_record["names"]
    check("fixture:acronym_first",
          names[0]["value"] == "DFG" and names[0]["types"] == ["acronym"],
          f"names[0]={names[0]!r}")
    check("fixture:ror_display_second",
          names[1]["value"] == ROR_NAME
          and "ror_display" in names[1]["types"],
          f"names[1]={names[1]!r}")

    # R1–R4: full mapping of the funder fixture.
    org = map_record(tr, funder_record, "Organization")
    check("R1/R4:funder_fixture_maps", org == EXPECTED,
          f"want={EXPECTED!r} got={org!r}")
    check("R1:ror_display_selected_over_first_acronym",
          org.get("name") == ROR_NAME,
          f"name={org.get('name')!r} (first fixture name is the acronym 'DFG')")
    check("R4:bare_lowercase_identifier",
          (org.get("identifier") or {}).get("identifier_value") == ROR_ID,
          f"identifier={org.get('identifier')!r}")

    # R2: label fallback.
    label_only = load_record("ror-record-label-only.json")
    expected_label = {
        "name": "Label Name",
        "identifier": {"identifier_value": ROR_ID, "identifier_type": "ror"},
    }
    mapped_label = map_record(tr, label_only, "Organization")
    check("R2:label_fallback", mapped_label == expected_label,
          f"want={expected_label!r} got={mapped_label!r}")

    # R3: first name value fallback.
    minimal = load_record("ror-record-minimal.json")
    expected_minimal = {
        "name": "First Name",
        "identifier": {"identifier_value": ROR_ID, "identifier_type": "ror"},
    }
    mapped_minimal = map_record(tr, minimal, "Organization")
    check("R3:first_name_fallback", mapped_minimal == expected_minimal,
          f"want={expected_minimal!r} got={mapped_minimal!r}")

    # Synthetic: missing names (empty list and absent key) -> name None.
    no_names = copy.deepcopy(funder_record)
    no_names["names"] = []
    mapped_no_names = map_record(tr, no_names, "Organization")
    check("R1-R3:empty_names_yields_no_name",
          mapped_no_names.get("name") is None,
          f"name={mapped_no_names.get('name')!r}")

    absent_names = copy.deepcopy(funder_record)
    absent_names.pop("names", None)
    mapped_absent_names = map_record(tr, absent_names, "Organization")
    check("R1-R3:absent_names_yields_no_name",
          mapped_absent_names.get("name") is None,
          f"name={mapped_absent_names.get('name')!r}")

    # Non-funder record still maps: type filtering is driver-side.
    non_funder = load_record("ror-record-non-funder.json")
    expected_non_funder = {
        "name": ROR_NAME,
        "identifier": {"identifier_value": "0000000aa",
                       "identifier_type": "ror"},
    }
    mapped_non_funder = map_record(tr, non_funder, "Organization")
    check("R:non_funder_maps_same_shape_driver_filters",
          mapped_non_funder == expected_non_funder,
          f"want={expected_non_funder!r} got={mapped_non_funder!r} "
          "(filtering is driver-side, documented)")

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("\nFAIL — deviations:")
        for name, _, detail in failed:
            print(f"  - {name}: {detail}")
        return 1
    print("PASS — Organization slice (R1–R4) verified against "
          "testing/sockets/ror/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
