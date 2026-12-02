#!/usr/bin/env python
"""verify_repository_host.py — equivalence harness for the answers__to__madmp
repository-host fallback slice (fifth slice of map.linkml-map.yaml).

CF1-009-T04 acceptance: the mapped decision
  project/dataset/sharing/repository ("OpenEnergy Platform")
    -> dataset.distribution[after]/host.title, FALLBACK candidate behind
       project/dataset/preservation/repository
must be expressible as a linkml-map derivation (Host.title, extended branch).

IMPORTANT: since CF1-009-T05 the bespoke baseline honours the fallback itself
(after-host: preservation/repository first, sharing/repository second).
Therefore this harness verifies engine EQUALITY:

  1. the linkml side maps the ground-truth sharing/repository row
     ('OpenEnergy Platform') to Host(title=...) exactly,
  2. the linkml side maps a synthetic preservation/repository row
     ('RADAR4KIT') to Host(title=...) too — both candidates are row-level;
     the priority (preservation before sharing) is DRIVER assembly,
  3. every other ground-truth row (excluding the three host candidates)
     maps to title=None (driver-side filter, like Cost),
  4. the bespoke after-host title equals the linkml mapping on the fallback
     path (sharing answered, preservation unanswered) and is suppressed when
     the first candidate answers.

Django-free (parent .venv), same engine pattern as verify_host.py.
Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(contains the sharing/repository row = 'OpenEnergy Platform', NO
preservation/repository row).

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

SHARING_REPOSITORY = "project/dataset/sharing/repository"
PRESERVATION_REPOSITORY = "project/dataset/preservation/repository"
STORAGE_TYPE = "project/dataset/storage/type"
HOST_CANDIDATES = {SHARING_REPOSITORY, PRESERVATION_REPOSITORY, STORAGE_TYPE}
EXPECTED_FALLBACK_TITLE = "OpenEnergy Platform"  # ground-truth cluster (f)
EXPECTED_FIRST_CANDIDATE = "RADAR4KIT"  # synthetic preservation/repository probe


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
    """Explicit class derivation (several derivations populate from AnswerRow —
    map_object is ambiguous without it)."""
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == name)


def row(attribute: str, text: str) -> dict:
    return {"attribute": attribute, "set_prefix": "", "set_index": 0,
            "collection_index": 0, "text": text, "value": text,
            "unit": None, "option": None}


def linkml_host(row_dict: dict) -> dict | None:
    """Row-level Host derivation; driver filters title=None rows (like Cost)."""
    tr = linkml_transformer()
    src = {
        "attribute": row_dict["attribute"],
        "set_prefix": row_dict.get("set_prefix"),
        "set_index": row_dict.get("set_index"),
        "collection_index": row_dict.get("collection_index"),
        "text": row_dict.get("text"),
        "value": row_dict.get("value"),
        "unit": row_dict.get("unit"),
        "option": row_dict.get("option"),
    }
    obj = tr.map_object(src, source_type="AnswerRow",
                        class_derivation=derivation(tr, "Host"))
    return obj if obj.get("title") is not None else None


def bespoke_hosts(rows: list[dict], mapping: dict) -> list[dict]:
    """What the bespoke renderer emits as hosts for these answers (any distribution)."""
    provider = FakeExport(rows)
    renderer = MaDMPRenderer(mapping, provider)
    hosts: list[dict] = []
    dmp = renderer.get_dmp()
    for dataset in dmp.get("dataset", []) or []:
        for dist in dataset.get("distribution", []) or []:
            host = dist.get("host")
            if host:
                hosts.append(host)
    return hosts


def main() -> int:
    mapping = yaml.safe_load(MAPPING_FILE.read_text())
    if not isinstance(mapping, dict):
        raise SystemExit(f"mapping is not a mapping: {MAPPING_FILE}")
    rows = load_ground_truth()
    problems: list[str] = []

    # the bespoke get_dmp iterates the dataset set; the ground-truth dump has no
    # project/dataset/id rows, so add a synthetic set element for the probes
    dataset_rows = [row("project/dataset/id", "10.5445/IR/1000162908")]

    # 1. linkml maps the ground-truth sharing/repository row to the expected literal
    sharing_rows = [r for r in rows if r.get("attribute") == SHARING_REPOSITORY]
    if len(sharing_rows) != 1:
        problems.append(f"ground truth: expected exactly 1 {SHARING_REPOSITORY} row, "
                        f"found {len(sharing_rows)}")
    else:
        fallback = linkml_host(sharing_rows[0])
        if fallback is None:
            problems.append(f"linkml: {SHARING_REPOSITORY} row mapped to title=None (expected Host)")
        elif fallback.get("title") != EXPECTED_FALLBACK_TITLE:
            problems.append(f"linkml: host.title={fallback.get('title')!r}, "
                            f"expected {EXPECTED_FALLBACK_TITLE!r}")
        print(f"1. linkml {SHARING_REPOSITORY} -> "
              f"Host(title={fallback.get('title')!r})" if fallback
              else f"1. linkml {SHARING_REPOSITORY} -> None")

    # 2. linkml maps the first-candidate preservation/repository row too (row-level;
    #    priority preservation before sharing is DRIVER assembly)
    first = linkml_host(row(PRESERVATION_REPOSITORY, EXPECTED_FIRST_CANDIDATE))
    if first is None or first.get("title") != EXPECTED_FIRST_CANDIDATE:
        problems.append(f"linkml: {PRESERVATION_REPOSITORY} row did not map to "
                        f"Host(title={EXPECTED_FIRST_CANDIDATE!r}): {first!r}")
    print(f"2. linkml {PRESERVATION_REPOSITORY} -> "
          f"Host(title={first.get('title')!r})" if first
          else f"2. linkml {PRESERVATION_REPOSITORY} -> None")

    # 3. every non-candidate ground-truth row -> title=None (driver filters, like Cost)
    others = [r for r in rows if r.get("attribute") not in HOST_CANDIDATES]
    mapped = [r for r in others if linkml_host(r) is not None]
    if mapped:
        problems.append(f"linkml: {len(mapped)} non-candidate ground-truth rows mapped to a Host "
                        f"(driver must filter): {[r['attribute'] for r in mapped]}")
    print(f"3. non-candidate ground-truth rows ({len(others)}) -> title=None: "
          f"{'OK' if not mapped else 'FAIL'}")

    # 4. engine equality (CF1-009-T05): the bespoke baseline now honours the
    #    fallback — with preservation/repository UNANSWERED (ground truth), the
    #    after-host title must be the sharing/repository value; with it
    #    answered, the fallback is suppressed (priority is driver-assembly
    #    order, encoded in the bespoke renderer)
    ground_truth_hosts = bespoke_hosts(rows + dataset_rows, mapping)
    fallback_titles = {t for h in ground_truth_hosts if (t := h.get("title")) is not None}
    print(f"4a. bespoke hosts for ground truth (fallback path): {sorted(fallback_titles)}")
    if fallback_titles != {EXPECTED_FALLBACK_TITLE}:
        problems.append(f"engine mismatch: bespoke after-host {sorted(fallback_titles)} != "
                        f"[{EXPECTED_FALLBACK_TITLE!r}] via the sharing/repository fallback "
                        "(CF1-009-T05 parity broken)")
    after_hosts = bespoke_hosts(rows + dataset_rows
                                + [row(PRESERVATION_REPOSITORY, EXPECTED_FIRST_CANDIDATE)],
                                mapping)
    after_titles = {t for h in after_hosts if (t := h.get("title")) is not None}
    print(f"4b. bespoke hosts with preservation/repository row (fallback suppressed): "
          f"{sorted(after_titles)}")
    if after_titles != {EXPECTED_FIRST_CANDIDATE}:
        problems.append(f"bespoke: after-host {sorted(after_titles)} != "
                        f"[{EXPECTED_FIRST_CANDIDATE!r}] — fallback priority broken")

    # linkml equality: both candidate rows map row-level to Host(title)
    linkml_fallback = linkml_host(sharing_rows[0])
    if (linkml_fallback or {}).get("title") != EXPECTED_FALLBACK_TITLE:
        problems.append(f"linkml: {SHARING_REPOSITORY} mapped {linkml_fallback!r}, "
                        f"expected {EXPECTED_FALLBACK_TITLE!r}")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — linkml Host slice maps sharing/repository -> Host(title) as fallback "
          "candidate (preservation/repository first), all other rows filtered; bespoke "
          "baseline emits the same fallback title and suppresses it when the first "
          "candidate answers (engine equality, CF1-009-T05).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
