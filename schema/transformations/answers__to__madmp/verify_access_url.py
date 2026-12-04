#!/usr/bin/env python
"""verify_access_url.py — equivalence harness for the answers__to__madmp access-url slice.

CF1-009-T03 acceptance: the mapped decision
  project/dataset/uri (published OEP table URL) -> dataset.distribution[after]/access_url
must be expressible as a linkml-map derivation.

IMPORTANT: since CF1-009-T05 the bespoke baseline fills the AFTER-distribution
access_url from project/dataset/uri itself. Therefore this harness verifies
engine EQUALITY:

  1. the linkml side maps the dataset/uri row to AccessUrl(access_url=<text>) exactly,
  2. every other row maps to access_url=None (driver-side filter, like Cost/Host),
  3. the bespoke after-distribution access_url equals the linkml derivation for
     the same row, while the during-distribution access_url (storage/uri) is
     unchanged.

Django-free (parent .venv), same engine pattern as verify_cost.py / verify_host.py.
Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(contains no dataset/uri row — the value comes from the live project dump behind
the CF1-009-T01 triage, cluster (c)) + the synthetic rows from cluster (c).

Exit code 0 = spec holds, 1 = deviation (loud report).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]
EXPORTER = REPO / "components/socket-rdmo/madmp-exporter"
GROUND_TRUTH = REPO / "testing/rdmo/project-measurement-02/ground-truth-answers.json"

sys.path.insert(0, str(EXPORTER / "src"))
sys.path.insert(0, str(EXPORTER / "tests"))

from rdmo_madmp_exporter.renderer import MaDMPRenderer  # noqa: E402
from fakes import FakeExport  # type: ignore[import-not-found]  # noqa: E402
from linkml_map.transformer.object_transformer import ObjectTransformer  # noqa: E402
from linkml_runtime import SchemaView  # noqa: E402

HERE = Path(__file__).resolve().parent
SRC_SCHEMA = HERE / "answers-source-schema.yaml"
TGT_SCHEMA = REPO / "infrastructure/fuseki-proto/inputs/linkml/05_P05_S05_madmp-schema.yaml"
MAP_FILE = HERE / "map.linkml-map.yaml"
MAPPING_FILE = EXPORTER / "src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml"

URI_ATTR = "project/dataset/uri"
EXPECTED_URL = ("https://openenergyplatform.org/database/tables/"
                "bnetza_mastr_rli_v2_5_5_biomass_clean")  # cluster (c) of the triage
STORAGE_URI_ATTR = "project/dataset/storage/uri"  # bespoke during-distribution source


def load_ground_truth() -> list[dict]:
    data = json.loads(GROUND_TRUTH.read_text())
    rows = data["answers"] if isinstance(data, dict) else data
    return rows


def linkml_transformer() -> ObjectTransformer:
    tr = ObjectTransformer(unrestricted_eval=True)
    tr.source_schemaview = SchemaView(str(SRC_SCHEMA))
    tr.load_transformer_specification(str(MAP_FILE))
    tr.target_schemaview = SchemaView(str(TGT_SCHEMA))
    return tr


def derivation(tr: ObjectTransformer, name: str):
    """Explicit class derivation (Cost/Host/AccessUrl all populate from
    AnswerRow — map_object is ambiguous without it)."""
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == name)


def row(attribute: str, text: str | None) -> dict:
    return {"attribute": attribute, "set_prefix": "", "set_index": 0,
            "collection_index": 0, "text": text, "value": text,
            "unit": None, "option": None}


def linkml_access_url(row_dict: dict) -> dict | None:
    """Row-level AccessUrl derivation; driver filters access_url=None rows."""
    tr = linkml_transformer()
    src = dict(row_dict)
    src.setdefault("set_prefix", "")
    src.setdefault("set_index", 0)
    src.setdefault("collection_index", 0)
    src.setdefault("unit", None)
    src.setdefault("option", None)
    obj = tr.map_object(src, source_type="AnswerRow",
                        class_derivation=derivation(tr, "AccessUrl"))
    return obj if obj.get("access_url") is not None else None


def bespoke_distributions(rows: list[dict], mapping: dict) -> list[dict]:
    provider = FakeExport(rows)
    renderer = MaDMPRenderer(mapping, provider)
    dists: list[dict] = []
    dmp = renderer.get_dmp()
    for dataset in dmp.get("dataset", []) or []:
        dists.extend(dataset.get("distribution", []) or [])
    return dists


def main() -> int:
    mapping = yaml.safe_load(MAPPING_FILE.read_text())
    if not isinstance(mapping, dict):
        raise SystemExit(f"mapping is not a mapping: {MAPPING_FILE}")
    rows = load_ground_truth()
    problems: list[str] = []

    # 1. linkml maps the dataset/uri row to the expected literal
    uri_row = row(URI_ATTR, EXPECTED_URL)
    obj = linkml_access_url(uri_row)
    if obj is None:
        problems.append(f"linkml: {URI_ATTR} row mapped to access_url=None (expected AccessUrl)")
    elif obj.get("access_url") != EXPECTED_URL:
        problems.append(f"linkml: access_url={obj.get('access_url')!r}, expected {EXPECTED_URL!r}")
    print(f"1. linkml {URI_ATTR} -> AccessUrl(access_url={obj.get('access_url')!r})" if obj
          else f"1. linkml {URI_ATTR} -> None")

    # 1b. second candidate (CF2-013-T01-S01): the during-distribution source
    #     storage/uri joins the AccessUrl derivation; the driver places it on
    #     the during distribution
    storage_obj = linkml_access_url(row(STORAGE_URI_ATTR, "https://example.org/storage/dataset-1"))
    storage_url = storage_obj.get("access_url") if storage_obj else None
    if storage_obj is None or storage_url != "https://example.org/storage/dataset-1":
        problems.append(f"linkml: {STORAGE_URI_ATTR} row no longer maps to AccessUrl after the "
                        "CF2-013-T01-S01 candidate extension")
    print(f"1b. linkml {STORAGE_URI_ATTR} -> AccessUrl(access_url={storage_url!r}) (during candidate)")

    # 2. every non-candidate row -> access_url=None (driver filters, like Cost/Host)
    mapped = [r for r in rows if linkml_access_url(r) is not None]
    if mapped:
        problems.append(f"linkml: {len(mapped)} non-uri ground-truth rows mapped to an AccessUrl "
                        f"(driver must filter): {[r['attribute'] for r in mapped]}")
    print(f"2. non-uri ground-truth rows ({len(rows)}) -> access_url=None: "
          f"{'OK' if not mapped else 'FAIL'}")

    # 3. engine equality (CF1-009-T05): the bespoke baseline now fills the
    #    after-distribution access_url from dataset/uri itself — its value must
    #    equal the linkml AccessUrl derivation, with the during access_url
    #    (storage/uri) unchanged
    dataset_row = row("project/dataset/id", "10.5445/IR/1000162908")
    storage_row = row(STORAGE_URI_ATTR, "https://example.org/storage/dataset-1")
    after_dists = bespoke_distributions(rows + [dataset_row, storage_row, uri_row], mapping)
    during = next((d for d in after_dists
                   if d.get("title") == "Storage during the project"), {})
    after = next((d for d in after_dists
                  if d.get("title") == "Preservation after the project"), {})
    print(f"3. engine equality: during access_url={during.get('access_url')!r} | "
          f"after access_url={after.get('access_url')!r} | "
          f"linkml AccessUrl={(obj.get('access_url') if obj else None)!r}")
    if during.get("access_url") != "https://example.org/storage/dataset-1":
        problems.append("bespoke: during-distribution access_url from storage/uri not "
                        "emitted — baseline behaviour changed, re-check the mapped decision")
    if after.get("access_url") != EXPECTED_URL:
        problems.append(f"engine mismatch: bespoke after access_url={after.get('access_url')!r} "
                        f"!= linkml {EXPECTED_URL!r} (CF1-009-T05 parity broken)")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — linkml access-url slice maps dataset/uri -> AccessUrl(access_url) exactly; "
          "storage/uri maps as the during candidate (CF2-013-T01-S01); all other rows filtered; "
          "bespoke baseline emits the same after access_url (engine equality, CF1-009-T05) and "
          "keeps the during access_url from storage/uri.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
