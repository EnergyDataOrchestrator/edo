#!/usr/bin/env python
"""verify_publication.py — slice verification for the Publication derivation (D1–D2).

Card REF-011 (declarative ``doi__to__regimo``): the linkml-map spec must be the
twin of the bespoke interim ``DATACITE_MAPPING`` in
``components/socket-publication/src/socket_publication/resolver.py`` while the
resolver driver keeps HTTP fetching, DOI normalisation, DOI-mismatch
verification, loud ``ResolverError`` paths and the Statement IRI
``https://doi.org/<doi>``.

Verifies (against ``testing/doi/datacite-10.5445-ir-1000162908.json``):
  * map discovery/validity via ``rdmo_steward.transform_registry.discover``
  * the map contract (id, relative source/target schema paths resolve,
    ``Publication`` class derivation, README present, backward-compatible
    source-schema extension, every fixture key modelled)
  * D1: the ``Publication.title`` derivation maps
    ``data.attributes.titles[0].title`` (same path as the bespoke
    ``DATACITE_MAPPING.fields["title"]``)
  * D2: the ``Publication.identifier`` derivation maps
    ``data.attributes.doi`` as the typed Identifier
    ``{"identifier_value": <doi>, "identifier_type": "doi"}` (same path as
    ``DATACITE_MAPPING.identifier_path``)
  * A/B equivalence: the mapped result equals the bespoke resolver's exact
    content dict (only ``title`` + ``identifier``; no ``issued`` / ``cites`` /
    ``creators``)
  * synthetic edge cases: missing/empty titles and missing/empty DOI yield
    ``None`` (documented driver raises ``ResolverError`` before emitting);
    only ``titles[0]`` is consulted, matching the bespoke path
    ``data/attributes/titles/0/title``.

Run with the repo venv from the repo root:
  .venv/bin/python schema/transformations/doi__to__regimo/verify_publication.py
Exit 0 = pass, 1 = deviation (loud report).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for _p in (REPO / "components/socket-rdmo/rdmo-steward/src", REPO):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import yaml  # noqa: E402
from linkml_map.transformer.object_transformer import ObjectTransformer  # noqa: E402
from linkml_runtime import SchemaView  # noqa: E402
from rdmo_steward.transform_registry import discover  # noqa: E402

MAP_FILE = HERE / "map.linkml-map.yaml"
SRC_SCHEMA = REPO / "schema/ontology/sockets/socket-publication/doi-schema.yaml"
TGT_SCHEMA = REPO / "schema/target_models/regimo/regimo-schema.yaml"
FIXTURE = REPO / "testing/doi/datacite-10.5445-ir-1000162908.json"
MAP_ID = "https://w3id.org/edo/trafos/doi-to-regimo"

# The bespoke baseline's declarative paths
# (components/socket-publication/src/socket_publication/resolver.py).
BESPOKE_TITLE_PATH = "data/attributes/titles/0/title"
BESPOKE_IDENTIFIER_PATH = "data/attributes/doi"

EXPECTED_TITLE = "Semantico – Toolchain for literature classification"
EXPECTED_DOI = "10.5445/ir/1000162908"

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


def load_fixture() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def bespoke_get_path(source: object, path: str):
    """Mirror of the bespoke resolver's ``_get_path`` (``/``-joined JSON)."""
    node = source
    for part in path.split("/"):
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            return None
    return node


def map_publication(tr: ObjectTransformer, document: dict) -> dict:
    return tr.map_object(document,
                         source_type="DataCiteDocument",
                         class_derivation=derivation(tr, "Publication"))


def synthetic(fixture: dict, mutate) -> dict:
    doc = copy.deepcopy(fixture)
    mutate(doc["data"]["attributes"])
    return doc


def check_discovery_and_contract(fixture: dict) -> None:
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
          derivs == ["Publication"],
          f"class derivations={derivs}")
    check("contract:README", (HERE / "README.md").is_file(),
          "provenance README present")

    # Backward-compatible extension of the socket ontology: existing stub
    # classes/slots stay; envelope classes + opaque attribute slots are added.
    src_sv = SchemaView(str(SRC_SCHEMA))
    classes = set(src_sv.all_classes())
    for cls in ("Publication", "Creator", "DataCiteDocument",
                "DataCiteResource", "DataCiteAttributes", "DataCiteTitle"):
        check(f"contract:source_class:{cls}", cls in classes,
              f"classes={sorted(classes)}")
    slots = set(src_sv.all_slots())
    for slot in ("doi", "title", "publisher", "publication_year",
                 "resource_type", "creators", "name", "orcid", "affiliation",
                 "data", "id", "type", "attributes", "titles",
                 "publicationYear", "subjects", "language", "types",
                 "rightsList", "descriptions", "fundingReferences", "url"):
        check(f"contract:source_slot:{slot}", slot in slots,
              f"slot {slot!r} {'present' if slot in slots else 'missing'}")

    # dynamic_object calls induced_slot(key, class) for every input key at
    # every modelled level — all fixture keys must be declared slots.
    def modelled_keys(class_name: str) -> set[str]:
        return {s.name for s in src_sv.class_induced_slots(class_name)}

    check("contract:fixture_root_keys_modelled",
          set(fixture) <= modelled_keys("DataCiteDocument"),
          f"fixture={sorted(fixture)} "
          f"modelled={sorted(modelled_keys('DataCiteDocument'))}")
    check("contract:fixture_resource_keys_modelled",
          set(fixture["data"]) <= modelled_keys("DataCiteResource"),
          f"fixture={sorted(fixture['data'])} "
          f"modelled={sorted(modelled_keys('DataCiteResource'))}")
    attrs = fixture["data"]["attributes"]
    check("contract:fixture_attribute_keys_modelled",
          set(attrs) <= modelled_keys("DataCiteAttributes"),
          f"fixture={sorted(attrs)} "
          f"modelled={sorted(modelled_keys('DataCiteAttributes'))}")
    title_entry = attrs["titles"][0]
    check("contract:fixture_title_keys_modelled",
          set(title_entry) <= modelled_keys("DataCiteTitle"),
          f"fixture={sorted(title_entry)} "
          f"modelled={sorted(modelled_keys('DataCiteTitle'))}")

    result = discover([REPO / "schema/transformations"])
    check("discovery:no_errors", not result.errors,
          f"errors={[str(e) for e in result.errors]}")
    found = next((s for s in result.specs if s.key == "doi__to__regimo"), None)
    check("discovery:spec_found", found is not None,
          f"keys={[s.key for s in result.specs]}")
    if found is not None:
        check("discovery:spec_id", found.id == MAP_ID, f"id={found.id!r}")
        check("discovery:class_count", found.class_count == 1,
              f"class_count={found.class_count}")
        check("discovery:source_schema",
              "doi-schema.yaml" in found.source_schema,
              f"source_schema={found.source_schema!r}")
        check("discovery:target_schema",
              "regimo-schema.yaml" in found.target_schema,
              f"target_schema={found.target_schema!r}")


def main() -> int:
    fixture = load_fixture()
    check_discovery_and_contract(fixture)

    attrs = fixture["data"]["attributes"]

    # Bespoke baseline paths (resolver.py DATACITE_MAPPING) resolve to the
    # fixture literals the map must reproduce.
    check("D1:bespoke_path_title",
          bespoke_get_path(fixture, BESPOKE_TITLE_PATH) == EXPECTED_TITLE,
          f"path={BESPOKE_TITLE_PATH!r} "
          f"value={bespoke_get_path(fixture, BESPOKE_TITLE_PATH)!r}")
    check("D2:bespoke_path_doi",
          bespoke_get_path(fixture, BESPOKE_IDENTIFIER_PATH) == EXPECTED_DOI,
          f"path={BESPOKE_IDENTIFIER_PATH!r} "
          f"value={bespoke_get_path(fixture, BESPOKE_IDENTIFIER_PATH)!r}")
    check("fixture:title_literal", attrs["titles"][0]["title"] == EXPECTED_TITLE,
          f"titles[0]={attrs['titles'][0]!r}")
    check("fixture:doi_literal", attrs["doi"] == EXPECTED_DOI,
          f"doi={attrs['doi']!r}")

    tr = linkml_transformer()
    publication = map_publication(tr, fixture)

    # D1: title
    check("D1:title", publication.get("title") == EXPECTED_TITLE,
          f"want={EXPECTED_TITLE!r} got={publication.get('title')!r}")
    check("D1:title_matches_source",
          publication.get("title") == attrs["titles"][0]["title"],
          f"source={attrs['titles'][0]['title']!r} "
          f"mapped={publication.get('title')!r}")

    # D2: identifier typed node
    want_identifier = {
        "identifier_value": EXPECTED_DOI,
        "identifier_type": "doi",
    }
    check("D2:identifier", publication.get("identifier") == want_identifier,
          f"want={want_identifier!r} got={publication.get('identifier')!r}")
    identifier = publication.get("identifier")
    check("D2:identifier_shape",
          isinstance(identifier, dict)
          and set(identifier) == {"identifier_value", "identifier_type"},
          f"identifier={identifier!r}")
    check("D2:identifier_value",
          isinstance(identifier, dict)
          and identifier.get("identifier_value") == attrs["doi"],
          f"source={attrs['doi']!r} mapped={identifier!r}")
    check("D2:identifier_type",
          isinstance(identifier, dict)
          and identifier.get("identifier_type") == "doi",
          f"identifier={identifier!r}")

    # A/B equivalence with the bespoke resolver content dict.
    expected_content = {
        "title": EXPECTED_TITLE,
        "identifier": want_identifier,
    }
    check("A:exact_content", publication == expected_content,
          f"want={expected_content!r} got={publication!r}")
    check("A:no_extra_slots",
          set(publication) == {"title", "identifier"},
          f"keys={sorted(publication)} (issued/cites/creators must stay "
          f"unmapped for Wave 2 exact-content tests)")
    check("A:envelope_unwrapped",
          not ({"data", "id", "type", "attributes"} & set(publication)),
          f"keys={sorted(publication)}")

    # Synthetic edge cases (documented map behaviour; the driver raises
    # ResolverError for missing title / missing or mismatching DOI).
    p = map_publication(tr, synthetic(fixture, lambda a: a.update(titles=[])))
    check("D1:empty_titles_none", p.get("title") is None,
          f"titles=[] -> title={p.get('title')!r}")
    check("D1:empty_titles_identifier_intact",
          p.get("identifier") == want_identifier,
          f"identifier={p.get('identifier')!r}")

    p = map_publication(tr, synthetic(fixture, lambda a: a.pop("titles")))
    check("D1:missing_titles_none", p.get("title") is None,
          f"titles key removed -> title={p.get('title')!r}")

    p = map_publication(tr, synthetic(
        fixture, lambda a: a.update(titles=[{"title": ""}])))
    check("D1:empty_title_none", p.get("title") is None,
          f"titles=[{{'title': ''}}] -> title={p.get('title')!r}")

    p = map_publication(tr, synthetic(
        fixture,
        lambda a: a.update(titles=[{"title": ""}, {"title": "Second"}])))
    check("D1:only_first_title_consulted", p.get("title") is None,
          f"titles=[empty, 'Second'] -> title={p.get('title')!r} "
          f"(only titles[0] is consulted, matching the bespoke path "
          f"{BESPOKE_TITLE_PATH!r})")

    p = map_publication(tr, synthetic(fixture, lambda a: a.pop("doi")))
    check("D2:missing_doi_none",
          "identifier" in p and p.get("identifier") is None,
          f"doi key removed -> identifier present={('identifier' in p)!r} "
          f"value={p.get('identifier')!r}")
    check("D2:missing_doi_title_intact", p.get("title") == EXPECTED_TITLE,
          f"title={p.get('title')!r}")

    p = map_publication(tr, synthetic(fixture, lambda a: a.update(doi="")))
    check("D2:empty_doi_none",
          "identifier" in p and p.get("identifier") is None,
          f"doi='' -> identifier={p.get('identifier')!r}")

    p = map_publication(tr, synthetic(
        fixture, lambda a: (a.pop("doi"), a.pop("titles"))))
    check("D1D2:missing_both_none",
          p.get("title") is None and p.get("identifier") is None,
          f"result={p!r}")

    p = map_publication(tr, synthetic(
        fixture, lambda a: a.update(doi="10.1234/AbC")))
    check("D2:doi_case_preserved_from_source",
          p.get("identifier") == {"identifier_value": "10.1234/AbC",
                                  "identifier_type": "doi"},
          f"identifier={p.get('identifier')!r}")

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("\nFAIL — deviations:")
        for name, _, detail in failed:
            print(f"  - {name}: {detail}")
        return 1
    print("PASS — Publication slice (D1–D2) verified against "
          "testing/doi/datacite-10.5445-ir-1000162908.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
