#!/usr/bin/env python
"""verify_funder.py — slice verification for the Funder derivation (R1–R4).

Card REF-011 (declarative ``ror__to__regimo``): the ROR v2 → regimo mapping
that replaces the interim bespoke ``ROR_FUNDER_MAPPING`` table
(components/socket-founder/src/socket_founder/resolver.py).

Verifies:
  * map discovery/validity via ``rdmo_steward.transform_registry.discover``
  * the map contract (id, relative source/target schema paths resolve,
    Organization + Funder class derivations, provenance README present)
  * R1–R4: mapping ``testing/sockets/ror/ror-record-funder.json`` with an
    explicit ``class_derivation=derivation(tr, "Funder")`` produces
    ``{"name": "Deutsche Forschungsgemeinschaft",
    "identifier": {"identifier_value": "018mejw64",
    "identifier_type": "ror"}}``
  * the Funder derivation reuses the same R1–R3 fallbacks as Organization
    (label-only and minimal fixtures) and produces identical output for the
    same record
  * a non-funder record still maps to the same shape here: the loud
    ``required_types=("funder",)`` refusal is a driver concern and belongs to
    the socket-founder tests (components/socket-founder/tests/
    test_founder_resolver.py), not to this map layer

Driver responsibilities are outside the map: HTTP fetch, identifier
normalisation/verification (and overwriting ``content["identifier"]`` with
the verified bare id), name-search/ambiguity handling, funder type filtering,
loud ``ResolverError`` and the Statement IRI ``https://ror.org/<id>``.

Run with the repo venv from the repo root:
  .venv/bin/python schema/transformations/ror__to__regimo/verify_funder.py
Exit 0 = pass, 1 = deviation (loud report).
"""
from __future__ import annotations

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

    # R1–R4 via the explicit Funder derivation.
    funder = map_record(tr, funder_record, "Funder")
    check("R1/R4:funder_fixture_maps", funder == EXPECTED,
          f"want={EXPECTED!r} got={funder!r}")

    # The Funder derivation reuses the same R1–R3 rules as Organization.
    label_only = load_record("ror-record-label-only.json")
    mapped_label = map_record(tr, label_only, "Funder")
    check("R2:label_fallback",
          mapped_label == {
              "name": "Label Name",
              "identifier": {"identifier_value": ROR_ID,
                             "identifier_type": "ror"},
          },
          f"got={mapped_label!r}")

    minimal = load_record("ror-record-minimal.json")
    mapped_minimal = map_record(tr, minimal, "Funder")
    check("R3:first_name_fallback",
          mapped_minimal == {
              "name": "First Name",
              "identifier": {"identifier_value": ROR_ID,
                             "identifier_type": "ror"},
          },
          f"got={mapped_minimal!r}")

    org = map_record(tr, funder_record, "Organization")
    check("R1-R4:organization_and_funder_identical",
          org == funder,
          f"Organization={org!r} Funder={funder!r}")

    # Non-funder record still maps at the map layer (type filtering is
    # driver-side; the loud socket-founder pytest covers the refusal).
    non_funder = load_record("ror-record-non-funder.json")
    expected_non_funder = {
        "name": ROR_NAME,
        "identifier": {"identifier_value": "0000000aa",
                       "identifier_type": "ror"},
    }
    mapped_non_funder = map_record(tr, non_funder, "Funder")
    check("R:non_funder_maps_same_shape_driver_filters",
          mapped_non_funder == expected_non_funder,
          f"want={expected_non_funder!r} got={mapped_non_funder!r} "
          "(loud required_types=('funder',) refusal belongs to socket tests)")

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("\nFAIL — deviations:")
        for name, _, detail in failed:
            print(f"  - {name}: {detail}")
        return 1
    print("PASS — Funder slice (R1–R4) verified against testing/sockets/ror/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
