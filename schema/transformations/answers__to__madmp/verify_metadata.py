#!/usr/bin/env python
"""verify_metadata.py — equivalence harness for the answers__to__madmp metadata slice.

CF1-009-T03 acceptance: the mapped decision
  project/dataset/metadata/standards (collection, e.g. "OEMETADATA Standard",
  "Open trumph testing ecosystem Ontology") -> dataset.metadata[*].standard
must be expressible as a linkml-map derivation.

IMPORTANT: since CF1-009-T05 the bespoke baseline exports the metadata block
itself (dataset/fields/metadata in the mapping spec). This harness therefore
verifies engine EQUALITY:

  1. the linkml side maps each standards row to Metadata(standard=<text>) exactly,
     including collection rows (collection_index 0/1 -> two entries),
  2. every other row maps to standard=None (driver-side filter),
  3. the bespoke side emits the SAME entries (dataset.metadata[*].
     metadata_standard_id) — bespoke output == linkml derivation output
     (CF1-009-T05 parity), with the neighbouring dataset fields intact.

Django-free (parent .venv), same engine pattern as verify_cost/verify_host/
verify_access_url.
Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(contains no metadata/standards row — the values come from the live project
dump behind the CF1-009-T01 triage, cluster (d)) + synthetic collection rows.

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

STANDARDS_ATTR = "project/dataset/metadata/standards"
EXPECTED_STANDARDS = ["OEMETADATA Standard",           # collection_index 0
                      "Open trumph testing ecosystem Ontology"]  # collection_index 1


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
    """Explicit class derivation (Cost/Host/AccessUrl/MetadataStandard all
    populate from AnswerRow — map_object is ambiguous without it)."""
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == name)


def row(attribute: str, text: str | None, collection_index: int = 0) -> dict:
    return {"attribute": attribute, "set_prefix": "", "set_index": 0,
            "collection_index": collection_index, "text": text, "value": text,
            "unit": None, "option": None}


def linkml_standard(row_dict: dict) -> dict | None:
    """Row-level MetadataStandard derivation; driver filters standard=None rows
    and collects the per-collection-element entries."""
    tr = linkml_transformer()
    src = dict(row_dict)
    src.setdefault("set_prefix", "")
    src.setdefault("set_index", 0)
    src.setdefault("unit", None)
    src.setdefault("option", None)
    obj = tr.map_object(src, source_type="AnswerRow",
                        class_derivation=derivation(tr, "MetadataStandard"))
    return obj if obj.get("standard") is not None else None


def bespoke_datasets(rows: list[dict], mapping: dict) -> list[dict]:
    provider = FakeExport(rows)
    renderer = MaDMPRenderer(mapping, provider)
    dmp = renderer.get_dmp()
    return dmp.get("dataset", []) or []


def main() -> int:
    mapping = yaml.safe_load(MAPPING_FILE.read_text())
    if not isinstance(mapping, dict):
        raise SystemExit(f"mapping is not a mapping: {MAPPING_FILE}")
    rows = load_ground_truth()
    problems: list[str] = []

    # 1. linkml maps each standards row to the expected literal
    for idx, expected in enumerate(EXPECTED_STANDARDS):
        obj = linkml_standard(row(STANDARDS_ATTR, expected, collection_index=idx))
        if obj is None:
            problems.append(f"linkml: {STANDARDS_ATTR}[{idx}] mapped to standard=None "
                            f"(expected {expected!r})")
        elif obj.get("standard") != expected:
            problems.append(f"linkml: standard={obj.get('standard')!r}, expected {expected!r}")
        else:
            print(f"1. linkml {STANDARDS_ATTR}[{idx}] -> Metadata(standard={obj.get('standard')!r})")

    # 2. every non-standards row -> standard=None (driver filters, like Cost/Host/AccessUrl)
    mapped = [r for r in rows if linkml_standard(r) is not None]
    if mapped:
        problems.append(f"linkml: {len(mapped)} non-standards ground-truth rows mapped to a "
                        f"MetadataStandard (driver must filter): {[r['attribute'] for r in mapped]}")
    print(f"2. non-standards ground-truth rows ({len(rows)}) -> standard=None: "
          f"{'OK' if not mapped else 'FAIL'}")

    # 3. engine equality (CF1-009-T05): the bespoke baseline now exports the
    #    metadata block itself — its entries must match the linkml derivations
    #    (one Metadata entry per answered collection element), with the
    #    neighbouring fields intact
    dataset_row = row("project/dataset/id", "10.5445/IR/1000162908")
    # the ground truth already carries the metadata/standards collection rows;
    # drop them before adding the synthetic ones so the collection has exactly
    # one row per EXPECTED_STANDARDS element (dedupe, not a double answer)
    rows_wo_standards = [r for r in rows if r.get("attribute") != STANDARDS_ATTR]
    standards_rows = [row(STANDARDS_ATTR, t, collection_index=i)
                      for i, t in enumerate(EXPECTED_STANDARDS)]
    # same for the dataset id: the ground truth already carries a
    # project/dataset/id row — keep it and skip the synthetic one, otherwise the
    # renderer builds TWO datasets and every metadata block is emitted twice
    # (one block per dataset), doubling the metadata_standard_id set
    if not any(r.get("attribute") == "project/dataset/id" for r in rows_wo_standards):
        rows_wo_standards.append(dataset_row)
    datasets = bespoke_datasets(rows_wo_standards + standards_rows, mapping)
    metadata_blocks = [d.get("metadata") for d in datasets if d.get("metadata")]
    bespoke_standards = sorted(
        entry.get("metadata_standard_id")
        for block in metadata_blocks for entry in block
        if entry.get("metadata_standard_id") is not None)
    linkml_standards = sorted(
        std for std in ((linkml_standard(row(STANDARDS_ATTR, t, collection_index=i)) or {})
                        .get("standard")
                        for i, t in enumerate(EXPECTED_STANDARDS))
        if std is not None)
    print(f"3. engine equality: bespoke metadata_standard_ids={bespoke_standards} | "
          f"linkml Metadata.standard={linkml_standards}")
    if bespoke_standards != linkml_standards:
        problems.append(f"engine mismatch: bespoke {bespoke_standards} != "
                        f"linkml {linkml_standards} (CF1-009-T05 parity broken)")
    if not datasets or not any(d.get("description") or d.get("title") for d in datasets):
        problems.append("bespoke: dataset output lost its neighbouring fields — baseline "
                        "behaviour changed, re-check the mapped decision")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — linkml metadata slice maps each metadata/standards collection row -> "
          "Metadata(standard) exactly (driver collects the entries); all other rows filtered; "
          "bespoke baseline exports the same metadata entries (engine equality, CF1-009-T05) "
          "with neighbouring fields intact.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
