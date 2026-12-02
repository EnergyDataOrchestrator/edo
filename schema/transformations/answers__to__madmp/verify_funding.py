#!/usr/bin/env python
"""verify_funding.py — equivalence harness for the answers__to__madmp
funding + dmp-language slice (CF2-013-T01-S01).

Acceptance: the linkml-map FunderName / FunderId / DmpLanguage derivations
must be equivalent to the bespoke ``MaDMPRenderer.get_funding`` /
``resolve_option`` semantics on the shared fixtures.

Django-free (parent .venv):
  * bespoke side: madmp-exporter ``renderer.py`` + ``tests/fakes.py``
    (FakeExport provider + FakeProject) + the bundled
    ``madmp-export.mapping.yaml``
  * linkml side: the ``map.linkml-map.yaml`` in this folder, executed by the
    linkml-map ObjectTransformer with explicit class_derivation pickers, plus
    the documented driver assembly (funder_id type default 'url', the fixed
    funding_status 'granted', the empty language_options CV drop)

Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(funder/name answered, funder/id NOT) + synthetic rows for the identifier
and language branches.

Exit code 0 = equivalent, 1 = deviation (loud report).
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


def row(attribute, text, option=None):
    return {"attribute": attribute, "set_prefix": "", "set_index": 0,
            "collection_index": 0, "text": text, "value": text,
            "unit": None, "option": option}


def load_mapping() -> dict:
    mapping = yaml.safe_load(MAPPING_FILE.read_text())
    if not isinstance(mapping, dict):
        raise SystemExit(f"mapping is not a mapping: {MAPPING_FILE}")
    return mapping


def linkml_transformer() -> ObjectTransformer:
    tr = ObjectTransformer(unrestricted_eval=True)
    tr.source_schemaview = SchemaView(str(SRC_SCHEMA))
    tr.load_transformer_specification(str(MAP_FILE))
    tr.target_schemaview = SchemaView(str(TGT_SCHEMA))
    return tr


def derivation(tr: ObjectTransformer, name: str):
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == name)


def map_one(tr: ObjectTransformer, r: dict, name: str) -> dict:
    src = {k: r.get(k) for k in ("attribute", "set_prefix", "set_index",
                                 "collection_index", "text", "value", "unit",
                                 "option")}
    return tr.map_object(src, source_type="AnswerRow",
                         class_derivation=derivation(tr, name))


def main() -> int:
    mapping = load_mapping()
    gt = json.loads(GROUND_TRUTH.read_text())
    gt = gt["answers"] if isinstance(gt, dict) else gt
    problems: list[str] = []
    tr = linkml_transformer()

    # ------------------------------------------------------------------
    # 1. funding — ground truth: funder name answered, no funder id
    # ------------------------------------------------------------------
    renderer = MaDMPRenderer(mapping, FakeExport(gt))
    bespoke_funding = renderer.get_funding(mapping["dmp"]["funding"])
    name_rows = [r for r in gt if r["attribute"] == "project/funder/name"]
    funder_name = map_one(tr, name_rows[0], "FunderName").get("name")
    driver_funding = {"funder": {"name": funder_name},
                      "funding_status": "granted"}  # driver fixed status
    print(f"funding ground truth: bespoke={bespoke_funding} linkml={driver_funding}")
    if bespoke_funding != driver_funding:
        problems.append(f"funding: bespoke={bespoke_funding!r} "
                        f"linkml={driver_funding!r}")

    # ------------------------------------------------------------------
    # 2. funder_id — synthetic identifier row (type default url is driver)
    # ------------------------------------------------------------------
    id_rows = gt + [row("project/funder/id", "https://helmholtz-metadaten.de/about-hmc")]
    bespoke_id = MaDMPRenderer(mapping, FakeExport(id_rows)).get_funding(
        mapping["dmp"]["funding"])
    fid = map_one(tr, id_rows[-1], "FunderId").get("identifier")
    # driver: identifier + type via funder_id_type_options (empty map) -> default url
    driver_id = {"funder": {"name": funder_name,
                            "funder_id": {"identifier": fid, "type": "url"}},
                 "funding_status": "granted"}
    print(f"funding with funder_id: bespoke={bespoke_id} linkml={driver_id}")
    if bespoke_id != driver_id:
        problems.append(f"funder_id: bespoke={bespoke_id!r} linkml={driver_id!r}")

    # ------------------------------------------------------------------
    # 3. dmp language — empty language_options CV: bespoke drops, driver drops
    # ------------------------------------------------------------------
    lang_rows = gt + [row("project/language", "German", option="lang_options/de")]
    bespoke_dmp = MaDMPRenderer(mapping, FakeExport(lang_rows)).get_dmp()
    lang_obj = map_one(tr, lang_rows[-1], "DmpLanguage")
    raw_option = lang_obj.get("language")
    driver_language = None  # empty CV map -> driver drops (bespoke default None)
    print(f"dmp language: bespoke={bespoke_dmp.get('language')!r} "
          f"linkml raw option={raw_option!r} -> driver={driver_language!r}")
    if bespoke_dmp.get("language") is not None:
        problems.append(f"language: bespoke emitted {bespoke_dmp['language']!r}, "
                        "expected None (empty language_options)")
    if raw_option != "lang_options/de":
        problems.append(f"language: derivation emitted {raw_option!r}, "
                        "expected the raw option uri_path")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — FunderName/FunderId/DmpLanguage equivalent to bespoke "
          "get_funding/resolve_option (type default 'url' + fixed funding_status "
          "+ empty-CV drop documented as driver assembly).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
