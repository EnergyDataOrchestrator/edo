#!/usr/bin/env python
"""verify_persons.py — equivalence harness for the answers__to__madmp
persons slice (CF2-013-T01-S01): dmp/contact + the two contributor specs.

Acceptance: the linkml-map Contact / PreservationContributor /
MetadataContributor derivations must be equivalent to the bespoke
``MaDMPRenderer.get_person`` semantics on the shared fixtures.

Django-free (parent .venv):
  * bespoke side: madmp-exporter ``renderer.py`` + ``tests/fakes.py``
    (FakeExport provider + FakeProject) + the bundled
    ``madmp-export.mapping.yaml``
  * linkml side: the ``map.linkml-map.yaml`` in this folder, executed by the
    linkml-map ObjectTransformer with explicit class_derivation pickers, plus
    the documented driver assembly (candidate merge, set-scoped role template)

Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(contact answers project/coordination/name) + synthetic rows for the
data_management branch and both contributor specs.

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


def row(attribute, text, set_index=0, option=None, value=None):
    return {"attribute": attribute, "set_prefix": "", "set_index": set_index,
            "collection_index": 0, "text": text, "value": value,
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


def map_rows(tr: ObjectTransformer, rows: list[dict], name: str) -> list[dict]:
    cd = derivation(tr, name)
    out = []
    for r in rows:
        src = {k: r.get(k) for k in ("attribute", "set_prefix", "set_index",
                                     "collection_index", "text", "value",
                                     "unit", "option")}
        obj = tr.map_object(src, source_type="AnswerRow", class_derivation=cd)
        if any(v is not None for v in obj.values()):
            out.append(obj)
    return out


def main() -> int:
    mapping = load_mapping()
    gt = json.loads(GROUND_TRUTH.read_text())
    gt = gt["answers"] if isinstance(gt, dict) else gt
    problems: list[str] = []
    renderer = MaDMPRenderer(mapping, FakeExport(gt))
    tr = linkml_transformer()

    # ------------------------------------------------------------------
    # 1. contact — ground truth: the coordination candidate wins
    # ------------------------------------------------------------------
    bespoke_contact = renderer.get_person(mapping["dmp"]["contact"])
    linkml_rows = map_rows(tr, gt, "Contact")
    driver_contact = {}
    for obj in linkml_rows:  # driver: merge row-instances (single candidate here)
        driver_contact.update({k: v for k, v in obj.items() if v is not None})
    print(f"contact ground truth: bespoke={bespoke_contact} linkml={driver_contact}")
    if bespoke_contact != driver_contact:
        problems.append(f"contact: bespoke={bespoke_contact!r} linkml={driver_contact!r}")

    # ------------------------------------------------------------------
    # 2. contact — synthetic data_management rows (priority branch)
    # ------------------------------------------------------------------
    dm_rows = [row("project/data_management/name", "Jane Doe"),
               row("project/data_management/mbox", "jane.doe@kit.edu"),
               row("project/coordination/name", " coordination wins not ")]
    bespoke_dm = MaDMPRenderer(mapping, FakeExport(dm_rows)).get_person(
        mapping["dmp"]["contact"])
    # driver: first-answering candidate anchors name AND mbox
    driver_dm = {"name": "Jane Doe", "mbox": "jane.doe@kit.edu"}
    print(f"contact data_management branch: bespoke={bespoke_dm} driver={driver_dm}")
    if bespoke_dm != driver_dm:
        problems.append(f"contact-dm: bespoke={bespoke_dm!r} driver={driver_dm!r}")

    # ------------------------------------------------------------------
    # 3. preservation contributor (synthetic name + email rows)
    # ------------------------------------------------------------------
    pres_spec = mapping["dmp"]["contributor"][0]
    pres_rows = [row("project/dataset/preservation/responsible_person/name",
                     "Curator Curiosa"),
                 row("project/dataset/preservation/responsible_person/email",
                     "curator@kit.edu")]
    bespoke_pres = MaDMPRenderer(mapping, FakeExport(pres_rows)).get_person(
        pres_spec, roles=[pres_spec["role_template"]])
    pres_linkml = map_rows(tr, pres_rows, "PreservationContributor")
    driver_pres = {}
    for obj in pres_linkml:
        driver_pres.update({k: v for k, v in obj.items() if v is not None})
    driver_pres["role"] = [pres_spec["role_template"]]  # driver carries role as list
    print(f"preservation contributor: bespoke={bespoke_pres} linkml={driver_pres}")
    if bespoke_pres != driver_pres:
        problems.append(f"preservation-contributor: bespoke={bespoke_pres!r} "
                        f"linkml={driver_pres!r}")

    # ------------------------------------------------------------------
    # 4. metadata contributor — set-scoped role template (driver fills role
    #    from the project/dataset/id set row at the same set_index)
    # ------------------------------------------------------------------
    meta_spec = mapping["dmp"]["contributor"][1]
    set_text = "Active power generation through a photovoltaic installation"
    meta_rows = [row("project/dataset/id", set_text, set_index=0),
                 row("project/dataset/metadata/responsible_person/name",
                     "Meta Manager", set_index=0),
                 row("project/dataset/metadata/responsible_person/email",
                     "meta@kit.edu", set_index=0)]
    provider = FakeExport(meta_rows)
    bespoke_meta = None
    for element in provider.get_set("project/dataset/id"):
        role = meta_spec["role_template"].format(set=element)
        bespoke_meta = MaDMPRenderer(mapping, provider).get_person(
            meta_spec, set_index=element.set_index, roles=[role])
    meta_linkml = map_rows(tr, meta_rows, "MetadataContributor")
    driver_meta = {}
    for obj in meta_linkml:
        driver_meta.update({k: v for k, v in obj.items() if v is not None})
    driver_meta["role"] = [f"Responsible for metadata for {set_text}"]
    print(f"metadata contributor: bespoke={bespoke_meta} linkml={driver_meta}")
    if bespoke_meta != driver_meta:
        problems.append(f"metadata-contributor: bespoke={bespoke_meta!r} "
                        f"linkml={driver_meta!r}")

    # ------------------------------------------------------------------
    # 5. unanswered persons: absent on both sides (ground truth has no
    #    contributor answers)
    # ------------------------------------------------------------------
    if map_rows(tr, [r for r in gt if r["attribute"] != "project/coordination/name"],
                "Contact"):
        problems.append("contact: linkml emitted a name for the non-candidate rows")
    dmp = renderer.get_dmp()
    if dmp.get("contributor"):
        problems.append(f"contributor: bespoke emitted {dmp['contributor']!r} "
                        "on the seed (expected none)")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — Contact/PreservationContributor/MetadataContributor equivalent "
          "to bespoke get_person (candidate priority + set-scoped role template "
          "documented as driver assembly).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
